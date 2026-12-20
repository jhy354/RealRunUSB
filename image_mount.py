"""Pinned DDI bundles for iOS 17.4–27.x. Only verified files enter the cache."""
import asyncio
import hashlib
import tempfile
from contextlib import contextmanager
from pathlib import Path
from time import sleep

import requests
from packaging.version import Version
from pymobiledevice3.common import get_home_folder
from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.restore import tss
from pymobiledevice3.exceptions import AlreadyMountedError
from pymobiledevice3.remote.userspace_tunnel import UserspaceRsdTunnel
from pymobiledevice3.services.cryptexd import CryptexdService, load_cryptex1_assets
from pymobiledevice3.services.mobile_image_mounter import PersonalizedImageMounter, uses_cryptex_image
from pymobiledevice3.usbmux import list_devices

BASE = ("https://raw.githubusercontent.com/doronz88/DeveloperDiskImage/"
        "a9ae4c1c47105d195d860badf04c0e2a835b99d8/PersonalizedImages/Xcode_iOS_DDI_Personalized/")
FILES = {
    "Image.dmg": (17084416, "0de55b0ccde9d5790c9c9f4e1a413225443fce7ea75acb503aca11e7d8156646"),
    "BuildManifest.plist": (800656, "3c4eee2be4a0a853044dc32dbbd62699302b1dfd317aaf4f1cf36368b7639bb0"),
    "Image.trustcache": (1851, "f0fb56da2829f69b8aae113584349635738e68d77c82a726ed72040890f16bf4"),
}
CRYPTEX_FILES = {
    "BuildManifest.plist": (804097, "537391eb2f37e604fc693f422c1568af97220067853e663391ba3e8258569d6e"),
    "Image.dmg": (17239040, "500d4139f7963650e6c796d950267ed38909e7d183ad26bba073257529bfe173"),
    "Image.dmg.cryptex_info": (428, "0180ee20ce5daa7978fe38f24c742361726789ea6af82c3c1d2afc480734a531"),
    "Image.dmg.root_hash": (229, "5f3281961396be5fe008e11641ffc25c7db24c11d3789ff0c4ff0fa6d47b94ca"),
    "Image.dmg.trustcache": (1851, "2719aa3f1c99245432512116fb8a56d55ec224c706e545772d4c17c1233ac475"),
}


def image_kind(version):
    """Gate both checks and mounting on the same supported major versions."""
    parsed = Version(version)
    if parsed < Version("17.4") or parsed.major > 27:
        return None
    return "Cryptex" if parsed.major == 27 else "Personalized"


def valid(path, size, digest):
    return (path.is_file() and path.stat().st_size == size
            and hashlib.sha256(path.read_bytes()).hexdigest() == digest)


def fetch(folder, report, cancel, *, cryptex=False):
    files = CRYPTEX_FILES if cryptex else FILES
    base = BASE.replace("_Personalized/", "_Cryptex/") if cryptex else BASE
    cdn = base.replace("raw.githubusercontent.com/doronz88/DeveloperDiskImage/",
                       "cdn.jsdelivr.net/gh/doronz88/DeveloperDiskImage@")
    sources = [("jsDelivr", cdn), ("GitHub Raw", base),
               ("jsDelivr Fastly", cdn.replace("cdn.jsdelivr.net", "fastly.jsdelivr.net"))]
    folder.mkdir(parents=True, exist_ok=True)
    missing = [n for n, spec in files.items() if not valid(folder/n, *spec)]
    total = sum(files[n][0] for n in missing)
    done = 0
    for name in missing:
        remote = "Image.dmg.trustcache" if name == "Image.trustcache" else name
        size, digest = files[name]
        for attempt, (source, prefix) in enumerate(sources):
            if cancel.is_set():
                raise asyncio.CancelledError
            phase = f"下载 {name} · {source}"
            report(phase, done, total)
            try:
                with tempfile.TemporaryDirectory(dir=folder) as tmp:
                    part = Path(tmp)/name
                    with requests.get(prefix + remote, stream=True, timeout=(6, 12)) as response:
                        response.raise_for_status()
                        with part.open("wb") as out:
                            for block in response.iter_content(65536):
                                if cancel.is_set():
                                    raise asyncio.CancelledError
                                if out.tell()+len(block) > size:
                                    raise ValueError("文件大小异常")
                                out.write(block)
                                report(phase, done+out.tell(), total)
                    if not valid(part, size, digest):
                        raise ValueError("完整性校验失败")
                    part.replace(folder/name)
                sources.insert(0, sources.pop(attempt))
                done += size
                break
            except (requests.RequestException, ValueError) as exc:
                if attempt + 1 == len(sources):
                    raise RuntimeError(f"{name} 下载失败，请检查网络后重试 · {exc}") from exc
    if missing:
        report("镜像校验通过", total, total)
    else:
        report("使用已校验的本地镜像")
    return tuple(folder/name for name in files)


class AppleHTTPS:
    """Restrict this version's TSS transport to Apple's TLS endpoint and CA."""
    @staticmethod
    def post(url, headers, data, verify):
        for attempt in range(3):
            try:
                response = requests.post("https://gs.apple.com/TSS/controller?action=2",
                                         headers=headers, data=data, timeout=(5, 12),
                                         verify=str(Path(__file__).with_name("apple-root.pem")),
                                         allow_redirects=False)
                response.raise_for_status()
                if response.status_code != 200 or b"MESSAGE=" not in response.content:
                    raise RuntimeError("Apple 签名服务响应异常")
                return response
            except (requests.Timeout, requests.ConnectionError):
                if attempt == 2:
                    raise
                sleep(attempt+1)


