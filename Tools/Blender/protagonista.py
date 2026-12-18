# -*- coding: utf-8 -*-
"""(24 nov) PROTAGONISTA NUOVO: stesso scheletro e stesse animazioni di SK_Gola_Corpo, ma con pelli fotografiche, occhi veri, sopracciglia, ciglia,
capelli e vestiti CC0 di MakeHuman che seguono TUTTI i morph del creatore. La mesh hm08 completa (con le parti di servizio) viene ricostruita dai target
di MPFB, vestiti e capelli si montano con i legami .mhclo, i pesi sono quelli ufficiali dello scheletro MakeHuman."""
import bpy, sys, os, gzip, json, glob, math
import numpy as np
from mathutils import Vector
MH = "D:/Fab_Download/MakeHuman"; SRC = MH + "/mpfb_src/data"; DAT = MH + "/mpfb_data/data"; OUT = "D:/LaGola/Content_Raw/Protagonista"
FBX = "D:/LaGola/Content_Raw/Creatures/SK_Gola_Corpo.fbx"
def log(*a): print("[PG]", *a, flush=True)
def obj(path):
    vs, vt, fc, cur = [], [], [], None
    for ln in open(path, encoding="utf-8", errors="ignore"):
        if ln.startswith("v "): vs.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith("vt "): vt.append([float(x) for x in ln.split()[1:3]])
        elif ln.startswith("g "): cur = ln.split()[1]
        elif ln.startswith("f "):
            f = []
            for t in ln.split()[1:]:
                q = t.split("/"); f.append((int(q[0]) - 1, int(q[1]) - 1 if len(q) > 1 and q[1] else -1))
            fc.append((cur, f))
    return np.array(vs), np.array(vt), fc
VS, VT, FC = obj(SRC + "/3dobjs/base.obj")
_c = {}
def target(p):
    if p in _c: return _c[p]
    d = np.zeros_like(VS); trovato = False
    for q in (p, p.replace("armslegs/", "arms/"), p.replace("armslegs/", "legs/"), p.replace("armslegs/", "hands/"), p.replace("armslegs/", "feet/")):
        for g in (SRC + "/targets/" + q + ".gz", SRC + "/targets/" + q):
            if os.path.exists(g) and not trovato:
                trovato = True
                for ln in (gzip.open(g, "rt") if g.endswith(".gz") else open(g)):
                    if ln[0] == "#" or not ln.strip(): continue
                    a = ln.split(); d[int(a[0])] = [float(a[1]), float(a[2]), float(a[3])]
    if not trovato: log("MANCA target", p)
    _c[p] = d; return d
def combo(parts):
    d = np.zeros_like(VS)
    for p, w in parts: d = d + target(p) * w
    return d
