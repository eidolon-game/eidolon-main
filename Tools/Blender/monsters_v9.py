"""MOSTRI v9: le FORME EVOLUTE dei boss che finora riusavano il corpo base.
Annis dalle Mille Dita, Leshy dalle Radici Nere, Bukavac delle Sei Corna.
I nomi file seguono la regola del fallback C++: "Nome del Mostro" -> SK_Nome_del_Mostro."""
import sys, inspect; sys.path.insert(0,'./bl')
from monsters_v4 import *
import monsters_v4, monsters_v7, props
from rigs import quadruped

def _variant(fn, old, new, subs=(), hook=None):
    """ricompila la funzione base con un altro nome; 'hook(h)' gira appena prima di h.finish()"""
    src=inspect.getsource(fn).replace(f'"{old}"',f'"{new}"')
    for a,b in subs:
        assert a in src, a; src=src.replace(a,b)
    if hook: src=src.replace('    h.finish("beast"); return h','    _HOOK(h); h.finish("beast"); return h')
    g=dict(vars(monsters_v4)); g["_HOOK"]=hook; exec(src,g); return g[fn.__name__]()

def _finger(h, a, d, L, r, bone, m, seg=4, curl=0.35, bend=None):
    """dito lunghissimo a falangi: segmenti conici che si piegano verso il basso, unghia in punta"""
    p=V(a); d=V(d).normalized(); down=V(bend) if bend else V((0,0,-1))
    for i in range(seg):
        q=p+d*(L/seg); h.part(props._cone(p,q,r*(1-0.18*i),r*(1-0.18*(i+1)),8),bone,h.mats["skin"])
        h.part(prim("uv_sphere",radius=r*(1-0.18*i)*1.15,location=p,segments=10,ring_count=6),bone,h.mats["skin"])   # nocca
        d=(d+down*curl).normalized(); p=q
    h.part(props._cone(p,p+d*L*0.12,r*0.45,0.0,6),bone,h.mats.get("claw") or h.mat("claw",(0.65,0.62,0.5),0.3))

def Annis_dalle_Mille_Dita():
    """Forma evoluta di Annis Faccia Blu: le dita le sono cresciute come rami. Ventaglio di dita lunghe un braccio da ogni mano,
    e una corona di dita che spunta dalla schiena e si chiude in avanti come una gabbia sopra la testa."""
    def hook(h):
        dark=h.mat("unghie_nere",(0.05,0.05,0.06),0.25)
        for s,sx in (("L",1),("R",-1)):
            w=h.rig.data.bones["hand_"+s.lower()]; base=w.tail_local; fwd=(w.tail_local-w.head_local).normalized()
            for k in range(7):                       # ventaglio di dita in più
                a=(k/6-0.5)*1.6
                d=(fwd+V((sx*0.25*math.cos(a),0,0))+V((0,-0.25,0))+V((0,0,0.35*math.sin(a)))).normalized()
                _finger(h,base+fwd*0.08,d,0.85+0.15*(k%3),0.024,"hand_"+s.lower(),dark,seg=5,curl=0.2)
        sp=h.rig.data.bones["spine03"]; top=sp.tail_local
        for k in range(10):                           # gabbia di dita dalla schiena
            a=(k/9-0.5)*2.4
            b=top+V((math.sin(a)*0.18,0.14,0.05-abs(math.sin(a))*0.08))
            d=V((math.sin(a)*0.45,0.15,1.0)).normalized()
            _finger(h,b,d,1.0+0.12*(k%2),0.026,"spine03",dark,seg=6,curl=0.42,bend=(-math.sin(a)*0.2,-1.0,-0.25))
        hd=h.rig.data.bones["head"]; c=hd.head_local.lerp(hd.tail_local,0.55)
        for sx in(1,-1): h.eye(c+V((sx*0.035,-0.085,0.02)),0.011,"head",(0.3,0.8,1.0))
    return _variant(monsters_v4.Annis_Faccia_Blu,"Annis_Faccia_Blu","Annis_dalle_Mille_Dita",
                    subs=[("skin=(0.18,0.27,0.42)","skin=(0.1,0.17,0.32)")],hook=hook)

