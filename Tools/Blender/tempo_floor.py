"""Tempo_Pavimento (piani 71-80): lastra di pietra scura con un quadrante d'ottone incassato (cerchi, tacche delle ore, una lancetta spezzata).
Tile T x T (2.6 m), superficie a z=0 come gli altri pavimenti del kit."""
import sys; sys.path.insert(0,'./bl')
from env_kit import *
import random
def build():
    clear(); st=mat("M_Tempo_Pietra",(0.16,0.15,0.17),0.7); br=mat("M_Ottone",(0.6,0.45,0.2),0.3,1); gl=mat("M_Tempo_Tacca",(0.85,0.7,0.35),0.25,1,(0.25,0.15,0.03))
    ps=[rock_block(T,T,0.3,V((0,0,-0.15)),0.02,1.0,71,0.05,0.25,st)]
    for r,w in ((1.05,0.035),(0.82,0.02),(0.35,0.025)):
        t=prim("torus",major_radius=r,minor_radius=w,location=(0,0,0.0)); t.scale=(1,1,0.35); setmat(t,br); ps.append(t)
    for k in range(12):
        a=k/12*TAU; L=0.16 if k%3==0 else 0.09
        b=props._box(V((math.cos(a)*(0.93),math.sin(a)*(0.93),0.0)),(L,0.03,0.02),rot=(0,0,a),bev=0.2); setmat(b,gl if k%3==0 else br); ps.append(b)
    h=props._box(V((0.28,0.12,0.01)),(0.62,0.035,0.015),rot=(0,0,0.4),bev=0.2); setmat(h,br); ps.append(h)          # lancetta lunga
    h2=props._box(V((-0.42,0.4,0.01)),(0.25,0.03,0.015),rot=(0,0,2.1),bev=0.2); setmat(h2,br); ps.append(h2)       # pezzo spezzato, lontano
    c=prim("cylinder",radius=0.06,depth=0.03,location=(0,0,0.0),vertices=16); setmat(c,br); ps.append(c)
    save("Tempo_Pavimento",ps)
if __name__=="__main__": build()
