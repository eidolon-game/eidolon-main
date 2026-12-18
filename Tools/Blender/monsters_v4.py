"""MOSTRI v4 — riggati e animati. Umanoidi su corpo MakeHuman (anatomia vera), bestie su scheletro procedurale.
Uso: python3 monsters_v4.py NomeMostro [NomeMostro...]  oppure  all"""
import sys; sys.path.insert(0,'./bl')
from humanoid import *
from rigs import quadruped, biped
import props
G=lambda: None
def gobl_mats(h):
    return dict(rag=h.mat("rag",(0.22,0.17,0.11),0.95), leather=h.mat("leather",(0.18,0.11,0.06),0.7), iron=h.mat("iron",(0.3,0.29,0.27),0.4,0.9),
                rust=h.mat("rust",(0.33,0.17,0.08),0.7,0.6), wood=h.mat("wood",(0.25,0.17,0.1),0.8), bone=h.mat("bone",(0.8,0.75,0.62),0.5), fur=h.mat("fur",(0.28,0.2,0.13),1.0))
# ---------------------------------------------------------------- GOBLIN
def Goblin():
    h=Humanoid("Goblin",keys={"Maschile":1,"Seno_Piccolo":1.5,"Magro":1.2,"Gracile":0.6,"Orecchie_Elfo":3.0,"Orecchie_Grandi":2.2,"Naso_Grande":2.2,"Naso_Aquilino":1.2,"Mento":1.2,"Mani_Grandi":1.6,"Piedi_Grandi":1.6,"Labbra":-0.6,"Viso_Vecchio":0.7},
        scales={"head":1.5,"root":0.62,"hand_l":1.25,"hand_r":1.25,"neck01":0.8},skin=(0.28,0.42,0.12))
    m=gobl_mats(h)
    h.wear([dict(name="Perizoma",regions=["pelvis","thigh"],thick=0.008,zmin=0.38,zmax=0.62,m=m["rag"]),
            dict(name="Bracciali",regions=["lowerarm"],thick=0.008,m=m["leather"],pred=lambda c: True),
            dict(name="Tracolla",regions=["torso"],thick=0.006,m=m["leather"],pred=lambda c: abs(c.x-(c.z-0.85)*0.5)<0.035)])
    p=props.grip_frame(h,"r"); d=props.sword(p,L=0.32,m_iron=m["rust"],m_leather=m["leather"],wide=0.7); h.part(d,"hand_r")
    h.finish("beast"); return h
def Hobgoblin():
    h=Humanoid("Hobgoblin",keys={"Maschile":1,"Seno_Piccolo":1.6,"Addome_Tonico":1.5,"Magro":0.4,"Muscoli":2.2,"Pettorali":1.0,"Dorsali":1.4,"Spalle_Larghe":1.2,"Braccia":1.6,"Collo_Grosso":1.5,"Mascella":1.8,"Orecchie_Elfo":2.0,"Orecchie_Grandi":1.2,"Naso_Grande":0.8,"Mani_Grandi":0.8},
        scales={"root":1.1,"head":1.05},skin=(0.17,0.3,0.1))
    m=gobl_mats(h)
    h.wear([dict(name="Corazza",regions=["torso"],thick=0.025,zmin=1.0,m=m["iron"]),
            dict(name="Spallacci",regions=["torso","upperarm"],thick=0.045,zmin=1.45,pred=lambda c: abs(c.x)>0.15,m=m["iron"]),
            dict(name="Gonna_Maglia",regions=["pelvis","thigh"],thick=0.02,zmin=0.75,zmax=1.15,m=m["rust"]),
            dict(name="Gambali",regions=["calf","foot"],thick=0.02,zmax=0.55,m=m["iron"]),
            dict(name="Bracciali",regions=["lowerarm"],thick=0.018,m=m["leather"])])
    p=props.grip_frame(h,"r"); pk=props.pike(p,L=2.4,m_wood=m["wood"],m_iron=m["rust"]); h.part(pk,"hand_r")
    # trofei d'osso sul petto
    c=h.at("spine01",0.6,(0,-0.16,0.05)); h.part(props.skull_necklace(c,R=0.16,m_bone=m["bone"],n=7),"spine01")
    h.finish("warrior"); return h