def Leshy_dalle_Radici_Nere():
    """Forma evoluta del Leshy Antico: la corteccia è diventata nera e marcia, gli occhi rossi; radici nere gli colano
    dalle braccia e si aprono a raggiera dai piedi, palchi più grandi con spine invece di foglie."""
    def hook(h):
        rootm=h.mat("radice_nera",(0.025,0.02,0.018),0.8); ember=h.mat("linfa_rossa",(0.3,0.02,0.01),0.4,0,(1.0,0.12,0.03))
        rng=random.Random(13)
        def root(p,d,L,r,bone,depth):
            q=p+d*L; h.part(props._cone(p,q,r,r*0.55,7),bone,rootm)
            if rng.random()<0.25: h.part(prim("ico_sphere",radius=r*0.8,subdivisions=1,location=q),bone,ember)   # nodi di linfa che brillano
            if depth>0:
                for _ in range(2):
                    nd=(d+V((rng.uniform(-0.5,0.5),rng.uniform(-0.5,0.5),rng.uniform(-0.4,0.1)))).normalized(); root(q,nd,L*0.7,r*0.6,bone,depth-1)
        for s in("l","r"):
            w=h.rig.data.bones["hand_"+s]
            for k in range(3): root(w.tail_local,V((rng.uniform(-0.3,0.3),rng.uniform(-0.3,0.3),-1)).normalized(),0.45,0.032,"hand_"+s,2)
        for s in("L","R"):
            f=h.rig.data.bones.get("foot."+s)
            if not f: continue
            for k in range(6):
                a=k/6*math.tau; d=V((math.cos(a),math.sin(a),-0.12)).normalized()
                root(f.head_local+V((0,0,-0.02)),d,0.45,0.055,"foot."+s,2)
        for b in("spine02","spine03"):
            bb=h.rig.data.bones[b]
            for k in range(8):
                p=bb.head_local.lerp(bb.tail_local,rng.random())+V((rng.uniform(-0.12,0.12),0.13,0))
                h.part(props._cone(p,p+V((rng.uniform(-0.05,0.05),0.12,rng.uniform(0,0.06))),0.012,0,6),b,rootm)   # spine sul dorso
    return _variant(monsters_v4.Leshy_Antico,"Leshy_Antico","Leshy_dalle_Radici_Nere",
                    subs=[("skin=(0.2,0.16,0.11)","skin=(0.05,0.042,0.035)"),('moss=h.mat("moss",(0.12,0.25,0.06),0.95)','moss=h.mat("moss",(0.2,0.03,0.02),0.6,0,(0.6,0.05,0.01))'),
                          ('(0.3,1,0.3)','(1,0.12,0.03)'),("0.35,0.03,3)","0.45,0.035,4)")],hook=hook)

def Bukavac_delle_Sei_Corna():
    """Forma evoluta del Bukavac: le sei corna sono diventate enormi e si accendono a ogni urlo; il sacco vocale brilla
    dall'interno, alghe e catene di annegati gli pendono dal dorso."""
    def extra(c,d):
        R=d["R"]; hn=d["heads"][0]
        warts=c.mat("verruche",(0.12,0.15,0.08),0.5); horn=c.mat("corno",(0.06,0.05,0.04),0.3); glow=c.mat("punta_tuono",(0.4,0.6,0.9),0.2,0,(0.4,0.8,1.6))
        sac=c.mat("sacco_gola",(0.3,0.45,0.6),0.3,0,(0.2,0.55,1.0)); alga=c.mat("alghe",(0.05,0.14,0.07),0.7); iron=c.mat("ferro",(0.2,0.17,0.14),0.6,0.8)
        hd=c.bones[hn]; hc=hd[0].lerp(hd[1],0.35)
        c.blob(hc+V((0,0,-R*0.1)),R*1.0,(1.6,1.15,0.7))
        c.sphere(hc+V((0,-R*0.2,-R*0.6)),R*0.6,hn,sac,(1.25,1.05,0.85))
        for k in range(6):
            sx=-1 if k%2 else 1; t=k//2; b=hc+V((sx*R*(0.35+0.18*t),R*(0.1+0.3*t),R*(0.45-0.08*t)))
            tip=b+V((sx*R*(0.9+0.3*t),R*(1.8+0.3*t),R*(1.1-0.3*t)))
            c.horn(b,tip,R*(0.2-0.03*t),hn,curve=R*0.6,seg=8,m=horn)
            c.sphere(tip,R*0.1,hn,glow)
        rng=random.Random(7)
        for _ in range(60):
            sb=rng.choice(d["sp"]); h_,t_,_p=c.bones[sb]; p=h_.lerp(t_,rng.random())+V((rng.uniform(-R*0.6,R*0.6),rng.uniform(-0.1,0.1),R*rng.uniform(0.55,0.85)))
            c.sphere(p,R*rng.uniform(0.05,0.12),sb,warts)
        for _ in range(9):                                   # alghe e catene che pendono dai fianchi
            sb=rng.choice(d["sp"]); h_,t_,_p=c.bones[sb]; sx=rng.choice((1,-1))
            p=h_.lerp(t_,rng.random())+V((sx*R*0.8,0,R*0.3))
            if rng.random()<0.5:
                c.part(props.chains([p,p+V((sx*0.15,0.05,-0.45)),p+V((sx*0.1,-0.05,-0.85))],0.018,iron),sb)
            else:
                for i in range(5): c.sphere(p+V((sx*0.02*i,0,-0.12*i)),0.05*(1-0.12*i),sb,alga,(0.5,1.0,1.6))
    return quadruped("Bukavac_delle_Sei_Corna",L=2.2,R=0.72,H=0.85,head_len=1.0,neck_len=0.45,neck_up=0.1,belly=0.95,bulk=1.4,leg_r=0.45,tail=0.6,tail_r=0.16,
                     skin=(0.14,0.18,0.12),eye_col=(0.3,0.75,1.0),noise='VORONOI',disp=0.025,ears=False,snout=1.45,extra=extra)

ALL9=[Annis_dalle_Mille_Dita,Leshy_dalle_Radici_Nere,Bukavac_delle_Sei_Corna]
if __name__=="__main__":
    names=sys.argv[1:]
    for f in (ALL9 if names in ([],["all"]) else [f for f in ALL9 if f.__name__ in names]):
        try:
            c=f(); c.export(); print("OK",f.__name__,len(c.mesh.data.vertices),flush=True)
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e,flush=True); traceback.print_exc()
