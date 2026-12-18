# Icone della minimappa e della cartina del piano di La Gola.
# Pittogrammi originali bassi e smussati, avorio opaco, contorno scuro e leggera ombra (fatti in 2D dopo il render,
# cosi' lo spessore e' uguale per tutte), vista dall'alto leggermente inclinata, sfondo trasparente.
# Uso:  blender.exe -b --python D:\LaGola\Tools\Blender\icone_mappa.py [-- nome1 nome2 ...]
# Senza nomi rende tutto e scrive anche l'anteprima D:\LaGola\Saved\anteprima_icone_mappa.png
# (ogni icona a 128 px e a 24 px su fondo marrone scuro, piu' i 24 px ingranditi x4).
# Nomi: forziere forziere_grande teschio padrone uscita ingresso bivacco segreto raccolta nemico tana cursore anteprima
# Uscita: D:\LaGola\Content_Raw\UI\Mappa\<nome>.png (RGBA 128x128). Rende a 512 e riduce.
import bpy, bmesh, math, os, sys, mathutils
import numpy as np
V = mathutils.Vector
OUT = r"D:\LaGola\Content_Raw\UI\Mappa"
ANTEPRIMA = r"D:\LaGola\Saved\anteprima_icone_mappa.png"
RES_RENDER = 512
RES_OUT = 128
os.makedirs(OUT, exist_ok=True)

# colori (lineari per i materiali, sRGB 0-255 per i ritocchi 2D)
AVORIO = (0.80, 0.75, 0.62)
BIANCO = (0.90, 0.89, 0.86)
SCURO = (0.035, 0.028, 0.024)
FERRO = (0.10, 0.085, 0.075)
ORO = (0.85, 0.55, 0.14)
ROSSO_SCURO = (0.30, 0.018, 0.015)
ROSSO = (0.62, 0.035, 0.02)
CONTORNO_SRGB = (22, 15, 11)
FONDO_ANTEPRIMA = (46, 34, 25)

# ---------------------------------------------------------------- scena
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def link(o):
    bpy.context.scene.collection.objects.link(o); return o

def select_only(o):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)

def setup_scene(samples=40, linee=True):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = RES_RENDER
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    sc.view_settings.look = 'None'
    sc.render.use_freestyle = linee
    if linee:
        # linee interne sottili (dove un pezzo si sovrappone a un altro); il contorno esterno lo fa il ritocco 2D
        sc.render.line_thickness_mode = 'ABSOLUTE'
        vl = bpy.context.view_layer; vl.use_freestyle = True
        fs = vl.freestyle_settings; fs.crease_angle = math.radians(60)
        ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("Linee")
        ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
        ls.select_by_edge_types = True
        ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
        ls.select_contour = False; ls.select_external_contour = True
        st = ls.linestyle or bpy.data.linestyles.new("Contorno"); ls.linestyle = st
        st.color = tuple(c / 255 * 0.6 for c in CONTORNO_SRGB); st.thickness = 3.0
        st.thickness_position = 'CENTER'; st.use_chaining = True; st.chaining = 'PLAIN'; st.caps = 'ROUND'

def world_grigio(strength=0.45):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.7, 0.7, 0.72, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength

def area_light(name, loc, target, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def luci(modo):
    world_grigio(0.45)
    if modo == 'piatto':      # pittogramma a rilievo nel piano XY, alto dell'immagine = +Y
        area_light("key", (-4, 4, 8), (0, 0, 0), 900, 4.0)
        area_light("fill", (5, -2, 4), (0, 0, 0), 180, 5.0, color=(0.92, 0.95, 1.0))
    else:                     # oggetto in piedi, alto dell'immagine = +Z, davanti = -Y
        area_light("key", (-4, -5, 7), (0, 0, 0), 1100, 4.0)
        area_light("fill", (5, -5, 2), (0, 0, 0), 220, 5.0, color=(0.92, 0.95, 1.0))
        area_light("top", (0, 2, 8), (0, 0, 0), 300, 4.0)

def camera_ortho(direction):
    c = bpy.data.cameras.new("cam"); c.type = 'ORTHO'
    o = link(bpy.data.objects.new("cam", c))
    d = V(direction).normalized()
    o.location = -d * 20
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o

def fit_camera(cam, objs, margin=0.12):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mi = cam.matrix_world.inverted()
    xs, ys = [], []
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'META'): continue
        oe = o.evaluated_get(dg)
        try: me = oe.to_mesh()
        except Exception: continue
        if me is None: continue
        mw = oe.matrix_world
        for v in me.vertices:
            p = mi @ (mw @ v.co); xs.append(p.x); ys.append(p.y)
        oe.to_mesh_clear()
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    half = max(max(xs) - cx, max(ys) - cy)
    s = 2 * half / (1 - 2 * margin)
    cam.data.ortho_scale = s
    cam.data.shift_x = cx / s; cam.data.shift_y = cy / s

