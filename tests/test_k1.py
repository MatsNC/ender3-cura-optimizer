import os
import sys
import zipfile
import io

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.rules_engine import generate_cura_recommendations
from app.curaprofile_gen import build_curaprofile

def test_k1_rules():
    print("Testing Creality K1 Rules Engine...")
    geometry = {
        "aspect_ratio": 4.5,
        "base_contact_area_mm2": 300.0,
        "stability_risk": "high",
        "overhangs": {
            "requires_support": True,
            "recommended_support_angle": 55
        }
    }

    # 1. Balanced PLA profile
    recs = generate_cura_recommendations(
        geometry=geometry,
        material="PLA",
        quality_goal="balanced",
        printer="k1"
    )

    summary = recs["summary"]
    assert "K1" in summary["printer"], f"Expected K1 in printer display name, got {summary['printer']}"
    assert summary["speed_print_mms"] == 250.0, f"Expected 250 mm/s, got {summary['speed_print_mms']}"
    
    sections = recs["sections"]
    retraction_val = sections["Desplazamiento y Retracción (Travel)"]["retraction_amount"]["value"]
    assert retraction_val == 0.6, f"Expected 0.6 mm retraction for K1 direct drive, got {retraction_val}"

    temp_val = sections["Material y Temperatura"]["material_print_temperature"]["value"]
    assert temp_val == 220, f"Expected 220°C for high speed PLA on K1, got {temp_val}"

    # Stability: K1 has CoreXY Z-drop bed, so aspect ratio > 3 doesn't cause Y-oscillation brim
    adhesion = sections["Adherencia a la Cama (Build Plate Adhesion)"]["adhesion_type"]["value"]
    assert adhesion == "skirt", f"Expected skirt on K1 with 300mm2 base, got {adhesion}"

    # 2. Speed profile
    recs_speed = generate_cura_recommendations(
        geometry=geometry,
        material="PLA",
        quality_goal="speed",
        printer="k1"
    )
    assert recs_speed["summary"]["speed_print_mms"] == 300.0, "Expected 300 mm/s on K1 speed profile"

    # 3. .curaprofile ZIP build
    profile_bytes = build_curaprofile(
        recommendations=recs,
        profile_name="Creality_K1_PLA_Balanced",
        definition="creality_k1",
        cura_version="5.0"
    )
    assert len(profile_bytes) > 0, "Profile zip must not be empty"

    with zipfile.ZipFile(io.BytesIO(profile_bytes), "r") as z:
        names = z.namelist()
        assert "creality_k1_pla_balanced.inst.cfg" in names
        assert "creality_k1_pla_balanced_extruder_0.inst.cfg" in names
        global_cfg = z.read("creality_k1_pla_balanced.inst.cfg").decode("utf-8")
        assert "definition = creality_k1" in global_cfg

    # 4. Creality Cloud JSON profile build
    from app.creality_profile_gen import build_creality_json_profile
    import json
    json_str = build_creality_json_profile(
        recommendations=recs,
        profile_name="Creality_K1_PLA_Balanced_CrealityPrint",
        printer_model="Creality K1",
        material="PLA"
    )
    parsed = json.loads(json_str)
    assert parsed["printer_model"] == "Creality K1"
    assert parsed["print_speed"] == "250.0"
    assert parsed["retraction_length"] == ["0.6"]
    assert parsed["nozzle_temperature"] == ["220"]
    print("[OK] Creality Cloud / Print JSON Profile Generation PASSED")

    print("[OK] Creality K1 Rules and Profile Generation PASSED")

if __name__ == "__main__":
    test_k1_rules()
    print("ALL K1 TESTS PASSED SUCCESSFULLY!")
