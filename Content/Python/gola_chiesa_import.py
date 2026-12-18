# (15 nov) importa la CHIESA della Fiamma Vigile (Tools\Blender\chiesa.py -> Content_Raw\Env\SM_Soglia_Chiesa.fbx) in /Game/LaGola/Env
import unreal
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
t = unreal.AssetImportTask(); t.filename = r"D:\LaGola\Content_Raw\Env\SM_Soglia_Chiesa.fbx"; t.destination_path = "/Game/LaGola/Env"
t.replace_existing = True; t.automated = True; t.save = True
o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = True; o.import_textures = False
o.static_mesh_import_data.set_editor_property("combine_meshes", True); o.static_mesh_import_data.set_editor_property("auto_generate_collision", True)
o.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", False)
t.options = o
AT.import_asset_tasks([t])
P = "/Game/LaGola/Env/SM_Soglia_Chiesa"
m = EAL.load_asset(P)
if m:
    mats = [s.material_slot_name for s in m.static_materials]
    unreal.log_warning("[CHIESA] importata, materiali: " + ", ".join(str(x) for x in mats))
    for s in m.static_materials:
        mi = s.material_interface
        while isinstance(mi, unreal.MaterialInstance): mi = mi.get_editor_property("parent")
        if isinstance(mi, unreal.Material) and not mi.get_editor_property("used_with_instanced_static_meshes"):
            mi.set_editor_property("used_with_instanced_static_meshes", True); unreal.MaterialEditingLibrary.recompile_material(mi); EAL.save_asset(mi.get_path_name())
else:
    unreal.log_warning("[CHIESA] import FALLITO; oggetti: " + ", ".join(t.imported_object_paths))
# vetro piombato: istanza scura nuova (il materiale importato la prima volta aveva un bagliore e in gioco sembrava un pannello chiaro)
if m:
    VP = "/Game/LaGola/Env/MI_Chiesa_Vetro"
    if not EAL.does_asset_exist(VP):
        mi = AT.create_asset("MI_Chiesa_Vetro", "/Game/LaGola/Env", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", EAL.load_asset("/Engine/BasicShapes/BasicShapeMaterial"))
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(0.015, 0.016, 0.02, 1)); EAL.save_asset(VP)
    mi = EAL.load_asset(VP)
    for i, s in enumerate(m.static_materials):
        if "Vetro" in str(s.material_slot_name): m.set_material(i, mi)
    EAL.save_asset(P); unreal.log_warning("[CHIESA] vetro scuro applicato")