# ---------------------------------------------------------------- materiali
_MAT = {}
def mat(nome, col, rough=0.62, metal=0.0, emit=0.0, coat=0.0):
    if nome in _MAT: return _MAT[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = 0.3
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if coat > 0:
        try: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.15
        except Exception: pass
    _MAT[nome] = m
    return m

def m_avorio(): return mat("avorio", AVORIO)
def m_bianco(): return mat("bianco", BIANCO, rough=0.5)
def m_scuro(): return mat("scuro", SCURO, rough=0.9)
def m_ferro(): return mat("ferro", FERRO, rough=0.45, metal=0.5)
def m_oro(): return mat("oro", ORO, rough=0.3, metal=1.0)
def m_rosso_scuro(): return mat("rosso_scuro", ROSSO_SCURO, rough=0.5)

# ---------------------------------------------------------------- forme
def smussa(pts, r, n=6):
    """Arrotonda gli spigoli di un poligono 2D chiuso (curva quadratica a ogni vertice)."""
    out = []
    k = len(pts)
    for i in range(k):
        p = V(pts[i]); a = V(pts[i - 1]); b = V(pts[(i + 1) % k])
        da, db = (a - p), (b - p)
        d = min(r, 0.45 * da.length, 0.45 * db.length)
        p0 = p + da.normalized() * d; p2 = p + db.normalized() * d
        for j in range(n + 1):
            t = j / n
            q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p + t * t * p2
            out.append((q.x, q.y))
    return out

def arco_pts(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def piastra(nome, contorni, materiale, spessore=0.08, smusso=0.06, z=0.0, ris=4):
    """Rilievo da contorni 2D chiusi (il primo e' il bordo esterno, gli altri buchi): curva riempita, estrusa e smussata."""
    cu = bpy.data.curves.new(nome, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = spessore; cu.bevel_depth = smusso; cu.bevel_resolution = ris
    for c in contorni:
        sp = cu.splines.new('POLY'); sp.points.add(len(c) - 1)
        for i, (x, y) in enumerate(c): sp.points[i].co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(nome, cu)); o.location.z = z
    cu.materials.append(materiale)
    return o

def in_piedi(o, y=0.0):
    """Gira un rilievo del piano XY perche' guardi verso -Y (davanti), per le icone 'in piedi'."""
    o.rotation_euler = (math.radians(90), 0, 0); o.location.y = y
    return o

def a_mesh(o):
    select_only(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object
    return o

def superficie(objs, x, y):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = bpy.context.scene.ray_cast(dg, V((x, y, 10)), V((0, 0, -1)))
    return loc.z if hit else 0.0

class Blob:
    """Metaball cotto in mesh liscia."""
    def __init__(self, name, res=0.02):
        self.mb = bpy.data.metaballs.new(name); self.mb.resolution = res; self.mb.render_resolution = res
        self.mb.threshold = 0.6
        self.ob = link(bpy.data.objects.new(name, self.mb)); self.name = name
    def ell(self, c, r, size, stiff=2.0):
        e = self.mb.elements.new(); e.co = c; e.radius = r; e.stiffness = stiff
        e.type = 'ELLIPSOID'; e.size_x, e.size_y, e.size_z = size; return e
    def ball(self, c, r, stiff=2.0):
        e = self.mb.elements.new(); e.co = c; e.radius = r; e.stiffness = stiff; return e
    def bake(self, materiale, voxel=0.015):
        select_only(self.ob)
        bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object; o.name = self.name
        m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
        bpy.ops.object.modifier_apply(modifier="rm")
        s = o.modifiers.new("sm", 'SMOOTH'); s.factor = 0.8; s.iterations = 8
        bpy.ops.object.modifier_apply(modifier="sm")
        bpy.ops.object.shade_smooth()
        o.data.materials.append(materiale)
        return o

def scatola(nome, loc, dim, materiale, smusso=0.04, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = nome; o.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new("bv", 'BEVEL'); bv.width = smusso; bv.segments = seg
    bpy.ops.object.shade_smooth()
    o.data.materials.append(materiale)
    return o

def sfera(nome, loc, r, materiale, scala=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=loc)
    o = bpy.context.active_object; o.name = nome; o.scale = scala
    bpy.ops.object.shade_smooth(); o.data.materials.append(materiale)
    return o

def cilindro(nome, loc, r, h, rot, materiale, smusso=0.03, scala=(1, 1, 1), vert=40):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vert, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = nome; o.scale = scala
    bv = o.modifiers.new("bv", 'BEVEL'); bv.width = smusso; bv.segments = 3; bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); o.data.materials.append(materiale)
    return o

# ---------------------------------------------------------------- icone
def forziere(grande=False):
    w = 0.95 if grande else 0.78          # mezza larghezza
    d, h, rl = 0.45, 0.58, 0.40          # mezza profondita', altezza del corpo, raggio del coperchio
    objs = [scatola("corpo", (0, 0, h / 2), (2 * w, 2 * d, h), m_avorio(), 0.05)]
    lid = cilindro("coperchio", (0, 0, h), d, 2 * w, (0, math.radians(90), 0), m_avorio(), 0.05, vert=48)
    lid.scale = (rl / d, 1, 1)            # asse locale X = Z del mondo: bombatura piu' bassa
    objs.append(lid)
    # orlo scuro tra corpo e coperchio
    objs.append(scatola("orlo", (0, 0, h + 0.005), (2 * w + 0.04, 2 * d + 0.04, 0.07), m_ferro(), 0.02))
    # bande di ferro
    xs = [-w * 0.55, w * 0.55] if not grande else [-w * 0.62, 0, w * 0.62]
    for i, x in enumerate(xs):
        objs.append(scatola("banda%d" % i, (x, 0, h / 2), (0.13, 2 * d + 0.05, h + 0.02), m_ferro(), 0.02))
        b = cilindro("bandac%d" % i, (x, 0, h), d + 0.025, 0.13, (0, math.radians(90), 0), m_ferro(), 0.02, vert=48)
        b.scale = ((rl + 0.025) / (d + 0.025), 1, 1); objs.append(b)
    # serratura
    lm = m_oro() if grande else m_ferro()
    objs.append(scatola("serratura", (0, -d - 0.03, h - 0.08), (0.26, 0.08, 0.3), lm, 0.03))
    objs.append(scatola("buco", (0, -d - 0.075, h - 0.12), (0.05, 0.02, 0.1), m_scuro(), 0.01))
    if grande:
        mo = m_oro()
        for x in xs:            # borchie dorate sulle bande
            for z in (0.14, 0.38):
                objs.append(sfera("b", (x, -d - 0.035, z), 0.05, mo))
        for sx in (-1, 1):      # angoli dorati
            for z in (0.07, h - 0.07):
                objs.append(scatola("ang", (sx * (w - 0.06), -d - 0.01, z), (0.16, 0.06, 0.16), mo, 0.03))
        for x in xs:
            objs.append(sfera("bc", (x, -0.18, h + rl * 0.93), 0.05, mo))
    return objs, 'piedi'

def teschio(corna=False):
    sk = Blob("teschio")
    sk.ell((0, 0.2, 0), 0.7, (1.0, 0.9, 0.5))          # cranio
    sk.ell((-0.3, -0.18, 0), 0.34, (1.0, 0.8, 0.55))    # zigomi
    sk.ell((0.3, -0.18, 0), 0.34, (1.0, 0.8, 0.55))
    sk.ell((0, -0.52, 0), 0.42, (1.0, 0.6, 0.5))        # mascella
    o = sk.bake(m_avorio())
    o.scale = (1.5, 1.5, 1.3); select_only(o); bpy.ops.object.transform_apply(scale=True)   # la soglia dei metaball lo rimpicciolisce
    objs = [o]
    zs = lambda x, y: superficie(objs, x, y)
    occhio_m = mat("occhio_rosso", (0.9, 0.04, 0.02), emit=2.0)
    for sx in (-1, 1):
        ex, ey = sx * 0.29, 0.0
        z0 = zs(ex, ey)
        objs.append(sfera("orbita", (ex, ey, z0 - 0.12), 0.215, m_scuro(), scala=(1.0, 0.92, 0.6)))
        if corna:
            objs.append(sfera("brace", (ex, ey, z0 - 0.03), 0.09, occhio_m, scala=(1, 0.9, 0.5)))
    # naso: triangolo rovesciato scuro
    nz = zs(0, -0.38)
    objs.append(piastra("naso", [smussa([(-0.1, -0.3), (0.1, -0.3), (0, -0.48)], 0.035)], m_scuro(), 0.02, 0.0, z=nz - 0.01))
    # denti: una fessura orizzontale e tre verticali, dentro la mascella
    by = -0.76
    objs.append(scatola("bocca", (0, by, zs(0, by) - 0.01), (0.5, 0.05, 0.08), m_scuro(), 0.012, 2))
    for i, x in enumerate((-0.15, 0.0, 0.15)):
        objs.append(scatola("dente%d" % i, (x, by, zs(x, by) - 0.01), (0.045, 0.2, 0.08), m_scuro(), 0.012, 2))
    if corna:
        mr = m_rosso_scuro()
        for sx in (-1, 1):
            h = Blob("corno")
            n = 22
            for i in range(n + 1):
                t = i / n
                x = sx * (0.58 + 0.45 * math.sin(t * 2.2))
                y = 0.5 + 1.0 * t ** 1.15
                h.ball((x, y, -0.05), 0.27 * (1 - t) ** 0.9 + 0.045, 2.0)
            co = h.bake(m_avorio(), voxel=0.012)
            co.data.materials.append(mr)
            for p in co.data.polygons:
                if p.center.y > 1.17: p.material_index = 1
            objs.append(co)
    return objs, 'piatto'

def arco(lato_ext=0.85, lato_int=0.55, h=0.95, base=-0.95):
    """Cornice ad arco (U rovesciata) in un solo contorno."""
    out = [(-lato_ext, base)] + arco_pts(0, h, lato_ext, math.pi, 0, 30)[0:] + [(lato_ext, base)]
    inn = [(lato_int, base)] + arco_pts(0, h, lato_int, 0, math.pi, 30) + [(-lato_int, base)]
    return out + inn

def portale(dentro):
    objs = [piastra("arco", [arco()], m_avorio(), 0.1, 0.06)]
    # chiave di volta e soglia
    objs.append(piastra("chiave", [smussa([(-0.13, 1.47), (0.13, 1.47), (0.18, 1.86), (-0.18, 1.86)], 0.04)], m_avorio(), 0.13, 0.05))
    objs.append(piastra("soglia", [smussa([(-1.0, -1.15), (1.0, -1.15), (1.0, -0.93), (-1.0, -0.93)], 0.05)], m_avorio(), 0.12, 0.05))
    # buio dentro
    buio = [(-0.6, -0.95)] + arco_pts(0, 0.95, 0.6, math.pi, 0, 30) + [(0.6, -0.95)]
    objs.append(piastra("buio", [buio], mat("nero", (0.008, 0.006, 0.005), rough=1.0), 0.01, 0.0, z=-0.08))
    if dentro == 'scala':
        # gradini che scendono nel buio: piu' stretti e piu' scuri salendo nell'immagine
        for i in range(4):
            t = i / 4
            hw = 0.52 * (1 - 0.3 * t)
            y0 = -0.9 + i * 0.36
            k = (1 - t) ** 1.3
            col = tuple(c * (0.22 + 0.78 * k) for c in AVORIO)
            objs.append(piastra("gradino%d" % i, [smussa([(-hw, y0), (hw, y0), (hw, y0 + 0.24), (-hw, y0 + 0.24)], 0.03)],
                                mat("grad%d" % i, col), 0.04, 0.03, z=-0.03 - 0.03 * i))
    else:
        freccia = [(0, 0.95), (0.42, 0.42), (0.17, 0.42), (0.17, -0.55), (-0.17, -0.55), (-0.17, 0.42), (-0.42, 0.42)]
        objs.append(piastra("freccia", [smussa(freccia, 0.06)], m_bianco(), 0.08, 0.05))
    return objs, 'piatto'

def freccia_pts(su=True, s=1.0, cx=0.0, cy=0.0):
    p = [(0, 1.0), (0.62, 0.3), (0.25, 0.3), (0.25, -0.9), (-0.25, -0.9), (-0.25, 0.3), (-0.62, 0.3)]
    return smussa([(cx + x * s, cy + (y if su else -y) * s) for x, y in (p if su else p[::-1])], 0.06 * s)

def porta_uscita():
    """Porta ad arco di legno con ferri, freccia bianca verso il basso davanti."""
    legno = mat("legno_porta", (0.30, 0.15, 0.06), rough=0.7)
    venatura = mat("fessura", (0.06, 0.03, 0.015), rough=0.9)
    w, hb, base = 0.72, 0.55, -1.0                 # mezza larghezza, altezza dell'imposta dell'arco, base
    porta = [(-w, base)] + arco_pts(0, hb, w, math.pi, 0, 32) + [(w, base)]
    cornice = [(-w - 0.2, base - 0.12)] + arco_pts(0, hb, w + 0.2, math.pi, 0, 32) + [(w + 0.2, base - 0.12)]
    objs = [piastra("cornice", [cornice], m_avorio(), 0.08, 0.06, z=-0.12),
            piastra("porta", [porta], legno, 0.08, 0.04)]
    # fessure tra le assi
    for x in (-0.36, 0.0, 0.36):
        top = hb + math.sqrt(max(0, w * w - x * x)) - 0.08
        objs.append(scatola("asse", (x, (base + top) / 2, 0.13), (0.035, top - base - 0.06, 0.03), venatura, 0.01, 1))
    # bandelle di ferro e chiodi
    for i, y in enumerate((-0.62, 0.62)):
        objs.append(scatola("ferro%d" % i, (0, y, 0.15), (2 * w - 0.08, 0.13, 0.05), m_ferro(), 0.02))
        for x in (-0.54, -0.18, 0.18, 0.54):
            objs.append(sfera("chiodo", (x, y, 0.18), 0.035, m_ferro(), scala=(1, 1, 0.6)))
    objs.append(piastra("freccia", [freccia_pts(False, 0.78, 0.0, -0.05)], m_bianco(), 0.08, 0.06, z=0.22))
    return objs, 'piatto'

def corda_ingresso():
    """Corda di canapa che pende da un anello, con nodo in fondo; freccia bianca verso l'alto accanto."""
    canapa = mat("canapa", (0.72, 0.53, 0.27), rough=0.8)
    objs = []
    cx = -0.38
    bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.07, location=(cx, 1.16, 0.05))
    an = bpy.context.active_object; bpy.ops.object.shade_smooth(); an.data.materials.append(m_ferro()); objs.append(an)
    # trefoli: ellissoidi inclinati alternati, leggermente ondeggianti
    y = 0.98; k = 0
    while y > -0.62:
        x = cx + 0.05 * math.sin(y * 3.0)
        s = sfera("trefolo", (x, y, 0.06), 0.17, canapa, scala=(1.0, 0.5, 0.8))
        s.rotation_euler.z = math.radians(38); objs.append(s)
        y -= 0.11; k += 1
    # nodo
    ny = -0.74
    nx = cx + 0.05 * math.sin(ny * 3)
    objs.append(sfera("nodo", (nx, ny, 0.08), 0.28, canapa, scala=(1.0, 0.8, 0.75)))
    objs.append(scatola("giro", (nx, ny + 0.02, 0.24), (0.46, 0.08, 0.06), mat("canapa_scura", (0.22, 0.13, 0.05), rough=0.9), 0.025))
    # sfilacciatura corta e fitta
    for i, a in enumerate((-12, -4, 4, 12)):
        r = math.radians(a)
        f = scatola("filo%d" % i, (nx + math.sin(r) * 0.5 + (i - 1.5) * 0.06, -1.08, 0.05), (0.07, 0.24, 0.06), canapa, 0.025, 2)
        f.rotation_euler.z = r; objs.append(f)
    objs.append(piastra("freccia", [freccia_pts(True, 0.72, 0.42, 0.0)], m_bianco(), 0.08, 0.06, z=0.1))
    return objs, 'piatto'

def bivacco():
    objs = []
    legno = mat("legno", (0.42, 0.28, 0.16), rough=0.75)
    taglio = m_avorio()
    for i, (ang, y) in enumerate([(22, 0.1), (-22, 0.1), (0, -0.25)]):
        L = 1.9 if i < 2 else 1.5
        a = math.radians(ang)
        if i < 2:
            loc = (0, y, 0.2); rot = (0, math.radians(90) - a, 0)
            lg = cilindro("ceppo%d" % i, loc, 0.16, L, rot, legno, 0.03)
            lg.rotation_euler = (0, math.radians(90), math.radians(ang * 1.6))
        else:
            lg = cilindro("ceppo%d" % i, (0, y, 0.16), 0.16, L, (0, math.radians(90), 0), legno, 0.03)
        objs.append(lg)
    # facce tagliate chiare del ceppo davanti
    for sx in (-1, 1):
        objs.append(cilindro("taglio", (sx * 0.76, -0.25, 0.16), 0.125, 0.04, (0, math.radians(90), 0), taglio, 0.01))
    # pietre attorno
    pietra = mat("pietra", (0.32, 0.30, 0.28), rough=0.85)
    for i, a in enumerate(range(0, 360, 40)):
        r = math.radians(a)
        objs.append(sfera("sasso%d" % i, (1.05 * math.cos(r), 0.55 * math.sin(r), 0.07), 0.15, pietra, scala=(1.2, 1, 0.65)))
    # fiamme a rilievo in piedi
    def lingua(cx, base, hgt, wd, lean=0.0, n=20):
        pts = []
        for i in range(n + 1):
            t = i / n
            y = base + hgt * t
            ww = wd * math.sin(math.pi * min(1, t * 1.05)) ** 0.8 * (1 - t) ** 0.25
            pts.append((cx + lean * t * t + ww, y))
        for i in range(n, -1, -1):
            t = i / n
            y = base + hgt * t
            ww = wd * math.sin(math.pi * min(1, t * 1.05)) ** 0.8 * (1 - t) ** 0.25
            pts.append((cx + lean * t * t - ww, y))
        return pts
    fu = mat("fiamma", (0.9, 0.16, 0.01), emit=0.9)
    gi = mat("fiamma_gialla", (1.0, 0.62, 0.08), emit=1.0)
    for (cx, hgt, wd, lean, y) in [(0, 1.55, 0.5, 0.08, 0.0), (-0.35, 1.0, 0.3, -0.12, -0.05), (0.35, 1.05, 0.3, 0.14, -0.05)]:
        objs.append(in_piedi(piastra("fiamma", [lingua(cx, 0.2, hgt, wd, lean)], fu, 0.08, 0.05), y=y))
    objs.append(in_piedi(piastra("cuore", [lingua(0.02, 0.24, 0.95, 0.27, 0.05)], gi, 0.05, 0.04), y=-0.16))
    return objs, 'piedi'

def segreto():
    # occhio: mandorla avorio, iride scura con bagliore, ciglia corte sopra
    n = 40
    sup = [(-1.0 + 2 * i / n, 0.62 * math.sin(math.pi * i / n) ** 0.9) for i in range(n + 1)]
    inf = [(1.0 - 2 * i / n, -0.5 * math.sin(math.pi * i / n) ** 0.9) for i in range(1, n)]
    objs = [piastra("mandorla", [sup + inf], m_avorio(), 0.08, 0.07)]
    iride = mat("iride", (0.10, 0.025, 0.02), rough=0.35)
    objs.append(cilindro("iride", (0, 0.05, 0.13), 0.38, 0.08, (0, 0, 0), iride, 0.03, vert=48))
    objs.append(cilindro("pupilla", (0, 0.05, 0.18), 0.17, 0.04, (0, 0, 0), m_scuro(), 0.015, vert=48))
    objs.append(sfera("luce", (-0.13, 0.19, 0.2), 0.065, m_bianco(), scala=(1, 1, 0.5)))
    for i, a in enumerate((-50, -25, 0, 25, 50)):
        r = math.radians(a)
        x = math.sin(r) * 0.62; y = 0.52 + math.cos(r) * 0.18
        c = piastra("ciglio%d" % i, [smussa([(-0.06, 0), (0.06, 0), (0.035, 0.32), (-0.035, 0.32)], 0.03)], m_avorio(), 0.04, 0.035)
        c.location = (x, y - 0.06, 0); c.rotation_euler.z = -r
        objs.append(c)
    return objs, 'piatto'

def raccolta():
    n = 36
    def bordo(sgn):
        pts = []
        for i in range(n + 1):
            t = i / n
            y = -0.85 + 1.85 * t
            w = 0.58 * math.sin(math.pi * t) ** 0.85 * (1 - 0.25 * t)
            pts.append((sgn * w + 0.12 * math.sin(t * 2.5), y))
        return pts
    sx_ = bordo(-1); dx_ = bordo(1)[::-1]
    verde = mat("foglia", (0.06, 0.40, 0.05), rough=0.22, coat=0.6)
    f = piastra("foglia", [sx_ + dx_[1:-1]], verde, 0.07, 0.08, ris=6)
    objs = [f]
    nerv = mat("nervatura", (0.02, 0.13, 0.015), rough=0.5)
    # nervatura centrale e laterali, incise come rilievo scuro sottile
    mid = [(0.12 * math.sin(t / 20 * 2.5) + 0.0, -0.85 + 1.75 * t / 20) for t in range(21)]
    for i in range(len(mid) - 1):
        a, b = V(mid[i]), V(mid[i + 1]); c = (a + b) / 2; d = b - a
        s = scatola("nerv", (c.x, c.y, 0.155), (0.04, d.length + 0.01, 0.02), nerv, 0.008, 1)
        s.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2; objs.append(s)
    for k, t in enumerate((0.3, 0.5, 0.7)):
        p = V(mid[int(t * 20)])
        for sg in (-1, 1):
            L = 0.38 * (1 - 0.4 * t)
            s = scatola("lat", (p.x + sg * L * 0.45, p.y + L * 0.3, 0.15), (0.03, L, 0.018), nerv, 0.006, 1)
            s.rotation_euler.z = -sg * math.radians(58); objs.append(s)
    # gambo
    gambo = mat("gambo", (0.05, 0.25, 0.04), rough=0.4)
    objs.append(piastra("gambo", [smussa([(-0.05, -0.8), (0.05, -0.8), (-0.08, -1.12), (-0.17, -1.12)], 0.03)], gambo, 0.05, 0.035))
    return objs, 'piatto'

def nemico():
    tri = smussa([(0, 1.0), (0.88, -0.65), (-0.88, -0.65)], 0.22, 10)
    rosso = mat("rosso", ROSSO, rough=0.35, coat=0.4)
    return [piastra("triangolo", [tri], rosso, 0.12, 0.12, ris=6)], 'piatto'

def tana():
    # scudo a goccia rovesciata, campo rosso scuro con orlo avorio
    def scudo(s):
        pts = [(-0.8 * s, 0.75 * s)]
        pts += [(0.8 * s * (1 - 2 * i / 10), 0.75 * s + 0.12 * s * math.sin(math.pi * i / 10)) for i in range(11)][::-1]
        pts = [(-0.8 * s, 0.75 * s)] + [(-0.8 * s + 1.6 * s * i / 10, 0.75 * s + 0.1 * s * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(0.8 * s, 0.75 * s)]
        for i in range(1, 20):
            t = i / 20
            pts.append((0.8 * s * math.cos(t * math.pi / 2) ** 0.8, 0.75 * s - 1.85 * s * math.sin(t * math.pi / 2) ** 1.2))
        pts.append((0, -1.1 * s))
        for i in range(19, 0, -1):
            t = i / 20
            pts.append((-0.8 * s * math.cos(t * math.pi / 2) ** 0.8, 0.75 * s - 1.85 * s * math.sin(t * math.pi / 2) ** 1.2))
        return smussa(pts, 0.05, 3)
    objs = [piastra("orlo", [scudo(1.0)], m_avorio(), 0.06, 0.05),
            piastra("campo", [scudo(0.82)], m_rosso_scuro(), 0.02, 0.04, z=0.1)]
    objs[1].location.y = -0.06
    lama = mat("lama", (0.86, 0.86, 0.84), rough=0.35, metal=0.3)
    impug = mat("impugnatura", (0.16, 0.08, 0.04), rough=0.7)
    for sg in (-1, 1):
        parts = []
        parts.append(piastra("lama", [smussa([(-0.1, -0.2), (0.1, -0.2), (0.1, 1.35), (0, 1.6), (-0.1, 1.35)], 0.02, 3)], lama, 0.03, 0.03, z=0.22))
        parts.append(piastra("guardia", [smussa([(-0.36, -0.3), (0.36, -0.3), (0.36, -0.17), (-0.36, -0.17)], 0.06)], m_avorio(), 0.04, 0.04, z=0.25))
        parts.append(piastra("manico", [smussa([(-0.065, -0.68), (0.065, -0.68), (0.065, -0.3), (-0.065, -0.3)], 0.02)], impug, 0.03, 0.03, z=0.22))
        parts.append(sfera("pomo", (0, -0.75, 0.28), 0.1, m_avorio(), scala=(1, 1, 0.6)))
        piv = link(bpy.data.objects.new("spada", None))
        for p in parts:
            p.parent = piv; p.location.y -= 0.42
        piv.rotation_euler.z = sg * math.radians(38); piv.location = (0, -0.1, (0.06 if sg > 0 else 0))
        objs += parts
    return objs, 'piatto'

def cursore():
    pts = smussa([(0, 1.0), (0.78, -0.85), (0, -0.42), (-0.78, -0.85)], 0.09, 6)
    return [piastra("freccia", [pts], m_bianco(), 0.1, 0.08, ris=5)], 'piatto'

ICONE = {
    "forziere": lambda: forziere(False),
    "forziere_grande": lambda: forziere(True),
    "teschio": lambda: teschio(False),
    "padrone": lambda: teschio(True),
    "uscita": porta_uscita,        # porta di legno con freccia giu' (si scende al piano dopo)
    "ingresso": corda_ingresso,    # corda di risalita con freccia su
    "bivacco": bivacco,
    "segreto": segreto,
    "raccolta": raccolta,
    "nemico": nemico,
    "tana": tana,
    "cursore": cursore,
}
# forzieri di tre quarti: si vede il fianco con la bombatura del coperchio
CAMERA = {"forziere": (-0.55, 1, -0.75), "forziere_grande": (-0.5, 1, -0.75)}

# ---------------------------------------------------------------- ritocco 2D (contorno e ombra)
def leggi_png(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)   # righe dal basso
    bpy.data.images.remove(img)
    return a

def scrivi_png(a, path):
    h, w = a.shape[:2]
    img = bpy.data.images.new("out", w, h, alpha=True)
    img.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)

def sposta(a, dx, dy):
    """Sposta un'immagine 2D di dx colonne e dy righe (righe dal basso: dy>0 = su)."""
    o = np.zeros_like(a)
    h, w = a.shape
    ys0, ys1 = max(0, dy), min(h, h + dy); xs0, xs1 = max(0, dx), min(w, w + dx)
    o[ys0:ys1, xs0:xs1] = a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return o

def dilata(a, r):
    o = a.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dd = dx * dx + dy * dy
            if dd == 0 or dd > r * r: continue
            # bordo morbido: la corona piu' esterna conta un po' meno
            f = 1.0 if dd <= (r - 1) ** 2 else 0.5
            np.maximum(o, sposta(a, dx, dy) * f, out=o)
    return o

def sfoca(a, r, passi=3):
    for _ in range(passi):
        for ax in (0, 1):
            p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], mode='edge')
            c = np.cumsum(p, axis=ax)
            if ax == 0: a = (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)
            else: a = (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)
    return a

