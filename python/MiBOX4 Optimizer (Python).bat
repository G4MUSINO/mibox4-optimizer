@echo off
rem MiBOX4 Optimizer v1.5 (Python) - autor: GAMUSINO
rem Abre la app con el Python instalado, sin ventana de consola.
where pyw >nul 2>nul && (start "" pyw -3 "%~dp0MiBOX4Optimizer.py" %* & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "%~dp0MiBOX4Optimizer.py" %* & exit /b)
echo Python 3 no esta instalado / is not installed: https://www.python.org/downloads/
pause
