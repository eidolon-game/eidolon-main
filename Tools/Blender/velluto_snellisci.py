"""toglie le animazioni procedurali che il Velluto non usa e riesporta (sotto i 20 MB per il trasferimento)"""
import sys, os; sys.path.insert(0,'./bl')
import bpy
from creature import export_rig_fbx, OUT
TIENI_LOTTA={'Idle','Walk','Run','Attack','Attack2','Bite','Kiss','Jump','FlyingKick','Hurt','Death','Kneel','Dance','Talk','Command','Cast'}
TIENI_CIVILE={'Idle','Walk','Talk','Dance','Sit','SitTalk','Hurt','Death'}
for n in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=f'./bl/blend/{n}_ual.blend')
    tieni = TIENI_CIVILE if (n.startswith('Cortigiana_') or n=='Marito') else TIENI_LOTTA
    for a in list(bpy.data.actions):
        if a.name not in tieni: bpy.data.actions.remove(a)
    rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==rig and o.name.startswith('SK_')][0]
    p=f"{OUT}/Creatures/SK_{n}.fbx"; export_rig_fbx(rig, me, p)
    print('SNELLO',n,round(os.path.getsize(p)/1048576,1),'MB',sorted(a.name for a in bpy.data.actions),flush=True)
