"""La Gola (23 nov) - animazioni delle creature Fab: importa Content_Raw/Nemici/<Nome>/SK_<Nome>.fbx SOLO come animazioni sullo scheletro
gia' importato (/Game/LaGola/Nemici/<Nome>/SK_<Nome>_Skeleton) e rinomina le clip in A_<Nome>_<Clip> (+ Attack e Hurt per il codice). Log [FABANIM]."""
import unreal, os
EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
def log(s): unreal.log_warning("[FABANIM] " + str(s))
NOMI = ["Pellegrino_Senza_Volto"]
CLIPS = ["Attack1", "Attack2", "Attack3", "Special", "Death", "Idle", "Walk", "Run", "Hit", "Roar"]
ALIAS = {"Attack1": "Attack", "Hit": "Hurt"}
for nome in NOMI:
    dest = f"/Game/LaGola/Nemici/{nome}"; tmp = f"/Game/LaGola/_FabAnim/{nome}"
    skel = EAL.load_asset(f"{dest}/SK_{nome}_Skeleton")
    fbx = os.path.join(unreal.SystemLibrary.get_project_directory(), "Content_Raw", "Nemici", nome, f"SK_{nome}.fbx")
    t = unreal.AssetImportTask(); t.filename = fbx; t.destination_path = tmp; t.replace_existing = True; t.automated = True; t.save = True
    o = unreal.FbxImportUI(); o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
    o.import_mesh = False; o.import_animations = True; o.import_materials = False; o.import_textures = False; o.skeleton = skel
    o.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
    o.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    t.options = o; AT.import_asset_tasks([t])
    trovate = [p for p in EAL.list_assets(tmp, recursive=True) if isinstance(EAL.load_asset(p), unreal.AnimSequence)]
    log(f"{nome}: {len(trovate)} animazioni importate: {[p.split('/')[-1].split('.')[0] for p in trovate]}")
    for p in trovate:
        n = p.split("/")[-1].split(".")[0]; clip = None
        for c in CLIPS:
            if n == c or n.endswith("_" + c) or n.endswith(c):
                if not clip or len(c) > len(clip): clip = c
        if not clip: continue
        for c in [clip] + ([ALIAS[clip]] if clip in ALIAS else []):
            dst = f"{dest}/A_{nome}_{c}"
            if EAL.does_asset_exist(dst): EAL.delete_asset(dst)
            EAL.duplicate_asset(p.split(".")[0], dst); log(f"  {c} <- {n}")
    if not EAL.does_asset_exist(f"{dest}/A_{nome}_Idle") and EAL.does_asset_exist(f"{dest}/A_{nome}_Roar"): EAL.duplicate_asset(f"{dest}/A_{nome}_Roar", f"{dest}/A_{nome}_Idle"); log("  Idle <- Roar (l azione attiva non viene esportata da Blender)")
    EAL.save_directory(dest, only_if_is_dirty=False)
    EAL.delete_directory(tmp)
log("FINE")