# le KEYS di mh_body.py: stesse formule dei morph che il gioco usa gia
_s = open("D:/LaGola/Tools/Blender/mh_body.py", encoding="utf-8").read()
exec(_s[_s.index("def macro("):_s.index("RENAME=")]); _i = _s.index("RENAME="); exec(_s[_i:_s.index("\n", _i)])
COPPIE = {
 "Naso_Ponte": ("nose/nose-curve-convex", "nose/nose-curve-concave"), "Naso_Lungo": ("nose/nose-scale-vert-incr", "nose/nose-scale-vert-decr"),
 "Naso_Narici": ("nose/nose-nostrils-width-incr", "nose/nose-nostrils-width-decr"), "Naso_Punta": ("nose/nose-point-up", "nose/nose-point-down"),
 "Naso_Largo": ("nose/nose-scale-horiz-incr", "nose/nose-scale-horiz-decr"), "Naso_Sporge": ("nose/nose-scale-depth-incr", "nose/nose-scale-depth-decr"),
 "Bocca_Larga": ("mouth/mouth-scale-horiz-incr", "mouth/mouth-scale-horiz-decr"), "Labbro_Sopra": ("mouth/mouth-upperlip-volume-incr", "mouth/mouth-upperlip-volume-decr"),
 "Labbro_Sotto": ("mouth/mouth-lowerlip-volume-incr", "mouth/mouth-lowerlip-volume-decr"), "Bocca_Angoli": ("mouth/mouth-angles-up", "mouth/mouth-angles-down"),
 "Bocca_Alta": ("mouth/mouth-trans-up", "mouth/mouth-trans-down"),
 "Occhi_Grandi": ("eyes/{s}-eye-scale-incr", "eyes/{s}-eye-scale-decr"), "Occhi_Distanti": ("eyes/{s}-eye-trans-out", "eyes/{s}-eye-trans-in"),
 "Occhi_Alti": ("eyes/{s}-eye-trans-up", "eyes/{s}-eye-trans-down"), "Occhi_Taglio": ("eyes/{s}-eye-corner1-up", "eyes/{s}-eye-corner1-down"),
 "Occhi_Aperti": ("eyes/{s}-eye-height2-incr", "eyes/{s}-eye-height2-decr"), "Occhi_Borse": ("eyes/{s}-eye-bag-incr", "eyes/{s}-eye-bag-decr"),
 "Sopracciglia_Alte": ("eyebrows/eyebrows-trans-up", "eyebrows/eyebrows-trans-down"), "Sopracciglia_Angolo": ("eyebrows/eyebrows-angle-up", "eyebrows/eyebrows-angle-down"),
 "Guance": ("cheek/{s}-cheek-volume-incr", "cheek/{s}-cheek-volume-decr"), "Zigomi": ("cheek/{s}-cheek-bones-incr", "cheek/{s}-cheek-bones-decr"),
 "Mascella_Larga": ("chin/chin-width-incr", "chin/chin-width-decr"), "Mento_Lungo": ("chin/chin-height-incr", "chin/chin-height-decr"),
 "Mento_Sporge": ("chin/chin-prominent-incr", "chin/chin-prominent-decr"), "Mento_Fossetta": ("chin/chin-cleft-incr", "chin/chin-cleft-decr"),
 "Fronte_Alta": ("forehead/forehead-scale-vert-incr", "forehead/forehead-scale-vert-decr"), "Fronte_Sporge": ("forehead/forehead-trans-forward", "forehead/forehead-trans-backward"),
 "Testa_Larga": ("head/head-scale-horiz-incr", "head/head-scale-horiz-decr"), "Testa_Lunga": ("head/head-scale-vert-incr", "head/head-scale-vert-decr"),
 "Orecchie_Sporgenti": ("ears/{s}-ear-rot-forward", "ears/{s}-ear-rot-backward"), "Collo_Lungo": ("neck/neck-scale-vert-incr", "neck/neck-scale-vert-decr"),
}
def due(t):
    t = t + ".target"
    return [(t.replace("{s}", "l"), 1), (t.replace("{s}", "r"), 1)] if "{s}" in t else [(t, 1)]
def tutte_le_chiavi():
    K = {n: combo(p) for n, p in KEYS.items()}
    for n, (p, m) in COPPIE.items():
        K[n + "_P"] = combo(due(p)); K[n + "_M"] = combo(due(m))
    return {k: riporta(d) for k, d in K.items()}
BASE = VS + combo(NEUTRAL)
corpo_idx = sorted({v for g, f in FC if g == "body" for v, _ in f})
GROUND = -min(BASE[v][1] for v in corpo_idx) * 0.1
def cv(P): return np.stack([P[:, 0] * 0.1, -P[:, 2] * 0.1, P[:, 1] * 0.1 + GROUND], 1)
def dv(D): return np.stack([D[:, 0] * 0.1, -D[:, 2] * 0.1, D[:, 1] * 0.1], 1)
W = json.load(open(SRC + "/rigs/standard/weights.default.json"))["weights"]
PESI = [dict() for _ in range(len(VS))]
for _bn, _l in W.items():
    _n = RENAME.get(_bn, _bn)
    for _v, _w in _l:
        if _v < len(VS): PESI[_v][_n] = PESI[_v].get(_n, 0) + _w
# ---- (24 nov) le forme (femminile, muscoli...) spostano le giunture: si riportano sulle ossa dello scheletro unico, altrimenti testa e mani ruotano nel punto sbagliato
_RB = json.load(open(SRC + "/rigs/standard/rig.default.json")); _RB = _RB.get("bones", _RB)
_JG = {}
for _g, _f in FC:
    if _g and _g.startswith("joint-"): _JG.setdefault(_g, set()).update(v for v, _ in _f)
