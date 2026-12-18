"""MOSTRI v7: Bukavac (lago, sei corna), Coro degli Annegati (campana e corpi fusi), Kraken dalle Cento Braccia (boss evoluto)."""
import sys; sys.path.insert(0,'./bl')
from monsters_v4 import *
from rigs import quadruped, serpent
import props, bocca

def Bukavac():
    """Folklore slavo: mostro a sei corna che esce dai laghi di notte, gracida come un tuono e strangola chi trova sulla riva.
    Nella Gola: anfibio enorme del Lago (21-30); il suo urlo è un'onda che stordisce."""
    def extra(c,d):
        R=d["R"]; hn=d["heads"][0]; ch=d["chest"]
        warts=c.mat("verruche",(0.2,0.24,0.12),0.5); horn=c.mat("corno",(0.12,0.1,0.08),0.35); sac=c.mat("sacco_gola",(0.55,0.5,0.25),0.4)
        hd=c.bones[hn]; hc=hd[0].lerp(hd[1],0.35)
        c.blob(hc+V((0,0,-R*0.1)),R*0.95,(1.5,1.1,0.7))                       # testa larga e piatta da rospo
        c.sphere(hc+V((0,-R*0.2,-R*0.55)),R*0.45,hn,sac,(1.2,1.0,0.8))        # sacco vocale gonfio
        for k in range(6):                                                    # sei corna ricurve all'indietro
            sx=-1 if k%2 else 1; t=k//2; b=hc+V((sx*R*(0.35+0.18*t),R*(0.1+0.3*t),R*(0.45-0.08*t)))
            c.horn(b,b+V((sx*R*(0.5+0.2*t),R*(1.1+0.2*t),R*(0.6-0.25*t))),R*(0.13-0.02*t),hn,curve=R*0.35,m=horn)
        rng=random.Random(4)
        for _ in range(40):                                                   # verruche sul dorso
            sb=rng.choice(d["sp"]); h_,t_,_p=c.bones[sb]; p=h_.lerp(t_,rng.random())+V((rng.uniform(-R*0.6,R*0.6),rng.uniform(-0.1,0.1),R*rng.uniform(0.55,0.85)))
            c.sphere(p,R*rng.uniform(0.05,0.1),sb,warts)
    return quadruped("Bukavac",L=1.9,R=0.62,H=0.8,head_len=1.0,neck_len=0.45,neck_up=0.1,belly=0.9,bulk=1.3,leg_r=0.4,tail=0.5,tail_r=0.14,
                     skin=(0.25,0.28,0.15),eye_col=(1.0,0.85,0.1),noise='VORONOI',disp=0.02,ears=False,snout=1.4,extra=extra)

