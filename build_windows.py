"""Build the portable x64 application from source and a verified Python runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
RUNTIME_SHA256 = "268415f66b8a74d9d09e2d427ac4b9f11457464327c4a1a7e0a19fa7915f910e"
PREFIX = "RealRunUSB-Beta2/runtime/"
IMAGES = ("checks", "editor", "finish", "search", "settings", "startup")
CDN = "https://raw.githubusercontent.com/jhy354/READMEIMAGE/4e87c5ca7d7e6bdbc1731302823b97932e6acd10/RealRunUSB/"
SCREENSHOTS = "https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/"
APP = (
    "LICENSE", "THIRD_PARTY_NOTICES.md", "docs/source-archives.json", "docs/runtime-packages.md",
    "RealRun.cs", "build_windows.py", "tunnel.py",
    "main.py", "checks.py", "config.py", "config.yaml", "desktop.js", "i18n.js", "geo_utils.py",
    "image_mount.py", "apple-root.pem", "route.py", "route_editor.html", "route_editor.py",
    "simulation.py", "requirements.txt", "RealRunUSB.ico", "docs/ROUTES.md",
    "leaflet/leaflet.css", "leaflet/leaflet.js", "leaflet/LICENSE", "routes/catalog.json",
)


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def add_sources(package, sources):
    """Ship upstream source alongside the runtime. Never execute archive contents."""
    for row in json.loads((ROOT / "docs/source-archives.json").read_text(encoding="utf8")):
        name = row["filename"]
        if Path(name).name != name or not row["url"].startswith("https://files.pythonhosted.org/"):
            raise ValueError(name)
        if sources:
            data = (sources / name).read_bytes()
        else:
            with urlopen(row["url"], timeout=60) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError(f"Unexpected source archive: {name}")
        package.writestr("RealRunUSB/sources/" + name, data)


def build(runtime, output, images, sources=None):
    if digest(runtime) != RUNTIME_SHA256:
        raise ValueError("Unexpected runtime archive. Use the original v2.0.0-beta.2 ZIP.")
    compiler = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    output.mkdir(parents=True, exist_ok=True)
    target = output / "RealRunUSB-Windows-x64-v2.0.3.zip"
    with tempfile.TemporaryDirectory(dir=output) as temp:
        exe = Path(temp) / "RealRun.exe"
        subprocess.run([
            str(compiler), "/nologo", "/target:winexe", "/platform:x64", "/optimize+",
            "/codepage:65001", "/reference:System.Windows.Forms.dll",
            "/win32icon:RealRunUSB.ico", f"/out:{exe}", "RealRun.cs",
        ], cwd=ROOT, check=True)
        archive = Path(temp) / target.name
        with ZipFile(runtime) as previous, ZipFile(archive, "w", ZIP_DEFLATED) as package:
            for member in previous.infolist():
                if member.filename.startswith(PREFIX) and not member.is_dir():
                    relative = member.filename[len(PREFIX):]
                    package.writestr("RealRunUSB/runtime/" + relative, previous.read(member))
            add_sources(package, sources)
            package.write(exe, "RealRunUSB/RealRun.exe")
            catalog = json.loads((ROOT / "routes/catalog.json").read_text(encoding="utf8"))
            for name in catalog:
                if Path(name).name != name or not name.endswith(".txt"):
                    raise ValueError(name)
            for name in [*APP, *("routes/" + name for name in catalog)]:
                package.write(ROOT / name, "RealRunUSB/app/" + name)
            for file in ("README.md","README.zh-CN.md"):
                readme = (ROOT / file).read_text(encoding="utf8").replace(CDN, "docs/images/")
                before, _, tail = readme.partition("<!-- badges:start -->")
                if tail:
                    readme = before + tail.split("<!-- badges:end -->", 1)[1].lstrip()
                package.writestr("RealRunUSB/app/" + file, readme.replace(SCREENSHOTS, "docs/ui/"))
            for lang in ("en","zh"):
                for stem in IMAGES:
                    path = f"docs/ui/{lang}/{stem}.png"
                    package.write(ROOT / path,"RealRunUSB/app/" + path)
            name = "icon.png"
            if images:
                data = (images / name).read_bytes()
            else:
                with urlopen(CDN + name, timeout=30) as response:
                    data = response.read()
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(name)
            package.writestr("RealRunUSB/app/docs/images/" + name, data)
        with ZipFile(archive) as check:
            if check.testzip() or "RealRunUSB/runtime/pythonw.exe" not in check.namelist():
                raise ValueError("Invalid portable archive")
        archive.replace(target)
    print(target, digest(target))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--images", type=Path)
    parser.add_argument("--sources", type=Path, help="Local copies of the pinned source archives")
    args = parser.parse_args()
    build(args.runtime, args.output.resolve(), args.images, args.sources)