_JG = {k: sorted(v) for k, v in _JG.items()}
def _giu(d, V): return V[_JG[d["cube_name"]]].mean(0)
def _regola(b):
    """(osso che decide lo spostamento, si allunga?) : testa e viso rigidi sull'osso head, seno come la schiena"""
    cat = []; x = b
    while x: cat.append(x); x = _RB[x].get("parent")
    if "head" in cat: return ("head", False)
    for y in cat:
        q = _RB[y]
        if not y.startswith("breast") and q["head"]["strategy"] == "CUBE" and q["head"]["cube_name"] in _JG: return (y, q["tail"]["strategy"] == "CUBE" and q["tail"]["cube_name"] in _JG)
    return (None, False)
_GR = {}
for _b in _RB:
    _n = RENAME.get(_b, _b); _ix = [i for i in range(len(PESI)) if _n in PESI[i]]
    if _ix: _GR[_b] = (np.array(_ix), np.array([PESI[i][_n] for i in _ix]), _regola(_b))
def riporta(D):
    V = BASE + D; out = D.copy(); acc = np.zeros_like(D); peso = np.zeros(len(D))
    for b, (ix, w, (r, st)) in _GR.items():
        if r is None: continue
        q = _RB[r]; dh = _giu(q["head"], V) - _giu(q["head"], BASE)
        if st:
            h1, t1 = _giu(q["head"], V), _giu(q["tail"], V); dt = t1 - _giu(q["tail"], BASE); ax = t1 - h1; L = float(ax @ ax) or 1.0
            t = np.clip(((V[ix] - h1) @ ax) / L, 0, 1)[:, None]; mv = dh * (1 - t) + dt * t
        else: mv = np.repeat(dh[None], len(ix), 0)
        acc[ix] += w[:, None] * mv; peso[ix] += w
    ok = peso > 0.01; out[ok] -= acc[ok] / peso[ok][:, None]
    # parti di servizio senza pesi (abiti, capelli): seguono il vertice pesato piu vicino
    lib = np.where(~ok)[0]
    if len(lib):
        from mathutils import kdtree
        global _VICINO
        try: _VICINO
        except NameError:
            ii = np.where(ok)[0]; kd = kdtree.KDTree(len(ii))
            for i in ii: kd.insert(Vector(BASE[i]), int(i))
            kd.balance(); _VICINO = np.array([kd.find(Vector(BASE[i]))[1] for i in lib])
        out[lib] -= (D - out)[_VICINO]
    return out
def mhclo(path):
    R = {"righe": [], "scale": {}, "dele": set(), "obj": None, "mat": None}; st = None; dirn = os.path.dirname(path)
    for ln in open(path, encoding="utf-8", errors="ignore"):
        a = ln.split()
        if not a or a[0].startswith("#"): continue
        if a[0] == "verts": st = "v"; continue
        if a[0] == "delete_verts": st = "d"; continue
        if a[0] in ("x_scale", "y_scale", "z_scale"): R["scale"][a[0][0]] = (int(a[1]), int(a[2]), float(a[3])); continue
        if a[0] == "obj_file": R["obj"] = os.path.join(dirn, a[1]); continue
        if a[0] == "material": R["mat"] = os.path.join(dirn, a[1]); continue
        num = a[0].lstrip("-").isdigit()
        if st == "v" and num:
            if len(a) == 1: R["righe"].append((int(a[0]), None, None))
            elif len(a) >= 6: R["righe"].append(((int(a[0]), int(a[1]), int(a[2])), (float(a[3]), float(a[4]), float(a[5])), (float(a[6]), float(a[7]), float(a[8])) if len(a) >= 9 else (0, 0, 0)))
        elif st == "d" and num:
            i = 0
            while i < len(a):
                if i + 2 < len(a) and a[i + 1] == "-": R["dele"].update(range(int(a[i]), int(a[i + 2]) + 1)); i += 3
                else:
                    if a[i].isdigit(): R["dele"].add(int(a[i]))
                    i += 1
        elif not num: st = None
    return R
def monta(R, V):
    s = np.ones(3)
    for k, ax in (("x", 0), ("y", 1), ("z", 2)):
        if k in R["scale"]:
            p, q, d = R["scale"][k]; s[ax] = abs(V[p][ax] - V[q][ax]) / d
    out = np.zeros((len(R["righe"]), 3))
    for i, (v, w, o) in enumerate(R["righe"]):
        out[i] = V[v] if w is None else w[0] * V[v[0]] + w[1] * V[v[1]] + w[2] * V[v[2]] + np.array(o) * s
    return out
