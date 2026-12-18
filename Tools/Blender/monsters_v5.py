"""MOSTRI v5 — i mostri del folklore aggiunti da Brendon, adattati alla lore della Gola."""
import sys; sys.path.insert(0,'./bl')
from monsters_v4 import *
from monsters_v4 import _hair_long
from rigs import quadruped, serpent
import props
def Grootslang():
    """Lago 21-30, tana di diamanti: testa d'elefante con zanne enormi e proboscide che si apre in fauci, gorgiera rossa, coda con artiglio."""
    def extra(c,d):
        R=d["R"]; hn=d["heads"][0]; b=c.rig if False else None
        ch=d["chest"]; nt=ch+V((0,-R*0.9,R*0.9))   # testa
        red=c.mat("frill",(0.62,0.08,0.06),0.55); tusk=c.mat("tusk",(0.86,0.82,0.72),0.35)
        for sx in(1,-1):   # orecchie-gorgiera rosse
            e=prim("uv_sphere",radius=R*1.0,location=nt+V((sx*R*0.9,R*0.3,R*0.4)),segments=20,ring_count=10); e.scale=(0.12,0.9,1.0); e.rotation_euler=(0,sx*0.4,sx*0.3); c.part(e,hn,red)
            c.horn(nt+V((sx*R*0.35,-R*0.6,-R*0.35)),nt+V((sx*R*1.2,-R*2.2,R*1.4)),R*0.16,hn,curve=R*0.9,seg=10,m=tusk)
        # proboscide che si divide in due fauci dentate
        for sx in(1,-1):
            p0=nt+V((sx*R*0.08,-R*0.7,-R*0.1)); p1=p0+V((sx*R*0.25,-R*0.9,-R*0.7)); p2=p1+V((sx*R*0.35,-R*0.3,-R*0.8))
            c.tube(p0,p1,R*0.28,R*0.2); c.tube(p1,p2,R*0.2,R*0.1)
            for k in range(6): q=p1.lerp(p2,k/6)+V((-sx*R*0.12,0,0)); c.tooth(q,q+V((-sx*R*0.15,-R*0.03,0)),R*0.03,hn)
        for i,b in enumerate(d["sp"]+d["tail"]):   # creste rosse lungo schiena e coda
            bb=c.bones[b]; p=bb[0].lerp(bb[1],0.5)+V((0,0,R*0.7*(1 if b in d["sp"] else 0.45)))
            f=prim("cone",radius1=R*0.45,depth=R*0.7,vertices=3,location=p); f.scale=(0.12,1,1); c.part(f,b,red)
        tl=d["tail"][-1] if d["tail"] else d["sp"][0]; tp=c.bones[tl][1]
        for k in(-1,0,1): c.claw(tp+V((k*R*0.1,0,0)),tp+V((k*R*0.25,R*0.35,R*0.25)),R*0.06,tl)
    return quadruped("Grootslang",L=2.6,R=0.75,H=1.3,head_len=0.9,neck_len=0.7,neck_up=0.6,snout=0.8,tail=2.2,tail_r=0.22,skin=(0.36,0.37,0.38),eye_col=(1,0.4,0.1),ears=False,jaw=True,leg_r=0.36,bulk=1.1,extra=extra)