def Re_dei_Goblin():
    h=Humanoid("Re_dei_Goblin",keys={"Maschile":1,"Pesante":2.0,"Pancia":2.2,"Muscoli":1.0,"Braccia":1.2,"Braccia_Grasse":1.5,"Collo_Grosso":2.0,"Mascella":1.6,"Orecchie_Elfo":2.2,"Orecchie_Grandi":1.6,"Naso_Grande":1.5,"Viso_Vecchio":1.0,"Anziano_M":0.6,"Mani_Grandi":1.0},
        scales={"root":1.35,"head":1.1},skin=(0.22,0.33,0.12))
    m=gobl_mats(h)
    h.wear([dict(name="Mantello_Pelliccia",regions=["torso","upperarm"],thick=0.05,zmin=1.25,pred=lambda c: c.y>-0.05 or abs(c.x)>0.17,m=m["fur"]),
            dict(name="Cinghia",regions=["torso"],thick=0.01,m=m["leather"],pred=lambda c: abs(abs(c.x)-(1.65-c.z)*0.6)<0.04),
            dict(name="Perizoma",regions=["pelvis","thigh"],thick=0.012,zmin=0.75,zmax=1.15,m=m["leather"]),
            dict(name="Bracciali",regions=["lowerarm"],thick=0.02,m=m["leather"])])
    top=h.at("head",0.72,(0,0.0,0.0)); h.part(props.crown_nails(top,r=0.13,m_iron=m["rust"],n=14),"head")
    p=props.grip_frame(h,"r"); h.part(props.bone_club(p,L=1.1,m_bone=m["bone"],m_iron=m["iron"]),"hand_r")
    h.finish("warrior"); return h
# ---------------------------------------------------------------- BERRETTO ROSSO (nano assassino, distinto dai goblin)
def Berretto_Rosso():
    h=Humanoid("Berretto_Rosso",keys={"Maschile":1,"Anziano_M":1,"Magro":0.8,"Orecchie_Elfo":1.5,"Naso_Grande":2,"Naso_Aquilino":1.5,"Viso_Vecchio":1,"Mani_Grandi":1.5,"Piedi_Grandi":1.2},
        scales={"head":1.35,"root":0.7,"hand_l":1.2,"hand_r":1.2},skin=(0.62,0.48,0.38))
    m=gobl_mats(h); red=h.mat("cap",(0.38,0.02,0.02),0.85)
    top=h.at("head",0.85); cap=prim("cone",radius1=0.1,depth=0.32,vertices=24,location=top+V((0,0.02,0.1))); cap.rotation_euler=(0.35,0,0); h.part(cap,"head",red)
    h.wear([dict(name="Straccio",regions=["pelvis","thigh"],thick=0.01,zmin=0.3,zmax=0.7,m=m["rag"]),dict(name="Stivali",regions=["foot","calf"],thick=0.014,zmax=0.2,m=m["iron"])])
    p=props.grip_frame(h,"r"); h.part(props.pickaxe(p,L=0.75,m_wood=m["wood"],m_iron=m["rust"]),"hand_r")
    h.finish("beast"); return h
# ---------------------------------------------------------------- GHOUL
def Ghoul():
    h=Humanoid("Ghoul",keys={"Magro":2.2,"Gracile":1.5,"Maschile":0.6,"Anziano_M":1,"Viso_Vecchio":1.5,"Mani_Grandi":1.4,"Orecchie_Elfo":0.8,"Labbra":-1.0,"Naso_Piccolo":1.5},
        scales={"upperarm01.L":1.35,"upperarm01.R":1.35,"lowerarm01.L":1.3,"lowerarm01.R":1.3,"hand_l":1.3,"hand_r":1.3},skin=(0.42,0.46,0.38))
    m=gobl_mats(h)
    h.wear([dict(name="Stracci",regions=["pelvis","thigh"],thick=0.008,zmin=0.6,zmax=1.0,m=m["rag"])])
    for s in("L","R"):   # artigli neri
        for f in range(2,6):
            b=h.rig.data.bones.get(f"finger{f}-3.{s}")
            if b: h.part(props._cone(b.tail_local,b.tail_local+(b.tail_local-b.head_local).normalized()*0.06,0.008,0.0,6),b.name,h.mat("claw",(0.05,0.04,0.03),0.3))
    h.finish("beast"); return h
