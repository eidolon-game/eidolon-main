"""Grate swing for the centre-lane sprint, isolated from the gameplay trigger."""
import sys
import hashlib
from pathlib import Path
import bpy
import math
H=Path(__file__).resolve().parent
W=Path(sys.argv[-1]).resolve()
sys.path.insert(0,str(H.parent))
import motion as gate

A='B_Grate_Open'
B='B_Grate_40'
SPRINT='B_Kael_Sprint'
START,END=24,84
SPEED=6.5
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def distance(f):
    return -3.50+(f-START)*SPEED/60


def pose(f):
    if f<27:
        return gate.offset(24+(f-24)*4/3)
    if f<=64:
        return gate.offset(28+(f-27)*56/37)
    return gate.offset(84+f-64)


def build():
    source=H.parent/'Grate.blend'
    assert sha(source)=='99cd364f7b91ad890146c2607a2b4a966855a14595bc62610900e1cfc72a1b2f'
    assert sha(W/'Sprint.blend')=='1581b16902b9ae6d17732a0a9f3c076bce204c2d1d922fd2ad26c812724dccf9'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
    s=bpy.context.scene
    o=s.objects['SM_Descent_Grate']
    o.animation_data.action.use_fake_user=True
    o.animation_data.action=bpy.data.actions.new(B)
    for i in range(4*gate.END+1):
        f=i/4
        o.location,o.rotation_euler.z=pose(f)
        o.keyframe_insert('location',frame=f)
        o.keyframe_insert('rotation_euler',index=2,frame=f)
    for fc in o.animation_data.action.fcurves:
        for pt in fc.keyframe_points:
            pt.interpolation='LINEAR'
    s.timeline_markers.clear()
    for f,msg in [(24,'Segnale'),(27,'Sgancio'),(56,'Passaggio'),(64,'Battuta B'),(84,'Battuta A'),(92,'Riposo B')]:
        s.timeline_markers.new(msg,frame=f)
    s.frame_set(55)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'studio.blend'),compress=True)
    pilot=W.parent/'Kael.glb'
    assert sha(pilot)=='0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f'
    bpy.ops.import_scene.gltf(filepath=str(pilot),bone_heuristic='BLENDER')
    k=s.objects['Kael']
    for tr in k.animation_data.nla_tracks:
        tr.mute=True
    with bpy.data.libraries.load(str(W/'Sprint.blend')) as (_,lib):
        lib.actions=[SPRINT]
    act=bpy.data.actions[SPRINT]
    k.animation_data.action=act
    for fc in act.fcurves:
        for pt in fc.keyframe_points:
            pt.co.x-=81
        fc.update()
    k.rotation_mode='QUATERNION'
    k.rotation_quaternion=(0,0,0,1)
    for f in [START,END]:
        k.location=(0,distance(f),.003)
        k.keyframe_insert('location',frame=f,group='Studio')
    for fc in act.fcurves:
        if fc.data_path=='location':
            for pt in fc.keyframe_points:
                pt.interpolation='LINEAR'
    s.frame_start,s.frame_end=START,END
    k.hide_set(True)
    s.frame_set(55)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Passaggio_R02.blend'),compress=True)


if __name__=='__main__':
    build()
