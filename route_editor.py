"""Serve only the route editor on loopback and its local Leaflet assets."""

import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class EditorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        assets = {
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


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8765), EditorHandler) as server:
        url = "http://127.0.0.1:8765/"
        print(f"{url}  Ctrl+C to stop")
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
