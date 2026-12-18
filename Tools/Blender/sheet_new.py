"""anteprima: 6 pose (Idle, Walk, Run, Attack, Eat, Death) -> griglia PNG"""
import sys; sys.path.insert(0,'./bl')
import bpy, mathutils
name=sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=f"./bl/blend/{name}.blend")
from render import *
from PIL import Image
rig=bpy.data.objects["Armature"]; me=[o for o in bpy.data.objects if o.type=='MESH'][0]
bb=[me.matrix_world@mathutils.Vector(c) for c in me.bound_box]; mn=mathutils.Vector((min(v.x for v in bb),min(v.y for v in bb),min(v.z for v in bb))); mx=mathutils.Vector((max(v.x for v in bb),max(v.y for v in bb),max(v.z for v in bb)))
ctr=(mn+mx)/2; ext=max((mx-mn).x,(mx-mn).y,(mx-mn).z)
for t in rig.animation_data.nla_tracks: t.mute=True
poses=[("Shoot_Bow",0.55),("Shoot_Pistol",0.32),("Reload",0.5),("Drink",0.5),("Shoot_Bow",0.55),("Shoot_Pistol",0.32)]
imgs=[]
light=bpy.data.lights.new("s",'SUN'); lo=bpy.data.objects.new("s",light); bpy.context.collection.objects.link(lo); lo.rotation_euler=(0.8,0.2,0.6)
for pi,(an,ft) in enumerate(poses):
    act=bpy.data.actions.get(an)
    if not act: continue
    rig.animation_data.action=act; f=int(act.frame_range[0]+(act.frame_range[1]-act.frame_range[0])*ft); bpy.context.scene.frame_set(f)
    p=f"/tmp/sh_{an}.png"
    p=f"/tmp/sh_{pi}.png"; shot(p,((ctr.x+ext*1.6,ctr.y-ext*1.9,ctr.z+ext*0.8) if pi<4 else (ctr.x+ext*2.4,ctr.y,ctr.z)),(ctr.x,ctr.y,ctr.z*0.8),ortho=ext*1.55,res=(420,420)); imgs.append(Image.open(p).convert("RGB"))
W=Image.new("RGB",(420*3,420*((len(imgs)+2)//3)),(40,40,40))
for i,im in enumerate(imgs): W.paste(im,((i%3)*420,(i//3)*420))
W.save(f"./bl/sheet_{name}_new.png"); print("SHEET",len(imgs))
