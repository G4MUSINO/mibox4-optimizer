#!/bin/bash
# MiBOX4 Optimizer v1.5 (Python) - autor: GAMUSINO
# Doble clic en macOS para abrir la app.
cd "$(dirname "$0")" || exit 1
avisar() { osascript -e "display alert \"MiBOX4 Optimizer\" message \"$1\"" >/dev/null 2>&1 || echo "$1"; }
if ! command -v python3 >/dev/null 2>&1; then
  avisar "Python 3 is required / Se necesita Python 3: https://www.python.org/downloads/"
  exit 1
fi
if ! python3 -c "import tkinter" >/dev/null 2>&1; then
  avisar "Tkinter is missing / Falta Tkinter. Install Python from python.org or run: brew install python-tk"
  exit 1
fi
exec python3 MiBOX4Optimizer.py "$@"
