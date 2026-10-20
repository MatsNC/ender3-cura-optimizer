import os
import sys
import webbrowser
import threading
import time
import multiprocessing
import uvicorn

# Import app object directly for PyInstaller / frozen executable compatibility
from app.main import app

def open_browser():
    time.sleep(1.2)
    url = "http://127.0.0.1:8000"
    print(f"\n[+] Abriendo Creality Ender 3 & K1 Cura Optimizer en tu navegador: {url}")
    webbrowser.open(url)

if __name__ == "__main__":
    multiprocessing.freeze_support()
    print("=" * 65)
    print("    CREALITY ENDER 3 & K1 — CURA PROFILE OPTIMIZER")
    print("=" * 65)
    print("[*] Iniciando servidor web local en http://127.0.0.1:8000 ...")
    print("[*] Presiona Ctrl + C en esta ventana para detener el servidor.\n")
    
    # Automatically launch user browser in background thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run uvicorn server directly with app instance
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
