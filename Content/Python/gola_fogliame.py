"""(21 nov) Materiali veri per gli alberi Poly Haven (Nanite): uno per sezione, con le texture dentro (niente texture predefinite di tipo sbagliato:
la prima versione non compilava e Unreal usava il materiale di riserva). Aghi e foglie: Masked, due facce, Two Sided Foliage. Corteccia: opaca.
Flag per istanze e Nanite. Uso: per ogni mesh in /Game/LaGola/Natura. Log [FOG]."""
import unreal
def log(s): unreal.log_warning("[FOG] " + str(s))
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
P = "/Game/LaGola/Natura"
def tipo(t):
    cs = t.get_editor_property("compression_settings")
    if cs == unreal.TextureCompressionSettings.TC_NORMALMAP: return unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
    if cs == unreal.TextureCompressionSettings.TC_MASKS: return unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
    return unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if t.get_editor_property("srgb") else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
def textures_di(mi):
    out = {}
    try:
        for tv in mi.get_editor_property("texture_parameter_values"):
            t = tv.get_editor_property("parameter_value"); n = str(tv.get_editor_property("parameter_info").get_editor_property("name")).lower()
            if not t: continue
            tn = t.get_name().lower()
            k = "c" if ("diff" in tn or "basecolor" in n or "albedo" in n) else "n" if ("nor" in tn or "normal" in n) else "arm" if ("arm" in tn or "rough" in n or "metal" in n or "occlusion" in n) else None
            if k and k not in out: out[k] = t
    except Exception as e: log("parametri? %s" % e)
    return out
def crea(nome, tx, foglie):
    path = P + "/Mat/" + nome
    if EAL.does_asset_exist(path): EAL.delete_asset(path)
    m = AT.create_asset(nome, P + "/Mat", unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_instanced_static_meshes", True)
    try: m.set_editor_property("used_with_nanite", True)
    except Exception: pass
    if foglie:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided", True)
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property("opacity_mask_clip_value", 0.45)
    y = -300; nodi = {}
    for k in ("c", "n", "arm"):
        if k not in tx: continue
        nd = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -700, y); nd.set_editor_property("texture", tx[k]); nd.set_editor_property("sampler_type", tipo(tx[k])); nodi[k] = nd; y += 300
    if "c" in nodi:
        MEL.connect_material_property(nodi["c"], "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
        if foglie:
            MEL.connect_material_property(nodi["c"], "A", unreal.MaterialProperty.MP_OPACITY_MASK)
            sss = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 0); k3 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -550, 60)
            k3.set_editor_property("constant", unreal.LinearColor(0.4, 0.5, 0.22, 1)); MEL.connect_material_expressions(nodi["c"], "RGB", sss, "A"); MEL.connect_material_expressions(k3, "", sss, "B")
            MEL.connect_material_property(sss, "", unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    if "n" in nodi: MEL.connect_material_property(nodi["n"], "RGB", unreal.MaterialProperty.MP_NORMAL)
    if "arm" in nodi:
        MEL.connect_material_property(nodi["arm"], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION); MEL.connect_material_property(nodi["arm"], "G", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); return m
try:
    for p in EAL.list_assets(P, recursive=True):
        sm = EAL.load_asset(p)
        if not isinstance(sm, unreal.StaticMesh): continue
        mats = sm.get_editor_property("static_materials")
        for i, s in enumerate(mats):
            mi = s.get_editor_property("material_interface"); nm = str(s.get_editor_property("material_slot_name"))
            if not mi or mi.get_path_name().startswith(P + "/Mat/"): continue
            tx = textures_di(mi); foglie = any(w in nm.lower() for w in ("twig", "leaf", "leaves", "needle", "foliage", "impostore"))
            nuovo = crea("M_" + sm.get_name() + "_" + nm, tx, foglie); sm.set_material(i, nuovo)
            log("%s slot %d %s: %s, texture %s" % (sm.get_name(), i, nm, "fogliame" if foglie else "opaco", {k: v.get_name() for k, v in tx.items()}))
        EAL.save_loaded_asset(sm)
    log("FINE")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
