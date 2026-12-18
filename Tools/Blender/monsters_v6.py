"""MOSTRI v6 — modelli unici per tutti i mostri che finora riusavano mesh (piani 11-100)."""
import sys; sys.path.insert(0,'./bl')
from monsters_v4 import *

from rigs import quadruped, serpent, biped
import props
from mathutils import noise
def hair_long(h,col,length=1.0,n=11):
    from monsters_v4 import _hair_long; return _hair_long(h,col,length,n)
# ---------------- UMANOIDI ----------------
def Annegata():
    h=Humanoid("Annegata",keys={"Femminile":1,"Pesante":1.2,"Pancia":1.0,"Viso_Vecchio":0.8,"Labbra":-0.6},skin=(0.55,0.62,0.6))
    h.wear([dict(name="Veste",regions=["torso","pelvis","thigh","calf"],thick=0.02,zmin=0.15,m=h.mat("veste",(0.25,0.3,0.28),0.4))]); hair_long(h,(0.05,0.08,0.06),1.1,13)
    h.finish("beast"); return h
def Annegato_Sospeso():
    h=Humanoid("Annegato_Sospeso",keys={"Maschile":1,"Magro":1.0,"Viso_Vecchio":1},skin=(0.5,0.58,0.6))
    h.wear([dict(name="Stracci",regions=["pelvis","thigh"],thick=0.01,m=h.mat("rag",(0.2,0.25,0.25),0.5))])
    for k in range(6):   # alghe che pendono
        sp=h.rig.data.bones[random.choice(["upperarm01.L","upperarm01.R","spine02","head"])]; p=sp.head_local.lerp(sp.tail_local,0.5)
        h.part(props._cyl(p,p+V((random.uniform(-0.05,0.05),0,-random.uniform(0.3,0.8))),0.012,5),sp.name,h.mat("alga",(0.1,0.25,0.12),0.6))
    h.finish("beast"); return h
def Sirena_Rovescia():
    h=Humanoid("Sirena_Rovescia",keys={"Femminile":1,"Seno":0.6,"Magro":0.6,"Orecchie_Elfo":1.2},skin=(0.45,0.6,0.7))
    hair_long(h,(0.1,0.25,0.3),1.2,13); sc=h.mat("squame",(0.2,0.45,0.55),0.2,0.4)
    h.wear([dict(name="Squame",regions=["thigh","calf","foot","pelvis"],thick=0.02,m=sc)])
    for s in("L","R"):
        b=h.rig.data.bones[f"foot.{s}"]; f=prim("cone",radius1=0.18,depth=0.4,vertices=3,location=b.tail_local+V((0,0.1,0))); f.scale=(1,0.1,1); h.part(f,b.name,sc)
    h.finish("caster"); return h
def Discensore_Gelato():
    h=Humanoid("Discensore_Gelato",keys={"Maschile":1,"Magro":0.6},skin=(0.6,0.7,0.78)); ice=h.mat("ghiaccio",(0.75,0.88,0.98),0.05)
    h.wear([dict(name="Armatura_Gelata",regions=["torso","upperarm","thigh","calf"],thick=0.025,m=h.mat("ferro_gelo",(0.45,0.5,0.55),0.3,0.8)),dict(name="Cappuccio",regions=["head","neck"],thick=0.02,pred=lambda c: c.y>-0.05,m=h.mat("pelle",(0.3,0.3,0.32),0.9))])
    random.seed(5)
    for _ in range(18):
        b=h.rig.data.bones[random.choice(["spine02","spine01","upperarm01.L","upperarm01.R","head","upperleg01.L"])]; p=b.head_local.lerp(b.tail_local,random.random())+V((random.uniform(-0.12,0.12),random.uniform(-0.1,0.1),0))
        h.part(props._cone(p,p+V((random.uniform(-0.1,0.1),random.uniform(-0.1,0.1),random.uniform(0.08,0.2))),0.03,0,5),b.name,ice)
    p=props.grip_frame(h,"r"); h.part(props.pickaxe(p,0.9,h.mat("legno",(0.3,0.2,0.12),0.8),ice),"hand_r")
    h.finish("warrior"); return h
def Statua_che_Respira():
    h=Humanoid("Statua_che_Respira",keys={"Maschile":1,"Muscoli":1.2},scales={"root":1.15},skin=(0.5,0.48,0.45))
    st=h.mats["skin"]; h.wear([dict(name="Toga",regions=["torso","pelvis","thigh"],thick=0.03,zmin=0.5,m=st)])
    p=props.grip_frame(h,"r"); h.part(props.sword(p,0.9,st,st),"hand_r"); h.finish("warrior"); return h
def Il_Pastore_Pietrificato():
    h=Humanoid("Il_Pastore_Pietrificato",keys={"Maschile":1,"Anziano_M":1,"Magro":0.7,"Viso_Vecchio":1.5},scales={"root":1.6},skin=(0.42,0.42,0.38))
    st=h.mats["skin"]; h.wear([dict(name="Mantello",regions=["torso","upperarm","pelvis","thigh","calf"],thick=0.04,zmin=0.1,pred=lambda c: c.y>-0.02,m=st)])
    p=props.grip_frame(h,"r"); sp=props._cyl(p+V((0,0,-1.4)),p+V((0,0,0.9)),0.03); h.part(sp,"hand_r",st)
    hook=prim("torus",major_radius=0.12,minor_radius=0.025,location=p+V((0.12,0,0.9)),rotation=(math.pi/2,0,0)); h.part(hook,"hand_r",st)
    random.seed(3)
    for _ in range(25):   # muschio e licheni
        b=h.rig.data.bones[random.choice(["spine02","upperarm01.L","head","upperleg01.R"])]; p=b.head_local.lerp(b.tail_local,random.random())+V((random.uniform(-0.12,0.12),random.uniform(-0.12,0.12),0))
        m=prim("ico_sphere",radius=0.04,subdivisions=1,location=p); m.scale=(1,1,0.3); h.part(m,b.name,h.mat("lichene",(0.3,0.38,0.15),0.95))
    h.finish("civilian"); return h
