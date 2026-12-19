using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

class RealRun {
    [STAThread]
    static void Main() {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        var info = new ProcessStartInfo(Path.Combine(root, "runtime", "pythonw.exe"), "-E -s main.py");
        info.WorkingDirectory = Path.Combine(root, "app");
        info.UseShellExecute = false;
        try {
            using (var child = Process.Start(info)) {
                child.WaitForExit();
                if (child.ExitCode != 0)
                    MessageBox.Show("RealRun failed to start. Check WebView2 and the extracted runtime folder.");
            }
        } catch (Exception e) {
            MessageBox.Show(e.Message, "RealRun");
        }
    }
}
