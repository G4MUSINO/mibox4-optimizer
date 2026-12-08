MiBOX4 OPTIMIZER (PYTHON)  -  versión / version 1.5
Autor / Author: GAMUSINO
===================================================

Versión en Python de MiBOX4 Optimizer para Linux, macOS y Windows. Hace lo mismo que la versión de
Windows (mismos pasos, mismos 11 idiomas, mismo diario para deshacer). El manual de uso está en
README_xx.txt (xx = idioma); este archivo explica solo cómo instalarla y abrirla en cada sistema.

Python version of MiBOX4 Optimizer for Linux, macOS and Windows. It does the same as the Windows
version (same steps, same 11 languages, same undo log). The user manual is in README_xx.txt
(xx = language); this file only explains how to install and open it on each system.


*******************************************************************************
  ESPAÑOL
*******************************************************************************

REQUISITOS
  - Python 3.8 o superior con Tkinter (la librería de ventanas).
  - adb: la app lo descarga de Google con el botón "Descargar adb de Google" si no lo tienes.
  - Compatibilidad de la TV box: la misma que la versión de Windows (ver README_es.txt).

LINUX (Ubuntu, Debian, Mint...)
  1. Instala Python con Tkinter:   sudo apt install python3 python3-tk
     Fedora:                        sudo dnf install python3 python3-tkinter
     Arch:                          sudo pacman -S python tk
  2. (Opcional) adb del sistema:    sudo apt install adb
  3. Abre la app: doble clic en mibox4-optimizer.sh (elige "Ejecutar"), o en una terminal:
        ./mibox4-optimizer.sh
     Si no se ejecuta, dale permiso una vez:   chmod +x mibox4-optimizer.sh

MACOS
  1. Instala Python desde https://www.python.org/downloads/ (el instalador oficial incluye Tkinter).
     Con Homebrew también vale:   brew install python python-tk
     (El "python3" de las herramientas de Xcode trae un Tkinter antiguo que se ve mal: mejor no usarlo.)
  2. Abre la app con doble clic en "MiBOX4 Optimizer.command".
     La primera vez macOS puede decir que es de un "desarrollador no identificado": haz clic derecho
     sobre el archivo > Abrir > Abrir. O en Terminal, dentro de esta carpeta:
        python3 MiBOX4Optimizer.py

WINDOWS
  1. Instala Python desde https://www.python.org/downloads/ (marca "Add python.exe to PATH").
  2. Doble clic en "MiBOX4 Optimizer (Python).bat".
  La versión de Windows en PowerShell (MiBOX4 Optimizer.bat) no necesita Python: si solo usas
  Windows, esa es la más sencilla.

DATOS
  Se guardan en Documentos/MiBOX4 Optimizer (en Linux sin carpeta Documentos, en tu carpeta personal).
  Es la misma carpeta que usa la versión de Windows: lo que hagas con una se puede deshacer con la otra.
  adb descargado: Windows %LOCALAPPDATA%\MiBOX4 Optimizer, macOS ~/Library/Application Support/MiBOX4 Optimizer,
  Linux ~/.local/share/mibox4-optimizer.

PARA ABRIRLA EN UN IDIOMA CONCRETO
  python3 MiBOX4Optimizer.py --lang en     (es, en, de, fr, it, pt, ro, pl, tr, ru, ar)


*******************************************************************************
  ENGLISH
*******************************************************************************

REQUIREMENTS
  - Python 3.8 or later with Tkinter (the window library).
  - adb: the app downloads it from Google with the "Download adb from Google" button if you don't have it.
  - TV box compatibility: the same as the Windows version (see README_en.txt).

LINUX (Ubuntu, Debian, Mint...)
  1. Install Python with Tkinter:  sudo apt install python3 python3-tk
     Fedora:                       sudo dnf install python3 python3-tkinter
     Arch:                         sudo pacman -S python tk
  2. (Optional) system adb:        sudo apt install adb
  3. Open the app: double-click mibox4-optimizer.sh (choose "Run"), or in a terminal:
        ./mibox4-optimizer.sh
     If it does not run, give it permission once:   chmod +x mibox4-optimizer.sh

MACOS
  1. Install Python from https://www.python.org/downloads/ (the official installer includes Tkinter).
     Homebrew also works:   brew install python python-tk
     (The "python3" from the Xcode tools ships an old Tkinter that looks bad: better not to use it.)
  2. Open the app by double-clicking "MiBOX4 Optimizer.command".
     The first time, macOS may say it is from an "unidentified developer": right-click the file >
     Open > Open. Or in Terminal, inside this folder:
        python3 MiBOX4Optimizer.py

WINDOWS
  1. Install Python from https://www.python.org/downloads/ (tick "Add python.exe to PATH").
  2. Double-click "MiBOX4 Optimizer (Python).bat".
  The PowerShell Windows version (MiBOX4 Optimizer.bat) does not need Python: if you only use
  Windows, that one is the simplest.

DATA
  Stored in Documents/MiBOX4 Optimizer (on Linux without a Documents folder, in your home folder).
  It is the same folder the Windows version uses: what you do with one can be undone with the other.
  Downloaded adb: Windows %LOCALAPPDATA%\MiBOX4 Optimizer, macOS ~/Library/Application Support/MiBOX4 Optimizer,
  Linux ~/.local/share/mibox4-optimizer.

TO OPEN IT IN A SPECIFIC LANGUAGE
  python3 MiBOX4Optimizer.py --lang en     (es, en, de, fr, it, pt, ro, pl, tr, ru, ar)


--
MiBOX4 Optimizer (Python) v1.5
Autor / Author: GAMUSINO
Úsala bajo tu responsabilidad. / Use it at your own risk.
