<#
.SYNOPSIS
    Compila "MiBOX4 Optimizer.exe" y monta la carpeta de distribución con sus manuales.
.DESCRIPTION
    1. Empaqueta la app (scripts, idiomas, manuales, icono) en app.zip.
    2. Compila Launcher.cs con el csc.exe de .NET Framework 4.x incluido en Windows, con app.zip como recurso.
    3. Copia el .exe y los README_xx.txt a la carpeta de salida.
.NOTES
    Autor: GAMUSINO
#>
param([string]$Salida = (Join-Path $PSScriptRoot '..\..\dist\MiBOX4 Optimizer (EXE)'))
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$app = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))   # windows/ del repositorio
$Salida = [IO.Path]::GetFullPath($Salida)
$net = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319'
$csc = Join-Path $net 'csc.exe'
if (-not (Test-Path $csc)) { throw "No se encontró el compilador de C# de .NET Framework: $csc" }
if (-not (Test-Path (Join-Path $app 'MiBOX4Optimizer.ico'))) { & (Join-Path $PSScriptRoot 'make-icon.ps1') }

# 1. app.zip (solo lo que necesita la app; el .bat no hace falta dentro del .exe)
$obra = Join-Path $env:TEMP ('mibox4-build-' + [guid]::NewGuid().ToString('N'))
$staging = Join-Path $obra 'app'
New-Item -ItemType Directory -Force (Join-Path $staging 'lang') | Out-Null
Copy-Item (Join-Path $app 'MiBOX4Optimizer.ps1'), (Join-Path $app 'MiBOX4Optimizer.Core.ps1'), (Join-Path $app 'MiBOX4Optimizer.ico') $staging
Copy-Item (Join-Path $app 'README_*.txt') $staging
Copy-Item (Join-Path $app 'lang\*.json') (Join-Path $staging 'lang')
$zip = Join-Path $obra 'app.zip'
[IO.Compression.ZipFile]::CreateFromDirectory($staging, $zip, [IO.Compression.CompressionLevel]::Optimal, $false)

# 2. Compilar
New-Item -ItemType Directory -Force $Salida | Out-Null
$exe = Join-Path $Salida 'MiBOX4 Optimizer.exe'
$argumentos = @('/nologo', '/target:winexe', '/optimize+', '/platform:anycpu',
    "/out:$exe", "/win32icon:$(Join-Path $app 'MiBOX4Optimizer.ico')", "/resource:$zip,app.zip",
    "/r:$(Join-Path $net 'System.IO.Compression.dll')", "/r:$(Join-Path $net 'System.IO.Compression.FileSystem.dll')",
    '/r:System.Windows.Forms.dll', (Join-Path $PSScriptRoot 'Launcher.cs'))
& $csc $argumentos
if ($LASTEXITCODE -ne 0) { throw "csc.exe terminó con código $LASTEXITCODE" }

# 3. Manuales junto al .exe
Copy-Item (Join-Path $app 'README_*.txt') $Salida -Force
Remove-Item $obra -Recurse -Force
"Compilado: $exe ($([math]::Round((Get-Item $exe).Length / 1KB)) KB)"
