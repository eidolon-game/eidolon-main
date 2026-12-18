# Pulisce una mesh da image-to-3D (TripoSR), ricostruisce una gamba (specchiando quella buona), la colora proiettando
# il riferimento frontale "delit" sul davanti e una versione senza viso su lati e retro (+ dettaglio procedurale),
# fa il bake in una texture, esporta .blend/.fbx/.glb, un render a 3/4 e quattro viste di controllo.
# Prima: Tools\Arte2D\delight.py <ref.png> <mask.png> <prefisso>  (crea <prefisso>_fronte.png e _retro.png)
# Uso: blender -b -P goblin_3d.py -- <mesh.glb> <prefisso_colori> <mask.png> <cartella_out> <nome> [triangoli=30000]
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
GLB, COL, MASK, OUT, NOME = a[:5]
TRI = int(a[5]) if len(a) > 5 else 30000
ALTEZZA = 1.1
# gamba: misurata con le sezioni della mesh (scala 1,1 m). La gamba buona e' sul lato -Y, il moncone sul lato +Y.
ASSE_Y = 0.012          # asse centrale del bacino (meta' tra gamba buona e moncone)
GAMBA_Z = 0.21          # la gamba buona si copia fino a quest'altezza (sopra c'e' lo straccio)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
for o in list(bpy.context.scene.objects):
    if o != ob: bpy.data.objects.remove(o)
ob.parent = None
ob.name = NOME
me = ob.data
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
me.transform(Matrix.Rotation(math.radians(-90), 4, "X"))   # TripoSR e' Z-up ma il glb e' letto come Y-up; il davanti e' gia' +X
for ca in list(me.color_attributes): me.color_attributes.remove(ca)

def isola_maggiore(me):
    bm = bmesh.new(); bm.from_mesh(me)
    visti, isole = set(), []
    for f in bm.faces:
        if f.index in visti: continue
        pila, isola = [f], []; visti.add(f.index)
        while pila:
            g = pila.pop(); isola.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in visti: visti.add(h.index); pila.append(h)
        isole.append(isola)
    isole.sort(key=len, reverse=True)
    bmesh.ops.delete(bm, geom=[f for i in isole[1:] if len(i) < 0.05 * len(isole[0]) for f in i], context="FACES")
    bm.to_mesh(me); bm.free()

isola_maggiore(me)
# scala 1,1 m, piedi a terra, centrato (come nella prima versione: le misure della gamba valgono qui)
co = np.array([v.co[:] for v in me.vertices]); mn, mx = co.min(0), co.max(0)
me.transform(Matrix.Translation(-Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]))))
me.transform(Matrix.Scale(ALTEZZA / (mx[2] - mn[2]), 4))

# --- gamba: via il moncone, copia speculare della gamba buona
bm = bmesh.new(); bm.from_mesh(me)
def tutte(f, cond): return all(cond(v.co) for v in f.verts)
moncone = [f for f in bm.faces if tutte(f, lambda c: c.z < 0.17 and c.y > 0.05)]
bmesh.ops.delete(bm, geom=moncone, context="FACES")
buona = [f for f in bm.faces if tutte(f, lambda c: c.z < GAMBA_Z and -0.25 < c.y < -0.03 and not (c.y < -0.15 and c.z > 0.13))]
dup = bmesh.ops.duplicate(bm, geom=buona)
nuovi_v = [e for e in dup["geom"] if isinstance(e, bmesh.types.BMVert)]
nuove_f = [e for e in dup["geom"] if isinstance(e, bmesh.types.BMFace)]
for v in nuovi_v: v.co.y = 2 * ASSE_Y - v.co.y
bmesh.ops.reverse_faces(bm, faces=nuove_f)
bm.to_mesh(me); bm.free()
print("gamba: facce copiate", len(buona), "moncone tolto", len(moncone))

