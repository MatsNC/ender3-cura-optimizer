// Ender 3 & Creality K1 Cura Profile Optimizer Frontend Logic
document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("stl-file-input");
  const fileStatus = document.getElementById("file-status");
  const printerSelect = document.getElementById("printer-select");
  const cardEnder3 = document.getElementById("card-ender3");
  const cardK1 = document.getElementById("card-k1");
  const selectedPrinterHint = document.getElementById("selected-printer-hint");
  const materialSelect = document.getElementById("material-select");
  const goalSelect = document.getElementById("goal-select");
  const extruderSelect = document.getElementById("extruder-select");
  const curaVersionSelect = document.getElementById("cura-version-select");
  const definitionSelect = document.getElementById("definition-select");
  const btnRecalculate = document.getElementById("btn-recalculate");
  const btnDownloadProfile = document.getElementById("btn-download-profile");
  const btnDownloadCreality = document.getElementById("btn-download-creality");
  const btnCopyCloud = document.getElementById("btn-copy-cloud");
  const btnLoadSample = document.getElementById("btn-load-sample");
  const btnLoadWedge = document.getElementById("btn-load-wedge");
  const badgePrinterDisplay = document.getElementById("badge-printer-display");
  const bedDimensionLabel = document.getElementById("bed-dimension-label");

  // Orientation Toolbar Controls
  const btnAutoOrient = document.getElementById("btn-auto-orient");
  const btnResetOrient = document.getElementById("btn-reset-orient");
  const btnRotX = document.getElementById("btn-rot-x");
  const btnRotY = document.getElementById("btn-rot-y");
  const btnRotZ = document.getElementById("btn-rot-z");
  const btnDownloadStl = document.getElementById("btn-download-stl");
  
  // Dashboard & Results
  const canvasContainer = document.getElementById("canvas-container");
  const canvasPlaceholder = document.getElementById("canvas-placeholder");
  const metricDim = document.getElementById("metric-dim");
  const metricFit = document.getElementById("metric-fit");
  const metricVol = document.getElementById("metric-vol");
  const metricWeight = document.getElementById("metric-weight");
  const metricStability = document.getElementById("metric-stability");
  const metricAdhesion = document.getElementById("metric-adhesion");
  const metricOverhangs = document.getElementById("metric-overhangs");
  const metricSupportType = document.getElementById("metric-support-type");
  const alertsContainer = document.getElementById("alerts-container");
  const settingsAccordion = document.getElementById("settings-accordion");

  // State
  let currentFile = null;
  let rawArrayBuffer = null;
  let currentAnalysis = null;
  let currentRotation = { x: 0, y: 0, z: 0 };
  let autoOrientNotice = null;

  let threeScene = null;
  let threeCamera = null;
  let threeRenderer = null;
  let threeControls = null;
  let currentMesh = null;

  function setOrientationControlsEnabled(enabled) {
    if (btnAutoOrient) btnAutoOrient.disabled = !enabled;
    if (btnResetOrient) btnResetOrient.disabled = !enabled;
    if (btnRotX) btnRotX.disabled = !enabled;
    if (btnRotY) btnRotY.disabled = !enabled;
    if (btnRotZ) btnRotZ.disabled = !enabled;
    if (btnDownloadStl) btnDownloadStl.disabled = !enabled;
  }

  function setDownloadButtonsEnabled(enabled) {
    if (btnDownloadProfile) btnDownloadProfile.disabled = !enabled;
    if (btnDownloadCreality) btnDownloadCreality.disabled = !enabled;
    if (btnCopyCloud) btnCopyCloud.disabled = !enabled;
  }

  // Initialize Three.js Bed Preview
  function initThree() {
    const width = canvasContainer.clientWidth || 400;
    const height = canvasContainer.clientHeight || 280;

    threeScene = new THREE.Scene();
    threeScene.background = new THREE.Color(0x0c111c);

    threeCamera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    threeCamera.position.set(180, 160, 240);

    threeRenderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    threeRenderer.setSize(width, height);
    threeRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    threeRenderer.shadowMap.enabled = true;
    canvasContainer.appendChild(threeRenderer.domElement);

    threeControls = new THREE.OrbitControls(threeCamera, threeRenderer.domElement);
    threeControls.enableDamping = true;
    threeControls.dampingFactor = 0.05;
    threeControls.maxPolarAngle = Math.PI / 2 - 0.05; // Don't go below bed

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.65);
    threeScene.add(ambientLight);

    const dirLight1 = new THREE.DirectionalLight(0x67e8f9, 0.85);
    dirLight1.position.set(100, 200, 100);
    threeScene.add(dirLight1);

    const dirLight2 = new THREE.DirectionalLight(0x818cf8, 0.6);
    dirLight2.position.set(-100, -100, -100);
    threeScene.add(dirLight2);

    // Ender 3 Bed Representation (220 x 220 mm)
    const gridHelper = new THREE.GridHelper(220, 22, 0x06b6d4, 0x243048);
    gridHelper.position.y = 0;
    threeScene.add(gridHelper);

    // Bed Border Box
    const bedGeo = new THREE.BoxGeometry(220, 1, 220);
    const bedEdges = new THREE.EdgesGeometry(bedGeo);
    const bedLine = new THREE.LineSegments(bedEdges, new THREE.LineBasicMaterial({ color: 0x0891b2, linewidth: 2 }));
    bedLine.position.y = -0.5;
    threeScene.add(bedLine);

    // Animation loop
    function animate() {
      requestAnimationFrame(animate);
      threeControls.update();
      threeRenderer.render(threeScene, threeCamera);
    }
    animate();

    window.addEventListener("resize", () => {
      if (!canvasContainer || !threeRenderer || !threeCamera) return;
      const w = canvasContainer.clientWidth;
      const h = canvasContainer.clientHeight;
      threeCamera.aspect = w / h;
      threeCamera.updateProjectionMatrix();
      threeRenderer.setSize(w, h);
    });
  }

  // Load and render STL mesh into 3D scene with rotation and bed seating
  function renderSTLInScene(arrayBuffer, rx = 0, ry = 0, rz = 0) {
    if (!threeScene) initThree();
    if (canvasPlaceholder) canvasPlaceholder.style.display = "none";

    // Remove previous mesh
    if (currentMesh) {
      threeScene.remove(currentMesh);
      if (currentMesh.geometry) currentMesh.geometry.dispose();
      if (currentMesh.material) currentMesh.material.dispose();
      currentMesh = null;
    }

    try {
      const loader = new THREE.STLLoader();
      const geometry = loader.parse(arrayBuffer);

      // Apply User or Auto Rotations (in degrees converted to radians)
      if (rx !== 0) geometry.rotateX((rx * Math.PI) / 180);
      if (ry !== 0) geometry.rotateY((ry * Math.PI) / 180);
      if (rz !== 0) geometry.rotateZ((rz * Math.PI) / 180);

      geometry.computeVertexNormals();
      geometry.computeBoundingBox();
      const bbox = geometry.boundingBox;

      // Center geometry in X and Y, and place bottom min Z exactly at 0
      const centerX = (bbox.min.x + bbox.max.x) / 2;
      const centerY = (bbox.min.y + bbox.max.y) / 2;
      const minZ = bbox.min.z;
      geometry.translate(-centerX, -centerY, -minZ);

      // Cyan metallic material
      const material = new THREE.MeshStandardMaterial({
        color: 0x06b6d4,
        roughness: 0.35,
        metalness: 0.25,
        flatShading: false
      });

      currentMesh = new THREE.Mesh(geometry, material);

      // In Three.js with rotation.x = -PI/2, STL Z becomes Three.js +Y
      currentMesh.rotation.x = -Math.PI / 2;
      currentMesh.position.set(0, 0, 0);

      threeScene.add(currentMesh);

      // Adjust camera distance to accommodate model size
      const sizeX = bbox.max.x - bbox.min.x;
      const sizeY = bbox.max.y - bbox.min.y;
      const sizeZ = bbox.max.z - bbox.min.z;
      const maxDim = Math.max(sizeX, sizeY, sizeZ);
      const camDist = Math.max(maxDim * 2.2, 120);
      threeCamera.position.set(camDist, camDist * 0.8, camDist);
      threeControls.target.set(0, sizeZ / 4, 0);
      threeControls.update();
    } catch (err) {
      console.warn("Could not display 3D preview:", err);
    }
  }

  // File Handling
  dropzone.addEventListener("click", () => fileInput.click());

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("drag-active");
  });

  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("drag-active");
  });

  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("drag-active");
    if (e.dataTransfer.files.length > 0) {
      handleSelectedFile(e.dataTransfer.files[0]);
    }
  });

  fileInput.addEventListener("change", (e) => {
    if (e.target.files.length > 0) {
      handleSelectedFile(e.target.files[0]);
    }
  });

  function handleSelectedFile(file) {
    if (!file.name.toLowerCase().endsWith(".stl")) {
      alert("Por favor, selecciona un archivo .STL");
      return;
    }
    currentFile = file;
    currentRotation = { x: 0, y: 0, z: 0 };
    autoOrientNotice = null;

    fileStatus.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
    fileStatus.classList.add("loaded");
    btnRecalculate.disabled = false;
    setOrientationControlsEnabled(true);

    const reader = new FileReader();
    reader.onload = (e) => {
      rawArrayBuffer = e.target.result;
      renderSTLInScene(rawArrayBuffer, 0, 0, 0);
    };
    reader.readAsArrayBuffer(file);

    triggerAnalysis();
  }

  // Sample Models
  btnLoadSample.addEventListener("click", async () => {
    try {
      btnLoadSample.textContent = "Cargando...";
      const res = await fetch("/api/sample-cube");
      const blob = await res.blob();
      const file = new File([blob], "Cubo_Calibracion_20mm.stl", { type: "application/sla" });
      btnLoadSample.textContent = "Cubo 20mm";
      handleSelectedFile(file);
    } catch (err) {
      console.error(err);
      btnLoadSample.textContent = "Error";
    }
  });

  if (btnLoadWedge) {
    btnLoadWedge.addEventListener("click", async () => {
      try {
        btnLoadWedge.textContent = "Cargando...";
        const res = await fetch("/api/sample-wedge");
        const blob = await res.blob();
        const file = new File([blob], "Pieza_Asimetrica_Alta.stl", { type: "application/sla" });
        btnLoadWedge.textContent = "Pieza Asimétrica";
        handleSelectedFile(file);
      } catch (err) {
        console.error(err);
        btnLoadWedge.textContent = "Error";
      }
    });
  }

  // Rotation Controls
  if (btnRotX) {
    btnRotX.addEventListener("click", () => {
      if (!currentFile || !rawArrayBuffer) return;
      currentRotation.x = (currentRotation.x + 90) % 360;
      autoOrientNotice = `Rotado manualmente: X = ${currentRotation.x}°, Y = ${currentRotation.y}°, Z = ${currentRotation.z}°`;
      renderSTLInScene(rawArrayBuffer, currentRotation.x, currentRotation.y, currentRotation.z);
      triggerAnalysis();
    });
  }

  if (btnRotY) {
    btnRotY.addEventListener("click", () => {
      if (!currentFile || !rawArrayBuffer) return;
      currentRotation.y = (currentRotation.y + 90) % 360;
      autoOrientNotice = `Rotado manualmente: X = ${currentRotation.x}°, Y = ${currentRotation.y}°, Z = ${currentRotation.z}°`;
      renderSTLInScene(rawArrayBuffer, currentRotation.x, currentRotation.y, currentRotation.z);
      triggerAnalysis();
    });
  }

  if (btnRotZ) {
    btnRotZ.addEventListener("click", () => {
      if (!currentFile || !rawArrayBuffer) return;
      currentRotation.z = (currentRotation.z + 90) % 360;
      autoOrientNotice = `Rotado manualmente: X = ${currentRotation.x}°, Y = ${currentRotation.y}°, Z = ${currentRotation.z}°`;
      renderSTLInScene(rawArrayBuffer, currentRotation.x, currentRotation.y, currentRotation.z);
      triggerAnalysis();
    });
  }

  if (btnResetOrient) {
    btnResetOrient.addEventListener("click", () => {
      if (!currentFile || !rawArrayBuffer) return;
      currentRotation = { x: 0, y: 0, z: 0 };
      autoOrientNotice = "Restablecido a la orientación original del archivo.";
      renderSTLInScene(rawArrayBuffer, 0, 0, 0);
      triggerAnalysis();
    });
  }

  // Dedicated Printer Selection Handler
  function setPrinter(printerId) {
    const isK1 = printerId === "k1";
    if (printerSelect) printerSelect.value = isK1 ? "k1" : "ender3";

    if (cardEnder3 && cardK1) {
      if (isK1) {
        cardEnder3.classList.remove("active");
        cardK1.classList.add("active");
      } else {
        cardK1.classList.remove("active");
        cardEnder3.classList.add("active");
      }
    }

    if (selectedPrinterHint) {
      selectedPrinterHint.textContent = isK1 ? "Creality K1 (CoreXY) Seleccionada" : "Ender 3 (Bowden) Seleccionada";
      selectedPrinterHint.style.color = isK1 ? "#c084fc" : "var(--accent-cyan)";
    }

    if (isK1) {
      extruderSelect.value = "direct";
      if (definitionSelect.value === "creality_ender3") {
        definitionSelect.value = "creality_k1";
      }
      if (badgePrinterDisplay) badgePrinterDisplay.textContent = "Creality K1 (CoreXY 300mm/s)";
      if (bedDimensionLabel) bedDimensionLabel.textContent = "Visualizador 3D (Cama Creality K1: 220×220 mm CoreXY PEI)";
    } else {
      extruderSelect.value = "bowden";
      if (definitionSelect.value === "creality_k1") {
        definitionSelect.value = "creality_base";
      }
      if (badgePrinterDisplay) badgePrinterDisplay.textContent = "Ender 3 (Bowden 0.4mm)";
      if (bedDimensionLabel) bedDimensionLabel.textContent = "Visualizador 3D (Cama Ender 3: 220×220 mm)";
    }

    if (currentFile) triggerAnalysis();
  }

  if (cardEnder3) cardEnder3.addEventListener("click", () => setPrinter("ender3"));
  if (cardK1) cardK1.addEventListener("click", () => setPrinter("k1"));
  if (printerSelect) printerSelect.addEventListener("change", () => setPrinter(printerSelect.value));

  // Auto-Orient Button
  if (btnAutoOrient) {
    btnAutoOrient.addEventListener("click", async () => {
      if (!currentFile) return;

      btnAutoOrient.disabled = true;
      btnAutoOrient.innerHTML = `<span class="spinner"></span> Optimizando...`;

      const formData = new FormData();
      formData.append("file", currentFile);
      formData.append("material", materialSelect.value);
      formData.append("goal", goalSelect.value);
      formData.append("extruder", extruderSelect.value);
      formData.append("printer", printerSelect ? printerSelect.value : "ender3");
      formData.append("definition", definitionSelect.value);

      try {
        const response = await fetch("/api/auto-orient", {
          method: "POST",
          body: formData
        });

        if (!response.ok) {
          const err = await response.json();
          throw new Error(err.detail || "Error en auto-orientación");
        }

        const data = await response.json();
        currentRotation = { x: data.rot_x, y: data.rot_y, z: data.rot_z };
        autoOrientNotice = data.description;

        if (rawArrayBuffer) {
          renderSTLInScene(rawArrayBuffer, currentRotation.x, currentRotation.y, currentRotation.z);
        }

        currentAnalysis = data;
        renderDashboard(data);
        setDownloadButtonsEnabled(true);
      } catch (err) {
        alert("Error al auto-orientar: " + err.message);
      } finally {
        btnAutoOrient.disabled = false;
        btnAutoOrient.innerHTML = `
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
          Auto-Orientar
        `;
      }
    });
  }

  // Download Reoriented STL Button
  if (btnDownloadStl) {
    btnDownloadStl.addEventListener("click", async () => {
      if (!currentFile) return;

      btnDownloadStl.disabled = true;
      btnDownloadStl.innerHTML = `Descargando...`;

      try {
        const isK1 = printerSelect && printerSelect.value === "k1";
        const machineTag = isK1 ? "K1" : "Ender3";

        const formData = new FormData();
        formData.append("file", currentFile);
        formData.append("rot_x", currentRotation.x);
        formData.append("rot_y", currentRotation.y);
        formData.append("rot_z", currentRotation.z);
        formData.append("printer", printerSelect ? printerSelect.value : "ender3");

        const response = await fetch("/api/download-stl", {
          method: "POST",
          body: formData
        });

        if (!response.ok) throw new Error("Error al descargar STL reorientado");

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        const baseName = currentFile.name.replace(/\.[^/.]+$/, "");
        a.download = `${baseName}_Orientado_${machineTag}.stl`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
      } catch (err) {
        alert("Error al descargar STL: " + err.message);
      } finally {
        btnDownloadStl.disabled = false;
        btnDownloadStl.innerHTML = `
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
          Exportar STL
        `;
      }
    });
  }

  // Re-calculate button & Select changes
  btnRecalculate.addEventListener("click", triggerAnalysis);
  materialSelect.addEventListener("change", () => { if (currentFile) triggerAnalysis(); });
  goalSelect.addEventListener("change", () => { if (currentFile) triggerAnalysis(); });
  extruderSelect.addEventListener("change", () => { if (currentFile) triggerAnalysis(); });
  if (curaVersionSelect) curaVersionSelect.addEventListener("change", () => { if (currentFile) triggerAnalysis(); });
  definitionSelect.addEventListener("change", () => { if (currentFile) triggerAnalysis(); });

  async function triggerAnalysis() {
    if (!currentFile) return;

    btnRecalculate.disabled = true;
    btnRecalculate.innerHTML = `<span class="spinner"></span> Analizando geometría...`;

    const formData = new FormData();
    formData.append("file", currentFile);
    formData.append("material", materialSelect.value);
    formData.append("goal", goalSelect.value);
    formData.append("extruder", extruderSelect.value);
    formData.append("printer", printerSelect ? printerSelect.value : "ender3");
    formData.append("definition", definitionSelect.value);
    formData.append("cura_version", curaVersionSelect ? curaVersionSelect.value : "5.0");
    formData.append("rot_x", currentRotation.x);
    formData.append("rot_y", currentRotation.y);
    formData.append("rot_z", currentRotation.z);

    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        body: formData
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Error en el análisis");
      }

      const data = await response.json();
      currentAnalysis = data;
      renderDashboard(data);
      setDownloadButtonsEnabled(true);
    } catch (err) {
      alert("Error: " + err.message);
    } finally {
      btnRecalculate.disabled = false;
      btnRecalculate.innerHTML = `
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
        Calcular Parámetros y Generar Perfil
      `;
    }
  }

  // Render Dashboard & Parameters
  function renderDashboard(data) {
    const geo = data.geometry;
    const recs = data.recommendations;
    const mat = data.settings.material;

    // 1. Dimensions
    const isK1 = (data.settings && data.settings.printer === "k1") || (printerSelect && printerSelect.value === "k1");
    const printerName = isK1 ? "Creality K1" : "Ender 3";

    metricDim.textContent = `${geo.dimensions.x} × ${geo.dimensions.y} × ${geo.dimensions.z} mm`;
    if (geo.fits_ender3) {
      metricFit.innerHTML = `<span style="color: var(--accent-emerald);">✔ Cabe en volumen ${printerName} (220×220×250 mm)</span>`;
    } else if (geo.fits_with_rotation) {
      metricFit.innerHTML = `<span style="color: var(--accent-amber);">⚠ Requiere rotación para caber en ${printerName}</span>`;
    } else {
      metricFit.innerHTML = `<span style="color: var(--accent-rose);">✖ Excede límites (220×220×250 mm)</span>`;
    }

    // 2. Volume & Weight
    metricVol.textContent = `${geo.volume_cm3} cm³`;
    const weight = geo.estimated_weights_g[mat] || "—";
    metricWeight.textContent = `~${weight} g en ${mat}`;

    // 3. Stability & Adhesion
    let riskBadge;
    if (isK1) {
      riskBadge = `<span style="color: var(--accent-emerald);">Estable (CoreXY Z-Drop)</span>`;
    } else {
      riskBadge = geo.stability_risk === "high" 
        ? `<span style="color: var(--accent-rose);">Alto Riesgo (Ender 3 Y-Axis)</span>`
        : geo.stability_risk === "medium"
        ? `<span style="color: var(--accent-amber);">Riesgo Moderado</span>`
        : `<span style="color: var(--accent-emerald);">Estable</span>`;
    }
    
    metricStability.innerHTML = riskBadge;
    metricAdhesion.textContent = `Adherencia: ${recs.summary.adhesion_type.toUpperCase()}`;

    // 4. Overhangs & Support
    const ov = geo.overhangs;
    metricOverhangs.textContent = ov.requires_support ? "Requiere Soporte" : "Sin Soporte";
    metricSupportType.textContent = ov.requires_support 
      ? `Árbol (${ov.recommended_support_angle}° umbral)` 
      : `Voladizos seguros (${ov.overhang_percentage}%)`;

    // 5. Alerts
    alertsContainer.innerHTML = "";

    if (autoOrientNotice) {
      alertsContainer.innerHTML += `
        <div class="alert-banner alert-success">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 14 14"></polyline></svg>
          <div><strong>Orientación de Impresión:</strong> ${autoOrientNotice}</div>
        </div>
      `;
    }

    if (!geo.fits_ender3) {
      alertsContainer.innerHTML += `
        <div class="alert-banner alert-danger">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
          <div><strong>Aviso de Tamaño:</strong> La pieza mide ${geo.dimensions.x}×${geo.dimensions.y}×${geo.dimensions.z} mm y sobrepasa el volumen de impresión de 220×220×250 mm. Deberás escalarla o rotarla.</div>
        </div>
      `;
    }

    if (geo.stability_risk === "high") {
      if (isK1) {
        alertsContainer.innerHTML += `
          <div class="alert-banner alert-warning">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
            <div><strong>Estabilidad CoreXY (Creality K1):</strong> Pieza esbelta (relación de aspecto ${geo.aspect_ratio}). La cama sólo desciende en Z suavemente; no hay vibración por inercia en Y, por lo que las piezas altas tienen gran estabilidad natural sobre la plancha PEI flexible.</div>
          </div>
        `;
      } else {
        alertsContainer.innerHTML += `
          <div class="alert-banner alert-warning">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
            <div><strong>Aviso de Mecánica (Bed Slinger):</strong> La pieza es muy esbelta (relación de aspecto ${geo.aspect_ratio}). El movimiento brusco del eje Y de la Ender 3 puede despegarla. Se ha configurado automáticamente un <strong>Brim de 8 mm</strong>. Prueba pulsar <strong>Auto-Orientar</strong> para buscar una cara con mejor base.</div>
          </div>
        `;
      }
    }

    if (mat === "ABS") {
      if (isK1) {
        alertsContainer.innerHTML += `
          <div class="alert-banner alert-success">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 14 14"></polyline></svg>
            <div><strong>Compatibilidad ABS (Creality K1):</strong> La K1 cuenta con cabina cerrada de serie y cama hasta 100°C. Óptima retención térmica para imprimir ABS sin warping ni delaminación.</div>
          </div>
        `;
      } else {
        alertsContainer.innerHTML += `
          <div class="alert-banner alert-warning">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
            <div><strong>Aviso de Material (ABS en Ender 3):</strong> La Ender 3 no tiene cerramiento de fábrica. Imprimir ABS sin caja puede causar delaminación térmica. Usa ventilador al 0% y cerramiento si es posible.</div>
          </div>
        `;
      }
    }

    // 6. Accordion with Sections
    settingsAccordion.innerHTML = "";
    Object.entries(recs.sections).forEach(([sectionTitle, params], index) => {
      const isOpen = index === 0 ? "open" : "";
      let rowsHtml = "";
      Object.entries(params).forEach(([key, info]) => {
        const valFormatted = typeof info.value === "boolean" ? (info.value ? "Activado" : "Desactivado") : info.value;
        const unitFormatted = info.unit ? ` ${info.unit}` : "";
        rowsHtml += `
          <tr>
            <td class="param-key">${key}</td>
            <td class="param-val">${valFormatted}${unitFormatted}</td>
            <td class="param-desc">${info.desc}</td>
          </tr>
        `;
      });

      const groupHtml = `
        <div class="accordion-group ${isOpen}">
          <button class="accordion-header" type="button">
            <div class="accordion-header-left">
              <span>${sectionTitle}</span>
            </div>
            <svg class="accordion-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
          </button>
          <div class="accordion-body">
            <table class="params-table">
              <tbody>${rowsHtml}</tbody>
            </table>
          </div>
        </div>
      `;
      settingsAccordion.insertAdjacentHTML("beforeend", groupHtml);
    });

    // Accordion Toggle Handlers
    document.querySelectorAll(".accordion-header").forEach((header) => {
      header.addEventListener("click", () => {
        const group = header.parentElement;
        group.classList.toggle("open");
      });
    });
  }

  // Download .curaprofile handler
  btnDownloadProfile.addEventListener("click", async () => {
    if (!currentAnalysis) return;

    const geo = currentAnalysis.geometry;
    const settings = currentAnalysis.settings;
    const isK1 = (settings.printer === "k1" || (printerSelect && printerSelect.value === "k1"));
    const prefix = isK1 ? "Creality_K1" : "Ender3";

    btnDownloadProfile.disabled = true;
    const originalText = btnDownloadProfile.innerHTML;
    btnDownloadProfile.innerHTML = `<span class="spinner"></span> Descargando...`;

    try {
      const formData = new FormData();
      formData.append("material", settings.material);
      formData.append("goal", settings.goal);
      formData.append("extruder", settings.extruder);
      formData.append("printer", settings.printer || (printerSelect ? printerSelect.value : "ender3"));
      formData.append("definition", definitionSelect ? definitionSelect.value : settings.definition);
      formData.append("cura_version", curaVersionSelect ? curaVersionSelect.value : "5.0");
      formData.append("aspect_ratio", geo.aspect_ratio);
      formData.append("base_contact_area", geo.base_contact_area_mm2);
      formData.append("stability_risk", geo.stability_risk);
      formData.append("requires_support", geo.overhangs.requires_support);
      formData.append("recommended_support_angle", geo.overhangs.recommended_support_angle);
      formData.append("profile_name", `${prefix}_${settings.material}_${settings.goal}`);

      const response = await fetch("/api/download-profile", {
        method: "POST",
        body: formData
      });

      if (!response.ok) throw new Error("Error al generar el archivo del perfil");

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const fileName = `${prefix}_${settings.material}_${settings.goal.charAt(0).toUpperCase() + settings.goal.slice(1)}.curaprofile`;
      a.download = fileName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);

      // Show user confirmation banner
      if (alertsContainer) {
        alertsContainer.insertAdjacentHTML("afterbegin", `
          <div class="alert-banner alert-success" style="animation: fadeIn 0.3s ease;">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>
            <div><strong>¡Perfil guardado!</strong> Se descargó como <code>${fileName}</code>. Listo para importar en Ultimaker Cura.</div>
          </div>
        `);
      }
    } catch (err) {
      alert("Error: " + err.message);
    } finally {
      btnDownloadProfile.disabled = false;
      btnDownloadProfile.innerHTML = originalText;
    }
  });

  // Download Creality Cloud / Print .json handler
  if (btnDownloadCreality) {
    btnDownloadCreality.addEventListener("click", async () => {
      if (!currentAnalysis) return;

      const geo = currentAnalysis.geometry;
      const settings = currentAnalysis.settings;
      const isK1 = (settings.printer === "k1" || (printerSelect && printerSelect.value === "k1"));
      const prefix = isK1 ? "Creality_K1" : "Ender3";

      btnDownloadCreality.disabled = true;
      const originalText = btnDownloadCreality.innerHTML;
      btnDownloadCreality.innerHTML = `<span class="spinner"></span> Descargando...`;

      try {
        const formData = new FormData();
        formData.append("material", settings.material);
        formData.append("goal", settings.goal);
        formData.append("extruder", settings.extruder);
        formData.append("printer", settings.printer || (printerSelect ? printerSelect.value : "ender3"));
        formData.append("aspect_ratio", geo.aspect_ratio);
        formData.append("base_contact_area", geo.base_contact_area_mm2);
        formData.append("stability_risk", geo.stability_risk);
        formData.append("requires_support", geo.overhangs.requires_support);
        formData.append("recommended_support_angle", geo.overhangs.recommended_support_angle);

        const response = await fetch("/api/download-creality-profile", {
          method: "POST",
          body: formData
        });

        if (!response.ok) throw new Error("Error al generar perfil para Creality Cloud");

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        const fileName = `${prefix}_${settings.material}_${settings.goal.charAt(0).toUpperCase() + settings.goal.slice(1)}_CrealityPrint.json`;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);

        if (alertsContainer) {
          alertsContainer.insertAdjacentHTML("afterbegin", `
            <div class="alert-banner alert-success" style="animation: fadeIn 0.3s ease;">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>
              <div><strong>¡Perfil Creality Cloud / Print guardado!</strong> Se descargó como <code>${fileName}</code>. Listo para importar en Creality Cloud o Creality Print.</div>
            </div>
          `);
        }
      } catch (err) {
        alert("Error: " + err.message);
      } finally {
        btnDownloadCreality.disabled = false;
        btnDownloadCreality.innerHTML = originalText;
      }
    });
  }

  // Copy parameters for Creality Cloud Web handler
  if (btnCopyCloud) {
    btnCopyCloud.addEventListener("click", () => {
      if (!currentAnalysis) return;
      const recs = currentAnalysis.recommendations;
      const summary = recs.summary;
      const sec = recs.sections;

      let text = `=== PARÁMETROS CREALITY CLOUD / PRINT ===\n`;
      text += `Impresora: ${summary.printer}\n`;
      text += `Material: ${summary.material}\n`;
      text += `Objetivo: ${summary.profile_goal}\n\n`;

      Object.entries(sec).forEach(([section, items]) => {
        text += `[${section}]\n`;
        Object.entries(items).forEach(([k, item]) => {
          text += `• ${k}: ${item.value} ${item.unit || ""} (${item.desc})\n`;
        });
        text += `\n`;
      });

      navigator.clipboard.writeText(text).then(() => {
        const orig = btnCopyCloud.innerHTML;
        btnCopyCloud.innerHTML = `✔ Copiado!`;
        setTimeout(() => { btnCopyCloud.innerHTML = orig; }, 2000);

        if (alertsContainer) {
          alertsContainer.insertAdjacentHTML("afterbegin", `
            <div class="alert-banner alert-success" style="animation: fadeIn 0.3s ease;">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>
              <div><strong>¡Parámetros copiados al portapapeles!</strong> Puedes pegarlos directamente o consultarlos mientras configuras tu corte en Creality Cloud.</div>
            </div>
          `);
        }
      });
    });
  }

  // Guide Tabs Handlers
  document.querySelectorAll(".guide-tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-tab");
      document.querySelectorAll(".guide-tab-btn").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".guide-pane").forEach(p => p.classList.remove("active"));

      btn.classList.add("active");
      const pane = document.getElementById(targetId);
      if (pane) pane.classList.add("active");
    });
  });

  // Initialize Three.js on load
  initThree();
});
