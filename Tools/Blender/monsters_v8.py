"""MOSTRI v8 — rifacimento dei tre più 'blob': Fuoco Freddo, Coro di Bocche, Feto di Pietra."""
import sys; sys.path.insert(0,'./bl')
from monsters_v4 import *
import props
from brace import flame
from mathutils import noise

def Fuoco_Freddo():
    """Caldera: un fuoco che brucia di gelo. Corpo di lingue di fiamma azzurra attorno a un teschio di ghiaccio, braccia di fiamma."""
    c=Creature("Fuoco_Freddo",size=1.0)
    sp=c.chain("fiamma",[V((0,0,0.1)),V((0,0,0.8)),V((0,0,1.5)),V((0,0,2.2))],"root",radii=[0.12,0.1,0.06])
    hn=c.bone("testa",V((0,-0.05,1.45)),V((0,-0.1,1.75)),sp[1],tag="head")
    fl=c.mat("fiamma_fredda",(0.45,0.85,1.0),0.3,0,(0.35,0.85,1.0)); core=c.mat("nucleo",(0.85,0.97,1.0),0.2,0,(0.8,0.95,1.0)); ice=c.mat("teschio_ghiaccio",(0.75,0.9,1.0),0.05,0,(0.1,0.25,0.4))
    rng=random.Random(4)
    for k in range(22):   # lingue di fuoco che salgono dal basso
        a=k/22*TAU; r=rng.uniform(0.15,0.45); p=V((math.cos(a)*r,math.sin(a)*r,rng.uniform(0.0,0.6)))
        f=flame(p,rng.uniform(0.9,1.9),rng.uniform(0.09,0.18),rng.random()*6); setmat(f,fl if k%4 else core); c.part(f,sp[min(2,int(p.z/0.6))])
    sk=Body("teschio",res=0.008,thr=0.5); h0=V((0,-0.12,1.58)); sk.ball(h0,0.12,(0.9,1.05,1.0)); sk.ball(h0+V((0,-0.07,-0.09)),0.07,(1.1,0.9,0.7))
    for sx in(1,-1): sk.ball(h0+V((sx*0.045,-0.1,0.01)),0.035,neg=True)
    s=sk.bake(voxel=0.008,ratio=0.5); setmat(s,ice); c.part(s,hn)
    for sx in(1,-1): c.eye(h0+V((sx*0.045,-0.095,0.01)),0.018,hn,(0.6,0.95,1.0))
    arms=[]
    for sx,sd in((1,"L"),(-1,"R")):
        a=c.chain(f"braccio{sd}",[V((sx*0.18,0,1.3)),V((sx*0.55,-0.1,1.1)),V((sx*0.8,-0.35,0.95))],sp[1],radii=[0.06,0.04],body=False)
        for i in range(5):
            t=i/4; p=V((sx*0.18,0,1.3)).lerp(V((sx*0.8,-0.35,0.95)),t); f=flame(p,0.35+0.2*rng.random(),0.07*(1-0.5*t),rng.random()*6); setmat(f,fl); c.part(f,a[min(1,int(t*2))])
        arms.append(a)
    c.blob((0,0,0.9),0.18,(1,1,2.5))
    c.build(skin=(0.45,0.85,1.0),disp=0.0)
    def idle(t): P={s:[(Z,0.15*S(TAU*t*2+i)),(X,0.06*S(TAU*t*3+i))] for i,s in enumerate(sp)}; P[hn]=[(Z,0.2*S(TAU*t))]; [P.__setitem__(a[0],[(Y,0.2*S(TAU*t+i))]) for i,a in enumerate(arms)]; return P,{"root":(0,0,0.05*S(TAU*t*2))}
    for n in("Idle","Walk","Run","Eat"): c.action(n,30,idle)
    c.action("Attack",24,lambda t: ({arms[0][0]:[(X,-1.4*S(t*math.pi))],sp[1]:[(X,0.3*S(t*math.pi))]},{"root":(0,-0.4*S(t*math.pi),0)}),loop=False)
    c.action("Attack2",30,lambda t: ({s:[(Z,0.9*S(t*math.pi))] for s in sp}|{a[0]:[(Y,(1.2 if i else -1.2)*S(t*math.pi))] for i,a in enumerate(arms)},{}),loop=False)
    c.action("Hurt",10,lambda t: ({sp[1]:[(X,0.3*S(t*math.pi))]},{}),loop=False)
    c.action("Death",30,lambda t: ({s:[(X,0.4*min(1,t))] for s in sp},{"root":(0,0,-2.0*min(1,t))}),loop=False)
    return c

