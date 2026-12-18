"""ARTROPODI v1 — rig generico per granchi, mantidi, ragni (Jorogumo): carapace, zampe articolate a 3 segmenti
con andatura a tripode, chele/arti raptatori, mandibole. Sostituisce i 'quadrupedi travestiti'."""
import sys; sys.path.insert(0,'./bl')
from creature import *
import props

def _leg(c, name, hip, side, ang, reach, height, r, parent, claw_m=None):
    """zampa: coxa (fuori), femore (su e fuori fino al ginocchio), tibia (giù fino a terra), tarso"""
    d=V((math.cos(ang)*side, math.sin(ang), 0))
    knee=hip+d*reach*0.55+V((0,0,height))
    foot=hip+d*reach+V((0,0,-hip.z))
    coxa=hip+d*reach*0.12+V((0,0,height*0.15))
    tip=foot+d*reach*0.08
    b=c.chain(name,[hip,coxa,knee,foot,tip+V((0,0,0.0))],parent,radii=[r*1.1,r,r*0.8,r*0.45,r*0.2])
    if claw_m: c.part(props._cone(foot,tip+V((0,0,-0.02)),r*0.35,0,6),b[-1],claw_m)
    return b

def _spikes(c, center, rx, ry, rz, n, bone, m, seed=1, h=0.15, top_only=True):
    rng=random.Random(seed)
    for _ in range(n):
        a=rng.uniform(0,TAU); el=rng.uniform(0.25 if top_only else -1,1.2)
        d=V((math.cos(a)*math.cos(el)*rx, math.sin(a)*math.cos(el)*ry, math.sin(el)*rz)); p=center+d*0.92
        c.part(props._cone(p, p+d.normalized()*h*rng.uniform(0.6,1.3), h*0.25, 0, 5), bone, m)

def gait_anims(c, legs, body_bones, extra=None, att=None, att2=None, eat=None, lift=0.35, swing=0.3):
    """legs: lista di (catena, lato, fase); tripode alternato"""
    def walk(t, amp=1.0, speed=1):
        a=TAU*t*speed; P={}
        for ch,side,ph in legs:
            s=S(a+ph); up=max(0,C(a+ph))
            P[ch[0]]=[(Z,swing*amp*s)]
            P[ch[1]]=[(Y,-side*lift*amp*up)]
            P[ch[2]]=[(Y,side*lift*0.6*amp*up)]
        for i,b in enumerate(body_bones): P.setdefault(b,[]).append((Z,0.03*amp*S(a*2+i)))
        if extra: extra(P,t,amp)
        return P,{"root":(0,0,0.02*amp*abs(S(a*2)))}
    c.action("Idle",60,lambda t: walk(t,0.08))
    c.action("Walk",30,lambda t: walk(t,1.0))
    c.action("Run",16,lambda t: walk(t,1.4))
    c.action("Eat",40,eat or (lambda t: walk(t,0.05)))
    c.action("Attack",24,att or (lambda t: ({body_bones[0]:[(X,-0.4*S(t*math.pi))]},{"root":(0,-0.6*S(t*math.pi),0)})),loop=False)
    c.action("Attack2",24,att2 or (lambda t: ({body_bones[0]:[(X,0.3*S(t*math.pi))]},{"root":(0,0,0.4*S(t*math.pi))})),loop=False)
    c.action("Hurt",12,lambda t: ({body_bones[0]:[(X,0.25*S(t*math.pi))]},{}),loop=False)
    def death(t):
        k=min(1,t*1.5); P={}
        for ch,side,ph in legs: P[ch[1]]=[(Y,side*0.9*k)]; P[ch[2]]=[(Y,side*1.3*k)]
        return P,{"root":(0,0,-0.35*k)}
    c.action("Death",40,death,loop=False)

