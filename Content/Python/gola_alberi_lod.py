"""(21 nov) Abete con LOD veri, senza Nanite (il progetto resta in SM5: Nanite in tutto il progetto faceva ricostruire centinaia di modelli e portava il
gioco a 8 GB). LOD1-3 fatti in Blender togliendo card intere (Tools/Blender/albero_lod.py, Content_Raw/NaturaLOD), montati qui con Geometry Script in
/Game/LaGola/Natura/SM_Abete_C_LOD con i materiali di SM_Abete_C. Log [LOD]."""
import unreal, glob, os
def log(s): unreal.log_warning("[LOD] " + str(s))
EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); GA = unreal.GeometryScript_AssetUtils; NA = unreal.GeometryScript_NewAssetUtils
SRC = "/Game/LaGola/Natura/SM_Abete_C/SM_Abete_C/StaticMeshes/SM_Abete_C"; DST = "/Game/LaGola/Natura/SM_Abete_C_LOD"; TMP = "/Game/LaGola/NaturaLOD"
def dm_da(sm):
    d = unreal.DynamicMesh(); GA.copy_mesh_from_static_mesh(sm, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); return d
try:
    sm = EAL.load_asset(SRC); lods = [dm_da(sm)]
    for f in sorted(glob.glob("D:/LaGola/Content_Raw/NaturaLOD/SM_Abete_C_LOD*.glb")):
        nome = os.path.splitext(os.path.basename(f))[0]; dest = TMP + "/" + nome
        if not (EAL.does_directory_exist(dest) and EAL.list_assets(dest)):
            t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.replace_existing = True; t.automated = True; t.save = True; AT.import_asset_tasks([t])
        m = None
        for p in EAL.list_assets(dest, recursive=True):
            a = EAL.load_asset(p)
            if isinstance(a, unreal.StaticMesh): m = a
        if not m: log("manca mesh " + nome); continue
        d = dm_da(m); lods.append(d); log("%s: %d triangoli, sezioni %s" % (nome, d.get_triangle_count(), [str(s.get_editor_property("material_slot_name")) for s in m.get_editor_property("static_materials")]))
    if EAL.does_asset_exist(DST): EAL.delete_asset(DST)
    co = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in (("enable_nanite", False), ("enable_collision", False)):
        try: co.set_editor_property(k, v)
        except Exception: pass
    res = NA.create_new_static_mesh_asset_from_mesh_lods(lods, DST, co); log("creato %s" % (res,))
    nuovo = EAL.load_asset(DST)
    if nuovo:
        nuovo.set_editor_property("static_materials", sm.get_editor_property("static_materials"))
        EAL.save_loaded_asset(nuovo); log("salvato con %d materiali" % len(nuovo.get_editor_property("static_materials")))
    log("FINE")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
