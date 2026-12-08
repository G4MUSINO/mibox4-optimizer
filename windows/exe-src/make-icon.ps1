<#
.SYNOPSIS
    Genera MiBOX4Optimizer.ico (16, 32, 48 y 256 px, con imágenes PNG dentro del .ico).
.NOTES
    Autor: GAMUSINO
#>
param([string]$Salida = (Join-Path $PSScriptRoot '..\MiBOX4Optimizer.ico'))
Add-Type -AssemblyName System.Drawing

function New-IconoPng([int]$Lado) {
    $bmp = New-Object Drawing.Bitmap $Lado, $Lado
    $g = [Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'; $g.Clear([Drawing.Color]::Transparent)
    # Cuadrado redondeado con degradado azul -> violeta
    $r = [Math]::Max(2, [int]($Lado * 0.22)); $m = [Math]::Max(0, [int]($Lado * 0.03)); $w = $Lado - 2 * $m
    $ruta = New-Object Drawing.Drawing2D.GraphicsPath
    $ruta.AddArc($m, $m, 2 * $r, 2 * $r, 180, 90); $ruta.AddArc($m + $w - 2 * $r, $m, 2 * $r, 2 * $r, 270, 90)
    $ruta.AddArc($m + $w - 2 * $r, $m + $w - 2 * $r, 2 * $r, 2 * $r, 0, 90); $ruta.AddArc($m, $m + $w - 2 * $r, 2 * $r, 2 * $r, 90, 90)
    $ruta.CloseFigure()
    $degradado = New-Object Drawing.Drawing2D.LinearGradientBrush((New-Object Drawing.Point 0, 0), (New-Object Drawing.Point $Lado, $Lado),
        [Drawing.Color]::FromArgb(29, 78, 216), [Drawing.Color]::FromArgb(124, 58, 237))
    $g.FillPath($degradado, $ruta)
    # Franja inferior más clara: sugiere la caja de TV
    if ($Lado -ge 32) {
        $franja = New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(60, 255, 255, 255))
        $h = [int]($Lado * 0.08); $g.FillRectangle($franja, [int]($Lado * 0.22), [int]($Lado * 0.80), [int]($Lado * 0.56), $h)
    }
    # "M4" en blanco
    $tam = $Lado * 0.42
    $fuente = New-Object Drawing.Font('Segoe UI', [float]$tam, [Drawing.FontStyle]::Bold, [Drawing.GraphicsUnit]::Pixel)
    $formato = New-Object Drawing.StringFormat; $formato.Alignment = 'Center'; $formato.LineAlignment = 'Center'
    $g.DrawString('M4', $fuente, [Drawing.Brushes]::White, (New-Object Drawing.RectangleF 0, (-$Lado * 0.04), $Lado, $Lado), $formato)
    $g.Dispose()
    $ms = New-Object IO.MemoryStream; $bmp.Save($ms, [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    return ,$ms.ToArray()
}

$lados = 16, 32, 48, 256
$pngs = @(); foreach ($l in $lados) { $pngs += ,(New-IconoPng $l) }
$fs = [IO.File]::Create([IO.Path]::GetFullPath($Salida)); $bw = New-Object IO.BinaryWriter $fs
try {
    $bw.Write([uint16]0); $bw.Write([uint16]1); $bw.Write([uint16]$lados.Count)   # cabecera ICO
    $offset = 6 + 16 * $lados.Count
    for ($i = 0; $i -lt $lados.Count; $i++) {
        $l = $lados[$i]; $b = $(if ($l -ge 256) { 0 } else { $l })
        $bw.Write([byte]$b); $bw.Write([byte]$b); $bw.Write([byte]0); $bw.Write([byte]0)
        $bw.Write([uint16]1); $bw.Write([uint16]32); $bw.Write([uint32]$pngs[$i].Length); $bw.Write([uint32]$offset)
        $offset += $pngs[$i].Length
    }
    foreach ($p in $pngs) { $bw.Write($p) }
} finally { $bw.Close() }
"Icono creado: $([IO.Path]::GetFullPath($Salida)) ($((Get-Item $Salida).Length) bytes)"
