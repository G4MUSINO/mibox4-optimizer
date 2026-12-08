"""Prepara las carpetas y los ZIP de publicación de MiBOX4 Optimizer.

Uso:  python tools/empaquetar.py

1. Sincroniza python/ desde windows/ (fuente única): idiomas lang/*.json, manuales README_xx.txt e icono PNG
   (extraído del .ico); escribe los lanzadores de macOS y Linux con finales de línea Unix, y el de Windows.
2. Crea en dist/:
   - MiBOX4-Optimizer-Windows-PowerShell.zip  (versión PowerShell, sin instalar nada)
   - MiBOX4-Optimizer-Python.zip              (Windows, macOS y Linux con Python 3.8+; los lanzadores
                                               .sh y .command conservan el permiso de ejecución)
El .exe de Windows lo compila windows/exe-src/build.ps1.

Autor: GAMUSINO
"""
import os
import shutil
import struct
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN = os.path.join(RAIZ, "windows")
PY = os.path.join(RAIZ, "python")
DIST = os.path.join(RAIZ, "dist")

LANZADOR_MAC = """#!/bin/bash
# MiBOX4 Optimizer v1.5 (Python) - autor: GAMUSINO
# Doble clic en macOS para abrir la app.
cd "$(dirname "$0")" || exit 1
avisar() { osascript -e "display alert \\"MiBOX4 Optimizer\\" message \\"$1\\"" >/dev/null 2>&1 || echo "$1"; }
if ! command -v python3 >/dev/null 2>&1; then
  avisar "Python 3 is required / Se necesita Python 3: https://www.python.org/downloads/"
  exit 1
fi
if ! python3 -c "import tkinter" >/dev/null 2>&1; then
  avisar "Tkinter is missing / Falta Tkinter. Install Python from python.org or run: brew install python-tk"
  exit 1
fi
exec python3 MiBOX4Optimizer.py "$@"
"""

LANZADOR_LINUX = """#!/bin/sh
# MiBOX4 Optimizer v1.5 (Python) - autor: GAMUSINO
# Abre la app en Linux: ./mibox4-optimizer.sh  (o doble clic > Ejecutar)
cd "$(dirname "$0")" || exit 1
avisar() {
  if command -v zenity >/dev/null 2>&1; then zenity --error --title="MiBOX4 Optimizer" --text="$1" 2>/dev/null
  elif command -v kdialog >/dev/null 2>&1; then kdialog --error "$1" 2>/dev/null
  else echo "$1"; fi
}
if ! command -v python3 >/dev/null 2>&1; then
  avisar "Python 3 is required / Se necesita Python 3:  sudo apt install python3 python3-tk"
  exit 1
fi
if ! python3 -c "import tkinter" >/dev/null 2>&1; then
  avisar "Tkinter is missing / Falta Tkinter:  sudo apt install python3-tk   (Fedora: sudo dnf install python3-tkinter)"
  exit 1
fi
exec python3 MiBOX4Optimizer.py "$@"
"""

LANZADOR_WIN = """@echo off
rem MiBOX4 Optimizer v1.5 (Python) - autor: GAMUSINO
rem Abre la app con el Python instalado, sin ventana de consola.
where pyw >nul 2>nul && (start "" pyw -3 "%~dp0MiBOX4Optimizer.py" %* & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "%~dp0MiBOX4Optimizer.py" %* & exit /b)
echo Python 3 no esta instalado / is not installed: https://www.python.org/downloads/
pause
"""

LANZADORES = [("MiBOX4 Optimizer.command", LANZADOR_MAC, "\n"), ("mibox4-optimizer.sh", LANZADOR_LINUX, "\n"),
              ("MiBOX4 Optimizer (Python).bat", LANZADOR_WIN, "\r\n")]
EJECUTABLES = {"MiBOX4 Optimizer.command", "mibox4-optimizer.sh"}
WIN_ARCHIVOS = ["MiBOX4 Optimizer.bat", "MiBOX4Optimizer.ps1", "MiBOX4Optimizer.Core.ps1", "MiBOX4Optimizer.ico"]
PY_ARCHIVOS = ["MiBOX4Optimizer.py", "mibox4_core.py", "MiBOX4Optimizer.png", "PYTHON_README.txt"] + [n for n, _, _ in LANZADORES]


def png_de_ico(ico, lado=256):
    with open(ico, "rb") as f:
        datos = f.read()
    for i in range(struct.unpack_from("<H", datos, 4)[0]):
        ancho, _, _, _, _, _, tam, ofs = struct.unpack_from("<BBBBHHII", datos, 6 + 16 * i)
        if (ancho or 256) == lado:
            return datos[ofs:ofs + tam]
    raise ValueError(f"El .ico no tiene imagen de {lado} px")


def manuales():
    return sorted(f for f in os.listdir(WIN) if f.startswith("README_") and f.endswith(".txt"))


def idiomas():
    return sorted(os.listdir(os.path.join(WIN, "lang")))


def sincronizar_python():
    os.makedirs(os.path.join(PY, "lang"), exist_ok=True)
    for f in idiomas():
        shutil.copy2(os.path.join(WIN, "lang", f), os.path.join(PY, "lang", f))
    for f in manuales():
        shutil.copy2(os.path.join(WIN, f), os.path.join(PY, f))
    with open(os.path.join(PY, "MiBOX4Optimizer.png"), "wb") as f:
        f.write(png_de_ico(os.path.join(WIN, "MiBOX4Optimizer.ico")))
    for nombre, texto, fin in LANZADORES:
        ruta = os.path.join(PY, nombre)
        with open(ruta, "w", encoding="utf-8", newline=fin) as f:
            f.write(texto)
        if nombre in EJECUTABLES:
            os.chmod(ruta, 0o755)  # noqa: S103  # nosec B103 (lanzadores: deben ser ejecutables)


def crear_zip(ruta_zip, carpeta_zip, origen, relativos):
    """ZIP con permisos Unix (755 para los lanzadores), para que macOS y Linux puedan ejecutarlos."""
    with zipfile.ZipFile(ruta_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in relativos:
            info = zipfile.ZipInfo(f"{carpeta_zip}/{rel}")
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = (0o100755 if os.path.basename(rel) in EJECUTABLES else 0o100644) << 16
            with open(os.path.join(origen, rel.replace("/", os.sep)), "rb") as f:
                z.writestr(info, f.read())
    print(f"  {os.path.relpath(ruta_zip, RAIZ)}  ({len(relativos)} archivos, {os.path.getsize(ruta_zip) // 1024} KB)")


def main():
    sincronizar_python()
    print("python/ sincronizado desde windows/")
    os.makedirs(DIST, exist_ok=True)
    comunes = manuales() + ["lang/" + f for f in idiomas()]
    crear_zip(os.path.join(DIST, "MiBOX4-Optimizer-Windows-PowerShell.zip"), "MiBOX4 Optimizer", WIN, WIN_ARCHIVOS + comunes)
    crear_zip(os.path.join(DIST, "MiBOX4-Optimizer-Python.zip"), "MiBOX4 Optimizer (Python)", PY, PY_ARCHIVOS + comunes)


if __name__ == "__main__":
    main()
