import io
import struct
import numpy as np
from typing import Dict, Any, Tuple

# Ender 3 standard printable volume
ENDER3_MAX_X = 220.0
ENDER3_MAX_Y = 220.0
ENDER3_MAX_Z = 250.0

# Filament densities (g/cm3)
DENSITIES = {
    "PLA": 1.24,
    "PLA+": 1.24,
    "PETG": 1.27,
    "ABS": 1.04,
    "TPU": 1.21,
}

def parse_stl(file_bytes: bytes) -> Tuple[np.ndarray, np.ndarray]:
    """
    Parses binary or ASCII STL from raw bytes.
    Returns:
        normals: (N, 3) float32
        triangles: (N, 3, 3) float32 vertices [v1, v2, v3]
    """
    # Check if binary
    if len(file_bytes) >= 84:
        header = file_bytes[:80]
        num_triangles = struct.unpack("<I", file_bytes[80:84])[0]
        expected_size = 84 + num_triangles * 50
        
        # If byte length matches exact binary size, parse directly
        if len(file_bytes) == expected_size:
            dtype = np.dtype([
                ('normal', '<f4', (3,)),
                ('v1', '<f4', (3,)),
                ('v2', '<f4', (3,)),
                ('v3', '<f4', (3,)),
                ('attr', '<u2')
            ])
            data = np.frombuffer(file_bytes[84:], dtype=dtype, count=num_triangles)
            normals = data['normal'].copy()
            triangles = np.stack([data['v1'], data['v2'], data['v3']], axis=1)
            return normals, triangles

    # Fallback / ASCII STL Parser
    try:
        text = file_bytes.decode('utf-8', errors='ignore')
        lines = text.splitlines()
        normals_list = []
        triangles_list = []
        current_tri = []
        current_normal = [0.0, 0.0, 0.0]

        for line in lines:
            parts = line.strip().split()
            if not parts:
                continue
            if parts[0] == 'facet' and len(parts) >= 5 and parts[1] == 'normal':
                current_normal = [float(parts[2]), float(parts[3]), float(parts[4])]
            elif parts[0] == 'vertex' and len(parts) >= 4:
                current_tri.append([float(parts[1]), float(parts[2]), float(parts[3])])
                if len(current_tri) == 3:
                    triangles_list.append(current_tri)
                    normals_list.append(current_normal)
                    current_tri = []

        if len(triangles_list) > 0:
            return np.array(normals_list, dtype=np.float32), np.array(triangles_list, dtype=np.float32)
    except Exception as e:
        raise ValueError(f"Error parsing STL: {str(e)}")

    raise ValueError("El archivo no parece ser un formato STL válido.")

def serialize_binary_stl(triangles: np.ndarray, normals: np.ndarray, header: str = "Ender3 Cura Optimizer") -> bytes:
    """
    Serializes triangle and normal arrays to standard binary STL format.
    """
    num_triangles = len(triangles)
    header_bytes = header.encode("ascii", errors="ignore")[:80].ljust(80, b"\0")
    
    dtype = np.dtype([
        ('normal', '<f4', (3,)),
        ('v1', '<f4', (3,)),
        ('v2', '<f4', (3,)),
        ('v3', '<f4', (3,)),
        ('attr', '<u2')
    ])
    data = np.zeros(num_triangles, dtype=dtype)
    data['normal'] = normals
    data['v1'] = triangles[:, 0, :]
    data['v2'] = triangles[:, 1, :]
    data['v3'] = triangles[:, 2, :]
    data['attr'] = 0
    
    buf = io.BytesIO()
    buf.write(header_bytes)
    buf.write(struct.pack("<I", num_triangles))
    buf.write(data.tobytes())
    return buf.getvalue()

