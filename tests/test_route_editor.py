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
        self.page = self.browser.new_page(offline=True, locale="zh-CN")
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(5000)
        self.page.goto((ROOT / "route_editor.html").as_uri())

    def test_live_laps(self):
        self.serve_desktop()
        page = self.page
        page.evaluate("""() => {
          window.snapshot = {busy:false,lines:[]};
          window.pywebview = {api:{
            preferences: async () => ({manual:true}), list_routes: async () => ["test.txt"],
            open_route: async () => [{lng:116,lat:40},{lng:116.002,lat:40}],
            status: async () => snapshot,
            release_location: async () => Object.assign(snapshot,{busy:false,holding:false,state:"已完成"}),
            detect: async () => ({"USB 通信":{ok:true},"设备数量":{ok:false}}),
            usb_changed: async () => false,
            start: async (action,params) => {
              window.snapshot = {action,busy:true,state:"运行中",lines:[],
                run_stats:{lap:2,target:params.laps,fraction:0.5,elapsed:3661,speed:3.3}};
            }
          }};
          window.dispatchEvent(new Event("pywebviewready"));
        }""")
        page.click("#accept")
        page.fill("#routeSearch","test")
        page.press("#routeSearch","Enter")
        page.wait_for_function("!el('save').disabled")
        page.fill("#lapTarget","3")
        page.click("#go")
        page.wait_for_function("el('runBar').value === 0.5")
        self.assertEqual(page.inner_text("#runLaps"), "2 / 3")
        self.assertEqual(page.inner_text("#runTime"), "01:01:01")
        self.assertTrue(page.is_disabled("#lapTarget"))
        page.evaluate("Object.assign(snapshot.run_stats,{lap:3,fraction:1}); Object.assign(snapshot,{holding:true,state:'已停在终点'})")
        page.wait_for_selector("#runResult")
        self.assertEqual(page.inner_text("#runPercent"), "100%")
        self.assertIn("已停在终点",page.inner_text("#runResult"))
        self.assertTrue(page.is_hidden("#stop"))
        page.click("#resetLocation")
        page.wait_for_function("!el('lapTarget').disabled")
        page.fill("#lapTarget","0")
        page.click("#go")
        page.wait_for_function("el('runBar').value === 0.5")
        self.assertEqual(page.inner_text("#runLaps"), "2 / ∞")

    def test_developer_mode_confirmation(self):
        self.serve_desktop()
        page = self.page
        page.evaluate("""() => {
          window.requests = [];
          window.pywebview = {api:{
            preferences: async () => ({}), list_routes: async () => [],
            status: async () => ({busy:false,lines:[]}),
            detect: async () => ({"USB 通信":{ok:true},"设备数量":{ok:false}}),
            usb_changed: async () => false,
            start: async action => window.requests.push(action)
          }};
          window.dispatchEvent(new Event("pywebviewready"));
        }""")
        page.click("#accept")
        page.click("#detect")
        self.assertEqual(page.locator("#deviceActions button svg").count(), 3)
        self.assertEqual(page.locator("#deviceActions + #transfer").count(), 1)
        self.assertEqual(page.locator("#sidebar #mount").count(), 0)
        page.once("dialog", lambda dialog: dialog.dismiss())
        page.click("#developer")
        self.assertEqual(page.evaluate("window.requests"), [])
        page.once("dialog", lambda dialog: dialog.accept())
        page.click("#developer")
        self.assertEqual(page.evaluate("window.requests"), ["developer"])
        page.click("#mount")
        self.assertEqual(page.evaluate("window.requests"), ["developer", "mount"])

        page.click("#routes")
        page.once("dialog", lambda dialog: dialog.accept())
        page.click("#resetLocation")
        self.assertEqual(page.evaluate("window.requests"), ["developer", "mount", "reset"])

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
            list_routes: async () => ["南开大学-八里台校区-操场1.txt", "路线二.txt"],
            open_route: async () => [{lng:116,lat:40},{lng:116.002,lat:40}],
            save_route: async points => {window.saved = points; return '南开大学-八里台校区-操场1.txt';}
          }};
          window.dispatchEvent(new Event("pywebviewready"));
        }""")
        self.assertTrue(page.is_visible("#disclaimer"))
        page.keyboard.press("Escape")
        self.assertTrue(page.is_visible("#disclaimer"))
        page.click("#accept")
        page.wait_for_function("document.querySelector('#baseStatus').textContent.includes('暂不可用')")
        for button, dialog in (("prefs", "settings"), ("logs", "history"), ("detect", "checks")):
            page.click("#"+button)
            self.assertTrue(page.is_visible("#"+dialog))
            self.assertFalse(page.is_visible("#editor"))
            self.assertEqual(page.get_attribute("#"+button, "aria-pressed"), "true")
            self.assertEqual(page.locator("dialog[open]").count(), 0)
        page.click("#routes")
        self.assertTrue(page.is_visible("#editor"))
        self.assertEqual(page.locator("#report svg").count(), 2)
        self.assertFalse(page.is_visible("#state"))
        page.click("#prefs")
        self.assertTrue(page.is_disabled("#host"))
        self.assertTrue(page.is_disabled("#port"))
        page.check("#manual")
        self.assertTrue(page.is_enabled("#host"))
        self.assertTrue(page.is_enabled("#port"))
        page.click("#cancel")
        self.assertTrue(page.is_disabled("#port"))
        page.click("#routes")
        page.fill("#routeSearch", "不存在")
        self.assertIn("未找到",page.inner_text("#routeList"))
        page.fill("#routeSearch", "南开 八里台 １")
        self.assertEqual(page.locator("#routeList [role=option]").count(),1)
        page.press("#routeSearch", "Escape")
        self.assertEqual(page.input_value("#points"), "")
        page.fill("#routeSearch","南开")
        page.press("#routeSearch","Enter")
        page.wait_for_function("!el('save').disabled")
        page.click("#save")
        self.assertEqual(page.evaluate("window.saved[0].crs"), "WGS84")
        self.assertEqual(page.evaluate("window.saved.length"), 2)
        page.fill("#points", "115,39")
        page.once("dialog", lambda dialog: dialog.dismiss())
        page.click("#routeSearch")
        page.get_by_role("option",name="路线二").click()
        page.wait_for_function("!el('routeSearch').disabled")
        self.assertEqual(page.input_value("#points"), "115,39")
        self.assertEqual(page.input_value("#routeSearch"), "南开大学-八里台校区-操场1")
        self.assertFalse(errors)

    def test_failure_modal_once_per_attempt(self):
        page = self.page
        self.serve_desktop()
        page.clock.install()
        page.evaluate("""() => {
          window.pywebview = {api:{
            preferences: async () => ({}), list_routes: async () => [],
            status: async () => ({state:"操作失败",busy:false,action:"mount",
              failure:{id:window.attempt || 1,detail:"测试超时"},lines:["错误详情"]}),
            detect: async () => ({"USB 通信":{ok:true},"设备数量":{ok:false}}),
            usb_changed: async () => false
          }};
          window.dispatchEvent(new Event("pywebviewready"));
        }""")
        page.click("#accept")
        page.wait_for_selector("#failure[open]")
        self.assertIn("测试超时",page.inner_text("#failure"))
        self.assertFalse(page.is_visible("#state"))
        page.clock.fast_forward(9000)
        self.assertTrue(page.is_visible("#failure"))
        page.click("#dismiss")
        page.clock.fast_forward(9000)
        self.assertFalse(page.is_visible("#failure"))
        page.evaluate("window.attempt = 2")
        page.clock.fast_forward(1000)
        page.click("#failureLogs")
        page.wait_for_selector("#history")
        self.assertTrue(page.is_visible("#history"))
        self.assertIn("错误详情", page.inner_text("#lines"))

    def test_language_switch_and_system_default(self):
        page = self.page
        page.add_init_script("""window.pywebview = {api:{
          system_language:async()=>'en',
          preferences:async()=>({}),
          detect:async()=>({"USB 通信":{ok:true,detail:"Apple 设备服务可用"},
                             "设备数量":{ok:false,detail:"已连接 0 台，请只连接一台"}}),
          usb_changed:async()=>false,
          list_routes:async()=>["北京大学-燕园校区-操场1.txt"],
          open_route:async()=>[{lng:116,lat:40},{lng:116.002,lat:40}],
          status:async()=>({busy:false,lines:["开始检查设备和开发环境"]})
        }}""")
        self.serve_desktop()
        page.wait_for_selector("#disclaimer[open]")
        self.assertEqual(page.inner_text("#accept"), "I understand, continue")
        self.assertTrue(page.is_visible("#disclaimer .languagePicker svg"))
        page.select_option("#termsLanguage","zh")
        self.assertEqual(page.inner_text("#accept"), "我已了解，继续")
        page.click("#accept")
        page.click("#fold")
        self.assertTrue(page.is_visible("#sidebar.compact .languagePicker svg"))
        self.assertTrue(page.evaluate("""() => {
            const box = document.querySelector("#sidebar .languagePicker svg").getBoundingClientRect();
            return document.elementFromPoint(box.x+10,box.y+10) === el("language");
        }"""))
        page.select_option("#language","en")
        page.click("#fold")
        page.fill("#routeSearch", "PKU Yanyuan")
        page.press("#routeSearch","Enter")
        page.wait_for_function("!el('save').disabled")
        draft = page.input_value("#points")
        self.assertIn("Peking University",page.input_value("#routeSearch"))
        page.click("#detect")
        page.get_by_text("Apple device service available").wait_for()
        page.select_option("#language","zh")
        self.assertIn("Apple 设备服务可用",page.inner_text("#report"))
        page.click("#prefs")
        page.fill("#speed","4.5")
        page.select_option("#language","en")
        self.assertEqual(page.input_value("#speed"),"4.5")
        page.click("#routes")
        self.assertEqual(page.input_value("#points"),draft)
        page.select_option("#language","zh")
        self.assertEqual(page.input_value("#routeSearch"),"北京大学-燕园校区-操场1")
        page.reload()
        page.wait_for_selector("#disclaimer[open]")
        self.assertEqual(page.input_value("#termsLanguage"),"en")

    def test_non_chinese_fallback(self):
        page = self.browser.new_page(offline=True,locale="fr-FR")
        self.addCleanup(page.close)
        page.goto((ROOT / "route_editor.html").as_uri())
        self.assertEqual(page.get_attribute("html","lang"),"en")
        self.assertEqual(page.inner_text("#save"),"Save route")

    def test_sidebar_and_system_theme(self):
        page = self.page
        self.serve_desktop()
        page.fill("#points", "116,40\n116.002,40")
        sidebar = page.locator("#sidebar")
        page.emulate_media(color_scheme="dark")
        dark = sidebar.evaluate("element => getComputedStyle(element).backgroundColor")
        page.emulate_media(color_scheme="light")
        self.assertNotEqual(dark, sidebar.evaluate("element => getComputedStyle(element).backgroundColor"))
        width = page.locator("#osm").bounding_box()["width"]
        page.click("#fold")
        self.assertGreater(page.locator("#osm").bounding_box()["width"], width)
        page.wait_for_function("map.getSize().x === el('osm').clientWidth")
        page.click("#offline")
        self.assertEqual(page.inner_text("#heading"), "路线绘制")
        self.assertTrue(page.is_visible("#local"))
        self.assertTrue(page.is_visible("#device"))
        self.assertEqual(page.evaluate("getComputedStyle(el('device'),'::before').width"), "9px")
        page.fill("#points", "115,39")
        page.click("#prefs")
        page.click("#routes")
        self.assertEqual(page.input_value("#points"), "115,39")
        page.click("#online")
        self.assertEqual(page.input_value("#points"), "116,40\n116.002,40")
        page.click("#fold")
        page.set_viewport_size({"width": 960, "height": 690})
        page.wait_for_selector("#sidebar.compact")
        self.assertTrue(page.evaluate("document.body.scrollWidth <= innerWidth"))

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