def Ghoul_Anziano():
    h=Humanoid("Ghoul_Anziano",keys={"Magro":1.0,"Pancia":1.5,"Pesante":0.6,"Maschile":0.8,"Anziano_M":1,"Viso_Vecchio":2.0,"Mani_Grandi":1.6,"Labbra":-1.0},
        scales={"root":1.25,"upperarm01.L":1.3,"upperarm01.R":1.3,"lowerarm01.L":1.25,"lowerarm01.R":1.4},skin=(0.36,0.4,0.33))
    m=gobl_mats(h); sh=h.mat("sudario",(0.55,0.52,0.45),0.95)
    h.wear([dict(name="Sudario",regions=["torso","upperarm","pelvis"],thick=0.03,zmin=0.9,pred=lambda c: c.y>-0.02 or c.z>1.4,m=sh)])
    c=h.at("spine01",0.7,(0,-0.18,0.06)); h.part(props.skull_necklace(c,R=0.19,m_bone=m["bone"],n=9),"spine01")
    b=h.rig.data.bones["hand_r"]; h.part(props._cone(b.tail_local,b.tail_local+V((-0.1,-0.35,-0.45)),0.04,0.0,8),"hand_r",m["bone"])   # braccio-falce
    h.finish("beast"); return h
# ---------------------------------------------------------------- NON MORTI
def Scheletro_Sale():
    h=Humanoid("Scheletro_Sale",keys={"Maschile":1,"Magro":1.0}); make_skeleton(h,salt=True)
    m=gobl_mats(h); hd=h.rig.data.bones["head"]
    h.part(props.helmet(hd.head_local.lerp(hd.tail_local,0.55),r=0.13,m_iron=m["rust"]),"head")
    p=props.grip_frame(h,"r"); h.part(props.sword(p,L=0.7,m_iron=m["rust"],m_leather=m["leather"]),"hand_r")
    pl=props.grip_frame(h,"l"); h.part(props.shield(pl+V((0.08,0,0)),r=0.3,m_wood=m["wood"],m_iron=m["rust"],normal=(1,0,0)),"hand_l")
    h.finish("warrior"); return h
def Capitano_Ossa():
    h=Humanoid("Capitano_Ossa",keys={"Maschile":1,"Muscoli":0.5},scales={"root":1.12}); make_skeleton(h,salt=True,scale=1.12)
    m=gobl_mats(h); hd=h.rig.data.bones["head"]; ban=h.mat("banner",(0.25,0.05,0.04),0.9)
    h.part(props.helmet(hd.head_local.lerp(hd.tail_local,0.55),r=0.15,m_iron=m["iron"],horns=True),"head")
    h.wear([]); 
    for nm in("spine02","spine01"):
        b=h.rig.data.bones[nm]; c=b.head_local.lerp(b.tail_local,0.5)+V((0,-0.07,0)); pl=props._box(c,(0.36,0.06,0.2)); h.part(pl,nm,m["rust"])
    p=props.grip_frame(h,"r"); h.part(props.banner(p,H=2.6,m_wood=m["wood"],m_cloth=ban),"hand_r")
    pl=props.grip_frame(h,"l"); h.part(props.sword(pl,L=0.9,m_iron=m["iron"],m_leather=m["leather"]),"hand_l")
    h.finish("warrior"); return h
def Gashadokuro():
    h=Humanoid("Gashadokuro",keys={"Maschile":1},scales={"root":2.3,"head":1.5,"upperarm01.L":1.25,"upperarm01.R":1.25,"lowerarm01.L":1.2,"lowerarm01.R":1.2}); make_skeleton(h,bone_col=(0.72,0.68,0.58),scale=2.3)
    h.finish("beast"); return h
