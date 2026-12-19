# RealRun · iOS 路线模拟桌面版

Windows 桌面应用。请仅在获授权的测试设备上使用。程序模拟定位，不生成步数或步频，未验证微信小程序兼容性。原命令行入口已移除。

## 启动

Windows x64 便携包请完整解压，双击 RealRun.exe。需安装 Microsoft Edge WebView2 运行时以及 Apple 设备驱动。自动隧道需要管理员权限，可右键 RealRun.exe 选择“以管理员身份运行”。不要单独移动 exe。

源码使用 Python 3.11，在独立环境安装 requirements.txt 后用 Python 打开 main.py，直接进入 GUI。RealRun.cs 是便携包启动器，使用同目录 runtime 下的 pythonw.exe 和 app 下的 main.py。

## 设备检查

用数据线连接一台 iPhone 或 iPad，解锁并信任电脑。点击“连接检查”核对 USB、配对、系统版本、管理员权限、开发者模式和镜像状态。检查是只读的，未检测不等于已关闭。

- 推荐 iOS 18 及以上。开发者模式可在设备“设置 → 隐私与安全性”中检查，按系统提示重启并确认。
- 镜像未挂载时点击“挂载镜像”，完成后重新检查。首次挂载可能需要联网。
- 已有隧道时，在“参数设置”中勾选手动隧道并填写 RSD 地址和端口。该模式允许连接其他主机，不依赖本机 USB 检查。

## 路线与运行

1. 在线地图可拖动缩放、搜索地点、单击选点，使用“撤销末点”或“清空”修正。至少两个不同点，终点自动返回起点。离线模式支持粘贴百度 BD-09 经纬度或用两个参考点标定正北朝上的局部截图。两种模式草稿独立，退出或导入前请保存。
2. “示例路线”加载 route.txt。“导入路线”读取逗号分隔的坐标对象，带 crs=WGS84 的点直接读取，旧文件默认按 BD-09 转换。导入后在在线地图预览。“导入配置”读取 YAML 及其所在目录下指定的路线。
3. 参数设置包含速度、更新间隔、配速浮动、偏移、分段数、隧道超时、调试日志和深色主题。保存到当前用户的 RealRun/settings.json，Windows 下位于本地应用数据目录。
4. 点击“开始运行”，在“运行日志”查看进度。点击“停止并恢复”或关闭窗口时，程序会尝试清除模拟定位并断开连接。请在设备上核实定位已恢复，必要时重启设备。

在线使用 [OpenStreetMap](https://www.openstreetmap.org/copyright) 公共底图，请遵守[使用规则](https://operations.osmfoundation.org/policies/tiles/)。提交的搜索词将发往 [Photon](https://github.com/komoot/photon)，仅适合偶尔查询。Leaflet 许可证见 leaflet/LICENSE。

## 测试

开发环境另装 Playwright 及 Chrome，在仓库根目录用 unittest discovery 运行 tests 目录。设备状态分支及取消清理使用模拟对象，无法替代真机连接验证。
