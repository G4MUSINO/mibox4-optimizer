// MiBOX4 Optimizer - lanzador de un solo archivo.
// Lleva dentro (recurso "app.zip") la app de PowerShell, sus idiomas y manuales. Al abrirse, la extrae a
// %LOCALAPPDATA%\MiBOX4 Optimizer\app\<versión>-<huella> (solo si aún no está) y la abre sin consola.
// Compila con el csc.exe de .NET Framework 4.x incluido en Windows (C# 5): ver build.ps1.
// Autor: GAMUSINO

using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Windows.Forms;

[assembly: AssemblyTitle("MiBOX4 Optimizer")]
[assembly: AssemblyProduct("MiBOX4 Optimizer")]
[assembly: AssemblyDescription("Optimiza la Xiaomi Mi Box S / Mi Box 4 (MIBOX4, Android TV 9) por adb")]
[assembly: AssemblyCompany("GAMUSINO")]
[assembly: AssemblyCopyright("GAMUSINO")]
[assembly: AssemblyVersion("1.5.0.0")]
[assembly: AssemblyFileVersion("1.5.0.0")]

static class Lanzador
{
    const string Version = "1.5";
    const string Script = "MiBOX4Optimizer.ps1";

    [STAThread]
    static int Main(string[] args)
    {
        try
        {
            byte[] zip = LeerRecurso("app.zip");
            string huella;
            using (SHA256 sha = SHA256.Create())
                huella = BitConverter.ToString(sha.ComputeHash(zip)).Replace("-", "").Substring(0, 12);

            string raiz = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "MiBOX4 Optimizer");
            string carpeta = Path.Combine(raiz, Path.Combine("app", Version + "-" + huella));
            string script = Path.Combine(carpeta, Script);

            if (!File.Exists(script))
            {
                // Se extrae a una carpeta temporal y se renombra al final: nunca queda una copia a medias.
                string temporal = carpeta + ".tmp";
                if (Directory.Exists(temporal)) Directory.Delete(temporal, true);
                Directory.CreateDirectory(temporal);
                using (MemoryStream ms = new MemoryStream(zip))
                using (ZipArchive archivo = new ZipArchive(ms, ZipArchiveMode.Read))
                    archivo.ExtractToDirectory(temporal);
                if (Directory.Exists(carpeta)) Directory.Delete(carpeta, true);
                Directory.Move(temporal, carpeta);
            }

            // Solo se reenvía "-Lang xx" (código de 2 letras); cualquier otro argumento se ignora.
            string extra = "";
            if (args.Length == 2 && args[0].Equals("-Lang", StringComparison.OrdinalIgnoreCase) && Regex.IsMatch(args[1], "^[a-z]{2}$"))
                extra = " -Lang " + args[1];

            string powershell = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.System), @"WindowsPowerShell\v1.0\powershell.exe");
            ProcessStartInfo psi = new ProcessStartInfo(powershell,
                "-NoProfile -ExecutionPolicy Bypass -STA -WindowStyle Hidden -File \"" + script + "\"" + extra);
            psi.UseShellExecute = false;
            psi.CreateNoWindow = true;
            psi.WorkingDirectory = carpeta;
            Process.Start(psi);
            return 0;
        }
        catch (Exception ex)
        {
            MessageBox.Show("MiBOX4 Optimizer no se pudo abrir / could not start:\n\n" + ex.Message,
                "MiBOX4 Optimizer", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }

    static byte[] LeerRecurso(string nombre)
    {
        using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream(nombre))
        using (MemoryStream ms = new MemoryStream())
        {
            if (s == null) throw new InvalidOperationException("Recurso no encontrado: " + nombre);
            s.CopyTo(ms);
            return ms.ToArray();
        }
    }
}
