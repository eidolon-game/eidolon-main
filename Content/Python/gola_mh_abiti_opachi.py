"""(20 nov) Materiali degli abiti MetaHuman: opachi e a due facce (la trasparenza della texture faceva vedere la pelle dagli strappi). Log [MHA]."""
import unreal
def log(s): unreal.log_warning("[MHA] " + str(s))
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
for p in EAL.list_assets("/Game/LaGola/MetaHuman/Abiti", recursive=False):
    a = EAL.load_asset(p)
    log("%s %s" % (a.get_name(), type(a).__name__))
    if isinstance(a, unreal.MaterialInstanceConstant):
        o = a.get_editor_property("base_property_overrides")
        log("  parent %s blend %s" % (a.get_editor_property("parent").get_path_name(), o.get_editor_property("blend_mode")))
        o.set_editor_property("override_blend_mode", True); o.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
        o.set_editor_property("override_two_sided", True); o.set_editor_property("two_sided", True)
        a.set_editor_property("base_property_overrides", o)
        MEL.update_material_instance(a); EAL.save_loaded_asset(a)
    elif isinstance(a, unreal.Material):
        a.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE); a.set_editor_property("two_sided", True); MEL.recompile_material(a); EAL.save_loaded_asset(a)
log("FINE")
