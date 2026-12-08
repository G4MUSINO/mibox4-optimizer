<#
.SYNOPSIS
    MiBOX4 Optimizer - interfaz para optimizar una Xiaomi Mi Box S / "Mi Box 4" (MIBOX4, Android TV 9) por adb.

.DESCRIPTION
    Ventana de Windows (WinForms) sobre MiBOX4Optimizer.Core.ps1. Muestra un aviso de seguridad con selector
    de idioma, conecta con la MIBOX4, aplica los pasos marcados explicando cada comando y permite deshacerlos.
    Se abre con "MiBOX4 Optimizer.bat" o con "MiBOX4 Optimizer.exe".
    Compatible con Windows PowerShell 5.1 (incluido en Windows 10/11).

.PARAMETER Lang
    Código de idioma con el que abrir la app (es, en, de, fr, it, pt, ro, pl, tr, ru, ar).
    Si se omite, se usa el último elegido o, la primera vez, el idioma de Windows.

.EXAMPLE
    powershell -STA -File MiBOX4Optimizer.ps1 -Lang de

.NOTES
    Autor:   GAMUSINO
    Versión: 1.5
#>
[Diagnostics.CodeAnalysis.SuppressMessageAttribute('PSAvoidUsingPositionalParameters', '',
    Justification = 'New-Ctl (tipo x y ancho alto) y T (clave valores) tienen firma fija; con nombres la maqueta sería ilegible.')]
[Diagnostics.CodeAnalysis.SuppressMessageAttribute('PSUseShouldProcessForStateChangingFunctions', '',
    Justification = 'Las funciones New-/Set-/Update- de este archivo solo crean o repintan controles de la ventana.')]
param([string]$Lang = '')

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
# Nítida en pantallas con escala (125 %, 150 %...): la app dibuja a su tamaño real y escala los controles.
try {
    Add-Type -Namespace Win32 -Name Dpi -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();'
    [void][Win32.Dpi]::SetProcessDPIAware()
} catch { Write-Verbose "Sin soporte de DPI: la ventana se verá escalada por Windows. $_" }
[Windows.Forms.Application]::EnableVisualStyles()
. (Join-Path $PSScriptRoot 'MiBOX4Optimizer.Core.ps1')

$script:CopiaHecha = $false
$script:DispositivoAceptado = $false
$script:EstadoDisp = 'none'
$script:LogLenInicio = -1
$script:VpnActivas = @()
$script:AvisoDlg = $null; $script:AvisoCmb = $null
$configPath = Join-Path $script:DataRoot 'config.json'
New-Item -ItemType Directory -Force $script:DataRoot | Out-Null

# ------------------------------------------------------------------ Configuración e idioma inicial
$script:Config = @{ ultimaIp = ''; idioma = '' }
try {
    if (Test-Path $configPath) {
        $c = Get-Content $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
        foreach ($pr in $c.PSObject.Properties) { $script:Config[$pr.Name] = [string]$pr.Value }
    }
} catch { Write-Verbose "config.json ilegible; se usan los valores por defecto. $_" }
$idiomaInicial = $Lang
if (-not $idiomaInicial) { $idiomaInicial = $script:Config.idioma }
if (-not $idiomaInicial) { $idiomaInicial = Get-IdiomaSistema }
Set-Idioma $idiomaInicial

function Save-Config {
    try {
        $script:Config.ultimaIp = $txtIp.Text.Trim()
        $script:Config.idioma = $script:Idioma
        [IO.File]::WriteAllText($configPath, ($script:Config | ConvertTo-Json), (New-Object Text.UTF8Encoding $false))
    } catch { Write-Verbose "No se pudo guardar config.json (no es crítico). $_" }
}

# ------------------------------------------------------------------ Ventana
# Factor de escala de la pantalla (1 = 100 %, 1.75 = 175 %). Las fuentes en puntos ya escalan solas.
$g0 = [Drawing.Graphics]::FromHwnd([IntPtr]::Zero); $script:EscalaDpi = $g0.DpiX / 96.0; $g0.Dispose()
function S([double]$v) { [int][Math]::Round($v * $script:EscalaDpi) }

