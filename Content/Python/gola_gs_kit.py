"""La Gola (14 nov) - KIT "ROVINATO" con Geometry Script (Brendon: "soffitti e pareti sono troppo perfetti, modella gli ambienti").
Pezzi suddivisi e deformati con rumore di Perlin a due scale: muri che si gonfiano e rientrano, pavimenti irregolari, soffitti grezzi.
Convenzioni come il kit di Blender (GolaGameMode::Adatta): muro lungo X, spesso Y, alto Z con base a z=0; pavimento/soffitto con faccia
superiore a z=0. Salva in /Game/LaGola/GS/SM_GS_<Nome>. Il materiale lo mette il codice (TexMatFor, proiettato nel mondo)."""
import unreal
def log(*a): unreal.log_warning(" ".join(str(x) for x in ("GSKIT",) + a))
P = unreal.GeometryScript_Primitives; D = unreal.GeometryScript_MeshDeformers; N = unreal.GeometryScript_Normals; UV = unreal.GeometryScript_UVs
EAL = unreal.EditorAssetLibrary
# la classe che crea gli asset cambia nome tra le versioni: la si cerca
CREA = None
for nm in dir(unreal):
    c = getattr(unreal, nm, None)
    if c is not None and hasattr(c, "create_new_static_mesh_asset_from_mesh"): CREA = c; break
log("creatore:", CREA)

def rumore(m, mag, freq, seme):
    o = unreal.GeometryScriptPerlinNoiseOptions()
    lay = unreal.GeometryScriptPerlinNoiseLayerOptions(); lay.magnitude = mag; lay.frequency = freq; lay.random_seed = seme
    o.base_layer = lay; o.apply_along_normal = True
    try: D.apply_perlin_noise_to_mesh2(m, unreal.GeometryScriptMeshSelection(), o)
    except Exception: D.apply_perlin_noise_to_mesh(m, unreal.GeometryScriptMeshSelection(), o)

def finisci(m, nome):
    try: N.compute_split_normals(m, unreal.GeometryScriptSplitNormalsOptions(), unreal.GeometryScriptCalculateNormalsOptions())
    except Exception as e: N.recompute_normals(m, unreal.GeometryScriptCalculateNormalsOptions()); log("normali ricalcolate", e)
    try: UV.set_mesh_u_vs_from_box_projection(m, 0, unreal.Transform(scale=[4, 4, 4]), unreal.GeometryScriptMeshSelection(), 2)
    except Exception as e: log("uv", e)
    path = "/Game/LaGola/GS/SM_GS_" + nome
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions(); op.enable_collision = False; op.enable_recompute_normals = False; op.enable_recompute_tangents = True; op.enable_nanite = False
    r = CREA.create_new_static_mesh_asset_from_mesh(m, path, op)
    asset = r[0] if isinstance(r, tuple) else r
    if asset: EAL.save_asset(path); log("creato", path)
    else: log("NON creato", path, r)

def scatola(dx, dy, dz, sx, sy, sz, zbase):
    m = unreal.DynamicMesh()
    po = unreal.GeometryScriptPrimitiveOptions()
    # origine: BASE (z=0 sotto) ; per pavimenti/soffitti si sposta poi con la trasformazione
    P.append_box(m, po, unreal.Transform(location=[0, 0, zbase]), dx, dy, dz, sx, sy, sz, unreal.GeometryScriptPrimitiveOriginMode.BASE)
    return m

for i, seme in enumerate((11, 23, 37)):
    # MURO 400 x 60 x 420: rigonfiamenti grandi (18 cm) + grana di pietra (5 cm)
    m = scatola(400, 90, 420, 10, 2, 11, 0)   # (14 nov) leggero: migliaia di istanze, la grana la fa la texture
    rumore(m, 40.0, 0.0055, seme); rumore(m, 12.0, 0.025, seme + 100)   # (14 nov) piu forte: da lontano erano ancora blocchi
    finisci(m, "Muro_" + "ABC"[i])
for i, seme in enumerate((51, 67)):
    # PAVIMENTO 400 x 400 x 30 con la faccia superiore a z=0: dislivelli dolci (7 cm) e lastre sconnesse (3 cm)
    m = scatola(400, 400, 30, 8, 8, 1, -30)
    rumore(m, 9.0, 0.006, seme); rumore(m, 3.5, 0.05, seme + 100)
    finisci(m, "Pavimento_" + "AB"[i])
for i, seme in enumerate((81,)):
    # SOFFITTO 400 x 400 x 40: roccia grezza che pende (20 cm)
    m = scatola(400, 400, 40, 7, 7, 1, -40)
    rumore(m, 38.0, 0.006, seme); rumore(m, 10.0, 0.03, seme + 100)
    finisci(m, "Soffitto_A")
# PILASTRO irregolare 70 x 70 x 420
m = scatola(70, 70, 420, 6, 6, 30, 0); rumore(m, 9.0, 0.015, 91); rumore(m, 3.0, 0.06, 191); finisci(m, "Pilastro_A")
log("FINE")
