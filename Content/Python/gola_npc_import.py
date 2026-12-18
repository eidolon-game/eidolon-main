import unreal, os, json
RAW = os.path.join(unreal.SystemLibrary.get_project_directory(), "Content_Raw", "NPC")
DEST = "/Game/LaGola/NPC/Umani"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
SKEL = DEST + "/SK_Gola_Umano_Skeleton"          # scheletro condiviso da TUTTI i corpi
indice = json.load(open(os.path.join(RAW, "npc_indice.json"), encoding="utf-8"))
for k, tipo in enumerate(indice["tipi"]):
    t = unreal.AssetImportTask(); t.filename = tipo["fbx"]; t.destination_path = DEST
    t.replace_existing = True; t.automated = True; t.save = True
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True
    o.import_animations = False; o.import_materials = True; o.import_textures = True
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    o.set_editor_property("create_physics_asset", k == 0)
    o.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True)   # <- le shape key
    o.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False)
    if EAL.does_asset_exist(SKEL):
        o.set_editor_property("skeleton", EAL.load_asset(SKEL))                   # riusa lo scheletro
    t.options = o
    AT.import_asset_tasks([t])
    if k == 0:   # il primo import crea SK_<nome>_Skeleton: rinominarlo nello scheletro condiviso
        src = DEST + "/" + os.path.splitext(os.path.basename(tipo["fbx"]))[0] + "_Skeleton"
        if EAL.does_asset_exist(src) and not EAL.does_asset_exist(SKEL): EAL.rename_asset(src, SKEL)
# (13 nov) controllo: altezza e numero di morph di ogni corpo importato
for a in EAL.list_assets(DEST, recursive=False, include_folder=False):
    m = unreal.load_asset(a)
    if isinstance(m, unreal.SkeletalMesh):
        b = m.get_bounds(); unreal.log_warning("[NPCIMP] %s alto %.0f cm, morph %d" % (m.get_name(), b.box_extent.z * 2, len(m.get_editor_property("morph_targets") or [])))
unreal.log_warning("[NPCIMP] FINE")
