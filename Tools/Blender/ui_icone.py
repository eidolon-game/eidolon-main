# Icone UI di La Gola: manina alla Dark Cloud, gemme sfaccettate, sfera, pietra grezza.
# Uso:  blender.exe -b --python D:\LaGola\Tools\Blender\ui_icone.py [-- nome1 nome2 ...]
# Senza nomi rende tutto. Nomi: manina_punta manina_presa gemma_<elem> gemma_bianca sfera_bianca pietra_grezza
# Uscita: D:\LaGola\Content_Raw\UI\*.png (RGBA 256x256, sfondo trasparente). Rende a 768 e riduce a 256.
import bpy, bmesh, math, os, sys, random, mathutils
V = mathutils.Vector
OUT = r"D:\LaGola\Content_Raw\UI"
RES_RENDER = 768
RES_OUT = 256
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- base
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def link(o):
    bpy.context.scene.collection.objects.link(o); return o

def select_only(o):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)

def setup_scene(freestyle=False, samples=48):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 16; sc.cycles.transmission_bounces = 16; sc.cycles.glossy_bounces = 8
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = RES_RENDER
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'
    try: sc.view_settings.view_transform = 'Standard'
    except Exception: pass
    sc.view_settings.look = 'None'
    sc.render.use_freestyle = freestyle
    if freestyle:
        sc.render.line_thickness_mode = 'ABSOLUTE'
        vl = bpy.context.view_layer
        vl.use_freestyle = True
        fs = vl.freestyle_settings
        fs.crease_angle = math.radians(120)
        ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("Linee")
        ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
        ls.select_by_edge_types = True
        ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
        ls.select_contour = True; ls.select_external_contour = True
        st = ls.linestyle or bpy.data.linestyles.new("Contorno")
        ls.linestyle = st
        st.color = (0.02, 0.02, 0.03); st.thickness = 7.0; st.thickness_position = 'CENTER'
        st.use_chaining = True; st.chaining = 'PLAIN'
        st.caps = 'ROUND'

def world_studio(strength=1.0, dark=(0.02, 0.02, 0.025), light=(0.9, 0.9, 0.95), p0=0.45, p1=0.75):
    """Mondo a gradiente (scuro sotto, chiaro sopra): da' contrasto a vetro e riflessi."""
    w = bpy.data.worlds.new("studio"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = p0; e[0].color = (*dark, 1)
    e[1].position = p1; e[1].color = (*light, 1)
    nt.links.new(ramp.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])