def Madre_di_Pietra():
    h=Humanoid("Madre_di_Pietra",keys={"Femminile":1,"Pesante":1.6,"Pancia":2.5,"Seno":1.2,"Fianchi":1.5,"Anziano_F":0.6},scales={"root":2.4},skin=(0.4,0.38,0.35))
    random.seed(8)
    for _ in range(12):   # piccoli figli di pietra aggrappati
        b=h.rig.data.bones[random.choice(["spine02","spine01","upperarm01.L","upperarm01.R","upperleg01.L","upperleg01.R"])]; p=b.head_local.lerp(b.tail_local,random.random())+V((random.uniform(-0.25,0.25),-0.22,0))
        ch=Body("child",res=0.02,thr=0.5); ch.ball(p,0.12,(0.8,0.7,1.1)); ch.ball(p+V((0,0,0.15)),0.08); h.part(ch.bake(voxel=0.02,ratio=0.4),b.name,h.mats["skin"])
    h.finish("beast"); return h
def Ombra_Staccata():
    h=Humanoid("Ombra_Staccata",keys={"Magro":2.0,"Gracile":1.5},scales={"root":1.2,"upperarm01.L":1.3,"upperarm01.R":1.3,"lowerarm01.L":1.3,"lowerarm01.R":1.3},skin=(0.01,0.01,0.015))
    for s,sx in(("L",1),("R",-1)): h.eye(h.at("head",0.5,(sx*0.035,-0.09,0.02)),0.012,"head",(0.9,0.9,1.0))
    h.finish("beast"); return h
