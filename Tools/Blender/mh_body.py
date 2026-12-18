"""Corpo base La Gola dai dati CC0 di MakeHuman: mesh hm08, 163 ossa, pesi, morph target del creatore."""
import sys; sys.path.insert(0,'./bl')
from common import *
import json
MH="./mh/makehuman/data"; T=MH+"/targets"
GROUND=[0.0]
LAST_BUILD={}
def cv(x,y,z): return V((x*0.1, -z*0.1, y*0.1+GROUND[0]))   # MH (dm, Y su, +Z avanti) -> Blender (m, Z su, -Y avanti)
def load_obj():
    vs=[];vts=[];faces=[];cur=None
    for ln in open(MH+"/3dobjs/base.obj"):
        if ln.startswith('v '): p=ln.split(); vs.append((float(p[1]),float(p[2]),float(p[3])))
        elif ln.startswith('vt '): p=ln.split(); vts.append((float(p[1]),float(p[2])))
        elif ln.startswith('g '): cur=ln.split()[1]
        elif ln.startswith('f '):
            idx=[tuple(int(a) if a else 0 for a in t.split('/'))+(0,) for t in ln.split()[1:]]
            faces.append((cur,[(i[0]-1,i[1]-1) for i in idx]))
    return vs,vts,faces
_tcache={}
def target(path):
    if path in _tcache: return _tcache[path]
    d={}
    for ln in open(T+"/"+path):
        if ln[0]=='#' or not ln.strip(): continue
        p=ln.split(); d[int(p[0])]=(float(p[1]),float(p[2]),float(p[3]))
    _tcache[path]=d; return d
def combo(parts):  # [(path, weight)] -> delta dict
    out={}
    for p,w in parts:
        for i,(x,y,z) in target(p).items():
            a=out.get(i,(0,0,0)); out[i]=(a[0]+x*w,a[1]+y*w,a[2]+z*w)
    return out
