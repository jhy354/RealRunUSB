"""Desktop entry point. Device work is isolated from the UI thread."""
import asyncio
import json
import logging
import math
import os
import hashlib
import webbrowser
import sys
import threading
import time
from collections import deque
from dataclasses import asdict
from http.server import ThreadingHTTPServer
from pathlib import Path

import webview
from config import Config, load_config
from route import load_route, convert_points
from route_editor import EditorHandler
from contextlib import AsyncExitStack

ROOT = Path(__file__).resolve().parent
ROUTES = ROOT / "routes"
HOME = Path(os.getenv("LOCALAPPDATA") or Path.home()) / "RealRun"
RECOVERY = HOME / "pending-clear"
PREFS = HOME / "settings.json"
log = logging.getLogger("realrun")
window = None


class Messages(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = deque(maxlen=800)
        self.setFormatter(logging.Formatter("%(asctime)s  %(levelname)-7s  %(name)s  %(message)s", "%H:%M:%S"))

    def emit(self, record):
        self.lines.append(self.format(record))


messages = Messages()


def settings(values):
    cfg = Config()
    for key in ("speed", "dt", "speed_variation", "route_deviation",
                "route_segments", "tunnel_timeout"):
        number = float(values[key])
        if not math.isfinite(number) or number < 0:
            raise ValueError("请检查数值参数")
        setattr(cfg, key, number)
    if min(cfg.speed, cfg.dt, cfg.tunnel_timeout) <= 0:
        raise ValueError("速度、更新间隔和超时必须大于零")
    if not cfg.route_segments.is_integer() or not 1 <= cfg.route_segments <= 1000:
        raise ValueError("分段数应为 1 到 1000 的整数")
    cfg.route_segments = int(cfg.route_segments)
    if cfg.speed_variation >= 1000 / cfg.speed:
        raise ValueError("配速浮动必须小于每公里用时")
    laps = values.get("laps", 1)
    if type(laps) is not int or not 0 <= laps <= 9999:
        raise ValueError("目标圈数应为 0 到 9999 的整数")
    cfg.laps = laps
    if values.get("manual"):
        port = str(values.get("port", "")).strip()
        if not values.get("host", "").strip() or not port.isdecimal() or len(port) > 5 or not 1 <= int(port) <= 65535:
            raise ValueError("请填写 RSD 地址和有效端口（1–65535）")
    return cfg


def route_directory():
    ROUTES.mkdir(exist_ok=True)
    return ROUTES


class Desktop:
    def __init__(self):
        self._lock = threading.Lock()
        self._worker = self._loop = self._task = None
        self._cancel = threading.Event()
        self._release = None
        self._state = "就绪"
        self._progress = None
        self._action = ""
        self._failure = None
        self._attempt = 0
        self._run_stats = self._started = None
        self._developer_result = None
        self._heartbeat = time.monotonic()
        self._usb = None
        self._serial = None

    def _report(self, phase, done=0, total=0):
        if self._cancel.is_set():
            return
        if not total and self._progress and self._progress["total"]:
            done = total = self._progress["total"]
        if not self._progress or phase != self._progress["phase"]:
            log.info("镜像 · %s", phase)
        self._progress = dict(phase=phase, done=done, total=total)

    def system_language(self):
        if sys.platform == "win32":
            import ctypes
            # PRIMARYLANGID covers simplified, traditional and regional Chinese.
            return "zh" if (ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff) == 4 else "en"
        import locale
        return "zh" if (locale.getlocale()[0] or "").lower().startswith("zh") else "en"

    def quit(self):
        window.destroy()

    def install_driver(self):
        webbrowser.open("https://apps.microsoft.com/detail/9np83lwlpz9k")

    def usb_changed(self):
        from pymobiledevice3.usbmux import list_devices

        async def snapshot():
            devices = await asyncio.wait_for(list_devices(), 3)
            return tuple(sorted(d.serial for d in devices if d.connection_type == "USB"))

        try:
            current = asyncio.run(snapshot())
        except Exception:
            current = None
        changed = current != self._usb
        self._usb = current
        if changed and self._worker and self._serial and current != (self._serial,):
            log.warning("USB 连接变化，正在停止。请重新连接原设备检查定位。")
            self.stop()
        return changed


    def _watch_ui(self, worker):
        while worker.is_alive():
            worker.join(2)
            if self._worker is worker and time.monotonic() - self._heartbeat > 30:
                log.warning("界面超过 30 秒无响应，正在停止并清理")
                self.stop()
                return

    def status(self):
        self._heartbeat = time.monotonic()
        with self._lock:
            busy = self._worker is not None
            stats = self._run_stats
            if stats and self._started is not None:
                stats = dict(stats, elapsed=time.monotonic() - self._started)
            return dict(busy=busy, holding=self._release is not None, run_stats=stats, developer_result=self._developer_result,
                        state=self._state, failure=self._failure, lines=list(messages.lines.copy()),
                        recovery=RECOVERY.exists(), progress=self._progress, action=self._action)

    def preferences(self):
        if PREFS.exists():
            return json.loads(PREFS.read_text(encoding="utf8"))
        return asdict(load_config(str(ROOT / "config.yaml")))

    def save_preferences(self, values):
        cfg = asdict(settings(values))
        cfg.pop("debug", None)
        cfg.update({k: values[k] for k in ("manual", "host", "port")})
        HOME.mkdir(parents=True, exist_ok=True)
        PREFS.write_text(json.dumps(cfg), encoding="utf8")

        log.info("已更新参数 · %.2f m/s · 间隔 %.2f s · %s", cfg["speed"], cfg["dt"],
                 "手动隧道" if values["manual"] else "USB 隧道")

    def list_routes(self):
        return sorted((p.name for p in route_directory().iterdir()
                       if p.suffix.lower() == ".txt" and p.is_file() and not p.is_symlink()),
                      key=str.casefold)

    def route_sources(self):
        try:
            catalog = json.loads((ROUTES / "catalog.json").read_text(encoding="utf8"))
            return catalog if isinstance(catalog, dict) else {}
        except (OSError, ValueError):
            return {}

    def show_routes(self):
        os.startfile(str(route_directory()))

    def open_route(self, name):
        if name not in self.list_routes():
            raise ValueError("路线不存在，请刷新列表")
        try:
            route = load_route(route_directory() / name)
            if len(route) < 2:
                raise ValueError("路线点不足")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            log.exception("读取路线失败 · %s", name)
            raise ValueError(f"无法读取 {name}，请检查路线格式") from exc
        log.info("已载入 %s · %d 个路线点", name, len(route))
        return route

    def save_route(self, points):
        convert_points(points)
        result = window.create_file_dialog(webview.FileDialog.SAVE,
                    directory=str(route_directory()), save_filename="route.txt",
                    file_types=("Route (*.txt)",))
        if result:
            path = Path(result if isinstance(result, str) else result[0])
            if path.suffix.lower() != ".txt":
                raise ValueError("请使用 .txt 扩展名")
            path.write_text(",\n".join(map(json.dumps, points)), encoding="utf8")
            log.info("已保存 %s", path.name)
            return path.name if path.parent == ROUTES else True

    def detect(self):
        from checks import inspect_device
        log.info("开始检查设备和开发环境")
        try:
            rows = inspect_device()
        except Exception:
            log.exception("连接检查未完成")
            raise
        for name, row in rows.items():
            level = logging.WARNING if row["ok"] is False else logging.DEBUG
            log.log(level, "%s · %s", name, row["detail"])
        return rows

    def start(self, action, values, points):
        cfg = settings(values) if action == "run" else Config()
        if action not in ("mount", "run", "recover", "reset", "developer"):
            raise ValueError("未知操作")
        route = convert_points(points) if action == "run" else []
        if action == "run":
            from geo_utils import haversine_distance
            distance = sum(haversine_distance(a["lng"], a["lat"], b["lng"], b["lat"])
                           for a, b in zip(route, route[1:] + route[:1]))
            if not distance:
                raise ValueError("请先绘制或选择路线")
            if distance * (1/cfg.speed + cfg.speed_variation/1000) / cfg.dt > 500000:
                raise ValueError("单圈采样点过多，请检查路线、速度和间隔")
            log.info("路线 · %d 点 · %.0f m · %.2f m/s · 间隔 %.2f s", len(route), distance, cfg.speed, cfg.dt)
        with self._lock:
            if self._worker:
                raise RuntimeError("请先停止当前任务")
            self._action = action
            if action == "run":
                self._run_stats = None
            self._developer_result = None
            self._progress = self._serial = None
            self._cancel.clear()
            self._state = "准备中"
            self._attempt += 1
            self._failure = None
            log.info("开始任务 · %s", action)
            self._worker = threading.Thread(target=self._run, args=(action, cfg, values, route))
            self._heartbeat = time.monotonic()
            self._worker.start()
            threading.Thread(target=self._watch_ui, args=(self._worker,), daemon=True).start()

    def _run(self, *args):
        try:
            asyncio.run(self._execute(*args))
            self._state = "已停止" if self._cancel.is_set() else "已完成"
        except asyncio.CancelledError:
            self._state = "已停止"
        except Exception as exc:
            self._state = "操作失败"
            detail = str(exc) or type(exc).__name__
            if "DeviceLocked" in detail:
                detail = "设备已锁定，请解锁并保持亮屏后重试"
            if isinstance(exc, TimeoutError):
                detail = "操作超时，请检查连接并重试"
            self._failure = dict(id=self._attempt, detail=detail)
            log.exception("%s · %s", args[0], detail)
        finally:
            log.info("任务结束 · %s · %s", args[0], self._state)
            with self._lock:
                self._worker = self._loop = self._task = None
                self._progress = self._serial = None

    async def _execute(self, action, cfg, values, route):
        self._loop = asyncio.get_running_loop()
        self._task = asyncio.current_task()
        if self._cancel.is_set():
            return
        if action == "developer":
            from checks import request_developer_mode
            self._state = "正在请求开启开发者模式"
            async with asyncio.timeout(25):
                self._developer_result = await request_developer_mode()
            log.info(self._developer_result)
            return
        if action == "mount":
            from image_mount import mount
            self._state = "挂载镜像中"
            try:
                async with asyncio.timeout(240):
                    await mount(self._report, self._cancel)
            except TimeoutError:
                self._cancel.set()
                raise
            if self._progress:
                log.info(self._progress["phase"])
            return
        from pymobiledevice3.remote.userspace_tunnel import UserspaceRsdTunnel
        from pymobiledevice3.remote.remote_service_discovery import RemoteServiceDiscoveryService
        from pymobiledevice3.services.dvt.instruments.dvt_provider import DvtProvider
        from pymobiledevice3.services.dvt.instruments.location_simulation import LocationSimulation
        async with AsyncExitStack() as stack:
            self._state = "连接设备中"
            async with asyncio.timeout(cfg.tunnel_timeout):
                if values.get("manual") and action == "run":
                    connection = RemoteServiceDiscoveryService((values["host"].strip(), int(values["port"])))
                else:
                    from pymobiledevice3.usbmux import list_devices
                    devices = [d for d in await list_devices() if d.connection_type == "USB"]
                    if len(devices) != 1:
                        raise RuntimeError("请连接一台 USB 设备")
                    self._serial = devices[0].serial
                    connection = UserspaceRsdTunnel(serial=self._serial, autopair=False,
                                                    remotepairing_fallback=False)
                log.debug("建立 %s 连接 · 超时 %g s", "手动 RSD" if values.get("manual") and action == "run" else "USB", cfg.tunnel_timeout)
                rsd = await stack.enter_async_context(connection)
                log.debug("隧道已连接，正在初始化开发者服务")
                dvt = await stack.enter_async_context(DvtProvider(rsd))
                channel = await stack.enter_async_context(LocationSimulation(dvt))
            log.info("定位服务已连接")
            identity = hashlib.sha256(rsd.udid.encode()).hexdigest()
            async def check_connection():
                # A response on the same transport checks connectivity, not GPS accuracy.
                from pymobiledevice3.services.dvt.instruments.device_info import DeviceInfo
                async with DeviceInfo(dvt) as info:
                    await info.mach_time_info()

            await self._stream(action, route, cfg, channel, identity, check_connection)

    async def _stream(self, action, route, cfg, channel, identity, check_connection=None):
        from simulation import LocationSimulator
        if action == "recover" or (action == "reset" and RECOVERY.exists()):
            if not RECOVERY.exists() or RECOVERY.read_text() != identity:
                raise RuntimeError("请连接上次运行的原设备")
        else:
            if RECOVERY.exists():
                raise RuntimeError("请先恢复上次设备的定位")
            HOME.mkdir(parents=True, exist_ok=True)
            with RECOVERY.open("x") as marker:
                marker.write(identity)
        completed = False
        try:
            if action == "run":
                self._state = "运行中"
                def update(lap, fraction, speed):
                    with self._lock:
                        if self._started is None:
                            self._started = time.monotonic()
                        self._run_stats = dict(lap=lap, target=cfg.laps, fraction=fraction, speed=speed)

                await LocationSimulator(channel).run_laps(
                    route, cfg.speed, cfg.speed_variation, cfg.dt, cfg.route_deviation,
                    cfg.route_segments, cfg.laps, update)
                completed = True
        finally:
            with self._lock:
                if self._started is not None:
                    self._run_stats = dict(self._run_stats, elapsed=time.monotonic() - self._started)
                    self._started = None
                if completed and not self._cancel.is_set():
                    self._release = asyncio.Event()
                    self._state = "已停在终点"
            if self._release is not None:
                log.info("已停在终点，等待恢复实际定位")
                try:
                    await self._release.wait()
                finally:
                    # Disconnect/exit while holding keeps the original-device marker.
                    with self._lock:
                        self._release = None
            self._task = None
            self._state = "清除定位中"
            # stopLocationSimulation is fire-and-forget. Keep DVT open and
            # repeat after the last simulated point has had time to settle.
            async with asyncio.timeout(7):
                try:
                    await asyncio.wait_for(channel.clear(), 2)
                except (OSError, asyncio.IncompleteReadError):
                    log.warning("首次清除定位未完成，正在重试")
                await asyncio.sleep(0.8)
                await channel.clear()
                if check_connection:
                    await check_connection()
                await asyncio.sleep(1.2)
            RECOVERY.unlink(missing_ok=True)
            log.info("已发送清除定位指令，请在手机地图核实")

    def release_location(self):
        with self._lock:
            if self._release is None:
                raise RuntimeError("当前未停在终点")
            self._loop.call_soon_threadsafe(self._release.set)

    def stop(self):
        with self._lock:
            if not self._worker or self._cancel.is_set():
                return
            self._cancel.set()
            self._state = "正在停止"
            task, loop = self._task, self._loop
            if task and loop and not loop.is_closed():
                def cancel_if_active():
                    if self._task is task:
                        task.cancel()
                loop.call_soon_threadsafe(cancel_if_active)

    def _close(self):
        worker = self._worker
        self.stop()
        if worker:
            worker.join(8)
            if worker.is_alive():
                log.warning("仍在断开设备，请稍后再关闭窗口")
                return False


def main():
    global window
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")
    if sys.stdout is None:
        sys.stdout = sys.stderr
    logging.basicConfig(handlers=[messages], level=logging.INFO)
    logging.getLogger("pymobiledevice3.restore.tss").setLevel(logging.WARNING)
    log.setLevel(logging.DEBUG)
    log.info("RealRun USB 已启动")
    api = Desktop()
    with ThreadingHTTPServer(("127.0.0.1", 0), EditorHandler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        window = webview.create_window("RealRunUSB", f"http://127.0.0.1:{server.server_port}/",
                                       js_api=api, width=1240, height=860, min_size=(960, 690))
        window.events.closing += api._close
        try:
            webview.start(icon=str(ROOT / "RealRunUSB.ico"))
        finally:
            api._close()
            server.shutdown()


if __name__ == "__main__":
    main()
