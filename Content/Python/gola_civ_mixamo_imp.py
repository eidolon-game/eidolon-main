"""(21 nov) Come gola_mh_mixamo_imp.py ma per le animazioni da cittadino (Action Adventure): A_XB_Civ*, A_XB_Roll. Log [MXI]."""
import unreal, os
def log(s): unreal.log_warning("[MXI] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
SRC = "D:/Fab_Download/Mixamo/estratti/Avventura"
DST = "/Game/LaGola/Mixamo/XBot"
AZ = {   # (21 nov) animazioni da cittadino e capriola, pacchetto Action Adventure
    "CivIdle": "idle", "CivIdle2": "idle (2)", "CivIdle3": "idle (3)", "CivIdle4": "idle (4)", "CivWalk": "walking", "CivRun": "running", "Roll": "falling to roll",
}
def opzioni(skel):
    o = unreal.FbxImportUI(); o.import_materials = False; o.import_textures = False; o.import_as_skeletal = True
    if skel:
        o.import_mesh = False; o.import_animations = True; o.skeleton = skel
        o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
        o.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
        o.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    else:
        o.import_mesh = True; o.import_animations = False
        o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    return o
def importa(fbx, dest, nome, skel):
    t = unreal.AssetImportTask(); t.filename = fbx; t.destination_path = dest; t.destination_name = nome; t.replace_existing = True; t.automated = True; t.save = True
    t.options = opzioni(skel); AT.import_asset_tasks([t]); return list(t.imported_object_paths)
try:
    # 1) il personaggio X Bot: da qui lo scheletro Mixamo
    mesh = None
    if not EAL.does_asset_exist(DST + "/SK_XBot"):
        r = importa(os.path.join(SRC, "X Bot.fbx"), DST, "SK_XBot", None); log("X Bot importato: %s" % r)
    for p in EAL.list_assets(DST, recursive=False):
        a = EAL.load_asset(p)
        if isinstance(a, unreal.SkeletalMesh): mesh = a
    skel = mesh.get_editor_property("skeleton") if mesh else None
    log("mesh %s scheletro %s" % (mesh, skel))
    # 2) le animazioni
    if skel:
        n = 0
        for azione, file in AZ.items():
            fbx = os.path.join(SRC, file + ".fbx")
            if not os.path.exists(fbx): log("manca %s" % fbx); continue
            tmp = DST + "/_tmp"
            if EAL.does_directory_exist(tmp): EAL.delete_directory(tmp)
            importa(fbx, tmp, "A_XB_" + azione, skel)
            for p in EAL.list_assets(tmp, recursive=True):
                a = EAL.load_asset(p)
                if isinstance(a, unreal.AnimSequence):
                    dest = DST + "/A_XB_" + azione
                    if EAL.does_asset_exist(dest): EAL.delete_asset(dest)
                    EAL.rename_asset(p, dest); EAL.save_asset(dest); n += 1; break
            if EAL.does_directory_exist(tmp): EAL.delete_directory(tmp)
        log("animazioni importate: %d" % n)
    log("FINE")
except Exception as e:
    import traceback; log("ERRORE %s" % traceback.format_exc())
