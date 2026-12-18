import bpy, sys
from mathutils import Vector
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=argv[0])
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data
    for mi,m in enumerate(me.materials):
        ps=[p for p in me.polygons if p.material_index==mi]
        if not ps: continue
        cs=[o.matrix_world@p.center for p in ps]
        print("[PORT]", m.name, len(ps), "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f"%(min(c.x for c in cs),max(c.x for c in cs),min(c.y for c in cs),max(c.y for c in cs),min(c.z for c in cs),max(c.z for c in cs)))
    print("[PORT] oggetto", o.name, "posizione", tuple(o.location), "rot", tuple(o.rotation_euler), "scala", tuple(o.scale))