# ---------------------------------------------------------------- UMANI SVUOTATI
def Esploratore_Smarrito():
    h=Humanoid("Esploratore_Smarrito",keys={"Maschile":1,"Magro":0.8,"Viso_Vecchio":0.5},skin=(0.55,0.5,0.47))
    m=gobl_mats(h); cl=h.mat("cloak",(0.2,0.2,0.18),0.95)
    h.wear([dict(name="Giubba",regions=["torso","upperarm","lowerarm"],thick=0.012,zmin=0.95,m=m["leather"]),dict(name="Brache",regions=["pelvis","thigh","calf"],thick=0.01,zmin=0.1,zmax=1.05,m=m["rag"]),
            dict(name="Stivali",regions=["foot","calf"],thick=0.015,zmax=0.4,m=m["leather"]),dict(name="Cappuccio",regions=["head","neck"],thick=0.02,pred=lambda c: c.y>-0.06,m=cl)])
    pl=props.grip_frame(h,"l"); h.part(props.lantern(pl+V((0,0,-0.15)),m_iron=m["iron"],m_glow=h.mat("glow",(1,0.6,0.2),0.5,0,(1,0.6,0.2))),"hand_l")
    h.finish("civilian"); return h
def Soldato_Aurenne():
    h=Humanoid("Soldato_Aurenne",keys={"Maschile":1,"Muscoli":0.6,"Magro":0.4},skin=(0.5,0.47,0.44))
    m=gobl_mats(h); tab=h.mat("tabard",(0.45,0.38,0.12),0.9)
    h.wear([dict(name="Corazza",regions=["torso"],thick=0.022,zmin=0.95,m=m["iron"]),dict(name="Tabarro",regions=["torso","pelvis","thigh"],thick=0.03,zmin=0.55,zmax=1.35,pred=lambda c: abs(c.x)<0.17,m=tab),
            dict(name="Spallacci",regions=["torso","upperarm"],thick=0.04,zmin=1.42,pred=lambda c: abs(c.x)>0.14,m=m["iron"]),dict(name="Schinieri",regions=["calf","foot"],thick=0.02,zmax=0.55,m=m["iron"]),
            dict(name="Brache",regions=["thigh"],thick=0.01,m=m["leather"])])
    hd=h.rig.data.bones["head"]; h.part(props.helmet(hd.head_local.lerp(hd.tail_local,0.55),r=0.14,m_iron=m["iron"]),"head")
    p=props.grip_frame(h,"r"); h.part(props.sword(p,L=0.85,m_iron=m["iron"],m_leather=m["leather"]),"hand_r")
    pl=props.grip_frame(h,"l"); h.part(props.shield(pl+V((0.08,0,0)),r=0.38,m_wood=tab,m_iron=m["iron"],normal=(1,0,0)),"hand_l")
    h.finish("warrior"); return h
def Annis_Faccia_Blu():
    h=Humanoid("Annis_Faccia_Blu",keys={"Femminile":1,"Anziano_F":1,"Magro":1.5,"Viso_Vecchio":2,"Naso_Grande":2,"Naso_Aquilino":2,"Mento":2,"Mani_Grandi":2},
        scales={"root":1.45,"upperarm01.L":1.3,"upperarm01.R":1.3,"lowerarm01.L":1.35,"lowerarm01.R":1.35,"hand_l":1.4,"hand_r":1.4},skin=(0.18,0.27,0.42))
    m=gobl_mats(h); h.wear([dict(name="Stracci",regions=["torso","pelvis","thigh","calf"],thick=0.02,zmin=0.1,zmax=1.45,m=h.mat("dress",(0.08,0.08,0.07),0.95))])
    for s in("L","R"):
        for f in range(2,6):
            b=h.rig.data.bones.get(f"finger{f}-3.{s}")
            if b: h.part(props._cone(b.tail_local,b.tail_local+(b.tail_local-b.head_local).normalized()*0.12,0.01,0.0,6),b.name,h.mat("claw",(0.65,0.62,0.5),0.3))
    h.finish("beast"); return h