def Coro_di_Bocche():
    """Ventre: una colonna di carne coperta di bocche umane che cantano tutte la stessa nota. Labbra vere, denti, lingue."""
    c=Creature("Coro_di_Bocche",size=1.5)
    sp=c.chain("massa",[V((0,0,0)),V((0,0,0.9)),V((0,0,1.8)),V((0,0,2.6))],"root",radii=[0.75,0.62,0.45])
    lip=c.mat("labbra",(0.55,0.22,0.24),0.35); th=c.mat("denti",(0.9,0.86,0.74),0.3); tg=c.mat("lingua",(0.7,0.3,0.32),0.3); dark=c.mat("gola",(0.05,0.0,0.01),0.6)
    rng=random.Random(9); jaws=[]
    for k in range(12):
        a=rng.uniform(0,TAU); z=rng.uniform(0.3,2.2); rad=[0.75,0.62,0.45,0.45]; seg=min(2,int(z/0.9)); fz=(z-seg*0.9)/0.9; rr=(rad[seg]*(1-fz)+rad[seg+1]*fz)*0.78
        n=V((math.cos(a),math.sin(a),0)); p=V((n.x*rr,n.y*rr,z)); b=sp[min(2,int(z/0.9))]
        j=c.bone(f"bocca{k}",p+V((0,0,0.03)),p+n*0.2,b,tag="jaw"); jaws.append(j)
        m=prim("torus",major_radius=0.11,minor_radius=0.035,location=p+n*0.04); m.scale=(1,1,0.6); m.rotation_euler=n.to_track_quat('Z','Y').to_euler(); applyall(m); c.part(m,b,lip)
        hole=prim("uv_sphere",radius=0.08,location=p+n*0.02,segments=12,ring_count=6); hole.scale=(1,1,0.5); hole.rotation_euler=n.to_track_quat('Z','Y').to_euler(); applyall(hole); c.part(hole,b,dark)
        side=n.cross(V((0,0,1))).normalized()
        for t_ in range(5):
            q=p+n*0.06+side*((t_-2)*0.035); c.part(props._cone(q+V((0,0,0.045)),q+V((0,0,0.0)),0.012,0.002,5),b,th); c.part(props._cone(q-V((0,0,0.045)),q-V((0,0,0.005)),0.012,0.002,5),j,th)
        if k%3==0: tgo=prim("uv_sphere",radius=0.06,location=p+n*0.1-V((0,0,0.03)),segments=10,ring_count=6); tgo.scale=(0.8,0.8,0.35); c.part(tgo,j,tg)
    for k in range(10):   # tendini e vene
        a=rng.uniform(0,TAU); c.chain(f"vena{k}",[V((math.cos(a)*0.55,math.sin(a)*0.55,0.1)),V((math.cos(a+0.3)*0.5,math.sin(a+0.3)*0.5,1.2)),V((math.cos(a+0.5)*0.35,math.sin(a+0.5)*0.35,2.3))],sp[0],radii=[0.05,0.04,0.025])
    c.build(skin=(0.55,0.33,0.32),disp=0.02,noise='VORONOI')
    def idle(t): return {j:[(X,0.35*max(0,S(TAU*t*2+i*0.8)))] for i,j in enumerate(jaws)} | {s:[(Z,0.05*S(TAU*t+i))] for i,s in enumerate(sp)},{}
    for n in("Idle","Walk","Run","Eat"): c.action(n,60,idle)
    c.action("Attack",30,lambda t: ({j:[(X,0.9*S(t*math.pi))] for j in jaws},{}),loop=False)
    c.action("Attack2",30,lambda t: ({s:[(X,0.4*S(t*math.pi))] for s in sp}|{j:[(X,0.6*S(t*math.pi))] for j in jaws},{}),loop=False)
    c.action("Hurt",12,lambda t: ({s:[(Z,0.2*S(t*math.pi))] for s in sp},{}),loop=False)
    c.action("Death",40,lambda t: ({s:[(X,0.5*min(1,t))] for s in sp},{"root":(0,0,-1*min(1,t))}),loop=False)
    return c

