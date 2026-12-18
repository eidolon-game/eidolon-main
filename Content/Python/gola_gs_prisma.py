"""(20 nov) Prisma triangolare per i timpani delle case (GolaCasaProc): base larga 100 lungo X a z=0, punta a z=100, lungo 100 su Y, centrato.
Lancio: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_gs_prisma.py  -> /Game/LaGola/GS/SM_GS_Prisma"""
import unreal
def log(*a): unreal.log_warning(" ".join(str(x) for x in ("PRISMA",) + a))
P = unreal.GeometryScript_Primitives; N = unreal.GeometryScript_Normals; UV = unreal.GeometryScript_UVs; EAL = unreal.EditorAssetLibrary
CREA = None
for nm in dir(unreal):
    c = getattr(unreal, nm, None)
    if c is not None and hasattr(c, "create_new_static_mesh_asset_from_mesh"): CREA = c; break
m = unreal.DynamicMesh()
po = unreal.GeometryScriptPrimitiveOptions()
tri = [unreal.Vector2D(-50, 0), unreal.Vector2D(50, 0), unreal.Vector2D(0, 100)]
# il triangolo nel piano XY estruso lungo Z; poi ruotato di 90 gradi su X (Y->Z, Z->-Y) e spostato di +50 su Y per centrarlo
tr = unreal.Transform(location=[0, 50, 0], rotation=unreal.Rotator(roll=-90, pitch=0, yaw=0))
try: P.append_simple_extrude_polygon(m, po, tr, tri, 100.0, 0, True, unreal.GeometryScriptPrimitiveOriginMode.BASE)
except Exception as e:
    log("firma 1:", e)
    P.append_simple_extrude_polygon(m, po, tr, tri, 100.0)
b = m.get_bounds() if hasattr(m, "get_bounds") else None
log("bounds", b)
try: N.compute_split_normals(m, unreal.GeometryScriptSplitNormalsOptions(), unreal.GeometryScriptCalculateNormalsOptions())
except Exception as e: N.recompute_normals(m, unreal.GeometryScriptCalculateNormalsOptions())
try: UV.set_mesh_u_vs_from_box_projection(m, 0, unreal.Transform(scale=[1, 1, 1]), unreal.GeometryScriptMeshSelection(), 2)
except Exception as e: log("uv", e)
path = "/Game/LaGola/GS/SM_GS_Prisma"
if EAL.does_asset_exist(path): EAL.delete_asset(path)
op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions(); op.enable_collision = True; op.enable_recompute_normals = False; op.enable_recompute_tangents = True; op.enable_nanite = False
r = CREA.create_new_static_mesh_asset_from_mesh(m, path, op)
a = r[0] if isinstance(r, tuple) else r
if a:
    EAL.save_asset(path); log("creato", path, a.get_bounding_box() if hasattr(a, "get_bounding_box") else "")
else: log("NON creato", r)
