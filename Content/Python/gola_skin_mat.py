"""La Gola — M_GolaSkin: texture "triplanare" nello spazio del modello (posizione PRIMA dello skinning),
così la trama resta incollata a pelle, vestiti e creature anche mentre si muovono (il triplanare del mondo "scivolava").
Parametri: Albedo (texture), Tiling (ripetizioni per metro), Color (tinta: il colore resta quello del gioco),
Bright (quanto la texture schiarisce), Ruvido (roughness). Importa anche le texture nuove (Stoffa, Cuoio, PelleUmana)."""
import unreal, os
ROOT = "/Game/LaGola"; EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
def L(*a): unreal.log_warning(" ".join(str(x) for x in a))   # nel log (print finiva perso)
PROJ = unreal.SystemLibrary.get_project_directory(); RAW = os.path.join(PROJ, "Content_Raw", "Textures")

solo_master = globals().get("SOLO_MASTER_UNIONE", False)
for name in (() if solo_master else ("Stoffa", "Cuoio", "PelleUmana")):
    for suf in ("_D", "_N", "_R"):
        dst = f"{ROOT}/Textures/T_{name}{suf}"; p = os.path.join(RAW, f"T_{name}{suf}.png")
        if EAL.does_asset_exist(dst) or not os.path.exists(p): continue
        t = unreal.AssetImportTask(); t.filename = p; t.destination_path = ROOT + "/Textures"; t.automated = True; t.save = True; t.replace_existing = True
        AT.import_asset_tasks([t]); tex = unreal.load_asset(dst)
        if tex and suf != "_D":
            tex.set_editor_property("srgb", False)
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP if suf == "_N" else unreal.TextureCompressionSettings.TC_MASKS)
            EAL.save_asset(dst)
        L("SKINMAT texture", dst, bool(tex))

P = ROOT + "/Materials/M_GolaSkin3"   # v3: specular basso (spalle e petto riflettevano il cielo: chiazze bianche); v2: pesi dalla normale vera (la PreSkinnedNormal dava NaN: pelle nera a chiazze bianche)
if solo_master:
    pass  # Skin3 non serve nel progetto unificato
elif EAL.does_asset_exist(P):
    L("SKINMAT esiste gia")
