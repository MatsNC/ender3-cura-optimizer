import io
import re
import zipfile
from typing import Dict, Any

# Cura setting_version mapping across releases
CURA_SETTING_VERSIONS = {
    "5.0": 20,
    "5.1": 20,
    "5.2": 21,
    "5.3": 21,
    "5.4": 22,
    "5.5": 22,
    "5.6": 23,
    "5.7": 23,
    "5.8": 25,
    "4.x": 19,
}

# Settings that belong strictly to global machine container
GLOBAL_KEYS = {
    "adhesion_type",
    "brim_width",
    "skirt_line_count",
    "layer_height",
    "layer_height_0",
    "material_bed_temperature",
    "material_bed_temperature_layer_0",
    "support_enable",
    "support_structure",
    "support_angle",
}

def sanitize_name(name: str) -> str:
    return re.sub(r'[^a-zA-Z0-9_\-]', '_', name)

def build_curaprofile(
    recommendations: Dict[str, Any],
    profile_name: str = "Ender3_Optimizado",
    definition: str = "creality_base",
    cura_version: str = "5.0",
    setting_version: int = None
) -> bytes:
    """
    Creates a valid .curaprofile ZIP package strictly calibrated for target Ultimaker Cura version.
    
    Contains:
    - <profile_id>.inst.cfg (global quality changes container)
    - <profile_id>_extruder_0.inst.cfg (extruder 0 quality changes container)
    """
    if setting_version is None:
        setting_version = CURA_SETTING_VERSIONS.get(cura_version, 20)

    profile_id = sanitize_name(profile_name).lower()
    
    # Extract and classify parameters into Global vs Extruder
    global_values = {}
    extruder_values = {}

    for section_name, section_dict in recommendations.get("sections", {}).items():
        for key, item in section_dict.items():
            val = item.get("value")
            
            # Normalize enum and boolean representations for Cura parser
            if key == "support_structure" and val in ("none", "None", ""):
                val = "normal"
            elif isinstance(val, bool):
                val_str = "True" if val else "False"
            else:
                val_str = str(val)
                
            if key in GLOBAL_KEYS:
                global_values[key] = val_str
            else:
                extruder_values[key] = val_str

    # Format global inst.cfg
    global_cfg_lines = [
        "[general]",
        "version = 4",
        f"name = {profile_name}",
        f"definition = {definition}",
        "",
        "[metadata]",
        f"setting_version = {setting_version}",
        "type = quality_changes",
        "quality_type = standard",
        "global_quality = True",
        "",
        "[values]"
    ]
    for k, v in sorted(global_values.items()):
        global_cfg_lines.append(f"{k} = {v}")
    global_cfg_content = "\n".join(global_cfg_lines) + "\n"

    # Format extruder inst.cfg
    extruder_cfg_lines = [
        "[general]",
        "version = 4",
        f"name = {profile_name}",
        f"definition = {definition}",
        "",
        "[metadata]",
        f"setting_version = {setting_version}",
        "type = quality_changes",
        "quality_type = standard",
        "position = 0",
        "intent_category = default",
        "",
        "[values]"
    ]
    for k, v in sorted(extruder_values.items()):
        extruder_cfg_lines.append(f"{k} = {v}")
    extruder_cfg_content = "\n".join(extruder_cfg_lines) + "\n"

    # Create ZIP archive in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr(f"{profile_id}.inst.cfg", global_cfg_content)
        zip_file.writestr(f"{profile_id}_extruder_0.inst.cfg", extruder_cfg_content)

    return zip_buffer.getvalue()
