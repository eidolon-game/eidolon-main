"""(21 nov) Impostore di un albero: foto di lato su fondo trasparente (Eevee, ortografica) + tre piani incrociati con quella foto.
Gli alberi lontani diventano cartelli: il fogliame vero (card con trasparenza) costava 45 ms di scheda su 54 (pre-pass + base pass).
Uso: blender -b --python albero_impostore.py -- <albero.glb> <out.png> <out.glb>"""
import bpy, sys, math, bmesh
a = sys.argv[sys.argv.index("--") + 1:]
SRC, PNG, GLB = a[0], a[1], a[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
import mathutils
pts = [o.matrix_world @ mathutils.Vector(c) for o in obs for c in o.bound_box]
mn = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
H = mx.z - mn.z; W = max(mx.x - mn.x, mx.y - mn.y); print("INGOMBRO", mn, mx)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.film_transparent = True; sc.render.resolution_x = 512; sc.render.resolution_y = int(512 * H / W) if W > 0 else 1024
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(W, H)
cx, cy, cz = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2, (mn.z + mx.z) / 2
cam.location = (cx, cy - 50, cz); cam.rotation_euler = (math.radians(90), 0, 0)
sun = bpy.data.objects.new("sole", bpy.data.lights.new("sole", 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sun.data.energy = 3.0
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sc.render.filepath = PNG; bpy.ops.render.render(write_still=True); print("FOTO", PNG, sc.render.resolution_x, sc.render.resolution_y)
# tre piani incrociati, larghi W e alti H, base a z = mn.z
for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
me = bpy.data.meshes.new("Impostore"); bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
for k in range(3):
    ang = math.radians(k * 60); dx, dy = math.cos(ang) * W / 2, math.sin(ang) * W / 2
    v = [bm.verts.new((cx - dx, cy - dy, mn.z)), bm.verts.new((cx + dx, cy + dy, mn.z)), bm.verts.new((cx + dx, cy + dy, mx.z)), bm.verts.new((cx - dx, cy - dy, mx.z))]
    f = bm.faces.new(v)
    for l, (u, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (u, vv)
bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new("SM_Abete_Impostore", me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new("M_Abete_Impostore"); mat.use_nodes = True; nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
img = bpy.data.images.load(PNG); tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], bsdf.inputs["Alpha"])
try: mat.blend_method = 'CLIP'
except Exception: pass
mat.use_backface_culling = False; me.materials.append(mat)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True)
print("IMPOSTORE", GLB)