def Jotun_Caldera():
    h=Humanoid("Jotun_Caldera",keys={"Maschile":1,"Seno_Piccolo":1.5,"Muscoli":2.0,"Pesante":0.8,"Pettorali":1.5,"Dorsali":2,"Spalle_Larghe":1.5,"Braccia":2,"Collo_Grosso":2,"Mascella":2,"Anziano_M":0.4,"Mani_Grandi":1},
        scales={"root":1.9},skin=(0.42,0.55,0.66))
    m=gobl_mats(h); ice=h.mat("ice",(0.7,0.85,0.95),0.1)
    h.wear([dict(name="Pelli",regions=["pelvis","thigh"],thick=0.03,zmin=1.2,zmax=2.1,m=m["fur"]),dict(name="Bracciali",regions=["lowerarm"],thick=0.03,m=ice)])
    hd=h.rig.data.bones["head"]; top=hd.head_local.lerp(hd.tail_local,0.7)
    for sx in(1,-1): h.part(props._cone(top+V((sx*0.12,0,0.05)),top+V((sx*0.45,0.15,0.45)),0.06,0.005,10),"head",ice)
    random.seed(4)
    for _ in range(14):   # cristalli sulle spalle
        sp=h.rig.data.bones["spine01"]; c=sp.tail_local+V((random.uniform(-0.35,0.35),random.uniform(0.05,0.2),random.uniform(-0.05,0.1)))
        h.part(props._cone(c,c+V((random.uniform(-0.1,0.1),0.1,random.uniform(0.2,0.45))),0.05,0,5),"spine01",ice)
    h.finish("warrior"); return h
def _hair_long(h, color, length=1.0, n=11, spread=2.4):
    hd=h.rig.data.bones["head"]; top=hd.head_local.lerp(hd.tail_local,0.62); hh=Body("hair",res=0.01,thr=0.5)
    for k in range(n):
        a=(k/(n-1)-0.5)*spread
        for i in range(16): t=i/15; hh.ball(top+V((math.sin(a)*(0.085+0.05*t),0.05+0.04*math.cos(a)+0.05*t,0.02-length*t)),0.04*(1-0.55*t))
    hh.ball(top+V((0,0.01,0.03)),0.105,(0.95,1.05,0.8))
    return h.part(hh.bake(voxel=0.01,ratio=0.5),"head",h.mat("hair",color,0.55))