# ---------------------------------------------------------------- GRANCHIO DI SOFFITTO
def Granchio_di_Soffitto():
    c=Creature("Granchio_di_Soffitto",size=1.3)
    sh=c.mat("skin",(0.42,0.12,0.07),0.35); dk=c.mat("chela",(0.12,0.05,0.04),0.3); cl=c.mat("claw",(0.08,0.06,0.05),0.25)
    H=0.75; body=c.bone("carapace",(0,0.35,H),(0,-0.45,H+0.05),"root")
    c.blob((0,0,H+0.05),0.9,(1.25,0.95,0.55)); c.blob((0,0.3,H-0.1),0.7,(1.0,0.85,0.5)); c.blob((0,-0.1,H+0.22),0.6,(1.2,0.9,0.4))
    # bordo dentellato frontale e spine
    for k in range(9):
        x=(k-4)*0.17; p=V((x,-0.78+abs(x)*0.25,H+0.06)); c.part(props._cone(p,p+V((x*0.2,-0.18,0.02)),0.05,0,5),body,dk)
    _spikes(c,V((0,0,H+0.05)),1.0,0.75,0.33,26,body,dk,seed=4,h=0.14)
    # occhi su peduncoli
    for sx in(1,-1):
        st=c.chain(f"peduncolo{'L' if sx>0 else 'R'}",[V((sx*0.18,-0.62,H+0.2)),V((sx*0.24,-0.72,H+0.42))],body,radii=[0.05,0.04])
        c.eye(V((sx*0.24,-0.72,H+0.46)),0.06,st[-1],(0.9,0.6,0.1))
    # mandibole
    for sx in(1,-1): c.part(props._cone(V((sx*0.08,-0.7,H-0.15)),V((sx*0.02,-0.86,H-0.25)),0.05,0.01,6),body,cl)
    legs=[]
    for i in range(4):
        for sx in(1,-1):
            hip=V((sx*0.75,0.25-i*0.22,H-0.05)); ang=math.radians(-35+i*28)
            ch=_leg(c,f"zampa{i}{'L' if sx>0 else 'R'}",hip,sx,ang,1.25,0.32,0.095,body,cl); legs.append((ch,sx,(i%2)*math.pi+(0 if sx>0 else math.pi)))
    # chele enormi
    claws={}
    for sx,sd in((1,"L"),(-1,"R")):
        a=c.chain(f"braccio{sd}",[V((sx*0.6,-0.5,H)),V((sx*1.05,-0.9,H+0.15)),V((sx*0.75,-1.45,H+0.1))],body,radii=[0.12,0.16,0.18])
        palm=c.bone(f"chela{sd}",V((sx*0.75,-1.45,H+0.1)),V((sx*0.6,-2.05,H+0.05)),a[-1])
        dito=c.bone(f"dito{sd}",V((sx*0.68,-1.6,H+0.25)),V((sx*0.55,-2.1,H+0.2)),palm,tag="jaw")
        c.blob(V((sx*0.72,-1.62,H+0.08)),0.3,(1,1.5,0.8))
        c.part(props._cone(V((sx*0.7,-1.8,H+0.0)),V((sx*0.55,-2.25,H+0.02)),0.12,0.0,8),palm,dk)
        c.part(props._cone(V((sx*0.68,-1.62,H+0.25)),V((sx*0.53,-2.15,H+0.18)),0.09,0.0,8),dito,dk)
        for k in range(5):
            p=V((sx*(0.66-k*0.025),-1.85-k*0.07,H+0.1)); c.part(props._cone(p,p+V((0,0,0.06)),0.02,0,4),palm,cl)
        claws[sd]=(a,palm,dito)
    c.build(skin=(0.42,0.12,0.07),disp=0.01,noise='VORONOI',ratio=0.5)
    def extra(P,t,amp):
        for sd,(a,palm,dito) in claws.items(): P[dito]=[(X,0.15*S(TAU*t*2))]
    def att(t):
        k=S(t*math.pi); P={}
        for sx,sd in((1,"L"),(-1,"R")):
            a,palm,dito=claws[sd]; P[a[0]]=[(X,0.6*k)]; P[a[1]]=[(X,-0.5*k)]; P[dito]=[(X,0.5*(1-k))]
        return P,{"root":(0,-0.3*k,0)}
    def att2(t):
        k=S(t*math.pi); a,palm,dito=claws["R"]; return {a[0]:[(Z,-0.9*k)],a[1]:[(Z,0.5*k)],dito:[(X,0.4*k)]},{}
    gait_anims(c,legs,[body],extra,att,att2,swing=0.22)
    return c

