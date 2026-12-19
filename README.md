# RealRun USB · Windows 桌面测试版

在电脑上绘制路线，通过 USB 连接已授权的 iPhone 或 iPad，测试 iOS 定位。程序只模拟地理位置，不生成步数、步频或运动传感器数据。第三方应用能否采用模拟位置取决于应用自身。

## 第一次使用

1. **完整解压 Windows x64 便携包**，保留同目录的 `RealRun.exe`、`app` 和 `runtime`，双击 `RealRun.exe`。便携包已包含 Python 和第三方库，无需自行安装 Python 或 WinTun。GitHub 的 **Code → Download ZIP** 是源代码，不含运行时。
2. 启动器会检查关键文件和 WebView2。若提示缺少组件，请重新解压，或按提示前往 [Microsoft WebView2](https://developer.microsoft.com/microsoft-edge/webview2/) 安装运行时。
3. 用支持数据传输的 USB 线连接一台设备，解锁后在手机上确认信任。若 USB 通信不可用，请在“连接检查”中点击“获取 Apple 设备”，安装或修复 [Apple 设备](https://apps.microsoft.com/detail/9np83lwlpz9k)，并确认该应用能识别手机。
4. 打开“连接检查”，核对配对、系统版本、开发者模式和开发者镜像。开发者模式需在手机“设置 → 隐私与安全性”中开启，按系统提示重启并确认。[Apple 操作说明](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device)
5. 若镜像未挂载，保持手机解锁，点击“挂载镜像”。确认成功后，点击“示例路线”或自行绘制，再点击“开始运行”。结束时点击“停止并恢复”，在手机地图核对真实位置。

USB 自动连接使用 [pymobiledevice3 用户态隧道](https://doronz88.github.io/pymobiledevice3/guides/network-stacks/)，无需管理员权限。iOS 17.4 至 26.x 沿用原挂载流程，真机验证版本为 iOS 18.7。**iOS 27.x 为实验支持，尚无真机验证。**已有 RSD 隧道的用户可在“参数设置”中选择手动模式，填写地址和端口。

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

## 路线与设置

- 在线地图可搜索、拖动和缩放，单击添加路线点，支持撤销、清空、查看全线、导入及保存。至少需要两个不同点，程序会连接终点与起点。
- 离线模式接受每行一个百度 BD-09 经纬度坐标，也可导入正北朝上的局部地图截图，用两个参考点标定。在线和离线草稿分开保存于当前窗口，关闭或导入前请先保存文件。
- 路线文件使用逗号分隔的坐标对象。带 `"crs":"WGS84"` 的点直接读取，旧文件默认按 BD-09 转换。导入后在在线地图预览。
- 参数设置包含速度、更新间隔、配速浮动、偏移、分段数、隧道超时、调试日志和深色模式。“导入配置”会读取 YAML 及其指定的路线。
- 在线底图使用 [OpenStreetMap](https://www.openstreetmap.org/copyright)，请遵守[使用规则](https://operations.osmfoundation.org/policies/tiles/)。提交搜索时会将关键词发送给 [Photon](https://github.com/komoot/photon)。Leaflet 许可见 [leaflet/LICENSE](leaflet/LICENSE)。

## 开发和验证

源码使用 Python 3.11。安装 `requirements.txt` 后用 Python 打开 `main.py` 即可启动 GUI。`RealRun.cs` 为 Windows 便携包启动器。测试环境额外安装 Playwright 和 Chrome，使用 unittest discovery 运行 `tests` 下的测试。

iOS 27 测试覆盖版本分流、真实镜像下载、完整性检查、缓存复用及底层库的镜像解析。设备接口和 Apple 签名响应通过模拟对象验证，尚未在 iOS 27 真机上确认签名、挂载和定位恢复。未验证的版本请先在测试设备上检查。

默认离线测试使用模拟镜像数据。可将可选环境变量 `REALRUN_DDI_TEST_DIR` 指向含 5 个已校验文件的 `Xcode_iOS_DDI_Cryptex` 目录，让安装流程测试使用真实镜像。两种测试都不会向手机下发指令。
