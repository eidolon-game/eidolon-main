import bpy, sys
def dump(path, tag):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
    for o in bpy.data.objects:
        if o.type=='ARMATURE':
            print(tag, "ARM", o.name, "scale", tuple(round(s,3) for s in o.scale), "bones", len(o.data.bones))
            for b in o.data.bones:
                print(tag, "B", b.name, "parent", b.parent.name if b.parent else "-", "head", tuple(round(v,3) for v in (o.matrix_world @ b.head_local)), "tail", tuple(round(v,3) for v in (o.matrix_world @ b.tail_local)))
    print(tag, "ACTIONS", [ (a.name, tuple(a.frame_range)) for a in bpy.data.actions][:40])
argv=sys.argv[sys.argv.index("--")+1:]
dump(argv[0], "GOLA"); dump(argv[1], "MIX")
