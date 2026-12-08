<#
.SYNOPSIS
    MiBOX4 Optimizer - lógica para optimizar la Xiaomi Mi Box S / "Mi Box 4" (MIBOX4, Android TV 9) por adb.

.DESCRIPTION
    Se carga desde MiBOX4Optimizer.ps1 (la interfaz). Contiene la receta de pasos, los paquetes
    protegidos, el envoltorio de adb, la copia de seguridad y el diario que permite deshacer.
    Cada comando se explica en el registro antes de ejecutarse. Los textos visibles están en
    lang\<idioma>.json. Compatible con Windows PowerShell 5.1.

.NOTES
    Autor:   GAMUSINO
    Versión: 1.5
#>
[Diagnostics.CodeAnalysis.SuppressMessageAttribute('PSAvoidUsingPositionalParameters', '',
    Justification = 'T (traducción) se llama siempre como T clave valor1 valor2...; con nombres sería ilegible.')]
param()

Set-StrictMode -Version 2

$script:Autor    = 'GAMUSINO'
$script:Version  = '1.5'
$script:Producto = 'MiBOX4 Optimizer'   # nombre de las carpetas de datos (Documentos y AppData\Local)
$script:Simulado = '__SIMULADO__'   # lo devuelve Write-Tv en modo simulación en lugar de la salida de adb

# ------------------------------------------------------------------ Idiomas
$script:LangDir = Join-Path $PSScriptRoot 'lang'
$script:Idiomas = [ordered]@{
    es = 'Español'; en = 'English'; de = 'Deutsch'; fr = 'Français'; it = 'Italiano'; pt = 'Português'
    ro = 'Română'; pl = 'Polski'; tr = 'Türkçe'; ru = 'Русский'; ar = 'العربية'
}
$script:IdiomasRtl = @('ar')
$script:Idioma = 'es'
$script:Txt = @{}
$script:TxtRespaldo = @{}

function Read-Idioma([string]$Codigo) {
    $h = @{}
    $p = Join-Path $script:LangDir "$Codigo.json"
    if (Test-Path $p) {
        $o = ConvertFrom-Json ([IO.File]::ReadAllText($p, [Text.Encoding]::UTF8))
        foreach ($pr in $o.PSObject.Properties) { $h[$pr.Name] = [string]$pr.Value }
    }
    return $h
}

function Set-Idioma {
    [Diagnostics.CodeAnalysis.SuppressMessageAttribute('PSUseShouldProcessForStateChangingFunctions', '',
        Justification = 'Solo cambia el idioma de la app en memoria, no el sistema.')]
    param([string]$Codigo)
    if (-not $script:Idiomas.Contains($Codigo)) { $Codigo = 'en' }
    $script:Idioma = $Codigo
    $script:Txt = Read-Idioma $Codigo
    if (-not $script:TxtRespaldo.Count) { $script:TxtRespaldo = Read-Idioma 'en' }
}

function Get-IdiomaSistema {
    $c = [Globalization.CultureInfo]::CurrentUICulture.TwoLetterISOLanguageName
    if ($script:Idiomas.Contains($c)) { return $c }
    return 'en'
}

function Test-Rtl { $script:IdiomasRtl -contains $script:Idioma }

# T 'clave' valor1 valor2 ... -> texto traducido con {0}, {1}... sustituidos (si falta, inglés; si no, la clave).
function T {
    param([string]$Clave, [Parameter(ValueFromRemainingArguments = $true)]$Valores)
    if ($script:Txt.ContainsKey($Clave)) { $s = $script:Txt[$Clave] }
    elseif ($script:TxtRespaldo.ContainsKey($Clave)) { $s = $script:TxtRespaldo[$Clave] }
    else { $s = $Clave }
    if ($Valores -and @($Valores).Count) { return ($s -f @($Valores)) }
    return $s
}

function Get-TituloPaso([string]$Id) { T "step.$Id.title" }
function Get-DescPaquete([string]$Pkg) { T "pkg.$Pkg" }

# ------------------------------------------------------------------ Receta
# Dispositivo para el que está hecha y probada la receta:
#   Xiaomi Mi Box S (MDZ-22-AB / MDZ-22-AG), vendida en algunos mercados como "Mi Box 4".
#   En el sistema: ro.product.model = MIBOX4, ro.product.device = oneday, Android TV 9.
$script:ModeloEsperado  = 'MIBOX4'
$script:DeviceEsperado  = 'oneday'
$script:AndroidEsperado = '9'
$script:Tvlauncher      = 'com.google.android.tvlauncher'
$script:LaunchersAlternativos = @(
    @{ Paquete = 'com.spocky.projengmenu'; Nombre = 'Projectivity Launcher' },
    @{ Paquete = 'me.efesser.flauncher';   Nombre = 'FLauncher' }
)
$script:DnsServidor = 'dns.adguard-dns.com'
$script:CmdHome = 'cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME'

