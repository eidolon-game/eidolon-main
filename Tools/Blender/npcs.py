"""NPC DI SOGLIA — 13 abitanti con corpo MakeHuman, vestiti 'seconda pelle', capelli, oggetti di mestiere.
Ognuno deve 'farmare aura': silhouette riconoscibile, un dettaglio forte (mantello, arma, cicatrice, luce)."""
import sys; sys.path.insert(0,'./bl')
from humanoid import *
import props
from monsters_v4 import _hair_long
OUTN=OUT+"/Creatures"

def Hgt(h): return max(v.co.z for v in h.mesh.data.vertices)
def zr(h,f): return f*Hgt(h)
# ------------------------------------------------ capelli e barbe (metaball cotte, rigide sulla testa)
def _top(h,t=0.62): hd=h.rig.data.bones["head"]; return hd.head_local.lerp(hd.tail_local,t), (hd.tail_local-hd.head_local).length
def hair_short(h,col,vol=1.0,mohawk=False):
    """calotta di capelli come seconda pelle della testa (segue la forma vera del cranio) + ciocche"""
    from outfit import garment, finalize
    e=h.rig.data.bones["eye.L"].head_local; ez=e.z; ey=e.y
    def pr(c):
        if mohawk and abs(c.x)>0.035: return False
        return (c.z>ez+0.045 and c.y>ey+0.015) or (c.z>ez+0.075) or (c.y>ey+0.07 and c.z>ez-0.07)
    m=h.mats.get("capelli") or h.mat("capelli",col,0.55)
    g=garment(h.mesh,"Capelli",["head"],thick=0.012*vol*(2.2 if mohawk else 1),m=m,pred=pr); finalize([g])
    if g: h.garments=getattr(h,"garments",[])+[g]
    # ciocche irregolari sopra la calotta
    top,L=_top(h,0.7); b=Body("hs",res=0.008,thr=0.5); rng=random.Random(len(h.name))
    for k in range(25):
        u=rng.uniform(0,TAU); w=rng.uniform(0.35,1.2); d=V((math.cos(u)*math.cos(w),math.sin(u)*math.cos(w)+0.25,math.sin(w)))
        if mohawk and abs(d.x)>0.2: continue
        b.ball(top+d*L*0.55,0.02*vol)
    try: h.part(b.bake(voxel=0.008,ratio=0.5),"head",m)
    except Exception: pass
    return g
def hair_bun(h,col):
    hair_short(h,col,0.9); top,L=_top(h,0.8); s=prim("uv_sphere",radius=L*0.28,location=top+V((0,L*0.35,L*0.1)),segments=16,ring_count=8); return h.part(s,"head",h.mats["capelli"])
def braid(h,col,side=0,length=0.55):
    top,L=_top(h,0.5); b=Body("br",res=0.008,thr=0.5); st=top+V((side*L*0.5,L*0.5,-L*0.1))
    for i in range(22):
        t=i/21; p=st+V((side*0.02*t,0.02*t,-length*t)); b.ball(p+V((0.012*math.sin(t*40),0,0)),0.028*(1-0.4*t))
    return h.part(b.bake(voxel=0.008,ratio=0.5),"head",h.mats.get("capelli") or h.mat("capelli",col,0.55))
def beard(h,col,length=0.25,braided=False):
    hd=h.rig.data.bones["head"]; L=(hd.tail_local-hd.head_local).length; c=hd.head_local.lerp(hd.tail_local,0.18)+V((0,-L*0.42,0)); b=Body("bd",res=0.008,thr=0.5)
    for k in range(9):
        a=(k/8-0.5)*2.2
        for i in range(14):
            t=i/13; p=c+V((math.sin(a)*L*0.35*(1-0.6*t),-math.cos(a)*L*0.12-0.02*t,-length*t))
            b.ball(p,0.03*(1-0.5*t)*(1.2 if braided and abs(a)<0.3 else 1))
    for sx in(1,-1):   # baffi
        for i in range(8): t=i/7; b.ball(c+V((sx*L*0.18*t,-L*0.12,L*0.25-0.03*t)),0.018)
    return h.part(b.bake(voxel=0.008,ratio=0.5),"head",h.mats.get("capelli") or h.mat("capelli",col,0.55))
def tusks(h):
    hd=h.rig.data.bones["head"]; L=(hd.tail_local-hd.head_local).length; c=hd.head_local.lerp(hd.tail_local,0.22)
    for sx in(1,-1): h.part(props._cone(c+V((sx*L*0.12,-L*0.42,0)),c+V((sx*L*0.16,-L*0.52,L*0.22)),0.012,0.002,8),"head",h.mats.get("zanne") or h.mat("zanne",(0.88,0.84,0.7),0.35))
