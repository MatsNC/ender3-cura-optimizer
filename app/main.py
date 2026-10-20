import io
import os
import sys
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Response
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.stl_analyzer import (
    analyze_stl_geometry,
    parse_stl,
    rotate_and_align_geometry,
    analyze_geometry_arrays,
    find_optimal_orientation,
    serialize_binary_stl
)
from app.rules_engine import generate_cura_recommendations
from app.curaprofile_gen import build_curaprofile
from app.creality_profile_gen import build_creality_json_profile

app = FastAPI(title="Ender 3 & Creality K1 Cura & Creality Cloud Optimizer", version="1.3.0")

# Static files directory (supports PyInstaller --onefile / --onedir packaging)
if getattr(sys, 'frozen', False):
    BASE_DIR = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    STATIC_DIR = os.path.join(BASE_DIR, "app", "static")
    if not os.path.exists(STATIC_DIR):
        STATIC_DIR = os.path.join(BASE_DIR, "static")
else:
    STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

if not os.path.exists(STATIC_DIR):
    os.makedirs(STATIC_DIR, exist_ok=True)

@app.middleware("http")
async def add_no_cache_headers(request, call_next):
    response = await call_next(request)
    if request.url.path.endswith((".html", ".js", ".css")) or request.url.path == "/":
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

