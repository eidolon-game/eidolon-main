"""KIT 7: TANE DEI BOSS. Pezzo centrale della tana secondo il bioma.
Trono_Ossa (cripte, pietra, sole), Nido_Mostro (bosco, lago, mare), Cerchio_Rituale (caldera, tempo, ventre, bocca)."""
import sys; sys.path.insert(0,'./bl')
from env_kit2 import *
import random

def throne():
    clr(); bone=mat("M_Tana_Osso",(0.8,0.75,0.62),0.55); dark=mat("M_Tana_Osso_Scuro",(0.45,0.4,0.32),0.6); stone=mat("M_Tana_Pietra",(0.25,0.23,0.22),0.85)
    gold=mat("M_Tana_Oro",(0.8,0.6,0.22),0.25,1.0); rng=random.Random(5); ps=[]
    for k,(w,h) in enumerate(((3.2,0.25),(2.6,0.25),(2.0,0.25))):     # gradini
        b=props._box(V((0,0.2*k,0.125+0.25*k)),(w,w*0.8,h),bev=0.08); setmat(b,stone); ps.append(b)
    seat=props._box(V((0,0.45,0.95)),(1.3,1.0,0.25),bev=0.1); setmat(seat,dark); ps.append(seat)
    def skull(p,r,m=bone):
        s=prim("uv_sphere",radius=r,location=p,segments=14,ring_count=8); s.scale=(0.9,1.05,1.0); setmat(s,m); ps.append(s)
        j=prim("uv_sphere",radius=r*0.6,location=p+V((0,-r*0.5,-r*0.65)),segments=10,ring_count=6); j.scale=(1,0.8,0.6); setmat(j,m); ps.append(j)
        for sx in(1,-1): e=prim("uv_sphere",radius=r*0.25,location=p+V((sx*r*0.38,-r*0.85,0.05*r)),segments=8,ring_count=6); setmat(e,mat("M_Tana_Orbita",(0.02,0.02,0.02),0.9)); ps.append(e)
    for i in range(7):        # schienale di teschi impilati
        for j in range(5-abs(i-3)//2):
            skull(V((-0.6+0.2*i,0.95+rng.uniform(-0.03,0.03),1.2+0.22*j)),0.11+rng.uniform(-0.01,0.02))
    for sx in(1,-1):          # braccioli: femori e teschi grandi
        for k in range(3): f=props._cyl(V((sx*0.6,0.0+0.3*k,1.1)),V((sx*0.62,0.15+0.3*k,1.25)),0.04,8); setmat(f,bone); ps.append(f)
        skull(V((sx*0.65,-0.05,1.25)),0.17,dark)
        for k in range(5): sp=props._cone(V((sx*(0.4+0.1*k),1.0,1.6+0.1*k)),V((sx*(0.5+0.18*k),1.05,2.4+0.15*k)),0.05,0,6); setmat(sp,bone); ps.append(sp)   # costole a raggiera
    cr=prim("torus",major_radius=0.14,minor_radius=0.02,location=(0,0.6,1.12)); setmat(cr,gold); ps.append(cr)       # corona abbandonata sul sedile
    for k in range(6): a=k/6*TAU; t=props._cone(V((math.cos(a)*0.14,0.6+math.sin(a)*0.14,1.12)),V((math.cos(a)*0.15,0.6+math.sin(a)*0.15,1.22)),0.025,0,4); setmat(t,gold); ps.append(t)
    for k in range(18): skull(V((rng.uniform(-1.6,1.6),rng.uniform(-1.4,-0.9),0.1)),rng.uniform(0.08,0.13))       # teschi ai piedi
    save("Trono_Ossa",ps)

def nest():
    clr(); wood=mat("M_Tana_Rami",(0.18,0.13,0.09),0.85); bone=mat("M_Tana_Osso",(0.8,0.75,0.62),0.55); egg=mat("M_Tana_Uovo",(0.55,0.6,0.45),0.35,0,(0.12,0.18,0.05))
    fur=mat("M_Tana_Pelli",(0.2,0.17,0.13),0.95); rng=random.Random(8); ps=[]
    for k in range(110):     # rami intrecciati a corona
        a=rng.uniform(0,TAU); r=rng.uniform(1.4,2.2); z=rng.uniform(0.0,0.9)*(1-abs(r-1.8))
        p=V((math.cos(a)*r,math.sin(a)*r,z)); d=V((-math.sin(a),math.cos(a),rng.uniform(-0.3,0.3))).normalized()
        L=rng.uniform(0.8,1.6); c=props._cone(p-d*L/2,p+d*L/2,rng.uniform(0.04,0.08),0.02,6); setmat(c,wood); ps.append(c)
    base=prim("cylinder",radius=1.6,depth=0.15,vertices=24,location=(0,0,0.07)); setmat(base,fur); ps.append(base)
    for k in range(5):       # uova che brillano appena
        a=k/5*TAU+0.3; e=prim("uv_sphere",radius=0.28,location=(math.cos(a)*0.55,math.sin(a)*0.55,0.38),segments=20,ring_count=12); e.scale=(1,1,1.3); setmat(e,egg); ps.append(e)
    for k in range(20):      # ossa delle prede
        p=V((rng.uniform(-1.3,1.3),rng.uniform(-1.3,1.3),0.18)); d=V((rng.uniform(-1,1),rng.uniform(-1,1),0.1)).normalized()
        b=props._cyl(p-d*0.25,p+d*0.25,0.035,6); setmat(b,bone); ps.append(b)
    save("Nido_Mostro",ps)

def ritual():
    clr(); stone=mat("M_Tana_Monolite",(0.2,0.19,0.2),0.8); rune=mat("M_Tana_Rune",(0.6,0.1,0.8),0.3,0,(0.6,0.1,0.9))
    wax=mat("M_Dec_Cera",(0.9,0.86,0.75),0.6); fl=mat("M_Dec_Fiamma",(1,0.7,0.3),0.4,0,(1,0.6,0.2)); blood=mat("M_Dec_Sangue",(0.3,0.01,0.02),0.2,0,(0.15,0.0,0.0))
    rng=random.Random(3); ps=[]
    disk=prim("cylinder",radius=2.4,depth=0.06,vertices=48,location=(0,0,0.03)); setmat(disk,stone); ps.append(disk)
    for r in (2.1,1.4):
        t=prim("torus",major_radius=r,minor_radius=0.035,location=(0,0,0.065)); t.scale=(1,1,0.3); setmat(t,rune); ps.append(t)
    for k in range(7):      # stella a sette punte incisa
        a0=k/7*TAU; a1=((k+3)%7)/7*TAU
        b=props._box((V((math.cos(a0),math.sin(a0),0))+V((math.cos(a1),math.sin(a1),0)))*1.05+V((0,0,0.07)),(0.04,(V((math.cos(a0),math.sin(a0),0))-V((math.cos(a1),math.sin(a1),0))).length*2.1,0.015),rot=(0,0,math.atan2(math.sin(a1)-math.sin(a0),math.cos(a1)-math.cos(a0))-math.pi/2),bev=0.2); setmat(b,rune); ps.append(b)
    for k in range(7):      # monoliti con rune
        a=k/7*TAU+0.2; p=V((math.cos(a)*2.8,math.sin(a)*2.8,0)); h=rng.uniform(1.6,2.6)
        m=rock2(0.45,0.3,h,p+V((0,0,h/2)),0.04,1.4,10+k,stone); m.rotation_euler=(rng.uniform(-0.08,0.08),rng.uniform(-0.08,0.08),a); ps.append(m)
        for j in range(3): g=props._box(p+V((0,0,0.5+0.45*j))-V((math.cos(a),math.sin(a),0))*0.17,(0.12,0.02,0.18),rot=(0,0,a+math.pi/2),bev=0.2); setmat(g,rune); ps.append(g)
    for k in range(16):
        a=rng.uniform(0,TAU); r=rng.uniform(0.3,2.2); p=V((math.cos(a)*r,math.sin(a)*r,0.06)); h=rng.uniform(0.1,0.35)
        c=props._cyl(p,p+V((0,0,h)),0.035,8); setmat(c,wax); ps.append(c)
        f=prim("uv_sphere",radius=0.025,location=p+V((0,0,h+0.035)),segments=8,ring_count=6); f.scale=(1,1,2); setmat(f,fl); ps.append(f)
    pool=prim("cylinder",radius=0.5,depth=0.02,vertices=24,location=(0,0,0.075)); setmat(pool,blood); ps.append(pool)
    save("Cerchio_Rituale",ps)

if __name__=="__main__": clear(); throne(); nest(); ritual()