# ------------------------------------------------ oggetti
def hammer(p,m_w,m_i,L=0.7):
    hd=props._box(p+V((0,0,L*0.85)),(0.09,0.2,0.09)); hd.data.materials.append(m_i); hd2=props._box(p+V((0,0.14,L*0.85)),(0.07,0.06,0.07)); hd2.data.materials.append(m_i)
    sh=props._cyl(p+V((0,0,-0.12)),p+V((0,0,L*0.82)),0.016); sh.data.materials.append(m_w); return join([sh,hd,hd2])
def staff(p,m_w,top=None,L=1.7):
    s=props._cyl(p+V((0,0,-L*0.55)),p+V((0,0,L*0.45)),0.02); s.data.materials.append(m_w); ps=[s]
    if top: ps.append(top(p+V((0,0,L*0.45))))
    return join(ps)
def tankard(p,m_w,m_i):
    c=props._cyl(p+V((0,-0.06,-0.05)),p+V((0,-0.06,0.1)),0.045,14); c.data.materials.append(m_w)
    r=prim("torus",major_radius=0.046,minor_radius=0.006,location=p+V((0,-0.06,0.07))); r.data.materials.append(m_i); return join([c,r])
def satchel(h,c,m):
    b=props._box(c,(0.22,0.08,0.18),bev=0.3); b.data.materials.append(m); return h.part(b,"spine05" if "spine05" in h.rig.data.bones else "pelvis_root")
def bow_back(h,m_w,m_s):
    c=h.at("spine02",0.5,(0,0.17,0.05)); pts=[c+V((math.sin(t)*0.08,0,math.cos(t)*0.7*0.95)) for t in [(i/16-0.5)*math.pi for i in range(17)]]
    ps=[props._cyl(pts[i],pts[i+1],0.012,6) for i in range(16)]
    for p in ps: p.data.materials.append(m_w)
    s=props._cyl(pts[0],pts[-1],0.003,4); s.data.materials.append(m_s); ps.append(s)
    q=props._cyl(c+V((0.12,0.04,-0.25)),c+V((0.2,0.04,0.25)),0.05,10); q.data.materials.append(m_s); ps.append(q)
    for k in range(5): a=props._cyl(c+V((0.18+k*0.008,0.04,0.2)),c+V((0.2+k*0.008,0.04,0.42)),0.004,4); a.data.materials.append(m_w); ps.append(a)
    return h.part(join(ps),"spine02")
def wings(h,col,emit):
    sp=h.rig.data.bones["spine02"]; m=h.mat("ali",col,0.1,0,emit); ps=[]; k=Hgt(h)/1.75
    for sx in(1,-1):
        for up,sz in((1,(0.28,0.01,0.45)),(-1,(0.2,0.01,0.3))):
            w=prim("uv_sphere",radius=1,location=sp.tail_local+V((sx*0.22*k,0.08*k,(up*0.15+0.05)*k)),segments=20,ring_count=10); w.scale=tuple(x*k for x in sz); w.rotation_euler=(0,sx*up*0.6,0); applyall(w); ps.append(w)
    o=join(ps); setmat(o,m); return h.part(o,"spine02")
def medallion(h,m):
    c=h.at("spine01",0.7,(0,-0.14,0)); d=prim("cylinder",radius=0.05,depth=0.01,vertices=20,location=c,rotation=(math.pi/2,0,0)); ps=[d]
    for k in range(10): a=k/10*TAU; ps.append(props._cone(c+V((math.cos(a)*0.05,-0.005,math.sin(a)*0.05)),c+V((math.cos(a)*0.08,-0.005,math.sin(a)*0.08)),0.008,0,4))
    o=join(ps); setmat(o,m); return h.part(o,"spine01")
def cape(h,m,zmin_f=0.45,collar=False):
    pr=lambda c: c.y>0.0 or (collar and c.z>Hgt(h)*0.8)
    return dict(name="Mantello",regions=["torso","upperarm","pelvis","thigh","calf"],thick=0.03,zmin=zr(h,zmin_f),pred=pr,m=m)

def skirt(h,m,bottom_f=0.27,flare=1.6,pleats=14):
    """gonna rigida dal fianco al ginocchio (pelvis): si allarga, con pieghe verticali. Lunga fino al ginocchio per non far bucare le gambe camminando."""
    import bmesh
    H=Hgt(h); zw=H*0.56; zb=H*bottom_f
    ws=[v.co for v in h.mesh.data.vertices if abs(v.co.z-zw)<0.02 and abs(v.co.x)<0.2*H/1.75]; rw=max((V((v.x,v.y,0)).length for v in ws),default=0.15)+0.01
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=rw*flare,radius2=rw,depth=zw-zb,end_fill_type='NOTHING',location=(0,0.01,(zw+zb)/2))
    sk=bpy.context.object; so=sk.modifiers.new("s",'SOLIDIFY'); so.thickness=0.012
    bm=bmesh.new(); bm.from_mesh(sk.data)
    for v in bm.verts:
        a=math.atan2(v.co.y,v.co.x); f=1+0.045*math.sin(a*pleats)*(0.5-v.co.z/(zw-zb)); v.co.x*=f; v.co.y*=f
    bm.to_mesh(sk.data); bm.free(); sk.data.materials.append(m)
    return h.part(sk,"pelvis_root" if "pelvis_root" in h.rig.data.bones else "root")
