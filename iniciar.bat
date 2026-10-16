@echo off
title Ender 3 Cura Profile Optimizer
cd /d "%~dp0"

echo ==============================================================
echo       Iniciando Ender 3 Cura Profile Optimizer
echo ==============================================================

if not exist ".venv\Scripts\python.exe" (
    echo [!] No se encontro el entorno virtual en .venv.
    echo Creando entorno virtual e instalando dependencias...
    python -m venv .venv
    .venv\Scripts\pip install -r requirements.txt
)

.venv\Scripts\python.exe start.py
pause
