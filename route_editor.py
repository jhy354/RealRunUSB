"""Serve only the route editor on loopback and its local Leaflet assets."""

from http.server import BaseHTTPRequestHandler
from pathlib import Path


class EditorHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # pythonw has no terminal

    def do_GET(self):
        assets = {
            "/i18n.js": ("i18n.js", "text/javascript"),
            "/desktop.js": ("desktop.js", "text/javascript"),
            "/": ("route_editor.html", "text/html"),
            "/leaflet/leaflet.css": ("leaflet/leaflet.css", "text/css"),
            "/leaflet/leaflet.js": ("leaflet/leaflet.js", "text/javascript"),
        }
        if self.path not in assets:
            self.send_error(404)
            return
        name, mime = assets[self.path]
        page = (Path(__file__).parent / name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)