@contextmanager
def apple_signing():
    # Only the TSS module uses this adapter. Restore it even on cancellation.
    original = tss.requests
    try:
        tss.requests = AppleHTTPS
        yield
    finally:
        tss.requests = original


class ProgressMounter(PersonalizedImageMounter):
    async def get_manifest_from_tss(self, manifest):
        self.report("向 Apple 请求签名")
        with apple_signing():
            return await super().get_manifest_from_tss(manifest)

    async def upload_image(self, *args, **kwargs):
        self.report("传输到设备，请保持解锁")
        return await super().upload_image(*args, **kwargs)

    async def mount_image(self, *args, **kwargs):
        self.report("设备正在挂载")
        return await super().mount_image(*args, **kwargs)


async def single_usb():
    devices = [d for d in await list_devices() if d.connection_type == "USB"]
    if len(devices) != 1:
        raise RuntimeError("请只连接一台已解锁的 USB 设备")
    return devices[0].serial


class ProgressCryptex(CryptexdService):
    async def install(self, *args, **kwargs):
        self.report("传输并安装 Cryptex，请保持设备解锁")
        return await super().install(*args, **kwargs)

    async def uninstall(self, *args, **kwargs):
        # The SDK normally replaces stale installations. Never remove one silently.
        raise RuntimeError("检测到已安装但未挂载的 Cryptex。请重启设备后重新检查。")


async def mount_cryptex(serial, report, cancel):
    folder = get_home_folder() / "Xcode_iOS_DDI_Cryptex"
    await asyncio.to_thread(fetch, folder, report, cancel, cryptex=True)
    if cancel.is_set():
        raise asyncio.CancelledError
    if await single_usb() != serial:
        raise RuntimeError("设备已变更，已取消安装")
    report("检查 Cryptex 镜像结构")
    await asyncio.to_thread(load_cryptex1_assets, folder)
    report("建立 iOS 27 USB 隧道")
    async with UserspaceRsdTunnel(serial=serial, autopair=False, remotepairing_fallback=False) as rsd:
        if not rsd.udid or rsd.udid.replace("-", "").lower() != serial.replace("-", "").lower():
            raise RuntimeError("USB 隧道设备与原设备不匹配，已取消安装")
        if image_kind(rsd.product_version) != "Cryptex":
            raise RuntimeError("隧道返回的设备版本不匹配")
        async with PersonalizedImageMounter(rsd) as mounter:
            if await mounter.is_image_mounted("Personalized"):
                report("镜像已挂载")
                return
        if not uses_cryptex_image(rsd):
            raise RuntimeError("设备未提供 Cryptex 安装服务，请确认开发者模式并重新连接")
        if cancel.is_set():
            raise asyncio.CancelledError
        service = ProgressCryptex(rsd)
        service.report = report
        report("准备 Cryptex 并请求 Apple 签名")
        try:
            with apple_signing():
                await service.auto_install_ddi(restore_dir=folder)
        except AlreadyMountedError:
            pass  # Another client may have mounted it. Verify before declaring success.
        report("确认 Cryptex 挂载结果")
        for attempt in range(4):
            async with PersonalizedImageMounter(rsd) as mounter:
                if await mounter.is_image_mounted("Personalized"):
                    report("已确认 Cryptex 挂载成功")
                    return
            if attempt < 3:
                await asyncio.sleep(1)
        raise RuntimeError("未确认 Cryptex 已挂载，请保持设备解锁后重新检查")


async def mount(report, cancel):
    report("检查镜像状态")
    serial = await single_usb()
    async with await create_using_usbmux(serial=serial, connection_type="USB", autopair=False) as phone:
        if not phone.paired:
            raise RuntimeError("请解锁设备并信任电脑")
        kind = image_kind(phone.product_version)
        if not kind:
            raise RuntimeError("当前适配范围为 iOS 17.4 至 27.x，27.x 为实验支持")
        async with ProgressMounter(phone) as service:
            if await service.is_image_mounted("Personalized"):
                report("镜像已挂载，无需下载")
                return
        if not await phone.get_developer_mode_status():
            raise RuntimeError("请先解锁并确认开发者模式已开启")
    if kind == "Cryptex":
        return await mount_cryptex(serial, report, cancel)
    folder = get_home_folder() / "Xcode_iOS_DDI_Personalized"
    files = await asyncio.to_thread(fetch, folder, report, cancel)
    if cancel.is_set():
        raise asyncio.CancelledError
    if await single_usb() != serial:
        raise RuntimeError("连接的设备已变更，请重新检查")
    async with await create_using_usbmux(serial=serial, connection_type="USB", autopair=False) as phone:
        async with ProgressMounter(phone) as service:
            service.report = report
            await service.mount(*files)
        report("确认挂载结果")
        async with ProgressMounter(phone) as service:
            if not await service.is_image_mounted("Personalized"):
                raise RuntimeError("未确认挂载成功，请解锁并重新检查")
    report("已确认镜像挂载成功")
