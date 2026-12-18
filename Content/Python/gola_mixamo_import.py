"""La Gola — importa le animazioni Mixamo riadattate al corpo del giocatore (Content_Raw/Creatures/SK_Gola_Corpo_Mixamo.fbx, fatto da
Tools/Blender/mixamo_retarget.py) sullo scheletro esistente, come A_Gola_Corpo_<Nome>. Non tocca le animazioni vecchie.
Esegui: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_mixamo_import.py -unattended -nullrhi
Log con prefisso [MIXIMP]."""
import unreal, os
PROJ = unreal.SystemLibrary.get_project_directory()
FBX = os.path.join(PROJ, "Content_Raw", "Creatures", "SK_Gola_Corpo_Mixamo.fbx")
DEST = "/Game/LaGola/Creatures/Gola_Corpo"; TMP = "/Game/LaGola/_AnimTmp/Mixamo"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
def log(s): unreal.log_warning("[MIXIMP] " + s)
sk = EAL.load_asset(DEST + "/SK_Gola_Corpo_Skeleton")
if not sk or not os.path.exists(FBX):
    log("manca scheletro o fbx")
else:
    if EAL.does_directory_exist(TMP): EAL.delete_directory(TMP)
    t = unreal.AssetImportTask(); t.filename = FBX; t.destination_path = TMP; t.replace_existing = True; t.automated = True; t.save = False
    o = unreal.FbxImportUI(); o.import_mesh = False; o.import_as_skeletal = True; o.import_animations = True; o.import_materials = False; o.import_textures = False
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION); o.skeleton = sk
    o.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
    o.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    t.options = o; AT.import_asset_tasks([t])
    n = 0
    for p in EAL.list_assets(TMP, recursive=True):
        a = EAL.load_asset(p)
        if not isinstance(a, unreal.AnimSequence): continue
        base = p.split("/")[-1].split(".")[0]
        act = base.split("Armature_")[-1] if "Armature_" in base else base.split("|")[-1]
        for pre in ("SK_Gola_Corpo_Mixamo_Anim_", "SK_Gola_Corpo_Mixamo_", "Anim_"):
            if act.startswith(pre): act = act[len(pre):]
        newp = f"{DEST}/A_Gola_Corpo_{act}"
        if EAL.does_asset_exist(newp): EAL.delete_asset(newp)
        ok = EAL.rename_asset(p, newp); EAL.save_asset(newp); n += 1
        log("%s -> %s (%s)" % (base, newp, ok))
    if EAL.does_directory_exist(TMP): EAL.delete_directory(TMP)
    log("FINE: %d animazioni importate" % n)