# --- unione: remesh a voxel (salda gamba e bacino), poco smooth, decimazione
me.remesh_voxel_size = 0.004
me.use_remesh_fix_poles = True
bpy.ops.object.voxel_remesh()
isola_maggiore(me)
sm = ob.modifiers.new("smooth", "SMOOTH"); sm.factor = 0.5; sm.iterations = 2
bpy.ops.object.modifier_apply(modifier="smooth")
ntri = sum(len(p.vertices) - 2 for p in me.polygons)
if ntri > TRI:
    md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = TRI / ntri
    bpy.ops.object.modifier_apply(modifier="dec")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.shade_smooth()
co = np.array([v.co[:] for v in me.vertices]); mn, mx = co.min(0), co.max(0)
me.transform(Matrix.Translation(Vector((0, 0, -mn[2]))))
co = np.array([v.co[:] for v in me.vertices]); mn, mx = co.min(0), co.max(0)
print("DIM", mx - mn, "tri", sum(len(p.vertices) - 2 for p in me.polygons))
# controllo: due piedi a terra
piedi = co[co[:, 2] < 0.05][:, 1]
print("PIEDI y", np.round(np.percentile(piedi, [2, 25, 50, 75, 98]), 3) if len(piedi) else "nessuno")

# --- UV di proiezione frontale (camera su +X che guarda -X: destra immagine = +Y, alto = +Z)
mimg = bpy.data.images.load(MASK)
W, H = mimg.size
mp = np.array(mimg.pixels[:]).reshape(H, W, 4)[:, :, 0] > 0.5      # righe dal basso
rows = np.where(mp.any(1))[0]; cols = np.where(mp.any(0))[0]
r0, r1, c0, c1 = rows.min(), rows.max(), cols.min(), cols.max()
# la sagoma del modello e' un po' piu' stretta dell'immagine a causa della gamba rifatta: usiamo i limiti del corpo
uvp = me.uv_layers.new(name="Proiezione")
y_mn, y_mx = mn[1], mx[1]
for loop in me.loops:
    v = me.vertices[loop.vertex_index].co
    u = (c0 + (v.y - y_mn) / (y_mx - y_mn) * (c1 - c0)) / W
    w = (r0 + (v.z - mn[2]) / (mx[2] - mn[2]) * (r1 - r0)) / H
    uvp.data[loop.index].uv = (u, w)
uvb = me.uv_layers.new(name="UVMap"); me.uv_layers.active = uvb
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003)
bpy.ops.object.mode_set(mode="OBJECT")

