"""(24 nov) massi e pezzi dei pacchetti troppo pesanti (SM_Rockfall06A: 622.000 triangoli, un solo LOD, 62 copie nel Bosco): LOD0 ridotto con Geometry Script.
Elenco dai file Saved/Precarica/strato_*.txt. Copia di riserva dell'uasset in D:/Fab_Download/NonUsati/originali_mesh. Log [ALLEG]."""
import unreal, glob, os, shutil
EAL = unreal.EditorAssetLibrary; GA = unreal.GeometryScript_AssetUtils; GS = unreal.GeometryScript_MeshSimplification
def log(s): unreal.log_warning("[ALLEG] " + str(s))
PK = ("/Game/BillemotdonggulLavaTubePack/", "/Game/UndergroundTunnel/", "/Game/MedievalDungeon/", "/Game/SoulCave/", "/Game/Scene_OldMine/", "/Game/Human_Skeleton/")
nomi = set()
for f in glob.glob("D:/LaGola/Saved/Precarica/strato_*.txt"):
    nomi |= set(l.strip().lstrip("﻿") for l in open(f, encoding="utf-8-sig") if l.startswith(PK))
SOGLIA = 12000
for p in sorted(nomi):
    try:
        sm = EAL.load_asset(p)
        if not isinstance(sm, unreal.StaticMesh): continue
        t = sm.get_num_triangles(0)
        if t <= SOGLIA or (sm.get_num_lods() > 1 and "Human_Skeleton" not in p): continue
        src = "D:/LaGola/Content" + p[len("/Game"):] + ".uasset"; dst = "D:/Fab_Download/NonUsati/originali_mesh" + p[len("/Game"):] + ".uasset"
        if os.path.exists(dst): continue   # gia alleggerito
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)
        d = unreal.DynamicMesh(); GA.copy_mesh_from_static_mesh(sm, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        n0 = d.get_triangle_count(); n = int(max(8000, min(25000, n0 * 0.1)))
        o = unreal.GeometryScriptSimplifyMeshOptions(); GS.apply_simplify_to_triangle_count(d, n, o)
        w = unreal.GeometryScriptCopyMeshToAssetOptions()
        for k, v in (("enable_recompute_normals", False), ("enable_recompute_tangents", True), ("replace_materials", False), ("emit_transaction", False)):
            try: w.set_editor_property(k, v)
            except Exception as e: log(k + " " + str(e))
        GA.copy_mesh_to_static_mesh(d, sm, w, unreal.GeometryScriptMeshWriteLOD())
        EAL.save_loaded_asset(sm); log("%s: %d -> %d (motore %d)" % (p.split("/")[-1], t, d.get_triangle_count(), sm.get_num_triangles(0)))
        del d; unreal.SystemLibrary.collect_garbage()
    except Exception as e: log("ERRORE %s %s" % (p, e))
log("FINE")
