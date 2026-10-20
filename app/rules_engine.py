from typing import Dict, Any

def generate_cura_recommendations(
    geometry: Dict[str, Any],
    material: str = "PLA",
    quality_goal: str = "balanced",
    extruder_type: str = "bowden",
    nozzle_size: float = 0.4,
    printer: str = "ender3"
) -> Dict[str, Any]:
    """
    Generates tailored Ultimaker Cura slicing recommendations calibrated
    for Creality Ender 3 (Cartesian Bed-Slinger) or Creality K1 / K1 Max (CoreXY High Speed Direct Drive).
    """
    mat = material.upper()
    goal = quality_goal.lower()
    printer_type = printer.lower().strip()
    is_k1 = printer_type in ("k1", "creality_k1", "creality-k1", "k1_max", "k1c")

    # If K1 is selected, it's strictly Direct Drive
    if is_k1:
        extruder_type = "direct"
        printer_display_name = "Creality K1 / K1 Max (CoreXY Direct 0.4mm)"
    else:
        printer_display_name = f"Creality Ender 3 ({extruder_type.capitalize()} 0.4mm)"

    # 1. Quality & Layer Height
    if goal == "detail":
        layer_height = 0.12
        initial_layer_height = 0.16 if is_k1 else 0.20
    elif goal == "speed":
        layer_height = 0.25 if is_k1 else 0.28
        initial_layer_height = 0.25 if is_k1 else 0.28
    elif goal == "strength":
        layer_height = 0.20
        initial_layer_height = 0.20
    else:  # balanced
        layer_height = 0.20
        initial_layer_height = 0.20

    # Line widths (optimised for standard 0.4mm nozzle)
    line_width = 0.40
    wall_line_width_0 = 0.38  # outer wall slightly narrower for finer surface finish
    wall_line_width_x = 0.42  # inner wall slightly wider for structural bond

    # 2. Walls / Paredes
    if goal == "strength":
        wall_line_count = 5 if is_k1 else 4
        top_bottom_layers = 5
    elif goal == "detail":
        wall_line_count = 3
        top_bottom_layers = 4
    elif goal == "speed":
        wall_line_count = 2
        top_bottom_layers = 3
    else:  # balanced
        wall_line_count = 3
        top_bottom_layers = 4

    wall_thickness = round(wall_line_count * line_width, 2)

    # 3. Infill / Relleno
    if goal == "strength":
        infill_density = 40
        infill_pattern = "gyroid"
        infill_explanation = "Giroide al 40%: resistencia isotrópica uniforme en todas las direcciones sin puntos débiles."
    elif goal == "detail":
        infill_density = 15
        infill_pattern = "lightning" if not is_k1 else "gyroid"
        infill_explanation = "Giroide o Relámpago al 15%: ahorra material y tiempo soportando techos sin vibración."
    elif goal == "speed":
        infill_density = 12
        infill_pattern = "grid" if not is_k1 else "cross"
        infill_explanation = "Patrón rápido al 12%: minimiza el tiempo de impresión para prototipado rápido."
    else:  # balanced
        infill_density = 20
        infill_pattern = "gyroid"
        infill_explanation = f"Giroide al 20%: excelente equilibrio entre peso, resistencia y velocidad en {('Creality K1' if is_k1 else 'Ender 3')}."

    # 4. Speeds & Accelerations (Calibrated per machine kinematics)
    if is_k1:
        # High Speed CoreXY motion system (20,000 mm/s² capability)
        if goal == "speed":
            speed_print = 300.0
            wall_speed = 200.0
            speed_wall_0 = 180.0
            speed_wall_x = 280.0
            speed_infill = 300.0
            speed_topbottom = 150.0
            speed_travel = 500.0
            speed_layer_0 = 50.0
        elif goal == "detail":
            speed_print = 120.0
            wall_speed = 80.0
            speed_wall_0 = 70.0
            speed_wall_x = 100.0
            speed_infill = 140.0
            speed_topbottom = 70.0
            speed_travel = 350.0
            speed_layer_0 = 35.0
        elif goal == "strength":
            speed_print = 180.0
            wall_speed = 120.0
            speed_wall_0 = 100.0
            speed_wall_x = 160.0
            speed_infill = 200.0
            speed_topbottom = 90.0
            speed_travel = 400.0
            speed_layer_0 = 40.0
        else:  # balanced
            speed_print = 250.0
            wall_speed = 150.0
            speed_wall_0 = 120.0
            speed_wall_x = 220.0
            speed_infill = 250.0
            speed_topbottom = 120.0
            speed_travel = 400.0
            speed_layer_0 = 45.0
    else:
        # Ender 3 Cartesian Bed-slinger motion system
        if goal == "speed":
            speed_print = 60.0
            wall_speed = 30.0
        elif goal == "detail":
            speed_print = 40.0
            wall_speed = 20.0
        elif goal == "strength":
            speed_print = 45.0
            wall_speed = 25.0
        else:  # balanced
            speed_print = 50.0
            wall_speed = 25.0

        speed_wall_0 = wall_speed
        speed_wall_x = min(speed_print, wall_speed * 1.5)
        speed_infill = speed_print
        speed_topbottom = wall_speed
        speed_travel = 120.0
        speed_layer_0 = 20.0

    # 5. Material & Temperatures & Retraction
    if is_k1:
        # Creality K1: High-flow ceramic hotend + Direct Drive + Dual Cooling Fans + Enclosed Chamber
        retraction_dist = 0.6
        retraction_speed = 40.0

        if mat == "PETG":
            print_temp = 250
            print_temp_layer_0 = 255
            bed_temp = 75
            bed_temp_layer_0 = 80
            fan_speed = 45
            fan_layer_0 = 0
            z_hop = True
            speed_print = min(speed_print, 180.0)
            temp_explanation = "PETG en K1: 250°C para alto caudal volumétrico y ventilación moderada (45%) para excelente adhesión de capas."
        elif mat == "ABS":
            print_temp = 250
            print_temp_layer_0 = 255
            bed_temp = 100
            bed_temp_layer_0 = 100
            fan_speed = 15
            fan_layer_0 = 0
            z_hop = False
            speed_print = min(speed_print, 250.0)
            temp_explanation = "ABS en K1: se beneficia de la cabina cerrada de fábrica. Cama a 100°C y ventilador suave al 15% para cero warping."
        elif mat == "TPU":
            print_temp = 230
            print_temp_layer_0 = 235
            bed_temp = 50
            bed_temp_layer_0 = 55
            fan_speed = 60
            fan_layer_0 = 0
            retraction_dist = 0.4
            retraction_speed = 25.0
            speed_print = 50.0
            wall_speed = 35.0
            speed_wall_0 = 30.0
            speed_wall_x = 45.0
            speed_infill = 50.0
            speed_travel = 250.0
            z_hop = False
            temp_explanation = "TPU en K1: el extrusor Direct Drive de corto recorrido permite imprimir a 50 mm/s sin dobleces ni atascos."
        elif mat == "PLA+":
            print_temp = 225
            print_temp_layer_0 = 230
            bed_temp = 55
            bed_temp_layer_0 = 60
            fan_speed = 100
            fan_layer_0 = 0
            z_hop = False
            temp_explanation = "PLA+ en K1: 225°C garantiza fusión homogénea a velocidades de hasta 300 mm/s."
        else:  # PLA Estándar
            print_temp = 220
            print_temp_layer_0 = 225
            bed_temp = 55
            bed_temp_layer_0 = 60
            fan_speed = 100
            fan_layer_0 = 0
            z_hop = False
            temp_explanation = "PLA a 220°C en K1: temperatura óptima para fundir rápidamente con el hotend cerámico de 32 mm³/s a 250 mm/s."
    else:
        # Creality Ender 3: Standard hotend + Bowden (or Direct mod) + Open frame
        if mat == "PETG":
            print_temp = 235
            print_temp_layer_0 = 240
            bed_temp = 75
            bed_temp_layer_0 = 80
            fan_speed = 35
            fan_layer_0 = 0
            retraction_dist = 4.5 if extruder_type == "bowden" else 1.0
            retraction_speed = 40.0
            speed_print = min(speed_print, 40.0)
            z_hop = True
            temp_explanation = "PETG requiere mayor temperatura y menor ventilación (35%) para máxima unión interlaminar en Ender 3."
        elif mat == "ABS":
            print_temp = 235
            print_temp_layer_0 = 240
            bed_temp = 100
            bed_temp_layer_0 = 100
            fan_speed = 0
            fan_layer_0 = 0
            retraction_dist = 5.0 if extruder_type == "bowden" else 0.8
            retraction_speed = 45.0
            z_hop = False
            temp_explanation = "ABS requiere cama a 100°C y ventilador apagado. Se recomienda cerramiento en Ender 3 para evitar warping."
        elif mat == "TPU":
            print_temp = 220
            print_temp_layer_0 = 225
            bed_temp = 50
            bed_temp_layer_0 = 55
            fan_speed = 70
            fan_layer_0 = 0
            retraction_dist = 1.0 if extruder_type == "bowden" else 0.5
            retraction_speed = 20.0
            speed_print = 25.0
            wall_speed = 18.0
            speed_wall_0 = 18.0
            speed_wall_x = 22.0
            speed_infill = 25.0
            z_hop = False
            temp_explanation = "TPU en extrusor Bowden requiere velocidad muy baja (20-25 mm/s) y retracción mínima para evitar atascos."
        elif mat == "PLA+":
            print_temp = 210
            print_temp_layer_0 = 215
            bed_temp = 60
            bed_temp_layer_0 = 65
            fan_speed = 100
            fan_layer_0 = 0
            retraction_dist = 5.5 if extruder_type == "bowden" else 0.8
            retraction_speed = 45.0
            z_hop = False
            temp_explanation = "PLA+ tiene modificadores de impacto que fluyen mejor a 210°C con cama a 60°C en Ender 3."
        else:  # PLA Estándar
            print_temp = 200
            print_temp_layer_0 = 205
            bed_temp = 60
            bed_temp_layer_0 = 65
            fan_speed = 100
            fan_layer_0 = 0
            retraction_dist = 6.0 if extruder_type == "bowden" else 0.8
            retraction_speed = 45.0
            z_hop = False
            temp_explanation = "PLA a 200°C / cama 60°C es el estándar de oro de fiabilidad y cero atascos en Ender 3."

    # 6. Build Plate Adhesion (Kinematic Stability)
    aspect_ratio = geometry.get("aspect_ratio", 1.0)
    contact_area = geometry.get("base_contact_area_mm2", 0.0)
    stability_risk = geometry.get("stability_risk", "low")

    if is_k1:
        # K1 CoreXY: Bed only drops in Z, no Y-oscillation. High natural stability on PEI plate.
        if contact_area < 60.0 or (mat == "ABS" and contact_area < 200.0):
            adhesion_type = "brim"
            brim_width = 5.0
            brim_line_count = 12
            adhesion_explanation = "Brim de 5 mm: Base pequeña de contacto sobre plancha PEI flexible de la K1 para asegurar adhesión térmica."
        else:
            adhesion_type = "skirt"
            brim_width = 0.0
            brim_line_count = 0
            adhesion_explanation = "Skirt (Falda) de 3 líneas: En la Creality K1 (CoreXY) la cama no oscila en Y, eliminando el riesgo de vuelco por inercia en piezas altas."
    else:
        # Ender 3: Bed moves in Y back and forth, tall pieces can detach or wobble
        if stability_risk == "high" or aspect_ratio > 3.0 or contact_area < 80.0:
            adhesion_type = "brim"
            brim_width = 8.0
            brim_line_count = 20
            adhesion_explanation = "Brim (Borde) de 8 mm: Pieza esbelta o base pequeña. Vital en la Ender 3 porque el movimiento oscilante de la cama en Y desestabiliza piezas altas."
        elif stability_risk == "medium" or contact_area < 250.0:
            adhesion_type = "brim"
            brim_width = 5.0
            brim_line_count = 12
            adhesion_explanation = "Brim de 5 mm recomendado para asegurar que ninguna esquina sufra 'warping' o despegue."
        else:
            adhesion_type = "skirt"
            brim_width = 0.0
            brim_line_count = 0
            adhesion_explanation = "Skirt (Falda) de 3 líneas: La pieza tiene una base amplia y sólida. Solo se necesita purgar la boquilla antes de imprimir."

    # 7. Support Strategy (Árbol vs Normal)
    overhangs = geometry.get("overhangs", {})
    support_needed = overhangs.get("requires_support", False)
    
    if support_needed:
        support_structure = "tree"
        support_angle = overhangs.get("recommended_support_angle", 55)
        support_density = 15
        machine_name = "Creality K1" if is_k1 else "Ender 3"
        support_explanation = f"Soporte en Árbol (Tree Support) con ángulo {support_angle}°: consume menos filamento, no marca las caras y se retira fácilmente en la {machine_name}."
    else:
        support_structure = "normal"
        support_angle = 50
        support_density = 0
        support_explanation = "Sin soportes: Los voladizos de la pieza no superan los ángulos críticos imprimibles."

    return {
        "summary": {
            "printer": printer_display_name,
            "material": mat,
            "profile_goal": goal,
            "layer_height_mm": layer_height,
            "infill_density_percent": infill_density,
            "support_enabled": support_needed,
            "adhesion_type": adhesion_type,
            "speed_print_mms": speed_print
        },
        "sections": {
            "Calidad (Quality)": {
                "layer_height": {"value": layer_height, "unit": "mm", "desc": "Altura de capa principal"},
                "layer_height_0": {"value": initial_layer_height, "unit": "mm", "desc": "Altura de la primera capa (mejora adhesión)"},
                "line_width": {"value": line_width, "unit": "mm", "desc": "Ancho de línea de extrusión"},
                "wall_line_width_0": {"value": wall_line_width_0, "unit": "mm", "desc": "Ancho de pared exterior (precisión)"},
                "wall_line_width_x": {"value": wall_line_width_x, "unit": "mm", "desc": "Ancho de pared interior (cohesión)"}
            },
            "Paredes (Walls)": {
                "wall_line_count": {"value": wall_line_count, "unit": "líneas", "desc": f"Espesor de pared total: {wall_thickness} mm"},
                "alternate_extra_wall": {"value": True if goal == "strength" else False, "unit": "", "desc": "Pared adicional alterna para anclaje de relleno"},
                "fill_perimeter_gaps": {"value": "everywhere", "unit": "", "desc": "Rellenar huecos entre paredes finas"}
            },
            "Capas Superiores/Inferiores (Top/Bottom)": {
                "top_layers": {"value": top_bottom_layers, "unit": "capas", "desc": "Capas sólidas superiores (sin pillowing)"},
                "bottom_layers": {"value": top_bottom_layers, "unit": "capas", "desc": "Capas sólidas de base"},
                "top_bottom_pattern": {"value": "lines", "unit": "", "desc": "Patrón de capas superficiales"}
            },
            "Relleno (Infill)": {
                "infill_sparse_density": {"value": infill_density, "unit": "%", "desc": infill_explanation},
                "infill_pattern": {"value": infill_pattern, "unit": "", "desc": f"Patrón de relleno optimizado ({infill_pattern})"},
                "infill_overlap": {"value": 25.0 if not is_k1 else 20.0, "unit": "%", "desc": "Solapamiento relleno-paredes para máxima unión"}
            },
            "Material y Temperatura": {
                "material_print_temperature": {"value": print_temp, "unit": "°C", "desc": temp_explanation},
                "material_print_temperature_layer_0": {"value": print_temp_layer_0, "unit": "°C", "desc": "Temperatura primera capa (+5°C fusión inicial)"},
                "material_bed_temperature": {"value": bed_temp, "unit": "°C", "desc": f"Temperatura de la cama para {mat}"},
                "material_bed_temperature_layer_0": {"value": bed_temp_layer_0, "unit": "°C", "desc": "Temperatura inicial de cama"}
            },
            "Velocidad (Speed)": {
                "speed_print": {"value": speed_print, "unit": "mm/s", "desc": f"Velocidad principal calibrada para {('CoreXY K1' if is_k1 else 'Ender 3')}"},
                "speed_wall_0": {"value": speed_wall_0, "unit": "mm/s", "desc": "Pared externa lenta para acabado estético perfecto"},
                "speed_wall_x": {"value": speed_wall_x, "unit": "mm/s", "desc": "Paredes internas"},
                "speed_infill": {"value": speed_infill, "unit": "mm/s", "desc": "Velocidad de relleno"},
                "speed_topbottom": {"value": speed_topbottom, "unit": "mm/s", "desc": "Velocidad de techos y pisos"},
                "speed_layer_0": {"value": speed_layer_0, "unit": "mm/s", "desc": "Primera capa para evitar desprendimientos"},
                "speed_travel": {"value": speed_travel, "unit": "mm/s", "desc": "Velocidad de desplazamiento sin extruir"}
            },
            "Desplazamiento y Retracción (Travel)": {
                "retraction_enable": {"value": True, "unit": "", "desc": "Retracción activa"},
                "retraction_amount": {"value": retraction_dist, "unit": "mm", "desc": f"Distancia de retracción calibrada ({retraction_dist} mm)"},
                "retraction_speed": {"value": retraction_speed, "unit": "mm/s", "desc": f"Velocidad de retracción ({retraction_speed} mm/s)"},
                "retraction_retract_at_layer_change": {"value": True, "unit": "", "desc": "Retraer al cambiar de capa para evitar granos (zits)"},
                "retraction_hop_enabled": {"value": z_hop, "unit": "", "desc": "Z-Hop (salto en Z)"},
                "retraction_combing": {"value": "noskin", "unit": "", "desc": "Modo Combing 'Not in Outer Surface' para ocultar marcas internas"}
            },
            "Refrigeración (Cooling)": {
                "cool_fan_enabled": {"value": True, "unit": "", "desc": "Ventilador de capa activado"},
                "cool_fan_speed": {"value": fan_speed, "unit": "%", "desc": f"Velocidad del ventilador para {mat}"},
                "cool_fan_speed_0": {"value": fan_layer_0, "unit": "%", "desc": "Ventilador al 0% en la primera capa para máxima adhesión"},
                "cool_fan_full_at_height": {"value": 0.6, "unit": "mm", "desc": "Encendido progresivo hasta capa 3 o 4"}
            },
            "Soportes (Support)": {
                "support_enable": {"value": support_needed, "unit": "", "desc": "Activar soporte según análisis geométrico de voladizos"},
                "support_structure": {"value": support_structure, "unit": "", "desc": support_explanation},
                "support_angle": {"value": support_angle, "unit": "°", "desc": f"Ángulo de voladizo umbral ({support_angle}°)"},
                "support_infill_rate": {"value": support_density, "unit": "%", "desc": "Densidad de soporte"},
                "support_xy_distance": {"value": 0.8, "unit": "mm", "desc": "Distancia XY para evitar que el soporte se fusione con la pieza"},
                "support_z_distance": {"value": 0.2, "unit": "mm", "desc": "Distancia Z entre soporte y modelo (fácil despegue)"}
            },
            "Adherencia a la Cama (Build Plate Adhesion)": {
                "adhesion_type": {"value": adhesion_type, "unit": "", "desc": adhesion_explanation},
                "brim_width": {"value": brim_width, "unit": "mm", "desc": "Ancho del borde exterior de agarre"},
                "skirt_line_count": {"value": 3 if adhesion_type == "skirt" else 0, "unit": "líneas", "desc": "Líneas de purga previa"}
            }
        }
    }
