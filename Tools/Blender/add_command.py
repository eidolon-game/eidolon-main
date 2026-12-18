"""Aggiunge l'animazione "Command" (il capo si impenna e ruggisce un ordine; il boss urla quando evolve) a tutte le creature
NON umanoidi che non ce l'hanno, partendo dai loro .blend, poi riesporta l'FBX.
La posa si ricava dallo scheletro: catena radice->testa, le ultime ossa si impennano, testa su, mascella aperta, zampe anteriori alzate.
Uso: python3 add_command.py [nomi...]  (senza nomi: tutte)"""
import sys, os, glob, math; sys.path.insert(0,'./bl')
import bpy
from mathutils import Quaternion as Q, Vector as V
from creature import export_rig_fbx, OUT

def ease(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)

def chain_to(rig, b):
    out=[];
    while b: out.append(b); b=b.parent
    return list(reversed(out))

def build_command(rig):
    bones=rig.data.bones
    heads=[b for b in bones if b.name.lower().startswith("head")]
    jaws=[b for b in bones if b.name.lower().startswith("jaw")]
    frontlegs=[b for b in bones if b.name.startswith("legF") and b.name.endswith("_01")]
    def lq(b, q):   # rotazione in spazio armatura -> spazio locale dell'osso
        R=b.matrix_local.to_3x3().to_quaternion(); return R.inverted()@q@R
    act=bpy.data.actions.new("Command"); act.use_fake_user=True
    if not rig.animation_data: rig.animation_data_create()
    rig.animation_data.action=act
    frames=40
    size=max((b.head_local.length for b in bones),default=1.0)
    if heads:
        h=heads[0]; ch=chain_to(rig,h)
        body=[b for b in ch if b!=h and b.name!="root"]
        f=h.head_local-ch[0].head_local; f.z=0
        if f.length<1e-4: f=V((0,-1,0))
        f.normalize(); n=f.cross(V((0,0,1))).normalized()
        front=body[-4:]
    for fr in range(0,frames+1,2):
        t=fr/frames; up=ease(t/0.3); down=ease((t-0.75)/0.25); k=up*(1-down); roar=k*(0.85+0.15*math.sin(t*40))
        rot={}; loc={}
        if heads:
            for i,b in enumerate(front): rot[b.name]=Q(n,0.16*(i+1)/len(front)*k)
            for hb in heads: rot[hb.name]=Q(n,0.35*k)
            for jb in jaws: rot[jb.name]=Q(n,-0.55*roar)
            for lb in frontlegs: rot[lb.name]=Q(n,0.75*k)
            loc["root"]=V((0,0,0.04*size*k))
        else:   # niente testa: si gonfia e trema
            for b in bones:
                if b.name=="root": continue
                rot[b.name]=Q(V((0,0,1)),0.08*k*math.sin(t*50+len(b.name)))
            loc["root"]=V((0,0,0.03*size*k))
        for pb in rig.pose.bones:
            q=rot.get(pb.name)
            pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=lq(bones[pb.name],q) if q else Q()
            pb.keyframe_insert("rotation_quaternion",frame=fr)
            l=loc.get(pb.name); b=bones[pb.name]
            pb.location=(b.matrix_local.to_3x3().inverted()@l) if l is not None else V((0,0,0)); pb.keyframe_insert("location",frame=fr)
    tr=rig.animation_data.nla_tracks.new(); tr.name="Command"; tr.strips.new("Command",0,act); tr.mute=True
    rig.animation_data.action=None
    return act

def process(name):
    path=f"./bl/blend/{name}.blend"
    if not os.path.exists(path): return "noblend"
    bpy.ops.wm.open_mainfile(filepath=path)
    rig=bpy.data.objects.get("Armature")
    if not rig: return "norig"
    if "upperarm01.L" in rig.data.bones: return "umanoide"
    if "Command" in bpy.data.actions: return "ce_gia"
    me=[o for o in bpy.data.objects if o.type=='MESH']
    if not me: return "nomesh"
    build_command(rig)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    export_rig_fbx(rig, me[0], f"{OUT}/Creatures/SK_{name}.fbx")
    return "OK"

if __name__=="__main__":
    names=[a for a in sys.argv[1:]] or sorted(os.path.basename(f)[3:-4] for f in glob.glob(f"{OUT}/Creatures/SK_*.fbx"))
    for n in names:
        try: print("CMD",n,process(n),flush=True)
        except Exception as e: print("CMD",n,"FAIL",e,flush=True)
