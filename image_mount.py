"""Pinned personalized DDI for iOS 17.4–26. Only verified files enter the cache."""
import asyncio
import hashlib
import tempfile
from pathlib import Path
from time import sleep

import requests
from packaging.version import Version
from pymobiledevice3.common import get_home_folder
from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.restore import tss
from pymobiledevice3.services.mobile_image_mounter import PersonalizedImageMounter
from pymobiledevice3.usbmux import list_devices

BASE = ("https://raw.githubusercontent.com/doronz88/DeveloperDiskImage/"
        "a9ae4c1c47105d195d860badf04c0e2a835b99d8/PersonalizedImages/Xcode_iOS_DDI_Personalized/")
FILES = {
    "Image.dmg": (17084416, "0de55b0ccde9d5790c9c9f4e1a413225443fce7ea75acb503aca11e7d8156646"),
    "BuildManifest.plist": (800656, "3c4eee2be4a0a853044dc32dbbd62699302b1dfd317aaf4f1cf36368b7639bb0"),
    "Image.trustcache": (1851, "f0fb56da2829f69b8aae113584349635738e68d77c82a726ed72040890f16bf4"),
}


def valid(path, size, digest):
    return (path.is_file() and path.stat().st_size == size
            and hashlib.sha256(path.read_bytes()).hexdigest() == digest)


def fetch(folder, report, cancel):
    folder.mkdir(parents=True, exist_ok=True)
    missing = [n for n, spec in FILES.items() if not valid(folder/n, *spec)]
    total = sum(FILES[n][0] for n in missing)
    done = 0
    for name in missing:
        url = BASE + ("Image.dmg.trustcache" if name == "Image.trustcache" else name)
        size, digest = FILES[name]
        for attempt in range(3):
            if cancel.is_set():
                raise asyncio.CancelledError
            report(f"下载 {name} · 第 {attempt+1} 次", done, total)
            try:
                with tempfile.TemporaryDirectory(dir=folder) as tmp:
                    part = Path(tmp)/name
                    with requests.get(url, stream=True, timeout=(6, 12)) as response:
                        response.raise_for_status()
                        with part.open("wb") as out:
                            for block in response.iter_content(65536):
                                if cancel.is_set():
                                    raise asyncio.CancelledError
                                if out.tell()+len(block) > size:
                                    raise ValueError("文件大小异常")
                                out.write(block)
                                report(f"下载 {name}", done+out.tell(), total)
                    if not valid(part, size, digest):
                        raise ValueError("完整性校验失败")
                    part.replace(folder/name)
                done += size
                break
            except (requests.RequestException, ValueError) as exc:
                if attempt == 2:
                    raise RuntimeError(f"{name} 下载失败，请检查网络后重试 · {exc}") from exc
                cancel.wait(attempt+1)
    if missing:
        report("镜像校验通过", total, total)
    else:
        report("使用已校验的本地镜像")
    return tuple(folder/name for name in FILES)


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


class ProgressMounter(PersonalizedImageMounter):
    async def get_manifest_from_tss(self, manifest):
        self.report("向 Apple 请求签名")
        original = tss.requests
        try:
            tss.requests = AppleHTTPS
            return await super().get_manifest_from_tss(manifest)
        finally:
            tss.requests = original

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


async def mount(report, cancel):
    report("检查镜像状态")
    serial = await single_usb()
    async with await create_using_usbmux(serial=serial, connection_type="USB", autopair=False) as phone:
        if not phone.paired:
            raise RuntimeError("请解锁设备并信任电脑")
        if not Version("17.4") <= Version(phone.product_version) < Version("27"):
            raise RuntimeError("此版镜像挂载支持 iOS 17.4 至 26.x")
        async with ProgressMounter(phone) as service:
            if await service.is_image_mounted("Personalized"):
                report("镜像已挂载，无需下载")
                return
        if not await phone.get_developer_mode_status():
            raise RuntimeError("请先解锁并确认开发者模式已开启")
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
