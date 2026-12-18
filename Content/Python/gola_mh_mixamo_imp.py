"""(20 nov) Mixamo originale per il corpo MetaHuman, passo 1: importa X Bot (scheletro Mixamo) e le animazioni del pacchetto
"Sword and Shield" estratto in D:/Fab_Download/Mixamo/estratti/Spada_Scudo, rinominate come le azioni del gioco: A_XB_<Azione>.
Passo 2: gola_mh_mixamo_rt.py le riadatta su SKM_Body. Log [MXI]."""
import unreal, os
def log(s): unreal.log_warning("[MXI] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
SRC = "D:/Fab_Download/Mixamo/estratti/Spada_Scudo"
DST = "/Game/LaGola/Mixamo/XBot"
AZ = {   # azione del gioco -> file del pacchetto
    "Idle": "sword and shield idle", "Walk": "sword and shield walk", "Run": "sword and shield run",
    "Attack": "sword and shield slash", "Attack2": "sword and shield slash (2)", "Attack3": "sword and shield slash (3)",
    "Leggero1": "sword and shield attack", "Leggero2": "sword and shield attack (2)", "Leggero3": "sword and shield attack (3)",
    "Pesante": "sword and shield slash (4)", "Squarcio": "sword and shield slash (5)", "Spezzaguardia": "sword and shield attack (4)",
    "AffondoPesante": "sword and shield attack (4)", "Rintocco": "sword and shield power up", "Mietitura": "sword and shield 180 turn",
    "Spallata": "sword and shield kick", "Picchiata": "sword and shield jump (2)",
    "Block": "sword and shield block idle", "Hurt": "sword and shield impact", "Death": "sword and shield death",
    "Cast": "sword and shield casting", "CastAOE": "sword and shield casting (2)", "Command": "sword and shield power up",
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
