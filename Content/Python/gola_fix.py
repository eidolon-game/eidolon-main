import unreal
ROOT = "/Game/LaGola"; EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

# 1) rebuild master PBR with explicit sampler connections
mat = unreal.load_asset(ROOT + "/Materials/M_GolaPBR")
if mat:
    mel.delete_all_material_expressions(mat)
    tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -1000, 0)
    tile = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -1000, 200); tile.set_editor_property("parameter_name", "Tiling"); tile.set_editor_property("default_value", 1.0)
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -800, 50)
    mel.connect_material_expressions(tc, "", mul, "A"); mel.connect_material_expressions(tile, "", mul, "B")
    alb = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -500, -100); alb.set_editor_property("parameter_name", "Albedo"); alb.set_editor_property("texture", unreal.load_asset(ROOT + "/Textures/T_Pietra_Soglia_D"))
    nrm = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -500, 200); nrm.set_editor_property("parameter_name", "Normal"); nrm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); nrm.set_editor_property("texture", unreal.load_asset(ROOT + "/Textures/T_Pietra_Soglia_N"))
    rgh = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -500, 500); rgh.set_editor_property("parameter_name", "Rough"); rgh.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); rgh.set_editor_property("texture", unreal.load_asset(ROOT + "/Textures/T_Pietra_Soglia_R"))
    for s in (alb, nrm, rgh): mel.connect_material_expressions(mul, "", s, "UVs")
    tint = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -500, -300); tint.set_editor_property("parameter_name", "Tint"); tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    m2 = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -250, -150); mel.connect_material_expressions(alb, "RGB", m2, "A"); mel.connect_material_expressions(tint, "RGB", m2, "B")
    mel.connect_material_property(m2, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(nrm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rgh, "R", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(mat); EAL.save_asset(ROOT + "/Materials/M_GolaPBR"); unreal.log("M_GolaPBR rebuilt")

# 2) re-apply MI textures
for name in ["Pietra_Soglia", "Sale_Cripte", "Ossario", "Corteccia_Rovesciata", "Roccia_Bagnata", "Terra_Piazza", "Legno_Case", "Ghiaccio_Caldera"]:
    mi = unreal.load_asset(ROOT + "/Materials/MI_" + name)
    if not mi: continue
    for suf, pn in [("_D", "Albedo"), ("_N", "Normal"), ("_R", "Rough")]:
        t = unreal.load_asset(f"{ROOT}/Textures/T_{name}{suf}")
        if t: ok = mel.set_material_instance_texture_parameter_value(mi, pn, t); unreal.log(f"{name} {pn} -> {ok}")
    mel.update_material_instance(mi); EAL.save_asset(ROOT + "/Materials/MI_" + name)

# 3) showcase scale: FBX already in cm
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Showcase_"): a.set_actor_scale3d(unreal.Vector(1, 1, 1))
# 4) tiling on big surfaces via MIDs is lost on save; instead bump the Tiling scalar per MI type
for name, t in [("Terra_Piazza", 24.0), ("Pietra_Soglia", 6.0), ("Sale_Cripte", 8.0), ("Roccia_Bagnata", 8.0), ("Legno_Case", 3.0), ("Ossario", 6.0)]:
    mi = unreal.load_asset(ROOT + "/Materials/MI_" + name); mel.set_material_instance_scalar_parameter_value(mi, "Tiling", t); mel.update_material_instance(mi); EAL.save_asset(ROOT + "/Materials/MI_" + name)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(0, -4800, 1500), unreal.Rotator(0, -14, 90))
les.save_current_level(); unreal.log("gola_fix done")
