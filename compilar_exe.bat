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

echo [*] Empaquetando aplicacion y archivos estaticos en modo carpeta (--onedir)...
.venv\Scripts\pyinstaller --noconfirm --onedir --name "CuraOptimizer" --add-data "app/static;app/static" start.py

echo.
if exist "dist\CuraOptimizer\CuraOptimizer.exe" (
    echo ==============================================================
    echo [OK] Compilacion exitosa!
    echo Tu carpeta con la aplicacion esta lista en:
    echo %~dp0dist\CuraOptimizer\
    echo.
    echo Para compartirla: Comprime la carpeta "CuraOptimizer" completa.
    echo ==============================================================
) else (
    echo [!] Hubo un error durante la compilacion. Revisa la consola.
)

pause
