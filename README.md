# 🖨️ Ender 3 & Creality K1 Cura Profile Optimizer

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Three.js](https://img.shields.io/badge/3D-Three.js_r128-black.svg)](https://threejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Cura Compatibility](https://img.shields.io/badge/Ultimaker_Cura-5.0_to_5.8+-orange.svg)](https://ultimaker.com/software/ultimaker-cura/)
[![Standalone Executable](https://img.shields.io/badge/Portable-Windows_.exe-success.svg)](dist/CuraOptimizer.exe)

**Ender 3 & Creality K1 Cura Profile Optimizer** es una aplicación interactiva diseñada para analizar archivos 3D (`.stl`), calcular su orientación óptima en el espacio y generar perfiles de laminación `.curaprofile` calibrados para:
1. **Creality Ender 3:** Cinemática cartesiana tipo *bed-slinger* (cama móvil en Y), extrusión Bowden (o Direct mod) y velocidades estándar (40–60 mm/s).
2. **Creality K1 / K1 Max:** Cinemática CoreXY de alta velocidad (hasta 300 mm/s), extrusor Direct Drive de doble engranaje, hotend cerámico de alto caudal y cabina cerrada de serie.

---

## 🚀 Cómo Ejecutar la Aplicación

### Método 1: Ejecutable Portable Standalone (¡Para cualquier PC sin instalar Python!)
Si deseas llevar la aplicación a cualquier computadora con Windows sin necesidad de tener instalado Python ni dependencias:
1. Dirígete a la carpeta `dist/` y ejecuta directamente:
   ```text
   dist\CuraOptimizer.exe
   ```
2. Para regenerar o compilar el `.exe` tras realizar cambios, simplemente haz doble clic en:
   ```text
   compilar_exe.bat
   ```
   *El ejecutable levantará el servidor web local y abrirá automáticamente tu navegador predeterminado en `http://127.0.0.1:8000`.*

---

### Método 2: Inicio Rápido en Windows con Entorno Virtual
Haz doble clic en:
```text
iniciar.bat
```
El script creará automáticamente el entorno virtual `.venv` si no existe, instalará dependencias y abrirá la aplicación en tu navegador.


---

### Método 2: Desde la Terminal (Windows / Linux / macOS)

#### 1. Clonar el repositorio
```bash
git clone https://github.com/MatsNC/ender3-cura-optimizer.git
cd ender3-cura-optimizer
```

#### 2. Crear y activar el entorno virtual
**En Windows (PowerShell / CMD):**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**En Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. Instalar las dependencias
```bash
pip install -r requirements.txt
```

#### 4. Iniciar la aplicación
```bash
python start.py
```
O directamente con Uvicorn:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Abre tu navegador en: **`http://127.0.0.1:8000`**

---

## 📖 Guía de Uso Paso a Paso

1. **Seleccionar la Impresora:** Elige directamente en la tarjeta superior si vas a imprimir en **Creality Ender 3** (Bowden / Cartesiana) o en **Creality K1 / K1 Max** (CoreXY / 300 mm/s).
2. **Cargar el modelo:** Arrastra tu archivo `.stl` a la zona de carga o prueba los modelos de muestra (*Cubo 20mm* o *Pieza Asimétrica*).
3. **Visualizar y Orientar:**
   - Observa la pieza posicionada sobre la cama 3D.
   - Presiona **"Auto-Orientar"** para encontrar la postura con menor cantidad de voladizos y máxima superficie de contacto.
4. **Configurar:** Ajusta tu filamento (PLA, PLA+, PETG, TPU, ABS) y tu objetivo de impresión (Equilibrado, Resistencia, Detalle, Rapidez).
5. **Exportar según tu Laminador:**
   - **Para Ultimaker Cura:** Haz clic en **"Cura (.curaprofile)"**.
   - **Para Creality Cloud / Creality Print:** Haz clic en **"Creality Cloud / Print (.json)"** o pulsa **"Copiar"** para llevar los parámetros al portapapeles.

---

## 📥 Cómo Importar el Perfil

### En Ultimaker Cura:
1. Abre **Ultimaker Cura** con tu impresora seleccionada (**Ender 3** o **Creality K1**).
2. Ve a `Ajustes` ➔ `Perfil` ➔ `Gestionar perfiles...` ➔ `Importar`.
3. Selecciona el archivo `.curaprofile` descargado y pulsa **Activar**.

### En Creality Cloud (Web / App):
1. Entra a [crealitycloud.com](https://www.crealitycloud.com) y ve a **Cloud Slicer**.
2. Selecciona tu modelo de impresora (**K1** o **Ender 3**) y sube tu archivo `.stl`.
3. Haz clic en **Importar Perfil** para subir el archivo `.json` descargado, o pulsa **"Copiar"** en este optimizador para verificar/ingresar los valores clave (altura de capa, velocidades, temperaturas y soportes).
4. Lanza el laminado en la nube y manda a imprimir por WiFi.

### En Creality Print (Software de PC v4 / v5):
1. Abre **Creality Print**.
2. En la sección de **Parámetros de Proceso (Process Presets)**, pulsa **Importar**:
   - En **Creality Print v5** (OrcaSlicer base): importa el archivo `.json`.
   - En **Creality Print v4** (Cura base): importa el archivo `.curaprofile`.
3. Haz clic en **Laminar (Slice)**.

---

## 📂 Estructura del Proyecto

```text
ender3_cura_optimizer/
├── app/
│   ├── main.py              # API REST con FastAPI (rutas /analyze, /download-profile, /orient)
│   ├── stl_analyzer.py      # Motor geométrico (volumen, voladizos, centroide, 6 orientaciones)
│   ├── rules_engine.py      # Lógica experta de impresión 3D para Ender 3
│   ├── curaprofile_gen.py   # Constructor de paquetes comprimidos .curaprofile (Cura 4.x a 5.8+)
│   └── static/
│       ├── index.html       # Interfaz gráfica moderna con panel de control y visor
│       ├── styles.css       # Estilos CSS modernos (Glassmorphism, Dark theme)
│       └── app.js           # Lógica frontend y motor de renderizado Three.js (r128)
├── tests/
│   ├── test_analyzer.py     # Pruebas unitarias de geometría y voladizos
│   └── test_orientation.py  # Pruebas de algoritmo de auto-orientación
├── iniciar.bat              # Lanzador directo de 1-clic para Windows
├── start.py                 # Script de arranque multiplataforma con apertura de navegador
├── requirements.txt         # Dependencias Python (FastAPI, NumPy-STL, Trimesh, SciPy, etc.)
├── .gitignore               # Filtro de archivos para Git
├── LICENSE                  # Licencia MIT
└── README.md                # Documentación del proyecto
```

---

## 🧪 Ejecución de Pruebas Unitarias

Para validar el motor de cálculo geométrico y de orientación:
```bash
pytest tests/ -v
```

---

## 🛠️ Tecnologías Utilizadas

- **Backend:** Python 3.10+, FastAPI, Uvicorn.
- **Procesamiento de Mallas 3D:** NumPy-STL, Trimesh, SciPy, NumPy.
- **Frontend:** HTML5 semántico, Vanilla JavaScript (ES6+), CSS3 moderno.
- **Gráficos 3D:** Three.js (r128), OrbitControls, STLLoader.
- **Empaquetado:** Python `zipfile` y generador nativo de esquemas `.inst.cfg`.

---

## 📄 Licencia

Este proyecto está bajo la Licencia **MIT** - consulta el archivo [LICENSE](LICENSE) para más detalles. Puedes usarlo, modificarlo y compartirlo libremente.

---

*Desarrollado para la comunidad de impresión 3D y usuarios de Creality Ender 3.*