def area_light(name, loc, target, energy, size, color=(1, 1, 1), shape='RECTANGLE', size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color
    l.shape = shape; l.size = size
    if size_y: l.size_y = size_y
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def camera_ortho(direction, up=(0, 0, 1)):
    c = bpy.data.cameras.new("cam"); c.type = 'ORTHO'
    o = link(bpy.data.objects.new("cam", c))
    d = V(direction).normalized()
    o.location = -d * 20
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o

def fit_camera(cam, objs, margin=0.08, ortho_scale=None, center=None):
    """Inquadra gli oggetti: centro e scala ortografica (margine per lato in frazione)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mi = cam.matrix_world.inverted()
    xs, ys = [], []
    for o in objs:
        oe = o.evaluated_get(dg)
        try: me = oe.to_mesh()
        except Exception: continue
        if me is None: continue
        mw = oe.matrix_world
        for v in me.vertices:
            p = mi @ (mw @ v.co); xs.append(p.x); ys.append(p.y)
        oe.to_mesh_clear()
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    if center is not None: cx, cy = center
    half = max(max(xs) - cx, cx - min(xs), max(ys) - cy, cy - min(ys))
    if ortho_scale is None: ortho_scale = 2 * half / (1 - 2 * margin)
    cam.data.ortho_scale = ortho_scale
    cam.data.shift_x = cx / ortho_scale; cam.data.shift_y = cy / ortho_scale
    return ortho_scale, (cx, cy)

def render_to(name):
    sc = bpy.context.scene
    tmp = os.path.join(OUT, "_tmp_" + name + ".png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    img.scale(RES_OUT, RES_OUT)
    dst = os.path.join(OUT, name + ".png")
    img.filepath_raw = dst; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)
    try: os.remove(tmp)
    except Exception: pass
    print("[ui_icone] scritto", dst)

def pixel_of(cam, world_pt):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    p = world_to_camera_view(sc, cam, V(world_pt))
    return round(p.x * RES_OUT, 1), round((1 - p.y) * RES_OUT, 1)

# ---------------------------------------------------------------- materiali
def mat_guanto():
    m = bpy.data.materials.new("guanto"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.91, 0.88, 1)
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Specular IOR Level"].default_value = 0.35
    try:
        b.inputs["Coat Weight"].default_value = 0.15; b.inputs["Coat Roughness"].default_value = 0.25
    except Exception: pass
    return m

def mat_gemma(col, absorb=1.0, ior=1.9, rough=0.0):
    """Vetro colorato: superficie Glass + volume di assorbimento per l'ombra interna."""
    m = bpy.data.materials.new("gemma"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlass")
    gl.inputs["Color"].default_value = (*[0.35 + 0.65 * c for c in col], 1)
    gl.inputs["Roughness"].default_value = rough; gl.inputs["IOR"].default_value = ior
    nt.links.new(gl.outputs[0], out.inputs["Surface"])
    if absorb > 0:
        va = nt.nodes.new("ShaderNodeVolumeAbsorption")
        va.inputs["Color"].default_value = (*col, 1); va.inputs["Density"].default_value = absorb
        nt.links.new(va.outputs[0], out.inputs["Volume"])
    return m

def mat_sfera():
    """Cristallo liscio: vetro + bagliore interno (centro chiaro, bordo grigio-azzurro) per leggerlo anche piccolo."""
    m = bpy.data.materials.new("sfera"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlass"); gl.inputs["IOR"].default_value = 1.45; gl.inputs["Roughness"].default_value = 0.0
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.05; e[0].color = (1.0, 1.0, 1.0, 1)
    e[1].position = 0.9; e[1].color = (0.16, 0.18, 0.24, 1)
    nt.links.new(lw.outputs["Facing"], ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.8
    nt.links.new(ramp.outputs[0], em.inputs["Color"])
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 0.6
    nt.links.new(em.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m

def mat_pietra():
    m =bpy.data.materials.new("pietra"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    noi = nt.nodes.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 9; noi.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.10, 0.10, 0.10, 1); ramp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1)
    nt.links.new(noi.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
    noi2 = nt.nodes.new("ShaderNodeTexNoise"); noi2.inputs["Scale"].default_value = 30; noi2.inputs["Detail"].default_value = 10
    nt.links.new(noi2.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m

def mat_cristallo_grigio():
    m = bpy.data.materials.new("cristallo"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.62, 0.62, 0.64, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Transmission Weight"].default_value = 0.35
    b.inputs["IOR"].default_value = 1.6
    return m

# ---------------------------------------------------------------- manina
BLOB_K = float(os.environ.get('BLOB_K', '1.3'))

class Blob:
    """Metaball cotto in mesh liscia (come common.Body), per dita da cartone."""
    def __init__(self, name, res=0.012):
        self.mb = bpy.data.metaballs.new(name); self.mb.resolution = res; self.mb.render_resolution = res
        self.mb.threshold = 0.6
        self.ob = link(bpy.data.objects.new(name, self.mb)); self.name = name
    def ball(self, c, r, stiff=2.0):
        e = self.mb.elements.new(); e.co = c; e.radius = r * BLOB_K; e.stiffness = stiff; return e
    def ell(self, c, r, size, stiff=2.0):
        e = self.ball(c, r, stiff); e.type = 'ELLIPSOID'; e.size_x, e.size_y, e.size_z = size; return e
    def chain(self, pts, r, stiff=2.0):
        """Catena di capsule (dito a falangi) con raggio costante o lista di raggi."""
        rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        for i in range(len(pts) - 1):
            a, b = V(pts[i]), V(pts[i + 1]); d = b - a
            e = self.mb.elements.new(); e.type = 'CAPSULE'; e.co = (a + b) / 2
            e.radius = BLOB_K * (rs[i] + rs[i + 1]) / 2; e.size_x = max(0.005, d.length / 2); e.stiffness = stiff
            e.rotation = V((1, 0, 0)).rotation_difference(d.normalized())
        # niente sfere ai giunti: col campo additivo dei metaball fanno bernoccoli
    def bake(self, mat):
        select_only(self.ob)
        bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object; o.name = self.name
        m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.012; m.use_smooth_shade = True
        bpy.ops.object.modifier_apply(modifier="rm")
        s = o.modifiers.new("sm", 'SMOOTH'); s.factor = 0.8; s.iterations = 6
        bpy.ops.object.modifier_apply(modifier="sm")
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)
        print('[ui_icone] dim', self.name, tuple(round(x, 3) for x in o.dimensions))
        return o

def costruisci_mano(punta=True):
    """Mano destra vista di lato, dorso verso chi guarda, indice verso -X (sinistra).
    Proporzioni da cartone: palmo grosso, dita cicciotte. Ritorna (oggetti, pivot, punta locale)."""
    gm = mat_guanto(); objs = []
    p = Blob("palmo")
    p.ell((0.26, 0.0, 0.0), 0.42, (1.2, 0.65, 1.0))
    p.chain([(0.40, 0, -0.02), (0.74, 0, -0.03)], 0.21)          # polso
    objs.append(p.bake(gm))
    tip = None
    ind = Blob("indice")
    if punta:
        ind.chain([(0.08, -0.04, 0.20), (-0.30, -0.04, 0.22), (-0.60, -0.04, 0.23)], [0.125, 0.12, 0.12])
        ind.ball((-0.62, -0.04, 0.23), 0.11)
        tip = V((-0.61 - 0.128, -0.04, 0.23))
    else:
        ind.chain([(0.08, -0.04, 0.20), (-0.24, -0.04, 0.20)], 0.13)
    objs.append(ind.bake(gm))
    # medio, anulare, mignolo piegati: capsule tonde impilate, ognuna un po' piu' indietro
    for i, (z, r, ext) in enumerate([(0.02, 0.115, 0.22), (-0.15, 0.108, 0.18), (-0.30, 0.098, 0.12)]):
        f = Blob("dito%d" % i)
        y = 0.04 + i * 0.05
        f.chain([(0.10, y, z + 0.01), (-ext, y, z - 0.01)], r)
        objs.append(f.bake(gm))
    th = Blob("pollice")
    if punta:
        th.chain([(0.34, -0.22, -0.02), (0.08, -0.32, -0.05), (-0.13, -0.34, -0.08)], [0.14, 0.125, 0.118])
    else:
        th.chain([(0.34, -0.22, 0.04), (0.06, -0.36, 0.08), (-0.13, -0.40, -0.02)], [0.14, 0.125, 0.115])
    objs.append(th.bake(gm))
    # polsino: cilindro chiuso e smussato + rotolo verso la mano
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.27, depth=0.30, location=(0.93, 0, -0.03),
                                        rotation=(0, math.radians(90), 0))
    cy = bpy.context.active_object; cy.name = "polsino"
    bv = cy.modifiers.new("bv", 'BEVEL'); bv.width = 0.07; bv.segments = 5; bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); cy.data.materials.append(gm); objs.append(cy)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.075, major_segments=48, minor_segments=16,
                                     location=(0.77, 0, -0.03), rotation=(0, math.radians(90), 0))
    to = bpy.context.active_object; to.name = "rotolo"
    bpy.ops.object.shade_smooth(); to.data.materials.append(gm); objs.append(to)
    piv = link(bpy.data.objects.new("pivot", None))
    for o in objs: o.parent = piv
    piv.rotation_euler = (math.radians(-10), math.radians(-6), math.radians(-8))
    return objs, piv, tip

def luci_mano():
    world_studio(0.55, dark=(0.35, 0.35, 0.38), light=(0.8, 0.8, 0.85))
    area_light("key", (-3, -4, 4), (0, 0, 0), 900, 3.0)
    area_light("fill", (4, -3, 0.5), (0, 0, 0), 180, 4.0, color=(0.9, 0.93, 1.0))
    area_light("rim", (1, 4, 3), (0, 0, 0), 300, 2.0)

HAND_FIT = {}

def rendi_manina(punta):
    clear(); setup_scene(freestyle=True, samples=48)
    objs, piv, tip = costruisci_mano(punta)
    luci_mano()
    cam = camera_ortho((0, 1, 0))
    meshes = [o for o in objs if o.type in ('MESH', 'CURVE')]
    if punta:
        # bordo sinistro con margine ~6%, scala tenuta per la mano chiusa
        sc, c = fit_camera(cam, meshes, margin=0.06)
        HAND_FIT['scale'], HAND_FIT['center'] = sc, c
    else:
        if 'scale' not in HAND_FIT:
            clear(); return rendi_manina(True) or rendi_manina(False)
        fit_camera(cam, meshes, ortho_scale=HAND_FIT['scale'], center=HAND_FIT['center'])
    if tip is not None:
        bpy.context.view_layer.update()
        io = [o for o in objs if o.name == 'indice'][0]
        wpts = [io.matrix_world @ v.co for v in io.data.vertices]
        wt = min(wpts, key=lambda q: q.x)
        HAND_FIT['tip_px'] = pixel_of(cam, wt)
        print("[ui_icone] punta del dito (px su 256):", HAND_FIT['tip_px'])
    render_to("manina_punta" if punta else "manina_presa")

# ---------------------------------------------------------------- gemme
def mesh_brillante(r=1.0):
    """Taglio brillante semplificato: tavola, corona, cintura, padiglione, apice (scafo convesso)."""
    pts = []
    n = 8
    for i in range(n):                      # tavola
        a = 2 * math.pi * i / n + math.pi / n
        pts.append((0.55 * r * math.cos(a), 0.55 * r * math.sin(a), 0.36 * r))
    for i in range(n):                      # stelle della corona
        a = 2 * math.pi * i / n
        pts.append((0.80 * r * math.cos(a), 0.80 * r * math.sin(a), 0.22 * r))
    for i in range(2 * n):                  # cintura (sopra e sotto)
        a = 2 * math.pi * i / (2 * n) + math.pi / (2 * n)
        pts.append((r * math.cos(a), r * math.sin(a), 0.03 * r))
        pts.append((r * math.cos(a), r * math.sin(a), -0.03 * r))
    for i in range(n):                      # padiglione
        a = 2 * math.pi * i / n
        pts.append((0.55 * r * math.cos(a), 0.55 * r * math.sin(a), -0.45 * r))
    pts.append((0, 0, -0.95 * r))           # apice
    me = bpy.data.meshes.new("gemma"); bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts[:], edges=bm.edges[:])
    bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = False
    return link(bpy.data.objects.new("gemma", me))

def luci_gemma():
    world_studio(0.9, dark=(0.01, 0.01, 0.012), light=(0.85, 0.85, 0.9))
    area_light("key", (-2.5, -3, 4), (0, 0, 0), 900, 1.0)            # riflesso bianco netto
    area_light("strip", (3, -2, 2.5), (0, 0, 0), 250, 0.25, size_y=2.5)
    area_light("under", (0, 1, -3), (0, 0, 0), 200, 2.0)
    area_light("back", (0.5, 4, 1.5), (0, 0, 0), 300, 1.5)

ELEMENTI = {
    "fuoco": (1.0, 0.22, 0.04),
    "gelo":  (0.70, 0.95, 1.0),
    "tuono": (1.0, 0.93, 0.12),
    "vento": (0.72, 1.0, 0.78),
    "sacro": (1.0, 0.95, 0.78),
    "vuoto": (0.45, 0.12, 0.65),
    "acqua": (0.08, 0.32, 1.0),
    "erba":  (0.04, 0.72, 0.30),
    "bianca": (0.96, 0.96, 0.98),
}

def rendi_gemma(nome):
    clear(); setup_scene(samples=96)
    col = ELEMENTI[nome]
    g = mesh_brillante()
    dens = {"bianca": 0.4, "vuoto": 1.8, "gelo": 0.25, "vento": 0.3, "sacro": 0.35, "tuono": 0.5}.get(nome, 1.0)
    g.data.materials.append(mat_gemma(col, absorb=dens))
    g.rotation_euler = (math.radians(0), 0, math.radians(11))
    luci_gemma()
    cam = camera_ortho((0, 1, -0.62))          # dall'alto, ~32 gradi
    fit_camera(cam, [g], margin=0.07)
    render_to("gemma_" + nome)

def rendi_sfera():
    clear(); setup_scene(samples=96)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
    s = bpy.context.active_object; bpy.ops.object.shade_smooth()
    s.data.materials.append(mat_gemma((0.95, 0.97, 1.0), absorb=0.15, ior=1.5))
    luci_gemma()
    world_studio(1.0, dark=(0.25, 0.27, 0.32), light=(1.0, 1.0, 1.0), p0=0.45, p1=0.6)
    # pavimento scuro invisibile alla camera: nella sfera si vede capovolto (effetto sfera di cristallo)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -1.02))
    fl = bpy.context.active_object; fl.visible_camera = False; fl.visible_shadow = False
    fm = bpy.data.materials.new("pav"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.03, 0.04, 1)
    fl.data.materials.append(fm)
    cam = camera_ortho((0, 1, -0.3))
    fit_camera(cam, [s], margin=0.07)
    render_to("sfera_bianca")

def rendi_sfera_nera(nome="sfera_nera", base=(0.012, 0.01, 0.016), rim=(0.6, 0.3, 1.0), fondo=(0.02, 0.02, 0.03)):
    """Sfere lucide delle armi: nera (maledette, ossidiana con un filo viola) e bianca (benedette, perla con un filo d'oro)."""
    clear(); setup_scene(samples=96)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
    s = bpy.context.active_object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("sfera_nera"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (base[0], base[1], base[2], 1)
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["Specular IOR Level"].default_value = 1.0
    try:
        b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.0
    except Exception: pass
    s.data.materials.append(m)
    luci_gemma()
    world_studio(1.0, dark=fondo, light=(1.0, 1.0, 1.0), p0=0.45, p1=0.6)
    area_light("rim", (0, 4, 1.5), (0, 0, 0), 120, 3.0, color=rim)
    cam = camera_ortho((0, 1, -0.3))
    fit_camera(cam, [s], margin=0.07)
    render_to(nome)

def rendi_pietra():
    clear(); setup_scene(samples=64)
    random.seed(7)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0)
    r = bpy.context.active_object; r.name = "pietra"; r.scale = (1.25, 1.0, 0.75)
    tex = bpy.data.textures.new("n", 'VORONOI'); tex.noise_scale = 0.7
    d = r.modifiers.new("d", 'DISPLACE'); d.texture = tex; d.strength = 0.35; d.mid_level = 0.5
    tex2 = bpy.data.textures.new("n2", 'CLOUDS'); tex2.noise_scale = 0.35
    d2 = r.modifiers.new("d2", 'DISPLACE'); d2.texture = tex2; d2.strength = 0.2
    dec = r.modifiers.new("dec", 'DECIMATE'); dec.ratio = 0.08
    select_only(r)
    for m in ("d", "d2", "dec"): bpy.ops.object.modifier_apply(modifier=m)
    bpy.ops.object.shade_flat()
    r.data.materials.append(mat_pietra())
    objs = [r]
    cm = mat_cristallo_grigio()
    # cristalli esagonali con punta che spuntano dall'alto
    spec = [((-0.15, -0.1, 0.35), (-10, -8), 0.26, 1.25), ((0.35, 0.05, 0.3), (8, 28), 0.2, 0.95),
            ((-0.6, 0.1, 0.25), (-12, -38), 0.17, 0.8), ((0.15, -0.35, 0.25), (-30, 12), 0.14, 0.65),
            ((0.75, -0.1, 0.15), (5, 50), 0.12, 0.55), ((-0.35, -0.35, 0.2), (-35, -20), 0.11, 0.5)]
    for k, (loc, (rx, ry), rad, h) in enumerate(spec):
        bm = bmesh.new()
        ring_b = [bm.verts.new((rad * math.cos(a), rad * math.sin(a), -0.3)) for a in [i * math.pi / 3 for i in range(6)]]
        ring_t = [bm.verts.new((rad * math.cos(a), rad * math.sin(a), h)) for a in [i * math.pi / 3 for i in range(6)]]
        apex = bm.verts.new((0, 0, h + rad * 1.3))
        for i in range(6):
            j = (i + 1) % 6
            bm.faces.new((ring_b[i], ring_b[j], ring_t[j], ring_t[i]))
            bm.faces.new((ring_t[i], ring_t[j], apex))
        bm.faces.new(list(reversed(ring_b)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new("cr%d" % k); bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new("cr%d" % k, me)); o.location = loc
        o.rotation_euler = (math.radians(rx), math.radians(ry), random.random())
        o.data.materials.append(cm); objs.append(o)
    world_studio(0.35, dark=(0.05, 0.05, 0.06), light=(0.6, 0.6, 0.65))
    area_light("key", (-3, -4, 4), (0, 0, 0), 220, 2.0)
    area_light("fill", (4, -3, 1), (0, 0, 0), 40, 3.0)
    area_light("rim", (0, 4, 3), (0, 0, 0), 200, 2.0)
    cam = camera_ortho((0.15, 1, -0.45))
    fit_camera(cam, objs, margin=0.06)
    render_to("pietra_grezza")

# ---------------------------------------------------------------- main
def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    tutti = ["manina_punta", "manina_presa"] + ["gemma_" + e for e in ELEMENTI] + ["sfera_bianca", "pietra_grezza"]
    voglio = argv or tutti
    for n in voglio:
        if n == "manina_punta": rendi_manina(True)
        elif n == "manina_presa":
            if 'scale' not in HAND_FIT: rendi_manina(True)
            rendi_manina(False)
        elif n.startswith("gemma_"): rendi_gemma(n[6:])
        elif n == "sfera_bianca": rendi_sfera_nera("sfera_bianca", (0.5, 0.5, 0.48), (1.0, 0.8, 0.4), (0.06, 0.06, 0.08))
        elif n == "sfera_cristallo": rendi_sfera()
        elif n == "sfera_nera": rendi_sfera_nera()
        elif n == "pietra_grezza": rendi_pietra()
    if 'tip_px' in HAND_FIT:
        with open(os.path.join(OUT, "manina_punta.txt"), "w") as f:
            f.write("punta del dito (x,y) in pixel su %d: %s\n" % (RES_OUT, HAND_FIT['tip_px']))

main()
