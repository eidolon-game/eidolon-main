# Render di confronto per un modello .glb qualsiasi: altezza 1,1 m, piedi a terra, studio grigio come per il goblin TripoSR.
# Esce <prefisso>_render.png (3/4) e <prefisso>_viste.png (0/90/180/270 gradi).
# Uso: blender -b -P goblin_viste.py -- <modello.glb> <prefisso> [rotazione_z_gradi=0] [modo=tutto|misura|estrai|hd] [texture.png] [esporta.glb]
#  misura: solo la vista frontale con sfondo trasparente (<prefisso>_misura.png) per colori_come_foto.py
#  estrai: salva la texture colore del modello in <prefisso>_colore.png
#  texture.png: sostituisce la texture colore; esporta.glb: salva il modello (girato, scalato, con la texture nuova)
import bpy, sys, os, math
from mathutils import Vector, Matrix
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
GLB, PRE = a[0], a[1]
ROT = float(a[2]) if len(a) > 2 else 0.0
MODO = a[3] if len(a) > 3 else "tutto"
TEX = a[4] if len(a) > 4 and a[4] != "-" else None
ESP = a[5] if len(a) > 5 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in ms:
    o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
co = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in ms])
mn, mx = co.min(0), co.max(0)
T = Matrix.Rotation(math.radians(ROT), 4, "Z") @ Matrix.Scale(1.1 / (mx[2] - mn[2]), 4) @ \
    Matrix.Translation(-Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2])))
for o in ms:
    o.data.transform(T)
    if not o.data.materials:   # solo forma: grigio argilla
        m = bpy.data.materials.new("argilla"); m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.45, 0.42, 1)
        o.data.materials.append(m)
for o in list(bpy.context.scene.objects):
    if o.type != "MESH": bpy.data.objects.remove(o)
def nodo_colore():
    for o in ms:
        for m in o.data.materials:
            for l in m.node_tree.links:
                if l.to_socket.name == "Base Color" and l.from_node.type == "TEX_IMAGE": return l.from_node
if MODO == "estrai":
    im = nodo_colore().image; im.filepath_raw = PRE + "_colore.png"; im.file_format = "PNG"; im.save(); print("FATTO"); sys.exit(0)
if TEX:
    nodo_colore().image = bpy.data.images.load(TEX)
if ESP:
    bpy.ops.object.select_all(action="DESELECT")
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    bpy.ops.export_scene.gltf(filepath=ESP, use_selection=True, export_format="GLB")
sc = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=10)
pm = bpy.data.materials.new("pav"); pm.use_nodes = True
pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.22, 0.22, 1)
bpy.context.object.data.materials.append(pm)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.2, 0.2, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
def luce(nome, en, size):
    d = bpy.data.lights.new(nome, "AREA"); d.energy = en; d.size = size
    o = bpy.data.objects.new(nome, d); sc.collection.objects.link(o); return o
chiave, riemp = luce("Chiave", 420, 3.0), luce("Riempimento", 90, 2.5)
cd = bpy.data.cameras.new("cam"); cd.lens = 75
cam = bpy.data.objects.new("Camera", cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = -0.2
def render(f, ang, rx, ry):
    a_ = math.radians(ang); cam.location = (3.4 * math.cos(a_), 3.4 * math.sin(a_), 1.0)
    cam.rotation_euler = (Vector((0, 0, 0.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for o, (dx, dy, dz) in ((chiave, (3.0, 0.4, 2.8)), (riemp, (2.4, -1.8, 0.9))):
        o.location = (dx * math.cos(a_) - dy * math.sin(a_), dx * math.sin(a_) + dy * math.cos(a_), dz)
        o.rotation_euler = (Vector((0, 0, 0.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
if MODO == "misura":
    bpy.data.objects.remove(bpy.data.objects["Plane"]); sc.render.film_transparent = True; sc.cycles.samples = 24
    render(PRE + "_misura.png", 0, 832, 1040); print("FATTO"); sys.exit(0)
if MODO == "hd":   # quattro viste grandi a sfondo trasparente, base per generare le viste nuove
    bpy.data.objects.remove(bpy.data.objects["Plane"]); sc.render.film_transparent = True; sc.cycles.samples = 48
    cam.data.lens = 60
    for ang in (0, 90, 180, 270): render(PRE + f"_hd{ang}.png", ang, 832, 1216)
    print("FATTO"); sys.exit(0)
sc.cycles.samples = 64; render(PRE + "_render.png", 35, 1024, 1280)
sc.cycles.samples = 24; fs = []
for ang in (0, 90, 180, 270):
    f = PRE + f"_v{ang}.png"; render(f, ang, 480, 600); fs.append(f)
arr = np.concatenate([np.array(bpy.data.images.load(f).pixels[:]).reshape(600, 480, 4) for f in fs], axis=1)
vi = bpy.data.images.new("viste", 1920, 600); vi.pixels = arr.ravel()
vi.filepath_raw = PRE + "_viste.png"; vi.file_format = "PNG"; vi.save()
for f in fs: os.remove(f)
print("FATTO")
