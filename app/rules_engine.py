from typing import Dict, Any

def generate_cura_recommendations(
    geometry: Dict[str, Any],
    material: str = "PLA",
    quality_goal: str = "balanced",
    extruder_type: str = "bowden",
    nozzle_size: float = 0.4
) -> Dict[str, Any]:
    """
    Generates tailored Ultimaker Cura slicing recommendations specifically calibrated
    for a Creality Ender 3 (standard Bowden tube, 0.4mm nozzle).
    """
    mat = material.upper()
    goal = quality_goal.lower()

    # 1. Quality / Altura de capa
    if goal == "detail":
        layer_height = 0.12
        initial_layer_height = 0.20
        speed_print = 40.0
        wall_speed = 20.0
    elif goal == "speed":
        layer_height = 0.28
        initial_layer_height = 0.28
        speed_print = 60.0
        wall_speed = 30.0
    elif goal == "strength":
        layer_height = 0.20
        initial_layer_height = 0.20
        speed_print = 45.0
        wall_speed = 25.0
    else:  # balanced
        layer_height = 0.20
        initial_layer_height = 0.20
        speed_print = 50.0
        wall_speed = 25.0

    # Line widths (optimised for standard 0.4mm nozzle)
    line_width = 0.40
    wall_line_width_0 = 0.38  # outer wall slightly narrower for finer surface finish
    wall_line_width_x = 0.42  # inner wall slightly wider for structural bond

    # 2. Walls / Paredes
    if goal == "strength":
        wall_line_count = 4
        top_bottom_layers = 5
    elif goal == "detail":
        wall_line_count = 3
        top_bottom_layers = 4
    elif goal == "speed":
        wall_line_count = 2
        top_bottom_layers = 3
    else:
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
        infill_pattern = "lightning"
        infill_explanation = "Relámpago (Lightning) o Giroide al 15%: ahorra material y tiempo soportando solo techos."
    elif goal == "speed":
        infill_density = 12
        infill_pattern = "grid"
        infill_explanation = "Rejilla (Grid) al 12%: el patrón más rápido de imprimir para prototipos rápidos."
    else:
        infill_density = 20
        infill_pattern = "gyroid"
        infill_explanation = "Giroide al 20%: excelente equilibrio entre peso, resistencia y velocidad en Ender 3."

    # 4. Material & Temperatures (Ender 3 standard hotend + textured glass/magnetic bed)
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
        temp_explanation = "PETG requiere mayor temperatura y menor ventilación (35%) para máxima unión interlaminar."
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
        temp_explanation = "PLA+ tiene modificadores de impacto que fluyen mejor a 210°C con cama a 60°C."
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

    # 5. Build Plate Adhesion (Falda vs Borde vs Balsa)
    aspect_ratio = geometry.get("aspect_ratio", 1.0)
    contact_area = geometry.get("base_contact_area_mm2", 0.0)
    stability_risk = geometry.get("stability_risk", "low")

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

    # 6. Support Strategy (Árbol vs Normal)
    overhangs = geometry.get("overhangs", {})
    support_needed = overhangs.get("requires_support", False)
    
    if support_needed:
        support_structure = "tree"
        support_angle = overhangs.get("recommended_support_angle", 55)
        support_pattern = "gyroid"
        support_density = 15
        support_explanation = f"Soporte en Árbol (Tree Support) con ángulo {support_angle}°: consume menos filamento, no marca las caras y se retira fácilmente en la Ender 3."
    else:
        support_structure = "normal"
        support_angle = 50
        support_pattern = "zigzag"
        support_density = 0
        support_explanation = "Sin soportes: Los voladizos de la pieza no superan los ángulos críticos imprimibles."

    # 7. Speed and Accelerations (tuned for Ender 3 V-slot motion)
    speed_infill = speed_print
    speed_wall_0 = wall_speed
    speed_wall_x = min(speed_print, wall_speed * 1.5)
    speed_topbottom = wall_speed
    speed_travel = 120.0
    speed_layer_0 = 20.0

    return {
        "summary": {
            "printer": "Creality Ender 3 (Bowden 0.4mm)",
            "material": mat,
            "profile_goal": goal,
            "layer_height_mm": layer_height,
            "infill_density_percent": infill_density,
            "support_enabled": support_needed,
            "adhesion_type": adhesion_type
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
                "infill_overlap": {"value": 25.0, "unit": "%", "desc": "Solapamiento relleno-paredes para máxima unión"}
            },
            "Material y Temperatura": {
                "material_print_temperature": {"value": print_temp, "unit": "°C", "desc": f"Temperatura de boquilla para {mat}"},
                "material_print_temperature_layer_0": {"value": print_temp_layer_0, "unit": "°C", "desc": "Temperatura primera capa (+5°C fusión inicial)"},
                "material_bed_temperature": {"value": bed_temp, "unit": "°C", "desc": f"Temperatura de la cama para {mat}"},
                "material_bed_temperature_layer_0": {"value": bed_temp_layer_0, "unit": "°C", "desc": "Temperatura inicial de cama"}
            },
            "Velocidad (Speed)": {
                "speed_print": {"value": speed_print, "unit": "mm/s", "desc": "Velocidad media de impresión"},
                "speed_wall_0": {"value": speed_wall_0, "unit": "mm/s", "desc": "Pared externa lenta para acabado estético perfecto"},
                "speed_wall_x": {"value": speed_wall_x, "unit": "mm/s", "desc": "Paredes internas"},
                "speed_infill": {"value": speed_infill, "unit": "mm/s", "desc": "Velocidad de relleno"},
                "speed_layer_0": {"value": speed_layer_0, "unit": "mm/s", "desc": "Primera capa muy lenta para evitar desprendimientos"},
                "speed_travel": {"value": speed_travel, "unit": "mm/s", "desc": "Velocidad de desplazamiento sin extruir"}
            },
            "Desplazamiento y Retracción (Travel)": {
                "retraction_enable": {"value": True, "unit": "", "desc": "Retracción activa"},
                "retraction_amount": {"value": retraction_dist, "unit": "mm", "desc": f"Distancia de retracción calibrada para tubo Bowden Ender 3 ({retraction_dist} mm)"},
                "retraction_speed": {"value": retraction_speed, "unit": "mm/s", "desc": "Velocidad de retracción de motor paso a paso"},
                "retraction_retract_at_layer_change": {"value": True, "unit": "", "desc": "Retraer al cambiar de capa para evitar granos (*zits*)"},
                "retraction_hop_enabled": {"value": z_hop, "unit": "", "desc": "Z-Hop (salto en Z). En Bowden con PLA se desactiva para evitar hilos"},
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
