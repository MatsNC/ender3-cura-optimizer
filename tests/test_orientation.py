import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import numpy as np
from app.stl_analyzer import (
    parse_stl,
    serialize_binary_stl,
    rotate_and_align_geometry,
    analyze_geometry_arrays,
    find_optimal_orientation
)

def make_box_stl(sx, sy, sz):
    pts = np.array([
        [0,0,0], [sx,0,0], [sx,sy,0], [0,sy,0],
        [0,0,sz], [sx,0,sz], [sx,sy,sz], [0,sy,sz]
    ], dtype=np.float32)
    
    faces = [
        [0, 2, 1], [0, 3, 2],
        [4, 5, 6], [4, 6, 7],
        [0, 1, 5], [0, 5, 4],
        [3, 7, 6], [3, 6, 2],
        [0, 4, 7], [0, 7, 3],
        [1, 2, 6], [1, 6, 5]
    ]
    triangles = pts[faces]
    
    v1 = triangles[:, 0, :]
    v2 = triangles[:, 1, :]
    v3 = triangles[:, 2, :]
    cross = np.cross(v2 - v1, v3 - v1)
    norm = np.linalg.norm(cross, axis=1, keepdims=True)
    normals = cross / norm
    return triangles, normals

def test_auto_orientation_tall_box():
    # Tall tower: 20 x 20 x 120 mm
    triangles, normals = make_box_stl(20, 20, 120)
    rx, ry, rz, best_tris, best_norms, best_geo, desc = find_optimal_orientation(triangles, normals, "tower.stl")
    print(f"Optimal Orientation Result: rx={rx}, ry={ry}, rz={rz}")
    print(f"Description: {desc}")
    print(f"New Dimensions: {best_geo['dimensions']}")
    print(f"New Base Contact Area: {best_geo['base_contact_area_mm2']} mm2")
    
    # It must lie flat! Z dimension should be 20.0 mm
    assert best_geo['dimensions']['z'] == 20.0, f"Expected height 20.0, got {best_geo['dimensions']['z']}"
    assert best_geo['base_contact_area_mm2'] == 2400.0, f"Expected base 2400.0, got {best_geo['base_contact_area_mm2']}"
    print("[OK] Auto-orientation successfully found flat orientation!")

if __name__ == "__main__":
    test_auto_orientation_tall_box()
