import asyncio
import hashlib
import tempfile
import threading
import unittest
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import checks
import image_mount as ddi
import main
from main import Config, Desktop, settings

USB = SimpleNamespace(connection_type="USB", serial="example")


class Checks(unittest.TestCase):
    def test_route_catalog(self):
        api = Desktop()
        sources = api.route_sources()
        self.assertTrue(sources)
        self.assertEqual(len({name.split("-")[0] for name in sources}), 39)
        self.assertIn("南开大学-八里台校区-操场1.txt", sources)
        self.assertNotIn("示例路线.txt", api.list_routes())
        for name in sources:
            with self.subTest(name=name):
                self.assertRegex(name, r"^[^-]+-[^-]+-操场[1-9][0-9]*\.txt$")
                points = main.load_route(main.ROUTES / name)
                self.assertGreaterEqual(len(points), 8)
                self.assertEqual(len({(p["lng"],p["lat"]) for p in points}), len(points))

    def test_library_and_tunnel(self):
        api = Desktop()
        with tempfile.TemporaryDirectory() as temp, patch.object(main, "ROUTES", Path(temp)/"routes"):
            self.assertEqual(api.list_routes(), [])
            path = main.ROUTES / "中文.txt"
            with patch.object(main, "window") as window:
                window.create_file_dialog.return_value = str(path)
                points = [dict(lng=x, lat=39, crs="WGS84") for x in [116, 117]]
                self.assertEqual(api.save_route(points), path.name)
                self.assertEqual(window.create_file_dialog.call_args.kwargs["directory"], str(main.ROUTES))
            self.assertEqual(api.list_routes(), [path.name])
            self.assertEqual(api.open_route(path.name)[0]["lng"], 116)
            with self.assertRaises(ValueError):
                api.open_route("../route.txt")
            path.write_text("invalid")
            with self.assertLogs("realrun", "ERROR"), self.assertRaises(ValueError):
                api.open_route(path.name)
        values = dict(asdict(Config()), host="", port="abc", manual=False)
        settings(values)
        with self.assertRaises(ValueError):
            settings(dict(values, manual=True))

    @patch("checks.list_devices", return_value=[])
    def test_disconnected(self, devices):
        rows = checks.inspect_device()
        self.assertFalse(rows["设备数量"]["ok"])
        self.assertIsNone(rows["开发者模式"]["ok"])

    @patch("checks.MobileImageMounterService")
    @patch("checks.create_using_usbmux")
    @patch("checks.list_devices", return_value=[USB])
    def test_device(self, devices, connect, mount):
        phone = connect.return_value.__aenter__.return_value
        phone.product_version = "18.7"
        phone.paired = False
        self.assertIsNone(checks.inspect_device()["开发者模式"]["ok"])
        phone.paired = True
        service = mount.return_value.__aenter__.return_value
        service.is_image_mounted.return_value = False
        service.query_developer_mode_status.side_effect = OSError
        for value in (True, False, None):
            phone.get_value.return_value = value
            rows = checks.inspect_device()
            self.assertIs(rows["开发者模式"]["ok"], value)
            self.assertFalse(rows["开发者镜像"]["ok"])
        self.assertFalse(connect.call_args.kwargs["autopair"])

    def test_unresponsive_gui_stops_worker(self):
        api = Desktop()
        api._worker = MagicMock()
        api._heartbeat = -60
        api._watch_ui(api._worker)
        self.assertTrue(api._cancel.is_set())

    def test_progress_separates_download_and_mount(self):
        api = Desktop()
        api._report("下载", 4, 4)
        api._report("传输到设备")
        self.assertEqual(api.status()["progress"], dict(phase="传输到设备", done=4, total=4))

    def test_validation(self):
        for key in ("speed", "dt", "route_segments", "tunnel_timeout"):
            with self.assertRaises(ValueError):
                settings({**asdict(Config()), key: 0})

    @patch("pymobiledevice3.usbmux.list_devices", side_effect=[[], [USB], [USB], [], [USB]])
    def test_hotplug(self, devices):
        api = Desktop()
        self.assertTrue(api.usb_changed())
        self.assertTrue(api.usb_changed())
        self.assertFalse(api.usb_changed())
        api._worker = object()
        api._serial = USB.serial
        self.assertTrue(api.usb_changed())
        self.assertTrue(api._cancel.is_set())
        self.assertTrue(api.usb_changed())


