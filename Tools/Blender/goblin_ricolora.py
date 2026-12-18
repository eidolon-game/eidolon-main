# Rimette una texture (corretta nei colori) sul goblin gia' fatto da goblin_3d.py, senza rifare la mesh.
# misura: rende la vista frontale con lo sfondo trasparente (per confrontare i colori con la foto)
# finale: render a 3/4, quattro viste, .fbx/.glb/.blend
# Uso: blender -b <goblin.blend> -P goblin_ricolora.py -- <texture.png> <cartella_out> <nome> <misura|finale>
import bpy, sys, os, math
from mathutils import Vector
import numpy as np

TEX, OUT, NOME, MODO = sys.argv[sys.argv.index("--") + 1:][:4]
sc = bpy.context.scene
ob = bpy.data.objects[NOME]
mat = ob.data.materials[0]
tn = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"][0]
nuova = bpy.data.images.load(TEX); nuova.name = NOME + "_colore"
vecchia = tn.image; tn.image = nuova
if vecchia and vecchia.users == 0: bpy.data.images.remove(vecchia)

cam = sc.camera
chiave = bpy.data.objects["Chiave"]; riemp = bpy.data.objects["Riempimento"]
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.2

pav = None
def pavimento():
    global pav
    bpy.ops.mesh.primitive_plane_add(size=10); pav = bpy.context.object; pav.name = "Pavimento"
    pm = bpy.data.materials.new("pav"); pm.use_nodes = True
    pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.22, 0.22, 1)
    pm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    pav.data.materials.append(pm)

def render(nome_file, ang, rx, ry):
    a_ = math.radians(ang); r = 3.4
    cam.location = (r * math.cos(a_), r * math.sin(a_), 1.0)
    cam.rotation_euler = (Vector((0, 0, 0.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for o, (dx, dy, dz) in ((chiave, (3.0, 0.4, 2.8)), (riemp, (2.4, -1.8, 0.9))):
        o.location = (dx * math.cos(a_) - dy * math.sin(a_), dx * math.sin(a_) + dy * math.cos(a_), dz)
        o.rotation_euler = (Vector((0, 0, 0.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.filepath = nome_file
    bpy.ops.render.render(write_still=True)

prova = os.path.join(OUT, "goblin_v2_lavoro", "prova"); os.makedirs(prova, exist_ok=True)
if MODO == "misura":
    sc.render.film_transparent = True; sc.cycles.samples = 32
    render(os.path.join(prova, NOME + "_misura.png"), 0, 832, 1040)
    sys.exit(0)

sc.render.film_transparent = False
pavimento()
sc.cycles.samples = 96
render(os.path.join(OUT, NOME + "_render.png"), 35, 1024, 1280)
sc.cycles.samples = 32
for ang in (0, 90, 180, 270):
    render(os.path.join(prova, f"{NOME}_vista_{ang}.png"), ang, 480, 600)
fogli = [bpy.data.images.load(os.path.join(prova, f"{NOME}_vista_{ang}.png")) for ang in (0, 90, 180, 270)]
arr = np.concatenate([np.array(i.pixels[:]).reshape(600, 480, 4) for i in fogli], axis=1)
vi = bpy.data.images.new("viste", 480 * 4, 600); vi.pixels = arr.ravel()
vi.filepath_raw = os.path.join(prova, "viste.png"); vi.file_format = "PNG"; vi.save()
bpy.data.objects.remove(pav)
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, NOME + ".fbx"), use_selection=True, path_mode="COPY", embed_textures=True,
                         axis_forward="X", axis_up="Z", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, NOME + ".glb"), use_selection=True, export_format="GLB")
nuova.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, NOME + ".blend"))
print("FATTO")
