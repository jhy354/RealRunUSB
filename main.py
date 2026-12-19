"""Desktop entry point. Device work is isolated from the UI thread."""
import asyncio
import json
import logging
import math
import os
import subprocess
import sys
import threading
from collections import deque
from dataclasses import asdict
from http.server import ThreadingHTTPServer
from pathlib import Path

import webview
from config import Config, load_config
from route import load_route, convert_points
from route_editor import EditorHandler
from tunnel import start_tunnel, stop_tunnel

ROOT = Path(__file__).resolve().parent
HOME = Path(os.getenv("LOCALAPPDATA") or Path.home()) / "RealRun"
PREFS = HOME / "settings.json"
log = logging.getLogger("realrun")
window = None


class Messages(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = deque(maxlen=300)
        self.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%H:%M:%S"))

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
    cfg.debug = bool(values.get("debug"))
    return cfg


def choose(save=False, yaml=False):
    result = window.create_file_dialog(
        webview.FileDialog.SAVE if save else webview.FileDialog.OPEN,
        save_filename="route.txt" if save else "",
        file_types=("YAML (*.yaml;*.yml)",) if yaml else ("Route (*.txt)",))
    if result:
        return Path(result if isinstance(result, str) else result[0])


class Desktop:
    def __init__(self):
        self._lock = threading.Lock()
        self._worker = self._loop = self._task = None
        self._cancel = threading.Event()
        self._state = "就绪"

    def status(self):
        with self._lock:
            busy = self._worker is not None
            return dict(busy=busy, state=self._state, lines=list(messages.lines.copy()))

    def preferences(self):
        if PREFS.exists():
            return json.loads(PREFS.read_text(encoding="utf8"))
        return asdict(load_config(str(ROOT / "config.yaml")))

    def save_preferences(self, values):
        cfg = asdict(settings(values))
        cfg.update({k: values[k] for k in ("manual", "host", "port", "dark")})
        HOME.mkdir(parents=True, exist_ok=True)
        PREFS.write_text(json.dumps(cfg), encoding="utf8")

    def import_config(self):
        path = choose(yaml=True)
        if path:
            cfg = load_config(str(path))
            settings(asdict(cfg))
            route = path.parent / cfg.route_file
            return dict(config=asdict(cfg), points=load_route(route))

    def open_route(self, example=False):
        path = ROOT / "route.txt" if example else choose()
        if path:
            return load_route(path)

    def save_route(self, points):
        convert_points(points)
        path = choose(save=True)
        if path:
            path = path.with_suffix(".txt")
            path.write_text(",\n".join(map(json.dumps, points)), encoding="utf8")
            log.info("已保存 %s", path.name)
            return True

    def detect(self):
        from checks import inspect_device
        return inspect_device()

    def start(self, action, values, points):
        cfg = settings(values)
        if action not in ("mount", "run"):
            raise ValueError("未知操作")
        route = convert_points(points) if action == "run" else []
        if action == "run":
            from geo_utils import haversine_distance
            distance = sum(haversine_distance(a["lng"], a["lat"], b["lng"], b["lat"])
                           for a, b in zip(route, route[1:] + route[:1]))
            if not distance:
                raise ValueError("请先绘制或导入路线")
            if distance * (1/cfg.speed + cfg.speed_variation/1000) / cfg.dt > 500000:
                raise ValueError("单圈采样点过多，请检查路线、速度和间隔")
            if values.get("manual") and (not values["host"].strip() or
                                         not 1 <= int(values["port"]) <= 65535):
                raise ValueError("请检查手动隧道地址和端口")
        with self._lock:
            if self._worker:
                raise RuntimeError("请先停止当前任务")
            self._cancel.clear()
            self._state = "准备中"
            logging.getLogger().setLevel(logging.DEBUG if cfg.debug else logging.INFO)
            self._worker = threading.Thread(target=self._run, args=(action, cfg, values, route))
            self._worker.start()

    def _run(self, *args):
        try:
            asyncio.run(self._execute(*args))
            self._state = "已停止" if self._cancel.is_set() else "已完成"
        except asyncio.CancelledError:
            self._state = "已停止"
        except Exception as exc:
            self._state = "操作失败"
            log.error("%s", exc, exc_info=args[1].debug)
        finally:
            with self._lock:
                self._worker = self._loop = self._task = None

    async def _execute(self, action, cfg, values, route):
        self._loop = asyncio.get_running_loop()
        self._task = asyncio.current_task()
        if self._cancel.is_set():
            return
        if action == "mount":
            self._state = "挂载镜像中"
            child = await asyncio.create_subprocess_exec(
                sys.executable, "-m", "pymobiledevice3", "mounter", "auto-mount",
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            try:
                output, _ = await asyncio.wait_for(child.communicate(), 120)
                log.info(output.decode(errors="replace")[-1500:])
                if child.returncode:
                    raise RuntimeError("挂载失败，请检查 USB、驱动和开发者模式")
            finally:
                if child.returncode is None:
                    child.kill()
                    await child.wait()
            return
        from simulation import LocationSimulator
        proc = sim = None
        try:
            if values.get("manual"):
                host, port = values["host"].strip(), int(values["port"])
            else:
                self._state = "建立隧道中"
                proc, host, port = await start_tunnel(cfg.tunnel_timeout)
            self._state = "连接设备中"
            sim = LocationSimulator(host, port)
            await sim.connect()
            self._state = "运行中"
            await sim.run_forever(route, cfg.speed, cfg.speed_variation, cfg.dt,
                                  cfg.route_deviation, cfg.route_segments)
        finally:
            self._task = None
            try:
                if sim:
                    await sim.disconnect()
            finally:
                await stop_tunnel(proc)

    def stop(self):
        with self._lock:
            if not self._worker or self._cancel.is_set():
                return
            self._cancel.set()
            self._state = "正在停止"
            task, loop = self._task, self._loop
            if task and loop and not loop.is_closed():
                loop.call_soon_threadsafe(task.cancel)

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
    api = Desktop()
    with ThreadingHTTPServer(("127.0.0.1", 0), EditorHandler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        window = webview.create_window("RealRun", f"http://127.0.0.1:{server.server_port}/",
                                       js_api=api, width=1240, height=860, min_size=(960, 690))
        window.events.closing += api._close
        try:
            webview.start()
        finally:
            api._close()
            server.shutdown()


if __name__ == "__main__":
    main()
