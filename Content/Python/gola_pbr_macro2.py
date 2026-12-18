"""(21 nov, 2) La seconda scala della texture in M_Gola_PBR (gola_pbr_macro.py) sulle superfici a disegno regolare (ardesia, coppi, selciato)
faceva quadrettoni chiari e scuri da un metro: un tetto sembrava a scacchi. Ora il peso è un parametro "Macro" (0 di base): lo accende solo il terreno.
Log [MACRO2]."""
import unreal
def log(s): unreal.log_warning("[MACRO2] " + str(s))
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
try:
    m = unreal.load_asset("/Game/LaGola/Tex/M_Gola_PBR")
    mfin = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
    mv = MEL.get_inputs_for_material_expression(m, mfin)[0]
    lp = MEL.get_inputs_for_material_expression(m, mv)[0]
    ins = MEL.get_inputs_for_material_expression(m, lp)
    log("nodi: %s %s %s, ingressi lerp %s" % (mfin.get_class().get_name(), mv.get_class().get_name(), lp.get_class().get_name(), [i.get_class().get_name() if i else None for i in ins]))
    if not isinstance(lp, unreal.MaterialExpressionLinearInterpolate): raise Exception("struttura inattesa")
    if len(ins) > 2 and isinstance(ins[2], unreal.MaterialExpressionScalarParameter): log("gia fatto")
    else:
        p = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, -650)
        p.set_editor_property("parameter_name", "Macro"); p.set_editor_property("default_value", 0.0)
        MEL.connect_material_expressions(p, "", lp, "Alpha")
        MEL.recompile_material(m); EAL.save_loaded_asset(m); log("FATTO")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