$fuente = New-Object Drawing.Font('Segoe UI', 9.5)
$form = New-Object Windows.Forms.Form
$form.AutoScaleMode = 'None'
$form.Size = New-Object Drawing.Size((S 1120), (S 910))
$form.MinimumSize = New-Object Drawing.Size((S 900), (S 620))
$form.StartPosition = 'CenterScreen'
$form.Font = $fuente
$rutaIcono = Join-Path $PSScriptRoot 'MiBOX4Optimizer.ico'
$script:Icono = $null
if (Test-Path $rutaIcono) { $script:Icono = New-Object Drawing.Icon($rutaIcono); $form.Icon = $script:Icono }

# Crea un control en coordenadas de diseño (96 ppp) y lo escala a la pantalla.
function New-Ctl([string]$Tipo, [double]$X, [double]$Y, [double]$Ancho, [double]$Alto) {
    $c = New-Object "Windows.Forms.$Tipo"
    $c.Location = New-Object Drawing.Point((S $X), (S $Y))
    $c.Size = New-Object Drawing.Size((S $Ancho), (S $Alto))
    return $c
}

# --- Barra superior: manual e idioma
$lnkManual = New-Ctl LinkLabel 12 12 400 22
$lblLang = New-Ctl Label 640 12 230 22
$lblLang.TextAlign = 'MiddleRight'; $lblLang.Anchor = 'Top,Right'
$cmbLang = New-Ctl ComboBox 875 9 217 26
$cmbLang.DropDownStyle = 'DropDownList'; $cmbLang.Anchor = 'Top,Right'
$codigos = @($script:Idiomas.Keys)
foreach ($codIdioma in $codigos) { [void]$cmbLang.Items.Add($script:Idiomas[$codIdioma]) }

# --- 1. Conexión
$grp = New-Ctl GroupBox 12 42 1080 118
$grp.Anchor = 'Top,Left,Right'
$lblAdb = New-Ctl Label 14 24 760 22
$lblAdb.AutoEllipsis = $true
$btnAdb = New-Ctl Button 850 20 215 28
$btnAdb.Anchor = 'Top,Right'
$lblIp = New-Ctl Label 14 58 110 22
$txtIp = New-Ctl TextBox 126 55 140 26
$btnBuscar = New-Ctl Button 274 53 170 28
$cmbIps = New-Ctl ComboBox 452 55 140 26
$cmbIps.DropDownStyle = 'DropDownList'
$btnConectar = New-Ctl Button 600 53 140 28
$lblDisp = New-Ctl Label 14 88 1050 22
$lblDisp.Anchor = 'Top,Left,Right'; $lblDisp.AutoEllipsis = $true
$lblVpn = New-Ctl Label 748 58 320 22
$lblVpn.ForeColor = [Drawing.Color]::Firebrick
$lblVpn.Anchor = 'Top,Left,Right'; $lblVpn.AutoEllipsis = $true
$grp.Controls.AddRange(@($lblAdb, $btnAdb, $lblIp, $txtIp, $btnBuscar, $cmbIps, $btnConectar, $lblDisp, $lblVpn))

# --- 2. Pasos
$lblPasos = New-Ctl Label 12 168 700 20
$lstPasos = New-Ctl CheckedListBox 12 190 470 228
$lstPasos.CheckOnClick = $true
$lstPasos.IntegralHeight = $false
$txtDet = New-Ctl TextBox 492 190 600 92
$txtDet.Multiline = $true; $txtDet.ReadOnly = $true; $txtDet.ScrollBars = 'Vertical'
$txtDet.Anchor = 'Top,Left,Right'
# Subsección: una casilla por app del paso seleccionado (marcada = se deshabilita, desmarcada = se conserva)
$lstPkgs = New-Ctl CheckedListBox 492 288 600 130
$lstPkgs.CheckOnClick = $true
$lstPkgs.IntegralHeight = $false
$lstPkgs.Anchor = 'Top,Left,Right'
foreach ($p in $script:Pasos) { [void]$lstPasos.Items.Add($p.Id, $p.Marcado) }
$script:PkgsVisibles = @()      # paquetes mostrados en $lstPkgs, en el mismo orden
$script:LlenandoPkgs = $false   # evita que rellenar la lista cuente como cambio del usuario