def macro(g,m,w): return f"macrodetails/universal-{g}-young-{m}muscle-{w}weight.target"
def race(g,r='caucasian'): return f"macrodetails/{r}-{g}-young.target"
NEUTRAL=[(race('female'),0.5),(race('male'),0.5),(macro('female','average','average'),0.5),(macro('male','average','average'),0.5)]
def both(f): return [(f.replace('{s}','l'),1),(f.replace('{s}','r'),1)]
def diff(a,b,wa=1,wb=1): return [(a,wa),(b,-wb)]
KEYS={
 "Femminile": [(race('female'),0.5),(race('male'),-0.5),(macro('female','average','average'),0.5),(macro('male','average','average'),-0.5)],
 "Maschile":  [(race('male'),0.5),(race('female'),-0.5),(macro('male','average','average'),0.5),(macro('female','average','average'),-0.5)],
 "Tratti_Africani":[(race('female','african'),0.5),(race('male','african'),0.5),(race('female'),-0.5),(race('male'),-0.5)],
 "Tratti_Asiatici":[(race('female','asian'),0.5),(race('male','asian'),0.5),(race('female'),-0.5),(race('male'),-0.5)],
 "Anziano_M":[(race('male').replace('young','old'),1),(race('male'),-1)],
 "Anziano_F":[(race('female').replace('young','old'),1),(race('female'),-1)],
 "Petto_Piatto":[("breast/female-young-averagemuscle-averageweight-mincup-averagefirmness.target",1.0),(race('female'),-0.0)],
 "Muscoli":   [(macro('male','max','average'),0.5),(macro('male','average','average'),-0.5),(macro('female','max','average'),0.5),(macro('female','average','average'),-0.5)],
 "Gracile":   [(macro('male','min','average'),0.5),(macro('male','average','average'),-0.5),(macro('female','min','average'),0.5),(macro('female','average','average'),-0.5)],
 "Pesante":   [(macro('male','average','max'),0.5),(macro('male','average','average'),-0.5),(macro('female','average','max'),0.5),(macro('female','average','average'),-0.5)],
 "Magro":     [(macro('male','average','min'),0.5),(macro('male','average','average'),-0.5),(macro('female','average','min'),0.5),(macro('female','average','average'),-0.5)],
 "Seno":      [("breast/female-young-averagemuscle-averageweight-maxcup-averagefirmness.target",1)],
 "Seno_Sodo": [("breast/female-young-averagemuscle-averageweight-averagecup-maxfirmness.target",1)],
 "Seno_Volume":[("breast/breast-volume-vert-up.target",1)],
 "Seno_Piccolo":[("breast/female-young-averagemuscle-averageweight-mincup-averagefirmness.target",1)],
 "Glutei":    [("buttocks/buttocks-volume-incr.target",1)],
 "Glutei_Piccoli":[("buttocks/buttocks-volume-decr.target",1)],
 "Fianchi":   [("hip/hip-scale-horiz-incr.target",1),("hip/hip-scale-depth-incr.target",0.4)],
 "Fianchi_Stretti":[("hip/hip-scale-horiz-decr.target",1)],
 "Vita_Alta": [("hip/hip-waist-up.target",1)],
 "Pancia":    [("stomach/stomach-pregnant-incr.target",0.6)],
 "Addome_Tonico":[("stomach/stomach-tone-incr.target",1)],
 "Pettorali": [("torso/torso-muscle-pectoral-incr.target",1)],
 "Dorsali":   [("torso/torso-muscle-dorsi-incr.target",1),("torso/torso-vshape-incr.target",1)],
 "Spalle_Larghe":[("torso/torso-scale-horiz-incr.target",1)],
 "Busto_Profondo":[("torso/torso-scale-depth-incr.target",1)],
 "Cosce":     both("armslegs/{s}-upperleg-fat-incr.target")+both("armslegs/{s}-upperleg-muscle-incr.target"),
 "Cosce_Sottili": both("armslegs/{s}-upperleg-fat-decr.target"),
 "Polpacci":  both("armslegs/{s}-lowerleg-muscle-incr.target")+both("armslegs/{s}-lowerleg-fat-incr.target"),
 "Braccia":   both("armslegs/{s}-upperarm-muscle-incr.target")+both("armslegs/{s}-upperarm-shoulder-muscle-incr.target")+both("armslegs/{s}-lowerarm-muscle-incr.target"),
 "Braccia_Grasse": both("armslegs/{s}-upperarm-fat-incr.target")+both("armslegs/{s}-lowerarm-fat-incr.target"),
 "Orecchie_Elfo": both("ears/{s}-ear-shape-pointed.target")+both("ears/{s}-ear-scale-vert-incr.target"),
 "Orecchie_Grandi": both("ears/{s}-ear-scale-incr.target"),
 "Mascella":  [("chin/chin-width-incr.target",1),("chin/chin-bones-incr.target",1)],
 "Mento":     [("chin/chin-prominent-incr.target",1)],
 "Naso_Grande":[("nose/nose-volume-incr.target",1),("nose/nose-scale-vert-incr.target",0.5)],
 "Naso_Aquilino":[("nose/nose-hump-incr.target",1),("nose/nose-point-down.target",0.5)],
 "Naso_Piccolo":[("nose/nose-volume-decr.target",1)],
 "Labbra":    [("mouth/mouth-upperlip-volume-incr.target",1),("mouth/mouth-lowerlip-volume-incr.target",1)],
 "Testa_Squadrata":[("head/head-square.target",1)],
 "Testa_Ovale":[("head/head-oval.target",1)],
 "Viso_Vecchio":[("head/head-age-incr.target",1)],
 "Collo_Grosso":[("neck/neck-scale-horiz-incr.target",1),("neck/neck-scale-depth-incr.target",1)],
 "Mani_Grandi": both("armslegs/{s}-hand-scale-incr.target"),
 "Piedi_Grandi": both("armslegs/{s}-foot-scale-incr.target"),
}
RENAME={"wrist.L":"hand_l","wrist.R":"hand_r","head":"head","root":"pelvis_root"}
def build(name="SK_Gola_Corpo", keys=KEYS, groups=("body","helper-l-eye","helper-r-eye","helper-upper-teeth","helper-lower-teeth","helper-tongue"), extra_base=None, reset=True):
    if reset: clear()
    vs,vts,faces=load_obj()
    base_d=combo(NEUTRAL+(extra_base or []))
    pos=[V(v) for v in vs]
    for i,(x,y,z) in base_d.items(): pos[i]+=V((x,y,z))
    GROUND[0]=-min(pos[vi][1] for g,f in faces if g=='body' for vi,_ in f)*0.1
    used=sorted({vi for g,f in faces if g in groups for vi,_ in f})
    remap={o:n for n,o in enumerate(used)}
    me=bpy.data.meshes.new(name); fl=[[remap[vi] for vi,_ in f] for g,f in faces if g in groups]
    me.from_pydata([cv(*pos[o]) for o in used],[],fl); me.update()
    uv=me.uv_layers.new(name="UV"); k=0
    for g,f in faces:
        if g not in groups: continue
        for vi,ti in f: uv.data[k].uv=vts[ti] if ti>=0 else (0,0); k+=1
    # materiali per gruppo
    mats={"body":mat("M_Pelle",(0.78,0.58,0.47),0.55),"eye":mat("M_Occhi",(0.9,0.9,0.92),0.1),"teeth":mat("M_Denti",(0.9,0.88,0.8),0.3)}
    for m in mats.values(): me.materials.append(m)
    gi=[g for g,f in faces if g in groups]
    for p,g in zip(me.polygons,gi): p.material_index=0 if g=="body" else (1 if "eye" in g else 2)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    # rig
    sk=json.load(open(MH+"/rigs/default.mhskel"))
    def jpos(j): ids=sk['joints'][j]; return sum((cv(*pos[i]) for i in ids),V())/len(ids)
    arm=bpy.data.armatures.new("Armature"); rig=bpy.data.objects.new("Armature",arm); bpy.context.collection.objects.link(rig)
    active(rig); bpy.ops.object.mode_set(mode='EDIT')
    for bn,b in sk['bones'].items():
        e=arm.edit_bones.new(RENAME.get(bn,bn)); e.head=jpos(b['head']); e.tail=jpos(b['tail'])
        if (e.tail-e.head).length<1e-4: e.tail=e.head+V((0,0,0.01))
    for bn,b in sk['bones'].items():
        if b['parent']: arm.edit_bones[RENAME.get(bn,bn)].parent=arm.edit_bones[RENAME.get(b['parent'],b['parent'])]
    LAST_BUILD[name]=dict(pos=pos, sk=sk, ground=GROUND[0], keys=keys)
    gr=arm.edit_bones.new("root"); gr.head=(0,0,0); gr.tail=(0,0,0.2); arm.edit_bones["pelvis_root"].parent=gr
    # roll: usa i piani di rotazione MH
    for bn,b in sk['bones'].items():
        pl=sk['planes'].get(b.get('rotation_plane') or '',None)
        if pl:
            a,bb,c=[jpos(x) for x in pl]; n=(bb-a).cross(c-bb)
            if n.length>1e-6: arm.edit_bones[RENAME.get(bn,bn)].align_roll(n.normalized())
    bpy.ops.object.mode_set(mode='OBJECT')
    # pesi
    W=json.load(open(MH+"/rigs/default_weights.mhw"))['weights']
    for bn,lst in W.items():
        vg=o.vertex_groups.new(name=RENAME.get(bn,bn))
        for vi,w in lst:
            if vi in remap: vg.add([remap[vi]],w,'ADD')
    o.parent=rig; md=o.modifiers.new("Armature",'ARMATURE'); md.object=rig
    # shape keys
    o.shape_key_add(name="Basis")
    for kn,parts in keys.items():
        d=combo(parts); kb=o.shape_key_add(name=kn,from_mix=False); kb.value=0.0
        for oi,(x,y,z) in d.items():
            if oi in remap: kb.data[remap[oi]].co=kb.data[remap[oi]].co+V((x*0.1,-z*0.1,y*0.1))
    active(o); bpy.ops.object.shade_smooth()
    return o,rig
