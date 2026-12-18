"""La Gola — M_PP_Soglia: il filtro di Soglia. La Gola ha divorato la luce della città: tutto è quasi in bianco e nero,
tranne cio che ha lo stencil personalizzato a 1 (il protagonista se non ha karma negativo, il sangue).
Negli avamposti e nel dungeon il filtro e spento (peso 0, lo decide il codice)."""
import unreal
ROOT = "/Game/LaGola"; EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
def L(*a): unreal.log_warning(" ".join(str(x) for x in a))
P = ROOT + "/PP/M_PP_Soglia"
if EAL.does_asset_exist(P):
    L("PPSOGLIA esiste gia")
else:
    mat = AT.create_asset("M_PP_Soglia", ROOT + "/PP", unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
    try: mat.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    except Exception as e: L("PPSOGLIA blendable", e)
    E = lambda cls, x, y: mel.create_material_expression(mat, cls, x, y)
    C = lambda a, ao, b, bi: mel.connect_material_expressions(a, ao, b, bi)
    col = E(unreal.MaterialExpressionSceneTexture, -900, 0); col.set_editor_property("scene_texture_id", unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    ste = E(unreal.MaterialExpressionSceneTexture, -900, 300); ste.set_editor_property("scene_texture_id", unreal.SceneTextureId.PPI_CUSTOM_STENCIL)
    rgb = E(unreal.MaterialExpressionComponentMask, -650, 0)
    for k, v in (("r", True), ("g", True), ("b", True), ("a", False)): rgb.set_editor_property(k, v)
    L("PPSOGLIA col->rgb", C(col, "Color", rgb, ""))
    des = E(unreal.MaterialExpressionDesaturation, -400, -100)
    fr = E(unreal.MaterialExpressionScalarParameter, -650, -200); fr.set_editor_property("parameter_name", "Grigio"); fr.set_editor_property("default_value", 0.94)
    L("PPSOGLIA des", C(rgb, "", des, ""), C(fr, "", des, "Fraction"))
    dk = E(unreal.MaterialExpressionMultiply, -200, -100); sc = E(unreal.MaterialExpressionConstant, -400, 80); sc.set_editor_property("r", 0.92)
    C(des, "", dk, "A"); C(sc, "", dk, "B")   # un filo più scuro: la luce se l'è mangiata la Gola
    sr = E(unreal.MaterialExpressionComponentMask, -650, 300)
    for k, v in (("r", True), ("g", False), ("b", False), ("a", False)): sr.set_editor_property(k, v)
    L("PPSOGLIA stencil", C(ste, "Color", sr, ""))
    sat = E(unreal.MaterialExpressionSaturate, -400, 300); C(sr, "", sat, "")
    lp = E(unreal.MaterialExpressionLinearInterpolate, 0, 0)
    L("PPSOGLIA lerp", C(dk, "", lp, "A"), C(rgb, "", lp, "B"), C(sat, "", lp, "Alpha"))
    L("PPSOGLIA out", mel.connect_material_property(lp, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR))
    mel.recompile_material(mat); EAL.save_asset(P); L("PPSOGLIA creato", P)
