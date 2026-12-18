import sys; sys.path.insert(0,'./bl')
from creature import *
# =====================================================================  QUADRUPEDE
def quadruped(name, L=1.6, R=0.4, H=0.9, head_len=1.3, neck_up=0.5, neck_len=1.0, tail=1.0, tail_r=0.1, bulk=1.0, leg_r=0.32,
              heads=1, horns=0, horn_len=1.0, spikes=0, mane=False, jaw=True, ears=True, skin=(0.35,0.3,0.25), disp=0.012, noise='CLOUDS',
              eye_col=(1,0.5,0.1), legs6=False, hump=0.0, belly=0.0, snout=1.0, tusks=False, size=None, extra=None, head_fn=None, fur=0.0, fur_col=None, fur_len=1.0, ruff=0.0, equine=False, hair_col=None):
    c=Creature(name,size=size or max(R*2.2,0.3)); s=c.size
    hip=V((0,L*0.45,H)); mid=V((0,0,H+R*0.08+hump*R)); chest=V((0,-L*0.45,H+R*0.12))
    sp=c.chain("spine",[hip,(hip+mid)/2,mid,(mid+chest)/2,chest],"root",radii=[R*0.78*bulk,R*0.82*bulk,R*0.9*bulk,R*0.95*bulk])
    c.blob(chest+V((0,-R*0.1,-R*0.2)),R*1.05*bulk,(0.95,1.15,1.2)); c.blob(chest+V((0,-R*0.3,R*0.15)),R*0.8*bulk,(1.1,1,0.9)); c.blob(hip+V((0,0,-R*0.05)),R*0.9*bulk,(1.05,1.1,1.0))
    if belly: c.blob(mid+V((0,0,-R*0.35)),R*0.8*(1+belly),(1,1.4,0.9))
    if hump: c.blob(mid+V((0,0,R*0.5)),R*0.7*hump,(1,1.5,0.8))
    heads_b=[]
    for hi in range(heads):
        off=(hi-(heads-1)/2)*R*1.2
        nb=chest+V((off*0.4,-R*0.4,R*0.25)); nt=nb+V((off*0.6,-R*0.9*neck_len,neck_up*R*1.8*neck_len))
        nk=c.chain(f"neck{hi}",[nb,nb.lerp(nt,0.5),nt],sp[-1],radii=[R*0.82,R*0.66,R*0.5] if equine else [R*0.6,R*0.5,R*0.42])
        if equine: c.blob(nb.lerp(nt,0.35)+V((0,R*0.1,0)),R*0.62,(0.8,1.3,1.1))   # collo muscoloso del cavallo
        hd=nt+V((0,-R*0.95*head_len,R*0.02))
        hn=c.bone(f"head{hi}",nt,hd,nk[-1],tag="head"); heads_b.append(hn)
        hc=nt+V((0,-R*0.18,R*0.08))                                    # cranio
        c.blob(hc,R*0.62,(0.95,1.05,0.9)); c.blob(hc+V((0,R*0.12,-R*0.1)),R*0.5,(1.1,1,1))
        tip=hd+V((0,-R*0.05,-R*0.02))
        c.tube(hc+V((0,-R*0.15,-R*0.02)),tip,R*0.36*snout,R*0.2*snout)  # muso rastremato
        for sx in(-1,1):
            c.blob(hc+V((sx*R*0.22,-R*0.25,R*0.18)),R*0.2,(1,1.3,0.7))   # arcata sopracciliare
            c.blob(hc+V((sx*R*0.28,-R*0.05,-R*0.12)),R*0.26)              # guance/masseteri
        c.blob(tip+V((0,0,R*0.05)),R*0.16*snout,(1.1,1,0.8))             # tartufo
        if jaw:
            jb=hc+V((0,R*0.05,-R*0.22)); jt=hd+V((0,R*0.02,-R*0.22))
            jn=c.bone(f"jaw{hi}",jb,jt,hn,tag="jaw"); c.tube(jb,jt,R*0.24*snout,R*0.13*snout)
            for k in range(5):
                t=0.4+k*0.12
                for sx in(-1,1):
                    p=jb.lerp(jt,t)+V((sx*R*0.12*snout*(1.1-t*0.5),0,R*0.06)); c.tooth(p,p+V((0,0,R*0.12)),R*0.03,jn)
                    p2=hc.lerp(tip,t)+V((sx*R*0.14*snout*(1.1-t*0.5),0,-R*0.2)); c.tooth(p2,p2+V((0,0,-R*0.12)),R*0.032,hn)
        for sx in(-1,1):
            c.eye(hc+V((sx*R*0.27,-R*0.3,R*0.1)),R*0.075,hn,eye_col)
            if ears:
                e=prim("cone",radius1=R*0.2,depth=R*0.55,vertices=4,location=hc+V((sx*R*0.3,R*0.15,R*0.5)))
                e.scale=(1,0.35,1); e.rotation_euler=(0.35,sx*0.45,sx*0.4); c.part(e,hn,c.mats.get("skin") or c.mat("skin",skin,0.7))
        for k in range(horns):
            sx=-1 if k%2==0 else 1; tier=k//2
            b=nt+V((sx*R*0.22,R*0.05-tier*R*0.2,R*0.35)); c.horn(b,b+V((sx*R*0.6*horn_len,R*0.7*horn_len,R*0.9*horn_len)),R*0.11,hn,curve=R*0.3)
        if tusks:
            for sx in(-1,1): p=hd+V((sx*R*0.18,R*0.2,-R*0.1)); c.horn(p,p+V((sx*R*0.25,-R*0.25,R*0.45)),R*0.06,hn,curve=R*0.1,m=c.mats.get("tooth") or c.mat("tooth",(0.9,0.86,0.75),0.3))
        if mane:
            for k in range(6): p=nb.lerp(nt,k/5)+V((0,R*0.3,R*0.35)); c.blob(p,R*0.32,(0.8,1.2,1.0))
    # zampe
    rows=[("F",chest.y+R*0.15),("B",hip.y-R*0.1)]+([("M",0.0)] if legs6 else [])
    legs=[]
    for tag,y in rows:
        for sx,sd in((1,"L"),(-1,"R")):
            top=V((sx*R*0.55,y,H-R*0.1)); knee=V((sx*R*0.6,y+(-R*0.25 if tag=="B" else R*0.1),H*0.5)); ank=V((sx*R*0.58,y+(R*0.15 if tag=="B" else 0),H*0.12)); toe=V((sx*R*0.6,y-R*0.45,0.02))
            lg=c.chain(f"leg{tag}{sd}",[top,knee,ank,toe],sp[0] if tag=="B" else sp[-1],radii=[R*leg_r*1.3,R*leg_r*0.75,R*leg_r*0.55,R*leg_r*0.6])
            c.blob(top.lerp(knee,0.25)+V((0,(R*0.1 if tag=='B' else 0),0)),R*leg_r*1.9,(0.8,1.1,1.5))
            c.blob(toe+V((0,R*0.1,0.02)),R*leg_r*0.7,(1,1.4,0.6))
            for k in(-1,0,1): p=toe+V((k*R*0.08,-R*0.02,0)); c.claw(p,p+V((k*R*0.03,-R*0.18,-0.01)),R*0.04,lg[-1])
            legs.append((lg,tag,sx))
    # coda
    tb=[]
    if tail>0:
        pts=[hip+V((0,R*0.6,0))]
        for i in range(1,6): pts.append(pts[0]+V((0,L*0.25*tail*i,-R*0.6*(i/5)**1.5+R*0.3*S(i))))
        tb=c.chain("tail",pts,sp[0],radii=[tail_r*s*1.6*(1-i/6) for i in range(6)])
    for k in range(spikes):
        p=hip.lerp(chest,k/max(1,spikes-1)) if spikes>1 else mid
        c.horn(p+V((0,0,R*0.7)),p+V((0,R*0.2,R*1.3)),R*0.12,sp[min(len(sp)-1,int(k/max(1,spikes)*len(sp)))])
    # spalle e cosce muscolose (silhouette meno 'peluche')
    for sx in(-1,1):
        c.blob(chest+V((sx*R*0.45,R*0.05,-R*0.05)),R*0.42*bulk,(0.7,1.2,1.3)); c.blob(hip+V((sx*R*0.42,-R*0.05,-R*0.1)),R*0.48*bulk,(0.75,1.3,1.25))
    if fur>0: _fur(c,sp,heads_b,tb,R,fur,fur_col or tuple(x*0.8 for x in skin),fur_len,ruff,skin)
    if equine: _mane(c,heads_b,tb,R,hair_col or tuple(x*0.35 for x in skin))
    if extra: extra(c,dict(sp=sp,tail=tb,heads=heads_b,hip=hip,chest=chest,mid=mid,R=R,H=H,L=L))
    c.build(skin=skin,disp=disp,noise=noise)
    anim_quadruped(c,legs,sp,tb,heads_b,[f"neck{i}_01" for i in range(heads)])
    return c