# --- 3. Acciones
$btnCopia = New-Ctl Button 12 428 160 32
$btnAplicar = New-Ctl Button 180 428 200 32
$btnAplicar.Font = New-Object Drawing.Font('Segoe UI', 9.5, [Drawing.FontStyle]::Bold)
$btnUltimo = New-Ctl Button 388 428 175 32
$btnTodo = New-Ctl Button 571 428 140 32
$btnPlay = New-Ctl Button 719 428 210 32
$chkSim = New-Ctl CheckBox 937 428 155 32
$chkSim.Anchor = 'Top,Right'
$lblPend = New-Ctl Label 12 466 450 20
$lnkCompat = New-Ctl LinkLabel 470 466 270 20
$lnkCarpeta = New-Ctl LinkLabel 740 466 352 20
$lnkCarpeta.TextAlign = 'TopRight'; $lnkCarpeta.Anchor = 'Top,Right'

# --- Registro
$log = New-Ctl RichTextBox 12 490 1080 360
$log.Anchor = 'Top,Bottom,Left,Right'
$log.ReadOnly = $true
$log.Font = New-Object Drawing.Font('Consolas', 9.5)
$log.BackColor = [Drawing.Color]::FromArgb(250, 250, 250)

$form.Controls.AddRange(@($lnkManual, $lblLang, $cmbLang, $grp, $lblPasos, $lstPasos, $txtDet, $lstPkgs, $btnCopia, $btnAplicar,
    $btnUltimo, $btnTodo, $btnPlay, $chkSim, $lblPend, $lnkCompat, $lnkCarpeta, $log))

# ------------------------------------------------------------------ Registro y bomba de eventos
$colores = @{
    explain = [Drawing.Color]::FromArgb(90, 90, 90); cmd = [Drawing.Color]::FromArgb(0, 70, 160)
    out = [Drawing.Color]::Black; ok = [Drawing.Color]::FromArgb(0, 120, 40); warn = [Drawing.Color]::FromArgb(170, 100, 0)
    error = [Drawing.Color]::Firebrick; dim = [Drawing.Color]::Gray; title = [Drawing.Color]::FromArgb(60, 0, 120); info = [Drawing.Color]::Black
}
$fuenteTitulo = New-Object Drawing.Font('Consolas', 9.5, [Drawing.FontStyle]::Bold)
$script:LogSink = {
    param($Texto, $Tipo)
    $log.SelectionStart = $log.TextLength
    $log.SelectionLength = 0
    $c = $colores[$Tipo]; if (-not $c) { $c = [Drawing.Color]::Black }
    $log.SelectionColor = $c
    if ($Tipo -eq 'title') { $log.SelectionFont = $fuenteTitulo } else { $log.SelectionFont = $log.Font }
    $log.AppendText($Texto + [Environment]::NewLine)
    $log.ScrollToCaret()
    [Windows.Forms.Application]::DoEvents()
}
$script:Pump = { [Windows.Forms.Application]::DoEvents() }

# ------------------------------------------------------------------ Mensajes (con soporte de derecha a izquierda)
function Show-Msg([string]$Texto, [string]$Titulo, [string]$Botones, [string]$Icono) {
    $opciones = [Windows.Forms.MessageBoxOptions]0
    if (Test-Rtl) { $opciones = [Windows.Forms.MessageBoxOptions]'RtlReading, RightAlign' }
    [Windows.Forms.MessageBox]::Show($form, $Texto, $Titulo, $Botones, $Icono, 'Button1', $opciones)
}
function Show-Pregunta([string]$Texto, [string]$Titulo) { (Show-Msg -Texto $Texto -Titulo $Titulo -Botones 'YesNo' -Icono 'Question') -eq 'Yes' }
function Show-Aviso([string]$Texto, [string]$Titulo) { [void](Show-Msg -Texto $Texto -Titulo $Titulo -Botones 'OK' -Icono 'Information') }

