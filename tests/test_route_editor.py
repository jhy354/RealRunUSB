"""Run from the repo root with Chrome installed:
python -m pip install playwright
python -m unittest discover -s tests -v
"""

import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

from geo_utils import bd09_to_wgs84
from route import interpolate_route, load_route


ROOT = Path(__file__).resolve().parents[1]


class RouteEditorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        cls.browser = driver.chromium.launch(channel="chrome")
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page(offline=True)
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(5000)
        self.page.goto((ROOT / "route_editor.html").as_uri())

    def test_download_and_load(self):
        self.page.fill("#points", "116.31,40.016\n\n116.312，40.015")
        with self.page.expect_download() as download:
            self.page.click("#save")
        self.assertEqual(download.value.suggested_filename, "route.txt")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "route.txt"
            download.value.save_as(path)
            route = load_route(str(path))
        expected = [bd09_to_wgs84(116.31, 40.016), bd09_to_wgs84(116.312, 40.015)]
        self.assertEqual([(p["lng"], p["lat"]) for p in route], expected)
        self.assertGreater(len(interpolate_route(route, 3.3)), 2)

    def test_invalid_or_incomplete_route(self):
        for text in ("", "116,40", "116,40\n116,40", "116,40\n181,40",
                     "116,40\n117,91", "116,40\n117,", "116,40\nNaN,40",
                     "116,40\n117,,41"):
            with self.subTest(text=text):
                self.page.fill("#points", text)
                self.assertTrue(self.page.is_disabled("#save"))

    def test_baidu_clicks_with_mock_sdk(self):
        page = self.page
        page.route("https://api.map.baidu.com/**", lambda route: route.fulfill(
            content_type="application/javascript", body="""
            window.BMapGL = {
                Map: class {
                    centerAndZoom() {}
                    enableScrollWheelZoom() {}
                    disableDoubleClickZoom() {}
                    addEventListener(name, fn) { window.pick = fn; }
                    clearOverlays() { window.layers = []; }
                    addOverlay(layer) { layers.push(layer); }
                },
                Point: class { constructor(lng, lat) { Object.assign(this, {lng, lat}); } },
                Marker: class {},
                Polyline: class {}
            };
            initBaidu();
            """))
        page.click("#online")
        page.fill("#ak", "test-only")
        page.click("#load")
        page.locator("#search").wait_for()
        for lng in (116.31, 116.32, 116.33):
            page.evaluate("lng => pick({latlng:{lng, lat:40}})", lng)
        self.assertEqual(page.evaluate("layers.length"), 4)
        page.click("#undo")
        self.assertEqual(page.evaluate("layers.length"), 3)
        page.click("#offline")
        self.assertEqual(page.input_value("#points").splitlines(),
                         ["116.3100000,40.0000000", "116.3200000,40.0000000"])
        self.assertTrue(page.is_enabled("#save"))

    def test_draw_and_undo(self):
        page = self.page
        canvas = page.locator("#map")
        page.set_input_files("#image", {
            "name": "map.png", "mimeType": "image/png", "buffer": canvas.screenshot()
        })
        page.get_by_text("请点击参考点 A", exact=False).wait_for()
        page.fill("#a", "116.310,40.017")
        page.fill("#b", "116.314,40.013")
        canvas.click(position={"x": 50, "y": 50})
        canvas.click(position={"x": 50, "y": 250})
        self.assertIn("间距", page.inner_text("#error"))
        canvas.click(position={"x": 250, "y": 250})
        self.assertEqual(page.input_value("#points"), "")
        canvas.click(position={"x": 150, "y": 150})
        self.assertEqual(page.input_value("#points"), "116.3120000,40.0150000")
        canvas.click(position={"x": 200, "y": 200})
        self.assertTrue(page.is_enabled("#save"))
        page.click("#undo")
        self.assertTrue(page.is_disabled("#save"))
        page.click("#reset")
        self.assertTrue(page.is_enabled("#a"))
        self.assertEqual(page.input_value("#points"), "116.3120000,40.0150000")
