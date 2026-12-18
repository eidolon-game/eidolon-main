"""Pozzo_Gola: la bocca del pozzo sotto l'Argano (centrata dove pende il gancio dell'Argano_Marcio: x 3.85, y 0).
Anello di pietra, vuoto nero con un filo di luce rossa in fondo, ringhiera di ferro con catene, il sigillo del Concilio."""
import sys; sys.path.insert(0,'./bl')
from env_kit2 import *
import random
def build():
    clear(); st=mat("M_Pozzo_Pietra",(0.36,0.34,0.31),0.85); ir=mat("M_Pozzo_Ferro",(0.17,0.16,0.15),0.45,0.85)
    void=mat("M_Pozzo_Vuoto",(0.0,0.0,0.0),1.0); glow=mat("M_Pozzo_Fondo",(0.3,0.02,0.02),0.5,0,(0.6,0.05,0.03)); seal=mat("M_Pozzo_Sigillo",(0.8,0.6,0.22),0.3,1.0)
    rng=random.Random(4); ps=[]; C=V((3.85,0,0)); R=2.3
    for k in range(20):   # anello di blocchi irregolari
        a=k/20*TAU; p=C+V((math.cos(a)*R,math.sin(a)*R,0.45))
        b=rock_block(0.95,0.6,0.9,p,0.03,2.2,k,0.05,0.3,st); b.rotation_euler=(0,0,a+math.pi/2); ps.append(b)
    hole=prim("cylinder",radius=R-0.25,depth=0.05,vertices=40,location=C+V((0,0,0.05))); setmat(hole,void); ps.append(hole)
    ring=prim("torus",major_radius=0.6,minor_radius=0.05,location=C+V((0,0,0.08))); ring.scale=(1,1,0.2); setmat(ring,glow); ps.append(ring)   # il fondo che respira, lontanissimo
    for k in range(10):   # ringhiera con catene fra i paletti, apertura verso l'Argano
        a=k/10*TAU+0.3
        if abs(math.cos(a)+1)<0.25: continue
        p=C+V((math.cos(a)*(R+0.55),math.sin(a)*(R+0.55),0)); ps.append(props._cyl(p,p+V((0,0,1.2)),0.05,8)); setmat(ps[-1],ir)
        q=C+V((math.cos(a+TAU/10)*(R+0.55),math.sin(a+TAU/10)*(R+0.55),0))
        if abs(math.cos(a+TAU/10)+1)>=0.25: ps.append(props.chains([p+V((0,0,1.1)),(p+q)/2+V((0,0,0.85)),q+V((0,0,1.1))],0.02,ir))
    plq=props._box(C+V((R+0.6,0,0.9)),(0.05,0.7,0.5),bev=0.1); setmat(plq,seal); ps.append(plq)   # sigillo del Concilio
    for k in range(5): t=props._cone(C+V((R+0.63,-0.25+k*0.125,0.8)),C+V((R+0.63,-0.25+k*0.125,0.95)),0.025,0,4); setmat(t,ir); ps.append(t)
    save("Pozzo_Gola",ps)
if __name__=="__main__": build()