# Aviso de seguridad: se muestra al arrancar y hay que aceptarlo para usar la app.
# Ventana propia (no MessageBox) para poder elegir el idioma en ella y traducir sus botones.
# Al cambiar de idioma se cierra con 'Retry' y se vuelve a abrir ya traducida: una ventana modal
# no puede pasar a derecha-a-izquierda (árabe) sin cerrarse, así que se reconstruye entera.
function Show-DialogoAviso([switch]$SoloInfo) {
    $rtl = Test-Rtl
    $d = New-Object Windows.Forms.Form
    $d.AutoScaleMode = 'None'; $d.Font = $fuente
    $d.FormBorderStyle = 'FixedDialog'; $d.MaximizeBox = $false; $d.MinimizeBox = $false
    $d.ShowInTaskbar = $false; $d.StartPosition = 'CenterParent'
    if ($script:Icono) { $d.Icon = $script:Icono }
    $d.ClientSize = New-Object Drawing.Size((S 660), (S 620))
    if ($rtl) { $d.RightToLeft = 'Yes'; $d.RightToLeftLayout = $true }
    $y = 14
    if ($SoloInfo) { $d.Text = T 'compat.title' } else {
        $d.Text = T 'sec.title'
        # Selector de idioma (los nombres van en su propio idioma para que cada uno encuentre el suyo)
        $lbl = New-Ctl Label 16 18 300 24; $lbl.Text = T 'sec.chooseLang'
        $lbl.Font = New-Object Drawing.Font('Segoe UI', 10, [Drawing.FontStyle]::Bold)
        $cmb = New-Ctl ComboBox 320 14 220 28; $cmb.DropDownStyle = 'DropDownList'
        $cmb.Font = New-Object Drawing.Font('Segoe UI', 10)
        foreach ($c in $codigos) { [void]$cmb.Items.Add($script:Idiomas[$c]) }
        $cmb.SelectedIndex = [Array]::IndexOf($codigos, $script:Idioma)
        $script:AvisoDlg = $d; $script:AvisoCmb = $cmb
        $cmb.add_SelectedIndexChanged({
            $nuevo = $codigos[$script:AvisoCmb.SelectedIndex]
            if ($nuevo -ne $script:Idioma) { Set-Idioma $nuevo; $script:AvisoDlg.DialogResult = 'Retry' }
        })
        $d.Controls.AddRange(@($lbl, $cmb))
        $y = 58
    }
    $ico = New-Ctl PictureBox 16 $y 40 40
    $ico.Image = [Drawing.SystemIcons]::Warning.ToBitmap(); $ico.SizeMode = 'StretchImage'
    # TextBox (no RichTextBox): en derecha-a-izquierda calcula bien el ancho y no corta el texto
    $txt = New-Ctl TextBox 66 $y 578 (548 - $y)
    $txt.Multiline = $true; $txt.WordWrap = $true; $txt.ScrollBars = 'Vertical'
    $txt.ReadOnly = $true; $txt.BorderStyle = 'None'; $txt.BackColor = $d.BackColor; $txt.TabStop = $false
    $txt.Font = New-Object Drawing.Font('Segoe UI', 10)
    if ($rtl) { $txt.RightToLeft = 'Yes' }
    $cuerpo = (T 'sec.intro') + "`n`n" + (T 'compat.text') + "`n`n" + (T 'sec.risk') + "`n`n" +
        "$(T 'app.name') v$script:Version  -  $(T 'sec.author'): $script:Autor"
    if (-not $SoloInfo) { $cuerpo = (T 'sec.head') + "`n`n" + $cuerpo + "`n`n" + (T 'sec.question') }
    $txt.Text = ($cuerpo -replace "`r?`n", "`r`n")   # el TextBox necesita saltos de línea de Windows
    $d.Controls.AddRange(@($ico, $txt))
    if ($SoloInfo) {
        $ok = New-Ctl Button 524 568 120 34; $ok.Text = T 'btn.close'; $ok.DialogResult = 'OK'
        $d.Controls.Add($ok); $d.AcceptButton = $ok; $d.CancelButton = $ok
    } else {
        $ok = New-Ctl Button 384 568 130 34; $ok.Text = T 'btn.accept'; $ok.DialogResult = 'OK'
        $ok.Font = New-Object Drawing.Font('Segoe UI', 9.5, [Drawing.FontStyle]::Bold)
        $no = New-Ctl Button 524 568 120 34; $no.Text = T 'btn.cancel'; $no.DialogResult = 'Cancel'
        $d.Controls.AddRange(@($ok, $no)); $d.AcceptButton = $ok; $d.CancelButton = $no
    }
    $d.ActiveControl = $ok
    try { return $d.ShowDialog($form) } finally { $d.Dispose() }
}