@app.post("/api/analyze")
async def analyze_stl(
    file: UploadFile = File(...),
    material: str = Form("PLA"),
    goal: str = Form("balanced"),
    extruder: str = Form("bowden"),
    printer: str = Form("ender3"),
    definition: str = Form("creality_base"),
    cura_version: str = Form("5.0"),
    rot_x: float = Form(0.0),
    rot_y: float = Form(0.0),
    rot_z: float = Form(0.0)
):
    if not file.filename.lower().endswith(".stl"):
        raise HTTPException(status_code=400, detail="Por favor, sube un archivo con extensión .stl")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="El archivo subido está vacío.")

    try:
        if abs(rot_x) > 0.01 or abs(rot_y) > 0.01 or abs(rot_z) > 0.01:
            normals, triangles = parse_stl(content)
            rot_tris, rot_norms = rotate_and_align_geometry(triangles, normals, rot_x, rot_y, rot_z)
            geometry = analyze_geometry_arrays(rot_tris, rot_norms, file.filename)
        else:
            geometry = analyze_stl_geometry(content, file.filename)

        recommendations = generate_cura_recommendations(
            geometry=geometry,
            material=material,
            quality_goal=goal,
            extruder_type=extruder,
            printer=printer
        )
        return {
            "status": "success",
            "geometry": geometry,
            "recommendations": recommendations,
            "settings": {
                "material": material,
                "goal": goal,
                "extruder": extruder,
                "printer": printer,
                "definition": definition,
                "cura_version": cura_version,
                "rot_x": rot_x,
                "rot_y": rot_y,
                "rot_z": rot_z
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al analizar el STL: {str(e)}")

@app.post("/api/auto-orient")
async def auto_orient(
    file: UploadFile = File(...),
    material: str = Form("PLA"),
    goal: str = Form("balanced"),
    extruder: str = Form("bowden"),
    printer: str = Form("ender3"),
    definition: str = Form("creality_base")
):
    """
    Evaluates canonical orientations and returns the optimal rotation angles,
    analyzed geometry and updated Cura recommendations.
    """
    if not file.filename.lower().endswith(".stl"):
        raise HTTPException(status_code=400, detail="Por favor, sube un archivo con extensión .stl")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="El archivo subido está vacío.")

    try:
        normals, triangles = parse_stl(content)
        rx, ry, rz, best_tris, best_norms, best_geo, desc = find_optimal_orientation(
            triangles, normals, file.filename
        )
        recommendations = generate_cura_recommendations(
            geometry=best_geo,
            material=material,
            quality_goal=goal,
            extruder_type=extruder,
            printer=printer
        )
        return {
            "status": "success",
            "rot_x": rx,
            "rot_y": ry,
            "rot_z": rz,
            "description": desc,
            "geometry": best_geo,
            "recommendations": recommendations,
            "settings": {
                "material": material,
                "goal": goal,
                "extruder": extruder,
                "printer": printer,
                "definition": definition
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al auto-orientar: {str(e)}")

@app.post("/api/download-stl")
async def download_reoriented_stl(
    file: UploadFile = File(...),
    rot_x: float = Form(0.0),
    rot_y: float = Form(0.0),
    rot_z: float = Form(0.0),
    printer: str = Form("ender3")
):
    """
    Applies current rotation and alignment to STL and returns a clean, centered binary STL.
    """
    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    try:
        normals, triangles = parse_stl(content)
        rot_tris, rot_norms = rotate_and_align_geometry(triangles, normals, rot_x, rot_y, rot_z)
        
        base_name = os.path.splitext(file.filename)[0]
        machine_tag = "K1" if printer.lower() in ("k1", "creality_k1") else "Ender3"
        out_name = f"{base_name}_Orientado_{machine_tag}.stl"
        stl_bytes = serialize_binary_stl(rot_tris, rot_norms, f"{machine_tag} Optimized {base_name}")

        return StreamingResponse(
            io.BytesIO(stl_bytes),
            media_type="application/sla",
            headers={"Content-Disposition": f'attachment; filename="{out_name}"'}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al exportar STL reorientado: {str(e)}")

@app.post("/api/download-profile")
async def download_profile(
    material: str = Form("PLA"),
    goal: str = Form("balanced"),
    extruder: str = Form("bowden"),
    printer: str = Form("ender3"),
    definition: str = Form("creality_base"),
    cura_version: str = Form("5.0"),
    aspect_ratio: float = Form(1.0),
    base_contact_area: float = Form(500.0),
    stability_risk: str = Form("low"),
    requires_support: bool = Form(False),
    recommended_support_angle: int = Form(55),
    profile_name: str = Form("Ender3_Optimizado")
):
    try:
        fake_geometry = {
            "aspect_ratio": aspect_ratio,
            "base_contact_area_mm2": base_contact_area,
            "stability_risk": stability_risk,
            "overhangs": {
                "requires_support": requires_support,
                "recommended_support_angle": recommended_support_angle
            }
        }
        recs = generate_cura_recommendations(
            geometry=fake_geometry,
            material=material,
            quality_goal=goal,
            extruder_type=extruder,
            printer=printer
        )
        
        is_k1 = printer.lower() in ("k1", "creality_k1")
        prefix = "Creality_K1" if is_k1 else "Ender3"
        safe_name = f"{prefix}_{material}_{goal.capitalize()}"
        curaprofile_bytes = build_curaprofile(
            recommendations=recs,
            profile_name=safe_name,
            definition=definition,
            cura_version=cura_version
        )

        # Directly save a copy in user's Downloads folder as requested
        saved_path = None
        try:
            user_profile = os.environ.get("USERPROFILE") or os.path.expanduser("~")
            downloads_dir = os.path.join(user_profile, "Downloads")
            if os.path.exists(downloads_dir):
                target_file_path = os.path.join(downloads_dir, f"{safe_name}.curaprofile")
                with open(target_file_path, "wb") as f:
                    f.write(curaprofile_bytes)
                saved_path = target_file_path
        except Exception as save_err:
            print(f"[!] Warning saving directly to Downloads: {save_err}")

        headers = {
            "Content-Disposition": f'attachment; filename="{safe_name}.curaprofile"'
        }
        if saved_path:
            headers["X-Saved-To-Downloads"] = saved_path.replace("\\", "/")

        return StreamingResponse(
            io.BytesIO(curaprofile_bytes),
            media_type="application/octet-stream",
            headers=headers
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar perfil: {str(e)}")

@app.post("/api/download-creality-profile")
async def download_creality_profile(
    material: str = Form("PLA"),
    goal: str = Form("balanced"),
    extruder: str = Form("bowden"),
    printer: str = Form("ender3"),
    aspect_ratio: float = Form(1.0),
    base_contact_area: float = Form(500.0),
    stability_risk: str = Form("low"),
    requires_support: bool = Form(False),
    recommended_support_angle: int = Form(55)
):
    try:
        fake_geometry = {
            "aspect_ratio": aspect_ratio,
            "base_contact_area_mm2": base_contact_area,
            "stability_risk": stability_risk,
            "overhangs": {
                "requires_support": requires_support,
                "recommended_support_angle": recommended_support_angle
            }
        }
        recs = generate_cura_recommendations(
            geometry=fake_geometry,
            material=material,
            quality_goal=goal,
            extruder_type=extruder,
            printer=printer
        )
        is_k1 = printer.lower() in ("k1", "creality_k1")
        model_name = "Creality K1" if is_k1 else "Creality Ender 3"
        prefix = "Creality_K1" if is_k1 else "Ender3"
        safe_name = f"{prefix}_{material}_{goal.capitalize()}_CrealityPrint"
        
        json_content = build_creality_json_profile(
            recommendations=recs,
            profile_name=safe_name,
            printer_model=model_name,
            material=material
        )
        
        # Save to Downloads folder
        saved_path = None
        try:
            user_profile = os.environ.get("USERPROFILE") or os.path.expanduser("~")
            downloads_dir = os.path.join(user_profile, "Downloads")
            if os.path.exists(downloads_dir):
                target_file_path = os.path.join(downloads_dir, f"{safe_name}.json")
                with open(target_file_path, "w", encoding="utf-8") as f:
                    f.write(json_content)
                saved_path = target_file_path
        except Exception as save_err:
            print(f"[!] Warning saving Creality JSON to Downloads: {save_err}")
            
        headers = {
            "Content-Disposition": f'attachment; filename="{safe_name}.json"'
        }
        if saved_path:
            headers["X-Saved-To-Downloads"] = saved_path.replace("\\", "/")

        return Response(
            content=json_content,
            media_type="application/json",
            headers=headers
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar perfil Creality: {str(e)}")

@app.get("/api/sample-cube")
def get_sample_cube():
    """Generates a standard 20x20x20 mm ASCII calibration cube STL."""
    cube_ascii = """solid calibration_cube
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
endsolid calibration_cube
"""
    return Response(
        content=cube_ascii,
        media_type="application/sla",
        headers={"Content-Disposition": 'attachment; filename="Cubo_Calibracion_20mm.stl"'}
    )

@app.get("/api/sample-wedge")
def get_sample_wedge():
    """
    Generates an upright tall wedge model (15x15x80 mm) that has high aspect ratio
    and overhang when upright, demonstrating auto-orientation benefits.
    """
    wedge_ascii = """solid tall_wedge
  facet normal 0 0 -1
    outer loop
      vertex 0 0 0
      vertex 20 0 0
      vertex 20 15 0
    endloop
  endfacet
  facet normal 0 0 -1
    outer loop
      vertex 0 0 0
      vertex 20 15 0
      vertex 0 15 0
    endloop
  endfacet
  facet normal 0 -1 0
    outer loop
      vertex 0 0 0
      vertex 20 0 80
      vertex 20 0 0
    endloop
  endfacet
  facet normal 0 -1 0
    outer loop
      vertex 0 0 0
      vertex 0 0 80
      vertex 20 0 80
    endloop
  endfacet
  facet normal -1 0 0
    outer loop
      vertex 0 0 0
      vertex 0 15 0
      vertex 0 0 80
    endloop
  endfacet
  facet normal 1 0 0
    outer loop
      vertex 20 0 0
      vertex 20 0 80
      vertex 20 15 0
    endloop
  endfacet
  facet normal 0 1 0.25
    outer loop
      vertex 0 15 0
      vertex 20 15 0
      vertex 20 0 80
    endloop
  endfacet
  facet normal 0 1 0.25
    outer loop
      vertex 0 15 0
      vertex 20 0 80
      vertex 0 0 80
    endloop
  endfacet
endsolid tall_wedge
"""
    return Response(
        content=wedge_ascii,
        media_type="application/sla",
        headers={"Content-Disposition": 'attachment; filename="Pieza_Asimetrica_Alta.stl"'}
    )

# Mount static files at root
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
