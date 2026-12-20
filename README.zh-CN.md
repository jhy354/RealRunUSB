<p align="center">
  <img src="https://raw.githubusercontent.com/jhy354/READMEIMAGE/4e87c5ca7d7e6bdbc1731302823b97932e6acd10/RealRunUSB/icon.png" width="96" height="96" alt="RealRunUSB 蓝色跑道与定位图标">
</p>

<h1 align="center">RealRunUSB</h1>

<!-- badges:start -->
<p align="center">
  <a href="https://github.com/jhy354/RealRunUSB/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/jhy354/RealRunUSB?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/releases"><img alt="Release downloads" src="https://img.shields.io/github/downloads/jhy354/RealRunUSB/total?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/jhy354/RealRunUSB?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/commits/master/"><img alt="Last commit" src="https://img.shields.io/github/last-commit/jhy354/RealRunUSB?style=flat-square"></a>
  <br>
  <a href="LICENSE"><img alt="License: GPL-3.0-or-later" src="https://img.shields.io/badge/license-GPL--3.0--or--later-287745?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/releases/latest"><img alt="Windows x64" src="https://img.shields.io/badge/Windows-x64-0078D4?style=flat-square"></a>
  <a href="requirements.txt"><img alt="Python 3.11" src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square"></a>
  <a href="#compatibility"><img alt="iOS 17.4 to 26.x, 27 experimental" src="https://img.shields.io/badge/iOS-17.4%E2%80%9326.x%20%7C%2027%20experimental-59636e?style=flat-square"></a>
</p>
<!-- badges:end -->

[English](README.md) · **简体中文**