def Nuckelavee():
    """Boss del Lago (30): cavallo scuoiato fuso con un cavaliere senza pelle; vene nere e sangue che bolle; il suo fiato porta il Grigiore ai raccolti di Soglia."""
    def extra(c,d):
        R=d["R"]; sp=d["sp"]; mid=d["mid"]; vein=c.mat("vena",(0.02,0.02,0.02),0.3); bl=c.mat("sangue",(0.9,0.15,0.05),0.3,0,(1,0.2,0.05))
        base=c.bones[sp[2]][0]+V((0,0,R*0.6)); top=base+V((0,-0.1,1.1))
        tb=c.chain("rider",[base,base.lerp(top,0.5),top],sp[2],radii=[R*0.55,R*0.6,R*0.45])
        c.blob(top+V((0,-0.05,-0.1)),R*0.75,(1.3,0.8,0.9))   # torace del cavaliere
        hd=top+V((0,-0.2,0.55)); hn=c.bone("rider_head",top,hd,tb[-1]); c.blob(hd+V((0,0,-0.15)),R*0.55,(0.9,1.1,1.0))
        c.eye(hd+V((0.12,-0.3,-0.12)),0.06,hn,(1,0.1,0)); c.eye(hd+V((-0.12,-0.3,-0.12)),0.06,hn,(1,0.1,0))
        for k in range(10): a=(k/9-0.5)*1.6; p=hd+V((math.sin(a)*0.25,-0.33,-0.32)); c.tooth(p,p+V((0,-0.02,-0.08)),0.02,hn)
        for sx,sd in((1,"L"),(-1,"R")):   # braccia lunghissime fino a terra
            sh=top+V((sx*R*0.8,0,0)); el=sh+V((sx*0.4,-0.1,-0.8)); wr=el+V((sx*0.2,-0.2,-0.9)); hp=wr+V((0,-0.1,-0.25))
            ab=c.chain(f"rarm{sd}",[sh,el,wr,hp],tb[-1],radii=[R*0.25,R*0.2,R*0.16])
            for k in(-1,0,1): c.claw(hp+V((0,k*0.05,0)),hp+V((sx*0.03,k*0.05-0.05,-0.22)),0.02,ab[-1])
        rng=random.Random(4)
        for _ in range(26):   # vene nere in rilievo
            b=rng.choice(sp+tb); bb=c.bones[b]; p=bb[0].lerp(bb[1],rng.random()); a=rng.uniform(0,TAU)
            q=p+V((math.cos(a)*R*0.8,math.sin(a)*R*0.6,rng.uniform(-0.3,0.3)))
            c.part(props._cyl(q,q+V((rng.uniform(-0.4,0.4),rng.uniform(-0.4,0.4),rng.uniform(-0.3,0.3))),0.02,6),b,vein)
        for _ in range(8): b=rng.choice(sp); bb=c.bones[b]; p=bb[0].lerp(bb[1],rng.random())+V((rng.uniform(-R,R)*0.7,0,R*0.6)); c.part(prim("ico_sphere",radius=0.06,subdivisions=1,location=p),b,bl)
    return quadruped("Nuckelavee",L=2.3,R=0.55,H=1.35,head_len=1.6,neck_up=0.8,neck_len=1.3,mane=False,tail=0.6,skin=(0.5,0.1,0.08),eye_col=(1,0.1,0.0),ears=False,extra=extra,noise='VORONOI')
def Hafgufa():
    """Boss del Mare Pensile (50): così vasto che il suo dorso sembra un arcipelago di rocce appeso all'oceano del soffitto; un profumo dalla bocca attira tutto ciò che nuota (e te)."""
    def extra(c,d):
        rock=c.mat("isola",(0.22,0.21,0.2),0.85); moss=c.mat("alga",(0.12,0.25,0.15),0.9); rng=random.Random(8)
        for i,b in enumerate(d["sp"]):
            bb=c.bones[b]; p=bb[0].lerp(bb[1],0.5)
            for _ in range(3):
                q=p+V((rng.uniform(-1.2,1.2),rng.uniform(-0.5,0.5),d["radii"][min(i,len(d["radii"])-1)]*0.8))
                o=prim("ico_sphere",radius=rng.uniform(0.4,1.0),subdivisions=2,location=q); o.scale=(1,1,rng.uniform(0.6,1.8)); applyall(o)
                for v in o.data.vertices: v.co+=v.normal*0.25*noise.noise(v.co*1.3)
                c.part(o,b,rock if rng.random()<0.7 else moss)
        hd=d["hd"]; nk=d["nk"]
        for sx in(1,-1):   # pinne-tentacolo
            for k in range(3):
                p=nk+V((sx*1.2,1.0+k*1.2,-0.8)); tb=Body("tent",res=0.08,thr=0.5)
                for i in range(12): t=i/11; tb.ball(p+V((sx*2.5*t,0.8*t,-1.2*t+0.4*math.sin(t*5))),0.35*(1-0.7*t))
                o=tb.bake(voxel=0.07,ratio=0.4); c.part(o,d["sp"][-2-k],c.mats.get("skin") or c.mat("skin",(0.2,0.24,0.25),0.7))
    from mathutils import noise
    return serpent("Hafgufa",n=10,L=16.0,R=2.0,head_r=2.4,skin=(0.2,0.24,0.25),eye_col=(0.9,1,0.6),rows_teeth=3,rear=0.1,extra=extra)