def Yuki_Onna():
    h=Humanoid("Yuki_Onna",keys={"Femminile":1,"Seno":0.4,"Magro":0.6,"Labbra":0.5,"Naso_Piccolo":0.8},scales={"root":1.12},skin=(0.86,0.88,0.92))
    km=h.mat("kimono",(0.9,0.92,0.95),0.7)
    h.wear([dict(name="Kimono",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf"],thick=0.035,zmin=0.05,m=km)])
    _hair_long(h,(0.02,0.02,0.03),length=1.0)
    h.finish("caster"); return h
def Strzyga():
    h=Humanoid("Strzyga",keys={"Femminile":1,"Anziano_F":1,"Magro":1.6,"Viso_Vecchio":1.5,"Mani_Grandi":1.5,"Labbra":-0.8},scales={"root":1.05,"head":1.1},skin=(0.5,0.47,0.46))
    _hair_long(h,(0.12,0.11,0.1),length=0.7,n=9)
    wm=h.mat("wing",(0.08,0.06,0.06),0.8); sp=h.rig.data.bones["spine02"]
    for sx in(1,-1):
        r0=sp.tail_local+V((sx*0.08,0.12,0)); r1=r0+V((sx*0.6,0.25,0.45)); r2=r1+V((sx*0.75,0.2,-0.25))
        me=bpy.data.meshes.new("w"); pts=[r0,r1,r2,r2+V((0,0.15,-0.7)),r1+V((0,0.2,-0.85)),r0+V((0,0.1,-0.55))]
        me.from_pydata(pts,[],[[0,1,4,5],[1,2,3,4]]); ob=bpy.data.objects.new("w",me); bpy.context.collection.objects.link(ob)
        ss=ob.modifiers.new("ss",'SUBSURF'); ss.levels=2; so=ob.modifiers.new("so",'SOLIDIFY'); so.thickness=0.008; h.part(ob,"spine02",wm)
    h.finish("beast"); return h
def Fata_Spenta():
    h=Humanoid("Fata_Spenta",keys={"Femminile":1,"Magro":1.2,"Orecchie_Elfo":2,"Naso_Piccolo":1},scales={"root":0.6,"head":1.2},skin=(0.72,0.74,0.78))
    _hair_long(h,(0.75,0.78,0.85),length=0.55,n=9)
    wm=h.mat("wing_f",(0.65,0.7,0.85),0.2,0,(0.2,0.25,0.4)); sp=h.rig.data.bones["spine02"]
    for sx in(1,-1):
        for up in(1,-1):
            c=sp.tail_local+V((sx*0.05,0.08,0)); w=prim("uv_sphere",radius=0.3,location=c+V((sx*0.3,0.08,up*0.18)),segments=20,ring_count=10); w.scale=(1,0.03,0.5 if up>0 else 0.35); w.rotation_euler=(0,sx*up*0.4,0); h.part(w,"spine02",wm)
    h.finish("caster"); return h
def Pellegrino_Senza_Volto():
    h=Humanoid("Pellegrino_Senza_Volto",keys={"Maschile":1,"Magro":1.8,"Gracile":1},scales={"root":1.35,"upperarm01.L":1.5,"upperarm01.R":1.5,"lowerarm01.L":1.6,"lowerarm01.R":1.6},skin=(0.62,0.58,0.53))
    cl=h.mat("saio",(0.3,0.27,0.22),0.95)
    h.wear([dict(name="Saio",regions=["torso","pelvis","thigh","calf","upperarm","neck","head"],thick=0.03,zmin=0.05,pred=lambda c: not (c.z>1.95 and c.y<-0.06),m=cl)])
    hd=h.rig.data.bones["head"]; f=prim("uv_sphere",radius=0.1,location=hd.head_local.lerp(hd.tail_local,0.45)+V((0,-0.03,0)),segments=20,ring_count=10); f.scale=(0.8,0.95,1.05); h.part(f,"head",h.mat("vuoto",(0.85,0.8,0.75),0.3))  # volto liscio
    for k,(sp,ang) in enumerate([("spine02",0.6),("spine01",1.0),("spine03",0.35)]):   # braccia in più che crescono dal busto
        b=h.rig.data.bones[sp]
        for sx in(1,-1):
            p=b.head_local.lerp(b.tail_local,0.5)+V((sx*0.14,0.02,0)); q=p+V((sx*0.45,-0.15,-0.55*ang)); r=q+V((sx*0.1,-0.2,-0.45))
            bd=Body("arm",res=0.012,thr=0.5)
            for i in range(10): t=i/9; bd.ball(p.lerp(q,t),0.035*(1-0.2*t))
            for i in range(10): t=i/9; bd.ball(q.lerp(r,t),0.03*(1-0.3*t))
            for f2 in range(4): bd.cap(r+V((0,-0.01*f2,0)),r+V((sx*0.02,-0.03*f2,-0.09)),0.008)
            h.part(bd.bake(voxel=0.01,ratio=0.5),sp,h.mats["skin"])
    h.finish("beast"); return h
def Leshy_Antico():
    h=Humanoid("Leshy_Antico",keys={"Maschile":1,"Magro":2,"Gracile":1.5},scales={"root":2.2,"upperarm01.L":1.3,"upperarm01.R":1.3,"lowerarm01.L":1.3,"lowerarm01.R":1.3,"hand_l":1.4,"hand_r":1.4},skin=(0.2,0.16,0.11))
    bark=h.mats["skin"]; moss=h.mat("moss",(0.12,0.25,0.06),0.95); bone=h.mat("bone",(0.85,0.82,0.72),0.5)
    h.wear([dict(name="Muschio",regions=["torso","upperarm","thigh"],thick=0.03,pred=lambda c: math.sin(c.x*13)*math.sin(c.z*9)>0.2,m=moss)])
    hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.5)
    sk=Body("skull",res=0.012,thr=0.5); sk.ball(c+V((0,-0.02,0.02)),0.13,(0.8,1.4,0.85)); sk.ball(c+V((0,-0.2,-0.05)),0.07,(0.7,1.6,0.6))
    for sx in(1,-1): sk.ball(c+V((sx*0.06,-0.1,0.04)),0.04,neg=True)
    h.part(sk.bake(voxel=0.01,ratio=0.5),"head",bone)
    for sx in(1,-1): h.eye(c+V((sx*0.06,-0.1,0.04)),0.02,"head",(0.3,1,0.3))
    random.seed(9)
    def antler(p,d,L,r,depth):
        q=p+d*L; h.part(props._cone(p,q,r,r*0.6,8),"head",bark)
        if depth>0:
            for k in range(2): nd=(d+V((random.uniform(-0.6,0.6),random.uniform(-0.3,0.3),random.uniform(0.2,0.7)))).normalized(); antler(q,nd,L*0.65,r*0.6,depth-1)
        else:
            for k in range(3): lf=prim("ico_sphere",radius=0.05,subdivisions=1,location=q+V((random.uniform(-0.05,0.05),random.uniform(-0.05,0.05),0.03))); lf.scale=(1,1,0.4); h.part(lf,"head",moss)
    for sx in(1,-1): antler(c+V((sx*0.08,0.0,0.1)),V((sx*0.6,0.2,0.8)).normalized(),0.35,0.03,3)
    h.finish("beast"); return h
def Spiritello_Leshy():
    h=Humanoid("Spiritello_Leshy",keys={"Magro":2.5,"Gracile":2},scales={"root":0.42,"head":1.5,"hand_l":1.4,"hand_r":1.4},skin=(0.25,0.19,0.12))
    moss=h.mat("moss",(0.15,0.3,0.06),0.95); hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.7)
    for sx in(1,-1): h.part(props._cone(c+V((sx*0.02,0,0)),c+V((sx*0.12,0.03,0.18)),0.012,0.002,6),"head",h.mats["skin"])
    for k in range(6): lf=prim("ico_sphere",radius=0.03,subdivisions=1,location=c+V((random.uniform(-0.06,0.06),random.uniform(-0.04,0.04),0.05))); h.part(lf,"head",moss)
    for sx in(1,-1): h.eye(c+V((sx*0.03,-0.07,-0.04)),0.012,"head",(0.4,1,0.3))
    h.finish("beast"); return h
# ---------------------------------------------------------------- BESTIE
def Barghest(): return quadruped("Barghest",L=1.6,R=0.45,H=1.0,head_len=1.45,neck_len=1.1,mane=False,skin=(0.06,0.055,0.05),eye_col=(1,0.35,0.05),tail=0.9,snout=1.15,bulk=1.0,leg_r=0.3,fur=1.0,fur_col=(0.03,0.03,0.03),fur_len=1.1,ruff=0.6)
def Capobranco(): return quadruped("Capobranco",L=1.85,R=0.55,H=1.12,head_len=1.4,neck_len=1.0,mane=False,skin=(0.12,0.11,0.1),eye_col=(1,0.1,0.02),tail=0.8,bulk=1.2,leg_r=0.34,horns=0,fur=1.2,fur_col=(0.2,0.19,0.18),fur_len=1.3,ruff=1.0)
def Ratto_Sale(): return quadruped("Ratto_Sale",L=0.9,R=0.24,H=0.32,head_len=1.7,neck_len=0.6,neck_up=0.2,snout=0.9,tail=1.6,tail_r=0.05,skin=(0.55,0.52,0.5),eye_col=(0.9,0.1,0.1),leg_r=0.28,fur=0.8,fur_col=(0.5,0.47,0.45),fur_len=0.8)
def Ratto_Madre(): return quadruped("Ratto_Madre",L=1.8,R=0.6,H=0.65,head_len=1.5,neck_len=0.6,neck_up=0.2,snout=0.9,tail=1.3,tail_r=0.09,skin=(0.48,0.45,0.43),eye_col=(0.9,0.1,0.1),belly=0.8,bulk=1.3,leg_r=0.25,fur=1.0,fur_col=(0.42,0.4,0.38),fur_len=0.9)
def Kelpie(): return quadruped("Kelpie",L=1.9,R=0.48,H=1.35,head_len=1.35,neck_up=0.75,neck_len=1.2,mane=False,equine=True,hair_col=(0.05,0.12,0.1),skin=(0.2,0.3,0.32),eye_col=(0.4,1,0.8),tail=0.9,ears=True,noise='VORONOI')
def Cinghiale_Guerra(): return quadruped("Cinghiale_Guerra",L=1.7,R=0.58,H=0.85,head_len=1.15,neck_len=0.6,neck_up=0.1,hump=0.6,tusks=True,skin=(0.2,0.14,0.1),eye_col=(1,0.3,0.1),spikes=4,tail=0.3,bulk=1.2)
def Salamandra_Brina(): return quadruped("Salamandra_Brina",L=1.4,R=0.28,H=0.3,head_len=1.5,neck_len=0.5,neck_up=0.05,tail=1.8,tail_r=0.09,skin=(0.55,0.7,0.85),eye_col=(0.3,0.8,1),spikes=6,noise='VORONOI',ears=False,leg_r=0.35)
def Chimera(): return quadruped("Chimera",L=2.3,R=0.62,H=1.15,heads=3,horns=2,spikes=4,mane=True,tail=1.4,bulk=1.1,skin=(0.45,0.3,0.15),eye_col=(1,0.6,0.1))
def Nue(): return quadruped("Nue",L=1.7,R=0.45,H=0.95,head_len=1.1,tail=1.6,mane=False,skin=(0.5,0.35,0.15),noise='VORONOI',eye_col=(1,0.9,0.2),fur=0.8,fur_col=(0.55,0.38,0.12),ruff=0.8)
def Lupo_Basalto(): return quadruped("Lupo_Basalto",L=1.7,R=0.47,H=1.0,head_len=1.4,skin=(0.15,0.15,0.16),eye_col=(1,0.4,0.0),noise='VORONOI',spikes=5,tail=0.8,fur=0.6,fur_col=(0.08,0.08,0.09),ruff=0.5)
def Cavalcatura_Cavallo(): return quadruped("Cavalcatura_Cavallo",L=2.0,R=0.55,H=1.45,head_len=1.4,neck_up=0.8,neck_len=1.25,mane=False,equine=True,hair_col=(0.06,0.04,0.03),tail=0.9,skin=(0.28,0.18,0.1),eye_col=(0.1,0.07,0.05),jaw=False,snout=0.9)
def Cavalcatura_Cervo(): return quadruped("Cavalcatura_Cervo",L=1.8,R=0.47,H=1.45,head_len=1.25,neck_up=0.85,neck_len=1.15,equine=True,hair_col=(0.9,0.9,0.88),horns=6,horn_len=1.6,tail=0.25,skin=(0.85,0.83,0.78),eye_col=(0.1,0.1,0.1),jaw=False,snout=0.8)
def Cavalcatura_Cinghiale(): return quadruped("Cavalcatura_Cinghiale",L=1.9,R=0.6,H=1.05,head_len=1.2,neck_up=0.1,neck_len=0.6,hump=0.5,tusks=True,tail=0.3,skin=(0.25,0.17,0.1),eye_col=(0.6,0.2,0.05),bulk=1.25)
def Peluda(): return quadruped("Peluda",L=1.9,R=0.5,H=0.9,spikes=8,tail=1.2,skin=(0.25,0.3,0.15),noise='VORONOI',eye_col=(1,0.7,0.1))
ALL=[Goblin,Hobgoblin,Re_dei_Goblin,Berretto_Rosso,Ghoul,Ghoul_Anziano,Scheletro_Sale,Capitano_Ossa,Gashadokuro,Esploratore_Smarrito,Soldato_Aurenne,Annis_Faccia_Blu,Jotun_Caldera,Yuki_Onna,
     Barghest,Capobranco,Ratto_Sale,Ratto_Madre,Kelpie,Cinghiale_Guerra,Salamandra_Brina,Chimera,Nue,Lupo_Basalto,Cavalcatura_Cavallo,Cavalcatura_Cervo,Cavalcatura_Cinghiale,Peluda,Strzyga,Pellegrino_Senza_Volto,Spiritello_Leshy,Leshy_Antico,Fata_Spenta]
if __name__=="__main__":
    names=sys.argv[1:]
    todo=ALL if names==["all"] else [f for f in ALL if f.__name__ in names]
    for f in todo:
        try:
            c=f(); c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()
