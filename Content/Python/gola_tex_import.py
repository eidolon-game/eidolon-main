"""La Gola — texture vere per tutto.
1) importa le texture dei kit (Content_Raw/Borgo/*.png) e quelle di terreno/pietra/legno (Content_Raw/Tex/*.jpg, ambientCG, CC0) in /Game/LaGola/Tex
2) crea M_Gola_Kit (texture di colore + normale, coordinate del modello) e M_Gola_Tex (texture proiettata nel mondo, per cubi e cilindri del codice)
3) riaggancia le texture ai materiali delle case, della natura e degli oggetti importati (tabella matmap.json: nome materiale -> texture)
Gira se Content_Raw/tex_da_importare.txt non e vuoto. Log con prefisso [TEXIMP]."""
import unreal, os, glob, json, re, zipfile
PROJ = unreal.SystemLibrary.get_project_directory(); RAW = os.path.join(PROJ, "Content_Raw")
FLAG = os.path.join(RAW, "tex_da_importare.txt"); DT = "/Game/LaGola/Tex"; ENV = "/Game/LaGola/Env"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
def log(s): unreal.log_warning("[TEXIMP] " + str(s))

def importa_texture(files):
    tasks = []
    for f in files:
        n = os.path.splitext(os.path.basename(f))[0]
        if EAL.does_asset_exist(DT + "/" + n): continue
        t = unreal.AssetImportTask(); t.filename = f; t.destination_path = DT; t.destination_name = n; t.replace_existing = True; t.automated = True; t.save = True; tasks.append(t)
    if tasks: AT.import_asset_tasks(tasks)
    for f in files:   # le normali come normali
        n = os.path.splitext(os.path.basename(f))[0]
        if not (n.endswith("_Normal") or n.endswith("_N")): continue
        tx = unreal.load_asset(DT + "/" + n)
        if tx:
            tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP); tx.set_editor_property("srgb", False); EAL.save_loaded_asset(tx)
    return len(tasks)

def materiale_kit():
    P = DT + "/M_Gola_Kit"
    if EAL.does_asset_exist(P): return unreal.load_asset(P)
    m = AT.create_asset("M_Gola_Kit", DT, unreal.Material, unreal.MaterialFactoryNew())
    bc = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, -100); bc.set_editor_property("parameter_name", "BaseColor")
    nm = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 200); nm.set_editor_property("parameter_name", "Normal"); nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    d = unreal.load_asset("/Engine/EngineMaterials/DefaultNormal");
    if d: nm.set_editor_property("texture", d)
    w = unreal.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    if w: bc.set_editor_property("texture", w)
    tint = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, -300); tint.set_editor_property("parameter_name", "Tinta"); tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, -150)
    MEL.connect_material_expressions(bc, "RGB", mul, "A"); MEL.connect_material_expressions(tint, "", mul, "B")
    MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -200, 100); r.set_editor_property("r", 0.85); MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_asset(P); log("creato M_Gola_Kit"); return m

def materiale_foglie():
    """foglie, erba, fiori: trasparenza dal canale alfa, visibili dai due lati"""
    P = DT + "/M_Gola_KitMask"
    if EAL.does_asset_exist(P): return unreal.load_asset(P)
    m = AT.create_asset("M_Gola_KitMask", DT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided", True)
    bc = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, -100); bc.set_editor_property("parameter_name", "BaseColor")
    w = unreal.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    if w: bc.set_editor_property("texture", w)
    tint = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, -300); tint.set_editor_property("parameter_name", "Tinta"); tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, -150)
    MEL.connect_material_expressions(bc, "RGB", mul, "A"); MEL.connect_material_expressions(tint, "", mul, "B")
    MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(bc, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -200, 100); r.set_editor_property("r", 0.9); MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_asset(P); log("creato M_Gola_KitMask"); return m