# Paquetes que la app nunca deshabilita (pantalla negra / mando muerto si se tocan).
$script:Protegidos = @(
    'android', 'com.android.systemui', 'com.android.tv.settings', 'com.android.providers.settings',
    'com.android.providers.tv', 'mitv.service', 'com.google.android.tv',
    'com.droidlogic', 'com.droidlogic.overlay', 'com.droidlogic.ble',
    'com.android.bluetooth', 'com.android.inputdevices', 'com.google.android.tv.remote.service',
    'com.android.companiondevicemanager', 'com.google.android.tungsten.setupwraith',
    'com.google.android.packageinstaller', 'com.android.defcontainer', 'com.android.vending',
    'com.google.android.gms', 'com.google.android.gsf', 'com.google.android.webview',
    'com.google.android.inputmethod.latin', 'com.xiaomi.mitv.updateservice', 'com.xiaomi.mitv.res',
    'com.google.android.tvlauncher'   # solo el paso "launcher" lo desactiva, tras verificar el sustituto
)

# Títulos, descripciones y nombres de paquetes: claves step.<Id>.title / .desc y pkg.<paquete> en lang\*.json
# Cada app de un paso tiene su casilla; vienen marcadas todas salvo las de "Desmarcados".
# Mi TV+ y Pluto TV vienen desmarcados: son canales gratuitos que se conservan salvo que el usuario los marque.
$script:Pasos = @(
    [pscustomobject]@{ Id = 'anuncios'; Tipo = 'deshabilitar'; Marcado = $true; Paquetes = @(
        'com.google.android.tvrecommendations', 'com.mitv.tvhome.atv', 'com.mitv.tvhome.michannel',
        'com.xm.webcontent', 'android.autoinstalls.config.xiaomi.mibox3', 'android.autoinstalls.config.xioami.mibox3',
        'com.mitv.tvhome.mitvplus', 'tv.pluto.android')
        Desmarcados = @('com.mitv.tvhome.mitvplus', 'tv.pluto.android') },
    [pscustomobject]@{ Id = 'rastreo'; Tipo = 'deshabilitar'; Marcado = $true; Paquetes = @(
        'com.miui.tv.analytics', 'tv.alphonso.alphonso_eula', 'com.google.android.feedback',
        'com.google.android.tv.bugreportsender') },
    [pscustomobject]@{ Id = 'preinstaladas'; Tipo = 'deshabilitar'; Marcado = $true; Paquetes = @(
        'com.google.android.videos', 'com.google.android.play.games', 'com.google.android.youtube.tvmusic',
        'com.mitv.videoplayer', 'com.android.camera2', 'com.android.printspooler',
        'com.google.android.backdrop', 'com.mitv.milinkservice', 'com.google.android.marvin.talkback') },
    [pscustomobject]@{ Id = 'opcionales'; Tipo = 'deshabilitar'; Marcado = $false; Paquetes = @(
        'com.google.android.apps.mediashell', 'com.google.android.katniss', 'com.google.android.speech.pumpkin') },
    [pscustomobject]@{ Id = 'launcher'; Tipo = 'launcher'; Marcado = $true; Paquetes = @() },
    [pscustomobject]@{ Id = 'dns';      Tipo = 'dns';      Marcado = $true; Paquetes = @() },
    [pscustomobject]@{ Id = 'adid';     Tipo = 'adid';     Marcado = $true; Paquetes = @() }
)

# Selección app a app: paquete -> $true (se deshabilita) / $false (se conserva). La interfaz la cambia.
$script:Seleccion = @{}
foreach ($paso in $script:Pasos) {
    $desm = @(); if ($paso.PSObject.Properties['Desmarcados']) { $desm = $paso.Desmarcados }
    foreach ($pkg in $paso.Paquetes) { $script:Seleccion[$pkg] = ($desm -notcontains $pkg) }
}

# ------------------------------------------------------------------ Estado y registro
$script:AdbPath  = $null
$script:Target   = $null      # ip:puerto
$script:Device   = $null      # info del dispositivo conectado
$script:DryRun   = $false
$script:LogSink  = { param($Texto, $Tipo) Write-Information "[$Tipo] $Texto" -InformationAction Continue }   # la interfaz lo sustituye
$script:ServidorAdb = $false  # el servidor adb ya se ha arrancado sin redirección (ver Initialize-AdbServidor)
$script:Pump     = $null      # la interfaz lo usa para no congelarse mientras espera a adb
$script:DataRoot = Join-Path ([Environment]::GetFolderPath('MyDocuments')) $script:Producto
$script:LocalRoot = Join-Path $env:LOCALAPPDATA $script:Producto   # adb descargado y copia extraída del .exe