# --- materiale di proiezione
fronte = bpy.data.images.load(COL + "_fronte.png"); retro = bpy.data.images.load(COL + "_retro.png")
mat = bpy.data.materials.new("proiezione"); mat.use_nodes = True
N = mat.node_tree.nodes; L = mat.node_tree.links
for n in list(N): N.remove(n)
outn = N.new("ShaderNodeOutputMaterial"); emi = N.new("ShaderNodeEmission")
uvn = N.new("ShaderNodeUVMap"); uvn.uv_map = "Proiezione"
tf = N.new("ShaderNodeTexImage"); tf.image = fronte; tf.extension = "EXTEND"
tr = N.new("ShaderNodeTexImage"); tr.image = retro; tr.extension = "EXTEND"
tl = N.new("ShaderNodeTexImage"); tl.image = bpy.data.images.load(COL + "_lati.png"); tl.extension = "EXTEND"
geo = N.new("ShaderNodeNewGeometry")
sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
# sui fianchi la proiezione frontale fa strisce: le rompiamo spostando le UV con un rumore (piu' forte dove |nx| e' piccolo)
tc = N.new("ShaderNodeTexCoord")
jn = N.new("ShaderNodeTexNoise"); jn.inputs["Scale"].default_value = 35; jn.inputs["Detail"].default_value = 3
L.new(tc.outputs["Object"], jn.inputs["Vector"])
jc = N.new("ShaderNodeVectorMath"); jc.operation = "SUBTRACT"; jc.inputs[1].default_value = (0.5, 0.5, 0.5)
L.new(jn.outputs["Color"], jc.inputs[0])
ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sep.outputs["X"], ab.inputs[0])
am = N.new("ShaderNodeMapRange"); am.inputs["From Min"].default_value = 0.0; am.inputs["From Max"].default_value = 0.7
am.inputs["To Min"].default_value = 0.012; am.inputs["To Max"].default_value = 0.0
L.new(ab.outputs[0], am.inputs["Value"])
js = N.new("ShaderNodeVectorMath"); js.operation = "SCALE"; L.new(jc.outputs[0], js.inputs[0]); L.new(am.outputs["Result"], js.inputs["Scale"])
ja = N.new("ShaderNodeVectorMath"); ja.operation = "ADD"; L.new(uvn.outputs["UV"], ja.inputs[0]); L.new(js.outputs[0], ja.inputs[1])
L.new(ja.outputs[0], tf.inputs["Vector"]); L.new(ja.outputs[0], tr.inputs["Vector"]); L.new(ja.outputs[0], tl.inputs["Vector"])
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.3; mr.inputs["From Max"].default_value = 0.3
L.new(sep.outputs["X"], mr.inputs["Value"])
mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
L.new(mr.outputs["Result"], mix.inputs["Factor"])
L.new(tr.outputs["Color"], mix.inputs[6]); L.new(tf.outputs["Color"], mix.inputs[7])
# fianchi (|nx| piccolo): la proiezione si stira, quindi colore per zona sfocato + dettaglio procedurale
sl = N.new("ShaderNodeMapRange"); sl.inputs["From Min"].default_value = 0.12; sl.inputs["From Max"].default_value = 0.45
sl.inputs["To Min"].default_value = 1.0; sl.inputs["To Max"].default_value = 0.0
L.new(ab.outputs[0], sl.inputs["Value"])
mixl = N.new("ShaderNodeMix"); mixl.data_type = "RGBA"
L.new(sl.outputs["Result"], mixl.inputs["Factor"]); L.new(mix.outputs[2], mixl.inputs[6]); L.new(tl.outputs["Color"], mixl.inputs[7])
# dettaglio procedurale: pieghe piu' scure (pointiness) e macchie di rumore, piu' forti dove non c'e' la foto (lati/retro)
pt = N.new("ShaderNodeMapRange"); pt.inputs["From Min"].default_value = 0.44; pt.inputs["From Max"].default_value = 0.56
pt.inputs["To Min"].default_value = 0.72; pt.inputs["To Max"].default_value = 1.12
L.new(geo.outputs["Pointiness"], pt.inputs["Value"])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 70; nz.inputs["Detail"].default_value = 8
nzr = N.new("ShaderNodeMapRange"); nzr.inputs["To Min"].default_value = 0.75; nzr.inputs["To Max"].default_value = 1.15
L.new(nz.outputs["Fac"], nzr.inputs["Value"])
det = N.new("ShaderNodeMath"); det.operation = "MULTIPLY"; L.new(pt.outputs["Result"], det.inputs[0]); L.new(nzr.outputs["Result"], det.inputs[1])
# sul davanti il dettaglio c'e' gia': ne teniamo un terzo
dm = N.new("ShaderNodeMix"); dm.data_type = "FLOAT"
L.new(mr.outputs["Result"], dm.inputs["Factor"]); L.new(det.outputs[0], dm.inputs[2]); dm.inputs[3].default_value = 1.0
dm2 = N.new("ShaderNodeMix"); dm2.data_type = "FLOAT"; dm2.inputs["Factor"].default_value = 0.35
L.new(dm.outputs[0], dm2.inputs[2]); L.new(det.outputs[0], dm2.inputs[3])
mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
L.new(mixl.outputs[2], mul.inputs[6])
cmb = N.new("ShaderNodeCombineColor")
for k in ("Red", "Green", "Blue"): L.new(dm2.outputs[0], cmb.inputs[k])
L.new(cmb.outputs[0], mul.inputs[7])
L.new(mul.outputs[2], emi.inputs["Color"]); L.new(emi.outputs[0], outn.inputs["Surface"])
me.materials.clear(); me.materials.append(mat)

sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 4
img = bpy.data.images.new(NOME + "_colore", 2048, 2048)
bk = N.new("ShaderNodeTexImage"); bk.image = img; N.active = bk; bk.select = True
sc.render.bake.margin = 8
bpy.ops.object.bake(type="EMIT")
os.makedirs(OUT, exist_ok=True)
img.filepath_raw = os.path.join(OUT, NOME + "_colore.png"); img.file_format = "PNG"; img.save()

fm = bpy.data.materials.new(NOME + "_pelle"); fm.use_nodes = True
bs = fm.node_tree.nodes["Principled BSDF"]
t2 = fm.node_tree.nodes.new("ShaderNodeTexImage"); t2.image = img
fm.node_tree.links.new(t2.outputs["Color"], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.7
try: bs.inputs["Subsurface Weight"].default_value = 0.05
except KeyError: pass
me.materials.clear(); me.materials.append(fm)
me.uv_layers.remove(me.uv_layers["Proiezione"])

# --- studio come nella foto: fondo grigio, luce grande morbida frontale-alta
bpy.ops.mesh.primitive_plane_add(size=10); pav = bpy.context.object; pav.name = "Pavimento"
pm = bpy.data.materials.new("pav"); pm.use_nodes = True
pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.22, 0.22, 1)
pm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
pav.data.materials.append(pm)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.2, 0.2, 0.2, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
def luce(nome, loc, en, size):
    d = bpy.data.lights.new(nome, "AREA"); d.energy = en; d.size = size
    o = bpy.data.objects.new(nome, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
cd = bpy.data.cameras.new("cam"); cd.lens = 75
cam = bpy.data.objects.new("Camera", cd); sc.collection.objects.link(cam); sc.camera = cam
chiave = luce("Chiave", (3.0, 0.4, 2.8), 420, 3.0)
riemp = luce("Riempimento", (2.4, -1.8, 0.9), 90, 2.5)
sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.2
def render(nome_file, ang, rx, ry):
    a_ = math.radians(ang); r = 3.4
    cam.location = (r * math.cos(a_), r * math.sin(a_), 1.0)
    cam.rotation_euler = (Vector((0, 0, 0.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    # la luce chiave segue la camera (sempre frontale-alta rispetto a chi guarda, come in studio)
    for o, (dx, dy, dz) in ((chiave, (3.0, 0.4, 2.8)), (riemp, (2.4, -1.8, 0.9))):
        o.location = (dx * math.cos(a_) - dy * math.sin(a_), dx * math.sin(a_) + dy * math.cos(a_), dz)
        o.rotation_euler = (Vector((0, 0, 0.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.filepath = nome_file
    bpy.ops.render.render(write_still=True)
render(os.path.join(OUT, NOME + "_render.png"), 35, 1024, 1280)
prova = os.path.join(OUT, "goblin_v2_lavoro", "prova"); os.makedirs(prova, exist_ok=True)
sc.cycles.samples = 32
for ang in (0, 90, 180, 270):
    render(os.path.join(prova, f"{NOME}_vista_{ang}.png"), ang, 480, 600)
# foglio con le 4 viste
fogli = [bpy.data.images.load(os.path.join(prova, f"{NOME}_vista_{ang}.png")) for ang in (0, 90, 180, 270)]
arr = np.concatenate([np.array(i.pixels[:]).reshape(600, 480, 4) for i in fogli], axis=1)
vi = bpy.data.images.new("viste", 480 * 4, 600); vi.pixels = arr.ravel()
vi.filepath_raw = os.path.join(prova, "viste.png"); vi.file_format = "PNG"; vi.save()

bpy.data.objects.remove(pav)
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, NOME + ".fbx"), use_selection=True, path_mode="COPY", embed_textures=True,
                         axis_forward="X", axis_up="Z", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, NOME + ".glb"), use_selection=True, export_format="GLB")
img.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, NOME + ".blend"))
print("FATTO", OUT, NOME)