function Show-AvisoSeguridad([switch]$SoloInfo) {
    do { $r = Show-DialogoAviso -SoloInfo:$SoloInfo } while ($r -eq 'Retry')
    return ($SoloInfo -or $r -eq 'OK')
}

# ------------------------------------------------------------------ Estado de la interfaz
$script:Ocupado = $false
function Update-Ui {
    $hayAdb = [bool]$script:AdbPath
    $conectado = [bool]$script:Device
    $listo = $conectado -and $script:DispositivoAceptado -and -not $script:Ocupado
    $btnAdb.Visible = -not $hayAdb
    foreach ($b in @($btnBuscar, $btnConectar)) { $b.Enabled = $hayAdb -and -not $script:Ocupado }
    foreach ($b in @($btnCopia, $btnAplicar, $btnPlay)) { $b.Enabled = $listo }
    $pend = 0
    if ($conectado) { $pend = @(Get-CambioPendiente).Count; $lblPend.Text = T 'ui.pending' $pend } else { $lblPend.Text = '' }
    $btnUltimo.Enabled = $listo -and $pend -gt 0
    $btnTodo.Enabled = $btnUltimo.Enabled
    $lstPasos.Enabled = -not $script:Ocupado
    $cmbLang.Enabled = -not $script:Ocupado
    $form.Cursor = $(if ($script:Ocupado) { [Windows.Forms.Cursors]::WaitCursor } else { [Windows.Forms.Cursors]::Default })
}

# Textos que dependen del estado (se vuelven a pintar al cambiar de idioma).
function Update-Etiqueta {
    if ($script:AdbPath) { $lblAdb.Text = T 'ui.adbFound' $script:AdbPath } else { $lblAdb.Text = T 'ui.adbMissing' }
    if ($script:VpnActivas.Count) { $lblVpn.Text = T 'ui.vpn' ($script:VpnActivas -join ', ') } else { $lblVpn.Text = '' }
    switch ($script:EstadoDisp) {
        'notAuth'   { $lblDisp.Text = T 'ui.notAuth' }
        'noConn'    { $lblDisp.Text = T 'ui.noConn' }
        'connected' { $d = $script:Device; $lblDisp.Text = T 'ui.connected' $d.Fabricante $d.Modelo $d.Interno $d.Android $d.Serie }
        default     { $lblDisp.Text = T 'ui.notConnected' }
    }
}

function Set-TextoInterfaz {
    $form.Text = "$(T 'app.name') v$script:Version  -  $(T 'app.by' $script:Autor)"
    $rtl = Test-Rtl
    $form.RightToLeft = $(if ($rtl) { 'Yes' } else { 'No' })
    $form.RightToLeftLayout = $rtl
    $log.RightToLeft = 'No'   # el registro mezcla comandos (izq. a der.) con texto
    $textos = [ordered]@{
        'ui.lnkManual' = $lnkManual; 'ui.lang' = $lblLang; 'ui.grpConn' = $grp; 'ui.btnAdb' = $btnAdb; 'ui.ip' = $lblIp
        'ui.btnSearch' = $btnBuscar; 'ui.btnConnect' = $btnConectar; 'ui.steps' = $lblPasos; 'ui.btnBackup' = $btnCopia
        'ui.btnApply' = $btnAplicar; 'ui.btnUndoLast' = $btnUltimo; 'ui.btnUndoAll' = $btnTodo; 'ui.btnPlay' = $btnPlay
        'ui.chkSim' = $chkSim; 'ui.lnkCompat' = $lnkCompat; 'ui.lnkFolder' = $lnkCarpeta
    }
    foreach ($k in $textos.Keys) { $textos[$k].Text = T $k }
    # Pasos: se conservan las marcas y la selección
    $sel = $lstPasos.SelectedIndex
    $marcas = @(); for ($i = 0; $i -lt $lstPasos.Items.Count; $i++) { $marcas += $lstPasos.GetItemChecked($i) }
    $lstPasos.Items.Clear()
    for ($i = 0; $i -lt $script:Pasos.Count; $i++) { [void]$lstPasos.Items.Add((Get-TituloPaso $script:Pasos[$i].Id), [bool]$marcas[$i]) }
    if ($sel -ge 0) { $lstPasos.SelectedIndex = $sel }
    Update-Etiqueta
    Update-Detalle
    Update-Ui
}

