# 🖨️ Ender 3 Cura Profile Optimizer

Aplicación independiente con interfaz web moderna para **analizar archivos STL en 3D**, optimizar su orientación espacial y generar la **configuración óptima de Ultimaker Cura** calibrada específicamente para la impresora **Creality Ender 3 estándar** (extrusor Bowden, boquilla de 0.4 mm y volumen de impresión de 220×220×250 mm).

---

## ✨ Características Principales

1. **Visor 3D Interactivo de la Cama Ender 3:**
   - Renderizado en tiempo real con **Three.js** centrado en la cama calefactada de 220×220 mm con jaula volumétrica de 250 mm.
   - Controles de órbita, rotación y zoom para inspección visual detallada.

2. **Orientación Óptima Automática:**
   - Algoritmo que simula y evalúa las **6 orientaciones canónicas** espaciales del modelo STL.
   - Puntuación multi-criterio ponderada:
     - **Minimización de voladizos críticos ($>50^\circ$):** reduce drásticamente el material de soporte y el tiempo de impresión.
     - **Maximización del área de contacto en cama:** garantiza una primera capa firme.
     - **Optimización de altura $Z$:** reduce el riesgo de balanceo por la inercia del eje $Y$ (plataforma móvil "bed-slinger").
   - Botón interactivo para aplicar la rotación óptima en el visor 3D con un solo clic.

3. **Diagnóstico Geométrico y Mecánico:**
   - **Dimensiones y Encaje:** Verifica si la pieza cabe dentro de $220 \times 220 \times 250\text{ mm}$ o si requiere rotación.
   - **Volumen y Peso Estimado:** Calcula el consumo de filamento en gramos según el material seleccionado (PLA, PLA+, PETG, TPU, ABS).
   - **Detección de Voladizos Críticos:** Evalúa caras con ángulo $>50^\circ-55^\circ$ para activar soportes automáticos (recomendando *Tree supports*).
   - **Estabilidad en Cama (Y-Axis Inertia):** Evalúa la relación de esbeltez (altura vs base) y recomienda refuerzos como *Brim* o ajustes de aceleración/jerk.

4. **Compatibilidad Multi-Versión con Ultimaker Cura:**
   - Selector integrado para autoconfigurar el esquema y `setting_version` exacto:
     - **Cura 5.0 / 5.1** (`setting_version = 20`)
     - **Cura 5.2 / 5.3** (`setting_version = 21`)
     - **Cura 5.4 / 5.5** (`setting_version = 22`)
     - **Cura 5.6 / 5.7** (`setting_version = 23`)
     - **Cura 5.8+** (`setting_version = 25`)
     - **Cura 4.x Legacy** (`setting_version = 19`)
   - Selección de definición de máquina (`creality_base` o `creality_ender3`).

5. **Exportación Directa a `.curaprofile`:**
   - Genera el paquete comprimido `.curaprofile` con contenedores válidos de configuración global y de extrusor.
   - Descarga directa con un clic lista para importar.

---

## 🚀 Instalación y Puesta en Marcha

### Prerrequisitos
- Python 3.10 o superior
- Git

### 1. Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/ender3-cura-optimizer.git
cd ender3-cura-optimizer
```

### 2. Configurar entorno e instalar dependencias
```bash
python -m venv .venv

# En Windows:
.venv\Scripts\activate
pip install -r requirements.txt

# En Linux / macOS:
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Iniciar la aplicación
**En Windows:** simplemente ejecuta `iniciar.bat` o:
```bash
.venv\Scripts\python.exe start.py
```
**En Linux / macOS:**
```bash
python start.py
```

El navegador se abrirá automáticamente en `http://127.0.0.1:8000`.

---

## 📥 Cómo Importar el Perfil en Ultimaker Cura

1. Abre **Ultimaker Cura** con tu impresora **Creality Ender 3** seleccionada.
2. En la barra superior, ve a:
   `Ajustes (Settings)` ➔ `Perfil (Profile)` ➔ `Gestionar perfiles... (Manage Profiles...)`
3. Haz clic en el botón **Importar (Import)**.
4. Selecciona el archivo `.curaprofile` descargado desde la app (guardado en tu carpeta *Descargas*).
5. Haz clic en **Activar (Activate)** para cargar todos los parámetros calculados y listos para laminar.

---

## 🛠️ Stack Tecnológico
- **Backend:** FastAPI, Uvicorn, NumPy-STL, Trimesh, SciPy.
- **Frontend:** Vanilla JS, Three.js (r128), OrbitControls, STLLoader, CSS3 Modern Glassmorphism.
- **Tests:** Pytest.

---

## 📄 Licencia
Distribuido bajo la Licencia MIT. Consulta el archivo `LICENSE` para más información.
