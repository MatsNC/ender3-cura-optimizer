import json
from typing import Dict, Any

def build_creality_json_profile(
    recommendations: Dict[str, Any],
    profile_name: str = "Creality_K1_PLA_Balanced",
    printer_model: str = "Creality K1",
    material: str = "PLA"
) -> str:
    """
    Generates a standardized JSON slicing profile compatible with Creality Print v4/v5,
    OrcaSlicer, and for import into Creality Cloud (Workbench / Cloud Slicer).
    """
    sections = recommendations.get("sections", {})
    
    qual = sections.get("Calidad (Quality)", {})
    walls = sections.get("Paredes (Walls)", {})
    top_bot = sections.get("Capas Superiores/Inferiores (Top/Bottom)", {})
    infill = sections.get("Relleno (Infill)", {})
    temp = sections.get("Material y Temperatura", {})
    speed = sections.get("Velocidad (Speed)", {})
    travel = sections.get("Desplazamiento y Retracción (Travel)", {})
    cooling = sections.get("Refrigeración (Cooling)", {})
    support = sections.get("Soportes (Support)", {})
    adhesion = sections.get("Adherencia a la Cama (Build Plate Adhesion)", {})

    layer_h = str(qual.get("layer_height", {}).get("value", 0.2))
    initial_layer_h = str(qual.get("layer_height_0", {}).get("value", 0.2))
    wall_cnt = str(walls.get("wall_line_count", {}).get("value", 3))
    infill_pct = f"{infill.get('infill_sparse_density', {}).get('value', 20)}%"
    infill_pat = str(infill.get("infill_pattern", {}).get("value", "gyroid"))
    
    p_speed = str(speed.get("speed_print", {}).get("value", 250.0))
    wall_0_spd = str(speed.get("speed_wall_0", {}).get("value", 120.0))
    wall_x_spd = str(speed.get("speed_wall_x", {}).get("value", 220.0))
    infill_spd = str(speed.get("speed_infill", {}).get("value", 250.0))
    travel_spd = str(speed.get("speed_travel", {}).get("value", 400.0))
    layer_0_spd = str(speed.get("speed_layer_0", {}).get("value", 40.0))
    
    nozzle_t = str(temp.get("material_print_temperature", {}).get("value", 220))
    bed_t = str(temp.get("material_bed_temperature", {}).get("value", 55))
    
    retr_dist = str(travel.get("retraction_amount", {}).get("value", 0.6))
    retr_spd = str(travel.get("retraction_speed", {}).get("value", 40.0))
    
    supp_on = "1" if support.get("support_enable", {}).get("value", False) else "0"
    supp_ang = str(support.get("support_angle", {}).get("value", 55))
    supp_type = "tree(auto)" if support.get("support_structure", {}).get("value") == "tree" else "normal(auto)"
    
    adh_type = adhesion.get("adhesion_type", {}).get("value", "skirt")
    brim_w = str(adhesion.get("brim_width", {}).get("value", 5.0))
    fan_speed = str(cooling.get("cool_fan_speed", {}).get("value", 100))

    data = {
        "version": "1.0.0",
        "name": profile_name,
        "type": "process",
        "from": "user",
        "inherits": "fdm_process_creality_common",
        "printer_model": printer_model,
        "compatible_printers": [printer_model],
        "filament_type": material,
        "layer_height": layer_h,
        "initial_layer_print_height": initial_layer_h,
        "line_width": "0.4",
        "wall_loops": wall_cnt,
        "top_shell_layers": str(top_bot.get("top_layers", {}).get("value", 4)),
        "bottom_shell_layers": str(top_bot.get("bottom_layers", {}).get("value", 4)),
        "sparse_infill_density": infill_pct,
        "sparse_infill_pattern": infill_pat,
        "print_speed": p_speed,
        "outer_wall_speed": wall_0_spd,
        "inner_wall_speed": wall_x_spd,
        "sparse_infill_speed": infill_spd,
        "travel_speed": travel_spd,
        "initial_layer_speed": layer_0_spd,
        "nozzle_temperature": [nozzle_t],
        "nozzle_temperature_initial_layer": [str(int(float(nozzle_t)) + 5)],
        "hot_plate_temp": [bed_t],
        "hot_plate_temp_initial_layer": [str(int(float(bed_t)) + 5)],
        "retraction_length": [retr_dist],
        "retraction_speed": [retr_spd],
        "enable_support": supp_on,
        "support_type": supp_type,
        "support_threshold_angle": supp_ang,
        "brim_type": "auto_brim" if adh_type == "brim" else "no_brim",
        "brim_width": brim_w if adh_type == "brim" else "0",
        "fan_speed": fan_speed,
        "app_generator": "Ender 3 & K1 Cura & Creality Cloud Profile Optimizer"
    }
    
    return json.dumps(data, indent=2, ensure_ascii=False)
