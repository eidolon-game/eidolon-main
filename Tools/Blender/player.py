"""PROTAGONISTA: corpo base con TUTTE le morph del creatore (slider oltre 1 = massimi abbondanti), intimo che segue le morph, animazioni.
Più capelli e corna come mesh separate da attaccare al socket 'head'."""
import sys; sys.path.insert(0,'./bl')
from humanoid import *
import props
def build_player():
    h=Humanoid("Gola_Corpo",keys={},morphs_keep=True,skin=(0.78,0.6,0.5))
    for kb in h.mesh.data.shape_keys.key_blocks: kb.slider_min=-2.0; kb.slider_max=4.0
    um=h.mat("intimo",(0.12,0.1,0.09),0.85)
    h.wear([dict(name="Intimo",regions=["pelvis","thigh"],thick=0.006,zmin=0.78,zmax=1.02,m=um)])
    h.finish("warrior")
    o=h.mesh; print("keys",len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)
    h.export()
    return h
def hair_styles():
    OUTH=OUT+"/Capelli"; os.makedirs(OUTH,exist_ok=True)
    body,rig=mh_body.build(name="tmp"); hd=rig.data.bones["head"]; top=hd.head_local.lerp(hd.tail_local,0.62)
    origin=hd.head_local.copy()
    def make(name, fn, col=(0.08,0.06,0.05), res=0.008, voxel=0.007):
        clear_objs=[o for o in bpy.data.objects if o.name.startswith("hair")]
        hh=Body("hair",res=res,thr=0.5); extra=fn(hh); o=hh.bake(voxel=voxel,ratio=0.5) if hh.mb.elements else None
        if extra is not None: o=join([x for x in (o,extra) if x is not None])
        for v in o.data.vertices: v.co-=origin       # origine = socket head
        d=o.modifiers.new("d",'DISPLACE'); t=bpy.data.textures.new("strand",'WOOD'); t.wood_type='BANDNOISE'; t.noise_scale=0.01; d.texture=t; d.strength=0.004; applyall(o)
        setmat(o,mat("M_Capelli",col,0.45)); o.name="SM_Capelli_"+name; export_static(o,f"{OUTH}/SM_Capelli_{name}.fbx"); bpy.data.objects.remove(o); print("hair",name)
    def cap(hh,thick=1.0):
        hh.ball(top+V((0,0.012,0.0)),0.108*thick,(0.95,1.05,0.85))
    def corti(hh): cap(hh)
    def lunghi(hh):
        cap(hh)
        for k in range(13):
            a=(k/12-0.5)*2.6
            for i in range(16): t=i/15; hh.ball(top+V((math.sin(a)*(0.09+0.04*t),0.05+0.05*math.cos(a)+0.04*t,-0.02-0.55*t)),0.035*(1-0.5*t))
    def coda(hh):
        cap(hh)
        for i in range(18): t=i/17; hh.ball(top+V((0,0.12+0.05*t,-0.05-0.5*t)),0.04*(1-0.6*t)+0.01)
    def cresta(hh):
        for i in range(14): t=i/13; hh.ball(top+V((0,-0.08+0.2*t,0.07+0.04*math.sin(t*math.pi))),0.03,(0.6,1,1.8))
    def treccine(hh):
        cap(hh)
        for k in range(8):
            a=(k/7-0.5)*2.4
            for i in range(20): t=i/19; hh.ball(top+V((math.sin(a)*0.1+0.008*math.sin(t*30),0.07+0.04*t,-0.03-0.45*t)),0.016)
    def chignon(hh): cap(hh); hh.ball(top+V((0,0.1,0.06)),0.06)
    def selvaggi(hh):
        cap(hh,1.08)
        rng=random.Random(3)
        for k in range(40):
            a=rng.uniform(0,TAU); el=rng.uniform(-0.3,1.2); d=V((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el)*0.8+0.2,math.sin(el))).normalized()
            for i in range(6): t=i/5; hh.ball(top+d*(0.09+0.1*t),0.02*(1-0.6*t))
    def barba(hh):
        jw=rig.data.bones["jaw"]; c=jw.tail_local+V((0,-0.01,-0.02))
        for k in range(9):
            a=(k/8-0.5)*2.2
            for i in range(10): t=i/9; hh.ball(c+V((math.sin(a)*0.05*(1-t*0.5),-0.02*math.cos(a),-0.18*t)),0.022*(1-0.4*t))
    # ---- barbe (Barba 1..6 nel creatore): punti del viso misurati sul profilo del corpo base (mento, labbra, mascella)
    CH=V((0,-0.146,1.466)); LIPU=V((0,-0.160,1.514)); LIPL=V((0,-0.153,1.493))
    def jaw_pts(sx):   # dal mento all'orecchio lungo la mascella, poi la basetta
        return [CH, V((sx*0.022,-0.140,1.463)), V((sx*0.040,-0.122,1.465)), V((sx*0.054,-0.095,1.474)), V((sx*0.062,-0.075,1.500)), V((sx*0.068,-0.065,1.545))]
    def along(hh, pts, r0, r1, n=30, out=0.4):
        for i in range(n):
            t=i/(n-1); k=t*(len(pts)-1); a=int(min(k,len(pts)-2)); f=k-a; p=pts[a].lerp(pts[a+1],f)
            r=r0+(r1-r0)*t; nrm=V((p.x,p.y+0.04,0)).normalized() if (abs(p.x)+abs(p.y+0.04))>1e-4 else V((0,-1,0))
            hh.ball(p+nrm*r*out,r)
    def baffi(hh):
        for sx in(1,-1): along(hh,[LIPU+V((0,-0.002,0)),LIPU+V((sx*0.018,0.002,-0.003)),LIPU+V((sx*0.032,0.010,-0.014)),LIPU+V((sx*0.036,0.016,-0.028))],0.0075,0.004,16,0.5)
    def shell(region, thick, clump=0.004):
        """guscio di barba che segue la pelle: le facce del corpo dentro 'region', spinte fuori lungo la normale e ispessite"""
        import bmesh as _bm
        me=body.data; bm=_bm.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.normal_update()
        keep=[f for f in bm.faces if all(region(v.co) for v in f.verts)]
        nb=_bm.new(); vmap={}
        for f in keep:
            vs=[]
            for v in f.verts:
                if v.index not in vmap:
                    w=math.sin(v.co.x*400)*math.sin(v.co.z*380)
                    vmap[v.index]=nb.verts.new(v.co+v.normal*(0.0015+clump*(0.5+0.5*w)))
                vs.append(vmap[v.index])
            try: nb.faces.new(vs)
            except ValueError: pass
        bm.free(); m2=bpy.data.meshes.new("barba_shell"); nb.to_mesh(m2); nb.free()
        o=bpy.data.objects.new("barba_shell",m2); bpy.context.collection.objects.link(o)
        so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=thick; so.offset=1; sd=o.modifiers.new("sd",'SUBSURF'); sd.levels=1; applyall(o)
        return o
    def face_front(c): return c.y < -0.055 and c.z < 1.56
    def under_mouth(c): return c.z < 1.488 - 0.25*max(0,0.03-abs(c.x)) or abs(c.x) > 0.032   # lascia libere le labbra
    def below_cheek(c, top): return c.z < top + 0.55*max(0.0,abs(c.x)-0.03)
    def corta(hh):
        return shell(lambda c: face_front(c) and c.z > 1.44 and under_mouth(c) and below_cheek(c,1.49), 0.004, 0.002)
    def pizzetto(hh):
        return shell(lambda c: face_front(c) and abs(c.x) < 0.024 and 1.44 < c.z < 1.488, 0.007, 0.003)
    def folta(hh):
        baffi(hh)
        return shell(lambda c: face_front(c) and c.z > 1.405 and under_mouth(c) and below_cheek(c,1.505), 0.011, 0.006)
    def lunga(hh):
        baffi(hh)
        along(hh,[CH+V((0,-0.008,-0.01)),CH+V((0,-0.006,-0.08)),CH+V((0,0.002,-0.17)),CH+V((0,0.012,-0.24))],0.026,0.007,26,0.2)
        return shell(lambda c: face_front(c) and c.z > 1.42 and under_mouth(c) and below_cheek(c,1.495), 0.007, 0.004)
    def nanica(hh):   # barba da nano: folta, lunga fino al petto, due trecce
        baffi(hh)
        along(hh,[CH+V((0,-0.012,-0.02)),CH+V((0,-0.008,-0.10))],0.035,0.03,12,0.2)
        for sx in(1,-1):
            for i in range(12): t=i/11; hh.ball(CH+V((sx*0.02,-0.004+0.012*t,-0.11-0.15*t))+V((0.004*math.sin(t*20),0,0)),0.016*(1-0.3*t)+(0.004 if i%2 else 0))
        return shell(lambda c: face_front(c) and c.z > 1.40 and under_mouth(c) and below_cheek(c,1.51), 0.013, 0.007)
    # ---- CAPELLI v2: guscio sul cuoio capelluto vero (attaccatura misurata) + volumi dello stile ancorati alla nuca/cima
    import math as _m
    def scalp(c, strip=None):
        if c.z < 1.49 or V((c.x,c.y+0.05,0)).length > 0.14: return False
        a=abs(_m.atan2(c.x, -(c.y+0.05)))            # 0 = fronte, pi = nuca
        hl = 1.645 if a<0.5 else 1.645-0.06*(a-0.5)/0.8 if a<1.3 else 1.585 if a<1.9 else 1.585-0.09*(a-1.9)/(_m.pi-1.9)
        if abs(c.x)>0.068 and c.z<1.592 and -0.05<c.y<0.008: return False   # orecchie
        if strip is not None and abs(c.x)>strip: return False
        return c.z > hl
    TOP=V((0,-0.045,1.69)); NAPE=V((0,0.05,1.57)); CROWN=V((0,0.03,1.66))
    def hcorti(hh): return shell(lambda c: scalp(c), 0.012, 0.006)
    def hlunghi(hh):
        for k in range(15):
            a=(k/14-0.5)*3.0; b=V((_m.sin(a)*0.085,0.01+0.04*_m.cos(a),1.60))
            along(hh,[b,b+V((_m.sin(a)*0.02,0.02,-0.12)),b+V((_m.sin(a)*0.03,0.03,-0.28))],0.022,0.012,14,0.0)
        return shell(lambda c: scalp(c), 0.014, 0.007)
    def hcoda(hh):
        along(hh,[NAPE+V((0,0.0,0.03)),NAPE+V((0,0.04,0.0)),NAPE+V((0,0.06,-0.12)),NAPE+V((0,0.05,-0.30))],0.03,0.012,24,0.0)
        hh.ball(NAPE+V((0,0.015,0.03)),0.022)
        return shell(lambda c: scalp(c), 0.010, 0.004)
    def hcresta(hh):
        for i in range(16):
            t=i/15; a=-0.4+2.3*t; p=V((0,-0.045+0.11*_m.sin(a-0.2)*0.9,1.60+0.085*_m.cos(a-0.2)))   # arco sulla linea mediana
            n=V((0,p.y+0.045,p.z-1.60)).normalized(); along(hh,[p,p+n*0.09],0.022,0.006,8,0.0)
        return shell(lambda c: scalp(c,0.03), 0.010, 0.004)
    def htreccine(hh):
        for k in range(8):
            a=(k/7-0.5)*2.6; b=V((_m.sin(a)*0.07,0.03+0.02*_m.cos(a),1.585))
            for i in range(16): t=i/15; hh.ball(b+V((_m.sin(a)*0.02*t,0.025*t,-0.26*t))+V((0.004*_m.sin(t*30),0,0)),0.014*(1-0.3*t)+(0.004 if i%2 else 0))
        return shell(lambda c: scalp(c), 0.008, 0.003)
    def hchignon(hh):
        hh.ball(CROWN+V((0,0.03,0.0)),0.05,(1,1,0.85)); hh.ball(CROWN+V((0,0.045,-0.01)),0.04)
        return shell(lambda c: scalp(c), 0.009, 0.003)
    def hselvaggi(hh):
        import random as _r
        rng=_r.Random(3)
        for k in range(46):
            a=rng.uniform(0,6.28); el=rng.uniform(0.15,1.3); d=V((_m.cos(a)*_m.cos(el),_m.sin(a)*_m.cos(el)*0.9+0.15,_m.sin(el))).normalized()
            b=V((0,-0.03,1.60))+V((d.x*0.075,d.y*0.085,d.z*0.08)); along(hh,[b,b+d*rng.uniform(0.05,0.10)],0.02,0.005,8,0.0)
        return shell(lambda c: scalp(c), 0.016, 0.009)
    for n,f in [("Corti",hcorti),("Lunghi",hlunghi),("Coda",hcoda),("Cresta",hcresta),("Treccine",htreccine),("Chignon",hchignon),("Selvaggi",hselvaggi),("Barba_Nanica",nanica),
                ("Barba_Corta",corta),("Pizzetto",pizzetto),("Baffi",baffi),("Barba_Folta",folta),("Barba_Lunga",lunga)]:
        if len(sys.argv)>2 and n not in sys.argv[2:]: continue
        make(n,f,res=0.005, voxel=0.004)
