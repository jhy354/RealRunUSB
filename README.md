# ChuangGao-iOSRealRun-Simplified
iOS 校园跑路线模拟工具。仅模拟设备定位，不生成步数或步频。不同 App 和微信小程序的兼容性参见[常见问题](#常见问题)。

通过 QUIC 隧道连接设备，沿着指定的路线循环发送 WGS-84 坐标。
本项目是 [iOSRealRun-cli-17](https://github.com/iOSRealRun/iOSRealRun-cli-17) 的代码重构
底层使用 [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) 与 iOS 设备通信。

## 运行截图
<div align="center">
	<img src=https://raw.githubusercontent.com/jhy354/READMEIMAGE/refs/heads/master/picture.png width=25% />
</div>

## 简明使用教程(Windows)

如果你懒得看完整个readme，可以直接：
1. 电脑百度搜索爱思助手，在电脑上下载并安装(爱思助手可能会让你装这装那的，全装了就行)，在你的iOS设备上打开开发者模式，具体操作自行搜索(可参考本文"常见问题"部分)
2. 打开爱思助手，解锁并保持你的iPhone或者iPad不锁屏(系统版本最好是iOS 18，更高版本的应该也行？更低的版本不一定行)
3. 用数据线将你的iPhone或者iPad连接到电脑，此时爱思助手应该会显示连接成功，如果爱思助手连不上，上网查一下，确保使用过程中爱思助手显示手机成功连接
4. 下载本项目的源代码，打开powershell(管理员)，cmd也行，cd将工作目录切到这个项目下
5. 在powershell里运行：pip install -r requirements.txt
6. 运行python main.py
7. 打开手机地图查看定位。如需自定义路线，按 Ctrl+C 停止程序，运行 `python route_editor.py`，按[本地绘制路线](#本地绘制路线)导出文件后重新运行。
8. ctrl+c退出模拟跑步，如果定位没恢复可以重启设备

## 原理

1. **坐标转换** — 百度地图取点使用 BD-09 坐标系，iOS 使用 WGS-84 坐标系，程序自动完成转换。
2. **路线插值** — 在稀疏路线点之间按固定时间步长（默认 0.2 秒）插值，确保模拟的运动轨迹在目标速度下保持平滑。
3. **随机扰动** — 每圈对路线施加垂直于轨迹方向的随机偏移，配合 sin² 平滑包络，让运动轨迹看起来自然不机械。
4. **速度变化** — 每圈速度在目标值附近随机浮动，避免配速过于恒定引起怀疑。
5. **位置推送** — 通过 `pymobiledevice3` 的 DVT `LocationSimulation` 服务将坐标持续发送到设备。

## 环境要求

- **操作系统**: Windows（需安装 iTunes）或 macOS
- **iOS 版本**: 18 及以上，需开启开发者模式
- **Python**: 3.10+
- **设备连接**: 同一时间只能连接一台 iPhone/iPad

## 快速开始

建议在Windows用户在Powershell(管理员)中运行，Mac用户全程sudo
```bash
# 1. 克隆项目
git clone https://github.com/jhy354/ChuangGao-iOSRealRun-Simplified.git
cd ChuangGao-iOSRealRun-Simplified

# 2. 安装依赖（建议使用虚拟环境）
pip install -r requirements.txt

# 3. 挂载开发者磁盘镜像（每次连接设备后需要执行一次）如果报错，见下方常见问题处
pymobiledevice3 mounter auto-mount

# 4. 运行
python main.py

# 按 Ctrl+C 停止程序，注意不要直接关闭窗口，否则无法恢复定位
```

## 配置

所有配置项都有合理的默认值，无需配置即可运行。如需自定义，可以创建 `config.yaml`：

```yaml
# 速度（米/秒），3.3 ≈ 11'52"/mile 步行配速
speed: 3.3

# 路线文件路径（百度地图 BD-09 坐标）
route_file: "route.txt"

# 位置更新时间间隔（秒）
dt: 0.2

# 每圈速度最大随机浮动范围
speed_variation: 15.0

# 路线随机偏移幅度（坐标度数）
route_deviation: 0.000025

# 隧道启动超时（秒）
tunnel_timeout: 30.0

# 开启调试日志
debug: false
```

也可以通过命令行参数覆盖：

```bash
python main.py -s 5.0 -r routes/ZJU_HN.txt --debug
```

### 命令行参数

| 参数 | 说明 |
|------|------|
| `-c, --config PATH` | YAML 配置文件路径（默认：`config.yaml`） |
| `-s, --speed M/S` | 目标速度（米/秒） |
| `-r, --route PATH` | 路线文件路径 |
| `--dt SECONDS` | 位置更新时间间隔 |
| `--debug` | 开启调试日志 |
| `--manual` | 手动隧道模式（自行输入 host:port） |

## 本地绘制路线

**直接在 OpenStreetMap 上点选（联网，无需注册或 AK）**

1. 在项目目录运行 `python route_editor.py`，浏览器自动打开 `http://127.0.0.1:8765/`。请保留项目中的 `leaflet/` 文件夹。
2. 拖动、缩放地图，或手动提交地点搜索（查询词发送至 Photon）。单击添加路线点，使用“撤销末点”修改，“查看全线”调整视野。
3. 下载路线后按下方说明运行。终端按 Ctrl+C 关闭服务。两种模式的草稿独立，刷新前请下载保存。

在线底图使用 [OpenStreetMap](https://www.openstreetmap.org/copyright) 公共服务，仅用于交互浏览，请遵守[使用规则](https://operations.osmfoundation.org/policies/tiles/)。[Photon](https://github.com/komoot/photon) 公共搜索仅适合偶尔查询。服务不可用时可切换到离线模式。

**离线绘制**

下载并解压仓库，用浏览器直接打开 [route_editor.html](route_editor.html)。无需 AK 或额外依赖。准备好百度 BD-09 坐标后，任选一种方式：

- **粘贴坐标**：在“路线点”中按顺序输入，每行一个 `经度,纬度`，例如 `116.310247,40.016436`。无底图时显示路线示意图。
- **在截图上绘制**：导入正北朝上的二维地图截图，选取两个靠近对角、经纬度都不同的地标，填写它们的 BD-09 坐标，然后按 A、B 顺序点击图中对应位置。接下来每点击一次就添加一个路线点。标定采用线性近似，适合小范围地图，精度取决于参考点和点击位置。

可用[百度地图坐标拾取器](https://lbs.baidu.com/maptool/getpoint)查询参考点。不要混用 WGS-84 或 GCJ-02 坐标。至少添加两个不同的路线点，程序会自动连接终点和起点。

点击“下载 route.txt”，把下载的文件另存到项目的 `routes/my_route.txt`，保留原有默认路线。运行：

```bash
python main.py -r routes/my_route.txt
```

## 路线文件格式

在线地图导出的点带有 `"crs":"WGS84"`，需使用新版 `route.py` 直接读取，不要删除标记。离线模式及旧文件默认使用 BD-09。文件包含用逗号分隔的坐标对象，外层不加方括号。经纬度可用数字或数字字符串：

```json
{"lng":116.310247,"lat":40.016436},{"lng":116.310652,"lat":40.016429}
```

## 项目结构

```
ChuangGao-iOSRealRun-Simplified/
├── route_editor.html  # 本地路线绘制与导出
├── main.py            # 入口，命令行解析和流程编排
├── config.py          # 配置管理（dataclass + YAML 加载）
├── geo_utils.py       # BD-09 → WGS-84 坐标转换、haversine 距离计算
├── route.py           # 路线加载、时间步插值、随机扰动
├── tunnel.py          # QUIC 隧道生命周期（asyncio 子进程）
├── simulation.py      # DVT 位置模拟引擎
├── config.yaml        # 可选配置文件
├── route.txt          # 默认路线（BD-09 坐标）
├── routes/            # 额外路线文件
└── requirements.txt   # Python 依赖
```

## 常见问题

**iOS 微信小程序能用吗？**

项目通过 iOS 的 `LocationSimulation` 设置设备定位，没有直接调用微信小程序接口。系统地图能显示模拟位置，不能据此确认具体小程序能否读取或采用该位置。目前没有小程序真机兼容性测试结果。

**为什么定位变了，步频仍然异常？**

程序仅发送经纬度，不写入计步或运动传感器数据。`speed` 控制沿路线移动的速度，`dt` 控制定位更新间隔，两者都不能设置步频。

**"请连接设备后按回车"**
- 确认设备已通过 USB 连接、已解锁、已信任此电脑。
- Windows 请确认 iTunes 已安装。
- 确保只连接了一台设备。

**"无法开启开发者模式"**
- **(重要)**如果在 **设置 → 隐私与安全性** 中找不到开发者选项开关，可以在电脑上下载[爱思助手](https://www.i4.cn/)，手机通过数据线连接到电脑后，在爱思助手的 **工具箱 → 虚拟定位** 中按照提示操作，随后手机上就会出现开发者选项开关。
- 在设置中开启后需要**重启设备**并输入密码，之后重新运行程序。

**隧道启动超时或挂载镜像时报错**
- 先执行 `pymobiledevice3 mounter auto-mount` 挂载开发者磁盘镜像。
- 检查开发者模式是否开启：**设置 → 隐私与安全性 → 开发者模式**。
- **(重要)**若始终无法挂载镜像，可以在每次虚拟跑步之前打开爱思助手，确保手机与电脑连接正常后，直接在**管理员模式的 PowerShell** 中运行 `python main.py`（爱思助手在连接设备时会自动处理镜像挂载，一般只要爱思助手连上了就不会报错）。
- 若无法建立tunnel，可以关闭所有vpn工具或加速器工具后重试

**定位没有恢复**
- 使用 `Ctrl+C` 终止程序，不要直接关闭终端窗口。
- 如果定位仍未恢复，重启手机即可。

**Windows 上提示没有需要的版本**
- 尝试不使用国内 pip 源：`pip install -r requirements.txt -i https://pypi.org/simple/`
- 各个pip包版本应尽量符合requirements.txt中的要求。

## 许可证

MIT — 详见 [LICENSE](LICENSE)。