# Hasta la versión 1.4 la carpeta se llamaba "MiBoxLimpieza": se copia una vez para conservar diarios y copias
# (la antigua se deja intacta como respaldo).
$datosAntiguos = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'MiBoxLimpieza'
if ((Test-Path $datosAntiguos) -and -not (Test-Path $script:DataRoot)) { Copy-Item $datosAntiguos $script:DataRoot -Recurse }

function Write-Log([string]$Texto, [string]$Tipo = 'info') { & $script:LogSink $Texto $Tipo }
function Write-Explicacion([string]$Texto) { Write-Log "# $Texto" 'explain' }               # qué hace el siguiente comando
function Write-Item([string]$Texto, [string]$Tipo = 'info') { Write-Log "  $Texto" $Tipo }  # línea de resultado
function Invoke-Pump { if ($script:Pump) { & $script:Pump } }
function Wait-Intervalo([double]$Segundos) {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    while ($sw.Elapsed.TotalSeconds -lt $Segundos) { Invoke-Pump; Start-Sleep -Milliseconds 50 }
}

# Solo letras, números y . _ - / : -> evita que un diario.json manipulado inyecte órdenes en el shell de la TV.
function Test-ValorSeguro([string]$Valor) { $Valor -match '^[\w.\-/:]+$' }

# ------------------------------------------------------------------ adb
function Find-Adb {
    $c = @()
    $g = Get-Command adb -ErrorAction SilentlyContinue
    if ($g) { $c += $g.Source }
    $c += Join-Path $script:LocalRoot 'platform-tools\adb.exe'
    $c += Join-Path $env:LOCALAPPDATA 'MiBoxLimpieza\platform-tools\adb.exe'   # descargado con la versión 1.4 o anterior
    $c += Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
    $wg = Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Packages'
    if (Test-Path $wg) {
        Get-ChildItem $wg -Directory -Filter 'Google.PlatformTools*' -ErrorAction SilentlyContinue |
            ForEach-Object { $c += Join-Path $_.FullName 'platform-tools\adb.exe' }
    }
    $c += 'C:\platform-tools\adb.exe'
    foreach ($p in $c) { if ($p -and (Test-Path $p)) { $script:AdbPath = $p; return $p } }
    return $null
}

function Install-Adb {
    $dest = $script:LocalRoot
    $zip  = Join-Path $dest 'platform-tools.zip'
    $url  = 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip'
    New-Item -ItemType Directory -Force $dest | Out-Null
    Write-Explicacion (T 'exp.download' $dest)
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $wc = New-Object Net.WebClient
    try {
        $t = $wc.DownloadFileTaskAsync($url, $zip)
        while (-not $t.IsCompleted) { Invoke-Pump; Start-Sleep -Milliseconds 100 }
        if ($t.IsFaulted) { throw (T 'err.download' $t.Exception.InnerException.Message) }
    } finally { $wc.Dispose() }
    Write-Explicacion (T 'exp.unzip')
    Expand-Archive -Path $zip -DestinationPath $dest -Force
    Remove-Item $zip -Force
    return Find-Adb
}

function ConvertTo-Arg([string]$a) {
    if ($a -match '[\s"|&<>]') { return '"' + ($a -replace '"', '\"') + '"' }
    return $a
}

# El servidor adb se arranca aparte y SIN redirigir su salida. Si lo arrancase por sí solo un comando con la salida
# redirigida, el servidor heredaría esos canales y los mantendría abiertos: la app esperaría su final para siempre.
function Initialize-AdbServidor {
    if ($script:ServidorAdb) { return }
    $psi = New-Object Diagnostics.ProcessStartInfo
    $psi.FileName = $script:AdbPath; $psi.Arguments = 'start-server'
    $psi.UseShellExecute = $false; $psi.CreateNoWindow = $true
    $p = [Diagnostics.Process]::Start($psi)
    try {
        $sw = [Diagnostics.Stopwatch]::StartNew()
        while (-not $p.HasExited -and $sw.Elapsed.TotalSeconds -lt 20) { Invoke-Pump; Start-Sleep -Milliseconds 50 }
    } finally { $p.Dispose() }
    $script:ServidorAdb = $true
}

function Open-AdbProceso([string]$Argumentos, [switch]$SoloSalida) {
    Initialize-AdbServidor
    $psi = New-Object Diagnostics.ProcessStartInfo
    $psi.FileName = $script:AdbPath
    $psi.Arguments = $Argumentos
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = -not $SoloSalida
    $psi.CreateNoWindow = $true
    if (-not $SoloSalida) { $psi.StandardOutputEncoding = [Text.Encoding]::UTF8 }
    return [Diagnostics.Process]::Start($psi)
}