def hood_cap(h,m):
    """cappuccio vero: calotta sferica attorno alla testa aperta davanti, con pelerina che scende sulle spalle (legata all'osso head)."""
    import bmesh
    hb=h.rig.data.bones["head"]; c=hb.head_local.lerp(hb.tail_local,0.58); r=(hb.tail_local-hb.head_local).length*0.66
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=20,radius=r,location=c); sk=bpy.context.object; sk.scale=(1.0,1.15,1.1); applyall(sk)
    bm=bmesh.new(); bm.from_mesh(sk.data)
    kill=[f for f in bm.faces if (f.calc_center_median().y<-r*0.2 and -r*0.95<f.calc_center_median().z<r*0.35) or f.calc_center_median().z<-r*0.85]   # coordinate locali; davanti aperto solo all'altezza del viso (sopra resta la visiera)
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    bm.to_mesh(sk.data); bm.free()
    so=sk.modifiers.new("s",'SOLIDIFY'); so.thickness=0.018; so.offset=1
    sk.data.materials.append(m); h.part(sk,"head")
    # pelerina: cono dal collo alle spalle
    nb=h.rig.data.bones.get("neck01") or hb; nz=nb.head_local.z
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r*2.3,radius2=r*1.0,depth=r*1.4,end_fill_type='NOTHING',location=(c.x,c.y+0.02,nz-r*0.25)); pe=bpy.context.object
    so=pe.modifiers.new("s",'SOLIDIFY'); so.thickness=0.014; pe.data.materials.append(m); return h.part(pe,"neck01" if "neck01" in h.rig.data.bones else "head")
def M(h):   # palette comune
    return dict(leather=h.mat("cuoio",(0.25,0.15,0.08),0.7),dark=h.mat("stoffa_scura",(0.08,0.08,0.09),0.85),linen=h.mat("lino",(0.75,0.7,0.6),0.9),
                wool=h.mat("lana",(0.35,0.25,0.18),0.95),iron=h.mat("ferro",(0.35,0.35,0.37),0.35,0.9),gold=h.mat("oro",(0.85,0.65,0.25),0.25,1),
                wood=h.mat("legno",(0.3,0.19,0.1),0.8),boots=h.mat("stivali",(0.12,0.08,0.05),0.6))
# ================================================================ I 13 DI SOGLIA
def NPC_Sela():
    h=Humanoid("NPC_Sela",keys={"Femminile":1,"Magro":0.7,"Orecchie_Elfo":2.2,"Naso_Piccolo":0.6,"Labbra":0.4,"Seno":0.2,"Testa_Ovale":0.8},scales={"root":1.06},skin=(0.82,0.76,0.72)); m=M(h)
    salt=h.mat("sale_nero",(0.05,0.05,0.06),0.2,0.3,(0.08,0.12,0.25))
    h.wear([dict(name="Tunica",regions=["torso","upperarm","pelvis","thigh"],thick=0.015,zmin=zr(h,0.42),m=m["dark"]),cape(h,h.mat("mantello_sela",(0.12,0.15,0.2),0.8),0.25),
            dict(name="Stivali",regions=["calf","foot"],thick=0.015,zmax=zr(h,0.3),m=m["boots"]),dict(name="Guanti",regions=["hand","lowerarm"],thick=0.008,m=m["leather"])])
    _hair_long(h,(0.82,0.84,0.88),length=0.75,n=11)
    satchel(h,h.at("pelvis_root",0.5,(0.2,-0.05,0.05)),salt)
    p=props.grip_frame(h,"r"); k=props._cone(p+V((0,0,0.02)),p+V((0,-0.05,0.32)),0.025,0.0,4); setmat(k,salt); h.part(k,"hand_r")
    h.finish("civilian"); return h
