import sys; sys.path.insert(0,'./bl')
import bpy, mathutils
name=sys.argv[sys.argv.index("--")+1]; act=sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.open_mainfile(filepath=f"./bl/blend/{name}.blend")
from render import *
rig=bpy.data.objects["Armature"]; me=[o for o in bpy.data.objects if o.type=='MESH'][0]
for t in rig.animation_data.nla_tracks: t.mute=True
a=bpy.data.actions.get(act) or bpy.data.actions.get("Idle"); rig.animation_data.action=a; bpy.context.scene.frame_set(int(a.frame_range[1]*0.3))
dg=bpy.context.evaluated_depsgraph_get(); ev=me.evaluated_get(dg); pts=[ev.matrix_world@v.co for v in ev.data.vertices]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)]); c=(mn+mx)/2; e=max((mx-mn).x,(mx-mn).y,(mx-mn).z)
shot(f"/tmp/g_{name}.png",(c.x+e*0.5,c.y-e*1.8,c.z-e*0.25),tuple(c),ortho=e*1.15,res=(360,360))