function Invoke-Adb {
    param([string[]]$Argumentos, [int]$Timeout = 60, [switch]$SinDestino)
    if (-not $script:AdbPath) { throw (T 'err.noAdb') }
    $all = @()
    if (-not $SinDestino -and $script:Target) { $all += '-s'; $all += $script:Target }
    $all += $Argumentos
    $p = Open-AdbProceso (($all | ForEach-Object { ConvertTo-Arg $_ }) -join ' ')
    try {
        $o = $p.StandardOutput.ReadToEndAsync()
        $e = $p.StandardError.ReadToEndAsync()
        $sw = [Diagnostics.Stopwatch]::StartNew()
        while (-not $p.HasExited) {
            Invoke-Pump; Start-Sleep -Milliseconds 30
            if ($sw.Elapsed.TotalSeconds -gt $Timeout) {
                try { $p.Kill() } catch { Write-Verbose "adb ya había terminado: $_" }
                break
            }
        }
        # Margen limitado para recoger la salida: nunca se espera indefinidamente (ver Initialize-AdbServidor).
        $sw.Restart()
        while (-not ($o.IsCompleted -and $e.IsCompleted) -and $sw.Elapsed.TotalSeconds -lt 5) { Invoke-Pump; Start-Sleep -Milliseconds 10 }
        $salida = ''
        if ($o.IsCompleted) { $salida += $o.Result }
        if ($e.IsCompleted) { $salida += $e.Result }
        return $salida.Trim()
    } finally { $p.Dispose() }
}

function Invoke-Shell([string]$Comando, [int]$Timeout = 60) { Invoke-Adb -Argumentos @('shell', $Comando) -Timeout $Timeout }

# Lectura: explica, ejecuta y devuelve la salida (no cambia nada en la TV).
function Read-Tv([string]$Explicacion, [string]$Comando, [switch]$Silencioso) {
    if (-not $Silencioso) { Write-Explicacion $Explicacion; Write-Log "> adb shell $Comando" 'cmd' }
    return Invoke-Shell $Comando
}

# Escritura: explica, ejecuta (o simula) y muestra la salida.
function Write-Tv([string]$Explicacion, [string]$Comando) {
    Write-Explicacion $Explicacion
    Write-Log "> adb shell $Comando" 'cmd'
    if ($script:DryRun) { Write-Item (T 'log.sim') 'dim'; return $script:Simulado }
    $o = Invoke-Shell $Comando
    if ($o) { Write-Item $o 'out' }
    return $o
}

# ------------------------------------------------------------------ Red y conexión
function Get-VpnActiva {
    try {
        Get-NetAdapter -ErrorAction Stop | Where-Object {
            $_.Status -eq 'Up' -and ($_.InterfaceDescription + ' ' + $_.Name) -match 'VPN|TAP-|WireGuard|Wintun|Proton|Nord|Express|OpenVPN|Surfshark|Mullvad'
        } | ForEach-Object { $_.Name }
    } catch { Write-Verbose "No se pudieron leer los adaptadores de red: $_"; @() }
}

function Get-IpLocal {
    try {
        Get-NetIPAddress -AddressFamily IPv4 -ErrorAction Stop | Where-Object {
            $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' -and $_.PrefixLength -ge 16 -and $_.PrefixLength -le 30
        } | ForEach-Object { $_.IPAddress }
    } catch { Write-Verbose "No se pudieron leer las IP locales: $_"; @() }
}

# Busca equipos con el puerto 5555 (adb) abierto en la red /24 del PC.
function Find-TvEnRed([int]$Puerto = 5555) {
    $encontrados = @()
    foreach ($ip in Get-IpLocal) {
        $base = ($ip -split '\.')[0..2] -join '.'
        Write-Explicacion (T 'exp.scan' $Puerto $base)
        $intentos = @()
        foreach ($i in 1..254) {
            $h = "$base.$i"
            if ($h -eq $ip) { continue }
            $c = New-Object Net.Sockets.TcpClient
            $intentos += [pscustomobject]@{ Ip = $h; Cliente = $c; Tarea = $c.ConnectAsync($h, $Puerto) }
        }
        Wait-Intervalo 1.5
        foreach ($x in $intentos) {
            if ($x.Tarea.IsCompleted -and -not $x.Tarea.IsFaulted -and $x.Cliente.Connected) { $encontrados += $x.Ip }
            $x.Cliente.Dispose()
        }
    }
    return $encontrados
}

function Connect-Tv([string]$Ip, [int]$Puerto = 5555) {
    $script:Target = "$($Ip.Trim()):$Puerto"
    $script:Device = $null
    Write-Explicacion (T 'exp.connect')
    Write-Log "> adb connect $script:Target" 'cmd'
    $o = Invoke-Adb -Argumentos @('connect', $script:Target) -SinDestino -Timeout 20
    Write-Item $o 'out'
    $estado = Invoke-Adb -Argumentos @('get-state') -Timeout 10
    if ($estado -match 'offline') {
        Write-Explicacion (T 'exp.offline')
        Write-Log '> adb kill-server  /  adb connect' 'cmd'
        Invoke-Adb -Argumentos @('kill-server') -SinDestino -Timeout 15 | Out-Null
        $script:ServidorAdb = $false   # el siguiente comando lo volverá a arrancar sin redirección
        Wait-Intervalo 1
        $o = Invoke-Adb -Argumentos @('connect', $script:Target) -SinDestino -Timeout 20
        Write-Item $o 'out'
        Wait-Intervalo 2
        $estado = Invoke-Adb -Argumentos @('get-state') -Timeout 10
    }
    if ($estado -match 'unauthorized' -or $o -match 'authenticate') { return 'no_autorizado' }
    if ($estado -ne 'device') { return 'sin_conexion' }
    return 'ok'
}

