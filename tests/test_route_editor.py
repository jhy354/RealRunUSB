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

    def serve_desktop(self):
        page = self.page

        def serve(route):
            path = route.request.url.split("localhost/")[1] or "route_editor.html"
            route.fulfill(path=ROOT / path)

        page.route("http://localhost/**", serve)
        page.goto("http://localhost/")

    def test_bridge_precedes_tiles_and_controls_work_offline(self):
        page = self.page
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.add_init_script("""window.chrome.webview = {};""")
        self.serve_desktop()
        page.wait_for_timeout(100)
        self.assertEqual(page.locator("#osm img").count(), 0)
        page.evaluate("""() => {
          window.pywebview = {api:{
            preferences: async () => ({}),
            status: async () => ({state:'就绪',busy:false,lines:[]}),
            detect: async () => ({"USB 通信":{ok:true},"设备数量":{ok:false}}),
            usb_changed: async () => false,
            open_route: async () => [{lng:116,lat:40},{lng:116.002,lat:40}],
            save_route: async points => {window.saved = points; return true;}
          }};
          window.dispatchEvent(new Event("pywebviewready"));
        }""")
        page.wait_for_function("document.querySelector('#baseStatus').textContent.includes('暂不可用')")
        for button, dialog in (("prefs", "settings"), ("logs", "history"), ("detect", "checks")):
            page.click("#"+button)
            self.assertTrue(page.is_visible("#"+dialog))
            page.keyboard.press("Escape")
        page.click("#open")
        page.click("#save")
        self.assertEqual(page.evaluate("window.saved[0].crs"), "WGS84")
        self.assertEqual(page.evaluate("window.saved.length"), 2)
        self.assertFalse(errors)

    def test_backup_and_grid_keep_wgs84_draft(self):
        page = self.page
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route("https://ows.terrestris.de/**", lambda r: r.fulfill(
            content_type="image/svg+xml",
            body='<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"/>'))
        self.serve_desktop()
        page.wait_for_function("document.querySelector('#baseStatus').textContent.includes('terrestris · 已加载')")
        page.fill("#points", "116,40\n116.002,40")
        page.click("#fit")
        page.select_option("#source", "grid")
        page.fill("#place", "116.001,40")
        page.click("#search button")
        self.assertIn("已定位", page.inner_text("#status"))
        self.assertEqual(page.locator("#osm img").count(), 0)
        self.assertEqual(page.input_value("#points"), "116,40\n116.002,40")
        self.assertTrue(page.is_enabled("#save"))
        page.select_option("#source", "auto")
        page.wait_for_function("document.querySelector('#baseStatus').textContent.includes('terrestris · 已加载')")
        self.assertFalse(errors)

    def test_osm_clicks_and_export(self):
        page = self.page
        self.serve_desktop()
        for x in (100, 200, 300):
            page.locator("#osm").click(position={"x": x, "y": 120})
        page.click("#undo")
        draft = page.input_value("#points")
        self.assertEqual(len(draft.splitlines()), 2)
        page.click("#offline")
        self.assertEqual(page.input_value("#points"), "")
        page.click("#online")
        self.assertEqual(page.input_value("#points"), draft)
        with page.expect_download() as download:
            page.click("#save")
        route = load_route(download.value.path())
        self.assertEqual([[p["lng"], p["lat"]] for p in route],
                         [list(map(float, line.split(","))) for line in draft.splitlines()])
        self.assertLess(route[0]["lng"], route[1]["lng"])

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
