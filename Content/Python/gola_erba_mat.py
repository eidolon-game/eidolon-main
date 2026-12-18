"""(21 nov) Materiale dell'erba viva (GolaErba.cpp): le texture dei ciuffi Poly Haven grass_medium_01 in un materiale nostro.
Il materiale importato rendeva i ciuffi quasi neri. Qui: Masked a due facce, Two Sided Foliage (la luce passa dalle foglie),
colore spinto verso un verde vivo e variato ciuffo per ciuffo (PerInstanceRandom: verde fresco / verde-giallo secco), punte più chiare.
Log [ERBA]."""
import unreal
def log(s): unreal.log_warning("[ERBA] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
SM = "/Game/LaGola/PH/grass_medium_01/grass_medium_01_2k/StaticMeshes/grass_medium_01_small_a_LOD0"
DST = "/Game/LaGola/Natura/Mat"; NOME = "M_Gola_Erba"
def tipo(t):
    cs = t.get_editor_property("compression_settings")
    if cs == unreal.TextureCompressionSettings.TC_NORMALMAP: return unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
    if cs == unreal.TextureCompressionSettings.TC_MASKS: return unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
    return unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if t.get_editor_property("srgb") else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
try:
    sm = EAL.load_asset(SM); mi = sm.get_material(0); log("materiale originale %s" % mi.get_path_name())
    tx = {}
    for tv in mi.get_editor_property("texture_parameter_values"):
        t = tv.get_editor_property("parameter_value"); n = str(tv.get_editor_property("parameter_info").get_editor_property("name")).lower()
        if not t: continue
        tn = t.get_name().lower(); log("  parametro %s -> %s" % (n, t.get_name()))
        k = "c" if ("diff" in tn or "basecolor" in n or "albedo" in n or "color" in n) else "n" if ("nor" in tn or "normal" in n) else None
        if k and k not in tx: tx[k] = t
    if "c" not in tx: raise Exception("niente texture di colore")
    path = DST + "/" + NOME
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    m = AT.create_asset(NOME, DST, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_instanced_static_meshes", True)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided", True)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property("opacity_mask_clip_value", 0.4)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, -200); c.set_editor_property("texture", tx["c"]); c.set_editor_property("sampler_type", tipo(tx["c"]))
    # colore: luminanza della foto x tinta (verde fresco <-> verde-giallo), variata per ciuffo
    ds = MEL.create_material_expression(m, unreal.MaterialExpressionDesaturation, -700, -300); MEL.connect_material_expressions(c, "RGB", ds, "")
    pr = MEL.create_material_expression(m, unreal.MaterialExpressionPerInstanceRandom, -900, -500)
    t1 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -900, -650); t1.set_editor_property("constant", unreal.LinearColor(0.32, 0.66, 0.14, 1))
    t2 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -900, -760); t2.set_editor_property("constant", unreal.LinearColor(0.62, 0.68, 0.25, 1))
    lt = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -650, -650)
    MEL.connect_material_expressions(t1, "", lt, "A"); MEL.connect_material_expressions(t2, "", lt, "B"); MEL.connect_material_expressions(pr, "", lt, "Alpha")
    k2 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, -420); k2.set_editor_property("r", 1.8)
    m1 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -500, -350); MEL.connect_material_expressions(ds, "", m1, "A"); MEL.connect_material_expressions(k2, "", m1, "B")
    fl = MEL.create_material_expression(m, unreal.MaterialExpressionAdd, -420, -350); kf = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -500, -300); kf.set_editor_property("r", 0.15)   # le parti scure della foto non diventano nere
    MEL.connect_material_expressions(m1, "", fl, "A"); MEL.connect_material_expressions(kf, "", fl, "B")
    m2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, -450); MEL.connect_material_expressions(fl, "", m2, "A"); MEL.connect_material_expressions(lt, "", m2, "B")
    MEL.connect_material_property(m2, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(c, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    ss = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, -250); k3 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -350, -200); k3.set_editor_property("r", 0.7)
    MEL.connect_material_expressions(m2, "", ss, "A"); MEL.connect_material_expressions(k3, "", ss, "B"); MEL.connect_material_property(ss, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    sp = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 80); sp.set_editor_property("r", 0.05); MEL.connect_material_property(sp, "", unreal.MaterialProperty.MP_SPECULAR)   # di taglio, con le normali in su, l erba rifletteva il cielo (grigio-blu)
    ro = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 0); ro.set_editor_property("r", 0.75); MEL.connect_material_property(ro, "", unreal.MaterialProperty.MP_ROUGHNESS)
    # normali verso l alto nel mondo (trucco classico dei prati): l erba prende la luce come il terreno; con la mappa delle normali OpenGL i fili erano grigio-blu di cielo
    m.set_editor_property("tangent_space_normal", False)
    up = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -350, 150); up.set_editor_property("constant", unreal.LinearColor(0, 0, 1, 1)); MEL.connect_material_property(up, "", unreal.MaterialProperty.MP_NORMAL)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); log("FATTO %s, texture %s" % (path, {k: v.get_name() for k, v in tx.items()}))
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