def materiale_mondo():
    """texture proiettata dal mondo sui tre assi (WorldAlignedTexture): niente coordinate da fare, si ripete da sola su cubi lunghi 100 metri"""
    P = DT + "/M_Gola_Tex"
    if EAL.does_asset_exist(P): return unreal.load_asset(P)
    m = AT.create_asset("M_Gola_Tex", DT, unreal.Material, unreal.MaterialFactoryNew())
    tobj = MEL.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, -900, -100); tobj.set_editor_property("parameter_name", "Tex")
    dflt = unreal.load_asset(DT + "/T_Gola_Rock030_C")
    if dflt: tobj.set_editor_property("texture", dflt)
    sc = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, 100); sc.set_editor_property("parameter_name", "Scala"); sc.set_editor_property("default_value", 300.0)
    c3 = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -900, 200); c3.set_editor_property("constant", unreal.LinearColor(1, 1, 1, 1))
    sz = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -700, 150); MEL.connect_material_expressions(sc, "", sz, "A"); MEL.connect_material_expressions(c3, "", sz, "B")
    fc = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -500, 0)
    fn = unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture")
    fc.set_editor_property("material_function", fn)
    ok1 = MEL.connect_material_expressions(tobj, "", fc, "TextureObject"); ok2 = MEL.connect_material_expressions(sz, "", fc, "TextureSize")
    col = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, -250); col.set_editor_property("parameter_name", "Color"); col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -500, -350); k.set_editor_property("r", 2.0)   # il colore del codice fa da tinta: 0,5 = texture così com'è
    m1 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, -300); MEL.connect_material_expressions(col, "", m1, "A"); MEL.connect_material_expressions(k, "", m1, "B")
    m2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -100, -100); ok3 = MEL.connect_material_expressions(fc, "XYZ Texture", m2, "A"); MEL.connect_material_expressions(m1, "", m2, "B")
    MEL.connect_material_property(m2, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -100, 150); r.set_editor_property("r", 0.9); MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_asset(P); log("creato M_Gola_Tex (collegamenti %s %s %s)" % (ok1, ok2, ok3)); return m

if os.path.exists(FLAG) and os.path.getsize(FLAG) > 0:
    TZ = os.path.join(RAW, "Tex.zip"); TD = os.path.join(RAW, "Tex")
    if os.path.exists(TZ): os.makedirs(TD, exist_ok=True); zipfile.ZipFile(TZ).extractall(TD); log("scompattato Tex.zip")
    files = glob.glob(os.path.join(RAW, "Borgo", "*.png")) + glob.glob(os.path.join(TD, "*.jpg"))
    log("texture importate %d (su %d)" % (importa_texture(files), len(files)))
    kit = materiale_kit(); foglie = materiale_foglie(); materiale_mondo()
    mm = json.load(open(os.path.join(TD, "matmap.json")))
    cache = {}; agganciati = 0; mesh = 0
    def mi_per(bc, nm, mask=None, tinta=None):
        key = (bc or "") + "|" + (nm or "")
        if key in cache: return cache[key]
        name = "MI_Kit_" + os.path.splitext(bc or nm)[0].replace("T_", "")
        p = DT + "/" + name
        mi = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name, DT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, foglie if mask else kit)
        if tinta: MEL.set_material_instance_vector_parameter_value(mi, "Tinta", unreal.LinearColor(tinta[0], tinta[1], tinta[2], 1))
        if bc:
            t = unreal.load_asset(DT + "/" + os.path.splitext(bc)[0])
            if t: MEL.set_material_instance_texture_parameter_value(mi, "BaseColor", t)
        if nm:
            t = unreal.load_asset(DT + "/" + os.path.splitext(nm)[0])
            if t: MEL.set_material_instance_texture_parameter_value(mi, "Normal", t)
        EAL.save_loaded_asset(mi); cache[key] = mi; return mi
    for a in EAL.list_assets(ENV, recursive=False):
        nome = a.split("/")[-1].split(".")[0]
        if not (nome.startswith("SM_Borgo_") or nome.startswith("SM_Natura_") or nome.startswith("SM_Gend_")): continue
        sm = unreal.load_asset(a)
        if not isinstance(sm, unreal.StaticMesh): continue
        mesh += 1; cambiato = False
        mats = sm.get_editor_property("static_materials")
        for i, s in enumerate(mats):
            cand = [str(s.get_editor_property("material_slot_name")), str(s.get_editor_property("imported_material_slot_name"))]
            mat = s.get_editor_property("material_interface")
            if mat: cand.append(mat.get_name())
            hit = None
            for c in cand:
                k = re.sub(r"[._]\d{3}$", "", c)
                if k in mm: hit = mm[k]; break
            if hit and (hit[0] or hit[1]):
                sm.set_material(i, mi_per(hit[0], hit[1], hit[2] if len(hit) > 2 else None, hit[3] if len(hit) > 3 else None)); agganciati += 1; cambiato = True
            elif not any("WindowGlass" in c for c in cand): log("senza texture: %s slot %s" % (nome, cand))
        if cambiato: EAL.save_loaded_asset(sm)
    log("materiali agganciati %d su %d modelli" % (agganciati, mesh))
    open(FLAG, "w").close()
else:
    log("niente da importare")