def _fur(c,sp,heads,tb,R,dens,col,flen,ruff,skin):
    """ciuffi di pelo: coni sottili piegati all'indietro sulla schiena, sui fianchi, collare sul collo, coda folta"""
    m=c.mats.get("pelo") or c.mat("pelo",col,0.85); rng=random.Random(len(c.name)*7)
    def tufts(bname,n,rad,arc,lenf,back=1.0):
        h,t,_=c.bones[bname]; ax=(t-h); L=ax.length; axn=ax.normalized() if L>1e-6 else V((0,1,0))
        side=axn.cross(V((0,0,1))); side=side.normalized() if side.length>1e-4 else V((1,0,0)); up=side.cross(axn).normalized()
        if up.z<0: up=-up
        for _ in range(n):
            u=rng.random(); a=rng.uniform(-arc,arc); d=(up*math.cos(a)+side*math.sin(a)).normalized()
            p=h.lerp(t,u)+d*rad*rng.uniform(0.82,0.95)
            tip=p+d*R*0.07*lenf*rng.uniform(0.6,1.4)+V((0,R*0.3*lenf*back*rng.uniform(0.7,1.3),0))+V((0,0,-R*0.05*lenf))
            o=props_cone(p,tip,R*0.05*rng.uniform(0.7,1.3)); setmat(o,m); c.part(o,bname)
    n=int(45*dens)
    for i,b in enumerate(sp): tufts(b,n,R*(0.85+0.1*i/len(sp)),1.9,flen)
    for hi in range(len(heads)):
        for b in [f"neck{hi}_01",f"neck{hi}_02"]:
            if b in c.bones: tufts(b,int(n*(1+2*ruff)),R*0.55*(1+0.4*ruff),2.6 if ruff else 1.6,flen*(1+0.8*ruff))
    for b in tb: tufts(b,int(n*0.6),R*0.18,3.1,flen*0.8,0.6)