def NPC_Ghorza():
    h=Humanoid("NPC_Ghorza",keys={"Femminile":1,"Muscoli":2.0,"Braccia":1.8,"Spalle_Larghe":1.4,"Dorsali":1.0,"Collo_Grosso":1.2,"Mascella":1.5,"Orecchie_Elfo":1.2,"Naso_Grande":0.6,"Petto_Piatto":0.5,"Addome_Tonico":1.5},
        scales={"root":1.12},skin=(0.36,0.43,0.3)); m=M(h)
    h.wear([dict(name="Corpetto",regions=["torso"],thick=0.02,zmin=zr(h,0.55),m=m["leather"]),dict(name="Spallaccio",regions=["torso","upperarm"],thick=0.045,zmin=zr(h,0.78),pred=lambda c: c.x>0.12,m=m["iron"]),
            dict(name="Calzoni",regions=["pelvis","thigh","calf"],thick=0.015,zmin=zr(h,0.2),m=m["wool"]),dict(name="Stivali",regions=["calf","foot"],thick=0.02,zmax=zr(h,0.28),m=m["boots"]),
            dict(name="Fasce",regions=["lowerarm"],thick=0.01,m=m["linen"])])
    tusks(h); hair_short(h,(0.05,0.04,0.03),1.3,mohawk=True); braid(h,(0.05,0.04,0.03),0,0.6)
    c=h.at("spine02",0.5,(0,0.2,0)); ax=props.pike(c+V((0.15,0,-0.6)),L=1.9,m_wood=m["wood"],m_iron=m["iron"]); ax.rotation_euler=(0,0.5,0); applyall(ax); h.part(ax,"spine02")
    h.finish("warrior"); return h
def NPC_Brannoc():
    h=Humanoid("NPC_Brannoc",keys={"Maschile":1,"Muscoli":1.4,"Pesante":0.8,"Spalle_Larghe":1.5,"Braccia":1.6,"Mani_Grandi":1.6,"Naso_Grande":1.4,"Collo_Grosso":1.6,"Busto_Profondo":1.0,"Viso_Vecchio":0.5},
        scales={"root":0.74,"head":1.12,"hand_l":1.25,"hand_r":1.25},skin=(0.72,0.52,0.42)); m=M(h)
    h.wear([dict(name="Camicia",regions=["torso","upperarm"],thick=0.012,zmin=zr(h,0.5),m=m["linen"]),dict(name="Grembiule",regions=["torso","pelvis","thigh","calf"],thick=0.03,zmin=zr(h,0.18),zmax=zr(h,0.8),pred=lambda c: c.y<0.0,m=m["leather"]),
            dict(name="Calzoni",regions=["pelvis","thigh","calf"],thick=0.012,m=m["wool"]),dict(name="Stivali",regions=["foot","calf"],thick=0.02,zmax=zr(h,0.22),m=m["boots"]),dict(name="Guanto",regions=["hand","lowerarm"],thick=0.012,pred=lambda c: c.x<0,m=m["leather"])])
    hair_short(h,(0.45,0.15,0.05),1.1); beard(h,(0.45,0.15,0.05),length=0.32,braided=True)
    p=props.grip_frame(h,"r"); h.part(hammer(p,m["wood"],m["iron"],0.55),"hand_r")
    h.finish("civilian"); return h
def NPC_Ysolde():
    h=Humanoid("NPC_Ysolde",keys={"Femminile":1,"Pesante":0.5,"Seno":0.7,"Fianchi":0.6,"Labbra":0.4},skin=(0.85,0.66,0.55)); m=M(h)
    h.wear([dict(name="Abito",regions=["torso","upperarm","pelvis","thigh","calf"],thick=0.025,zmin=zr(h,0.06),m=h.mat("abito",(0.32,0.12,0.1),0.85)),
            dict(name="Grembiule",regions=["pelvis","thigh","calf"],thick=0.04,zmin=zr(h,0.15),zmax=zr(h,0.58),pred=lambda c: c.y<-0.02,m=m["linen"]),dict(name="Scarpe",regions=["foot"],thick=0.015,m=m["boots"])])
    hair_bun(h,(0.35,0.18,0.07))
    p=props.grip_frame(h,"r"); h.part(tankard(p,m["wood"],m["iron"]),"hand_r")
    h.finish("civilian"); return h
def NPC_Garin_Oste():
    h=Humanoid("NPC_Garin_Oste",keys={"Maschile":1,"Pesante":1.6,"Pancia":1.5,"Braccia_Grasse":1.0,"Collo_Grosso":1.2,"Naso_Grande":1.0,"Viso_Vecchio":0.6},scales={"root":1.02},skin=(0.82,0.6,0.5)); m=M(h)
    h.wear([dict(name="Camicia",regions=["torso","upperarm","lowerarm"],thick=0.015,zmin=zr(h,0.5),m=m["linen"]),dict(name="Gilet",regions=["torso"],thick=0.022,zmin=zr(h,0.52),pred=lambda c: abs(c.x)>0.05 or c.y>0,m=h.mat("gilet",(0.18,0.22,0.12),0.8)),
            dict(name="Grembiule",regions=["pelvis","thigh","calf"],thick=0.035,zmin=zr(h,0.2),zmax=zr(h,0.6),pred=lambda c: c.y<-0.02,m=m["linen"]),dict(name="Calzoni",regions=["pelvis","thigh","calf"],thick=0.012,m=m["wool"]),dict(name="Stivali",regions=["foot","calf"],thick=0.02,zmax=zr(h,0.2),m=m["boots"])])
    beard(h,(0.3,0.25,0.22),length=0.05)
    p=props.grip_frame(h,"l"); h.part(tankard(p,m["wood"],m["iron"]),"hand_l")
    h.finish("civilian"); return h