function Get-DeviceInfo {
    $modelo = Read-Tv (T 'exp.model') 'getprop ro.product.model'
    $android = Read-Tv (T 'exp.android') 'getprop ro.build.version.release'
    $interno = Read-Tv (T 'exp.internal') 'getprop ro.product.device'
    $fab = Read-Tv (T 'exp.maker') 'getprop ro.product.manufacturer' -Silencioso
    $serie = Read-Tv (T 'exp.serial') 'getprop ro.serialno' -Silencioso
    if (-not $serie) { $serie = ($script:Target -replace '[:.]', '_') }
    $motivos = @()
    if ($modelo -ne $script:ModeloEsperado) { $motivos += (T 'why.model' $modelo $script:ModeloEsperado) }
    if ($interno -ne $script:DeviceEsperado) { $motivos += (T 'why.internal' $interno $script:DeviceEsperado) }
    if ($android -ne $script:AndroidEsperado) {
        if ($android -like '8*') { $motivos += (T 'why.android8' $android) }
        else { $motivos += (T 'why.android' $android $script:AndroidEsperado) }
    }
    $script:Device = [pscustomobject]@{
        Modelo = $modelo; Interno = $interno; Android = $android; Fabricante = $fab; Serie = $serie
        Compatible = ($motivos.Count -eq 0); Motivos = $motivos
        Carpeta = Join-Path $script:DataRoot ("{0}_{1}" -f ($modelo -replace '[^\w-]', ''), ($serie -replace '[^\w-]', '_'))
    }
    New-Item -ItemType Directory -Force $script:Device.Carpeta | Out-Null
    return $script:Device
}

# ------------------------------------------------------------------ Consultas a la TV
function Get-Paquete([string]$Opciones = '') {
    $o = Invoke-Shell "pm list packages $Opciones"
    @($o -split "`r?`n" | Where-Object { $_ -like 'package:*' } | ForEach-Object { $_.Substring(8).Trim() })
}

function Get-HomeActual {
    $o = Invoke-Shell $script:CmdHome
    ($o -split "`r?`n" | Where-Object { $_ -match '^\S+/\S+$' } | Select-Object -Last 1)
}

function Get-LauncherDisponible {
    $o = Invoke-Shell ($script:CmdHome -replace 'resolve-activity', 'query-activities')
    @($o -split "`r?`n" | ForEach-Object { $_.Trim() } | Where-Object { $_ -match '^\S+/\S+$' })
}

function Get-AppPrimerPlano {
    $o = Invoke-Shell 'dumpsys activity activities | grep mResumedActivity'
    if ($o -match 'u0 (\S+)/') { return $Matches[1] }
    return ''
}

function Get-Ajuste([string]$Clave) {
    $v = Invoke-Shell "settings get global $Clave"
    if ($v -eq 'null' -or -not $v) { return $null }
    return $v
}

function Test-Resuelve([string]$Dominio) {
    $o = Invoke-Shell "ping -c 1 -W 3 $Dominio 2>&1" 15
    if ($o -match '\((\d+\.\d+\.\d+\.\d+)\)') { return $Matches[1] }
    return $null
}

# ------------------------------------------------------------------ Diario (para deshacer)
function Get-DiarioPath { Join-Path $script:Device.Carpeta 'diario.json' }

function Get-Diario {
    $p = Get-DiarioPath
    $l = New-Object Collections.ArrayList
    if (Test-Path $p) {
        $txt = [IO.File]::ReadAllText($p, [Text.Encoding]::UTF8)
        if ($txt.Trim()) {
            $arr = ConvertFrom-Json $txt          # en PS 5.1 un array JSON llega como un único objeto: se recorre con foreach
            foreach ($x in $arr) { [void]$l.Add($x) }
        }
    }
    return ,$l
}

function Save-Diario($Diario) {
    $json = ConvertTo-Json -InputObject @($Diario) -Depth 5
    [IO.File]::WriteAllText((Get-DiarioPath), $json, (New-Object Text.UTF8Encoding $false))
}

function Add-Diario([string]$Lote, [string]$Paso, [string]$Tipo, [string]$Objetivo, $Previo, $Nuevo) {
    if ($script:DryRun) { return }
    $d = Get-Diario
    [void]$d.Add([pscustomobject]@{
        n = $d.Count + 1; lote = $Lote; paso = $Paso; tipo = $Tipo; objetivo = $Objetivo
        previo = $Previo; nuevo = $Nuevo; fecha = (Get-Date).ToString('s'); deshecho = $false
    })
    Save-Diario $d
}

