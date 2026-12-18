"""anteprima frontale + 3/4 dietro di un modello del Velluto (posa di riposo, Workbench)"""
import sys; sys.path.insert(0,'./bl')
import bpy, mathutils
names=sys.argv[sys.argv.index("--")+1:]
from render import *
for name in names:
    bpy.ops.wm.open_mainfile(filepath=f"./bl/blend/{name}.blend")
    rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    if rig.animation_data:
        for t in rig.animation_data.nla_tracks: t.mute=True
        rig.animation_data.action=None
    for pb in rig.pose.bones: pb.rotation_quaternion=(1,0,0,0); pb.rotation_euler=(0,0,0); pb.location=(0,0,0)
    me=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith("SK_")][0]
    bb=[me.matrix_world@mathutils.Vector(c) for c in me.bound_box]; mn=mathutils.Vector([min(v[i] for v in bb) for i in range(3)]); mx=mathutils.Vector([max(v[i] for v in bb) for i in range(3)]); ctr=(mn+mx)/2; H=mx.z-mn.z
    shot(f"./bl/pv_{name}_f.png",(ctr.x,ctr.y-H*3,ctr.z),tuple(ctr),ortho=H*1.15,res=(600,900))
    shot(f"./bl/pv_{name}_b.png",(ctr.x+H*2,ctr.y+H*2.2,ctr.z+H*0.3),tuple(ctr),ortho=H*1.15,res=(600,900))