def rotate_and_align_geometry(
    triangles: np.ndarray,
    normals: np.ndarray,
    rx_deg: float,
    ry_deg: float,
    rz_deg: float
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Rotates triangles and normals by rx, ry, rz in degrees,
    centers the model at (X=0, Y=0) and aligns the bottom to Z=0.
    """
    rx, ry, rz = np.radians(rx_deg), np.radians(ry_deg), np.radians(rz_deg)
    
    Rx = np.array([
        [1.0, 0.0, 0.0],
        [0.0, np.cos(rx), -np.sin(rx)],
        [0.0, np.sin(rx), np.cos(rx)]
    ], dtype=np.float32)
    
    Ry = np.array([
        [np.cos(ry), 0.0, np.sin(ry)],
        [0.0, 1.0, 0.0],
        [-np.sin(ry), 0.0, np.cos(ry)]
    ], dtype=np.float32)
    
    Rz = np.array([
        [np.cos(rz), -np.sin(rz), 0.0],
        [np.sin(rz), np.cos(rz), 0.0],
        [0.0, 0.0, 1.0]
    ], dtype=np.float32)
    
    R = Rz @ Ry @ Rx
    
    # Rotate normals and triangles
    rot_normals = np.einsum('ij,nj->ni', R, normals)
    rot_triangles = np.einsum('ij,nkj->nki', R, triangles)
    
    # Align to bed: center X, Y and set min Z = 0
    all_verts = rot_triangles.reshape(-1, 3)
    min_pt = np.min(all_verts, axis=0)
    max_pt = np.max(all_verts, axis=0)
    
    center_x = (min_pt[0] + max_pt[0]) / 2.0
    center_y = (min_pt[1] + max_pt[1]) / 2.0
    min_z = min_pt[2]
    
    rot_triangles[:, :, 0] -= center_x
    rot_triangles[:, :, 1] -= center_y
    rot_triangles[:, :, 2] -= min_z
    
    return rot_triangles, rot_normals

def analyze_geometry_arrays(triangles: np.ndarray, normals: np.ndarray, filename: str) -> Dict[str, Any]:
    """
    Performs full geometric and printability analysis on raw triangle and normal arrays.
    """
    num_triangles = len(triangles)
    if num_triangles == 0:
        raise ValueError("El modelo no contiene triángulos.")

    v1 = triangles[:, 0, :]
    v2 = triangles[:, 1, :]
    v3 = triangles[:, 2, :]

    # Recalculate true facet normals and triangle areas using vector cross-product
    edge1 = v2 - v1
    edge2 = v3 - v1
    cross_prod = np.cross(edge1, edge2)
    cross_norm = np.linalg.norm(cross_prod, axis=1)
    
    # Avoid zero division
    valid_mask = cross_norm > 1e-9
    areas = 0.5 * cross_norm
    total_surface_area_mm2 = float(np.sum(areas))

    unit_normals = np.zeros_like(cross_prod)
    unit_normals[valid_mask] = cross_prod[valid_mask] / cross_norm[valid_mask, np.newaxis]

    # Reconcile with normals provided in the STL file if available
    stl_norm_len = np.linalg.norm(normals, axis=1)
    has_stl_normals = stl_norm_len > 1e-3
    if np.any(has_stl_normals):
        valid_stl_normals = normals.copy()
        valid_stl_normals[has_stl_normals] /= stl_norm_len[has_stl_normals, np.newaxis]
        dot = np.sum(unit_normals * valid_stl_normals, axis=1)
        # Flip unit_normals where cross product contradicts file's explicit normal
        flip_mask = has_stl_normals & (dot < -0.1)
        unit_normals[flip_mask] = -unit_normals[flip_mask]

    # Bounding Box
    all_vertices = triangles.reshape(-1, 3)
    min_pt = np.min(all_vertices, axis=0)
    max_pt = np.max(all_vertices, axis=0)
    
    dim_x = float(max_pt[0] - min_pt[0])
    dim_y = float(max_pt[1] - min_pt[1])
    dim_z = float(max_pt[2] - min_pt[2])

    # Center of mass / Signed volume using divergence theorem
    # V = 1/6 * sum( (v1 x v2) . v3 )
    v_cross = np.cross(v1, v2)
    signed_vols = np.sum(v_cross * v3, axis=1) / 6.0
    total_vol_mm3 = float(abs(np.sum(signed_vols)))
    volume_cm3 = total_vol_mm3 / 1000.0

    # Build plate fit check
    fits_ender3 = (dim_x <= ENDER3_MAX_X and dim_y <= ENDER3_MAX_Y and dim_z <= ENDER3_MAX_Z)
    
    # Rotation test if it doesn't fit standard orientation
    dims_sorted = sorted([dim_x, dim_y, dim_z])
    bed_sorted = sorted([ENDER3_MAX_X, ENDER3_MAX_Y, ENDER3_MAX_Z])
    fits_with_rotation = (dims_sorted[0] <= bed_sorted[0] and 
                          dims_sorted[1] <= bed_sorted[1] and 
                          dims_sorted[2] <= bed_sorted[2])

    # Base Contact Area (First Layer adhesion)
    # Triangles where all 3 vertices are at the bottom Z plane (within 0.3mm of min_z)
    z_min_thresh = min_pt[2] + 0.30
    tri_max_z = np.max(triangles[:, :, 2], axis=1)
    is_at_bed_z = tri_max_z <= z_min_thresh
    # Face is either downward facing or flat against the bed
    base_mask = is_at_bed_z & ((unit_normals[:, 2] < -0.6) | (np.abs(unit_normals[:, 2]) > 0.85))
    base_contact_area_mm2 = float(np.sum(areas[base_mask]))
    
    # If base contact area is 0 (e.g. curved base or discrete point contact)
    bed_touching_vertices = all_vertices[all_vertices[:, 2] <= z_min_thresh]
    approx_bed_touch_count = len(bed_touching_vertices)

    # Overhang Analysis (Downward-facing faces with angle > 45-50 degrees from vertical)
    downward_mask = (unit_normals[:, 2] < -0.05) & (~base_mask)  # exclude bed contact faces
    abs_nz = np.abs(unit_normals[downward_mask, 2])
    # Overhang angle in degrees: 0 = vertical, 90 = flat horizontal overhang
    overhang_angles = np.arcsin(np.clip(abs_nz, 0.0, 1.0)) * (180.0 / np.pi)
    downward_areas = areas[downward_mask]

    # Cura default support threshold is typically 50 degrees
    crit_mask_50 = overhang_angles > 50.0
    crit_mask_60 = overhang_angles > 60.0

    critical_overhang_area_50 = float(np.sum(downward_areas[crit_mask_50]))
    critical_overhang_area_60 = float(np.sum(downward_areas[crit_mask_60]))
    
    overhang_ratio_to_total = (critical_overhang_area_50 / total_surface_area_mm2 * 100.0) if total_surface_area_mm2 > 0 else 0.0
    requires_support = (critical_overhang_area_50 > 25.0) or (overhang_ratio_to_total > 1.5)

    # Aspect ratio and stability risk (critical for Ender 3 moving Y-bed)
    min_base_span = max(min(dim_x, dim_y), 1.0)
    aspect_ratio = float(dim_z / min_base_span)

    stability_risk = "low"
    stability_reason = "Pieza con buen centro de masa y base amplia."
    if aspect_ratio > 3.0:
        stability_risk = "high"
        stability_reason = "Pieza muy alta y estrecha. La inercia del movimiento de la cama de la Ender 3 puede despegarla."
    elif aspect_ratio > 2.0 or base_contact_area_mm2 < 150.0:
        stability_risk = "medium"
        stability_reason = "Base de contacto moderada o altura considerable. Se recomienda asegurar adherencia."

    # Estimated weight by filament (assuming 20% infill default baseline)
    effective_density_factor = 0.38
    estimated_weights = {
        mat: round(volume_cm3 * dens * effective_density_factor, 1)
        for mat, dens in DENSITIES.items()
    }

    return {
        "filename": filename,
        "triangle_count": int(num_triangles),
        "dimensions": {
            "x": round(dim_x, 2),
            "y": round(dim_y, 2),
            "z": round(dim_z, 2)
        },
        "bounding_box": {
            "min_x": round(float(min_pt[0]), 2),
            "max_x": round(float(max_pt[0]), 2),
            "min_y": round(float(min_pt[1]), 2),
            "max_y": round(float(max_pt[1]), 2),
            "min_z": round(float(min_pt[2]), 2),
            "max_z": round(float(max_pt[2]), 2)
        },
        "volume_cm3": round(volume_cm3, 2),
        "surface_area_cm2": round(total_surface_area_mm2 / 100.0, 2),
        "base_contact_area_mm2": round(base_contact_area_mm2, 2),
        "approx_bed_touch_count": approx_bed_touch_count,
        "aspect_ratio": round(aspect_ratio, 2),
        "stability_risk": stability_risk,
        "stability_reason": stability_reason,
        "fits_ender3": fits_ender3,
        "fits_with_rotation": fits_with_rotation,
        "overhangs": {
            "requires_support": requires_support,
            "overhang_area_50deg_mm2": round(critical_overhang_area_50, 2),
            "overhang_area_60deg_mm2": round(critical_overhang_area_60, 2),
            "overhang_percentage": round(overhang_ratio_to_total, 2),
            "recommended_support_angle": 55 if critical_overhang_area_60 > critical_overhang_area_50 * 0.5 else 50
        },
        "estimated_weights_g": estimated_weights
    }

def analyze_stl_geometry(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Parses STL file bytes and performs complete geometric analysis.
    """
    normals, triangles = parse_stl(file_bytes)
    return analyze_geometry_arrays(triangles, normals, filename)

def find_optimal_orientation(
    triangles: np.ndarray,
    normals: np.ndarray,
    filename: str = "model.stl"
) -> Tuple[float, float, float, np.ndarray, np.ndarray, Dict[str, Any], str]:
    """
    Evaluates canonical orientations to find the optimal print orientation for Ender 3:
    - Minimizes critical overhangs (>50 deg)
    - Maximizes base contact area on the bed
    - Minimizes height / aspect ratio (prevents wobble on moving Y bed)
    - Enforces build volume constraints (220x220x250 mm)
    """
    candidates = [
        (0.0, 0.0, 0.0, "Orientación original"),
        (180.0, 0.0, 0.0, "Invertir Z (180° en X)"),
        (90.0, 0.0, 0.0, "Apoyar cara lateral (+90° en X)"),
        (-90.0, 0.0, 0.0, "Apoyar cara lateral (-90° en X)"),
        (0.0, 90.0, 0.0, "Apoyar cara frontal (+90° en Y)"),
        (0.0, -90.0, 0.0, "Apoyar cara posterior (-90° en Y)"),
        (0.0, 0.0, 90.0, "Rotar 90° en Z"),
        (90.0, 0.0, 90.0, "Rotar 90° X + 90° Z"),
        (-90.0, 0.0, 90.0, "Rotar -90° X + 90° Z"),
        (0.0, 90.0, 90.0, "Rotar 90° Y + 90° Z"),
        (0.0, -90.0, 90.0, "Rotar -90° Y + 90° Z"),
        (180.0, 0.0, 90.0, "Invertir Z + 90° en Z"),
    ]

    best_score = float("inf")
    best_candidate = candidates[0]
    best_triangles = triangles
    best_normals = normals
    best_geo = None
    
    # Analyze original first to establish baseline
    orig_geo = analyze_geometry_arrays(triangles, normals, filename)
    orig_overhang = orig_geo["overhangs"]["overhang_area_50deg_mm2"]
    orig_base = orig_geo["base_contact_area_mm2"]

    for rx, ry, rz, label in candidates:
        cand_tris, cand_norms = rotate_and_align_geometry(triangles, normals, rx, ry, rz)
        geo = analyze_geometry_arrays(cand_tris, cand_norms, filename)
        
        fits = geo["fits_ender3"]
        overhang_area = geo["overhangs"]["overhang_area_50deg_mm2"]
        base_area = geo["base_contact_area_mm2"]
        aspect = geo["aspect_ratio"]
        height = geo["dimensions"]["z"]

        # Cost function:
        fit_penalty = 0.0 if fits else 1_000_000.0
        overhang_cost = overhang_area * 12.0
        base_reward = min(base_area, 4000.0) * 1.5
        wobble_cost = (aspect * 60.0) + (height * 0.15)
        
        score = fit_penalty + overhang_cost - base_reward + wobble_cost

        if score < best_score:
            best_score = score
            best_candidate = (rx, ry, rz, label)
            best_triangles = cand_tris
            best_normals = cand_norms
            best_geo = geo

    rx, ry, rz, label = best_candidate
    
    if rx == 0 and ry == 0 and rz == 0:
        desc = "El modelo ya se encuentra en su orientación óptima (mínimos voladizos y buena base de contacto)."
    else:
        new_overhang = best_geo["overhangs"]["overhang_area_50deg_mm2"]
        new_base = best_geo["base_contact_area_mm2"]
        diff_overhang = orig_overhang - new_overhang
        
        parts = [f"Orientación óptima aplicada: {label}."]
        if diff_overhang > 10.0:
            parts.append(f"Reduce el área de voladizo en {round(diff_overhang, 1)} mm².")
        if new_base > orig_base + 10.0:
            parts.append(f"Aumenta la superficie de contacto con la cama a {round(new_base, 1)} mm².")
        elif best_geo["dimensions"]["z"] < orig_geo["dimensions"]["z"] - 15.0:
            parts.append(f"Reduce la altura Z a {round(best_geo['dimensions']['z'], 1)} mm para mayor estabilidad.")
        desc = " ".join(parts)

    return rx, ry, rz, best_triangles, best_normals, best_geo, desc
