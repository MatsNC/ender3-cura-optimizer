@echo off
title Compilador de Cura Optimizer
cd /d "%~dp0"

echo ==============================================================
echo       Generando Ejecutable Portable (CuraOptimizer.exe)
echo ==============================================================

if not exist ".venv\Scripts\pyinstaller.exe" (
    echo [!] Instalando PyInstaller en el entorno virtual...
    .venv\Scripts\pip install pyinstaller
)

echo [*] Empaquetando aplicacion y archivos estaticos...
.venv\Scripts\pyinstaller --noconfirm --onefile --name "CuraOptimizer" --add-data "app/static;app/static" start.py

echo.
if exist "dist\CuraOptimizer.exe" (
    echo ==============================================================
    echo [OK] Compilacion exitosa!
    echo Tu archivo ejecutable esta listo en:
    echo %~dp0dist\CuraOptimizer.exe
    echo.
    echo Puedes copiar este unico archivo a cualquier PC con Windows
    echo y funcionara directamente sin necesidad de instalar Python.
    echo ==============================================================
) else (
    echo [!] Hubo un error durante la compilacion. Revisa la consola.
)

pause