function Invoke-Ocupado([scriptblock]$Accion) {
    $script:Ocupado = $true; Update-Ui
    try { & $Accion }
    catch { Write-Log (T 'log.error' $_.Exception.Message) 'error' }
    finally { $script:Ocupado = $false; Update-Ui }
}

function Update-Detalle {
    $i = $lstPasos.SelectedIndex
    $script:LlenandoPkgs = $true
    $lstPkgs.Items.Clear(); $script:PkgsVisibles = @()
    $script:LlenandoPkgs = $false
    if ($i -lt 0) { $txtDet.Text = T 'det.select'; return }
    $p = $script:Pasos[$i]
    $t = @((T "step.$($p.Id).desc"), '')
    if ($p.Paquetes.Count) {
        $t += T 'det.packages'
        $t += (T 'det.cmdPerPkg') + '  adb shell pm disable-user --user 0 <package>'
        $t += (T 'det.undo') + '  adb shell pm enable <package>'
        # Subsección de apps: el texto es "descripción  —  paquete"; la marca refleja $script:Seleccion
        $script:LlenandoPkgs = $true
        foreach ($pkg in $p.Paquetes) {
            [void]$lstPkgs.Items.Add("$(Get-DescPaquete $pkg)  —  $pkg", [bool]$script:Seleccion[$pkg])
            $script:PkgsVisibles += $pkg
        }
        $script:LlenandoPkgs = $false
    }
    # Sin apps (launcher, DNS, ID de publicidad) la descripción ocupa todo el panel
    $lstPkgs.Visible = [bool]$p.Paquetes.Count
    $alto = $(if ($p.Paquetes.Count) { 92 } else { 228 })
    $txtDet.Height = S $alto
    switch ($p.Tipo) {
        'launcher' { $t += (T 'det.cmds') + '  am start -n <launcher>  ->  cmd package set-home-activity <launcher>  ->  pm disable-user --user 0 com.google.android.tvlauncher'
                     $t += (T 'det.undo') + '  pm enable com.google.android.tvlauncher  ->  cmd package set-home-activity <launcher>' }
        'dns'      { $t += (T 'det.cmds') + '  settings put global private_dns_specifier dns.adguard-dns.com  ->  settings put global private_dns_mode hostname'
                     $t += (T 'det.undo') + '  ' + (T 'det.dnsUndo') }
        'adid'     { $t += (T 'det.cmd') + '  am start -a com.google.android.gms.settings.ADS_PRIVACY  ' + (T 'det.adidOnly') }
    }
    $txtDet.Text = $t -join [Environment]::NewLine
}

function Write-Inicio {
    Write-Log "$(T 'app.name') v$script:Version  -  $(T 'sec.author'): $script:Autor" 'title'
    Write-Item (T 'start.forModel')
    Write-Log '' 'info'
    Write-Log (T 'start.before') 'title'
    foreach ($k in 's0', 's1', 's2', 's3', 's4') { Write-Item (T "start.$k") }
    $script:LogLenInicio = $log.TextLength
}

