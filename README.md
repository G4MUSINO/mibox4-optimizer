# MiBOX4 Optimizer

**Quita anuncios, rastreo y apps sobrantes de la Xiaomi Mi Box S (MIBOX4, Android TV 9) desde el ordenador, explicando cada comando y con botón de deshacer.**
*Remove ads, tracking and preloaded junk from the Xiaomi Mi Box S (MIBOX4, Android TV 9) from your computer — every command explained, everything undoable.* → [English below](#english)

![MiBOX4 Optimizer](docs/captura.png)

Windows · macOS · Linux · 11 idiomas: español, English, Deutsch, Français, Italiano, Português, Română, Polski, Türkçe, Русский, العربية

---

## Descargas

Ve a **[Releases](../../releases/latest)** y elige según tu ordenador:

| Tu ordenador | Descarga | Necesita |
|---|---|---|
| Windows (.Exe sin firmar) | `MiBOX4-Optimizer-Windows-EXE.zip` → doble clic en `MiBOX4 Optimizer.exe` | Setear windows para utilizar .exe sin firma |
| Windows (sin .exe) | `MiBOX4-Optimizer-Windows-PowerShell.zip` → doble clic en `MiBOX4 Optimizer.bat` | Nada |
| macOS (Apple Silicon) | `MiBOX4-Optimizer-macOS.zip` → `MiBOX4 Optimizer.app` | Nada |
| Linux (x86-64) | `MiBOX4-Optimizer-Linux.tar.gz` → `./mibox4-optimizer` | Nada |
| Cualquiera, incl. Mac Intel | `MiBOX4-Optimizer-Python.zip` ([cómo abrirla](python/PYTHON_README.txt)) | Python 3.8+ |

La app descarga **adb** (la herramienta oficial de Google) la primera vez si no lo tienes.

**Los programas no están firmados** (firmar cuesta dinero cada año), así que el sistema avisa la primera vez:
- **Windows:** "Windows protegió su PC" → *Más información* → *Ejecutar de todas formas*. Si tienes **Control inteligente de aplicaciones** activado, bloquea el .exe sin opción: usa la versión PowerShell.
- **macOS:** "no se puede verificar el desarrollador" → *Ajustes del Sistema* → *Privacidad y seguridad* → *Abrir igualmente*.
- **Linux:** `chmod +x mibox4-optimizer` si no se ejecuta.

## Qué hace

Cada paso se puede marcar o desmarcar, y dentro de cada uno **cada app tiene su casilla**:

| Paso | Qué cambia |
|---|---|
| Anuncios y contenido patrocinado | Filas de recomendaciones, PatchWall, Mi Channel, contenido promocional de Xiaomi e instalación automática de apps. Mi TV+ y Pluto TV vienen **desmarcados** (canales gratuitos que mucha gente usa). |
| Rastreo y analítica | Analítica de Xiaomi, Alphonso (reconoce lo que ves para publicidad), informes a Google. |
| Apps preinstaladas prescindibles | Google Play Películas/Juegos/YouTube Music, reproductor de Xiaomi, cámara, impresión, salvapantallas, MiLink, TalkBack. |
| Opcional: Chromecast y búsqueda por voz | Desmarcado por defecto. |
| Sustituir el launcher de Google | Cambia la pantalla de inicio por Projectivity Launcher o FLauncher (quita el banner patrocinado). Comprueba que el nuevo funciona antes de desactivar el de Google. |
| DNS privado de AdGuard | Bloquea anuncios en toda la caja. Comprueba que hay internet y que bloquea; si no, lo deshace solo. |
| Eliminar el ID de publicidad | Abre la pantalla y tú lo confirmas con el mando. |

**Seguridad:**
- Solo usa `pm disable-user` (desactivar), **nunca desinstala**. Todo se puede volver atrás.
- **Deshacer último paso / Deshacer todo**, con un diario por cada caja (si se corta a mitad, el diario sabe exactamente qué quedó hecho).
- **Modo simulación**: muestra todo lo que haría sin tocar nada.
- Copia de seguridad antes de cambiar nada: lista de apps, ajustes y captura de pantalla.
- Una lista de paquetes que **nunca** toca: interfaz del sistema, ajustes, entradas HDMI, Bluetooth y mando, Play Store, instalador…
- Comprueba el modelo y la versión de Android al conectar y avisa si no coinciden.

## Compatibilidad

| | |
|---|---|
| ✅ Hecha y probada | Xiaomi **Mi Box S** (MDZ-22-AB / MDZ-22-AG), vendida también como "Mi Box 4", con **Android TV 9**. En Ajustes aparece como modelo `MIBOX4`, nombre interno `oneday`. |
| ⚠️ Funciona en parte | La misma caja con Android 8.1 (el DNS privado no existe ahí; la app lo detecta y lo deshace). Mejor actualizarla antes. |
| ❌ No compatible | Mi Box 4 china (MDZ-16-AA), Xiaomi TV Box S 2.ª/3.ª generación y cualquier Google TV, otros modelos y marcas. |

## Antes de empezar (en la Mi Box)

1. *Ajustes → Preferencias del dispositivo → Información*: pulsa 7 veces **Compilación** para activar las opciones de desarrollador.
2. *Opciones de desarrollador*: activa **Depuración USB** (y *Depuración por red* si aparece).
3. Para quitar el banner patrocinado, instala antes **Projectivity Launcher** desde Play Store.
4. En el ordenador, desconecta la VPN mientras usas la app (suele bloquear la red local).

Al terminar, puedes volver a desactivar la depuración USB.

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `windows/` | Versión Windows en PowerShell. **Fuente única** de los idiomas (`lang/`) y de los manuales (`README_xx.txt`). |
| `windows/exe-src/` | El lanzador `.exe` (C#), compilado con el compilador que trae Windows: `build.ps1`. |
| `python/` | Versión Python (Tkinter) para Windows, macOS y Linux. |
| `tools/empaquetar.py` | Sincroniza `python/` desde `windows/` y genera los ZIP. |
| `.github/workflows/` | Comprobaciones en cada cambio y generación automática de las descargas en cada Release. |

## Aviso

Proyecto independiente, sin relación con Xiaomi ni con Google. "Xiaomi", "Mi Box" y "Android TV" son marcas de sus dueños y se nombran solo para decir con qué aparato funciona. Úsalo bajo tu responsabilidad ([licencia MIT](LICENSE): sin garantía).

Autor: **GAMUSINO**

---

## English

**MiBOX4 Optimizer** cleans up a Xiaomi **Mi Box S** (model `MIBOX4`, codename `oneday`, Android TV 9) over adb from Windows, macOS or Linux. Every command is explained in the log before it runs, and everything can be undone.

**Download** from **[Releases](../../releases/latest)**: the Windows `.exe` or PowerShell version, the macOS (Apple Silicon) app, the Linux binary, or the Python version for any system (Python 3.8+, including Intel Macs — see [python/PYTHON_README.txt](python/PYTHON_README.txt)). The app downloads Google's official adb on first use if you don't have it. The builds are **unsigned**, so Windows SmartScreen (*More info → Run anyway*) and macOS Gatekeeper (*System Settings → Privacy & Security → Open Anyway*) will warn you the first time; Windows Smart App Control blocks the `.exe` outright — use the PowerShell version there.

**What it does** — seven steps, each with a checkbox per app: sponsored rows and Xiaomi promo portals (Mi TV+ and Pluto TV are unticked by default), tracking and analytics (Xiaomi analytics, Alphonso ACR, Google feedback), unneeded preloads, optional Chromecast/voice search, replacing the Google launcher with Projectivity or FLauncher (checked before the stock one is disabled), AdGuard private DNS (verified, rolled back on failure), and deleting the advertising ID (you confirm it with the remote).

**Safety** — only `pm disable-user`, never uninstall; per-device undo log (undo last step / undo all); simulation mode; backup before any change; a hard-coded list of packages it will never touch (System UI, settings, HDMI inputs, Bluetooth and remote, Play Store, package installer…); model and Android version check on connect.

**Before you start** — on the box: *Settings → Device Preferences → About* → press *Build* 7 times; then *Developer options* → enable *USB debugging* (and *Network debugging* if shown). Install *Projectivity Launcher* from the Play Store if you want the sponsored banner gone. Turn off any VPN on the computer while using the app.

Independent project, not affiliated with Xiaomi or Google. Use at your own risk — [MIT License](LICENSE), no warranty. Author: **GAMUSINO**.