def _mane(c,heads,tb,R,col):
    """criniera che ricade di lato lungo il collo + coda di crini"""
    m=c.mats.get("crini") or c.mat("crini",col,0.6); rng=random.Random(3)
    for hi in range(len(heads)):
        for b in [f"neck{hi}_01",f"neck{hi}_02"]:
            if b not in c.bones: continue
            h,t,_=c.bones[b]
            for k in range(26):
                u=rng.random(); p=h.lerp(t,u)+V((0,R*0.45,R*0.7)); sd=rng.choice((-1,1))
                tip=p+V((sd*R*0.45,R*0.25,-R*0.7*rng.uniform(0.7,1.3))); o=props_cone(p,tip,R*0.09); setmat(o,m); c.part(o,b)
    for i,b in enumerate(tb[:3]):
        h,t,_=c.bones[b]
        for k in range(14):
            p=h.lerp(t,rng.random()); tip=p+V((rng.uniform(-0.1,0.1)*R,R*rng.uniform(0.2,0.5),-R*rng.uniform(0.8,1.6))); o=props_cone(p,tip,R*0.06); setmat(o,m); c.part(o,b)
def props_cone(a,b,r):
    import props; return props._cone(a,b,r,0,5)
def anim_quadruped(c,legs,sp,tb,heads,necks):
    jaws=c.tags.get("jaw",[])
    def gait(t,amp,phase_map,bob):
        P={}; L={}
        for lg,tag,sx in legs:
            ph=phase_map[(tag,sx)]; a=TAU*(t+ph)
            P[lg[0]]=[(X,amp*S(a))]; P[lg[1]]=[(X,-amp*0.8*max(0,C(a)))] ; P[lg[2]]=[(X,amp*0.7*max(0,-S(a)))]
        for i,b in enumerate(sp): P[b]=[(Z,0.05*amp*S(TAU*t*2+i)),(X,0.03*amp*S(TAU*t*2))]
        for i,b in enumerate(tb): P[b]=[(Z,0.25*S(TAU*t-i*0.6)),(X,-0.05)]
        for h in heads: P[h]=[(X,0.08*amp*S(TAU*t*2+1))]
        L["root"]=(0,0,-bob*abs(S(TAU*t)))
        return P,L
    trot={("F",1):0,("B",-1):0,("F",-1):0.5,("B",1):0.5,("M",1):0.25,("M",-1):0.75}
    gallop={("F",1):0,("F",-1):0.1,("B",1):0.5,("B",-1):0.6,("M",1):0.3,("M",-1):0.4}
    c.action("Walk",30,lambda t: gait(t,0.35,trot,0.02*c.size))
    c.action("Run",18,lambda t: gait(t,0.7,gallop,0.06*c.size))
    def idle(t):
        P={}
        for i,b in enumerate(sp): P[b]=[(X,0.015*S(TAU*t))]
        for h in heads: P[h]=[(Z,0.15*S(TAU*t*0.5)),(X,0.05*S(TAU*t))]
        for i,b in enumerate(tb): P[b]=[(Z,0.15*S(TAU*t-i*0.5))]
        for j in jaws: P[j]=[(X,0.04+0.04*S(TAU*t))]
        return P,{}
    c.action("Idle",60,idle)
    def attack(t):  # carica e morso
        k=S(min(1,t/0.35)*math.pi/2) if t<0.35 else max(0,1-(t-0.35)/0.65)
        lunge=max(0,S((t-0.3)/0.4*math.pi)) if 0.3<t<0.7 else 0
        P={}
        for i,b in enumerate(sp): P[b]=[(X,-0.15*k+0.1*lunge)]
        for h in heads: P[h]=[(X,0.4*lunge-0.2*k)]
        for n in necks: P[n]=[(X,-0.3*k+0.5*lunge)]
        for j in jaws: P[j]=[(X,-0.7*(k if t<0.45 else lunge*0.2))]
        for lg,tag,sx in legs: P[lg[0]]=[(X,(0.3 if tag=="B" else -0.3)*k-0.3*lunge*(1 if tag=="F" else -0.5))]
        return P,{"root":(0,-0.4*c.size*lunge,0.05*c.size*lunge)}
    c.action("Attack",30,attack,loop=False)
    def attack2(t):  # zampata/carica a testa bassa
        k=S(t*math.pi)
        P={h:[(X,0.5*k)] for h in heads}
        for n in necks: P[n]=[(X,0.4*k)]
        for lg,tag,sx in legs:
            if tag=="F" and sx>0: P[lg[0]]=[(X,-1.0*k)]; P[lg[1]]=[(X,0.8*k)]
        return P,{"root":(0,-0.6*c.size*k,0)}
    c.action("Attack2",24,attack2,loop=False)
    def hurt(t):
        k=S(t*math.pi); P={b:[(X,0.12*k),(Z,0.1*k)] for b in sp}
        for h in heads: P[h]=[(X,-0.4*k),(Z,0.3*k)]
        for j in jaws: P[j]=[(X,-0.5*k)]
        return P,{"root":(0,0.15*c.size*k,0)}
    c.action("Hurt",12,hurt,loop=False)
    def death(t):
        k=min(1,t/0.6); k=k*k*(3-2*k)
        P={"root":[(Y,1.5*k)]}
        for lg,tag,sx in legs: P[lg[0]]=[(X,0.4*k*(1 if tag=="F" else -1))]; P[lg[1]]=[(X,-0.6*k)]
        for h in heads: P[h]=[(X,0.3*k)]
        for j in jaws: P[j]=[(X,-0.4*k)]
        for i,b in enumerate(tb): P[b]=[(Z,0.1*k)]
        return P,{"root":(0,0,0)}
    c.action("Death",45,death,loop=False)
    def eat(t):
        P={}
        for n in necks: P[n]=[(X,0.7)]
        for h in heads: P[h]=[(X,0.5+0.15*S(TAU*t*3))]
        for j in jaws: P[j]=[(X,-0.3-0.3*S(TAU*t*3))]
        for lg,tag,sx in legs:
            if tag=="F": P[lg[0]]=[(X,-0.25)]; P[lg[1]]=[(X,0.4)]
        return P,{"root":(0,0,-0.08*c.size)}
    c.action("Eat",40,eat)
