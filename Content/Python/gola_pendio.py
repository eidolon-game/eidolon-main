"""(21 nov) M_Gola_Pendio: prato dove il terreno è dolce, roccia dove è ripido (come i paesaggi veri e gli open world).
Le montagne attorno a Soglia erano tutte roccia beige con quattro alberi. Due set di texture Poly Haven proiettati nel mondo (A = prato, B = roccia),
mescolati con la pendenza (normale del vertice in Z) e un rumore che rompe il confine. Parametri: TexA NorA ArmA ScalaA ColorA, TexB NorB ArmB ScalaB ColorB.
Usato da GcmPendio (GolaCittaMateriali.cpp). Log [PENDIO]."""
import unreal
def log(s): unreal.log_warning("[PENDIO] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
P = "/Game/LaGola/Tex/M_Gola_Pendio"; DT = "/Game/LaGola/Tex/PH2"
WAT = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture")
WAN = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedNormal")
def texobj(m, nome, x, y, default, tipo):
    o = MEL.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, x, y)
    o.set_editor_property("parameter_name", nome); o.set_editor_property("sampler_type", tipo); o.set_editor_property("texture", default); return o
def scalare(m, nome, v, x, y):
    s = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y); s.set_editor_property("parameter_name", nome); s.set_editor_property("default_value", v); return s
def set_di(m, suf, x, y, ids):
    c0 = unreal.load_asset(DT + "/T_PH2_%s_C" % ids); n0 = unreal.load_asset(DT + "/T_PH2_%s_N" % ids); a0 = unreal.load_asset(DT + "/T_PH2_%s_ARM" % ids)
    tc = texobj(m, "Tex" + suf, x, y, c0, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    tn = texobj(m, "Nor" + suf, x, y + 200, n0, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    ta = texobj(m, "Arm" + suf, x, y + 400, a0, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    sc = scalare(m, "Scala" + suf, 400.0, x, y + 600)
    v3 = MEL.create_material_expression(m, unreal.MaterialExpressionAppendVector, x + 150, y + 600); MEL.connect_material_expressions(sc, "", v3, "A"); MEL.connect_material_expressions(sc, "", v3, "B")
    v4 = MEL.create_material_expression(m, unreal.MaterialExpressionAppendVector, x + 250, y + 600); MEL.connect_material_expressions(v3, "", v4, "A"); MEL.connect_material_expressions(sc, "", v4, "B")
    def pr(fn, obj, yy):
        f = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, x + 400, yy); f.set_editor_property("material_function", fn)
        MEL.connect_material_expressions(obj, "", f, "TextureObject"); MEL.connect_material_expressions(v4, "", f, "TextureSize"); return f
    fc = pr(WAT, tc, y); fn = pr(WAN, tn, y + 200); fa = pr(WAT, ta, y + 400)
    col = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x + 400, y - 150); col.set_editor_property("parameter_name", "Color" + suf); col.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mc = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, x + 650, y); MEL.connect_material_expressions(fc, "XYZ Texture", mc, "A"); MEL.connect_material_expressions(col, "", mc, "B")
    return mc, fn, fa
try:
    if EAL.does_asset_exist(P): EAL.delete_asset(P)
    m = AT.create_asset("M_Gola_Pendio", "/Game/LaGola/Tex", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("tangent_space_normal", False)
    m.set_editor_property("used_with_instanced_static_meshes", True)
    ca, na, aa = set_di(m, "A", -2200, -900, "aerial_grass_rock")
    cb, nb, ab = set_di(m, "B", -2200, 300, "rock_wall_10")
    # alpha: 1 = prato. Pendenza dalla normale del vertice (Z) + rumore che frastaglia il confine
    vn = MEL.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1200, 1300)
    mz = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1050, 1300); mz.set_editor_property("r", False); mz.set_editor_property("g", False); mz.set_editor_property("b", True)
    MEL.connect_material_expressions(vn, "", mz, "")
    nz = MEL.create_material_expression(m, unreal.MaterialExpressionNoise, -1200, 1450)
    for kk, v in (("scale", 0.002), ("levels", 2), ("output_min", -0.12), ("output_max", 0.12)):
        try: nz.set_editor_property(kk, v)
        except Exception as ex: log("noise %s? %s" % (kk, ex))
    ad = MEL.create_material_expression(m, unreal.MaterialExpressionAdd, -900, 1350); MEL.connect_material_expressions(mz, "", ad, "A"); MEL.connect_material_expressions(nz, "", ad, "B")
    soglia = scalare(m, "Soglia", 0.78, -1050, 1600)
    sb = MEL.create_material_expression(m, unreal.MaterialExpressionSubtract, -750, 1400); MEL.connect_material_expressions(ad, "", sb, "A"); MEL.connect_material_expressions(soglia, "", sb, "B")
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -750, 1550); k.set_editor_property("r", 9.0)
    ml = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -600, 1400); MEL.connect_material_expressions(sb, "", ml, "A"); MEL.connect_material_expressions(k, "", ml, "B")
    al = MEL.create_material_expression(m, unreal.MaterialExpressionSaturate, -450, 1400); MEL.connect_material_expressions(ml, "", al, "")
    def mix(a, b, outa, outb, y):
        l = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -300, y)
        MEL.connect_material_expressions(b, outb, l, "A"); MEL.connect_material_expressions(a, outa, l, "B"); MEL.connect_material_expressions(al, "", l, "Alpha"); return l
    bc = mix(ca, cb, "", "", -400); MEL.connect_material_property(bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
    nn = mix(na, nb, "XYZ Texture", "XYZ Texture", 0); MEL.connect_material_property(nn, "", unreal.MaterialProperty.MP_NORMAL)
    ar = mix(aa, ab, "XYZ Texture", "XYZ Texture", 400)
    mr = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -100, 400); mr.set_editor_property("r", True); mr.set_editor_property("g", False); mr.set_editor_property("b", False); MEL.connect_material_expressions(ar, "", mr, "")
    mg = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -100, 520); mg.set_editor_property("r", False); mg.set_editor_property("g", True); mg.set_editor_property("b", False); MEL.connect_material_expressions(ar, "", mg, "")
    MEL.connect_material_property(mr, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION); MEL.connect_material_property(mg, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); log("FATTO")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
