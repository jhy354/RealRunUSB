# Third-party notices · 第三方声明

## Project code · 项目代码

Copyright © 2025–2026 RealRunUSB contributors.

RealRunUSB is free software. You may redistribute and modify its original code under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License or, at your option, any later version (SPDX `GPL-3.0-or-later`). It is distributed in the hope that it will be useful, but **without any warranty**, including the implied warranties of merchantability or fitness for a particular purpose. See [LICENSE](LICENSE) for the full text.

RealRunUSB 项目原创代码采用 GNU 通用公共许可证第 3 版或任何后续版本，不提供担保。请阅读 [LICENSE](LICENSE) 全文。第三方软件、数据、证书和服务分别适用其原有许可或服务条款。

## Source and redistribution · 源码与再分发

- [RealRunUSB v2.0.3 source](https://github.com/jhy354/RealRunUSB/tree/v2.0.3) includes the application, launcher, build script and tests. The Windows ZIP includes editable application files, `RealRun.cs`, `build_windows.py` and these notices in `app/`. See the [build guide](README.md#build-a-windows-package).
- The [runtime inventory](docs/runtime-packages.md) links to individual Python releases. See `runtime/LICENSE.txt` and `runtime/Lib/site-packages/*.dist-info/` for bundled terms, notices and metadata. The inventory covers Python distributions, not every native library or system component.
- The ZIP's `sources/` folder contains upstream source archives for the 11 packages listed in the [source manifest](docs/source-archives.json), including pymobiledevice3, its GPL networking dependencies, pylzss and certifi. The manifest records each version, upstream URL and SHA-256 digest. These archives are for inspection and rebuilding. The app does not execute them.
- When redistributing a build, retain applicable notices, provide corresponding source as required by each license and update the source manifest to match any changed dependencies.

[本版项目源码](https://github.com/jhy354/RealRunUSB/tree/v2.0.3)包含应用、启动器、构建脚本及测试。便携包的 `app/` 内提供可编辑的程序源码、构建脚本和许可文件，`runtime/` 内保留 Python 及第三方包的许可资料，`sources/` 提供清单中的 11 份依赖源码。详见[中文构建说明](README.zh-CN.md#重新打包-windows-版)。再分发时请保留相应声明，按各项许可提供对应源码，变更依赖后同步更新清单。

## Software · 软件组件

| Component | Terms and attribution |
| --- | --- |
| [CPython](https://www.python.org/downloads/) | Python Software Foundation and contributors. See `runtime/LICENSE.txt` for Python and included components. |
| [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) 11.78.1 | GPL-3.0-or-later. USB communication, developer services and location simulation. |
| [pylzss](https://pypi.org/project/pylzss/0.3.9/) | LGPL-3.0-only. See the package’s COPYING and COPYING.LESSER files. |
| [certifi](https://github.com/certifi/python-certifi) | MPL-2.0. Mozilla CA certificate bundle. |
| [pywebview](https://github.com/r0x0r/pywebview) | BSD-3-Clause. Roman Sirokov and contributors. |
| [PyYAML](https://pyyaml.org/) · [Requests](https://requests.readthedocs.io/) · [packaging](https://packaging.pypa.io/) | MIT, Apache-2.0 and Apache-2.0 OR BSD-2-Clause, respectively. |
| [pywin32](https://github.com/mhammond/pywin32) | See the pywin32 distribution metadata and individual component licenses. |
| [PyAV](https://pyav.org/) | BSD-3-Clause. Its wheel also contains [FFmpeg libraries](https://ffmpeg.org/legal.html) with separate terms. |
| [Leaflet](https://leafletjs.com/) 1.9.4 | BSD-2-Clause. Copyright © 2010–2023 Volodymyr Agafonkin and © 2010–2011 CloudMade. [License and disclaimer](leaflet/LICENSE). |

## Data and services · 数据和服务

- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The OSM-derived route database is available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Route files](routes/) · [Provenance and estimates](docs/ROUTES.md). Map screenshots retain provider attribution.
- Online features use [OpenStreetMap tiles](https://operations.osmfoundation.org/policies/tiles/), [terrestris](https://www.terrestris.de/en/openstreetmap-wms/) and [Photon](https://github.com/komoot/photon). Each provider sets its own usage terms.
- Apple developer images and their manifests are downloaded separately from a [third-party mirror](https://github.com/doronz88/DeveloperDiskImage#legal-notice). They are excluded from the Windows ZIP. The Apple root certificate in `apple-root.pem` is used for TLS verification. See [Apple PKI](https://www.apple.com/certificateauthority/).
- Windows, WebView2, Apple device drivers and Apple developer services remain subject to their respective terms. This independent project is not endorsed by Apple or Microsoft.

OSM 衍生路线数据库按 ODbL 1.0 提供。地图、地名查询和设备服务适用各自的使用条款。苹果开发者镜像由程序按需从第三方镜像源下载，未随便携包分发。项目与 Apple、Microsoft 无隶属或官方背书关系。
