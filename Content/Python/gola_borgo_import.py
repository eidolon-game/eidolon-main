"""Importa le case del borgo e la natura (kit Quaternius, CC0) da Content_Raw/Borgo come static mesh in /Game/LaGola/Env.
Gira solo se Content_Raw/borgo_da_importare.txt non è vuoto. Log con prefisso [BORGOIMP]."""
import unreal, os, glob
PROJ = unreal.SystemLibrary.get_project_directory(); RAW = os.path.join(PROJ, "Content_Raw"); SRC = os.path.join(RAW, "Borgo")
FLAG = os.path.join(RAW, "borgo_da_importare.txt"); DEST = "/Game/LaGola/Env"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
def log(s): unreal.log_warning("[BORGOIMP] " + s)
if os.path.exists(FLAG) and os.path.getsize(FLAG) > 0:
    ZIP = os.path.join(RAW, "Borgo.zip")
    if os.path.exists(ZIP):   # i modelli arrivano compressi dal cloud: si scompattano qui
        import zipfile; os.makedirs(SRC, exist_ok=True); zipfile.ZipFile(ZIP).extractall(SRC); log("scompattato Borgo.zip")
    tasks = []
    for fbx in sorted(glob.glob(os.path.join(SRC, "SM_*.fbx"))):
        name = os.path.splitext(os.path.basename(fbx))[0]
        t = unreal.AssetImportTask(); t.filename = fbx; t.destination_path = DEST; t.destination_name = name; t.replace_existing = True; t.automated = True; t.save = True
        o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_animations = False; o.import_materials = True; o.import_textures = True
        o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
        sm = o.static_mesh_import_data; sm.set_editor_property("combine_meshes", True); sm.set_editor_property("auto_generate_collision", not name.startswith("SM_Natura_Grass") and not name.startswith("SM_Natura_Flower"))
        sm.set_editor_property("generate_lightmap_u_vs", False)
        t.options = o; tasks.append(t)
    AT.import_asset_tasks(tasks)
    ok = 0
    for t in tasks:
        if t.imported_object_paths: ok += 1
        else: log("non importato: " + t.filename)
    EAL.save_directory(DEST); log("importati %d / %d" % (ok, len(tasks)))
    open(FLAG, "w").close()
else:
    log("niente da importare")
