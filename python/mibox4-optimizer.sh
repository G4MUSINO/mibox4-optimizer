#!/bin/sh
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