# =====================================================================  BIPEDE MOSTRUOSO
def biped(name, h=1.8, bulk=1.0, arm_len=1.0, arms=1, hunch=0.0, legs=True, horns=0, horn_len=1.0, claws=True, belly=0.0,
          head_s=1.0, skin=(0.5,0.42,0.36), disp=0.012, noise='CLOUDS', eye_col=(1,0.4,0.1), thin=1.0, tail=0.0, ears=0, jaw=True,
          tusks=False, digitigrade=False, size=None, wings=0.0, hood=False, skeleton=False):
    c=Creature(name,size=size or h/1.8); s=c.size; u=h/1.8
    W=bulk*thin
    hipz=0.95*u if legs else 0.5*u
    pel=V((0,0,hipz)); ch=V((0,-0.12*u*hunch,1.32*u-0.12*u*hunch)); nk=V((0,-0.22*u*hunch,1.5*u-0.15*u*hunch))
    sp=c.chain("spine",[pel,pel.lerp(ch,0.33),pel.lerp(ch,0.66),ch],"root",radii=[0.15*u*W*(1+belly*0.5),0.14*u*W*(1+belly),0.16*u*W])
    c.blob(ch+V((0,0,-0.02*u)),0.2*u*W,(1.25,0.85,0.95)); c.blob(pel+V((0,0.02*u,0)),0.18*u*W,(1.2,0.9,0.85))
    if belly: c.blob(pel.lerp(ch,0.45)+V((0,-0.08*u,0)),0.2*u*(1+belly),(1.1,1.1,1.0))
    if skeleton:
        for k in range(5): c.blob(pel.lerp(ch,0.3+k*0.14)+V((0,-0.07*u,0)),0.06*u,(2.2,0.6,0.35))
    hd=nk+V((0,-0.08*u*hunch,0.24*u*head_s))
    nb=c.chain("neck",[ch+V((0,0,0.1*u)),nk],sp[-1],radii=[0.07*u*W+0.02*u,0.06*u*W+0.02*u])
    hn=c.bone("head",nk,hd,nb[-1],tag="head")
    hc=nk+V((0,-0.03*u,0.12*u*head_s))
    c.blob(hc,0.13*u*head_s,(0.85,1.0,1.05)); c.blob(hc+V((0,-0.07*u,-0.06*u)),0.085*u*head_s,(1.0,1.0,0.9))
    for sx in(-1,1):
        c.blob(hc+V((sx*0.045*u,-0.085*u,0.02*u)),0.03*u*head_s,neg=True)
        c.eye(hc+V((sx*0.042*u,-0.088*u,0.02*u)),0.02*u*head_s,hn,eye_col)
        c.blob(hc+V((sx*0.05*u,-0.07*u,0.055*u)),0.04*u*head_s,(1.2,0.8,0.6))   # arcata
        c.blob(hc+V((sx*0.06*u,-0.06*u,-0.03*u)),0.04*u*head_s)                   # zigomi
        if ears: e=prim("cone",radius1=0.035*u,depth=0.14*u*ears,vertices=5,location=hc+V((sx*0.11*u,0.01*u,0.04*u))); e.scale=(0.4,1,1); e.rotation_euler=(0.2,sx*1.2,0); c.part(e,hn,c.mats.get("skin") or c.mat("skin",skin,0.7))
    if jaw:
        jb=hc+V((0,-0.02*u,-0.06*u)); jt=hc+V((0,-0.11*u,-0.1*u)); jn=c.bone("jaw",jb,jt,hn,tag="jaw"); c.tube(jb,jt,0.05*u*head_s,0.035*u*head_s)
        for k in range(4):
            for sx in(-1,1): p=jb.lerp(jt,0.5+k*0.15)+V((sx*0.025*u*(1-k*0.15),0,0.015*u)); c.tooth(p,p+V((0,0,0.03*u)),0.008*u,jn)
    if tusks:
        for sx in(-1,1): p=hc+V((sx*0.04*u,-0.1*u,-0.08*u)); c.horn(p,p+V((sx*0.03*u,-0.03*u,0.09*u)),0.014*u,hn,m=c.mats.get("tooth") or c.mat("tooth",(0.9,0.86,0.75),0.3))
    for k in range(horns):
        sx=-1 if k%2==0 else 1; b=hc+V((sx*0.06*u,0.0,0.1*u)); c.horn(b,b+V((sx*0.18*u*horn_len,0.12*u*horn_len,0.2*u*horn_len)),0.035*u,hn,curve=0.06*u)
    if hood:
        hm=c.mats.get("cloth") or c.mat("cloth",(0.18,0.16,0.14),0.95)
        hh=prim("uv_sphere",radius=0.16*u*head_s,location=hc+V((0,0.02*u,0.02*u)),segments=20,ring_count=10); hh.scale=(1,1.1,1.15)
        applyall(hh); bm=bmesh.new(); bm.from_mesh(hh.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().y< -0.04*u and f.calc_center_median().z<0.08*u],context='FACES'); bm.to_mesh(hh.data); bm.free()
        so=hh.modifiers.new("s",'SOLIDIFY'); so.thickness=0.012*u; c.part(hh,hn,hm)
    armb=[]
    for ai in range(arms):
        dz=-ai*0.16*u
        for sx,sd in((1,"L"),(-1,"R")):
            sh=ch+V((sx*0.2*u*W,0,0.1*u+dz)); el=sh+V((sx*0.12*u,0.02*u,-0.28*u*arm_len)); wr=el+V((sx*0.04*u,-0.08*u,-0.26*u*arm_len)); hdp=wr+V((sx*0.01*u,-0.04*u,-0.1*u*arm_len))
            cl=c.bone(f"clav{ai}{sd}",ch+V((sx*0.04*u,0,0.08*u+dz)),sh,sp[-1])
            ab=c.chain(f"arm{ai}{sd}",[sh,el,wr,hdp],cl,radii=[0.06*u*W,0.048*u*W,0.04*u*W,0.035*u*W])
            c.blob(sh,0.085*u*W,(1.1,1,1)); c.blob(sh.lerp(el,0.45),0.07*u*W,(1,1,1.6)); c.blob(el.lerp(wr,0.3),0.06*u*W,(1,1,1.5))
            if claws:
                for k in(-1,0,1): p=hdp+V((0,k*0.02*u,-0.02*u)); c.claw(p,p+V((sx*0.01*u,-0.03*u,-0.09*u*arm_len)),0.01*u,ab[-1])
            else:
                for k in(-1,0,1,2): p=hdp+V((0,k*0.018*u,-0.01*u)); c.tube(p,p+V((0,-0.01*u,-0.07*u)),0.012*u,0.009*u)
            armb.append((ab,sx,ai))
    legb=[]
    if legs:
        for sx,sd in((1,"L"),(-1,"R")):
            hp=pel+V((sx*0.1*u*W,0,-0.04*u)); kn=V((sx*0.11*u*W,-0.03*u if not digitigrade else -0.12*u,0.5*u)); an=V((sx*0.11*u*W,0.03*u if not digitigrade else 0.1*u,0.08*u if not digitigrade else 0.2*u)); toe=V((sx*0.12*u*W,-0.14*u,0.02*u))
            lb=c.chain(f"leg{sd}",[hp,kn,an,toe],sp[0],radii=[0.085*u*W,0.06*u*W,0.045*u*W,0.04*u*W])
            c.blob(hp.lerp(kn,0.35),0.1*u*W,(1,1.05,1.6)); c.blob(kn.lerp(an,0.3)+V((0,0.03*u,0)),0.065*u*W,(1,1,1.5))
            if claws:
                for k in(-1,0,1): p=toe+V((k*0.025*u,0,0)); c.claw(p,p+V((0,-0.06*u,-0.01*u)),0.012*u,lb[-1])
            legb.append((lb,sx))
    else:  # spettro/strascico
        c.tube(pel,pel+V((0,0.15*u,-0.45*u)),0.17*u*W,0.04*u)
    tb=[]
    if tail>0:
        pts=[pel+V((0,0.12*u,0))]+[pel+V((0,0.12*u+0.25*u*tail*i,-0.1*u*i+0.05*u*S(i))) for i in range(1,5)]
        tb=c.chain("tail",pts,sp[0],radii=[0.06*u*(1-i/5)+0.01*u for i in range(5)])
    wb=[]
    if wings>0:
        wm=c.mats.get("wing") or c.mat("wing",(0.1,0.08,0.08),0.8)
        for sx,sd in((1,"L"),(-1,"R")):
            r0=ch+V((sx*0.1*u,0.1*u,0.08*u)); r1=r0+V((sx*0.5*u*wings,0.2*u,0.35*u*wings)); r2=r1+V((sx*0.6*u*wings,0.15*u,-0.2*u*wings))
            wbn=c.chain(f"wing{sd}",[r0,r1,r2],sp[-1],radii=[0.03*u,0.02*u])
            me=bpy.data.meshes.new("w"); pts=[r0,r1,r2,r2+V((0,0.2*u,-0.6*u*wings)),r1+V((0,0.25*u,-0.7*u*wings)),r0+V((0,0.15*u,-0.5*u))]
            me.from_pydata(pts,[],[[0,1,4,5],[1,2,3,4]]); ob=bpy.data.objects.new("w",me); bpy.context.collection.objects.link(ob)
            ss=ob.modifiers.new("ss",'SUBSURF'); ss.levels=2; so=ob.modifiers.new("so",'SOLIDIFY'); so.thickness=0.01*u
            c.part(ob,wbn[-1],wm); wb.append((wbn,sx))
    c.build(skin=skin,disp=disp,noise=noise)
    anim_biped(c,sp,nb,hn,armb,legb,tb,wb,legs)
    return c
