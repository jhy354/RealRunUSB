"""Read-only diagnostics and a separate, user-initiated Developer Mode request."""
import asyncio
import ctypes
from image_mount import image_kind
import sys

from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services.mobile_image_mounter import MobileImageMounterService
from pymobiledevice3.usbmux import list_devices


def inspect_device():
    return asyncio.run(asyncio.wait_for(_inspect(), 15))


async def _inspect():
    rows = {}

    def record(key, ok, detail):
        rows[key] = dict(ok=ok, detail=detail)

    admin = bool(ctypes.windll.shell32.IsUserAnAdmin()) if sys.platform == "win32" else None
    record("管理员权限", True if admin else None, "已获得" if admin else "USB 用户态连接无需管理员")
    for key in ("USB 通信", "设备数量", "配对与信任", "系统版本", "开发者模式", "开发者镜像"):
        record(key, None, "未检测")
    try:
        devices = [d for d in await list_devices() if d.connection_type == "USB"]
        record("USB 通信", True, "Apple 设备服务可用")
    except Exception as exc:
        record("USB 通信", False, f"请检查 Apple 设备驱动及服务 · {type(exc).__name__}")
        return rows
    record("设备数量", len(devices) == 1, "已连接 1 台" if len(devices) == 1 else f"已连接 {len(devices)} 台，请只连接一台")
    if len(devices) != 1:
        return rows
    try:
        async with await create_using_usbmux(serial=devices[0].serial, connection_type="USB",
                                 autopair=False) as device:
            version = device.product_version
            if version:
                kind = image_kind(version)
                label = "Cryptex 实验支持，未经真机验证" if kind == "Cryptex" else "Personalized"
                if not kind:
                    label = "超出适配范围 17.4 至 27.x"
                record("系统版本", bool(kind), f"iOS {version} · {label}")
            record("配对与信任", device.paired, "已配对" if device.paired else "请解锁并信任电脑后重试")
            if not device.paired:
                return rows
            try:
                enabled = await device.get_value(domain="com.apple.security.mac.amfi", key="DeveloperModeStatus")
            except Exception:
                enabled = None
            try:
                async with MobileImageMounterService(device) as service:
                    if enabled is None:
                        try:
                            enabled = await service.query_developer_mode_status()
                        except Exception:
                            pass
                    mounted = await service.is_image_mounted("Personalized")
                    record("开发者镜像", mounted, "已挂载" if mounted else "未挂载，请点击挂载镜像")
            except Exception as exc:
                record("开发者镜像", None, f"读取失败 · {type(exc).__name__}")
            if isinstance(enabled, bool):
                record("开发者模式", enabled, "已开启" if enabled else "请在设置 → 隐私与安全性中开启，重启后确认")
            else:
                record("开发者模式", None, "无法读取，请解锁后重试或在设备设置核实")
    except Exception as exc:
        record("配对与信任", None, f"无法验证，请解锁并信任电脑 · {type(exc).__name__}")
    return rows


async def request_developer_mode():
    from pymobiledevice3.exceptions import AmfiError
    from pymobiledevice3.services.amfi import AmfiService

    devices = [d for d in await list_devices() if d.connection_type == "USB"]
    if len(devices) != 1:
        raise RuntimeError("请通过 USB 只连接一台 iPhone")
    async with await create_using_usbmux(serial=devices[0].serial, connection_type="USB",
                                         autopair=False) as phone:
        if not phone.paired:
            raise RuntimeError("请解锁并信任电脑后重试")
        if await phone.get_developer_mode_status():
            return "开发者模式已开启"
        service = AmfiService(phone)
        try:
            await service.enable_developer_mode(enable_post_restart=False)
        except AmfiError:
            await service.reveal_developer_mode_option_in_ui()
            return "请重新打开设置 → 隐私与安全性 → 开发者模式，打开开关并重启，解锁后确认，再点击重新检查。"
        return "开启请求已发送。请等待 iPhone 重启，解锁并确认开启，然后点击重新检查。"
