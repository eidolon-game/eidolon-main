# (15 nov) ACQUA DEI PIANI — Brendon: "l'acqua esiste nei piani?" (no). Due materiali leggeri per la 1660 Ti:
#  M_GolaAcqua  : superficie traslucida illuminata (riflessi del sole e del cielo), onde calcolate nello shader, colore del fondo/della riva,
#                 bordi che sfumano (dischi e pozze senza spigoli). Parametri: ColoreFondo, ColoreRiva, Opacita, Onde, Velocita.
#  M_GolaCascata: getti che scorrono verso il basso con schiuma, traslucido non illuminato, sfuma in cima e in fondo. Parametri: Colore, Forza.
import unreal
solo_master = globals().get("SOLO_MASTER_UNIONE", False)
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
def log(*a): unreal.log_warning("[ACQUA] " + " ".join(str(x) for x in a))
def nuovo(nome):
    P = "/Game/LaGola/Env/" + nome
    if EAL.does_asset_exist(P):
        if solo_master: raise RuntimeError(f"Conservare il pacchetto {P}")
        EAL.delete_asset(P)
    return P, AT.create_asset(nome, "/Game/LaGola/Env", unreal.Material, unreal.MaterialFactoryNew())
def custom(m, code, outtype, inputs, x, y):
    cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    cu.set_editor_property("code", code); cu.set_editor_property("output_type", outtype)
    ins = []
    for nm in inputs:
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", nm); ins.append(ci)
    cu.set_editor_property("inputs", ins); return cu
def par(m, cls, name, y, val):
    e = mel.create_material_expression(m, cls, -1000, y); e.set_editor_property("parameter_name", name); e.set_editor_property("default_value", val); return e
def collega(m, cu, mappa):
    for e, nm in mappa:
        if not mel.connect_material_expressions(e, "", cu, nm): log("collegamento fallito", nm)