if __name__=="__main__":
    o,rig=build(); print(len(o.data.vertices),"verts",len(rig.data.bones),"bones",len(o.data.shape_keys.key_blocks),"keys")
    print("altezza", max(v.co.z for v in o.data.vertices)-min(v.co.z for v in o.data.vertices))
    bpy.ops.wm.save_as_mainfile(filepath="./bl/mh.blend")

def refit_skeleton(body, rig, name, values):
    """dopo aver cotto le morph: ricalcola le giunture come fa MakeHuman (baricentro dei vertici-giuntura, anche quelli
    degli helper non esportati) applicando le stesse morph, poi riappoggia i piedi a terra. Così lo scheletro segue il corpo vero."""
    B=LAST_BUILD.get(name)
    if not B: return
    pos=B["pos"]; sk=B["sk"]; G=B["ground"]; keys=B["keys"]
    delta={}
    for k,v in values.items():
        if not v or k not in keys: continue
        for i,(x,y,z) in combo(keys[k]).items():
            a=delta.get(i,(0,0,0)); delta[i]=(a[0]+x*v,a[1]+y*v,a[2]+z*v)
    def P(i):
        d=delta.get(i,(0,0,0)); x,y,z=pos[i]; return V(((x+d[0])*0.1, -(z+d[2])*0.1, (y+d[1])*0.1+G))
    def J(j): ids=sk['joints'][j]; return sum((P(i) for i in ids),V())/len(ids)
    mn=min(v.co.z for v in body.data.vertices)
    for v in body.data.vertices: v.co.z-=mn
    active(rig); bpy.ops.object.mode_set(mode='EDIT')
    for bn,b in sk['bones'].items():
        e=rig.data.edit_bones.get(RENAME.get(bn,bn))
        if not e: continue
        h=J(b['head'])-V((0,0,mn)); t=J(b['tail'])-V((0,0,mn)); roll=e.roll
        e.head=h; e.tail=t if (t-h).length>1e-4 else h+V((0,0,0.01)); e.roll=roll
    bpy.ops.object.mode_set(mode='OBJECT')
