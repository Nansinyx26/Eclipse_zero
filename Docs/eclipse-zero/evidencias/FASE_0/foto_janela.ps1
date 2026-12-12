param([int]$ProcId, [string]$Saida)
# Captura só a janela principal do processo (o jogo), para a evidência do baseline.
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class Jan { [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Ri, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r); }
"@
$p = Get-Process -Id $ProcId -ErrorAction SilentlyContinue
if (-not $p -or $p.MainWindowHandle -eq 0) { exit 1 }
$r = New-Object Jan+R
[void][Jan]::GetWindowRect($p.MainWindowHandle, [ref]$r)
$w = $r.Ri - $r.L; $h = $r.B - $r.T
if ($w -le 0 -or $h -le 0) { exit 1 }
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
$bmp.Save($Saida, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
