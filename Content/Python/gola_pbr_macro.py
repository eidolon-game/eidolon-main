"""(21 nov) Anti-ripetizione in M_Gola_PBR (terreno, case, rocce: tutto ciò che passa da GcmPBR).
Brendon guarda il prato e vede mattonelle: la stessa foto ripetuta ogni 3,8 m. Qui:
 1) la stessa texture campionata una seconda volta a scala x4.7 (numero non intero: le due griglie non coincidono mai) e mescolata al 40%;
 2) una variazione di colore a scala di decine di metri (Noise procedurale, 2 livelli) tra un tono più spento e uno più caldo.
Costo: un campionamento proiettato in più e un rumore economico. Idempotente: se il nodo "MacroFatto" esiste non rifà nulla. Log [MACRO]."""
import unreal
def log(s): unreal.log_warning("[MACRO] " + str(s))
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
P = "/Game/LaGola/Tex/M_Gola_PBR"
try:
    m = unreal.load_asset(P)
    if not m: raise Exception("manca " + P)
    # trova i nodi esistenti: parametro Tex, Scala, il WorldAlignedTexture del colore e il Multiply finale del colore di base
    tex = sc = fc = mfin = None; fatto = False
    for e in MEL.get_material_expressions(m) if hasattr(MEL, "get_material_expressions") else []:
        pass
    # get_material_expressions non esiste in tutte le versioni: si passa dal nodo collegato al colore di base
    mfin = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
    log("nodo del colore di base: %s" % (mfin.get_class().get_name() if mfin else None))
    if mfin and mfin.get_editor_property("desc") == "MacroFatto": log("gia fatto"); raise SystemExit
    ins = MEL.get_inputs_for_material_expression(m, mfin) if mfin else []
    log("ingressi: %s" % [ (i.get_class().get_name() if i else None) for i in ins ])
    fc = ins[0] if ins else None          # WorldAlignedTexture (colore)
    col = ins[1] if len(ins) > 1 else None   # Color*2
    fins = MEL.get_inputs_for_material_expression(m, fc) if fc else []
    log("ingressi del proiettore: %s" % [ (i.get_class().get_name() if i else None) for i in fins ])
    tex = fins[0] if fins else None; size = fins[1] if len(fins) > 1 else None
    if not (fc and col and tex and size): raise Exception("struttura inattesa")
    WAT = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture")
    # seconda scala
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -900, -900); k.set_editor_property("r", 4.7)
    big = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -750, -900); MEL.connect_material_expressions(size, "", big, "A"); MEL.connect_material_expressions(k, "", big, "B")
    f2 = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -550, -900); f2.set_editor_property("material_function", WAT)
    MEL.connect_material_expressions(tex, "", f2, "TextureObject"); MEL.connect_material_expressions(big, "", f2, "TextureSize")
    lp = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -350, -800)
    MEL.connect_material_expressions(fc, "XYZ Texture", lp, "A"); MEL.connect_material_expressions(f2, "XYZ Texture", lp, "B")
    a = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -450, -700); a.set_editor_property("r", 0.4); MEL.connect_material_expressions(a, "", lp, "Alpha")
    # macchie di colore a grande scala
    nz = MEL.create_material_expression(m, unreal.MaterialExpressionNoise, -550, -1100)
    for kk, v in (("scale", 0.00035), ("levels", 2), ("output_min", 0.0), ("output_max", 1.0), ("quality", 1)):
        try: nz.set_editor_property(kk, v)
        except Exception as ex: log("noise %s? %s" % (kk, ex))
    c1 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -550, -1250); c1.set_editor_property("constant", unreal.LinearColor(0.78, 0.8, 0.72, 1))
    c2 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -550, -1350); c2.set_editor_property("constant", unreal.LinearColor(1.12, 1.06, 0.94, 1))
    lc = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -350, -1200)
    MEL.connect_material_expressions(c1, "", lc, "A"); MEL.connect_material_expressions(c2, "", lc, "B"); MEL.connect_material_expressions(nz, "", lc, "Alpha")
    mv = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, -900); MEL.connect_material_expressions(lp, "", mv, "A"); MEL.connect_material_expressions(lc, "", mv, "B")
    # ricollega il Multiply finale: A = colore mescolato e macchiato, B = Color*2
    MEL.connect_material_expressions(mv, "", mfin, "A")
    mfin.set_editor_property("desc", "MacroFatto")
    MEL.recompile_material(m); EAL.save_loaded_asset(m); log("FATTO")
except SystemExit: pass
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