function Get-CambioPendiente { $d = Get-Diario; @($d | Where-Object { -not $_.deshecho }) }

# ------------------------------------------------------------------ Copia de seguridad
function Backup-Tv {
    $dir = Join-Path $script:Device.Carpeta ('copias\' + (Get-Date -Format 'yyyy-MM-dd_HHmm'))
    New-Item -ItemType Directory -Force $dir | Out-Null
    Write-Log ('# ' + (T 'bk.title' $dir)) 'title'
    Write-Explicacion (T 'exp.listPkgs')
    Write-Log '> adb shell pm list packages -u -f / -e / -d / -s' 'cmd'
    $todos = @((Invoke-Shell 'pm list packages -u -f') -split "`r?`n" | Where-Object { $_ -like 'package:*' })
    $hab = Get-Paquete '-e'; $des = Get-Paquete '-d'; $sis = Get-Paquete '-s -u'; $inst = Get-Paquete ''
    $filas = foreach ($l in $todos) {
        $s = $l.Substring(8).Trim(); $i = $s.LastIndexOf('='); $pkg = $s.Substring($i + 1)
        $estado = 'unknown'
        if ($inst -notcontains $pkg) { $estado = 'uninstalled_for_user' }
        elseif ($des -contains $pkg) { $estado = 'disabled' }
        elseif ($hab -contains $pkg) { $estado = 'enabled' }
        $tipo = 'third_party'; if ($sis -contains $pkg) { $tipo = 'system' }
        [pscustomobject]@{ package = $pkg; state = $estado; type = $tipo; apk_path = $s.Substring(0, $i) }
    }
    $filas | Sort-Object package | Export-Csv (Join-Path $dir 'paquetes.csv') -NoTypeInformation -Encoding UTF8
    Write-Item (T 'bk.saved' @($filas).Count) 'out'

    $launcher = Read-Tv (T 'exp.readHome') $script:CmdHome
    $dns = "private_dns_mode=$(Get-Ajuste 'private_dns_mode')`r`nprivate_dns_specifier=$(Get-Ajuste 'private_dns_specifier')"
    $info = "$(T 'app.name') v$script:Version (author: $script:Autor)`r`nDate: $(Get-Date -Format s)`r`n" +
        "Model: $($script:Device.Modelo) ($($script:Device.Interno))  Android: $($script:Device.Android)  Serial: $($script:Device.Serie)`r`n`r`n" +
        "[Launcher]`r`n$launcher`r`n`r`n[Private DNS]`r`n$dns"
    [IO.File]::WriteAllText((Join-Path $dir 'estado.txt'), $info, [Text.Encoding]::UTF8)

    Write-Explicacion (T 'exp.screencap')
    Write-Log '> adb exec-out screencap -p' 'cmd'
    Save-Captura (Join-Path $dir 'captura.png')
    Write-Item (T 'bk.done' $dir) 'ok'
    return $dir
}

function Save-Captura([string]$Ruta) {
    $p = Open-AdbProceso "-s $script:Target exec-out screencap -p" -SoloSalida
    $fs = [IO.File]::Create($Ruta)
    try {
        $t = $p.StandardOutput.BaseStream.CopyToAsync($fs)
        while (-not $t.IsCompleted) { Invoke-Pump; Start-Sleep -Milliseconds 30 }
    } finally { $fs.Close(); $p.Dispose() }
    if ((Get-Item $Ruta).Length -eq 0) { Remove-Item $Ruta }   # adb no devolvió imagen: no se deja un PNG vacío
}

# ------------------------------------------------------------------ Aplicar pasos
function Get-NuevoLote { (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + (Get-Random -Maximum 999) }

function Invoke-Paso($Paso) {
    Write-Log '' 'info'
    Write-Log "=== $(Get-TituloPaso $Paso.Id) ===" 'title'
    $lote = Get-NuevoLote
    switch ($Paso.Tipo) {
        'deshabilitar' { return Invoke-PasoDeshabilitar $Paso $lote }
        'launcher'     { return Invoke-PasoLauncher $Paso $lote }
        'dns'          { return Invoke-PasoAdguard $Paso $lote }
        'adid'         { return Invoke-PasoIdPublicidad }
    }
}

function Invoke-PasoDeshabilitar($Paso, [string]$Lote) {
    Write-Explicacion (T 'exp.queryPkgs')
    $inst = Get-Paquete ''
    $des = Get-Paquete '-d'
    foreach ($pkg in $Paso.Paquetes) {
        $desc = Get-DescPaquete $pkg
        if (-not $script:Seleccion[$pkg]) { Write-Item (T 'dis.unchecked' $pkg $desc) 'dim'; continue }
        if ($script:Protegidos -contains $pkg) { Write-Item (T 'dis.protected' $pkg) 'warn'; continue }
        if ($inst -notcontains $pkg) { Write-Item (T 'dis.notInstalled' $pkg $desc) 'dim'; continue }
        if ($des -contains $pkg) { Write-Item (T 'dis.already' $pkg $desc) 'dim'; continue }
        $o = Write-Tv (T 'exp.disable' $desc) "pm disable-user --user 0 $pkg"
        if ($o -ne $script:Simulado -and $o -notmatch 'new state: disabled-user') { Write-Item (T 'dis.error' $pkg) 'error'; return $false }
        Add-Diario -Lote $Lote -Paso $Paso.Id -Tipo 'paquete' -Objetivo $pkg -Previo 'enabled' -Nuevo 'disabled-user'
    }
    return $true
}

function Invoke-PasoLauncher($Paso, [string]$Lote) {
    if ((Get-Paquete '-d') -contains $script:Tvlauncher) { Write-Item (T 'ln.already') 'dim'; return $true }
    Write-Explicacion (T 'exp.findHomes')
    $homes = Get-LauncherDisponible
    $alt = $null
    foreach ($l in $script:LaunchersAlternativos) {
        $m = $homes | Where-Object { $_ -like "$($l.Paquete)/*" } | Select-Object -First 1
        if ($m) { $alt = [pscustomobject]@{ Componente = $m; Paquete = $l.Paquete; Nombre = $l.Nombre }; break }
    }
    if (-not $alt) { Write-Item (T 'ln.none') 'error'; return $false }
    Write-Item (T 'ln.found' $alt.Nombre $alt.Componente) 'ok'
    $previo = Get-HomeActual
    Write-Item (T 'ln.current' $previo) 'out'

    if ($script:DryRun) {
        Write-Log "> adb shell am start -n $($alt.Componente)" 'cmd'
        Write-Item (T 'ln.simOpen') 'dim'
    } else {
        Write-Tv (T 'exp.openLauncher' $alt.Nombre) "am start -n $($alt.Componente)" | Out-Null
        Wait-Intervalo 4
        $fg = Get-AppPrimerPlano
        if ($fg -ne $alt.Paquete) { Write-Item (T 'ln.notOpened' $alt.Nombre $fg) 'error'; return $false }
        Write-Item (T 'ln.works' $alt.Nombre) 'ok'
    }

    $o = Write-Tv (T 'exp.setHome' $alt.Nombre) "cmd package set-home-activity $($alt.Componente)"
    if ($o -ne $script:Simulado -and $o -notmatch 'Success') { Write-Item (T 'ln.setFail') 'error'; return $false }
    Add-Diario -Lote $Lote -Paso $Paso.Id -Tipo 'home' -Objetivo 'home' -Previo $previo -Nuevo $alt.Componente

    $o = Write-Tv (T 'exp.disableTv') "pm disable-user --user 0 $script:Tvlauncher"
    if ($o -ne $script:Simulado -and $o -notmatch 'disabled-user') { Write-Item (T 'ln.disFail') 'error'; Undo-Lote $Lote | Out-Null; return $false }
    Add-Diario -Lote $Lote -Paso $Paso.Id -Tipo 'paquete' -Objetivo $script:Tvlauncher -Previo 'enabled' -Nuevo 'disabled-user'

    if (-not $script:DryRun) {
        Write-Tv (T 'exp.pressHome') 'input keyevent KEYCODE_HOME' | Out-Null
        Wait-Intervalo 4
        $fg = Get-AppPrimerPlano
        if ($fg -ne $alt.Paquete) { Write-Item (T 'ln.homeFail' $alt.Nombre $fg) 'error'; Undo-Lote $Lote | Out-Null; return $false }
        Write-Item (T 'ln.done' $alt.Nombre) 'ok'
    }
    return $true
}

function Invoke-PasoAdguard($Paso, [string]$Lote) {
    Write-Explicacion (T 'exp.readDns')
    $modo = Get-Ajuste 'private_dns_mode'; $serv = Get-Ajuste 'private_dns_specifier'
    Write-Item (T 'dns.now' $modo $serv) 'out'
    if ($modo -eq 'hostname' -and $serv -eq $script:DnsServidor) { Write-Item (T 'dns.already') 'dim'; return $true }
    Write-Tv (T 'exp.dnsServer' $script:DnsServidor) "settings put global private_dns_specifier $script:DnsServidor" | Out-Null
    Add-Diario -Lote $Lote -Paso $Paso.Id -Tipo 'ajuste' -Objetivo 'private_dns_specifier' -Previo $serv -Nuevo $script:DnsServidor
    Write-Tv (T 'exp.dnsMode') 'settings put global private_dns_mode hostname' | Out-Null
    Add-Diario -Lote $Lote -Paso $Paso.Id -Tipo 'ajuste' -Objetivo 'private_dns_mode' -Previo $modo -Nuevo 'hostname'
    if ($script:DryRun) { return $true }
    Wait-Intervalo 5
    Write-Explicacion (T 'exp.checkNet')
    $g = Test-Resuelve 'google.com'; $n = Test-Resuelve 'netflix.com'
    Write-Item "google.com -> $g   netflix.com -> $n" 'out'
    if (-not $g -or $g -eq '0.0.0.0' -or $g -eq '127.0.0.1') {
        Write-Item (T 'dns.noResolve') 'error'
        Undo-Lote $Lote | Out-Null; return $false
    }
    # Subdominio inventado: no puede estar en la caché DNS de Android, así que la respuesta es la real.
    $prueba = 'check' + (Get-Random -Minimum 10000 -Maximum 99999) + '.doubleclick.net'
    Write-Explicacion (T 'exp.checkBlock' $prueba)
    $d = Test-Resuelve $prueba
    Write-Item "$prueba -> $d  $(T 'dns.blockedHint')" 'out'
    if ($d -ne '0.0.0.0' -and $d -ne '127.0.0.1') {
        Write-Item (T 'dns.notBlocked') 'error'
        Undo-Lote $Lote | Out-Null; return $false
    }
    Write-Item (T 'dns.ok') 'ok'
    return $true
}

function Invoke-PasoIdPublicidad {
    $o = Write-Tv (T 'exp.adsScreen') 'am start -a com.google.android.gms.settings.ADS_PRIVACY'
    if ($o -ne $script:Simulado -and $o -match 'Error') { Write-Item (T 'adid.fail') 'warn' }
    Write-Item (T 'adid.instr') 'warn'
    return 'manual'
}

# ------------------------------------------------------------------ Deshacer
function Undo-Entrada($e) {
    if (-not (Test-ValorSeguro $e.objetivo) -or ($e.previo -and -not (Test-ValorSeguro $e.previo))) {
        Write-Item (T 'un.error' $e.objetivo) 'error'; return $false
    }
    switch ($e.tipo) {
        'paquete' {
            $o = Write-Tv (T 'exp.enable' $e.objetivo) "pm enable $($e.objetivo)"
            return ($o -eq $script:Simulado -or $o -match 'new state: enabled')
        }
        'home' {
            if (-not $e.previo) { Write-Item (T 'un.noPrev') 'warn'; return $true }
            $o = Write-Tv (T 'exp.homeBack' $e.previo) "cmd package set-home-activity $($e.previo)"
            return ($o -eq $script:Simulado -or $o -match 'Success')
        }
        'ajuste' {
            if ($e.previo) {
                $o = Write-Tv (T 'exp.restoreSetting' $e.objetivo $e.previo) "settings put global $($e.objetivo) $($e.previo)"
            } else {
                $o = Write-Tv (T 'exp.delSetting' $e.objetivo) "settings delete global $($e.objetivo)"
            }
            if ($e.objetivo -eq 'private_dns_mode') { Write-Item (T 'un.dnsCache') 'dim' }
            return ($o -notmatch 'Exception|Error|Unknown')
        }
    }
    return $false
}

function Undo-Conjunto($Entradas) {
    $d = Get-Diario
    $ok = $true
    foreach ($e in ($Entradas | Sort-Object n -Descending)) {
        if (Undo-Entrada $e) {
            if (-not $script:DryRun) { $d | Where-Object { $_.n -eq $e.n } | ForEach-Object { $_.deshecho = $true } }
        } else { Write-Item (T 'un.error' $e.objetivo) 'error'; $ok = $false }
    }
    if (-not $script:DryRun) {
        Save-Diario $d
        if ($Entradas | Where-Object { $_.tipo -eq 'home' }) { Write-Tv (T 'exp.homeRestored') 'input keyevent KEYCODE_HOME' | Out-Null }
    }
    return $ok
}

function Undo-Lote([string]$Lote) {
    Write-Log ('# ' + (T 'un.title')) 'title'
    Undo-Conjunto @(Get-CambioPendiente | Where-Object { $_.lote -eq $Lote })
}

function Undo-UltimoPaso {
    $p = Get-CambioPendiente
    if (-not $p) { Write-Item (T 'un.none') 'dim'; return $true }
    $ultimo = ($p | Sort-Object n | Select-Object -Last 1).lote
    $entradas = @($p | Where-Object { $_.lote -eq $ultimo })
    Write-Log '' 'info'
    Write-Log (T 'un.lastTitle' (Get-TituloPaso $entradas[0].paso) $entradas.Count) 'title'
    Undo-Conjunto $entradas
}

function Undo-Todo {
    $p = Get-CambioPendiente
    if (-not $p) { Write-Item (T 'un.none') 'dim'; return $true }
    Write-Log '' 'info'
    Write-Log (T 'un.allTitle' @($p).Count) 'title'
    Undo-Conjunto $p
}

Set-Idioma 'es'