# ------------------------------------------------------------------ Eventos
$lstPasos.add_SelectedIndexChanged({ Update-Detalle })
$lstPkgs.add_ItemCheck({   # $_ = ItemCheckEventArgs
    if ($script:LlenandoPkgs) { return }
    $script:Seleccion[$script:PkgsVisibles[$_.Index]] = ($_.NewValue -eq 'Checked')
})
$cmbLang.add_SelectedIndexChanged({
    $nuevo = $codigos[$cmbLang.SelectedIndex]
    if ($nuevo -eq $script:Idioma) { return }
    try {
        Set-Idioma $nuevo
        Save-Config
        $form.SuspendLayout()
        Set-TextoInterfaz
        $form.ResumeLayout($true)
        $form.Refresh()
        if ($log.TextLength -eq $script:LogLenInicio) {
            $log.Clear(); Write-Inicio   # aún no se ha hecho nada: la bienvenida se reescribe en el idioma nuevo
        } else {
            Write-Log '' 'info'           # ya hay historial: se conserva y solo se anota el cambio
            Write-Log (T 'log.langChanged' $script:Idiomas[$nuevo]) 'title'
        }
    } catch { Write-Log (T 'log.error' $_.Exception.Message) 'error' }
})
$chkSim.add_CheckedChanged({
    $script:DryRun = $chkSim.Checked
    if ($chkSim.Checked) { Write-Log (T 'log.simOn') 'warn' } else { Write-Log (T 'log.simOff') 'warn' }
})
$lnkCompat.add_LinkClicked({ [void](Show-AvisoSeguridad -SoloInfo) })
$lnkCarpeta.add_LinkClicked({
    $d = $script:DataRoot; if ($script:Device) { $d = $script:Device.Carpeta }
    Start-Process explorer.exe $d
})
$lnkManual.add_LinkClicked({
    $f = Join-Path $PSScriptRoot "README_$($script:Idioma).txt"
    if (-not (Test-Path $f)) { $f = Join-Path $PSScriptRoot 'README_en.txt' }
    if (Test-Path $f) { Start-Process notepad.exe "`"$f`"" }
})

$btnAdb.add_Click({
    if (-not (Show-Pregunta (T 'dlg.adbAsk' $script:LocalRoot) (T 'dlg.adbTitle'))) { return }
    Invoke-Ocupado {
        $p = Install-Adb
        if ($p) { Write-Item (T 'log.adbReady' $p) 'ok' }
        Update-Etiqueta
    }
})

$btnBuscar.add_Click({
    Invoke-Ocupado {
        $ips = @(Find-TvEnRed)
        $cmbIps.Items.Clear()
        foreach ($i in $ips) { [void]$cmbIps.Items.Add($i) }
        if ($ips.Count) {
            $cmbIps.SelectedIndex = 0; $txtIp.Text = $ips[0]
            Write-Item (T 'log.found' ($ips -join ', ')) 'ok'
        } else {
            Write-Item (T 'log.notFound') 'warn'
        }
    }
})
$cmbIps.add_SelectedIndexChanged({ if ($cmbIps.SelectedItem) { $txtIp.Text = [string]$cmbIps.SelectedItem } })

$btnConectar.add_Click({
    $ip = $txtIp.Text.Trim()
    if ($ip -notmatch '^\d{1,3}(\.\d{1,3}){3}$') { Show-Aviso (T 'dlg.badIp') (T 'dlg.notice'); return }
    Invoke-Ocupado {
        $script:Device = $null; $script:DispositivoAceptado = $false; $script:EstadoDisp = 'none'
        $script:VpnActivas = @(Get-VpnActiva)
        Update-Etiqueta
        Write-Log '' 'info'
        Write-Log (T 'log.connTitle') 'title'
        $r = Connect-Tv $ip
        if ($r -eq 'no_autorizado') { $script:EstadoDisp = 'notAuth'; Update-Etiqueta; Write-Item (T 'log.notAuth') 'warn'; return }
        if ($r -ne 'ok') { $script:EstadoDisp = 'noConn'; Update-Etiqueta; Write-Item (T 'log.noConn') 'error'; return }
        Save-Config
        $d = Get-DeviceInfo
        $script:EstadoDisp = 'connected'; Update-Etiqueta
        Write-Item $lblDisp.Text 'ok'
        if ($d.Compatible) {
            $script:DispositivoAceptado = $true
            Write-Item (T 'log.compatOk') 'ok'
        } else {
            foreach ($m in $d.Motivos) { Write-Item (T 'log.warnPrefix' $m) 'warn' }
            $resp = Show-Msg -Texto (T 'dlg.incompat' ($d.Motivos -join "`n")) -Titulo (T 'dlg.incompatTitle') -Botones 'YesNo' -Icono 'Warning'
            $script:DispositivoAceptado = ($resp -eq 'Yes')
            if ($script:DispositivoAceptado) { Write-Item (T 'log.unverified') 'warn' } else { Write-Item (T 'log.blocked') 'warn' }
        }
        $pend = @(Get-CambioPendiente).Count
        if ($pend) { Write-Item (T 'log.pendingInfo' $pend) }
    }
})

$btnCopia.add_Click({ Invoke-Ocupado { Write-Log '' 'info'; Backup-Tv | Out-Null; $script:CopiaHecha = $true } })