# ---------------------------------------------------------------- MANTIDE DI QUARZO
def Mantide_di_Quarzo():
    c=Creature("Mantide_di_Quarzo",size=1.4)
    q=c.mat("skin",(0.78,0.68,0.9),0.15,0,(0.12,0.05,0.18)); cr=c.mat("quarzo",(0.92,0.85,1.0),0.03,0,(0.35,0.2,0.6)); cl=c.mat("claw",(0.3,0.2,0.4),0.2)
    H=1.0
    ab=c.chain("addome",[V((0,0.2,H)),V((0,0.9,H+0.05)),V((0,1.6,H-0.05)),V((0,2.1,H-0.25))],"root",radii=[0.22,0.32,0.28,0.12])
    th=c.chain("torace",[V((0,0.2,H)),V((0,-0.2,H+0.5)),V((0,-0.45,H+1.25))],"root",radii=[0.16,0.12,0.11])
    hd=c.bone("testa",V((0,-0.45,H+1.25)),V((0,-0.75,H+1.4)),th[-1],tag="head")
    # testa triangolare con occhi enormi
    c.blob(V((0,-0.6,H+1.35)),0.17,(1.4,0.8,0.9))
    for sx in(1,-1): c.sphere(V((sx*0.22,-0.62,H+1.42)),0.1,hd,c.mats.get("eye") or c.mat("eye",(0.1,0.0,0.15),0.05,0,(0.9,0.3,1.0)))
    for sx in(1,-1): c.part(props._cone(V((sx*0.05,-0.72,H+1.45)),V((sx*0.25,-1.1,H+1.95)),0.012,0.003,5),hd,cl)
    for sx in(1,-1): c.part(props._cone(V((sx*0.05,-0.76,H+1.22)),V((sx*0.01,-0.85,H+1.08)),0.03,0.005,5),hd,cl)
    # cristalli di quarzo lungo dorso e addome
    rng=random.Random(6)
    for k in range(22):
        bb=ab[min(2,k//8)]; y=0.3+k*0.08; p=V((rng.uniform(-0.12,0.12),y,H+0.2+0.05*S(k)))
        c.part(props._cone(p,p+V((rng.uniform(-0.2,0.2),rng.uniform(-0.05,0.25),rng.uniform(0.25,0.6))),rng.uniform(0.04,0.08),0,6),bb,cr)
    # ali di vetro
    for sx in(1,-1):
        w=prim("uv_sphere",radius=1.0,location=(sx*0.25,0.9,H+0.3),segments=24,ring_count=12); w.scale=(0.22,0.9,0.012); w.rotation_euler=(0.08,sx*0.12,0); c.part(w,ab[0],cr)
    # 4 zampe da cammino lunghe
    legs=[]
    for i,(y,ang) in enumerate([(0.15,-10),(0.45,25)]):
        for sx in(1,-1):
            ch=_leg(c,f"zampa{i}{'L' if sx>0 else 'R'}",V((sx*0.1,y,H)),sx,math.radians(ang),1.6,0.6,0.05,ab[0] if i else th[0],cl)
            legs.append((ch,sx,i*math.pi+(0 if sx>0 else math.pi)))
    # arti raptatori ripiegati (falci)
    arms={}
    for sx,sd in((1,"L"),(-1,"R")):
        a=c.chain(f"falce{sd}",[V((sx*0.08,-0.3,H+0.8)),V((sx*0.18,-0.75,H+0.65)),V((sx*0.16,-0.55,H+1.25))],th[1],radii=[0.07,0.08,0.06])
        tb=c.bone(f"falce_lama{sd}",V((sx*0.16,-0.55,H+1.25)),V((sx*0.14,-0.95,H+0.75)),a[-1])
        c.part(props._cone(V((sx*0.16,-0.55,H+1.25)),V((sx*0.14,-1.0,H+0.72)),0.05,0.005,6),tb,cr)
        for k in range(6):
            p=V((sx*0.17,-0.55-0.07*k,H+1.2-0.08*k)); c.part(props._cone(p,p+V((0,0.04,-0.07)),0.012,0,4),tb,cl)
        arms[sd]=(a,tb)
    c.build(skin=(0.78,0.68,0.9),disp=0.005,ratio=0.5)
    def extra(P,t,amp): P[hd]=[(Z,0.15*S(TAU*t*0.5))]; P[th[1]]=[(X,0.04*S(TAU*t))]
    def att(t):
        k=S(t*math.pi); P={th[1]:[(X,-0.3*k)]}
        for sd,(a,tb) in arms.items(): P[a[0]]=[(X,-1.2*k)]; P[a[1]]=[(X,0.6*k)]; P[tb]=[(X,-0.9*k)]
        return P,{"root":(0,-0.5*k,0)}
    def att2(t):
        k=S(t*math.pi); a,tb=arms["L"]; return {a[0]:[(Z,0.9*k),(X,-0.7*k)],tb:[(X,-1.0*k)]},{}
    def eat(t): a,tb=arms["L"]; return {hd:[(X,0.2*S(TAU*t*3))],a[0]:[(X,-0.4)],tb:[(X,0.3)]},{}
    gait_anims(c,legs,[th[0],ab[1]],extra,att,att2,eat,lift=0.3,swing=0.25)
    return c

# ---------------------------------------------------------------- JOROGUMO
def Jorogumo():
    c=Creature("Jorogumo",size=1.5)
    sk=c.mat("skin",(0.05,0.04,0.05),0.35); pat=c.mat("disegno",(0.6,0.05,0.04),0.3,0,(0.5,0.02,0.02)); pl=c.mat("pelle",(0.82,0.72,0.66),0.5)
    hair=c.mat("capelli",(0.01,0.01,0.012),0.45); kim=c.mat("kimono",(0.35,0.03,0.05),0.6); cl=c.mat("claw",(0.05,0.03,0.03),0.2)
    H=1.0
    ceph=c.bone("cefalotorace",(0,0.3,H),(0,-0.4,H+0.05),"root"); abd=c.bone("addome",(0,0.35,H+0.05),(0,1.9,H+0.4),ceph)
    c.blob((0,-0.05,H),0.55,(1.0,1.2,0.6)); c.blob((0,1.25,H+0.45),1.0,(1.0,1.15,0.85))
    # disegno rosso sull'addome (placche emissive)
    for k in range(5):
        p=V((0,0.75+k*0.25,H+1.12-abs(k-2)*0.08)); w=prim("ico_sphere",radius=0.12,subdivisions=2,location=p); w.scale=(1.6-abs(k-2)*0.4,0.7,0.25); c.part(w,abd,pat)
    for sx in(1,-1):
        for k in range(3):
            p=V((sx*0.6,0.9+k*0.35,H+0.75)); w=prim("ico_sphere",radius=0.09,subdivisions=2,location=p); w.scale=(0.4,1,0.6); c.part(w,abd,pat)
    # filiere
    for sx in(1,-1): c.part(props._cone(V((sx*0.08,2.15,H+0.35)),V((sx*0.1,2.35,H+0.3)),0.05,0.01,6),abd,sk)
    legs=[]
    for i in range(4):
        for sx in(1,-1):
            ch=_leg(c,f"zampa{i}{'L' if sx>0 else 'R'}",V((sx*0.4,0.2-i*0.17,H)),sx,math.radians(-50+i*33),2.4,0.85,0.07,ceph,cl)
            legs.append((ch,sx,(i%2)*math.pi+(0 if sx>0 else math.pi)))
    # busto di donna che emerge dal cefalotorace
    tb=c.chain("busto",[V((0,-0.35,H+0.25)),V((0,-0.45,H+0.75)),V((0,-0.5,H+1.2)),V((0,-0.52,H+1.45))],ceph,radii=[0.2,0.16,0.19,0.07])
    for sx in(1,-1): c.blob(V((sx*0.09,-0.6,H+1.05)),0.085)
    c.blob(V((0,-0.48,H+0.65)),0.17,(1.1,0.8,1.0))
    hd=c.bone("testa",V((0,-0.52,H+1.45)),V((0,-0.53,H+1.75)),tb[-1],tag="head")
    c.blob(V((0,-0.54,H+1.6)),0.12,(0.82,0.95,1.12))
    for sx in(1,-1): c.eye(V((sx*0.04,-0.645,H+1.62)),0.014,hd,(1.0,0.15,0.1))
    for sx in(1,-1):   # 4 occhi da ragno sulla fronte
        for k in range(2): c.eye(V((sx*(0.025+k*0.03),-0.635,H+1.7)),0.008,hd,(1.0,0.15,0.1))
    # capelli lunghissimi neri
    hb=Body("hair",res=0.015,thr=0.5)
    for k in range(13):
        a=(k/12-0.5)*3.0
        for i in range(16):
            t=i/15; hb.ball(V((math.sin(a)*0.12*(1+t*0.5),-0.54+math.cos(a)*0.08+0.12*t*(1 if abs(a)<1.2 else 0.3),H+1.7-1.1*t)),0.035*(1-0.5*t))
    c.part(hb.bake(voxel=0.015,ratio=0.5),hd,hair)
    # kimono strappato sulle spalle
    k1=prim("cone",radius1=0.32,radius2=0.15,depth=0.55,vertices=20,location=(0,-0.48,H+0.95)); k1.scale=(1.1,0.75,1); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete(type='ONLY_FACE') if False else None; bpy.ops.object.mode_set(mode='OBJECT'); c.part(k1,tb[1],kim)
    arms={}
    for sx,sd in((1,"L"),(-1,"R")):
        a=c.chain(f"braccio{sd}",[V((sx*0.2,-0.5,H+1.3)),V((sx*0.4,-0.6,H+0.95)),V((sx*0.35,-0.85,H+0.75)),V((sx*0.33,-0.95,H+0.7))],tb[2],radii=[0.05,0.04,0.03])
        for k in range(4): c.part(props._cone(V((sx*0.33,-0.95,H+0.7)),V((sx*(0.32+k*0.015),-1.1,H+0.62)),0.008,0,4),a[-1],cl)
        arms[sd]=a
    c.build(skin=(0.05,0.04,0.05),disp=0.006,ratio=0.5)
    def extra(P,t,amp):
        P[hd]=[(Z,0.25*S(TAU*t*0.5))]; P[tb[1]]=[(X,0.05*S(TAU*t))]
        for sd,a in arms.items(): P[a[0]]=[(X,0.1*S(TAU*t+(0 if sd=="L" else 1)))]
    def att(t):
        k=S(t*math.pi); P={tb[1]:[(X,-0.5*k)]}
        for sd,a in arms.items(): P[a[0]]=[(X,-1.3*k)]; P[a[1]]=[(X,0.8*k)]
        return P,{"root":(0,-0.8*k,0.2*k)}
    def att2(t):   # alza le zampe anteriori e sputa ragnatela
        k=S(t*math.pi); P={ceph:[(X,-0.5*k)],hd:[(X,0.3*k)]}
        for ch,side,ph in legs[:2]: P[ch[1]]=[(Y,-side*0.8*k)]
        return P,{"root":(0,0,0.3*k)}
    gait_anims(c,legs,[ceph,abd],extra,att,att2,swing=0.25)
    return c

ALLA=[Granchio_di_Soffitto,Mantide_di_Quarzo,Jorogumo]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALLA if names==["all"] else [f for f in ALLA if f.__name__ in names]):
        try:
            c=f(); c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()
