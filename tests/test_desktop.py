import unittest
from unittest.mock import MagicMock, patch, AsyncMock
from dataclasses import asdict
import asyncio

from checks import inspect_device
from main import Desktop, settings, Config


class Checks(unittest.TestCase):
    @patch("checks.list_devices", return_value=[])
    def test_disconnected(self, devices):
        rows = inspect_device()
        self.assertFalse(rows["设备数量"]["ok"])
        self.assertIsNone(rows["开发者模式"]["ok"])

    @patch("checks.MobileImageMounterService")
    @patch("checks.create_using_usbmux")
    @patch("checks.list_devices", return_value=[MagicMock(connection_type="USB")])
    def test_device(self, devices, connect, mount):
        phone = connect.return_value.__enter__.return_value
        phone.product_version = "18.7"
        phone.paired = False
        self.assertIsNone(inspect_device()["开发者模式"]["ok"])
        phone.paired = True
        service = mount.return_value.__enter__.return_value
        service.is_image_mounted.return_value = False
        service.query_developer_mode_status.side_effect = OSError
        for value in (True, False, None):
            phone.developer_mode_status = value
            rows = inspect_device()
            self.assertIs(rows["开发者模式"]["ok"], value)
            self.assertFalse(rows["开发者镜像"]["ok"])
        self.assertFalse(connect.call_args.kwargs["autopair"])

    def test_validation(self):
        for key in ("speed", "dt", "route_segments", "tunnel_timeout"):
            with self.assertRaises(ValueError):
                settings({**asdict(Config()), key: 0})


class Lifecycle(unittest.IsolatedAsyncioTestCase):
    @patch("main.stop_tunnel", new_callable=AsyncMock)
    @patch("main.start_tunnel", new_callable=AsyncMock)
    @patch("simulation.LocationSimulator")
    async def test_cancel(self, simulator, start, stop):
        start.return_value = ("child", "host", 1234)
        sim = simulator.return_value
        sim.connect = AsyncMock()
        sim.disconnect = AsyncMock()
        entered = asyncio.Event()

        async def run(*args):
            entered.set()
            await asyncio.sleep(60)

        sim.run_forever = run
        task = asyncio.create_task(Desktop()._execute("run", Config(), {}, []))
        await asyncio.wait_for(entered.wait(), 2)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        sim.disconnect.assert_awaited_once()
        stop.assert_awaited_once_with("child")