**[下载 Windows x64 便携版 · v2.0.3](https://github.com/jhy354/RealRunUSB/releases/download/v2.0.3/RealRunUSB-Windows-x64-v2.0.3.zip)**　·　[历史版本](https://github.com/jhy354/RealRunUSB/releases)　·　[校园路线索引](docs/ROUTES.md)

RealRunUSB 是一款 Windows 桌面定位测试工具。它通过 USB 连接已授权的 iPhone 或 iPad，使用开发者服务沿指定路线模拟位置。程序不生成步数、步频或加速度计数据。请仅在获得授权的设备和应用中使用。

本项目在 [iOSRealRun/iOSRealRun-cli-17](https://github.com/iOSRealRun/iOSRealRun-cli-17) 的基础上修改而来。

![搜索北大燕园路线、运行三圈、停在终点并请求恢复定位](https://raw.githubusercontent.com/jhy354/READMEIMAGE/0002d667d00cbf8405f5f5174a921950f2086459/RealRunUSB/demo-zh.gif)

*界面实录 · 设备状态和跑圈进度为加速模拟数据。*

[快速开始](#quick-start) · [功能对比](#comparison) · [兼容性](#compatibility) · [路线库](#routes) · [运行与恢复](#running) · [开发](#development) · [许可证](#license)

<a id="quick-start"></a>

## 快速开始

1. **启动**　完整解压便携包，在可写目录中双击 `RealRun.exe`。保留同级的 `app`、`runtime` 和 `sources` 文件夹。便携版已内置 Python，通常无需管理员权限。
2. **阅读声明**　每次启动都会弹出免责声明。点击「我已了解，继续」进入主界面，或点击「退出程序」关闭。只预览路线时可以先不连接设备。
3. **连接手机**　使用支持数据传输的 USB 线连接一台设备。解锁手机，按系统提示信任电脑。打开「连接检查」，逐项查看结果。
4. **准备设备**　在「连接检查」中点击「开启开发者模式」。设备可能立即重启并中断热点。若只能显示开关，请到手机「设置 → 隐私与安全性 → 开发者模式」开启，按提示重启、解锁并确认。重新检查后，若镜像未挂载，点击同一页的「挂载镜像」。
5. **选择路线和圈数**　在「路线绘制」右上角输入 `北大 燕园 1` 并按 Enter，或在地图上点击至少两个不同位置。核对路线和目标圈数后点击「开始运行」。
6. **恢复定位**　跑完后程序会停在终点，保持模拟位置。点击进度条下方的「恢复实际定位」，在手机地图中确认实际位置后再拔线。中途结束请点击顶部「停止并恢复」。

<details>
<summary>展开查看路线编辑器静态截图</summary>

![浅色界面中载入北京大学燕园校区路线，右侧显示单圈距离、坐标和运行参数](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/zh/editor.png)

</details>

<a id="comparison"></a>

## 同类工具功能对比

如果要在 Windows 上反复测试同一条闭合路线，可以用 RealRunUSB 设定圈数，跑完后保留终点位置供检查。下表按各项目公开的使用说明整理，项目名称链接到原文。

| 功能 | RealRunUSB | [iFakeLocation](https://github.com/master131/iFakeLocation#how-to-use) | [LocationSimulator](https://github.com/Schlaubischlump/LocationSimulator#features) |
| --- | --- | --- | --- |
| 桌面平台 | Windows x64 | Windows、macOS、Ubuntu | macOS |
| 地图操作 | 搜索地点，点击多个点绘制闭合路线，也可用截图标定 | 搜索地点或双击地图放置单个标记 | 搜索地点或长按地图设置位置 |
| 移动控制 | 沿路线自动移动，可调速度和每圈配速浮动 | 使用说明以固定位置为主 | 方向键移动或导航到目的地，可选步行、骑行、驾车或自定速度 |
| 圈数与终点 | 指定圈数或无限循环，跑完停在终点，手动恢复 | 文档未说明计圈功能 | 文档未说明计圈功能 |
| 开发者镜像 | 自动换源下载、SHA-256 校验、显示挂载进度 | 自动获取，也可手动放入版本目录 | 自动尝试下载，也可从 Xcode 复制或链接文件 |

仅对比文档列出的操作方式，未在相同设备上进行兼容性或性能测试。

## 界面语言

每次启动时，程序读取当前用户的 Windows 显示语言。中文环境默认使用简体中文，其他语言环境默认使用英语。在启动声明右上角或主界面左下角选择「简体中文」或「English」即可即时切换。切换只影响本次运行，保留路线草稿和未保存的设置。底图文字、用户文件名和部分系统提示由原始来源决定。

## 使用范围与风险

模拟位置可能影响地图、位置共享和其他依赖系统定位的应用。测试期间不要依赖该设备导航。请遵守学校规定、应用服务条款及所在地法律，勿用于伪造运动记录或考勤。预设路线只用于测试，不表示场地可以进入或对外开放。

![每次启动均显示的免责声明，提供退出和继续两个选项](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/zh/startup.png)

<a id="compatibility"></a>

## 设备与系统要求

| 项目 | 要求或验证范围 |
| --- | --- |
| 电脑 | Windows x64，安装 [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) 和 [Apple 设备](https://apps.microsoft.com/detail/9np83lwlpz9k) 或可用的 Apple USB 驱动 |
| iOS 17.4 至 26.x | 程序使用 Personalized 开发者镜像流程。此前已在 iOS 18.7 真机验证，未逐版本验证 |
| iOS 27.x | 实验支持 Cryptex 镜像流程。签名、挂载和恢复尚未在 iOS 27 真机验证 |
| 其他系统版本 | 当前版本检查不接受低于 17.4 或主版本高于 27 的设备 |
| 网络 | 本地路线搜索、经纬度解析和截图标定可离线使用。在线地图、地名搜索、首次下载镜像和签名可能需要联网 |

### 如何看连接检查

![未连接设备时的检查页面，使用模拟检查结果演示各项状态](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/zh/checks.png)

图中使用模拟的未连接状态。绿色表示通过，红色表示未通过，灰色短横表示未确认或该项无需操作。左下角指示灯只反映设备准备情况，收起侧栏后悬停可查看文字。

| 检查项 | 未通过时如何处理 |
| --- | --- |
| 管理员权限 | 默认 USB 用户态隧道无需提权，此项灰色时可继续 |
| USB 通信、设备数量 | 确认 Apple 设备应用能识别手机。只保留一台 USB 设备，必要时更换数据线或端口 |
| 配对与信任 | 解锁手机并确认信任，随后点击「重新检查」 |
| 系统版本 | 对照上表核对实际版本，实验支持仍可能因系统变化失败 |
| 开发者模式 | 打开手机「设置 → 隐私与安全性 → 开发者模式」，按系统指引重启并确认。参阅 [Apple 开发者模式说明](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device) |
| 开发者镜像 | 已挂载可直接复用。未挂载时点击「挂载镜像」，期间保持解锁和连接 |

### 为什么需要挂载镜像

开发者镜像用于启用设备上的开发调试服务。程序通过 [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) 建立用户态隧道，连接定位模拟服务，再按设定间隔发送路线坐标。

- 程序根据系统版本选取[固定版本的镜像文件](https://github.com/doronz88/DeveloperDiskImage/tree/a9ae4c1c47105d195d860badf04c0e2a835b99d8/PersonalizedImages)，按大小和 SHA-256 校验，复用有效缓存。两种镜像分开存放。
- 下载默认使用 jsDelivr。连接失败或校验不符时，程序会尝试 GitHub Raw 和 jsDelivr Fastly，并优先复用可用的源。按钮下方显示当前来源和进度。镜像由第三方仓库分发，网络可用性因地区而异。
- **下载达到 100% 后请继续等待。** 程序还需要校验、按需请求 Apple 签名、传输和挂载，最后重新读取设备状态。以「连接检查」结果为准。
- 取消挂载不能撤销设备已执行的操作。中断后请重新检查。若 Cryptex 已安装但没有挂载，先重启设备并解锁，再重新检查。
- 随包的 `apple-root.pem` 用于验证 Apple 签名服务的 HTTPS 连接，程序不会将它导入 Windows 系统证书库。

<a id="routes"></a>

## 搜索与管理路线

![深色模式下搜索北京大学，结果按校区和操场编号区分，右侧标注数据来源](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/zh/search.png)

在右上角「搜索路线」中输入学校、校区或操场编号。关键词以空格分隔，结果须同时包含所有关键词。搜索在本地匹配路线文件名和内置英文名称，支持「北大」和「PKU」等别名，不向地图服务发送关键词。

| 输入或操作 | 效果 |
| --- | --- |
| `北大` | 查看北京大学已收录的路线 |
| `北京大学 燕园 2` | 筛选燕园校区的操场 2 |
| `PKU Yanyuan 1` | 用英文搜索北京大学燕园校区操场 1 |
| ↑ / ↓、Enter、Esc | 移动高亮、选取路线、取消搜索 |
| 文件夹图标、刷新图标 | 打开路线目录、重新读取文件列表 |

### 预设覆盖与精度

本版收录 **39 所学校、104 个校区或院区、148 条路线**。**尚未覆盖全部校区和全部操场**。详见[逐校统计、每条路线的地图来源和待补充地点](docs/ROUTES.md)。

| 搜索结果标记 | 数量 | 含义 |
| --- | ---: | --- |
| 跑道线 | 67 | 取自公开地图中的跑道线或内圈边界，可能沿跑道边缘 |
| 轮廓估算 | 79 | 按场地中心、朝向与尺寸拟合，可能偏离实际跑道 |
| 原有路线 | 2 | 保留原项目中的两条 BD-09 路线 |

文件命名采用 `学校-校区-操场编号.txt`，例如 `北京大学-燕园校区-操场1.txt`。编号用于区分同一校区的场地，与校方编号可能不同。所有距离均按文件坐标估算，未逐条实测。请先核对地图和路线，再用于测试。

### 编辑和保存

1. **地图编辑**　左侧搜索框用于查地点或输入 `经度,纬度`，例如 `116.3067,39.9937`。点击地图添加点，拖动平移，滚轮缩放。「查看全线」将所有点缩放到视野内。虚线表示终点到起点的自动返回段。
2. **底图不可用**　自动模式会尝试备用底图。也可手动选择「仅显示路线」，使用经纬度和本地路线继续编辑。地图切换保留坐标，地名查询需要联网。
3. **截图标定**　选择正北朝上的局部地图截图，填写两个已知的 BD-09 坐标，按 A、B 顺序在图片上点击相应位置。参考点应在横纵两个方向都拉开距离。标定后继续点击添加路线点。
4. **保存**　在线地图和截图标定分别保留本次会话的草稿。点击「保存路线」写入 UTF-8 文本。便携版默认目录为 `app/routes/`，源码版为 `routes/`。存到其他目录的文件需要放回路线目录并刷新，才能搜索到。关闭窗口前请先保存。

<details>
<summary>路线文件格式与坐标系</summary>

每个坐标点为一个 JSON 对象，点之间使用英文逗号分隔，最外层没有方括号。下面是格式示意。

```jsonc
{"lng":116.3067625,"lat":39.9937302,"crs":"WGS84"},
{"lng":116.3067744,"lat":39.9936759,"crs":"WGS84"}
```

地图编辑使用 WGS-84。未声明 `crs` 的历史路线按 BD-09 读取并转换。载入本地路线后自动进入地图编辑。请不要把其他坐标系的数值直接标为 WGS-84。`catalog.json` 记录内置文件的来源类型，修改预设时建议另存为新名称。

</details>

<a id="running"></a>

## 圈数、进度与终点停留

![三圈完成后等待恢复定位的界面，使用模拟数据](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/zh/finish.png)

- **目标圈数**　在「开始运行」上方输入 0 至 9999 的整数，默认 1 圈。输入 0 可持续循环，直到手动停止。圈数随本次界面操作设置，无需保存参数。
- **运行中**　进度条下方显示已用时间和本圈设定速度。计时从首个位置发送成功开始。有限圈数显示全程进度，无限循环显示单圈进度。
- **到达终点**　路线闭合，最后一圈回到起点后进度为 100%，计时冻结。保持程序打开和 USB 连接，点击「恢复实际定位」才会结束模拟。图中为模拟的三圈完成状态。
- **核实位置**　恢复指令没有 GPS 回执，请打开手机地图核对。若仍停留在终点，可只连接原设备，再点「恢复实际定位」，无需重跑路线。异常退出后若有恢复提示，请先恢复原设备定位。

## 运行参数

![参数设置页面，手动隧道未勾选时 RSD 地址和端口不可编辑](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/zh/settings.png)

| 参数 | 默认值 | 说明 |
| --- | ---: | --- |
| 目标速度 | 3.3 m/s | 基准速度，必须大于零 |
| 更新间隔 | 0.2 s | 相邻位置的目标发送间隔，实际间隔受设备响应影响 |
| 配速浮动 | 15 秒/公里 | 每圈调整每公里用时。设为 0 可关闭，必须小于基准每公里用时 |
| 路线偏移 | 0.000025 度 | 相对于路线的坐标偏移量，设为 0 可关闭 |
| 偏移分段数 | 5 | 必须为 1 至 1000 的整数 |
| 隧道超时 | 30 s | 建立定位连接的等待时间 |
| 手动隧道 | 关闭 | 仅在已有 RSD 隧道时启用，填写地址和 1 至 65535 的端口 |

点击「保存设置」后生效。「撤销更改」恢复已保存的值。主题跟随 Windows 浅色或深色模式，左上角图标可收起侧栏。运行中可从顶部停止并恢复。跑完后请使用进度条下方的「恢复实际定位」。

## 日志、隐私与异常恢复

- **操作失败**　弹窗显示原因。点击「查看日志」定位到运行日志末尾，或点击「知道了」关闭。日志自动记录连接检查、任务阶段、进度和错误，最多保留本次会话的 800 条记录。分享前请遮盖设备信息、本地路径等隐私内容。
- **意外断开**　重新连接原设备并解锁。若顶部出现恢复提示，点击「恢复原设备定位」，完成后在手机地图核实。不要直接删除恢复标记。
- **本机数据**　参数位于 `%LOCALAPPDATA%\RealRun\settings.json`。定位恢复标记为同一目录的 `pending-clear`，用于核对原设备。更新便携版前请备份自建路线。
- **网络请求**　在线底图会请求视野内的瓦片。地名搜索把查询词发送给 [Photon](https://github.com/komoot/photon)。镜像下载和签名分别需要访问镜像源和 Apple 服务。网络受限时，本地路线搜索和坐标编辑仍可使用。

## Windows 便携包与图标

蓝色跑道和定位标记是本版的应用图标。[RealRunUSB.ico](RealRunUSB.ico) 包含 16 至 256 像素的 10 个尺寸。启动器在编译时嵌入图标，程序窗口由 pywebview 加载同一份 ICO。图标来自 [READMEIMAGE](https://github.com/jhy354/READMEIMAGE/tree/4e87c5ca7d7e6bdbc1731302823b97932e6acd10/RealRunUSB)，两种语言的界面截图位于 `docs/ui/`。便携包另附离线副本。

| 文件或目录 | 用途 |
| --- | --- |
| `RealRun.exe` | 用 Windows 的 C# 编译器生成的 x64 图形启动器，检查运行文件和 WebView2 |
| `app/` | Python 业务代码、图形界面、图标、地图组件、预设路线和使用说明 |
| `runtime/` | 随包分发的 Python 3.11 与依赖。启动器以 `-E -s` 参数调用其中的 `pythonw.exe` 运行 `app/main.py` |
| `sources/` | 随包提供的第三方依赖源码归档 |

请整体移动或解压便携包。GitHub 自动生成的源码压缩包不包含运行环境，普通用户请使用顶部的 Windows 便携包链接。

<a id="development"></a>

## 源码运行与验证

开发环境建议 Windows x64、Python 3.11、Chrome 和 WebView2。在仓库根目录打开 PowerShell。以下命令用于开发和回归测试，日常操作都在图形界面完成。

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

关闭窗口后运行测试。

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

浏览器测试使用本机 Chrome。设备测试使用模拟对象，覆盖连接检查、停止与恢复、镜像版本分流和缓存校验。可将 `REALRUN_DDI_TEST_DIR` 指向已校验的 Cryptex 镜像目录，使用本地文件验证解析流程。这些测试无法代替真机挂载和定位验证。

### 重新打包 Windows 版

在 Windows x64 上安装 Python 3.11，并确认系统存在 .NET Framework 4.x 的 `csc.exe`。本版沿用[已发布 Beta 2 包](https://github.com/jhy354/RealRunUSB/releases/download/v2.0.0-beta.2/RealRunUSB-Windows-x64-beta.2.zip)中的运行环境。将原 ZIP 放在仓库上一级目录，在仓库根目录执行以下命令。

```powershell
py -3.11 build_windows.py ..\RealRunUSB-Windows-x64-beta.2.zip ..\dist
```

脚本先校验旧包 SHA-256，仅复制其 `runtime/`，再编译当前的 `RealRun.cs` 并打入当前源码、路线库和文档。两套界面截图均随源码提供。默认从图床下载文档图标，也可用 `--images` 指向包含 `icon.png` 的本地目录。输出为新的 ZIP 及其 SHA-256。若依赖版本发生变化，需要先更新运行环境和校验值。

构建脚本还会从 PyPI 下载 [11 份指定版本的依赖源码](docs/source-archives.json)，逐项校验 SHA-256 并放入 `sources/`。离线构建时，使用 `--sources` 指向包含这些归档的目录，并通过 `--images` 提供图标。

## 反馈与贡献

请先搜索[已有问题](https://github.com/jhy354/RealRunUSB/issues)。报告故障时，请附上程序版本、Windows 和 iOS 版本、复现步骤、预期结果及脱敏后的日志。请移除设备标识、真实位置和个人路径。提交路线修正时请附可核查的地图来源。代码改动请说明测试范围，区分模拟测试和真机结果。

<a id="license"></a>

## 许可证

RealRunUSB 的项目代码采用 [GNU GPL 第 3 版或任何后续版本](LICENSE)（`GPL-3.0-or-later`），不提供担保。下载对应版本的[项目源码](https://github.com/jhy354/RealRunUSB/tree/v2.0.3)，或查看便携包内的 `app/` 和 `sources/`。第三方组件及数据保留各自的许可，详见[第三方声明](THIRD_PARTY_NOTICES.md)和[运行环境清单](docs/runtime-packages.md)。

## 地图数据与许可

地图及相关路线数据来自 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。OSM 衍生路线数据库按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供，详见[来源索引](docs/ROUTES.md)和[路线文件](routes/)。请遵守[底图使用政策](https://operations.osmfoundation.org/policies/tiles/)。备用底图由 [terrestris](https://www.terrestris.de/en/openstreetmap-wms/) 提供。地图组件使用 [Leaflet](leaflet/LICENSE)。

## Star 趋势

[![RealRunUSB 的 GitHub Star 数量随时间变化](https://api.star-history.com/svg?repos=jhy354/RealRunUSB&type=Date)](https://www.star-history.com/#jhy354/RealRunUSB&Date)