def Feto_di_Pietra():
    """Ventre, re del clan: un feto gigantesco di pietra, rannicchiato, col cordone che lo lega ancora alla parete. Si muove a strappi."""
    c=Creature("Feto_di_Pietra",size=1.8)
    st=c.mat("pietra_viva",(0.45,0.42,0.4),0.75); vein=c.mat("vene_rosse",(0.5,0.05,0.07),0.4,0,(0.6,0.03,0.05)); cord=c.mat("cordone",(0.55,0.3,0.32),0.4)
    sp=c.chain("schiena",[V((0,0.25,0.7)),V((0,0.35,1.4)),V((0,0.15,2.0))],"root",radii=[0.75,0.7,0.6])
    hn=c.bone("testa",V((0,0.15,2.0)),V((0,-0.4,2.55)),sp[-1],tag="head")
    c.blob(V((0,-0.3,2.3)),0.62,(1.0,1.1,1.0)); c.blob(V((0,-0.68,2.2)),0.22,(1.1,0.7,0.8))      # cranio enorme e fronte
    for sx in(1,-1): c.blob(V((sx*0.22,-0.82,2.32)),0.1,neg=True)                                 # orbite chiuse
    c.blob(V((0,-0.1,1.1)),0.7,(1,1.15,1.1))
    limbs=[]
    for sx,sd in((1,"L"),(-1,"R")):
        limbs.append(c.chain(f"braccio{sd}",[V((sx*0.45,-0.3,1.7)),V((sx*0.55,-0.75,1.35)),V((sx*0.25,-0.85,1.75)),V((sx*0.12,-0.85,1.95))],sp[1],radii=[0.22,0.18,0.12]))
        limbs.append(c.chain(f"gamba{sd}",[V((sx*0.4,0.1,0.65)),V((sx*0.55,-0.6,0.75)),V((sx*0.35,-0.45,0.15)),V((sx*0.3,-0.75,0.08))],sp[0],radii=[0.3,0.22,0.15]))
    pts=[V((0,-0.5,1.0))]+[V((0.3*math.sin(i*0.8),-0.5+0.55*i,1.0-0.15*i+0.2*math.sin(i))) for i in range(1,7)]
    cd=c.chain("cordone",pts,sp[0],radii=[0.14,0.12,0.11,0.1,0.1,0.1],body=False)
    for i in range(len(pts)-1): c.part(props._cyl(pts[i],pts[i+1],0.11,10),cd[i],cord)
    c.build(skin=(0.45,0.42,0.4),disp=0.03,noise='VORONOI')
    from env_kit2 import _emissive_cracks
    me=c.mesh; me.data.materials.append(vein); idx=len(me.data.materials)-1
    for p in me.data.polygons:
        if p.material_index==0 and abs(noise.noise(p.center*3.5))<0.05: p.material_index=idx
    def idle(t): return {sp[0]:[(X,0.03*S(TAU*t))],hn:[(Z,0.08*S(TAU*t*0.5))],cd[0]:[(Z,0.1*S(TAU*t))]},{}
    for n in("Idle","Eat"): c.action(n,60,idle)
    def crawl(t,a=1.0):   # si trascina a strappi
        k=max(0,S(TAU*t)); P={sp[0]:[(X,0.15*a*k)],sp[1]:[(X,-0.1*a*k)]}
        for i,l in enumerate(limbs): P[l[0]]=[(X,0.5*a*S(TAU*t+i*1.6))]
        return P,{"root":(0,0,0.05*a*k)}
    c.action("Walk",50,crawl); c.action("Run",30,lambda t: crawl(t,1.5))
    c.action("Attack",30,lambda t: ({sp[1]:[(X,0.5*S(t*math.pi))],limbs[0][0]:[(X,-1.0*S(t*math.pi))]},{"root":(0,-0.5*S(t*math.pi),0)}),loop=False)
    c.action("Attack2",40,lambda t: ({hn:[(X,0.6*S(t*math.pi))],sp[-1]:[(X,-0.4*S(t*math.pi))]},{}),loop=False)
    c.action("Hurt",12,lambda t: ({sp[1]:[(X,-0.3*S(t*math.pi))]},{}),loop=False)
    c.action("Death",50,lambda t: ({"root":[(Y,1.4*min(1,t))]},{}),loop=False)
    return c

ALL8=[Fuoco_Freddo,Coro_di_Bocche,Feto_di_Pietra]
if __name__=="__main__":
    for f in ([g for g in ALL8 if g.__name__ in sys.argv[1:]] or ALL8):
        try: c=f(); c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e); traceback.print_exc()
