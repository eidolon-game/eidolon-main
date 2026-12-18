"""Reimporta SOLO le skeletal mesh elencate in Content_Raw/modelli_da_importare.txt (es. Gola_Corpo), senza animazioni.
Log con prefisso [MESHIMP]. Le animazioni le sistema poi gola_anim_import.py."""
import unreal, os
PROJ=unreal.SystemLibrary.get_project_directory(); RAW=os.path.join(PROJ,"Content_Raw"); ROOT="/Game/LaGola"
AT=unreal.AssetToolsHelpers.get_asset_tools(); EAL=unreal.EditorAssetLibrary
LST=os.path.join(RAW,"modelli_da_importare.txt")
names=[l.strip() for l in open(LST,encoding="utf-8").read().splitlines() if l.strip()] if os.path.exists(LST) else []
def log(s): unreal.log_warning("[MESHIMP] "+s)
for name in names:
    fbx=os.path.join(RAW,"Creatures","SK_%s.fbx"%name); dest=f"{ROOT}/Creatures/{name}"
    sk=EAL.load_asset(f"{dest}/SK_{name}_Skeleton")
    if not os.path.exists(fbx): log("manca %s"%fbx); continue
    t=unreal.AssetImportTask(); t.filename=fbx; t.destination_path=dest; t.destination_name="SK_"+name; t.replace_existing=True; t.automated=True; t.save=True
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=False; o.import_materials=True; o.import_textures=False
    o.set_editor_property("mesh_type_to_import",unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    if sk: o.skeleton=sk
    o.skeletal_mesh_import_data.set_editor_property("import_morph_targets",True)
    o.set_editor_property("create_physics_asset",False)
    t.options=o; AT.import_asset_tasks([t]); EAL.save_directory(dest); log("%s reimportato"%name)
open(LST,"w").close()