def ritocca(src, dst):
    a = leggi_png(src)
    rgb, al = a[..., :3], a[..., 3]
    k = RES_RENDER // RES_OUT
    # contorno: ~3,5 px a 128
    ol = np.clip(dilata(al, int(3.6 * k)), 0, 1)
    # ombra: contorno spostato in basso a destra e sfumato
    sh = sfoca(sposta(ol, int(1.2 * k), -int(2.0 * k)), int(1.2 * k)) * 0.55
    cc = np.array(CONTORNO_SRGB, dtype=np.float32) / 255
    # composizione premoltiplicata: ombra, contorno, icona
    C = np.zeros_like(rgb); A = sh.copy()
    C = cc[None, None, :] * ol[..., None] + C * (1 - ol[..., None]); A = ol + A * (1 - ol)
    C = rgb * al[..., None] + C * (1 - al[..., None]); A = al + A * (1 - al)
    # riduzione a 128 con media a blocchi
    h = RES_RENDER // k
    C = C.reshape(h, k, h, k, 3).mean(axis=(1, 3)); A = A.reshape(h, k, h, k).mean(axis=(1, 3))
    out = np.zeros((h, h, 4), dtype=np.float32)
    out[..., :3] = np.where(A[..., None] > 1e-4, C / np.maximum(A[..., None], 1e-4), 0)
    out[..., 3] = A
    scrivi_png(out, dst)

