"""(21 nov) Estrae una variante da un albero Poly Haven (piu varianti in un glTF) e la salva da sola in GLB con le texture.
Uso: blender -b --python albero_estrai.py -- <in.gltf> <nome oggetto> <out.glb>"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
keep = [o for o in bpy.context.scene.objects if o.name.startswith(a[1])]
for o in list(bpy.context.scene.objects):
    if o not in keep: bpy.data.objects.remove(o)
for o in keep: o.location = (0, 0, 0)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=a[2], export_format='GLB', use_selection=True, export_image_format='AUTO')
print("ESTRATTO", [o.name for o in keep], a[2])