class Downloads(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        spec = (4, hashlib.sha256(b"data").hexdigest())
        files = patch.object(ddi, "FILES", {"image": spec})
        files.start()
        self.addCleanup(files.stop)
        self.cancel = threading.Event()
        self.report = MagicMock()

    def fetch(self):
        return ddi.fetch(self.folder, self.report, self.cancel)

    @patch("image_mount.requests.get")
    def test_retry_progress_cache(self, get):
        response = get.return_value.__enter__.return_value
        response.iter_content.side_effect = [[b"fail"], [b"da", b"ta"]]
        self.fetch()
        self.assertTrue(any(c.args[1:] == (2, 4) for c in self.report.call_args_list))
        self.fetch()
        self.assertEqual(get.call_count, 2)
        self.assertIn("cdn.jsdelivr.net/gh/", get.call_args_list[0].args[0])
        self.assertIn("raw.githubusercontent.com/", get.call_args_list[1].args[0])
        self.assertEqual((self.folder/"image").read_bytes(), b"data")

    @patch("image_mount.requests.get")
    def test_cancel_no_partial_cache(self, get):
        def stream(size):
            yield b"da"
            self.cancel.set()
            yield b"ta"
        get.return_value.__enter__.return_value.iter_content.side_effect = stream
        with self.assertRaises(asyncio.CancelledError):
            self.fetch()
        self.assertFalse(list(self.folder.iterdir()))

    @patch("image_mount.requests.get")
    def test_repair_bad_cache(self, get):
        (self.folder/"image").write_bytes(b"xxxx")
        get.return_value.__enter__.return_value.iter_content.return_value = [b"data"]
        self.fetch()
        self.assertEqual((self.folder/"image").read_bytes(), b"data")

    @patch("image_mount.requests.post")
    def test_tls(self, post):
        post.return_value.status_code = 200
        post.return_value.content = b"MESSAGE=SUCCESS"
        ddi.AppleHTTPS.post("", {}, b"mock", False)
        self.assertTrue(post.call_args.args[0].startswith("https://gs.apple.com/"))
        self.assertTrue(Path(post.call_args.kwargs["verify"]).is_file())


class Lifecycle(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.marker = Path(folder.name)/"pending"
        for name, path in [("HOME", self.marker.parent), ("RECOVERY", self.marker)]:
            p = patch.object(main, name, path)
            p.start()
            self.addCleanup(p.stop)

    @patch("simulation.LocationSimulator.run_laps")
    async def test_cancel(self, run):
        entered = asyncio.Event()

        async def block(*args):
            entered.set()
            await asyncio.sleep(60)

        run.side_effect = block
        channel = AsyncMock()
        task = asyncio.create_task(Desktop()._stream("run", [], Config(), channel, "phone"))
        await asyncio.wait_for(entered.wait(), 2)
        self.assertTrue(self.marker.exists())
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertEqual(channel.clear.await_count, 2)
        self.assertFalse(self.marker.exists())

    async def test_lap_goal_holds_until_release(self):
        api, channel = Desktop(), AsyncMock()
        route = [dict(lat=30, lng=110), dict(lat=30.000001, lng=110)]
        cfg = Config(laps=2, dt=0.02, speed_variation=0, route_deviation=0)
        api._loop = asyncio.get_running_loop()
        task = asyncio.create_task(api._stream("run", route, cfg, channel, "phone"))
        async with asyncio.timeout(3):
            while not api.status()["holding"]:
                await asyncio.sleep(.01)
        channel.clear.assert_not_awaited()
        self.assertTrue(self.marker.exists())
        stats = api.status()["run_stats"]
        self.assertEqual((stats["lap"], stats["target"], stats["fraction"]), (2, 2, 1))
        self.assertGreater(stats["elapsed"], 0)
        self.assertEqual(stats, api.status()["run_stats"])
        self.assertEqual(channel.set.await_count, 5)
        channel.set.assert_awaited_with(30, 110)
        api.release_location()
        await asyncio.wait_for(task, 5)
        self.assertFalse(api.status()["holding"])
        self.assertEqual(channel.clear.await_count, 2)
        self.assertFalse(self.marker.exists())

    @patch("simulation.LocationSimulator.run_laps")
    async def test_exit_while_holding_keeps_recovery(self, run):
        api, channel = Desktop(), AsyncMock()
        task = asyncio.create_task(api._stream("run", [], Config(), channel, "phone"))
        await asyncio.sleep(0)
        self.assertTrue(api.status()["holding"])
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertTrue(self.marker.exists())
        channel.clear.assert_not_awaited()
        self.assertFalse(api.status()["holding"])

    def test_lap_limits(self):
        for n in (0, 1, 9999):
            self.assertEqual(settings(asdict(Config(laps=n))).laps, n)
        for n in (-1, 0.5, 10000, True):
            with self.assertRaises(ValueError):
                settings(asdict(Config(laps=n)))

    async def test_manual_reset_without_pending_marker(self):
        api, channel, probe = Desktop(), AsyncMock(), AsyncMock()
        channel.clear.side_effect = [TimeoutError(), None]
        await api._stream("reset", [], Config(), channel, "phone", probe)
        self.assertEqual(channel.clear.await_count, 2)
        probe.assert_awaited_once()
        channel.set.assert_not_called()
        self.assertFalse(self.marker.exists())

    async def test_lost_connection_after_clear(self):
        api, channel = Desktop(), AsyncMock()
        with self.assertRaises(ConnectionError):
            await api._stream("reset", [], Config(), channel, "phone", AsyncMock(side_effect=ConnectionError))
        self.assertTrue(self.marker.exists())
        with self.assertRaises(RuntimeError):
            await api._stream("reset", [], Config(), channel, "other")

    async def test_failed_clear_and_recovery(self):
        self.marker.write_text("phone")
        channel = AsyncMock()
        api = Desktop()
        with self.assertRaises(RuntimeError):
            await api._stream("recover", [], Config(), channel, "other")
        channel.clear.assert_not_awaited()
        channel.clear.side_effect = ConnectionError
        with self.assertRaises(ConnectionError):
            await api._stream("recover", [], Config(), channel, "phone")
        self.assertTrue(self.marker.exists())
        channel.clear.side_effect = None
        await api._stream("recover", [], Config(), channel, "phone")
        self.assertFalse(self.marker.exists())

    @patch("image_mount.ProgressMounter")
    @patch("image_mount.create_using_usbmux")
    @patch("image_mount.single_usb", return_value="phone")
    @patch("image_mount.fetch", return_value=(1, 2, 3))
    async def test_mount_and_confirm(self, fetch, usb, connect, mounter):
        phone = connect.return_value.__aenter__.return_value
        phone.product_version = "18.7"
        phone.paired = True
        phone.get_developer_mode_status.return_value = True
        service = mounter.return_value.__aenter__.return_value
        service.is_image_mounted.side_effect = [False, True]
        await ddi.mount(MagicMock(), threading.Event())
        service.mount.assert_awaited_once_with(1, 2, 3)
        self.assertEqual(service.is_image_mounted.await_count, 2)


class DeveloperMode(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.devices = self.enterContext(patch("checks.list_devices", return_value=[USB]))
        self.connect = self.enterContext(patch("checks.create_using_usbmux"))
        self.phone = self.connect.return_value.__aenter__.return_value
        self.phone.paired = True
        self.phone.get_developer_mode_status.return_value = False
        self.service = self.enterContext(patch("pymobiledevice3.services.amfi.AmfiService", autospec=True)).return_value

    async def test_no_unique_device(self):
        for devices in ([], [USB, USB]):
            self.devices.return_value = devices
            with self.assertRaises(RuntimeError):
                await checks.request_developer_mode()
        self.connect.assert_not_called()

    async def test_trust_required(self):
        self.phone.paired = False
        with self.assertRaises(RuntimeError):
            await checks.request_developer_mode()
        self.assertFalse(self.connect.call_args.kwargs["autopair"])
        self.service.enable_developer_mode.assert_not_called()

    async def test_enabled(self):
        self.phone.get_developer_mode_status.return_value = True
        self.assertIn("已开启", await checks.request_developer_mode())
        self.service.enable_developer_mode.assert_not_called()

    async def test_request(self):
        app = Desktop()
        await app._execute("developer", Config(), {}, [])
        self.assertIn("请求已发送", app.status()["developer_result"])
        self.service.enable_developer_mode.assert_awaited_once_with(enable_post_restart=False)

    async def test_passcode(self):
        from pymobiledevice3.exceptions import DeviceHasPasscodeSetError
        self.service.enable_developer_mode.side_effect = DeviceHasPasscodeSetError()
        self.assertIn("隐私与安全性", await checks.request_developer_mode())
        self.service.reveal_developer_mode_option_in_ui.assert_awaited_once()