def horns():
    OUTC=OUT+"/Corna"; os.makedirs(OUTC,exist_ok=True)
    body,rig=mh_body.build(name="tmp"); hd=rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.6); origin=hd.head_local.copy()
    hm=mat("M_Corna",(0.18,0.15,0.13),0.4)
    def seg_horn(base, pts, r0):
        objs=[]; prev=V(base)
        for i,p in enumerate(pts):
            p=V(p); r=r0*(1-i/len(pts))+0.002; objs.append(props._cone(prev,p,r,r*0.82,12)); prev=p
        return objs
    styles={
     # ariete: parte dalla tempia, gira all'indietro, scende e torna avanti accanto all'orecchio (spirale nel piano laterale y-z)
     "Montone": lambda s: seg_horn(c+V((s*0.07,0.02,0.07)),[c+V((s*(0.07+0.035*t), 0.02+0.08*math.sin(t*4.4)*(1-0.35*t)+0.035*t, 0.07+0.08*(math.cos(t*4.4)-1)*(1-0.35*t)+0.01)) for t in [k/14 for k in range(1,15)]],0.04),
     "Demone": lambda s: seg_horn(c+V((s*0.06,-0.02,0.09)),[c+V((s*(0.08+0.04*t),0.04*t,0.09+0.12*t)) for t in [k/6 for k in range(1,7)]],0.028),
     "Diavolo_Lunghe": lambda s: seg_horn(c+V((s*0.05,0,0.1)),[c+V((s*(0.06+0.05*t),0.12*t*t,0.1+0.28*t)) for t in [k/8 for k in range(1,9)]],0.03),
     "Toro": lambda s: seg_horn(c+V((s*0.09,0,0.05)),[c+V((s*(0.1+0.18*t),-0.06*t,0.05+0.12*t*t)) for t in [k/7 for k in range(1,8)]],0.032),
     "Cervo_Piccole": lambda s: seg_horn(c+V((s*0.05,0.0,0.1)),[c+V((s*0.06,0.02*t,0.1+0.1*t)) for t in [k/4 for k in range(1,5)]],0.014),
     "Corona_Ossea": lambda s: sum([seg_horn(c+V((s*0.04*k,0.0,0.11)),[c+V((s*0.05*k,0.01,0.11+0.05+0.02*(3-k)))],0.012) for k in range(1,4)],[]),
    }
    # radici sul cranio vero: raggio dal centro della testa nella direzione della radice, base affondata di 1 cm
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()); HC=V((0,-0.045,1.60))
    def root_on_skull(p):
        d=(p-HC).normalized(); hit=tree.ray_cast(HC+d*0.3,-d,0.3)
        return (hit[0]-d*0.01) if hit[0] is not None else p
    BASES={"Montone":V((0.07,0.02,0.07)),"Demone":V((0.06,-0.02,0.09)),"Diavolo_Lunghe":V((0.05,0,0.1)),"Toro":V((0.09,0,0.05)),"Cervo_Piccole":V((0.05,0.0,0.1)),"Corona_Ossea":V((0.08,0.0,0.11))}
    for n,f in styles.items():
        objs=[]
        for sx in(1,-1):
            part=join(f(sx)); b=c+V((sx*BASES[n].x,BASES[n].y,BASES[n].z)); off=root_on_skull(b)-b
            for v in part.data.vertices: v.co+=off
            objs.append(part)
        o=join(objs)
        for v in o.data.vertices: v.co-=origin
        setmat(o,hm); o.name="SM_Corna_"+n; export_static(o,f"{OUTC}/SM_Corna_{n}.fbx"); bpy.data.objects.remove(o); print("horn",n)
if __name__=="__main__":
    w=sys.argv[1] if len(sys.argv)>1 else "all"
    if w in("all","player"): build_player()
    if w in("all","hair") or (len(sys.argv)>1 and sys.argv[1]=="hair"): hair_styles()
    if w in("all","horns"): horns()
