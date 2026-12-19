"""No device, Apple signing request or privileged network changes needed."""
import asyncio
import os
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from pymobiledevice3.remote.remote_service_discovery import RemoteServiceDiscoveryService
from pymobiledevice3.services import cryptexd
from pymobiledevice3.services.mobile_image_mounter import PersonalizedImageMounter

import image_mount as ddi


class Versions(unittest.TestCase):
    def test_boundaries(self):
        for version, expected in [("17.3.1", None), ("17.4", "Personalized"),
                                  ("18.7", "Personalized"), ("26.4", "Personalized"),
                                  ("26.9", "Personalized"), ("27", "Cryptex"),
                                  ("27.2.1", "Cryptex"), ("28.0", None)]:
            with self.subTest(version=version):
                self.assertEqual(ddi.image_kind(version), expected)


class CryptexTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        def stub(target, **kwargs):
            mocked = patch(target, **kwargs)
            self.addCleanup(mocked.stop)
            return mocked.start()

        self.rsd = RemoteServiceDiscoveryService(("::1", 1))
        self.rsd.udid = "device"
        self.rsd.peer_info = {
            "Properties": {"OSVersion": "27.1"},
            "Services": {cryptexd.CryptexdService.SERVICE_NAME:
                         {"Properties": {"Features": ["CryptexInstall"]}}}
        }
        self.usb = stub("image_mount.single_usb", return_value="device")
        phone = stub("image_mount.create_using_usbmux").return_value.__aenter__.return_value
        phone.paired = True
        phone.product_version = "27.1"
        phone.get_developer_mode_status.return_value = True
        self.phone = phone
        self.initial = stub("image_mount.ProgressMounter").return_value.__aenter__.return_value
        self.initial.is_image_mounted.return_value = False
        self.tunnel = stub("image_mount.UserspaceRsdTunnel")
        self.session = self.tunnel.return_value
        self.session.__aenter__.return_value = self.rsd
        self.probe = stub("image_mount.PersonalizedImageMounter").return_value.__aenter__.return_value
        self.probe.is_image_mounted.side_effect = [False, True]
        self.folder = Path(os.environ.get("REALRUN_DDI_TEST_DIR", "mock-cache"))
        stub("image_mount.get_home_folder", return_value=self.folder.parent)
        self.fetch = stub("image_mount.fetch")
        if "REALRUN_DDI_TEST_DIR" in os.environ:
            self.assertEqual(self.folder.name, "Xcode_iOS_DDI_Cryptex")
            self.fetch.side_effect = lambda folder, *a, **kw: self.assertTrue(all(
                ddi.valid(folder/name, *spec) for name, spec in ddi.CRYPTEX_FILES.items()))
        else:
            assets = SimpleNamespace(build_identity={}, nonce_domain=4, image=b"test", trustcache=b"",
                                     info=b"", volumehash=b"", cryptex1_properties={})
            stub("image_mount.load_cryptex1_assets", return_value=assets)
            stub("pymobiledevice3.services.cryptexd.load_cryptex1_assets", return_value=assets)
        # Run the library's actual auto_install_ddi orchestration. Stub device I/O and TSS.
        service = "pymobiledevice3.services.cryptexd.CryptexdService."
        self.installed = SimpleNamespace(identifier=cryptexd.DDI_CRYPTEX_IDENTIFIER, version="1")
        self.inventory = stub(service+"copy_installed", side_effect=[[], [self.installed]])
        stub(service+"_ddi_mounted_by_image_mounter", return_value=False)
        stub(service+"read_personalization_identifiers", return_value={})
        stub(service+"cryptex_nonce", return_value=b"")
        self.install = stub(service+"install")
        self.sign = stub("pymobiledevice3.services.cryptexd.TSSRequest").return_value
        self.sign.send_receive = AsyncMock(return_value={"Cryptex1,Ticket": b"test"})
        self.report = MagicMock()
        self.cancel = threading.Event()
        self.original = ddi.tss.requests

    def tearDown(self):
        self.assertIs(ddi.tss.requests, self.original)

    async def run_mount(self):
        await ddi.mount(self.report, self.cancel)

    async def test_success(self):
        await self.run_mount()
        self.assertTrue(self.fetch.call_args.kwargs["cryptex"])
        self.tunnel.assert_called_once_with(serial="device", autopair=False, remotepairing_fallback=False)
        self.install.assert_awaited_once()
        self.assertEqual(self.probe.is_image_mounted.await_count, 2)
        self.session.__aexit__.assert_awaited_once()
        self.initial.mount.assert_not_awaited()

    async def test_empty_signature_but_mounted(self):
        service = PersonalizedImageMounter(self.rsd)
        service._send_recv = AsyncMock(side_effect=[
            {"ImageSignature": []}, {"EntryList": [{"DiskImageType": "Personalized"}]}])
        self.initial.is_image_mounted.return_value = await service.is_image_mounted("Personalized")
        await self.run_mount()
        self.fetch.assert_not_called()
        self.tunnel.assert_not_called()

    async def test_disabled_developer_mode(self):
        self.phone.get_developer_mode_status.return_value = False
        with self.assertRaisesRegex(RuntimeError, "开发者模式"):
            await self.run_mount()
        self.fetch.assert_not_called()

    async def test_device_swap(self):
        self.usb.side_effect = ["device", "other"]
        with self.assertRaisesRegex(RuntimeError, "设备已变更"):
            await self.run_mount()
        self.tunnel.assert_not_called()

    async def test_wrong_tunnel_device(self):
        self.rsd.udid = "other"
        with self.assertRaisesRegex(RuntimeError, "不匹配"):
            await self.run_mount()
        self.install.assert_not_awaited()
        self.session.__aexit__.assert_awaited_once()

    async def test_cancel_during_download(self):
        self.fetch.side_effect = lambda *a, **kw: self.cancel.set()
        with self.assertRaises(asyncio.CancelledError):
            await self.run_mount()
        self.tunnel.assert_not_called()

    async def test_missing_service_no_fallback(self):
        self.rsd.peer_info["Services"].clear()
        with self.assertRaisesRegex(RuntimeError, "未提供"):
            await self.run_mount()
        self.initial.mount.assert_not_awaited()
        self.session.__aexit__.assert_awaited_once()

    async def test_installed_but_unmounted(self):
        self.inventory.side_effect = [[self.installed]]
        with self.assertRaisesRegex(RuntimeError, "未挂载"):
            await self.run_mount()
        self.install.assert_not_awaited()
        self.sign.send_receive.assert_not_awaited()

    async def test_signing_failure(self):
        self.sign.send_receive.side_effect = ConnectionError("TSS")
        with self.assertRaises(ConnectionError):
            await self.run_mount()
        self.install.assert_not_awaited()
        self.session.__aexit__.assert_awaited_once()

    async def test_cancel_install(self):
        self.install.side_effect = asyncio.CancelledError
        with self.assertRaises(asyncio.CancelledError):
            await self.run_mount()
        self.session.__aexit__.assert_awaited_once()

    @patch("image_mount.asyncio.sleep", new_callable=AsyncMock)
    async def test_unconfirmed_install(self, sleep):
        self.probe.is_image_mounted.side_effect = None
        self.probe.is_image_mounted.return_value = False
        with self.assertRaisesRegex(RuntimeError, "未确认"):
            await self.run_mount()
        self.assertEqual(sleep.await_count, 3)
        self.session.__aexit__.assert_awaited_once()