else:
    mat = AT.create_asset("M_GolaSkin3", ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    E = lambda cls, x, y: mel.create_material_expression(mat, cls, x, y)
    C = lambda a, ao, b, bi: mel.connect_material_expressions(a, ao, b, bi)
    def mask(src, r, g, b, x, y):
        m = E(unreal.MaterialExpressionComponentMask, x, y)
        for k, v in (("r", r), ("g", g), ("b", b), ("a", False)): m.set_editor_property(k, v)
        C(src, "", m, ""); return m
    def mul(a, b, x, y, ao="", bo=""):
        m = E(unreal.MaterialExpressionMultiply, x, y); C(a, ao, m, "A"); C(b, bo, m, "B"); return m
    def add(a, b, x, y):
        m = E(unreal.MaterialExpressionAdd, x, y); C(a, "", m, "A"); C(b, "", m, "B"); return m
    pos = E(unreal.MaterialExpressionPreSkinnedPosition, -2200, 0)
    nws = E(unreal.MaterialExpressionVertexNormalWS, -2400, 600)
    nrm = E(unreal.MaterialExpressionTransform, -2200, 600)
    nrm.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD)
    nrm.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    C(nws, "", nrm, "")
    til = E(unreal.MaterialExpressionScalarParameter, -2200, 300); til.set_editor_property("parameter_name", "Tiling"); til.set_editor_property("default_value", 3.0)
    cen = E(unreal.MaterialExpressionConstant, -2200, 420); cen.set_editor_property("r", 0.01)
    sc = mul(til, cen, -2000, 300)                        # ripetizioni per cm
    uvw = mul(pos, sc, -1800, 0)
    uvx = mask(uvw, False, True, True, -1600, -200); uvy = mask(uvw, True, False, True, -1600, 0); uvz = mask(uvw, True, True, False, -1600, 200)
    samples = []
    for i, uv in enumerate((uvx, uvy, uvz)):
        s = E(unreal.MaterialExpressionTextureSampleParameter2D, -1350, -300 + i * 300)
        s.set_editor_property("parameter_name", "Albedo")
        try: s.set_editor_property("texture", unreal.load_asset(ROOT + "/Textures/T_Stoffa_D") or unreal.load_asset(ROOT + "/Textures/T_Pelle_D"))
        except Exception as e: L("SKINMAT tex default", e)
        ok = False
        for pin in ("UVs", "Coordinates"):
            try: ok = C(uv, "", s, pin)
            except Exception: ok = False
            if ok: break
        L("SKINMAT uv collegati", i, ok)
        samples.append(s)
    # pesi: |n|^4 normalizzati
    ab = E(unreal.MaterialExpressionAbs, -1800, 600); C(nrm, "", ab, "")
    w2 = mul(ab, ab, -1650, 600); w4 = mul(w2, w2, -1500, 600)
    one = E(unreal.MaterialExpressionConstant3Vector, -1500, 750); one.set_editor_property("constant", unreal.LinearColor(1, 1, 1, 1))
    dsum = E(unreal.MaterialExpressionDotProduct, -1350, 700); C(w4, "", dsum, "A"); C(one, "", dsum, "B")
    eps = E(unreal.MaterialExpressionConstant, -1350, 820); eps.set_editor_property("r", 0.0001)
    dmx = E(unreal.MaterialExpressionMax, -1250, 760); C(dsum, "", dmx, "A"); C(eps, "", dmx, "B")
    w = E(unreal.MaterialExpressionDivide, -1200, 600); C(w4, "", w, "A"); C(dmx, "", w, "B")
    wx = mask(w, True, False, False, -1050, 500); wy = mask(w, False, True, False, -1050, 600); wz = mask(w, False, False, True, -1050, 700)
    bx = mul(samples[0], wx, -900, -300); by = mul(samples[1], wy, -900, 0); bz = mul(samples[2], wz, -900, 300)
    tex = add(add(bx, by, -750, -150), bz, -600, 0)
    # luminanza della texture x colore del gioco x Bright: la trama dà il dettaglio, il colore resta quello scelto
    lw = E(unreal.MaterialExpressionConstant3Vector, -600, 200); lw.set_editor_property("constant", unreal.LinearColor(0.3, 0.59, 0.11, 1))
    lum = E(unreal.MaterialExpressionDotProduct, -450, 100); C(tex, "", lum, "A"); C(lw, "", lum, "B")
    col = E(unreal.MaterialExpressionVectorParameter, -450, -200); col.set_editor_property("parameter_name", "Color"); col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    br = E(unreal.MaterialExpressionScalarParameter, -450, 300); br.set_editor_property("parameter_name", "Bright"); br.set_editor_property("default_value", 1.6)
    base = mul(mul(col, lum, -300, -100), br, -150, 0)
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    ru = E(unreal.MaterialExpressionScalarParameter, -300, 400); ru.set_editor_property("parameter_name", "Ruvido"); ru.set_editor_property("default_value", 0.75)
    mel.connect_material_property(ru, "", unreal.MaterialProperty.MP_ROUGHNESS)
    sp = E(unreal.MaterialExpressionScalarParameter, -300, 520); sp.set_editor_property("parameter_name", "Spec"); sp.set_editor_property("default_value", 0.25)
    mel.connect_material_property(sp, "", unreal.MaterialProperty.MP_SPECULAR)
    for prop in ("used_with_skeletal_mesh", "used_with_morph_targets", "used_with_static_lighting"):
        try: mat.set_editor_property(prop, True)
        except Exception as e: L("SKINMAT flag", prop, e)
    mel.recompile_material(mat); EAL.save_asset(P); L("SKINMAT creato", P)

# ------------------------------------------------------------ v4 (compila anche con DirectX 11)
P = ROOT + "/Materials/M_GolaSkin4"   # v3: specular basso (spalle e petto riflettevano il cielo: chiazze bianche); v2: pesi dalla normale vera (la PreSkinnedNormal dava NaN: pelle nera a chiazze bianche)
if EAL.does_asset_exist(P):
    L("SKINMAT4 esiste gia")