def Bakunawa():
    """Boss del Sole Nero (70): il drago-serpente marino che ha inghiottito la luna della Gola. Per questo il sole laggiù è nero. Ucciderlo restituisce la luce."""
    def extra(c,d):
        moon=c.mat("luna",(0.95,0.95,1.0),0.2,0,(0.9,0.9,1.0)); hd=d["hd"]; nk=d["nk"]
        c.sphere(nk.lerp(hd,0.55)+V((0,0,-0.1)),0.45,"jaw",moon)   # la luna inghiottita, in gola
    return serpent("Bakunawa",n=18,L=14.0,R=0.9,head_r=1.1,skin=(0.12,0.2,0.28),eye_col=(1,0.9,0.4),fins=9,whiskers=True,horns=2,rows_teeth=2,extra=extra)
def Falag():
    """Boss del Ventre (90): il serpente sotterraneo che potrebbe inghiottire il mondo. Non lo fa solo perché teme il Patto. Le pareti del Ventre sono il suo corpo."""
    return serpent("Falag",n=22,L=24.0,R=1.8,head_r=2.6,skin=(0.28,0.12,0.12),eye_col=(1,0.5,0.0),rows_teeth=4,fins=0,horns=4,rear=0.5)
def Pesta():
    """La Peste Nera della Gola: una vecchia in stracci scuri. Con la SCOPA: chi resta nella stanza muore. Con il RASTRELLO: qualcuno si salva."""
    for tool in ("Scopa","Rastrello"):
        h=Humanoid("Pesta_"+tool,keys={"Femminile":1,"Anziano_F":1.5,"Magro":1.8,"Viso_Vecchio":2.0,"Naso_Grande":1.2,"Naso_Aquilino":1.5,"Mento":1.4},scales={"root":0.95,"spine03":1.05},skin=(0.62,0.6,0.55))
        rag=h.mat("stracci",(0.05,0.05,0.045),0.98); wd=h.mat("legno",(0.22,0.16,0.1),0.85); st=h.mat("saggina",(0.45,0.38,0.22),0.9)
        h.wear([dict(name="Stracci",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf","neck"],thick=0.035,zmin=0.02,m=rag)])
        # cappuccio: guscio aperto davanti che lascia vedere solo il viso scavato
        gi=h.mesh.vertex_groups["head"].index; hv=[v.co for v in h.mesh.data.vertices if any(g.group==gi and g.weight>0.6 for g in v.groups)]
        c=sum(hv,V())/len(hv); c.z=(c.z+max(v.z for v in hv))/2   # centro reale del cranio dalla mesh
        hood=prim("uv_sphere",radius=0.15,location=(0,0,0),segments=24,ring_count=12); bm=bmesh.new(); bm.from_mesh(hood.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y<-0.05 and v.co.z<0.07],context='VERTS'); bm.to_mesh(hood.data); bm.free()
        hood.scale=(0.88,1.05,1.0); hood.location=c+V((0,0.02,0.0)); hood.rotation_euler=(-0.35,0,0); so=hood.modifiers.new("s",'SOLIDIFY'); so.thickness=0.02; h.part(hood,"head",rag)
        for k in range(7):   # lembi strappati del cappuccio che pendono sulle spalle
            a=(k/6-0.5)*2.6; p0=c+V((math.sin(a)*0.15,0.05+0.08*math.cos(a),-0.08)); h.part(props._cone(p0,p0+V((math.sin(a)*0.05,0.04,-0.3)),0.05,0.005,5),"head",rag)
        p=props.grip_frame(h,"r"); ps=[props._cyl(p+V((0,0,-1.0)),p+V((0,0,0.5)),0.018)]; setmat(ps[0],wd)
        if tool=="Scopa":
            for k in range(26): a=k/26*TAU; q=p+V((math.cos(a)*0.06,math.sin(a)*0.06,-1.0)); ps.append(props._cyl(q,q+V((math.cos(a)*0.08,math.sin(a)*0.08,-0.4)),0.006,4)); setmat(ps[-1],st)
        else:
            bar=props._box(p+V((0,0,-1.0)),(0.45,0.03,0.03)); setmat(bar,wd); ps.append(bar)
            for k in range(8): q=p+V((-0.2+k*0.057,0,-1.0)); ps.append(props._cone(q,q+V((0,-0.05,-0.14)),0.01,0.002,5)); setmat(ps[-1],h.mat("ferro",(0.2,0.19,0.18),0.5,0.9))
        h.part(join(ps),"hand_r"); h.finish("caster"); h.export(); print("OK Pesta_"+tool,flush=True)
    return None
def Qalupalik():
    """Caldera Bianca (31-40): donna del mare sotto il ghiaccio, pelle verde, unghie lunghe, amauti (giaccone con marsupio). Trascina sotto il ghiaccio chi si avvicina ai bordi: famigli e compagni compresi."""
    h=Humanoid("Qalupalik",keys={"Femminile":1,"Magro":0.6,"Labbra":0.6,"Naso_Piccolo":1.2,"Mani_Grandi":1.4,"Viso_Vecchio":0.4},scales={"root":1.05,"hand_l":1.3,"hand_r":1.3},skin=(0.25,0.42,0.3))
    fur=h.mat("amauti",(0.75,0.7,0.6),0.95); trim=h.mat("bordo",(0.35,0.28,0.2),1.0); nail=h.mat("unghie",(0.1,0.12,0.08),0.3)
    h.wear([dict(name="Amauti",regions=["torso","upperarm","lowerarm","pelvis","thigh"],thick=0.045,zmin=0.55,m=fur)])
    hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.5)
    hood=prim("uv_sphere",radius=0.17,location=(0,0,0),segments=24,ring_count=12); bm=bmesh.new(); bm.from_mesh(hood.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y<-0.06 and v.co.z<0.09],context='VERTS'); bm.to_mesh(hood.data); bm.free()
    hood.scale=(1.05,1.15,1.15); hood.location=c+V((0,0.03,0.02)); s=hood.modifiers.new("s",'SOLIDIFY'); s.thickness=0.025; h.part(hood,"head",fur)
    ring=prim("torus",major_radius=0.13,minor_radius=0.03,location=c+V((0,-0.07,0.0)),rotation=(math.pi/2,0,0)); h.part(ring,"head",trim)
    sp=h.rig.data.bones["spine02"]; pouch=prim("uv_sphere",radius=0.22,location=sp.head_local+V((0,0.2,0)),segments=20,ring_count=10); pouch.scale=(1,0.7,1.2); h.part(pouch,"spine02",fur)
    for s_ in("L","R"):
        for f in range(1,6):
            b=h.rig.data.bones.get(f"finger{f}-3.{s_}")
            if b: h.part(props._cone(b.tail_local,b.tail_local+(b.tail_local-b.head_local).normalized()*0.11,0.008,0.0,6),b.name,nail)
    random.seed(12)
    for _ in range(40):   # squame sul collo e sulle mani
        b=h.rig.data.bones[random.choice(["neck01","neck02","lowerarm02.L","lowerarm02.R"])]; p=b.head_local.lerp(b.tail_local,random.random())+V((random.uniform(-0.04,0.04),random.uniform(-0.04,0.04),0))
        sc=prim("uv_sphere",radius=0.012,location=p,segments=6,ring_count=4); sc.scale=(1,0.4,1); h.part(sc,b.name,h.mat("squame",(0.15,0.35,0.25),0.3))
    h.finish("beast"); return h