def NPC_Orwen():
    h=Humanoid("NPC_Orwen",keys={"Femminile":1,"Anziano_F":0.5,"Magro":0.5,"Mascella":0.6,"Naso_Aquilino":1.0,"Viso_Vecchio":0.6},scales={"root":1.08},skin=(0.76,0.6,0.5)); m=M(h)
    coat=h.mat("cappotto_gilda",(0.1,0.1,0.14),0.6)
    h.wear([dict(name="Cappotto",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf"],thick=0.03,zmin=zr(h,0.12),m=coat),cape(h,h.mat("mantello_gilda",(0.35,0.05,0.06),0.75),0.15,collar=True),
            dict(name="Stivali",regions=["foot","calf"],thick=0.02,zmax=zr(h,0.3),m=m["boots"]),dict(name="Guanti",regions=["hand"],thick=0.008,m=m["leather"])])
    hair_short(h,(0.6,0.6,0.62),0.8); medallion(h,m["gold"])
    p=props.grip_frame(h,"r"); h.part(props.sword(p,0.95,m["iron"],m["gold"],wide=0.6),"hand_r")
    h.finish("warrior"); return h
def NPC_Maud():
    h=Humanoid("NPC_Maud",keys={"Femminile":1,"Magro":0.4,"Labbra":0.5,"Naso_Piccolo":0.8,"Seno":0.3},scales={"root":0.97},skin=(0.86,0.7,0.6)); m=M(h)
    green=h.mat("verde_erba",(0.22,0.3,0.15),0.85)
    h.wear([dict(name="Abito",regions=["torso","upperarm","pelvis","thigh","calf"],thick=0.022,zmin=zr(h,0.08),m=green),dict(name="Cappuccio",regions=["head","neck","torso"],thick=0.03,zmin=zr(h,0.78),pred=lambda c: c.y>-0.06,m=m["wool"]),
            dict(name="Scarpe",regions=["foot"],thick=0.015,m=m["boots"])])
    braid(h,(0.55,0.25,0.08),0.5,0.5); braid(h,(0.55,0.25,0.08),-0.5,0.5)
    sat=satchel(h,h.at("pelvis_root",0.5,(-0.2,-0.04,0.05)),m["leather"])
    for k in range(5):
        c=h.at("pelvis_root",0.5,(-0.2+random.uniform(-0.06,0.06),-0.08,0.15)); s=props._cyl(c,c+V((random.uniform(-0.05,0.05),0,0.15)),0.006,4); setmat(s,green); h.part(s,"pelvis_root")
    h.finish("civilian"); return h
def NPC_Vedova_Irma():
    h=Humanoid("NPC_Vedova_Irma",keys={"Femminile":1,"Anziano_F":1.4,"Viso_Vecchio":1.6,"Magro":0.8,"Naso_Aquilino":0.8},scales={"root":0.93,"spine03":(1,1,0.95)},skin=(0.78,0.66,0.6)); m=M(h)
    blk=h.mat("lutto",(0.03,0.03,0.035),0.9)
    h.wear([dict(name="Abito_Lutto",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf"],thick=0.028,zmin=zr(h,0.04),m=blk),dict(name="Velo",regions=["head","neck"],thick=0.02,pred=lambda c: c.y>-0.07,m=blk),dict(name="Scarpe",regions=["foot"],thick=0.015,m=blk)])
    p=props.grip_frame(h,"l"); h.part(staff(p,m["wood"],None,1.0),"hand_l")
    h.finish("civilian"); return h
def NPC_Padre_Aldo():
    h=Humanoid("NPC_Padre_Aldo",keys={"Maschile":1,"Anziano_M":0.8,"Pesante":0.4,"Viso_Vecchio":0.9},scales={"root":1.03},skin=(0.8,0.62,0.52)); m=M(h)
    wh=h.mat("veste_bianca",(0.88,0.86,0.8),0.8)
    h.wear([dict(name="Veste",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf"],thick=0.03,zmin=zr(h,0.03),m=wh),dict(name="Stola",regions=["torso","pelvis","thigh"],thick=0.04,zmin=zr(h,0.3),pred=lambda c: abs(abs(c.x)-0.08)<0.035 and c.y<0,m=m["gold"]),
            dict(name="Sandali",regions=["foot"],thick=0.012,m=m["leather"])])
    hair_short(h,(0.7,0.7,0.7),0.6); medallion(h,m["gold"])
    def sun(p):
        r=prim("torus",major_radius=0.12,minor_radius=0.015,location=p+V((0,0,0.12)),rotation=(math.pi/2,0,0)); ps=[r]
        for k in range(12): a=k/12*TAU; ps.append(props._cone(p+V((math.cos(a)*0.13,0,0.12+math.sin(a)*0.13)),p+V((math.cos(a)*0.2,0,0.12+math.sin(a)*0.2)),0.015,0,4))
        o=join(ps); setmat(o,h.mat("sole_bastone",(1,0.8,0.35),0.25,1,(0.6,0.4,0.1))); return o
    p=props.grip_frame(h,"l"); h.part(staff(p,m["gold"],sun,1.9),"hand_l")
    h.finish("caster"); return h
def NPC_Tam():
    h=Humanoid("NPC_Tam",keys={"Maschile":1,"Magro":0.8,"Muscoli":0.4,"Orecchie_Elfo":2.2,"Naso_Piccolo":0.5,"Testa_Ovale":0.6},scales={"root":1.05},skin=(0.82,0.74,0.68)); m=M(h)
    h.wear([dict(name="Giubba",regions=["torso","upperarm","lowerarm"],thick=0.02,zmin=zr(h,0.5),m=h.mat("giubba",(0.2,0.24,0.18),0.8)),dict(name="Calzoni",regions=["pelvis","thigh","calf"],thick=0.012,m=m["dark"]),
            dict(name="Stivali",regions=["foot","calf"],thick=0.02,zmax=zr(h,0.3),m=m["boots"]),dict(name="Cappuccio",regions=["neck","torso"],thick=0.03,zmin=zr(h,0.8),pred=lambda c: c.y>-0.02,m=m["dark"])])
    hair_short(h,(0.8,0.82,0.86),1.0); bow_back(h,m["wood"],m["leather"])
    p=props.grip_frame(h,"r"); k=props.sword(p,0.45,m["iron"],m["leather"],wide=0.6); h.part(k,"hand_r")
    h.finish("warrior"); return h
def NPC_Capitano_Dorn():
    h=Humanoid("NPC_Capitano_Dorn",keys={"Maschile":1,"Muscoli":1.5,"Spalle_Larghe":1.2,"Mascella":1.4,"Collo_Grosso":1.0,"Viso_Vecchio":0.4,"Naso_Aquilino":0.6},scales={"root":1.1},skin=(0.74,0.55,0.45)); m=M(h)
    steel=h.mat("acciaio_vigilanza",(0.55,0.56,0.6),0.25,1); red=h.mat("mantello_rosso",(0.45,0.03,0.04),0.75)
    h.wear([dict(name="Corazza",regions=["torso","upperarm","lowerarm"],thick=0.03,zmin=zr(h,0.5),m=steel),dict(name="Gambali",regions=["thigh","calf","foot"],thick=0.025,m=steel),
            dict(name="Gonna",regions=["pelvis","thigh"],thick=0.03,zmin=zr(h,0.38),zmax=zr(h,0.58),m=m["leather"]),cape(h,red,0.12,collar=True)])
    hair_short(h,(0.15,0.1,0.07),0.8); beard(h,(0.15,0.1,0.07),length=0.06)
    p=props.grip_frame(h,"r"); h.part(props.sword(p,1.0,steel,m["leather"]),"hand_r")
    sh=props.shield(h.at("lowerarm01.L",0.6,(0.09,-0.02,0)),0.34,m["wood"],steel,normal=(1,0,0)); h.part(sh,"lowerarm01.L")
    h.finish("warrior"); return h
def NPC_Nerys():
    h=Humanoid("NPC_Nerys",keys={"Femminile":1,"Magro":1.2,"Gracile":0.8,"Orecchie_Elfo":2.5,"Naso_Piccolo":1.0,"Testa_Ovale":1.0},scales={"root":0.6,"head":1.15},skin=(0.78,0.84,0.9)); m=M(h)
    glow=h.mat("veste_fata",(0.55,0.7,0.95),0.4,0,(0.15,0.25,0.5))
    h.wear([dict(name="Veste",regions=["torso","pelvis","thigh"],thick=0.01,zmin=zr(h,0.32),m=glow)])
    hair_short(h,(0.3,0.55,0.8),1.0); braid(h,(0.3,0.55,0.8),0,0.35); wings(h,(0.75,0.9,1.0),(0.25,0.45,0.7))
    c=h.at("spine02",0.5,(0,0.1,0)); tube=props._cyl(c+V((-0.12,0,-0.15)),c+V((0.12,0,0.2)),0.03,10); setmat(tube,m["leather"]); h.part(tube,"spine02")
    p=props.grip_frame(h,"l"); sc=props._cyl(p+V((-0.06,0,0)),p+V((0.06,0,0)),0.022,10); setmat(sc,m["linen"]); h.part(sc,"hand_l")
    h.finish("caster"); return h
def NPC_Hilde():
    h=Humanoid("NPC_Hilde",keys={"Femminile":1,"Muscoli":1.0,"Pesante":0.4,"Spalle_Larghe":1.0,"Braccia":1.0,"Mani_Grandi":1.2,"Naso_Grande":0.6,"Collo_Grosso":0.8},
        scales={"root":0.72,"head":1.12,"hand_l":1.2,"hand_r":1.2},skin=(0.8,0.6,0.5)); m=M(h)
    h.wear([dict(name="Camicia",regions=["torso","upperarm"],thick=0.012,zmin=zr(h,0.5),m=m["linen"]),dict(name="Grembiule",regions=["torso","pelvis","thigh","calf"],thick=0.03,zmin=zr(h,0.2),zmax=zr(h,0.8),pred=lambda c: c.y<0.0,m=m["leather"]),
            dict(name="Calzoni",regions=["pelvis","thigh","calf"],thick=0.012,m=m["wool"]),dict(name="Stivali",regions=["foot","calf"],thick=0.02,zmax=zr(h,0.22),m=m["boots"])])
    hair_short(h,(0.7,0.35,0.1),0.9); braid(h,(0.7,0.35,0.1),0.6,0.55); braid(h,(0.7,0.35,0.1),-0.6,0.55)
    p=props.grip_frame(h,"r"); t1=props._cyl(p+V((0,0,-0.1)),p+V((0.02,-0.02,0.4)),0.01,6); t2=props._cyl(p+V((0,0,-0.1)),p+V((-0.02,-0.02,0.4)),0.01,6); tg=join([t1,t2]); setmat(tg,m["iron"]); h.part(tg,"hand_r")
    h.finish("civilian"); return h
ALLN=[NPC_Sela,NPC_Ghorza,NPC_Brannoc,NPC_Ysolde,NPC_Garin_Oste,NPC_Orwen,NPC_Maud,NPC_Vedova_Irma,NPC_Padre_Aldo,NPC_Tam,NPC_Capitano_Dorn,NPC_Nerys,NPC_Hilde]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALLN if names==["all"] else [f for f in ALLN if f.__name__ in names]):
        try:
            random.seed(hash(f.__name__)%1000); c=f(); c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()

# ---------------------------------------------------------------- CITTADINI GENERICI (folla di Soglia)
def _citizen(name, keys, skin, top, bottom, hair, extra=None, kind="tunica", belt=True, hood=False, apron=False, cloak=None):
    """Cittadino di Soglia: tunica/camicia spessa, calzoni, scarpe, cintura di cuoio; a scelta cappuccio, grembiule, mantello."""
    h=Humanoid(name,keys=keys,skin=skin); m=M(h); H=Hgt(h)
    m_top=h.mat("top",top,0.9); m_bot=h.mat("bottom",bottom,0.92)
    g=[]
    if kind=="tunica":   # tunica lunga fino a mezza coscia, maniche larghe
        g.append(dict(name="Tunica",regions=["torso","upperarm","pelvis","thigh"],thick=0.03,zmin=zr(h,0.40),m=m_top,push=0.01))
        g.append(dict(name="Maniche",regions=["lowerarm"],thick=0.02,m=m_top))
    elif kind=="vestito":   # corpetto + gonna rigida al ginocchio
        g.append(dict(name="Corpetto",regions=["torso","upperarm","pelvis"],thick=0.03,zmin=zr(h,0.48),m=m_top,push=0.01))
        g.append(dict(name="Maniche",regions=["lowerarm"],thick=0.02,m=m_top))
    else:                # camicia + gilet
        g.append(dict(name="Camicia",regions=["torso","upperarm","lowerarm"],thick=0.02,zmin=zr(h,0.5),m=m_top,push=0.006))
        g.append(dict(name="Gilet",regions=["torso"],thick=0.035,zmin=zr(h,0.52),m=m["leather"],pred=lambda c: abs(c.x)<0.16,push=0.012))
    g.append(dict(name="Calzoni",regions=["pelvis","thigh","calf"],thick=0.02,m=m_bot,push=0.004))
    g.append(dict(name="Scarpe",regions=["foot"],thick=0.02,m=m["boots"],push=0.005))
    if apron: g.append(dict(name="Grembiule",regions=["torso","pelvis","thigh"],thick=0.045,zmin=zr(h,0.33),zmax=zr(h,0.72),m=h.mat("grembiule",(0.6,0.55,0.45),0.95),pred=lambda c: c.y<-0.02 and abs(c.x)<0.17,push=0.02))
    if cloak: g.append(cape(h,h.mat("mantello",cloak,0.9),0.3,collar=True))
    h.wear(g)
    if kind=="vestito": skirt(h,m_top)
    if hood: hood_cap(h,h.mat("cappuccio",cloak or bottom,0.95))
    if belt:
        w=h.at("spine02",0.0,(0,0,0)) if "spine02" in h.rig.data.bones else V((0,0,H*0.58))
        r=prim("torus",major_radius=0.19,minor_radius=0.014,location=V((0,0.01,w.z)),rotation=(0,0,0)); r.scale=(1.0,0.72,1.0); r.data.materials.append(m["leather"]); h.part(r,"spine02" if "spine02" in h.rig.data.bones else "pelvis_root")
    if hair and not hood: hair_short(h,hair,1.0)
    if extra: extra(h,m)
    h.finish("civilian"); return h
def Cittadino_1(): return _citizen("Cittadino_1",{"Maschile":1,"Pesante":0.3,"Naso_Grande":0.5},(0.8,0.62,0.52),(0.45,0.38,0.28),(0.2,0.18,0.15),(0.25,0.15,0.08),lambda h,m: beard(h,(0.25,0.15,0.08),0.1),kind="camicia",apron=True)
def Cittadino_2(): return _citizen("Cittadino_2",{"Femminile":1,"Magro":0.3,"Labbra":0.3},(0.85,0.68,0.58),(0.5,0.2,0.18),(0.3,0.25,0.2),(0.12,0.08,0.05),lambda h,m: braid(h,(0.12,0.08,0.05),0,0.5),kind="vestito")
def Cittadino_3(): return _citizen("Cittadino_3",{"Maschile":1,"Anziano_M":1.0,"Viso_Vecchio":1.0,"Magro":0.5},(0.78,0.62,0.55),(0.3,0.32,0.35),(0.18,0.16,0.14),(0.7,0.7,0.7),kind="tunica",hood=True,cloak=(0.2,0.2,0.24))
def Cittadino_4(): return _citizen("Cittadino_4",{"Femminile":1,"Anziano_F":0.8,"Pesante":0.6,"Viso_Vecchio":0.7},(0.7,0.52,0.42),(0.25,0.3,0.22),(0.35,0.3,0.25),(0.4,0.38,0.36),lambda h,m: hair_bun(h,(0.4,0.38,0.36)),kind="vestito",apron=True)
def Cittadino_5(): return _citizen("Cittadino_5",{"Maschile":1,"Muscoli":0.8,"Tratti_Africani":1.0},(0.42,0.3,0.22),(0.6,0.55,0.4),(0.15,0.15,0.18),(0.05,0.04,0.04),kind="camicia",cloak=(0.35,0.12,0.1))
def Cittadino_6(): return _citizen("Cittadino_6",{"Femminile":1,"Tratti_Asiatici":1.0,"Magro":0.5},(0.88,0.75,0.6),(0.2,0.25,0.4),(0.2,0.2,0.22),(0.03,0.03,0.04),lambda h,m: hair_bun(h,(0.03,0.03,0.04)),kind="tunica",hood=False,cloak=(0.15,0.18,0.3))
ALLC=[Cittadino_1,Cittadino_2,Cittadino_3,Cittadino_4,Cittadino_5,Cittadino_6]
if __name__=="__main__" and sys.argv[1:]==["cittadini"]:
    for f in ALLC:
        try: c=f(); c.export(); print("OK",f.__name__,flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()

def Guardia_Vigilanza():
    h=Humanoid("Guardia_Vigilanza",keys={"Maschile":1,"Muscoli":0.8,"Mascella":0.6},scales={"root":1.04},skin=(0.76,0.58,0.48)); m=M(h)
    steel=h.mat("acciaio",(0.5,0.5,0.54),0.3,1); red=h.mat("tabarro",(0.42,0.04,0.05),0.8)
    h.wear([dict(name="Cotta",regions=["torso","upperarm","lowerarm","pelvis","thigh"],thick=0.02,zmin=zr(h,0.4),m=steel),
            dict(name="Tabarro",regions=["torso","pelvis","thigh"],thick=0.035,zmin=zr(h,0.33),zmax=zr(h,0.8),pred=lambda c: abs(c.x)<0.17,m=red),
            dict(name="Gambali",regions=["calf","foot"],thick=0.02,m=steel)])
    hd=h.rig.data.bones["head"]; h.part(props.helmet(hd.head_local.lerp(hd.tail_local,0.55),0.135,steel,nasal=True),"head")
    p=props.grip_frame(h,"r"); h.part(props.pike(p,L=2.2,m_wood=m["wood"],m_iron=steel),"hand_r")
    medallion(h,m["gold"]); h.finish("warrior"); return h
if __name__=="__main__" and sys.argv[1:]==["guardia"]:
    c=Guardia_Vigilanza(); c.export(); print("OK guardia")
