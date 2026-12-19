# RealRunUSB · Windows 桌面测试版

**[下载最新版 · Windows x64 便携版（v2.0.0-beta.1，95.8 MB）](https://github.com/jhy354/RealRunUSB/releases/download/v2.0.0-beta.1/RealRun-iOS27-Beta-Windows-x64.zip)** · [查看所有版本](https://github.com/jhy354/RealRunUSB/releases)

便携版已内置 Python，无需安装 WinTun 或以管理员身份运行。请使用上方链接下载，GitHub 的 **Code → Download ZIP** 仅包含源码。

## 简明使用教程

1. **启动程序**。完整解压 ZIP，保留 `app` 和 `runtime` 文件夹，双击 `RealRun.exe`。
2. **连接设备**。用 USB 数据线连接一台 iPhone 或 iPad，解锁并选择“信任此电脑”。
3. **检查连接**。点击“连接检查”。若开发者模式未开启，前往手机“设置 → 隐私与安全性 → 开发者模式”开启，按提示重启并确认。
4. **挂载镜像**。若显示“未挂载”，保持电脑联网、手机解锁，点击“挂载镜像”，等待挂载成功。已挂载可跳过。
5. **选择路线并运行**。点击“示例路线”，或在地图上依次点击至少两个不同位置，再点击“开始运行”。
6. **结束测试**。点击“停止并恢复”，打开手机地图确认真实定位已恢复。

**兼容性**　iOS 17.4 至 26.x 沿用原挂载流程，已在 iOS 18.7 真机验证。**iOS 27.x 为实验支持，尚无真机验证。**

## 首次使用遇到问题？

- **程序打不开**。确认已完整解压。若提示缺少 WebView2，请安装 [Microsoft WebView2 运行时](https://developer.microsoft.com/microsoft-edge/webview2/) 后重新启动。
- **电脑识别不到手机**。确认数据线支持数据传输。在“连接检查”中点击“获取 Apple 设备”，安装或修复 [Apple 设备](https://apps.microsoft.com/detail/9np83lwlpz9k)，并确认该应用能识别手机。
- **找不到开发者模式**。请参阅 [Apple 开发者模式说明](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device)。

RealRun 通过 [pymobiledevice3 用户态隧道](https://doronz88.github.io/pymobiledevice3/guides/network-stacks/) 连接已授权的设备。已有 RSD 隧道的用户可在“参数设置”中选择手动模式，填写地址和端口。程序只模拟地理位置，不生成步数、步频或运动传感器数据。第三方应用能否采用模拟位置取决于应用自身。

## 镜像下载和挂载

已挂载时直接复用。程序根据设备系统版本分开选择镜像，两个缓存互不覆盖。

- **iOS 27.x（实验）** 使用 [Cryptex1 镜像](https://github.com/doronz88/DeveloperDiskImage/tree/a9ae4c1c47105d195d860badf04c0e2a835b99d8/PersonalizedImages/Xcode_iOS_DDI_Cryptex)，5 个文件共约 17.21 MiB，缓存目录为 `Xcode_iOS_DDI_Cryptex`。下载后通过 USB 建立 RSD 隧道，核对设备和服务能力，再请求签名并安装。安装后会重新查询是否已挂载。无对应服务时停止，不切换到旧镜像。
- 若提示 Cryptex 已安装但未挂载，请重启手机、解锁后重新检查。程序不会自动卸载已有 Cryptex。进度中断时也请先检查状态再重试。
- **iOS 17.4 至 26.x** 首次下载使用[固定版本的镜像源](https://github.com/doronz88/DeveloperDiskImage/tree/a9ae4c1c47105d195d860badf04c0e2a835b99d8/PersonalizedImages/Xcode_iOS_DDI_Personalized)，构建号为 `27B52`，三个文件共约 17.06 MiB。
- 进度条按本次需要下载的字节数显示百分比、已下载量和总量。**100% 只表示下载完成**。程序接着校验文件、按需向 Apple 请求签名、传输到设备、挂载并回读状态，以最终确认结果为准。
- 旧版镜像缓存在 `Xcode_iOS_DDI_Personalized`。两类镜像都使用 pymobiledevice3 数据目录。大小和 SHA-256 都匹配的文件会跳过下载，损坏或缺失的文件单独重下。下载失败时每个文件最多尝试三次。点击“取消挂载”后，未校验完成的文件不会替换缓存。取消不能撤销设备已完成的操作，请重新检查。
- 签名请求使用 HTTPS，随包附带的 `apple-root.pem` 仅用于验证 Apple 签名服务，不导入 Windows 证书库。下载或签名失败时检查网络、系统时间和代理。设备锁定时请先解锁再重试。

## 连接变化与异常恢复

程序启动时自动检查设备，此后约每 2.5 秒查询 USB 设备列表。设备插拔或更换时会刷新状态。自动运行期间原设备断开或接入多台设备时，程序会请求停止。不会在重新连接后自动恢复跑动。

停止、关闭窗口或运行出错时，程序会尝试清除模拟定位并关闭连接。运行期间界面超过 30 秒没有响应时，后台会请求停止。断电、拔线或强制结束进程可能使清除指令无法送达。

**再次打开后若出现恢复提示**，请通过 USB 连接并解锁上次使用的设备，确认镜像已挂载，点击“恢复原设备定位”。程序使用本地保存的设备标识摘要核对设备，匹配后才发送清除指令。请在设备上核实结果，必要时重启手机。恢复标记和设置分别位于 `%LOCALAPPDATA%\RealRun\pending-clear` 和 `settings.json`。

## 地图打不开怎么办？

Beta 2 先启用桌面按钮，再加载地图。即使地图一直没有响应，也可以打开连接检查、参数设置和运行日志，或导入和保存路线。

- **自动切换**。主底图全部请求失败或 6 秒内一张都未加载时，改用 [terrestris](https://terrestris.de/en/products/free-osm-wms/) 备用底图。两者均不可用时保留坐标网格和当前路线。网络恢复后点击“重试”。
- **无底图（离线）**。在“在线地图”页的“底图”菜单里选择这个选项，不再请求底图。可以导入路线并点击“查看全线”，也可以在搜索框输入 WGS-84 经度和纬度（如 `116.298,40.009`）定位后编辑。底图切换不会清空当前路线。
- **地名搜索失败**。地图与地名搜索使用不同服务。经纬度由本机解析，不需要联网。“离线绘制”页仍使用 BD-09 和独立草稿，适合截图标定。

## 路线与设置

- 在线地图可搜索、拖动和缩放，单击添加路线点，支持撤销、清空、查看全线、导入及保存。至少需要两个不同点，程序会连接终点与起点。
- 离线模式接受每行一个百度 BD-09 经纬度坐标，也可导入正北朝上的局部地图截图，用两个参考点标定。在线和离线草稿分开保存于当前窗口，关闭或导入前请先保存文件。
- 路线文件使用逗号分隔的坐标对象。带 `"crs":"WGS84"` 的点直接读取，旧文件默认按 BD-09 转换。导入后在在线地图预览。
- 参数设置包含速度、更新间隔、配速浮动、偏移、分段数、隧道超时、调试日志和深色模式。“导入配置”会读取 YAML 及其指定的路线。
- 在线底图使用 [OpenStreetMap](https://www.openstreetmap.org/copyright)，请遵守[使用规则](https://operations.osmfoundation.org/policies/tiles/)。提交地名搜索时会将关键词发送给 [Photon](https://github.com/komoot/photon)。Leaflet 许可见 [leaflet/LICENSE](leaflet/LICENSE)。

## 开发和验证

源码使用 Python 3.11。安装 `requirements.txt` 后用 Python 打开 `main.py` 即可启动 GUI。`RealRun.cs` 为 Windows 便携包启动器。测试环境额外安装 Playwright 和 Chrome，使用 unittest discovery 运行 `tests` 下的测试。

iOS 27 测试覆盖版本分流、真实镜像下载、完整性检查、缓存复用及底层库的镜像解析。设备接口和 Apple 签名响应通过模拟对象验证，尚未在 iOS 27 真机上确认签名、挂载和定位恢复。未验证的版本请先在测试设备上检查。

默认离线测试使用模拟镜像数据。可将可选环境变量 `REALRUN_DDI_TEST_DIR` 指向含 5 个已校验文件的 `Xcode_iOS_DDI_Cryptex` 目录，让安装流程测试使用真实镜像。两种测试都不会向手机下发指令。
