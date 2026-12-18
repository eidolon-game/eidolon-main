"""Abilita le particelle istanziate sul materiale additivo di La Gola."""
import unreal

PATH = "/Game/LaGola/VFX/M_VFX_Additivo"
FLAG = "used_with_instanced_static_meshes"
assets = unreal.EditorAssetLibrary
material = assets.load_asset(PATH)
if not isinstance(material, unreal.Material):
    raise RuntimeError("Creare prima M_VFX_Additivo con gola_vfx_additivo.py")
if not material.get_editor_property(FLAG):
    material.set_editor_property(FLAG, True)
    unreal.MaterialEditingLibrary.recompile_material(material)
    if not assets.save_loaded_asset(material, only_if_is_dirty=False):
        raise RuntimeError("Salvataggio del materiale additivo fallito")
if not material.get_editor_property(FLAG):
    raise RuntimeError("Il materiale non supporta le istanze")
unreal.log_warning("[GOLA_VFX] istanze attive")
