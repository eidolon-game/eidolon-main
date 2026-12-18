"""La Gola - materiale ADDITIVO per gli effetti (13 nov).
I materiali M_VFX_* importati da Blender sono opachi e senza emissione: nel collaudo fendenti, onde d'urto e anelli
apparivano come lastre BIANCHE piene. Questo crea /Game/LaGola/VFX/M_VFX_Additivo: unlit, additivo, a due facce,
Emissive = Colore * Forza * Dissolvenza (parametri), da usare con istanze dinamiche dal codice (SpawnVFX).
Non tocca i materiali esistenti."""
import unreal
EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
P = "/Game/LaGola/VFX/M_VFX_Additivo"
def log(*a): unreal.log_warning(" ".join(str(x) for x in ("VFXADD",) + a))
if EAL.does_asset_exist(P):
    log("esiste gia", P)
else:
    m = AT.create_asset("M_VFX_Additivo", "/Game/LaGola/VFX", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    for prop in ("used_with_static_lighting",):
        try: m.set_editor_property(prop, False)
        except Exception: pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 0)
    col.set_editor_property("parameter_name", "Colore"); col.set_editor_property("default_value", unreal.LinearColor(1.0, 0.6, 0.3, 1.0))
    forza = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 200)
    forza.set_editor_property("parameter_name", "Forza"); forza.set_editor_property("default_value", 3.0)
    dis = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, 320)
    dis.set_editor_property("parameter_name", "Dissolvenza"); dis.set_editor_property("default_value", 1.0)
    # bordi morbidi: piu luminoso dove la superficie guarda la camera (Fresnel invertito), cosi le lame non sono lastre piatte
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 440)
    inv = mel.create_material_expression(m, unreal.MaterialExpressionOneMinus, -500, 440)
    mel.connect_material_expressions(fr, "", inv, "")
    m1 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, 0)
    mel.connect_material_expressions(col, "", m1, "A"); mel.connect_material_expressions(forza, "", m1, "B")
    m2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 100)
    mel.connect_material_expressions(m1, "", m2, "A"); mel.connect_material_expressions(dis, "", m2, "B")
    m3 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -100, 200)
    mel.connect_material_expressions(m2, "", m3, "A"); mel.connect_material_expressions(inv, "", m3, "B")
    mel.connect_material_property(m3, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m); EAL.save_asset(P); log("creato", P)
