# (15 nov) M_FungoNeon: le LAMELLE NEON dei funghi capovolti (Bosco Rovesciato, piani 16-20) — riferimento di Brendon: cappelli azzurri e viola che brillano.
# Linee radiali luminose dal centro al bordo (coordinate locali della mesh: funziona sul cilindro e sul cono dei funghi), colore che sfuma tra due tinte,
# piu luce verso il bordo; tra una lamella e l'altra un viola scuro. Parametri: ColoreA, ColoreB, Forza, Lamelle.
import unreal
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; mel = unreal.MaterialEditingLibrary
def log(*a): unreal.log_warning("[NEON] " + " ".join(str(x) for x in a))
HLSL = r"""
struct GN { float h(float2 p){ p = frac(p*float2(123.34,456.21)); p += dot(p, p+45.32); return frac(p.x*p.y); }
 float n(float2 p){ float2 i=floor(p), f=frac(p); f=f*f*(3.0-2.0*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x), lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x), f.y); } };
GN g;
float r = saturate(length(LP.xy) / 50.0);
float a = atan2(LP.y, LP.x);
float w = g.n(float2(a * 6.0, r * 3.0)) * 2.5 + g.n(float2(a * 23.0, r * 9.0)) * 0.8 + r * 1.6;   // (15 nov) lamelle che si curvano e si sfrangiano: prima erano un ventaglio regolare
float lam = pow(abs(sin(a * Lamelle * 0.5 + w)), 10.0) * (0.55 + 0.45 * g.n(float2(a * Lamelle * 0.25, r * 4.0)));
float lam2 = pow(abs(sin(a * Lamelle + w * 1.7)), 24.0) * 0.6;
float bordo = smoothstep(0.15, 1.0, r);
float3 col = lerp(ColoreA, ColoreB, saturate(g.n(float2(a * 3.0, r * 2.0 + T * 0.05)) * 1.3 - 0.15));
float puls = 0.85 + 0.15 * sin(T * 1.3 + r * 6.0);
float3 e = col * (lam + lam2) * (0.25 + 1.2 * bordo) * Forza * puls + col * 0.05;
return e;
"""
P = "/Game/LaGola/Env/M_FungoNeon"
if EAL.does_asset_exist(P): EAL.delete_asset(P)
m = AT.create_asset("M_FungoNeon", "/Game/LaGola/Env", unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property("two_sided", True)
try: m.set_editor_property("used_with_instanced_static_meshes", True)
except Exception: pass
cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -300, 0)
cu.set_editor_property("code", HLSL); cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
ins = []
for nm in ["LP", "T", "ColoreA", "ColoreB", "Forza", "Lamelle"]:
    ci = unreal.CustomInput(); ci.set_editor_property("input_name", nm); ins.append(ci)
cu.set_editor_property("inputs", ins)
lp = mel.create_material_expression(m, unreal.MaterialExpressionLocalPosition, -800, -200)
tm = mel.create_material_expression(m, unreal.MaterialExpressionTime, -800, -100)
def par(cls, name, y, val):
    e = mel.create_material_expression(m, cls, -800, y); e.set_editor_property("parameter_name", name); e.set_editor_property("default_value", val); return e
ca = par(unreal.MaterialExpressionVectorParameter, "ColoreA", 0, unreal.LinearColor(0.15, 0.55, 1.0, 1))
cb = par(unreal.MaterialExpressionVectorParameter, "ColoreB", 150, unreal.LinearColor(0.65, 0.2, 1.0, 1))
fz = par(unreal.MaterialExpressionScalarParameter, "Forza", 300, 3.0)
lm = par(unreal.MaterialExpressionScalarParameter, "Lamelle", 400, 90.0)
for e, nm in [(lp, "LP"), (tm, "T"), (ca, "ColoreA"), (cb, "ColoreB"), (fz, "Forza"), (lm, "Lamelle")]:
    if not mel.connect_material_expressions(e, "", cu, nm): log("collegamento fallito", nm)
mel.connect_material_property(cu, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
bc = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 250); bc.set_editor_property("constant", unreal.LinearColor(0.03, 0.02, 0.05, 1))
mel.connect_material_property(bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
rg = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 350); rg.set_editor_property("r", 0.55)
mel.connect_material_property(rg, "", unreal.MaterialProperty.MP_ROUGHNESS)
mel.recompile_material(m); EAL.save_asset(P); log("creato", P)
