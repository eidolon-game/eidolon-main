"""(24 nov) PROTAGONISTA: importa i pezzi di Content_Raw/Protagonista (Tools/Blender/protagonista_esporta.py) sullo scheletro SK_Gola_Corpo_Skeleton,
le texture (pelli, occhi, capelli, vestiti) e crea i materiali M_PG_* e le istanze. Log [PGIMP]."""
import unreal, os, json, glob
RAW = "D:/LaGola/Content_Raw/Protagonista"; DST = "/Game/LaGola/Protagonista"; TEX = DST + "/Tex"; MATD = DST + "/Mat"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
def log(s): unreal.log_warning("[PGIMP] " + str(s))
SK = EAL.load_asset("/Game/LaGola/Creatures/Gola_Corpo/SK_Gola_Corpo_Skeleton")
SKIN = "D:/Fab_Download/MakeHuman/mpfb_data/data/skins/"; OCC = "D:/Fab_Download/MakeHuman/mpfb_data/data/eyes/materials/"
PELLI = {"M_Giovane": "young_caucasian_male2", "M_Adulto": "middleage_caucasian_male", "M_Anziano": "old_caucasian_male", "M_Africano": "young_african_male", "M_Asiatico": "young_asian_male",
         "M_Lentiggini": "toigo_light_skin_male_freckles", "M_Rosso": "toigo_light_skin_male_ginger", "M_Tatuato": "rehmanpolanski_skin_viking_tattoos", "M_Aksel": "mindfront_aksel_skin",
         "F_Giovane": "young_caucasian_female2", "F_Adulta": "middleage_caucasian_female", "F_Anziana": "old_caucasian_female", "F_Africana": "young_african_female", "F_Asiatica": "young_asian_female",
         "F_Lentiggini": "toigo_light_skin_female_freckles", "F_Rossa": "toigo_light_skin_female_ginger", "F_Chiara": "skalldyrssuppe_creamy_female",
         "X_Pallido": "reizibarrientos_white_walker_skin", "X_Orco": "sonntag78_orkifyheadtarget_custom_skin"}
def tex(f, nome, normale=False, masch=False):
    p = TEX + "/" + nome
    if not EAL.does_asset_exist(p):
        t = unreal.AssetImportTask(); t.filename = f; t.destination_path = TEX; t.destination_name = nome; t.automated = True; t.replace_existing = True; t.save = True; AT.import_asset_tasks([t])
    a = EAL.load_asset(p)
    if isinstance(a, unreal.Texture2D):
        a.set_editor_property("max_texture_size", 2048); a.set_editor_property("never_stream", True)   # in streaming restavano ai livelli bassi: capelli e barbe piatti
        if normale: a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("srgb", False)
        EAL.save_loaded_asset(a)
    else: log("texture mancata " + f)
    return a
def diffusa(d):
    g = [x for x in glob.glob(SKIN + d + "/*.png") if "thumb" not in x and "NRM" not in x and "NORMAL" not in x and "SPEC" not in x]
    return g[0] if g else None
def nuovo(nome):
    p = MATD + "/" + nome
    if EAL.does_asset_exist(p): m = EAL.load_asset(p); MEL.delete_all_material_expressions(m); return m
    return AT.create_asset(nome, MATD, unreal.Material, unreal.MaterialFactoryNew())
