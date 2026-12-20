using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: System.Reflection.AssemblyTitle("RealRunUSB")]
[assembly: System.Reflection.AssemblyProduct("RealRunUSB")]
[assembly: System.Reflection.AssemblyVersion("2.0.3.0")]
[assembly: System.Reflection.AssemblyFileVersion("2.0.3.0")]

class RealRun {
    static bool HasWebView() {
        const string key = @"SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}";
        foreach (var hive in new[] {RegistryHive.LocalMachine, RegistryHive.CurrentUser}) {
            using (var root = RegistryKey.OpenBaseKey(hive, RegistryView.Registry32))
            using (var client = root.OpenSubKey(key)) {
                Version version;
                if (client != null && Version.TryParse(client.GetValue("pv") as string, out version)
                    && version > new Version(0,0,0,0)) return true;
            }
        }
        return false;
    }

    [STAThread]
    static void Main() {
        bool zh = System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "zh";
        string root = AppDomain.CurrentDomain.BaseDirectory;
        try {
            foreach (string file in new[] {@"runtime\pythonw.exe", @"runtime\python311.dll",
                    @"runtime\Lib\site-packages\webview\__init__.py",
                    @"runtime\Lib\site-packages\pymobiledevice3\remote\userspace_tunnel.py",
                    @"app\RealRunUSB.ico", @"app\main.py", @"app\image_mount.py", @"app\apple-root.pem",
                    @"app\i18n.js", @"app\desktop.js", @"app\route_editor.html", @"app\leaflet\leaflet.js"}) {
                if (!File.Exists(Path.Combine(root, file))) {
                    MessageBox.Show(zh ? "缺少 " + file + "，请完整解压便携包后再启动。" : "Missing " + file + ". Extract the entire ZIP and try again.", "RealRunUSB");
                    return;
                }
            }
            if (!HasWebView()) {
                if (MessageBox.Show(zh ? "未检测到 WebView2 运行时。打开微软官方下载页？安装后请重新启动。" : "WebView2 is missing. Open the Microsoft download page? Restart after installation.",
                        "RealRunUSB", MessageBoxButtons.YesNo) == DialogResult.Yes)
                    Process.Start("https://developer.microsoft.com/microsoft-edge/webview2/");
                return;
            }
            var info = new ProcessStartInfo(Path.Combine(root, "runtime", "pythonw.exe"), "-E -s main.py");
            info.WorkingDirectory = Path.Combine(root, "app");
            info.UseShellExecute = false;
            using (var child = Process.Start(info)) {
                child.WaitForExit();
                if (child.ExitCode != 0)
                    MessageBox.Show(zh ? "程序异常退出，请重新打开 RealRun 检查设备定位和运行环境。" : "RealRunUSB closed unexpectedly. Reopen it and check the device location.", "RealRunUSB");
            }
        } catch (Exception e) {
            MessageBox.Show(e.Message, "RealRunUSB");
        }
    }
}
