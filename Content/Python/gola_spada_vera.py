"""(25 nov) la spada fotogrammetrica Megascans diventa la spada corta del protagonista: impugnatura all'origine, lama verso +Z, lunga come quella vecchia. Log [SPADA]."""
import unreal
EAL = unreal.EditorAssetLibrary; GA = unreal.GeometryScript_AssetUtils; MQ = unreal.GeometryScript_MeshQueries; MT = unreal.GeometryScript_MeshTransforms; NA = unreal.GeometryScript_NewAssetUtils
def log(s): unreal.log_warning("[SPADA] " + str(s))
try:
    v = EAL.load_asset("/Game/LaGola/Meshes/SM_Spada_Corta"); b = v.get_bounding_box() if v else None; log("vecchia %s" % b)
    sm = EAL.load_asset("/Game/Megascans/3D_Assets/Sword/SM_Sword"); log("nuova %s tri %d materiali %s" % (sm.get_bounding_box(), sm.get_num_triangles(0), [str(m.get_editor_property("material_slot_name")) for m in sm.get_editor_property("static_materials")]))
    d = unreal.DynamicMesh(); GA.copy_mesh_from_static_mesh(sm, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    bx = sm.get_bounding_box(); ext = [bx.max.x - bx.min.x, bx.max.y - bx.min.y, bx.max.z - bx.min.z]; ax = ext.index(max(ext)); mn = [bx.min.x, bx.min.y, bx.min.z][ax]
    vl = MQ.get_all_vertex_positions(d, False); vl = vl[1] if isinstance(vl, tuple) else vl
    pts = unreal.GeometryScript_List.convert_vector_list_to_array(vl)
    N = 40; lar = [0.0] * N; cen = [(bx.min.x + bx.max.x) / 2, (bx.min.y + bx.max.y) / 2, (bx.min.z + bx.max.z) / 2]
    for p in pts:
        c = [p.x, p.y, p.z]; k = min(N - 1, int((c[ax] - mn) / ext[ax] * N)); r = max(abs(c[i] - cen[i]) for i in range(3) if i != ax); lar[k] = max(lar[k], r)
    g = lar.index(max(lar)); manico_basso = g < N / 2; log("assi %s lungo %d guardia %d/%d profilo %s" % (ext, ax, g, N, [round(x, 1) for x in lar]))
    # impugnatura a meta tra il pomo e la guardia
    gp = mn + ext[ax] * (g + 0.5) / N; est = mn if manico_basso else mn + ext[ax]; imp = [cen[0], cen[1], cen[2]]; imp[ax] = est + (gp - est) * 0.55
    MT.translate_mesh(d, unreal.Vector(-imp[0], -imp[1], -imp[2]))
    if ax == 0: MT.rotate_mesh(d, unreal.Rotator(roll=0, pitch=90 if manico_basso else -90, yaw=0))
    elif ax == 1: MT.rotate_mesh(d, unreal.Rotator(roll=90 if not manico_basso else -90, pitch=0, yaw=0))
    elif not manico_basso: MT.rotate_mesh(d, unreal.Rotator(roll=180, pitch=0, yaw=0))
    L = (b.max.z - b.min.z) if b else 95.0; s = L / ext[ax]; MT.scale_mesh(d, unreal.Vector(s, s, s))
    P = "/Game/LaGola/Weapons/SM_Spada_Vera"
    if EAL.does_asset_exist(P): EAL.delete_asset(P)
    co = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, val in (("enable_nanite", False), ("enable_collision", False)):
        try: co.set_editor_property(k, val)
        except Exception: pass
    NA.create_new_static_mesh_asset_from_mesh(d, P, co); n = EAL.load_asset(P); n.set_editor_property("static_materials", sm.get_editor_property("static_materials")); EAL.save_loaded_asset(n); log("creata %s" % n.get_bounding_box()); log("FINE")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