def anim_biped(c,sp,nb,hn,armb,legb,tb,wb,legs):
    jaws=c.tags.get("jaw",[])
    def walk(t,amp,lean):
        P={}; L={}
        for lb,sx in legb:
            a=TAU*(t+(0 if sx>0 else 0.5)); P[lb[0]]=[(X,-amp*S(a))]; P[lb[1]]=[(X,amp*1.2*max(0,S(a+1.2)))]; P[lb[2]]=[(X,-amp*0.5*max(0,S(a)))]
        for ab,sx,ai in armb:
            a=TAU*(t+(0.5 if sx>0 else 0)); P[ab[0]]=[(X,-amp*0.8*S(a)),(Y,sx*0.15)]; P[ab[1]]=[(X,-0.3-0.2*amp*max(0,S(a)))]
        for i,b in enumerate(sp): P[b]=[(Z,0.08*amp*S(TAU*t)),(X,lean/len(sp))]
        P[hn]=[(Z,-0.06*amp*S(TAU*t))]
        for i,b in enumerate(tb): P[b]=[(Z,0.3*S(TAU*t-i*0.6))]
        for wn,sx in wb: P[wn[0]]=[(Y,sx*0.3)]
        L["root"]=(0,0,-0.04*c.size*amp*abs(C(TAU*t)))
        return P,L
    c.action("Walk",32,lambda t: walk(t,0.45,-0.05))
    c.action("Run",20,lambda t: walk(t,0.9,-0.25))
    def idle(t):
        P={b:[(X,0.02*S(TAU*t))] for b in sp}; P[hn]=[(Z,0.2*S(TAU*t*0.5)),(X,0.04*S(TAU*t))]
        for ab,sx,ai in armb: P[ab[0]]=[(Y,sx*(0.1+0.03*S(TAU*t)))]; P[ab[1]]=[(X,-0.25)]
        for j in jaws: P[j]=[(X,-0.05-0.05*S(TAU*t))]
        for wn,sx in wb: P[wn[0]]=[(Y,sx*0.15*S(TAU*t))]
        for i,b in enumerate(tb): P[b]=[(Z,0.2*S(TAU*t-i*0.5))]
        return P,{}
    c.action("Idle",60,idle)
    def attack(t):  # fendente dall'alto con il braccio destro (e tutti i destri)
        wind=S(min(1,t/0.4)*math.pi/2); hit=max(0,min(1,(t-0.4)/0.2)); rec=max(0,(t-0.7)/0.3)
        k=wind*(1-hit); P={}
        for ab,sx,ai in armb:
            if sx<0: P[ab[0]]=[(X,-2.2*k+1.0*hit*(1-rec)),(Y,-0.3*k)]; P[ab[1]]=[(X,-0.8*k)]
            else: P[ab[0]]=[(X,0.4*k-0.3*hit*(1-rec))]
        for b in sp: P[b]=[(Z,(0.25*k-0.35*hit*(1-rec))/len(sp)*2),(X,(0.25*hit*(1-rec))/len(sp))]
        for j in jaws: P[j]=[(X,-0.5*hit*(1-rec))]
        for lb,sx in legb: P[lb[0]]=[(X,(-0.4 if sx<0 else 0.2)*hit*(1-rec))]; P[lb[1]]=[(X,0.3*hit*(1-rec))]
        return P,{"root":(0,-0.3*c.size*hit*(1-rec),0)}
    c.action("Attack",30,attack,loop=False)
    def attack2(t):  # doppio artiglio / spinta
        k=S(t*math.pi); P={}
        for ab,sx,ai in armb: P[ab[0]]=[(X,-1.4*k),(Y,-sx*0.5*k)]; P[ab[1]]=[(X,-0.2*(1-k))]
        for b in sp: P[b]=[(X,0.15*k)]
        for j in jaws: P[j]=[(X,-0.6*k)]
        return P,{"root":(0,-0.4*c.size*k,0)}
    c.action("Attack2",24,attack2,loop=False)
    def hurt(t):
        k=S(t*math.pi); P={b:[(X,-0.15*k)] for b in sp}; P[hn]=[(X,-0.4*k),(Z,0.3*k)]
        for ab,sx,ai in armb: P[ab[0]]=[(Y,sx*0.6*k)]
        return P,{"root":(0,0.2*c.size*k,0)}
    c.action("Hurt",12,hurt,loop=False)
    def death(t):
        k=min(1,t/0.7); k=k*k*(3-2*k); P={"root":[(X,-1.45*k)]}
        for lb,sx in legb: P[lb[0]]=[(X,-0.6*k*(1-k)*2)]; P[lb[1]]=[(X,0.9*k*(1-k)*2)]
        for ab,sx,ai in armb: P[ab[0]]=[(Y,sx*1.0*k)]
        P[hn]=[(Z,0.5*k)]
        for j in jaws: P[j]=[(X,-0.4*k)]
        return P,{"root":(0,0,0)}
    c.action("Death",45,death,loop=False)
    def eat(t):  # chino a terra a divorare
        P={b:[(X,0.5/len(sp)*2)] for b in sp}; P[hn]=[(X,0.4+0.15*S(TAU*t*3))]
        for ab,sx,ai in armb: P[ab[0]]=[(X,-0.9+0.3*S(TAU*t*3+sx))]; P[ab[1]]=[(X,-0.6)]
        for lb,sx in legb: P[lb[0]]=[(X,-1.2)]; P[lb[1]]=[(X,2.0)]; P[lb[2]]=[(X,-0.8)]
        for j in jaws: P[j]=[(X,-0.3-0.3*S(TAU*t*3))]
        return P,{"root":(0,0,-0.45*c.size if legb else 0)}
    c.action("Eat",40,eat)