E = unreal
def ex(m, c, x, y): return MEL.create_material_expression(m, c, x, y)
def par_tex(m, n, d, x, y, normale=False):
    t = ex(m, E.MaterialExpressionTextureSampleParameter2D, x, y); t.set_editor_property("parameter_name", n)
    if d: t.set_editor_property("texture", d)
    if normale: t.set_editor_property("sampler_type", E.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    return t
def par_v(m, n, c, x, y):
    t = ex(m, E.MaterialExpressionVectorParameter, x, y); t.set_editor_property("parameter_name", n); t.set_editor_property("default_value", E.LinearColor(*c)); return t
def par_s(m, n, v, x, y):
    t = ex(m, E.MaterialExpressionScalarParameter, x, y); t.set_editor_property("parameter_name", n); t.set_editor_property("default_value", v); return t
def mul(m, a, ao, b, bo, x, y):
    k = ex(m, E.MaterialExpressionMultiply, x, y); MEL.connect_material_expressions(a, ao, k, "A"); MEL.connect_material_expressions(b, bo, k, "B"); return k
def fine(m, masch=False):
    for u in (E.MaterialUsage.MATUSAGE_SKELETAL_MESH, E.MaterialUsage.MATUSAGE_MORPH_TARGETS): MEL.set_material_usage(m, u)
    MEL.recompile_material(m); EAL.save_loaded_asset(m)
MP = E.MaterialProperty
try:
    base = tex(diffusa("middleage_caucasian_male"), "T_PG_Pelle_M_Adulto")
    # PELLE
    m = nuovo("M_PG_Pelle"); m.set_editor_property("shading_model", E.MaterialShadingModel.MSM_PREINTEGRATED_SKIN)
    t = par_tex(m, "Pelle", base, -900, 0); tin = par_v(m, "Tinta", (1, 1, 1, 1), -900, 300); k = mul(m, t, "RGB", tin, "", -500, 100)
    MEL.connect_material_property(k, "", MP.MP_BASE_COLOR); MEL.connect_material_property(par_s(m, "Ruvida", 0.52, -500, 300), "", MP.MP_ROUGHNESS); MEL.connect_material_property(par_s(m, "Lucida", 0.38, -500, 400), "", MP.MP_SPECULAR)
    MEL.connect_material_property(par_v(m, "Sangue", (0.12, 0.04, 0.025, 1), -500, 500), "", MP.MP_SUBSURFACE_COLOR); MEL.connect_material_property(par_s(m, "Trasp", 0.28, -500, 650), "", MP.MP_OPACITY)
    fine(m)
    # CAPELLI e ciglia: grigi per la tinta, mascherati
    m = nuovo("M_PG_Capelli"); m.set_editor_property("blend_mode", E.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided", True); m.set_editor_property("opacity_mask_clip_value", 0.33); m.set_editor_property("dithered_lod_transition", False)
    t = par_tex(m, "Capelli", None, -1200, 0); ds = ex(m, E.MaterialExpressionDesaturation, -900, 0); MEL.connect_material_expressions(t, "RGB", ds, ""); MEL.connect_material_expressions(par_s(m, "Grigio", 1.0, -1100, 250), "", ds, "Fraction")
    f1 = mul(m, ds, "", par_s(m, "Forza", 1.6, -900, 420), "", -750, 60); ag = ex(m, E.MaterialExpressionAdd, -600, 60); MEL.connect_material_expressions(f1, "", ag, "A"); MEL.connect_material_expressions(par_s(m, "Base", 0.1, -750, 250), "", ag, "B"); k2 = mul(m, ag, "", par_v(m, "Tinta", (0.25, 0.16, 0.1, 1), -900, 250), "", -400, 100)
    MEL.connect_material_property(k2, "", MP.MP_BASE_COLOR); MEL.connect_material_property(t, "A", MP.MP_OPACITY_MASK)
    MEL.connect_material_property(par_s(m, "Ruvida", 0.64, -400, 300), "", MP.MP_ROUGHNESS); MEL.connect_material_property(par_s(m, "Lucida", 0.12, -400, 400), "", MP.MP_SPECULAR); fine(m)
    # STOFFA
    m = nuovo("M_PG_Stoffa"); m.set_editor_property("two_sided", True)
    t = par_tex(m, "Stoffa", None, -1200, 0); ds = ex(m, E.MaterialExpressionDesaturation, -900, 0); MEL.connect_material_expressions(t, "RGB", ds, ""); MEL.connect_material_expressions(par_s(m, "Grigio", 0.0, -1100, 250), "", ds, "Fraction")
    k = mul(m, ds, "", par_v(m, "Tinta", (1, 1, 1, 1), -900, 250), "", -500, 100)
    MEL.connect_material_property(k, "", MP.MP_BASE_COLOR); MEL.connect_material_property(par_s(m, "Ruvida", 0.78, -500, 300), "", MP.MP_ROUGHNESS); MEL.connect_material_property(par_s(m, "Lucida", 0.3, -500, 400), "", MP.MP_SPECULAR)
    n = par_tex(m, "Normale", EAL.load_asset("/Engine/EngineMaterials/BaseFlattenNormalMap"), -900, 500, True); MEL.connect_material_property(n, "RGB", MP.MP_NORMAL); fine(m)
    # OCCHI
    m = nuovo("M_PG_Occhi"); t = par_tex(m, "Occhi", tex(OCC + "brown_eye.png", "T_PG_Occhi_brown"), -700, 0); k = mul(m, t, "RGB", par_v(m, "Tinta", (1, 1, 1, 1), -700, 300), "", -400, 0)
    MEL.connect_material_property(k, "", MP.MP_BASE_COLOR); MEL.connect_material_property(par_s(m, "Ruvida", 0.12, -400, 300), "", MP.MP_ROUGHNESS); fine(m)
    for n, d in PELLI.items():
        f = diffusa(d); tex(f, "T_PG_Pelle_" + n) if f else log("pelle mancante " + d)
    for c in ("blue", "bluegreen", "brown", "brownlight", "deepblue", "green", "grey", "ice", "lightblue"): tex(OCC + c + "_eye.png", "T_PG_Occhi_" + c)
    T = json.load(open(RAW + "/texture.json"))
    def istanza(nome, padre, tpar, fd, fn=None):
        p = MATD + "/MI" + nome[1:]
        mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI" + nome[1:], MATD, E.MaterialInstanceConstant, E.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, EAL.load_asset(MATD + "/" + padre))
        if fd and os.path.exists(fd): MEL.set_material_instance_texture_parameter_value(mi, tpar, tex(fd, "T" + nome[1:]))
        if fn and os.path.exists(fn): MEL.set_material_instance_texture_parameter_value(mi, "Normale", tex(fn, "T" + nome[1:] + "_N", True))
        EAL.save_loaded_asset(mi); return mi
    MI = {"M_PG_Pelle": EAL.load_asset(MATD + "/M_PG_Pelle"), "M_PG_Occhi": EAL.load_asset(MATD + "/M_PG_Occhi")}
    for n, d in T.items():
        k = n.split("_")[2]; pd = "M_PG_Capelli" if k in ("Ciglia", "Sopr", "Cap", "Barba") else "M_PG_Stoffa"
        MI[n] = istanza(n, pd, "Capelli" if pd.endswith("Capelli") else "Stoffa", d.get("diffuseTexture"), d.get("normalmapTexture") if pd.endswith("Stoffa") else None)
    log("materiali %d" % len(MI))
    for f in sorted(glob.glob(RAW + "/*.fbx")):
        nome = os.path.splitext(os.path.basename(f))[0]
        if EAL.does_asset_exist(DST + "/" + nome): EAL.delete_asset(DST + "/" + nome)
        t = E.AssetImportTask(); t.filename = f; t.destination_path = DST; t.destination_name = nome; t.replace_existing = True; t.automated = True; t.save = True
        o = E.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.import_animations = False; o.import_materials = False; o.import_textures = False
        o.set_editor_property("mesh_type_to_import", E.FBXImportType.FBXIT_SKELETAL_MESH); o.skeleton = SK
        o.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True); o.skeletal_mesh_import_data.set_editor_property("convert_scene_unit", True); o.skeletal_mesh_import_data.set_editor_property("normal_import_method", E.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); o.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False); o.set_editor_property("create_physics_asset", False)
        t.options = o; AT.import_asset_tasks([t]); a = EAL.load_asset(DST + "/" + nome)
        if not isinstance(a, E.SkeletalMesh): log("NON importato " + nome); continue
        ms = a.get_editor_property("materials"); out = []
        for s in ms:
            sn = str(s.get_editor_property("material_slot_name")); sn2 = str(s.get_editor_property("imported_material_slot_name")); mi = MI.get(sn) or MI.get(sn2)
            if not mi: log("%s: slot %s senza materiale" % (nome, sn))
            s.set_editor_property("material_interface", mi); out.append(s)
        a.set_editor_property("materials", out); EAL.save_loaded_asset(a)
        log("%s: %d morph, %d slot, scheletro %s" % (nome, len(a.get_all_morph_target_names()) if hasattr(a, "get_all_morph_target_names") else -1, len(out), a.get_editor_property("skeleton").get_name()))
    log("FINE")
except Exception:
    import traceback; log("ERRORE " + traceback.format_exc())