else:
    mat = AT.create_asset("M_GolaSkin4", ROOT + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    E = lambda cls, x, y: mel.create_material_expression(mat, cls, x, y)
    C = lambda a, ao, b, bi: mel.connect_material_expressions(a, ao, b, bi)
    def mask(src, r, g, b, x, y):
        m = E(unreal.MaterialExpressionComponentMask, x, y)
        for k, v in (("r", r), ("g", g), ("b", b), ("a", False)): m.set_editor_property(k, v)
        C(src, "", m, ""); return m
    def mul(a, b, x, y, ao="", bo=""):
        m = E(unreal.MaterialExpressionMultiply, x, y); C(a, ao, m, "A"); C(b, bo, m, "B"); return m
    def add(a, b, x, y):
        m = E(unreal.MaterialExpressionAdd, x, y); C(a, "", m, "A"); C(b, "", m, "B"); return m
    pre = E(unreal.MaterialExpressionPreSkinnedPosition, -2600, 0)
    # v4: la PreSkinnedPosition esiste solo nel vertex shader. Con DirectX 11 (SM5) M_GolaSkin3 non compilava e TUTTE le creature
    # erano grigie (materiale di riserva). Il VertexInterpolator la calcola nel vertex shader e la passa al pixel shader.
    pos = E(unreal.MaterialExpressionVertexInterpolator, -2300, 0)
    okvi = False
    for pin in ("VS", ""):
        try: okvi = C(pre, "", pos, pin)
        except Exception: okvi = False
        if okvi: break
    L("SKINMAT4 interpolatore collegato", okvi)
    nws = E(unreal.MaterialExpressionVertexNormalWS, -2400, 600)
    nrm = E(unreal.MaterialExpressionTransform, -2200, 600)
    nrm.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD)
    nrm.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    C(nws, "", nrm, "")
    til = E(unreal.MaterialExpressionScalarParameter, -2200, 300); til.set_editor_property("parameter_name", "Tiling"); til.set_editor_property("default_value", 3.0)
    cen = E(unreal.MaterialExpressionConstant, -2200, 420); cen.set_editor_property("r", 0.01)
    sc = mul(til, cen, -2000, 300)                        # ripetizioni per cm
    uvw = mul(pos, sc, -1800, 0)
    uvx = mask(uvw, False, True, True, -1600, -200); uvy = mask(uvw, True, False, True, -1600, 0); uvz = mask(uvw, True, True, False, -1600, 200)
    samples = []
    for i, uv in enumerate((uvx, uvy, uvz)):
        s = E(unreal.MaterialExpressionTextureSampleParameter2D, -1350, -300 + i * 300)
        s.set_editor_property("parameter_name", "Albedo")
        try: s.set_editor_property("texture", unreal.load_asset(ROOT + "/Textures/T_Stoffa_D") or unreal.load_asset(ROOT + "/Textures/T_Pelle_D"))
        except Exception as e: L("SKINMAT tex default", e)
        ok = False
        for pin in ("UVs", "Coordinates"):
            try: ok = C(uv, "", s, pin)
            except Exception: ok = False
            if ok: break
        L("SKINMAT uv collegati", i, ok)
        samples.append(s)
    # pesi: |n|^4 normalizzati
    ab = E(unreal.MaterialExpressionAbs, -1800, 600); C(nrm, "", ab, "")
    w2 = mul(ab, ab, -1650, 600); w4 = mul(w2, w2, -1500, 600)
    one = E(unreal.MaterialExpressionConstant3Vector, -1500, 750); one.set_editor_property("constant", unreal.LinearColor(1, 1, 1, 1))
    dsum = E(unreal.MaterialExpressionDotProduct, -1350, 700); C(w4, "", dsum, "A"); C(one, "", dsum, "B")
    eps = E(unreal.MaterialExpressionConstant, -1350, 820); eps.set_editor_property("r", 0.0001)
    dmx = E(unreal.MaterialExpressionMax, -1250, 760); C(dsum, "", dmx, "A"); C(eps, "", dmx, "B")
    w = E(unreal.MaterialExpressionDivide, -1200, 600); C(w4, "", w, "A"); C(dmx, "", w, "B")
    wx = mask(w, True, False, False, -1050, 500); wy = mask(w, False, True, False, -1050, 600); wz = mask(w, False, False, True, -1050, 700)
    bx = mul(samples[0], wx, -900, -300); by = mul(samples[1], wy, -900, 0); bz = mul(samples[2], wz, -900, 300)
    tex = add(add(bx, by, -750, -150), bz, -600, 0)
    # luminanza della texture x colore del gioco x Bright: la trama dà il dettaglio, il colore resta quello scelto
    lw = E(unreal.MaterialExpressionConstant3Vector, -600, 200); lw.set_editor_property("constant", unreal.LinearColor(0.3, 0.59, 0.11, 1))
    lum = E(unreal.MaterialExpressionDotProduct, -450, 100); C(tex, "", lum, "A"); C(lw, "", lum, "B")
    col = E(unreal.MaterialExpressionVectorParameter, -450, -200); col.set_editor_property("parameter_name", "Color"); col.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    br = E(unreal.MaterialExpressionScalarParameter, -450, 300); br.set_editor_property("parameter_name", "Bright"); br.set_editor_property("default_value", 1.6)
    base = mul(mul(col, lum, -300, -100), br, -150, 0)
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    ru = E(unreal.MaterialExpressionScalarParameter, -300, 400); ru.set_editor_property("parameter_name", "Ruvido"); ru.set_editor_property("default_value", 0.75)
    mel.connect_material_property(ru, "", unreal.MaterialProperty.MP_ROUGHNESS)
    sp = E(unreal.MaterialExpressionScalarParameter, -300, 520); sp.set_editor_property("parameter_name", "Spec"); sp.set_editor_property("default_value", 0.25)
    mel.connect_material_property(sp, "", unreal.MaterialProperty.MP_SPECULAR)
    for prop in ("used_with_skeletal_mesh", "used_with_morph_targets", "used_with_static_lighting"):
        try: mat.set_editor_property(prop, True)
        except Exception as e: L("SKINMAT flag", prop, e)
    mel.recompile_material(mat); EAL.save_asset(P); L("SKINMAT4 creato", P)
L("SKINMAT fine")
