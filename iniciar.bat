@echo off
title Ender 3 & Creality K1 Cura Profile Optimizer
cd /d "%~dp0"

echo ==============================================================
echo       Iniciando Ender 3 & Creality K1 Cura Optimizer
echo ==============================================================

if exist "dist\CuraOptimizer.exe" (
    echo [*] Iniciando version ejecutable portable...
    "dist\CuraOptimizer.exe"
    exit /b
)

if not exist ".venv\Scripts\python.exe" (
    echo [!] No se encontro el entorno virtual en .venv.
    echo Creando entorno virtual e instalando dependencias...
    python -m venv .venv
    .venv\Scripts\pip install -r requirements.txt
)

.venv\Scripts\python.exe start.py
pause