def Cieco_Luminoso():
    h=Humanoid("Cieco_Luminoso",keys={"Maschile":1,"Magro":1.5,"Viso_Vecchio":1.2},scales={"root":2.0,"head":1.2},skin=(0.95,0.93,0.85))
    h.mats["skin"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(1,0.95,0.8,1); h.mats["skin"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=1.5
    hd=h.rig.data.bones["head"]; band=prim("torus",major_radius=0.1,minor_radius=0.025,location=hd.head_local.lerp(hd.tail_local,0.55)+V((0,-0.01,0.0)),rotation=(math.pi/2,0,0)); band.scale=(1,1,0.4); h.part(band,"head",h.mat("benda",(0.05,0.05,0.05),0.9))
    h.finish("caster"); return h
def Vecchio_Bambino():
    h=Humanoid("Vecchio_Bambino",keys={"Anziano_M":1.5,"Viso_Vecchio":2.2,"Magro":1.0,"Maschile":0.6},scales={"root":0.55,"head":1.5},skin=(0.75,0.65,0.58))
    h.wear([dict(name="Camicina",regions=["torso","pelvis","thigh"],thick=0.015,zmin=0.3,m=h.mat("lino",(0.85,0.82,0.72),0.9))]); h.finish("civilian"); return h
def Soldato_di_Domani():
    h=Humanoid("Soldato_di_Domani",keys={"Maschile":1,"Muscoli":0.8},skin=(0.45,0.45,0.48))
    gl=h.mat("tempo",(0.6,0.5,0.9),0.3,0,(0.4,0.3,0.9)); ir=h.mat("ferro_futuro",(0.25,0.25,0.3),0.25,1)
    h.wear([dict(name="Corazza",regions=["torso","upperarm","lowerarm","thigh","calf"],thick=0.025,m=ir)])
    hd=h.rig.data.bones["head"]; h.part(props.helmet(hd.head_local.lerp(hd.tail_local,0.55),0.14,gl,nasal=False),"head")
    p=props.grip_frame(h,"r"); h.part(props.sword(p,1.0,gl,ir),"hand_r"); h.finish("warrior"); return h
def Il_Tuo_Riflesso():
    h=Humanoid("Il_Tuo_Riflesso",keys={},skin=(0.8,0.82,0.88)); h.mats["skin"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=1.0; h.mats["skin"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.05
    p=props.grip_frame(h,"r"); h.part(props.sword(p,0.8,h.mats["skin"],h.mats["skin"]),"hand_r"); h.finish("warrior"); return h
def Cronomante_Cieco():
    h=Humanoid("Cronomante_Cieco",keys={"Maschile":1,"Anziano_M":1.2,"Magro":0.8,"Viso_Vecchio":1.6},scales={"root":1.15},skin=(0.7,0.62,0.55))
    rb=h.mat("tunica",(0.15,0.12,0.3),0.9); br=h.mat("ottone",(0.6,0.45,0.2),0.3,1)
    h.wear([dict(name="Tunica",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf"],thick=0.035,zmin=0.05,m=rb)])
    for k in range(5):   # quadranti d'orologio che orbitano
        a=k/5*TAU; c=h.at("head",0.6,(math.cos(a)*0.35,math.sin(a)*0.35,0.2)); d=prim("cylinder",radius=0.08,depth=0.015,vertices=24,location=c,rotation=(1.2,0,a)); h.part(d,"head",br)
    pl=props.grip_frame(h,"l"); h.part(props._cyl(pl+V((0,0,-1.2)),pl+V((0,0,0.6)),0.025),"hand_l",br)
    hair_long(h,(0.85,0.85,0.85),0.6,9); h.finish("caster"); return h
def Ricordo_Mangiato():
    h=Humanoid("Ricordo_Mangiato",keys={"Magro":1.0,"Viso_Vecchio":0.5},skin=(0.6,0.58,0.58))
    me=h.mesh; rng=random.Random(4); vg=set()
    bm=bmesh.new(); bm.from_mesh(me.data)   # buchi nel corpo: pezzi di memoria mangiati
    kill=[f for f in bm.faces if noise.noise(f.calc_center_median()*6)>0.35]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(me.data); bm.free()
    h.finish("civilian"); return h
def Discensore_Rango_S():
    h=Humanoid("Discensore_Rango_S",keys={"Maschile":1,"Muscoli":1.3,"Dorsali":1.0},skin=(0.55,0.5,0.47)); gd=h.mat("oro_s",(0.85,0.65,0.2),0.25,1); ir=h.mat("acciaio_s",(0.6,0.6,0.65),0.2,1)
    h.wear([dict(name="Piastre",regions=["torso","upperarm","lowerarm","thigh","calf","foot"],thick=0.03,m=ir),dict(name="Mantello",regions=["torso"],thick=0.04,zmin=1.0,pred=lambda c: c.y>0.02,m=h.mat("mantello_s",(0.4,0.05,0.05),0.9))])
    hd=h.rig.data.bones["head"]; h.part(props.helmet(hd.head_local.lerp(hd.tail_local,0.55),0.14,gd,horns=True),"head")
    p=props.grip_frame(h,"r"); h.part(props.sword(p,1.1,ir,gd,wide=1.2),"hand_r"); h.finish("warrior"); return h
def Dente_del_Patto():
    h=Humanoid("Dente_del_Patto",keys={"Maschile":1,"Muscoli":1.5},scales={"root":1.7},skin=(0.85,0.82,0.72))
    for k in range(20):
        b=h.rig.data.bones[random.choice(["spine02","spine01","upperarm01.L","upperarm01.R","head","lowerarm01.L","lowerarm01.R"])]; p=b.head_local.lerp(b.tail_local,random.random())+V((random.uniform(-0.15,0.15),random.uniform(-0.15,0.15),0))
        h.part(props._cone(p,p+V((random.uniform(-0.1,0.1),random.uniform(-0.1,0.1),random.uniform(0.1,0.25))),0.04,0.005,6),b.name,h.mats["skin"])
    h.finish("beast"); return h
# ---------------- BESTIE E COSE ----------------
def Medusa_Pendula():
    c=Creature("Medusa_Pendula",size=1.2); c.bone("bell",(0,0,2.0),(0,0,2.6),"root")
    c.blob((0,0,2.3),0.7,(1,1,0.6)); c.blob((0,0,2.1),0.5,neg=True)
    tent=[]
    for k in range(8):
        a=k/8*TAU; p0=V((math.cos(a)*0.45,math.sin(a)*0.45,2.0)); pts=[p0+V((math.cos(a)*0.1*i,math.sin(a)*0.1*i,-0.4*i)) for i in range(5)]
        tent.append(c.chain(f"t{k}",pts,"bell",radii=[0.07,0.05,0.04,0.03]))
    c.mat("skin",(0.6,0.75,0.95),0.1,0,(0.2,0.4,0.8)); c.build(skin=(0.6,0.75,0.95),disp=0.0)
    def idle(t): P={"bell":[(Y,0.05*S(TAU*t))]}; [P.__setitem__(b,[(X,0.2*S(TAU*t-i*0.6+k))]) for k,tb in enumerate(tent) for i,b in enumerate(tb)]; return P,{"root":(0,0,0.1*S(TAU*t))}
    for n in("Idle","Walk","Run","Eat"): c.action(n,60,idle)
    c.action("Attack",30,lambda t: ({b:[(X,-0.8*S(t*math.pi))] for tb in tent for b in tb},{}),loop=False)
    c.action("Attack2",30,lambda t: ({b:[(Y,0.8*S(t*math.pi))] for tb in tent for b in tb},{}),loop=False)
    c.action("Hurt",12,lambda t: ({"bell":[(X,0.3*S(t*math.pi))]},{}),loop=False)
    c.action("Death",40,lambda t: ({b:[(X,0.5*min(1,t))] for tb in tent for b in tb},{"root":(0,0,-1.5*min(1,t))}),loop=False)
    return c
def Granchio_di_Soffitto(): return quadruped("Granchio_di_Soffitto",L=1.2,R=0.6,H=0.6,head_len=0.5,neck_len=0.3,neck_up=0.0,legs6=True,tail=0,skin=(0.55,0.18,0.1),eye_col=(0.1,0.1,0.1),noise='VORONOI',ears=False,horns=2,horn_len=0.8,leg_r=0.22)
def Mantide_di_Quarzo(): return quadruped("Mantide_di_Quarzo",L=1.6,R=0.3,H=1.0,head_len=0.8,neck_up=1.2,neck_len=1.6,legs6=True,tail=0.3,skin=(0.75,0.6,0.9),eye_col=(1,0.3,1),ears=False,horns=2,horn_len=1.4,leg_r=0.2,noise='VORONOI')
def Kraken_Giovane():
    def extra(c,d):
        for k in range(8):
            a=k/8*TAU; p0=V((math.cos(a)*1.0,math.sin(a)*1.0,0.6)); pts=[p0+V((math.cos(a)*0.6*i,math.sin(a)*0.6*i,-0.12*i+0.2*math.sin(i))) for i in range(6)]
            c.chain(f"tent{k}",pts,d["sp"][0],radii=[0.3,0.25,0.2,0.15,0.08])
    return serpent("Kraken_Giovane",n=4,L=2.5,R=1.2,head_r=1.3,skin=(0.5,0.2,0.25),eye_col=(1,0.8,0.1),rows_teeth=2,rear=0.0,extra=extra,scales=False)
def Golem_di_Muschio():
    h=Humanoid("Golem_di_Muschio",keys={"Maschile":1,"Pesante":1.5,"Muscoli":2,"Braccia":2,"Spalle_Larghe":1.5},scales={"root":1.8,"head":0.7,"hand_l":1.6,"hand_r":1.6},skin=(0.3,0.3,0.28))
    random.seed(7); ms=h.mat("muschio",(0.18,0.35,0.1),0.95)
    for _ in range(60):
        b=h.rig.data.bones[random.choice(["spine02","spine01","spine03","upperarm01.L","upperarm01.R","head","upperleg01.L","upperleg01.R"])]; p=b.head_local.lerp(b.tail_local,random.random())+V((random.uniform(-0.2,0.2),random.uniform(-0.2,0.2),0))
        r=prim("ico_sphere",radius=random.uniform(0.05,0.14),subdivisions=1,location=p); r.scale=(1,1,random.uniform(0.4,1.0)); h.part(r,b.name,ms if random.random()<0.6 else h.mats["skin"])
    h.finish("beast"); return h
def Falena_Nera():
    h=Humanoid("Falena_Nera",keys={"Magro":2,"Gracile":1.5},scales={"root":0.9},skin=(0.05,0.04,0.05)); wm=h.mat("ala_falena",(0.12,0.1,0.1),0.9)
    sp=h.rig.data.bones["spine02"]
    for sx in(1,-1):
        for up in(1,-1):
            w=prim("uv_sphere",radius=0.7,location=sp.tail_local+V((sx*0.6,0.15,up*0.3)),segments=24,ring_count=12); w.scale=(1,0.03,0.7 if up>0 else 0.5); w.rotation_euler=(0,sx*up*0.4,0); h.part(w,"spine02",wm)
    for sx in(1,-1): h.part(props._cone(h.at("head",0.8,(sx*0.03,-0.05,0)),h.at("head",0.8,(sx*0.15,-0.1,0.25)),0.008,0.002,5),"head",wm)
    h.finish("beast"); return h
def Eco_Solido():
    c=Creature("Eco_Solido",size=1.4); c.bone("core",(0,0,1.0),(0,0,1.6),"root"); rng=random.Random(2)
    shards=[]
    for k in range(10):
        a=rng.uniform(0,TAU); r=rng.uniform(0.4,0.9); p=V((math.cos(a)*r,math.sin(a)*r,1.0+rng.uniform(-0.4,0.6))); b=c.bone(f"s{k}",p,p+V((0,0,0.2)),"core"); shards.append(b)
        sh=prim("cone",radius1=0.15,depth=0.6,vertices=4,location=p); sh.rotation_euler=(rng.random()*3,rng.random()*3,0); c.part(sh,b,c.mats.get("glass") or c.mat("glass",(0.85,0.9,1),0.05,0,(0.3,0.4,0.6)))
    c.blob((0,0,1.2),0.3); c.build(skin=(0.9,0.95,1),disp=0)
    def idle(t): return {b:[(Z,0.3*S(TAU*t+i))] for i,b in enumerate(shards)} | {"core":[(Z,TAU*t*0.25)]},{"root":(0,0,0.1*S(TAU*t))}
    for n in("Idle","Walk","Run","Eat"): c.action(n,60,idle)
    c.action("Attack",24,lambda t: ({b:[(X,1.2*S(t*math.pi))] for b in shards},{}),loop=False); c.action("Attack2",24,lambda t: ({b:[(Y,1.2*S(t*math.pi))] for b in shards},{}),loop=False)
    c.action("Hurt",12,lambda t: ({"core":[(X,0.3*S(t*math.pi))]},{}),loop=False); c.action("Death",30,lambda t: ({b:[(X,2*min(1,t))] for b in shards},{"root":(0,0,-1*min(1,t))}),loop=False)
    return c
def Clessidra_Vivente():
    c=Creature("Clessidra_Vivente",size=1.2); c.bone("body",(0,0,0.3),(0,0,1.9),"root")
    gl=c.mat("vetro",(0.85,0.92,1.0),0.03,0,(0.05,0.08,0.12)); sd=c.mat("sabbia",(0.85,0.65,0.3),0.8,0,(0.6,0.35,0.05)); wd=c.mat("legno",(0.22,0.12,0.06),0.7); br=c.mat("ottone",(0.65,0.48,0.2),0.3,1)
    for z in(0.25,1.95): c.cyl(V((0,0,z)),0.6,0.12,"body",wd,v=6)
    for k in range(3):
        a=k/3*TAU+0.5; c.part(props._cyl(V((math.cos(a)*0.5,math.sin(a)*0.5,0.25)),V((math.cos(a)*0.5,math.sin(a)*0.5,1.95)),0.045,8),"body",br)
    for z,sc in((0.7,1),(1.5,1)): c.sphere(V((0,0,z)),0.42,"body",gl,(1,1,1.05))
    c.sphere(V((0,0,0.55)),0.3,"body",sd,(1,1,0.55)); c.sphere(V((0,0,1.45)),0.22,"body",sd,(1,1,0.6))
    c.part(props._cyl(V((0,0,0.6)),V((0,0,1.55)),0.02,6),"body",sd)
    for k in range(5): c.eye(V((math.cos(k/5*TAU)*0.2,math.sin(k/5*TAU)*0.2-0.0,1.45)),0.035,"body",(1.0,0.75,0.2))
    c.blob((0,0,1.1),0.13)
    al=c.chain("armL",[V((0.5,0,1.5)),V((0.95,-0.15,1.15)),V((1.05,-0.45,0.7))],"body",radii=[0.07,0.06,0.04]); ar=c.chain("armR",[V((-0.5,0,1.5)),V((-0.95,-0.15,1.15)),V((-1.05,-0.45,0.7))],"body",radii=[0.07,0.06,0.04])
    for a,sx in((al,1),(ar,-1)):
        for k in range(3): c.claw(V((sx*1.05,-0.45,0.7)),V((sx*(1.0+0.07*k),-0.6,0.5)),0.02,a[-1])
    c.build(skin=(0.35,0.28,0.25),disp=0.004)
    def idle(t): return {"body":[(Z,TAU*t*0.1)],al[0]:[(Y,0.2*S(TAU*t))],ar[0]:[(Y,-0.2*S(TAU*t))]},{"root":(0,0,0.25+0.06*S(TAU*t))}
    for n in("Idle","Walk","Run","Eat"): c.action(n,60,idle)
    c.action("Attack",24,lambda t: ({al[0]:[(X,-1.5*S(t*math.pi))],al[1]:[(X,0.6*S(t*math.pi))]},{"root":(0,-0.3*S(t*math.pi),0.25)}),loop=False); c.action("Attack2",30,lambda t: ({ar[0]:[(X,-1.0*S(t*math.pi))],"body":[(Y,math.pi*min(1,t*1.2))]},{"root":(0,0,0.25)}),loop=False)
    c.action("Hurt",12,lambda t: ({"body":[(X,0.3*S(t*math.pi))]},{"root":(0,0,0.25)}),loop=False); c.action("Death",30,lambda t: ({"body":[(Y,1.5*min(1,t))]},{"root":(0,0,0.25*(1-min(1,t)))}),loop=False)
    return c
def Ouroboros_di_Cenere(): return serpent("Ouroboros_di_Cenere",n=20,L=18.0,R=1.0,head_r=1.3,skin=(0.35,0.33,0.3),eye_col=(1,0.3,0.05),fins=6,rows_teeth=2,horns=2)
def Polipo_di_Carne():
    def extra(c,d):
        for k in range(6):
            a=k/6*TAU; p0=V((math.cos(a)*0.8,math.sin(a)*0.8,0.5)); pts=[p0+V((math.cos(a)*0.5*i,math.sin(a)*0.5*i,-0.08*i)) for i in range(5)]
            c.chain(f"tent{k}",pts,d["sp"][0],radii=[0.22,0.18,0.12,0.07])
    return serpent("Polipo_di_Carne",n=3,L=1.6,R=0.9,head_r=0.9,skin=(0.6,0.25,0.25),eye_col=(1,1,0.6),rows_teeth=1,rear=0.0,extra=extra,scales=False)
def Denti_Erranti():
    c=Creature("Denti_Erranti",size=0.6); c.bone("jawU",(0,0,0.4),(0,-0.4,0.45),"root",tag="head"); jn=c.bone("jawL",(0,0,0.3),(0,-0.4,0.25),"root",tag="jaw")
    c.blob((0,-0.15,0.42),0.3,(1.2,1,0.4)); c.blob((0,-0.15,0.28),0.28,(1.2,1,0.35))
    for k in range(12):
        a=(k/11-0.5)*2.4; p=V((math.sin(a)*0.25,-0.15-math.cos(a)*0.22,0.38)); c.tooth(p,p+V((0,0,-0.12)),0.035,"jawU"); q=V((math.sin(a)*0.23,-0.15-math.cos(a)*0.2,0.3)); c.tooth(q,q+V((0,0,0.1)),0.032,jn)
    legs=[]
    for k in range(6):
        sx=1 if k%2 else -1; y=-0.3+0.15*(k//2); p0=V((sx*0.25,y,0.3)); legs.append(c.chain(f"leg{k}",[p0,p0+V((sx*0.2,0,0.1)),p0+V((sx*0.3,0,-0.3))],"root",radii=[0.04,0.03]))
    c.build(skin=(0.7,0.35,0.35),disp=0.005)
    def walk(t,a=0.5): P={jn:[(X,0.2+0.2*S(TAU*t*2))]}; [P.__setitem__(l[0],[(Y,a*S(TAU*t+i*1.05))]) for i,l in enumerate(legs)]; return P,{}
    c.action("Idle",40,lambda t: walk(t,0.05)); c.action("Walk",24,walk); c.action("Run",14,lambda t: walk(t,0.8)); c.action("Eat",30,lambda t: ({jn:[(X,0.5*S(TAU*t*3))]},{}))
    c.action("Attack",20,lambda t: ({jn:[(X,0.8*S(t*math.pi))]},{"root":(0,-0.5*S(t*math.pi),0.2*S(t*math.pi))}),loop=False); c.action("Attack2",20,lambda t: ({jn:[(X,0.8*S(t*math.pi))]},{"root":(0,0,0.5*S(t*math.pi))}),loop=False)
    c.action("Hurt",10,lambda t: ({jn:[(X,0.3)]},{}),loop=False); c.action("Death",30,lambda t: ({"root":[(Y,math.pi*min(1,t))]},{}),loop=False)
    return c
def Coro_di_Bocche():
    c=Creature("Coro_di_Bocche",size=1.5); sp=c.chain("mass",[V((0,0,0)),V((0,0,1.0)),V((0,0,2.0)),V((0,0,2.8))],"root",radii=[0.9,0.8,0.6])
    rng=random.Random(9); jaws=[]
    for k in range(9):
        a=rng.uniform(0,TAU); z=rng.uniform(0.6,2.6); p=V((math.cos(a)*0.7,math.sin(a)*0.7,z)); b=sp[min(2,int(z))]
        j=c.bone(f"mouth{k}",p,p+V((math.cos(a)*0.2,math.sin(a)*0.2,-0.1)),b,tag="jaw"); jaws.append(j)
        for t in range(5): q=p+V((-math.sin(a)*(t-2)*0.05,math.cos(a)*(t-2)*0.05,0.05)); c.tooth(q,q+V((math.cos(a)*0.06,math.sin(a)*0.06,-0.04)),0.015,j)
    c.build(skin=(0.55,0.4,0.38),disp=0.02)
    def idle(t): return {j:[(X,0.3*max(0,S(TAU*t*2+i)))] for i,j in enumerate(jaws)} | {s:[(Z,0.05*S(TAU*t+i))] for i,s in enumerate(sp)},{}
    for n in("Idle","Walk","Run","Eat"): c.action(n,60,idle)
    c.action("Attack",30,lambda t: ({j:[(X,0.8*S(t*math.pi))] for j in jaws},{}),loop=False); c.action("Attack2",30,lambda t: ({s:[(X,0.4*S(t*math.pi))] for s in sp},{}),loop=False)
    c.action("Hurt",12,lambda t: ({s:[(Z,0.2*S(t*math.pi))] for s in sp},{}),loop=False); c.action("Death",40,lambda t: ({s:[(X,0.5*min(1,t))] for s in sp},{"root":(0,0,-1*min(1,t))}),loop=False)
    return c
def La_Lingua(): return serpent("La_Lingua",n=12,L=7.0,R=0.6,head_r=0.55,skin=(0.75,0.35,0.38),eye_col=(0.6,0.2,0.2),rows_teeth=0,rear=0.2,scales=False)
def Feto_di_Pietra():
    c=Creature("Feto_di_Pietra",size=1.5); sp=c.chain("body",[V((0,0,0.6)),V((0,0,1.4)),V((0,-0.3,2.0))],"root",radii=[0.7,0.6]); hn=c.bone("head",(0,-0.3,2.0),(0,-0.6,2.5),sp[-1],tag="head")
    c.blob((0,-0.45,2.2),0.6); c.blob((0,0,1.0),0.9,(1,1.1,1.2))
    for sx in(1,-1): c.chain(f"arm{sx}",[V((sx*0.5,-0.3,1.6)),V((sx*0.6,-0.6,1.1)),V((sx*0.3,-0.7,0.8))],sp[1],radii=[0.18,0.14]); c.chain(f"leg{sx}",[V((sx*0.4,0,0.6)),V((sx*0.5,-0.5,0.4)),V((sx*0.3,-0.4,0.1))],sp[0],radii=[0.22,0.16])
    c.build(skin=(0.45,0.43,0.4),disp=0.03,noise='VORONOI')
    def idle(t): return {sp[0]:[(X,0.03*S(TAU*t))],hn:[(Z,0.1*S(TAU*t*0.5))]},{}
    for n in("Idle","Walk","Run","Eat"): c.action(n,60,idle)
    c.action("Attack",30,lambda t: ({sp[1]:[(X,0.5*S(t*math.pi))]},{"root":(0,-0.5*S(t*math.pi),0)}),loop=False); c.action("Attack2",30,lambda t: ({hn:[(X,0.6*S(t*math.pi))]},{}),loop=False)
    c.action("Hurt",12,lambda t: ({sp[1]:[(X,-0.3*S(t*math.pi))]},{}),loop=False); c.action("Death",40,lambda t: ({"root":[(Y,1.4*min(1,t))]},{}),loop=False)
    return c
def La_Prima_Gola():
    h=Humanoid("La_Prima_Gola",keys={"Magro":1.5,"Viso_Vecchio":1},scales={"root":1.9,"head":1.3},skin=(0.4,0.15,0.17))
    hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.4)
    for k in range(16):   # la testa è una bocca circolare di denti
        a=k/16*TAU; p=c+V((math.cos(a)*0.08,-0.1,math.sin(a)*0.08)); h.part(props._cone(p,p+V((-math.cos(a)*0.05,-0.02,-math.sin(a)*0.05)),0.012,0,5),"head",h.mat("denti",(0.9,0.86,0.75),0.3))
    h.finish("beast"); return h
def Il_Patto():
    c=Creature("Il_Patto",size=3.0); sp=c.chain("tronco",[V((0,0,0)),V((0,0,2.5)),V((0,0,5.0)),V((0,0,7.0))],"root",radii=[1.4,1.1,0.9])
    rng=random.Random(11); brs=[]
    for k in range(8):
        a=k/8*TAU; p0=V((0,0,6.0)); pts=[p0+V((math.cos(a)*1.0*i,math.sin(a)*1.0*i,0.6*i-0.08*i*i)) for i in range(5)]
        brs.append(c.chain(f"ramo{k}",pts,sp[-1],radii=[0.4,0.3,0.2,0.1]))
    for k in range(12):   # volti nella corteccia
        a=rng.uniform(0,TAU); z=rng.uniform(1.0,5.5); p=V((math.cos(a)*1.0,math.sin(a)*1.0,z)); c.blob(p,0.28,(1,0.6,1.2)); c.blob(p+V((math.cos(a)*0.2,math.sin(a)*0.2,-0.05)),0.07,neg=True)
    gold=c.mat("cuore",(1,0.85,0.5),0.3,0,(1,0.85,0.4)); c.sphere(V((0,-0.9,3.5)),0.45,sp[1],gold)
    c.build(skin=(0.92,0.9,0.86),disp=0.02)
    def idle(t): return {b:[(Z,0.05*S(TAU*t+i))] for i,br in enumerate(brs) for b in br} | {s:[(X,0.01*S(TAU*t))] for s in sp},{}
    for n in("Idle","Walk","Run","Eat"): c.action(n,90,idle)
    c.action("Attack",40,lambda t: ({br[0]:[(X,-0.8*S(t*math.pi))] for br in brs[:4]},{}),loop=False); c.action("Attack2",40,lambda t: ({br[0]:[(Y,0.8*S(t*math.pi))] for br in brs},{}),loop=False)
    c.action("Hurt",12,lambda t: ({sp[1]:[(X,0.08*S(t*math.pi))]},{}),loop=False); c.action("Death",60,lambda t: ({b:[(X,0.6*min(1,t))] for br in brs for b in br},{}),loop=False)
    return c
def Jorogumo():
    """ragno gigante (legs8) + busto di donna sul davanti (corpo MakeHuman è troppo pesante qui: busto metaball)"""
    def extra(c,d):
        ch=d["chest"]; R=d["R"]; tb=c.chain("busto",[ch+V((0,-R*0.3,R*0.5)),ch+V((0,-R*0.5,R*1.6)),ch+V((0,-R*0.55,R*2.4))],d["sp"][-1],radii=[R*0.35,R*0.38,R*0.3])
        hd=ch+V((0,-R*0.55,R*2.85)); hn=c.bone("donna_testa",ch+V((0,-R*0.55,R*2.4)),hd,tb[-1]); c.blob(hd+V((0,0,-R*0.1)),R*0.28,(0.85,0.95,1.05))
        for sx in(1,-1): c.blob(ch+V((sx*R*0.15,-R*0.75,R*1.85)),R*0.14)
        hm=c.mat("capelli",(0.02,0.02,0.02),0.5); hh=Body("h",res=0.02,thr=0.5)
        for k in range(9):
            a=(k/8-0.5)*2.4
            for i in range(12): t=i/11; hh.ball(hd+V((math.sin(a)*R*0.25,R*0.12,R*0.05-R*1.2*t)),R*0.07*(1-0.5*t))
        c.part(hh.bake(voxel=0.02,ratio=0.4),hn,hm)
        for sx,sd in((1,"L"),(-1,"R")): c.chain(f"donna_braccio{sd}",[ch+V((sx*R*0.35,-R*0.5,R*2.1)),ch+V((sx*R*0.6,-R*0.8,R*1.5)),ch+V((sx*R*0.5,-R*1.2,R*1.1))],tb[-1],radii=[R*0.09,R*0.07])
    return quadruped("Jorogumo",L=1.4,R=0.6,H=0.7,head_len=0.4,neck_len=0.2,neck_up=0.0,legs6=True,tail=0,skin=(0.08,0.06,0.07),eye_col=(1,0.1,0.1),ears=False,leg_r=0.18,belly=1.2,extra=extra)
def Mimic():
    c=Creature("Mimic",size=0.8); c.bone("base",(0,0,0.0),(0,0,0.4),"root"); ln=c.bone("coperchio",(0,0.3,0.55),(0,-0.3,0.55),"base",tag="jaw")
    w=c.mat("legno",(0.3,0.18,0.08),0.8); ir=c.mat("ferro",(0.2,0.18,0.15),0.4,0.9)
    c.box((0,0,0.28),(0.9,0.6,0.5),"base",w); c.box((0,0,0.68),(0.92,0.62,0.22),ln,w)
    for k in range(10): x=-0.4+k*0.09; c.tooth(V((x,-0.3,0.55)),V((x,-0.3,0.45)),0.025,ln); c.tooth(V((x,-0.3,0.52)),V((x,-0.3,0.62)),0.025,"base")
    tg=c.chain("lingua",[V((0,0,0.5)),V((0,-0.35,0.5)),V((0,-0.7,0.4)),V((0,-0.95,0.3))],"base",radii=[0.08,0.07,0.05])
    c.blob((0,0,0.3),0.05); c.build(skin=(0.7,0.25,0.3),disp=0)
    c.action("Idle",60,lambda t: ({ln:[(X,0.0)]},{})); c.action("Walk",20,lambda t: ({ln:[(X,0.15*max(0,S(TAU*t*2)))]},{"root":(0,0,0.15*abs(S(TAU*t)))})); c.action("Run",14,lambda t: ({ln:[(X,0.3)]},{"root":(0,0,0.25*abs(S(TAU*t)))}))
    c.action("Eat",30,lambda t: ({ln:[(X,0.5*S(TAU*t*3))]},{})); c.action("Attack",24,lambda t: ({ln:[(X,0.9*S(t*math.pi))],tg[0]:[(X,-0.3*S(t*math.pi))]},{"root":(0,-0.6*S(t*math.pi),0.3*S(t*math.pi))}),loop=False)
    c.action("Attack2",24,lambda t: ({ln:[(X,0.6*S(t*math.pi))]},{}),loop=False); c.action("Hurt",10,lambda t: ({ln:[(X,0.2)]},{}),loop=False); c.action("Death",30,lambda t: ({ln:[(X,1.2*min(1,t))]},{}),loop=False)
    return c
def Fuoco_Freddo():
    c=Creature("Fuoco_Freddo",size=1.0); sp=c.chain("fiamma",[V((0,0,0.2)),V((0,0,0.8)),V((0,0,1.4)),V((0,0,2.0))],"root",radii=[0.45,0.35,0.2])
    c.mat("skin",(0.5,0.9,1),0.3,0,(0.3,0.85,1)); c.build(skin=(0.5,0.9,1),disp=0.04,noise='CLOUDS')
    def idle(t): return {s:[(Z,0.2*S(TAU*t*2+i)),(X,0.1*S(TAU*t*3+i))] for i,s in enumerate(sp)},{}
    for n in("Idle","Walk","Run","Eat"): c.action(n,30,idle)
    c.action("Attack",24,lambda t: ({s:[(X,0.4*S(t*math.pi))] for s in sp},{"root":(0,-0.5*S(t*math.pi),0)}),loop=False); c.action("Attack2",24,lambda t: ({s:[(Z,0.8*S(t*math.pi))] for s in sp},{}),loop=False)
    c.action("Hurt",10,lambda t: ({sp[0]:[(X,0.3)]},{}),loop=False); c.action("Death",30,lambda t: ({},{"root":(0,0,-2*min(1,t))}),loop=False)
    return c
def Cuore_di_Ghiaccio():
    c=Creature("Cuore_di_Ghiaccio",size=2.0); c.bone("cuore",(0,0,1.5),(0,0,2.5),"root"); rng=random.Random(5); sh=[]
    ice=c.mat("ghiaccio",(0.7,0.88,1),0.05,0,(0.15,0.3,0.5)); red=c.mat("cuore",(0.8,0.05,0.08),0.3,0,(1,0.1,0.1))
    c.sphere(V((0,0,2.0)),0.4,"cuore",red)
    for k in range(14):
        a=rng.uniform(0,TAU); el=rng.uniform(-0.8,0.8); d=V((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); b=c.bone(f"scheggia{k}",V((0,0,2.0))+d*0.6,V((0,0,2.0))+d*1.4,"cuore"); sh.append(b)
        c.part(props._cone(V((0,0,2.0))+d*0.5,V((0,0,2.0))+d*rng.uniform(1.2,2.0),0.2,0,5),b,ice)
    c.blob((0,0,2.0),0.2); c.build(skin=(0.7,0.88,1),disp=0)
    def idle(t): return {"cuore":[(Z,TAU*t*0.2),(X,0.05*S(TAU*t*2))]},{"root":(0,0,0.1*S(TAU*t))}
    for n in("Idle","Walk","Run","Eat"): c.action(n,60,idle)
    c.action("Attack",30,lambda t: ({b:[(X,0.8*S(t*math.pi))] for b in sh},{}),loop=False); c.action("Attack2",30,lambda t: ({"cuore":[(Z,TAU*t)]},{}),loop=False)
    c.action("Hurt",10,lambda t: ({"cuore":[(X,0.2)]},{}),loop=False); c.action("Death",40,lambda t: ({b:[(Y,2*min(1,t))] for b in sh},{"root":(0,0,-1.5*min(1,t))}),loop=False)
    return c
def Surtr_Capovolto():
    h=Humanoid("Surtr_Capovolto",keys={"Maschile":1,"Muscoli":2.2,"Pesante":0.6,"Dorsali":2,"Spalle_Larghe":2,"Braccia":2,"Collo_Grosso":2,"Mascella":2},scales={"root":2.4},skin=(0.12,0.05,0.04))
    fl=h.mat("fiamma_nera",(0.3,0.05,0.02),0.4,0,(1,0.25,0.03)); ob=h.mat("ossidiana",(0.03,0.02,0.02),0.2,0.5)
    me=h.mesh; me.data.materials.append(fl); idx=len(me.data.materials)-1
    for p in me.data.polygons:
        if p.material_index==0 and abs(noise.noise(p.center*7))<0.06: p.material_index=idx   # crepe di lava nella pelle
    random.seed(13)
    for k in range(8): a=k/8*TAU; top=h.at("head",0.8); h.part(props._cone(top+V((math.cos(a)*0.1,math.sin(a)*0.1,0)),top+V((math.cos(a)*0.2,math.sin(a)*0.2,0.3)),0.03,0.003,6),"head",ob)
    p=props.grip_frame(h,"r"); b=props.sword(p,2.2,ob,ob,wide=2.5); h.part(b,"hand_r")
    h.finish("warrior"); return h
def Each_uisge(): return quadruped("Each_uisge",L=2.1,R=0.52,H=1.4,head_len=1.4,neck_up=0.75,neck_len=1.2,mane=False,equine=True,hair_col=(0.02,0.08,0.07),tail=1.0,skin=(0.1,0.18,0.2),eye_col=(0.4,1,0.9),noise='VORONOI')
def Coro_degli_Annegati():
    c=Coro_di_Bocche(); c.name="Coro_degli_Annegati"; return c
ALL6=[Annegata,Annegato_Sospeso,Sirena_Rovescia,Discensore_Gelato,Statua_che_Respira,Il_Pastore_Pietrificato,Madre_di_Pietra,Ombra_Staccata,Cieco_Luminoso,Vecchio_Bambino,Soldato_di_Domani,Il_Tuo_Riflesso,
      Cronomante_Cieco,Ricordo_Mangiato,Discensore_Rango_S,Dente_del_Patto,Medusa_Pendula,Kraken_Giovane,Golem_di_Muschio,Falena_Nera,Eco_Solido,Clessidra_Vivente,
      Ouroboros_di_Cenere,Polipo_di_Carne,Denti_Erranti,Coro_di_Bocche,La_Lingua,Feto_di_Pietra,La_Prima_Gola,Il_Patto,Mimic,Fuoco_Freddo,Cuore_di_Ghiaccio,Surtr_Capovolto,Each_uisge]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALL6 if names==["all"] else [f for f in ALL6 if f.__name__ in names]):
        try:
            c=f(); c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()