$btnPlay.add_Click({
    Invoke-Ocupado { Write-Tv (T 'exp.playStore') 'am start -a android.intent.action.VIEW -d market://details?id=com.spocky.projengmenu' | Out-Null }
})

$btnAplicar.add_Click({
    $sel = @()
    for ($i = 0; $i -lt $script:Pasos.Count; $i++) { if ($lstPasos.GetItemChecked($i)) { $sel += $script:Pasos[$i] } }
    if (-not $sel.Count) { Show-Aviso (T 'dlg.noneChecked') (T 'dlg.notice'); return }
    $modo = $(if ($script:DryRun) { T 'dlg.modeSim' } else { T 'dlg.modeReal' })
    $lista = ($sel | ForEach-Object { "  - $(Get-TituloPaso $_.Id)" }) -join "`n"
    if (-not (Show-Pregunta (T 'dlg.apply' $modo $lista) (T 'dlg.applyTitle'))) { return }
    Invoke-Ocupado {
        if (-not $script:CopiaHecha) { Write-Log '' 'info'; Backup-Tv | Out-Null; $script:CopiaHecha = $true }
        foreach ($p in $sel) {
            $r = Invoke-Paso $p
            if ($r -eq 'manual') {
                Show-Aviso (T 'dlg.adid') (T 'dlg.adidTitle')
                Write-Tv (T 'exp.homeExit') 'input keyevent KEYCODE_HOME' | Out-Null
                continue
            }
            if (-not $r) { Write-Item (T 'log.stopped' (Get-TituloPaso $p.Id)) 'error'; return }
        }
        Write-Log '' 'info'
        Write-Log (T 'log.finished') 'title'
        if (-not $script:DryRun) {
            Write-Explicacion (T 'exp.foreground')
            Write-Item (T 'log.foreground' (Get-AppPrimerPlano)) 'out'
        }
        Write-Item (T 'log.allDone') 'ok'
    }
})

$btnUltimo.add_Click({
    $p = @(Get-CambioPendiente)
    $ultimo = $p | Sort-Object n | Select-Object -Last 1
    $n = @($p | Where-Object { $_.lote -eq $ultimo.lote }).Count
    if (-not (Show-Pregunta (T 'dlg.undoLast' $n (Get-TituloPaso $ultimo.paso)) (T 'dlg.undoLastTitle'))) { return }
    Invoke-Ocupado { if (Undo-UltimoPaso) { Write-Item (T 'log.undone') 'ok' } }
})

$btnTodo.add_Click({
    $n = @(Get-CambioPendiente).Count
    if (-not (Show-Pregunta (T 'dlg.undoAll' $n) (T 'dlg.undoAllTitle'))) { return }
    Invoke-Ocupado { if (Undo-Todo) { Write-Item (T 'log.allUndone') 'ok' } }
})

# ------------------------------------------------------------------ Inicio
$form.add_Shown({
    $wa = [Windows.Forms.Screen]::FromControl($form).WorkingArea
    if ($form.Width -gt $wa.Width -or $form.Height -gt $wa.Height) { $form.WindowState = 'Maximized' }
    [void](Find-Adb)
    $script:VpnActivas = @(Get-VpnActiva)
    $txtIp.Text = $script:Config.ultimaIp
    $lstPasos.SelectedIndex = 0
    Set-TextoInterfaz
    $idiomaAntes = $script:Idioma
    if (-not (Show-AvisoSeguridad)) { $form.Close(); return }
    if ($script:Idioma -ne $idiomaAntes) {
        # Idioma elegido en el aviso: se aplica a toda la app y se recuerda
        $cmbLang.SelectedIndex = [Array]::IndexOf($codigos, $script:Idioma)   # su evento ve el mismo idioma y no hace nada
        Set-TextoInterfaz
        Save-Config
    }
    Write-Inicio
})

$cmbLang.SelectedIndex = [Array]::IndexOf($codigos, $script:Idioma)
# Application.Run (no ShowDialog): al pasar a árabe Windows reconstruye la ventana para el modo
# derecha-a-izquierda, y una ventana abierta con ShowDialog se cerraría al reconstruirse.
[Windows.Forms.Application]::Run($form)