def Camazotz():
    """Sole Nero (61-70), miniboss: il dio-pipistrello di una grotta-Xibalba dentro la Gola. Decapita chi entra nel suo buio: sotto il 15% di vita il suo colpo è un'esecuzione."""
    h=Humanoid("Camazotz",keys={"Maschile":1,"Seno_Piccolo":1.5,"Muscoli":1.8,"Dorsali":2,"Spalle_Larghe":1.4,"Braccia":1.5,"Magro":0.5,"Mani_Grandi":1.5,"Piedi_Grandi":1.3},
        scales={"root":1.25,"upperarm01.L":1.3,"upperarm01.R":1.3,"lowerarm01.L":1.35,"lowerarm01.R":1.35,"hand_l":1.5,"hand_r":1.5},skin=(0.12,0.1,0.11))
    mem=h.mat("membrana",(0.18,0.08,0.08),0.6); gold=h.mat("oro_maya",(0.85,0.62,0.2),0.3,1.0); claw=h.mat("artiglio",(0.05,0.04,0.04),0.3)
    hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.5)
    sk=Body("bat",res=0.01,thr=0.5); sk.ball(c,0.12,(1,1.05,1)); sk.ball(c+V((0,-0.12,-0.04)),0.07,(0.9,1.3,0.8))   # muso
    sk.ball(c+V((0,-0.2,0.0)),0.035,(1.2,0.5,1.6))   # foglia nasale
    o=sk.bake(voxel=0.008,ratio=0.5); h.part(o,"head",h.mats["skin"])
    for sx in(1,-1):
        e=prim("cone",radius1=0.09,depth=0.32,vertices=12,location=c+V((sx*0.1,0.02,0.22))); e.scale=(1,0.35,1); e.rotation_euler=(0.2,sx*0.35,0); h.part(e,"head",mem)
        h.eye(c+V((sx*0.05,-0.13,0.03)),0.018,"head",(1,0.3,0.05))
        for k in range(2): q=c+V((sx*0.03*(k+1),-0.17,-0.08)); h.part(props._cone(q,q+V((0,-0.01,-0.07)),0.008,0,5),"head",h.mat("zanna",(0.9,0.88,0.8),0.3))
        # ALI vere: 4 dita-stecche dal polso, membrana tesa fino al fianco; a riposo si chiudono come un mantello alto dietro le spalle
        sd='L' if sx>0 else 'R'; wb=h.rig.data.bones["spine03"]; w0=h.at("spine03",0.8,(sx*0.13,0.13,0.02))
        tips=[w0+V((sx*(0.45+0.32*k),0.3+0.08*k,0.95-0.42*k)) for k in range(4)]
        for t in tips:
            st=props._cyl(w0,t,0.014,6); h.part(st,wb.name,h.mats["skin"]); h.part(props._cone(t,t+(t-w0).normalized()*0.12,0.012,0,5),wb.name,claw)
        root=[w0+V((sx*0.02,0.02,-0.1)),h.at("spine02",0.5,(sx*0.12,0.15,0)),h.at("spine01",0.5,(sx*0.14,0.15,0)),h.at("pelvis_root",0.5,(sx*0.16,0.14,0.0))]
        vs=[w0]+tips+[root[3],root[2],root[1],root[0]]
        fs=[(0,1,2),(0,2,3),(0,3,4),(4,5,6),(4,6,7),(4,7,8),(0,4,8)]
        me=bpy.data.meshes.new("w"); me.from_pydata(vs,[],fs); ob=bpy.data.objects.new("w",me); bpy.context.collection.objects.link(ob)
        ss=ob.modifiers.new("ss",'SUBSURF'); ss.levels=2; so=ob.modifiers.new("so",'SOLIDIFY'); so.thickness=0.012; h.part(ob,wb.name,mem)
    for s_ in("L","R"):
        for f in range(1,6):
            b=h.rig.data.bones.get(f"finger{f}-3.{s_}")
            if b: h.part(props._cone(b.tail_local,b.tail_local+(b.tail_local-b.head_local).normalized()*0.1,0.012,0.0,6),b.name,claw)
    pec=h.rig.data.bones["spine01"]; h.part(prim("torus",major_radius=0.2,minor_radius=0.03,location=pec.tail_local+V((0,-0.05,-0.05)),rotation=(1.2,0,0)),"spine01",gold)   # collare d'oro
    h.wear([dict(name="Perizoma",regions=["pelvis","thigh"],thick=0.015,zmin=0.95,zmax=1.3,m=gold)])
    h.finish("beast"); return h
ALL5=[Grootslang,Nuckelavee,Hafgufa,Bakunawa,Falag,Pesta,Qalupalik,Camazotz]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALL5 if names==["all"] else [f for f in ALL5 if f.__name__ in names]):
        try:
            c=f()
            if c: c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()