def rendi(nome):
    clear(); setup_scene()
    _MAT.clear()
    objs, modo = ICONE[nome]()
    luci(modo)
    cam = camera_ortho(CAMERA.get(nome, (0, 0.3, -1) if modo == 'piatto' else (0, 1, -0.62)))
    fit_camera(cam, objs, margin=0.115)
    sc = bpy.context.scene
    tmp = os.path.join(OUT, "_tmp_" + nome + ".png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    dst = os.path.join(OUT, nome + ".png")
    ritocca(tmp, dst)
    try: os.remove(tmp)
    except Exception: pass
    print("[icone_mappa] scritto", dst)

# ---------------------------------------------------------------- anteprima
def ridim(a, n):
    """Ridimensiona (area) un'immagine HxWxC a n x n."""
    h = a.shape[0]
    idx = np.linspace(0, h, n + 1)
    out = np.zeros((n, n, a.shape[2]), dtype=np.float32)
    # matrice di pesi per area
    Wm = np.zeros((n, h), dtype=np.float32)
    for i in range(n):
        for j in range(h):
            lo, hi = max(idx[i], j), min(idx[i + 1], j + 1)
            if hi > lo: Wm[i, j] = hi - lo
    Wm /= Wm.sum(axis=1, keepdims=True)
    for c in range(a.shape[2]):
        out[..., c] = Wm @ a[..., c] @ Wm.T
    return out

def anteprima():
    nomi = list(ICONE)
    fondo = np.array(FONDO_ANTEPRIMA, dtype=np.float32) / 255
    cella = 140
    W = cella * len(nomi); H = 140 + 40 + 110
    sheet = np.zeros((H, W, 4), dtype=np.float32); sheet[..., :3] = fondo; sheet[..., 3] = 1
    for i, n in enumerate(nomi):
        p = os.path.join(OUT, n + ".png")
        if not os.path.exists(p): continue
        a = leggi_png(p)
        def sopra(img):
            pm = img[..., :3] * img[..., 3:4]
            return pm + fondo * (1 - img[..., 3:4])
        big = sopra(a)
        x0 = i * cella + 6
        sheet[H - 6 - 128:H - 6, x0:x0 + 128, :3] = big          # in alto (righe dal basso)
        piccolo = ridim(np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]]), 24)
        pc = piccolo[..., :3] + fondo * (1 - piccolo[..., 3:4])
        y24 = H - 6 - 128 - 10 - 24
        sheet[y24:y24 + 24, x0 + 52:x0 + 76, :3] = pc
        z = np.repeat(np.repeat(pc, 4, axis=0), 4, axis=1)
        sheet[6:6 + 96, x0 + 16:x0 + 112, :3] = z
    scrivi_png(sheet, ANTEPRIMA)
    print("[icone_mappa] anteprima", ANTEPRIMA)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    voglio = argv or (list(ICONE) + ["anteprima"])
    for n in voglio:
        if n == "anteprima": anteprima()
        elif n in ICONE: rendi(n)
        else: print("[icone_mappa] nome sconosciuto:", n)

main()
