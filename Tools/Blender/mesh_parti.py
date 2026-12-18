import bpy, sys
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=argv[0])
for o in bpy.data.objects:
    if o.type!='MESH': continue
    bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    print("[PARTI]", o.name, "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f"%(min(v.x for v in bb),max(v.x for v in bb),min(v.y for v in bb),max(v.y for v in bb),min(v.z for v in bb),max(v.z for v in bb)), "facce", len(o.data.polygons), "mat", [m.name for m in o.data.materials][:6])
    # facce quasi orizzontali in basso: la lastra
    me=o.data; low=[p for p in me.polygons if abs(p.normal.z)>0.95 and (o.matrix_world@p.center).z < 0.5]
    if low:
        xs=[(o.matrix_world@p.center).x for p in low]; ys=[(o.matrix_world@p.center).y for p in low]
        print("[PARTI]  facce orizzontali basse:", len(low), "x %.2f..%.2f y %.2f..%.2f"%(min(xs),max(xs),min(ys),max(ys)), "materiali", sorted(set(me.materials[p.material_index].name for p in low if me.materials)))