# ---------------- M_GolaAcqua ----------------
ONDE = r"""
float2 p = WP.xy / (100.0 * max(Scala, 0.01));   // (23 nov) Scala: 1 per le pozze, decine per il mare sopra la testa
float t = T * Vel;
float2 g = float2(0,0);
// somma di onde direzionali: derivate analitiche -> normale
float2 dirs[4] = { float2(1.0, 0.3), float2(-0.6, 1.0), float2(0.2, -1.0), float2(-1.0, -0.4) };
float fr[4] = { 1.7, 2.9, 4.3, 6.1 }; float am[4] = { 0.06, 0.04, 0.025, 0.015 };
for (int i = 0; i < 4; i++) { float2 d = normalize(dirs[i]); float ph = dot(d, p) * fr[i] + t * (1.0 + i * 0.35); g += d * fr[i] * am[i] * cos(ph); }
g *= Onde;
return normalize(float3(-g.x, -g.y, 1.0));
"""
BORDO = r"""
float r = saturate(length(LP.xy) / 50.0);
return saturate((1.0 - r) * 6.0);
"""
if not solo_master or not EAL.does_asset_exist("/Game/LaGola/Env/M_GolaAcqua"):
    P, m = nuovo("M_GolaAcqua")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    try: m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    except Exception as e: log("modo luce traslucida", e)
    m.set_editor_property("two_sided", False)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1000, -400)
    tm = mel.create_material_expression(m, unreal.MaterialExpressionTime, -1000, -300)
    lp = mel.create_material_expression(m, unreal.MaterialExpressionLocalPosition, -1000, -200)
    vel = par(m, unreal.MaterialExpressionScalarParameter, "Velocita", -100, 1.0)
    onde = par(m, unreal.MaterialExpressionScalarParameter, "Onde", 0, 1.0)
    scala = par(m, unreal.MaterialExpressionScalarParameter, "Scala", 50, 1.0)
    cf = par(m, unreal.MaterialExpressionVectorParameter, "ColoreFondo", 100, unreal.LinearColor(0.02, 0.08, 0.1, 1))
    cr = par(m, unreal.MaterialExpressionVectorParameter, "ColoreRiva", 250, unreal.LinearColor(0.12, 0.22, 0.2, 1))
    op = par(m, unreal.MaterialExpressionScalarParameter, "Opacita", 400, 0.82)
    cn = custom(m, ONDE, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ["WP", "T", "Vel", "Onde", "Scala"], -500, -300)
    collega(m, cn, [(wp, "WP"), (tm, "T"), (vel, "Vel"), (onde, "Onde"), (scala, "Scala")])
    mel.connect_material_property(cn, "", unreal.MaterialProperty.MP_NORMAL)
    cb = custom(m, BORDO, unreal.CustomMaterialOutputType.CMOT_FLOAT1, ["LP"], -500, 300)
    collega(m, cb, [(lp, "LP")])
    fres = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -500, 100)
    lc = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -250, 100)
    mel.connect_material_expressions(cf, "", lc, "A"); mel.connect_material_expressions(cr, "", lc, "B"); mel.connect_material_expressions(fres, "", lc, "Alpha")
    mel.connect_material_property(lc, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 350)
    mel.connect_material_expressions(op, "", mul, "A"); mel.connect_material_expressions(cb, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_OPACITY)
    rg = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 500); rg.set_editor_property("r", 0.04)
    mel.connect_material_property(rg, "", unreal.MaterialProperty.MP_ROUGHNESS)
    sp = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 580); sp.set_editor_property("r", 1.0)
    mel.connect_material_property(sp, "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m); EAL.save_asset(P); log("creato", P)

    # ---------------- M_GolaCascata ----------------
GETTI = r"""
float2 uv = UV;
float col = floor(uv.x * 40.0);
float h1 = frac(sin(col * 12.9898) * 43758.5453);
float sp = 0.7 + 0.6 * h1;
float v = frac(uv.y * (3.0 + h1 * 2.0) - T * sp);
float stria = pow(saturate(1.0 - abs(frac(uv.x * 40.0) - 0.5) * 2.0), 2.0) * (0.55 + 0.45 * sin(v * 6.2831));
float rum = frac(sin(dot(floor(float2(uv.x * 90.0, uv.y * 60.0 - T * 30.0)), float2(12.9898, 78.233))) * 43758.5453);
float schiuma = smoothstep(0.75, 1.0, uv.y) * (0.6 + 0.4 * rum);
float bordiX = smoothstep(0.0, 0.12, uv.x) * smoothstep(1.0, 0.88, uv.x);
float a = saturate((stria * 0.75 + rum * 0.15 + schiuma) * bordiX * smoothstep(0.0, 0.06, uv.y));
return a;
"""
if not solo_master or not EAL.does_asset_exist("/Game/LaGola/Env/M_GolaCascata"):
    P2, c = nuovo("M_GolaCascata")
    c.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    c.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    c.set_editor_property("two_sided", True)
    uvx = mel.create_material_expression(c, unreal.MaterialExpressionTextureCoordinate, -1000, -200)
    tm2 = mel.create_material_expression(c, unreal.MaterialExpressionTime, -1000, -100)
    col = par(c, unreal.MaterialExpressionVectorParameter, "Colore", 0, unreal.LinearColor(0.75, 0.85, 0.9, 1))
    fz = par(c, unreal.MaterialExpressionScalarParameter, "Forza", 150, 1.2)
    cg = custom(c, GETTI, unreal.CustomMaterialOutputType.CMOT_FLOAT1, ["UV", "T"], -500, -150)
    collega(c, cg, [(uvx, "UV"), (tm2, "T")])
    mul2 = mel.create_material_expression(c, unreal.MaterialExpressionMultiply, -300, 0)
    mel.connect_material_expressions(col, "", mul2, "A"); mel.connect_material_expressions(fz, "", mul2, "B")
    mel.connect_material_property(mul2, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(cg, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(c); EAL.save_asset(P2); log("creato", P2)
