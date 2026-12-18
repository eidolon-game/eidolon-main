# -*- coding: utf-8 -*-
"""(24 nov) costruisce ed esporta i pezzi del protagonista (vedi protagonista.py). Uso: blender -b --python protagonista_esporta.py -- [anteprima]"""
import sys
ANTE = "anteprima" in sys.argv
exec(open("D:/LaGola/Tools/Blender/protagonista.py", encoding="utf-8").read())
from mathutils.bvhtree import BVHTree
arm = scena(); K = tutte_le_chiavi(); KV = {k: BASE + d for k, d in K.items()}
D = DAT; X = MH + "/extra"
def trova(nome):
    for r in (D, X):
        g = glob.glob(r + "/**/" + nome + ".mhclo", recursive=True)
        if g: return g[0]
    log("manca", nome); return None
TEX = {}
def tex_di(mhmat):
    R = {}
    if mhmat and os.path.exists(mhmat):
        for ln in open(mhmat, encoding="utf-8", errors="ignore"):
            a = ln.split(None, 1)
            if len(a) == 2 and a[0] in ("diffuseTexture", "normalmapTexture", "bumpmapTexture", "specularmapTexture", "aomapTexture"):
                p = os.path.normpath(os.path.join(os.path.dirname(mhmat), a[1].strip()))
                if os.path.exists(p): R[a[0]] = p.replace("\\", "/")
    return R
# ---- vestiti, prima (servono per sapere quale pelle resta coperta)
VESTI = {"Tunica": "rehmanpolanski_viking_tunic", "Pantaloni": "rehmanpolanski_viking_pants", "Stivali": "rehmanpolanski_viking_boots", "Tonaca": "donitz_monk_robe", "Cappuccio": "donitz_monk_robe_hood", "Maglione": "toigo_fisherman_sweater", "Guanti": "toigo_gloves_short"}
VP = {}
for n, f in VESTI.items():
    p = trova(f)
    if p: VP[n] = parte_clo(p, "M_PG_" + n, K, KV); TEX["M_PG_" + n] = tex_di(VP[n][1]["mat"])
def bvh(nomi):
    V, F = [], []
    for n in nomi:
        q = VP[n][0]; o = len(V); V += [tuple(p) for p in cv(q[1])]; F += [[v + o for v, _ in f] for f in q[4]]
    return BVHTree.FromPolygons(V, F)
corpo = [f for g, f in FC if g == "body"]; B = cv(BASE); nor = np.zeros_like(B)
for f in corpo:
    i = [v for v, _ in f]; n = np.cross(B[i[1]] - B[i[0]], B[i[2]] - B[i[0]]); nor[i] += n
nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
cop = None
for _tors in ("Tunica", "Maglione"):
  T = bvh([_tors, "Pantaloni", "Stivali"]); cx = set()
  for v in corpo_idx:
    if B[v][2] > 1.45: continue   # testa e collo mai
    h = T.ray_cast(Vector(B[v] - nor[v] * 0.004), Vector(nor[v]), 0.07)
    if h[0] is not None: cx.add(v)
  cop = cx if cop is None else (cop & cx)
vic = {}
for f in corpo:
    i = [v for v, _ in f]
    for a in i: vic.setdefault(a, set()).update(i)
for _ in range(2): cop = {v for v in cop if vic[v] <= cop}   # due anelli di margine
log("pelle coperta", len(cop), "su", len(corpo_idx))
json.dump(sorted(cop), open(OUT + "/pelle_coperta.json", "w")) if os.path.isdir(OUT) else None
pezzi = []
c0 = parte_corpo(("body",), "M_PG_Pelle", K, cop)
ey, _ = parte_clo(trova("low-poly"), "M_PG_Occhi", K, KV); cg, Rc = parte_clo(trova("eyelashes02"), "M_PG_Ciglia", K, KV); TEX["M_PG_Ciglia"] = tex_di(Rc["mat"])
te, Rt = parte_clo(trova("teeth_base"), "M_PG_Denti", K, KV); TEX["M_PG_Denti"] = tex_di(Rt["mat"])
pezzi.append(crea("SK_PG_Corpo", [c0, ey, te, cg], arm, K))
for n in ("001", "005", "009", "010", "012"):
    p = trova("eyebrow" + n)
    if p: q, R = parte_clo(p, "M_PG_Sopr_" + n, K, KV); TEX["M_PG_Sopr_" + n] = tex_di(R["mat"]); pezzi.append(crea("SK_PG_Sopr_" + n, [q], arm, K))