def Coro_degli_Annegati():
    """Lago: sei annegati fusi insieme che camminano come una cosa sola, sotto una campana che suona da sé. Cantano: chi li ascolta perde il fiato."""
    c=Creature("Coro_degli_Annegati",size=2.0)
    sp=c.chain("massa",[V((0,0,0.0)),V((0,0,0.9)),V((0,0,1.8)),V((0,0,2.6))],"root",radii=[0.3,0.26,0.2])
    bell=c.bone("campana",V((0,0,2.6)),V((0,0,3.6)),sp[-1])
    br=c.mat("bronzo",(0.32,0.22,0.1),0.35,1.0); verd=c.mat("verderame",(0.2,0.42,0.35),0.6); skin=c.mat("pelle_annegata",(0.45,0.55,0.55),0.45); alga=c.mat("alghe",(0.08,0.2,0.1),0.6)
    # campana di bronzo appesa a due catene, con il battaglio
    b=prim("cone",radius1=0.55,radius2=0.25,depth=0.8,vertices=32,location=(0,0,3.25)); bm=bmesh.new(); bm.from_mesh(b.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.z<-0.9],context='FACES'); bm.to_mesh(b.data); bm.free()
    so=b.modifiers.new("s",'SOLIDIFY'); so.thickness=0.04; c.part(b,bell,br)
    lip=prim("torus",major_radius=0.56,minor_radius=0.05,location=(0,0,2.86)); c.part(lip,bell,verd)
    c.part(props._cyl(V((0,0,3.2)),V((0,0,2.75)),0.03,8),bell,br); c.sphere(V((0,0,2.72)),0.09,bell,br)
    for sx in(1,-1): c.part(props.chains([V((sx*0.2,0,3.65)),V((sx*0.5,0.1,2.4)),V((sx*0.7,0.0,1.4))],0.02,br),bell)
    # sei corpi in posa urlante fusi attorno alla massa
    for k in range(6):
        o=bocca.screaming_body(30+k); a=k/6*TAU
        o.rotation_euler=(random.uniform(-0.3,0.3),random.uniform(-0.2,0.2),a+math.pi/2); o.location=(math.cos(a)*0.25,math.sin(a)*0.25,random.uniform(0.0,0.7)); applyall(o)
        c.part(o,sp[min(2,k%3)],skin)
    c.blob((0,0,0.9),0.32,(1,1,1.5))
    rng=random.Random(9)
    for _ in range(18):   # alghe che pendono
        a=rng.uniform(0,TAU); p=V((math.cos(a)*0.5,math.sin(a)*0.5,rng.uniform(0.8,2.3))); c.part(props._cyl(p,p+V((0,0,-rng.uniform(0.4,1.0))),0.015,5),sp[1],alga)
    c.build(skin=(0.45,0.55,0.55),disp=0.01)
    def idle(t): return {sp[0]:[(Z,0.05*S(TAU*t))],sp[1]:[(X,0.04*S(TAU*t))],sp[2]:[(Y,0.05*S(TAU*t+1))],bell:[(X,0.12*S(TAU*t*2))]},{}
    def walk(t,a=1.0): return {sp[0]:[(Z,0.12*a*S(TAU*t))],sp[1]:[(X,0.08*a*S(TAU*t*2))],bell:[(X,0.2*a*S(TAU*t*2)),(Y,0.1*a*S(TAU*t))]},{"root":(0,0,0.06*a*abs(S(TAU*t)))}
    c.action("Idle",60,idle); c.action("Walk",40,walk); c.action("Run",24,lambda t: walk(t,1.6)); c.action("Eat",40,idle)
    c.action("Attack",30,lambda t: ({sp[1]:[(X,-0.4*S(t*math.pi))],sp[2]:[(X,-0.3*S(t*math.pi))]},{"root":(0,-0.5*S(t*math.pi),0)}),loop=False)
    c.action("Attack2",40,lambda t: ({bell:[(X,0.9*S(t*math.pi*3)*(1-t))]},{}),loop=False)   # la campana suona: il canto
    c.action("Hurt",12,lambda t: ({sp[1]:[(X,0.2*S(t*math.pi))]},{}),loop=False)
    c.action("Death",50,lambda t: ({sp[0]:[(X,1.3*min(1,t))],bell:[(X,-0.8*min(1,t))]},{"root":(0,0,-0.5*min(1,t))}),loop=False)
    return c

def Kraken_Cento_Braccia():
    """Mare Pensile, boss evoluto: testa-mantello enorme con occhio unico dorato, becco, dodici braccia con ventose e uncini, relitti incastrati."""
    def extra(c,d):
        sp=d["sp"]; R=1.4
        ey=c.mat("occhio_kraken",(1,0.75,0.1),0.1,0,(1,0.6,0.05)); suck=c.mat("ventose",(0.85,0.6,0.55),0.4); hook=c.mat("uncini",(0.1,0.08,0.06),0.3); wood=c.mat("relitto",(0.25,0.17,0.1),0.85)
        c.sphere(V((0,-1.25,0.95)),0.45,sp[0],ey,(1,0.6,1))
        c.part(props._cone(V((0,-1.0,0.2)),V((0,-1.35,-0.15)),0.3,0.02,10),sp[0],hook)                     # becco
        for k in range(12):
            a=k/12*TAU; p0=V((math.cos(a)*1.0,math.sin(a)*1.0,0.25)); pts=[p0+V((math.cos(a)*0.85*i,math.sin(a)*0.85*i,-0.1*i+0.35*math.sin(i*0.9+k))) for i in range(7)]
            ch=c.chain(f"braccio{k:02d}",pts,sp[0],radii=[0.34,0.28,0.22,0.16,0.11,0.06])
            for i in range(1,6):
                q=pts[i]+V((0,0,-0.22+0.03*i)); c.sphere(q,0.06-0.008*i,ch[i-1],suck,(1,1,0.4))
                if i>=3: c.part(props._cone(q,q+V((0,0,-0.12)),0.02,0,5),ch[i-1],hook)
        for k in range(3):   # assi di relitti conficcati nel mantello
            a=1.5+k*1.6; p=V((math.cos(a)*0.8,math.sin(a)*0.8+0.5,1.8)); c.part(props._box(p,(0.15,1.2,0.06),rot=(0.4*k,0.6,a)),sp[min(1,len(sp)-1)],wood)
    return serpent("Kraken_Cento_Braccia",n=4,L=3.4,R=1.5,head_r=1.7,skin=(0.45,0.12,0.16),eye_col=(1,0.75,0.1),rows_teeth=2,rear=0.0,extra=extra,scales=False)

ALL7=[Bukavac,Coro_degli_Annegati,Kraken_Cento_Braccia]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALL7 if names==["all"] else [f for f in ALL7 if f.__name__ in names]):
        try:
            c=f(); c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()
