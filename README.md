# 🖨️ Ender 3 Cura Profile Optimizer

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Three.js](https://img.shields.io/badge/3D-Three.js_r128-black.svg)](https://threejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Cura Compatibility](https://img.shields.io/badge/Ultimaker_Cura-5.0_to_5.8+-orange.svg)](https://ultimaker.com/software/ultimaker-cura/)

**Ender 3 Cura Profile Optimizer** es una aplicación web local e interactiva diseñada para analizar archivos 3D (`.stl`), calcular su orientación óptima en el espacio y generar automáticamente un perfil de laminación `.curaprofile` perfectamente calibrado para la **Creality Ender 3 estándar**.

Elimina las conjeturas al laminar: la aplicación diagnostica la geometría de tu pieza, previene fallos típicos de una impresora tipo *bed-slinger* (plataforma móvil en Y) y te entrega un perfil listo para importar en Ultimaker Cura con un solo clic.

---

## 🎯 ¿Qué problema resuelve?

Configurar un laminador para la Ender 3 suele ser frustrante para principiantes y demandar tiempo a usuarios avanzados:
- **Inercia del eje Y (Bed-Slinger):** La Ender 3 mueve toda la cama caliente hacia adelante y hacia atrás. Si imprimes una pieza alta y esbelta con poca base, las aceleraciones del eje Y la despegan a mitad de impresión.
- **Tubo Bowden largo (~40 cm):** Los valores de retracción genéricos provocan hilos molestos (*stringing*) o atascos térmicos si se retrae en exceso.
- **Orientación ineficiente del STL:** Rotar la pieza manualmente a ojo suele traducirse en horas de soportes innecesarios, acabados rugosos y desperdicio de filamento.
- **Incompatibilidad de perfiles de Cura:** Las versiones de Cura (desde 5.0 hasta 5.8+) cambian internamente su número de versión de esquema (`setting_version`), rechazando perfiles generados para otras versiones.

Esta aplicación resuelve todo lo anterior de manera automatizada en segundos.

---

## ✨ Características Principales

### 1. 👁️ Visor 3D Interactivo de la Cama Ender 3
- Renderizado 3D acelerado por hardware con **Three.js**.
- Representación a escala real del volumen de impresión de la Ender 3: cama texturizada de **220 × 220 mm** con jaula volumétrica de **250 mm de altura**.
- Controles de órbita (rotar, desplazar y zoom) para inspeccionar la pieza desde cualquier ángulo.

### 2. 🧭 Auto-Orientación Espacial Inteligente
- Simula y analiza automáticamente las **6 orientaciones canónicas** del modelo ($+Z, -Z, +X, -X, +Y, -Y$).
- Aplica un algoritmo de optimización multi-criterio ponderado:
  - **Minimización de voladizos críticos ($>50^\circ$):** Reduce la necesidad de soportes y el tiempo de impresión.
  - **Maximización del área de contacto con la cama:** Asegura una adhesión firme en la primera capa.
  - **Optimización del centro de gravedad y altura $Z$:** Reduce el brazo de palanca y el balanceo frente a las sacudidas del eje Y.
- Botón **"Aplicar Orientación Óptima"** para rotar el modelo en el visor con un solo clic.

### 3. 🧠 Diagnóstico Físico y Motor de Reglas Heurísticas
- **Comprobación de límites físicos:** Alerta si la pieza excede los $220 \times 220 \times 250\text{ mm}$ o si cabe rotándola $45^\circ$ en diagonal.
- **Cálculo de volumen y peso real:** Estima los gramos de filamento necesarios considerando la densidad específica del material elegido (PLA, PLA+, PETG, ABS, TPU).
- **Detección de voladizos severos:** Recomienda automáticamente el uso de *Tree Supports* (soportes en árbol) con ángulos de contacto calculados.
- **Análisis de esbeltez (Inercia del eje Y):** Si la altura supera 2.5 veces el ancho de base, activa automáticamente *Brim* reforzado y reduce las aceleraciones del eje Y.
- **Configuración por material y propósito:**
  - **Materiales:** PLA / PLA+, PETG, ABS, TPU (flexible).
  - **Prioridades:** Calidad Estándar, Alta Resistencia Mecánica, Rápido (Borrador), o Máximo Detalle.

### 4. ⚙️ Compatibilidad Total con Ultimaker Cura (5.0 a 5.8+)
- Selector visual de versión de Cura que autoconfigura el `setting_version` exacto:
  - **Cura 5.0 / 5.1** $\rightarrow$ `setting_version = 20`
  - **Cura 5.2 / 5.3** $\rightarrow$ `setting_version = 21`
  - **Cura 5.4 / 5.5** $\rightarrow$ `setting_version = 22`
  - **Cura 5.6 / 5.7** $\rightarrow$ `setting_version = 23`
  - **Cura 5.8+** $\rightarrow$ `setting_version = 25`
  - **Cura 4.x (Legacy)** $\rightarrow$ `setting_version = 19`
- Selector de definición de máquina de Cura (`creality_base` o `creality_ender3`).
- Genera archivos `.curaprofile` limpios y sin advertencias de esquema, listos para importar.

### 5. 💾 Descarga Directa
- Guarda el archivo `.curaprofile` directamente en tu carpeta de **Descargas** de Windows con un solo clic.

---

## 🚀 Cómo Ejecutar la Aplicación

### Método 1: Inicio Rápido en Windows (Recomendado)
Haz doble clic en el archivo:
```text
iniciar.bat
```
El script activará el entorno, levantará el servidor local y abrirá automáticamente tu navegador en `http://127.0.0.1:8000`.

---

### Método 2: Desde la Terminal (Windows / Linux / macOS)

#### 1. Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/ender3-cura-optimizer.git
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

1. **Cargar el modelo:** Arrastra tu archivo `.stl` a la zona de carga o haz clic en *"Examinar archivo"*.
2. **Visualizar y Orientar:**
   - Observa la pieza en la cama 3D.
   - En la tarjeta **Orientación Óptima**, revisa el diagnóstico y presiona **"Aplicar Orientación Óptima"** para posicionarla en la mejor cara.
3. **Seleccionar Parámetros:**
   - **Material:** Elige PLA, PETG, ABS o TPU.
   - **Prioridad:** Elige Equilibrado, Máximo Detalle, Rápido o Mecánico.
   - **Versión de Cura:** Selecciona tu versión instalada (ej. *Cura 5.0 / 5.1* o *Cura 5.4*).
4. **Analizar:** Haz clic en **"Analizar y Optimizar"**.
5. **Descargar Perfil:** Revisa las métricas y recomendaciones en pantalla y haz clic en **"Descargar Perfil (.curaprofile)"**.

---

## 📥 Cómo Importar el Perfil en Ultimaker Cura

1. Abre **Ultimaker Cura** con tu impresora **Creality Ender 3** seleccionada.
2. En el menú superior, ve a:
   `Preferencias (Preferences)` ➔ `Configurar Cura... (Configure Cura...)` ➔ `Perfiles (Profiles)`.
3. Haz clic en el botón **Importar (Import)**.
4. Selecciona el archivo `.curaprofile` recién descargado (ubicado en tu carpeta de *Descargas*).
5. Cura te confirmará: *"El perfil se ha importado correctamente"*.
6. Haz clic en **Activar (Activate)** para que todos los parámetros óptimos queden aplicados a tu laminado.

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
