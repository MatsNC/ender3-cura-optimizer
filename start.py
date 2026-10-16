import os
import sys
import webbrowser
import threading
import time
import uvicorn

def open_browser():
    time.sleep(1.2)
    url = "http://127.0.0.1:8000"
    print(f"\n[+] Abriendo Ender 3 Cura Optimizer en tu navegador: {url}")
    webbrowser.open(url)

if __name__ == "__main__":
    print("=" * 65)
    print("      CREALITY ENDER 3 — CURA PROFILE OPTIMIZER")
    print("=" * 65)
    print("[*] Iniciando servidor web local en http://127.0.0.1:8000 ...")
    print("[*] Presiona Ctrl + C en esta ventana para detener el servidor.\n")
    
    # Automatically launch user browser
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, log_level="info")
