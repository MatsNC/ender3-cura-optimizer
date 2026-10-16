import os
import sys
import zipfile
import io

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.stl_analyzer import analyze_stl_geometry
from app.rules_engine import generate_cura_recommendations
from app.curaprofile_gen import build_curaprofile

SAMPLE_ASCII_STL = b"""solid test_cube
  facet normal 0 0 -1
    outer loop
      vertex 0 0 0
      vertex 20 0 0
      vertex 20 20 0
    endloop
  endfacet
  facet normal 0 0 -1
    outer loop
      vertex 0 0 0
      vertex 20 20 0
      vertex 0 20 0
    endloop
  endfacet
  facet normal 0 0 1
    outer loop
      vertex 0 0 20
      vertex 20 20 20
      vertex 20 0 20
    endloop
  endfacet
  facet normal 0 0 1
    outer loop
      vertex 0 0 20
      vertex 0 20 20
      vertex 20 20 20
    endloop
  endfacet
  facet normal 0 -1 0
    outer loop
      vertex 0 0 0
      vertex 20 0 20
      vertex 20 0 0
    endloop
  endfacet
  facet normal 0 -1 0
    outer loop
      vertex 0 0 0
      vertex 0 0 20
      vertex 20 0 20
    endloop
  endfacet
  facet normal 0 1 0
    outer loop
      vertex 0 20 0
      vertex 20 20 0
      vertex 20 20 20
    endloop
  endfacet
  facet normal 0 1 0
    outer loop
      vertex 0 20 0
      vertex 20 20 20
      vertex 0 20 20
    endloop
  endfacet
  facet normal -1 0 0
    outer loop
      vertex 0 0 0
      vertex 0 20 0
      vertex 0 20 20
    endloop
  endfacet
  facet normal -1 0 0
    outer loop
      vertex 0 0 0
      vertex 0 20 20
      vertex 0 0 20
    endloop
  endfacet
  facet normal 1 0 0
    outer loop
      vertex 20 0 0
      vertex 20 20 20
      vertex 20 20 0
    endloop
  endfacet
  facet normal 1 0 0
    outer loop
      vertex 20 0 0
      vertex 20 0 20
      vertex 20 20 20
    endloop
  endfacet
endsolid test_cube
"""

def test_full_flow():
    print("Testing STL Geometry Analyzer...")
    geo = analyze_stl_geometry(SAMPLE_ASCII_STL, "test_cube.stl")
    assert geo["dimensions"]["x"] == 20.0, f"Expected 20.0, got {geo['dimensions']['x']}"
    assert geo["dimensions"]["y"] == 20.0, f"Expected 20.0, got {geo['dimensions']['y']}"
    assert geo["dimensions"]["z"] == 20.0, f"Expected 20.0, got {geo['dimensions']['z']}"
    assert geo["fits_ender3"] is True, "Cube should fit Ender 3"
    assert geo["volume_cm3"] == 8.0, f"Expected 8.0 cm3, got {geo['volume_cm3']}"
    print("[OK] STL Geometry Analyzer PASSED")

    print("Testing Rules Engine...")
    recs = generate_cura_recommendations(
        geometry=geo,
        material="PLA",
        quality_goal="balanced",
        extruder_type="bowden"
    )
    assert recs["summary"]["adhesion_type"] == "skirt", "Flat cube base should need only skirt"
    assert recs["summary"]["layer_height_mm"] == 0.20
    assert recs["sections"]["Desplazamiento y Retracción (Travel)"]["retraction_amount"]["value"] == 6.0
    print("[OK] Rules Engine PASSED")

    print("Testing .curaprofile ZIP Generator...")
    profile_bytes = build_curaprofile(
        recommendations=recs,
        profile_name="Ender3_PLA_Test",
        definition="creality_base"
    )
    assert len(profile_bytes) > 0, "Profile bytes should not be empty"

    # Verify ZIP integrity and files
    with zipfile.ZipFile(io.BytesIO(profile_bytes), "r") as zf:
        file_list = zf.namelist()
        assert any(f.endswith(".inst.cfg") for f in file_list), "ZIP must contain .inst.cfg"
        assert any("_extruder_0.inst.cfg" in f for f in file_list), "ZIP must contain extruder cfg"
        
        # Check cfg content
        global_cfg = zf.read(file_list[0]).decode("utf-8")
        assert "[general]" in global_cfg
        assert "definition = creality_base" in global_cfg
        assert "[values]" in global_cfg

    print("[OK] .curaprofile ZIP Generator PASSED")
    print("\nALL TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    test_full_flow()
