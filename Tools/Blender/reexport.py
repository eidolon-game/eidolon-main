import sys; sys.path.insert(0,'./bl')
import bpy, glob, os
from creature import export_rig_fbx, OUT
for f in sorted(glob.glob("./bl/blend/*.blend")):
    n=os.path.basename(f)[:-6]
    bpy.ops.wm.open_mainfile(filepath=f)
    rig=bpy.data.objects.get("Armature"); me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==rig]
    if not rig or not me: print("skip",n); continue
    export_rig_fbx(rig, me[0], f"{OUT}/Creatures/SK_{n}.fbx"); print("RE",n,len(bpy.data.actions),flush=True)
