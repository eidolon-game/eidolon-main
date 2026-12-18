import bpy, sys, math
argv=sys.argv[sys.argv.index("--")+1:]; FBX, OUT = argv[0], argv[1]; ACTS = argv[2].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX, automatic_bone_orientation=False, primary_bone_axis='Y', secondary_bone_axis='X')
arm = next(o for o in bpy.data.objects if o.type=='ARMATURE')
sc = bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=360; sc.render.resolution_y=480
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location=(2.2,-3.2,1.3); cam.rotation_euler=(math.radians(82),0,math.radians(34))
for a in ACTS:
    act = next((x for x in bpy.data.actions if x.name.endswith("|"+a) or x.name.endswith(a)), None)
    if not act: print("[ANTE] manca", a, [x.name for x in bpy.data.actions][:20]); continue
    arm.animation_data.action = act
    f0, f1 = act.frame_range; n=4
    for i in range(n):
        f = int(f0 + (f1-f0)*i/(n-1)); sc.frame_set(f)
        sc.render.filepath = "%s/%s_%02d.png" % (OUT, a, i); bpy.ops.render.render(write_still=True)
    print("[ANTE] ok", a)