def pesi_di(R):
    out = []
    for v, w, o in R["righe"]:
        d = {}
        for x, y in ([(v, 1.0)] if w is None else zip(v, w)):
            for b_, z in PESI[x].items(): d[b_] = d.get(b_, 0) + max(0.0, y) * z
        d = dict(sorted(d.items(), key=lambda kv: -kv[1])[:4]); t = sum(d.values()) or 1.0
        out.append({k: x / t for k, x in d.items()})
    return out
# ---------------------------------------------------------------- costruzione ed esportazione
def mat(n):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); return m
def scena():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=FBX, use_anim=False)
    arm = [x for x in bpy.data.objects if x.type == "ARMATURE"][0]
    for x in list(bpy.data.objects):
        if x is not arm: bpy.data.objects.remove(x)
    for ac in list(bpy.data.actions): bpy.data.actions.remove(ac)
    arm.animation_data_clear()
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    return arm
def crea(nome, parti, arm, K, solo_testa=False, spinta=0.0):
    """parti = [(nome_materiale, vertici MH base, {chiave: delta MH}, pesi, facce[(v,uv)], VT)]"""
    Vt, Fc, Uv, Mi, Ws, off = [], [], [], [], [], 0; mats = []
    chiavi = list(K); D = {k: [] for k in chiavi}
    for (mn, vb, dl, pw, fc, vt) in parti:
        if mn not in mats: mats.append(mn)
        Vt.append(cv(vb)); Ws += pw
        for k in chiavi: D[k].append(dv(dl[k]))
        for f in fc:
            Fc.append([v + off for v, _ in f]); Uv.append([tuple(vt[t]) if t >= 0 else (0, 0) for _, t in f]); Mi.append(mats.index(mn))
        off += len(vb)
    P = np.concatenate(Vt); D = {k: np.concatenate(v) for k, v in D.items()}
    usati = sorted({v for f in Fc for v in f}); rm = {o: n for n, o in enumerate(usati)}
    P = P[usati]; D = {k: v[usati] for k, v in D.items()}; Ws = [Ws[i] for i in usati]; Fc = [[rm[v] for v in f] for f in Fc]
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in P], [], Fc); me.update()
    uv = me.uv_layers.new(name="UV"); k = 0
    for f in Uv:
        for c in f: uv.data[k].uv = c; k += 1
    for m in mats: me.materials.append(mat(m))
    for p, i in zip(me.polygons, Mi): p.material_index = i; p.use_smooth = True
    if spinta:
        nn = np.array([list(v.normal) for v in me.vertices]); P = P + nn * spinta
        for v, p in zip(me.vertices, P): v.co = p
    o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
    gr = {}
    for i, d in enumerate(Ws):
        for b_, w in d.items():
            if b_ not in gr: gr[b_] = o.vertex_groups.new(name=b_)
            gr[b_].add([i], w, "REPLACE")
    manca = [b_ for b_ in gr if b_ not in arm.data.bones]
    if manca: log(nome, "ossa mancanti", manca[:6])
    o.shape_key_add(name="Basis"); n = 0
    for c in chiavi:
        if np.abs(D[c]).max() < 0.0002: continue
        kb = o.shape_key_add(name=c, from_mix=False); kb.value = 0; co = (P + D[c]).astype(np.float32).ravel(); kb.data.foreach_set("co", co); n += 1
    o.parent = arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm
    log(nome, "vertici", len(P), "facce", len(Fc), "morph", n, "materiali", mats)
    return o
def esporta(o, arm):
    os.makedirs(OUT, exist_ok=True)
    for x in bpy.data.objects: x.select_set(x in (o, arm))
    bpy.context.view_layer.objects.active = arm
    p = OUT + "/" + o.name + ".fbx"
    bpy.ops.export_scene.fbx(filepath=p, use_selection=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Y", axis_up="Z", mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False)
    return p
def parte_clo(path, mn, K, KV):
    R = mhclo(path); vs, vt, fc = obj(R["obj"]); V0 = monta(R, BASE)
    dl = {k: monta(R, KV[k]) - V0 for k in K}
    return (mn, V0, dl, pesi_di(R), [f for _, f in fc], vt), R
def parte_corpo(gruppi, mn, K, dele=frozenset()):
    fc = [f for g, f in FC if g in gruppi and not all(v in dele for v, _ in f)]
    return (mn, BASE, K, PESI, fc, VT)