CAP = ["short02", "short04", "short01", "afro01", "long01", "ponytail01", "braid01", "culturalibre_hair_01", "elvs_unkempt_french_braid", "rehmanpolanski_hair_bun_brown", "sonntag78_junglebook_hair", "culturalibre_hair_05", "cortu_short_messy_hair", "toigo_blunt_bob"]
for n in CAP:
    p = trova(n)
    if not p: continue
    try: q, R = parte_clo(p, "M_PG_Cap_" + n, K, KV); TEX["M_PG_Cap_" + n] = tex_di(R["mat"]); pezzi.append(crea("SK_PG_Cap_" + n, [q], arm, K))
    except Exception as e: log("ERRORE", n, e)
for n in ("rehmanpolanski_beard_viking", "rehmanpolanski_moustache_viking", "wdg_scruffy_beard", "culturalibre_faun_beard"):
    p = trova(n) if os.path.isdir(X) else None
    if p:
        try: q, R = parte_clo(p, "M_PG_Barba_" + n.split("_")[-1] + n.split("_")[1], K, KV); TEX[q[0]] = tex_di(R["mat"]); pezzi.append(crea("SK_PG_Barba_" + n.split("_")[-1] + n.split("_")[1], [q], arm, K))
        except Exception as e: log("ERRORE", n, e)
for n, (q, R) in VP.items(): pezzi.append(crea("SK_PG_Veste_" + n, [q], arm, K, spinta=0.002 if n in ("Tunica", "Stivali", "Maglione", "Guanti") else 0.0))
os.makedirs(OUT, exist_ok=True); json.dump(TEX, open(OUT + "/texture.json", "w"), indent=1)
if not ANTE:
    for o in pezzi: esporta(o, arm)
    log("ESPORTATI", len(pezzi))
else:
    from mathutils import Euler
    def mt(nome, img, alpha=False):
        m = bpy.data.materials.get(nome)
        if not m: return
        m.use_nodes = True; nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; b.inputs["Roughness"].default_value = 0.6
        if img and os.path.exists(img):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
            if alpha: nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    for n, t in TEX.items(): mt(n, t.get("diffuseTexture"), n.split("_")[2] in ("Ciglia", "Sopr", "Cap", "Barba"))
    sk = glob.glob(D + "/skins/middleage_caucasian_male/*diffuse*.png") + glob.glob(D + "/skins/young_caucasian_male2/*.png") + glob.glob(D + "/skins/middleage_caucasian_male/*.png")
    mt("M_PG_Pelle", sk[0]); mt("M_PG_Occhi", D + "/eyes/materials/brown_eye.png", False)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    sc.render.resolution_x = 500; sc.render.resolution_y = 800
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.26, 0.28, 1)
    l = bpy.data.lights.new("s", "SUN"); l.energy = 3; lo = bpy.data.objects.new("s", l); lo.rotation_euler = Euler((0.8, 0.3, 0.4)); sc.collection.objects.link(lo)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    def scatto(nome, mostra, val, testa):
        for o in pezzi:
            o.hide_render = not any(o.name.endswith(x) for x in mostra)
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value = val.get(kb.name, 0)
        if testa: cam.location = (0.28, -1.05, 1.6); cam.rotation_euler = Euler((math.radians(88), 0, math.radians(15))); cam.data.lens = 70
        else: cam.location = (0.9, -3.6, 1.05); cam.rotation_euler = Euler((math.radians(88), 0, math.radians(14))); cam.data.lens = 60
        sc.render.filepath = OUT + "/ante_" + nome + ".png"; bpy.ops.render.render(write_still=True)
    U = {"Maschile": 1.0}; FM = {"Femminile": 1.0}; BV = ["Corpo", "Sopr_001", "Veste_Tunica", "Veste_Pantaloni", "Veste_Stivali"]
    scatto("1_uomo", BV + ["Cap_short02"], U, False); scatto("2_uomo_testa", BV + ["Cap_short04"], U, True)
    scatto("3_donna", BV + ["Cap_braid01"], FM, False); scatto("4_donna_testa", BV + ["Cap_long01"], FM, True)
    scatto("5_muscoli", BV + ["Cap_short03"], {"Maschile": 1, "Muscoli": 1.5, "Spalle_Larghe": 1}, False); scatto("6_tonaca", ["Corpo", "Sopr_005", "Veste_Tonaca", "Veste_Stivali", "Cap_ponytail01"], FM, False)
    sc.render.resolution_x = 300; sc.render.resolution_y = 360
    for o in pezzi:
        pass
    scatto("7_maglione", ["Corpo", "Sopr_005", "Veste_Maglione", "Veste_Pantaloni", "Veste_Stivali", "Veste_Guanti", "Cap_short02", "Veste_Cappuccio"], U, False)
    log("ANTEPRIME")