# =====================================================================  SERPENTE
def serpent(name, n=14, L=8.0, R=0.45, head_r=0.6, skin=(0.3,0.3,0.25), eye_col=(1,0.8,0.2), fins=0, whiskers=False, rows_teeth=1, frills=False,
            noise='VORONOI', disp=0.012, rear=0.35, extra=None, horns=0, scales=True):
    c=Creature(name,size=max(R*2.5,0.5)); s=c.size
    pts=[V((0,L*(i/n)-L*0.2, R*1.0+ (rear*L*0.25*max(0,(0.25-i/n)/0.25))))  for i in range(n+1)]
    pts=list(reversed(pts))   # dalla coda alla testa (testa verso -Y)
    for i,p in enumerate(pts): p.x=math.sin(i*0.7)*R*0.8
    radii=[R*(0.25+0.75*math.sin(min(1,(i+1)/n*1.4)*math.pi*0.5)) for i in range(n)]
    sp=c.chain("spine",pts,"root",radii=radii)
    nk=pts[-1]; hd=nk+V((0,-head_r*2.2,head_r*0.3))
    hn=c.bone("head",nk,hd,sp[-1],tag="head")
    c.blob(nk+V((0,-head_r*0.6,head_r*0.2)),head_r*1.0,(1.0,1.3,0.75)); c.tube(nk+V((0,-head_r*0.8,head_r*0.15)),hd,head_r*0.6,head_r*0.32)
    jb=nk+V((0,-head_r*0.4,-head_r*0.25)); jt=hd+V((0,head_r*0.15,-head_r*0.35)); jn=c.bone("jaw",jb,jt,hn,tag="jaw"); c.tube(jb,jt,head_r*0.45,head_r*0.25)
    for r in range(rows_teeth):
        for k in range(8):
            t=0.25+k*0.09
            for sx in(-1,1):
                p=jb.lerp(jt,t)+V((sx*head_r*(0.35-0.04*r)*(1.1-t*0.5),0,head_r*0.12)); c.tooth(p,p+V((0,0,head_r*(0.28-0.05*r))),head_r*0.05,jn)
                p2=nk.lerp(hd,t+0.05)+V((sx*head_r*(0.38-0.04*r)*(1.1-t*0.5),0,-head_r*0.12)); c.tooth(p2,p2+V((0,0,-head_r*(0.3-0.05*r))),head_r*0.05,hn)
    for sx in(-1,1):
        c.eye(nk.lerp(hd,0.3)+V((sx*head_r*0.55,0,head_r*0.45)),head_r*0.11,hn,eye_col)
        if whiskers:
            p=hd+V((sx*head_r*0.3,0,0)); c.horn(p,p+V((sx*head_r*2.5,head_r*1.5,-head_r*0.6)),head_r*0.04,hn,curve=head_r*0.4,seg=8,m=c.mats.get("whisker") or c.mat("whisker",(0.85,0.75,0.4),0.4))
    for k in range(horns):
        sx=-1 if k%2==0 else 1; b=nk+V((sx*head_r*0.5,head_r*0.2,head_r*0.6)); c.horn(b,b+V((sx*head_r*0.7,head_r*1.5,head_r*1.0)),head_r*0.15,hn,curve=head_r*0.4)
    fm=c.mats.get("fin") or c.mat("fin",(0.6,0.12,0.1),0.5)
    for i in range(1,n-1,max(1,n//max(1,fins))) if fins else []:
        p=pts[i]; r=radii[min(i,len(radii)-1)]
        f=prim("cone",radius1=r*0.9,depth=r*1.6,vertices=3,location=p+V((0,0,r*1.3))); f.scale=(0.15,1,1); f.rotation_euler=(0.4,0,0); c.part(f,sp[min(i,len(sp)-1)],fm)
    # SQUAME: scuti dorsali sovrapposti, placche ventrali chiare, arcate sopracciliari e narici (meno "verme", più drago)
    if not scales: pass
    dark=c.mats.get("scuti") or c.mat("scuti",tuple(x*0.45 for x in skin),0.35,0.1); belly=c.mats.get("ventre") or c.mat("ventre",tuple(min(1,x*1.6+0.12) for x in skin),0.5)
    for i in (range(len(pts)-1) if scales else []):
        a_,b_=pts[i],pts[i+1]; r=radii[min(i,len(radii)-1)]; ax=(b_-a_); L_=ax.length; axn=ax.normalized()
        for k in range(3):
            t=(k+0.5)/3; p=a_.lerp(b_,t)
            sc=prim("uv_sphere",radius=1,segments=12,ring_count=6,location=p+V((0,0,r*0.88))); sc.scale=(r*0.42,L_*0.26,r*0.12)
            sc.rotation_euler=V((0,-1,0)).rotation_difference(axn).to_euler(); sc.rotation_euler.x-=0.25; c.part(sc,sp[i],dark)
            pl=prim("cube",size=1,location=p+V((0,0,-r*0.9))); pl.scale=(r*1.2,L_*0.3,r*0.08); pl.rotation_euler=V((0,-1,0)).rotation_difference(axn).to_euler(); c.part(pl,sp[i],belly)
    for sx in((-1,1) if scales else ()):
        c.blob(nk.lerp(hd,0.25)+V((sx*head_r*0.45,0,head_r*0.62)),head_r*0.28,(1,1.6,0.6))           # arcata sopracciliare
        c.blob(hd+V((sx*head_r*0.18,head_r*0.15,head_r*0.12)),head_r*0.09,neg=True)                    # narici
        for k in range(3):                                                                             # spine sulle guance
            q=nk.lerp(hd,0.05+0.12*k)+V((sx*head_r*0.75,0,-head_r*0.1)); c.part(props_cone(q,q+V((sx*head_r*0.45,head_r*0.35,-head_r*0.05)),head_r*0.07),hn,dark)
    if extra: extra(c,dict(sp=sp,pts=pts,radii=radii,head=hn,nk=nk,hd=hd))
    c.build(skin=skin,disp=disp,noise=noise)
    anim_serpent(c,sp,hn)
    return c
def anim_serpent(c,sp,hn):
    jaws=c.tags.get("jaw",[]); N=len(sp)
    def wave(t,amp,freq=1.0,lift=0.0):
        P={}
        for i,b in enumerate(sp): P[b]=[(Z,amp*S(TAU*(t*freq)-i*0.55)),(X,lift*(i/N))]
        P[hn]=[(Z,-amp*0.6*S(TAU*t*freq-N*0.55))]
        return P,{}
    c.action("Idle",60,lambda t: wave(t,0.06,1.0,-0.02))
    c.action("Walk",40,lambda t: wave(t,0.22,1.0))
    c.action("Run",24,lambda t: wave(t,0.35,1.0))
    def attack(t):
        k=S(min(1,t/0.4)*math.pi/2) if t<0.4 else max(0,1-(t-0.4)/0.6); lunge=max(0,S((t-0.35)/0.35*math.pi)) if 0.35<t<0.7 else 0
        P={b:[(X,(-0.25*k+0.2*lunge)*(i/N))] for i,b in enumerate(sp)}; P[hn]=[(X,-0.3*k+0.4*lunge)]
        for j in jaws: P[j]=[(X,-0.8*(k if t<0.45 else lunge*0.3))]
        return P,{"root":(0,-1.2*c.size*lunge,0)}
    c.action("Attack",32,attack,loop=False)
    def attack2(t):  # colpo di coda
        k=S(t*math.pi); P={b:[(Z,1.0*k*(1-i/N))] for i,b in enumerate(sp)}; return P,{}
    c.action("Attack2",28,attack2,loop=False)
    c.action("Hurt",12,lambda t: ({b:[(Z,0.15*S(t*math.pi))] for b in sp},{}),loop=False)
    def death(t):
        k=min(1,t/0.7); P={b:[(Z,0.12*k*S(i)),(X,0.04*k)] for i,b in enumerate(sp)}; P["root"]=[(Y,1.4*k)]
        for j in jaws: P[j]=[(X,-0.5*k)]
        return P,{}
    c.action("Death",45,death,loop=False)
    def eat(t):
        P={b:[(X,0.05)] for b in sp}; P[hn]=[(X,0.5+0.2*S(TAU*t*3))]
        for j in jaws: P[j]=[(X,-0.4-0.4*S(TAU*t*3))]
        return P,{}
    c.action("Eat",40,eat)
