"""Cristallo_1/2 (grappoli di cristallo del Vuoto) e Sasso_Fluttuante_1..3 (rocce che galleggiano: crepe che brillano, radici che pendono). ~1 m."""
import sys, math, random; sys.path.insert(0,'./bl')
from env_kit2 import *
from env_kit2 import _emissive_cracks
from common import export_static
def out(ps,n):
    o=join(ps); o.name="SM_"+n; bpy.ops.object.shade_smooth(); export_static(o,OUT+f"/Meshes/SM_{n}.fbx"); print("F",n,len(o.data.polygons))
def crystal(n,seed):
    clr(); rng=random.Random(seed); a1=mat("M_Cristallo_Vuoto",(0.45,0.25,0.75),0.05,0,(0.35,0.15,0.7)); a2=mat("M_Cristallo_Chiaro",(0.75,0.65,0.95),0.05,0,(0.4,0.3,0.8)); ps=[]
    for k in range(9):
        th=rng.uniform(0,TAU); el=rng.uniform(-1.2,1.2); d=V((math.cos(th)*math.cos(el),math.sin(th)*math.cos(el),math.sin(el))); L=rng.uniform(0.3,0.75); r=rng.uniform(0.06,0.14)
        b=props._cyl(d*0.05,d*L,r,6); t=props._cone(d*L,d*(L+r*1.8),r,0,6); m=a1 if k%3 else a2; setmat(b,m); setmat(t,m); ps+=[b,t]
    core=prim("ico_sphere",radius=0.13,subdivisions=1); setmat(core,a2); ps.append(core)
    out(ps,n)
def rock(n,seed):
    clr(); rng=random.Random(seed); st=mat("M_Sasso_Pietra",(0.3,0.28,0.27),0.85); cr=mat("M_Sasso_Crepe",(0.5,0.25,0.8),0.3,0,(0.45,0.2,0.9)); rt=mat("M_Sasso_Radici",(0.12,0.09,0.06),0.9)
    r=rock2(rng.uniform(0.8,1.1),rng.uniform(0.7,1.0),rng.uniform(0.55,0.8),V((0,0,0)),0.24,1.1,seed,st,crack=cr,cth=0.05,csc=2.0); ps=[r]
    for k in range(7):   # radici che pendono da sotto
        p=V((rng.uniform(-0.3,0.3),rng.uniform(-0.3,0.3),-0.25)); q=p+V((rng.uniform(-0.1,0.1),rng.uniform(-0.1,0.1),-rng.uniform(0.3,0.7)))
        m=(p+q)/2+V((rng.uniform(-0.05,0.05),rng.uniform(-0.05,0.05),0))
        a=props._cone(p,m,0.025,0.015,6); b=props._cone(m,q,0.015,0.0,6); setmat(a,rt); setmat(b,rt); ps+=[a,b]
    out(ps,n)
if __name__=="__main__":
    clear(); crystal("Cristallo_1",1); crystal("Cristallo_2",2); rock("Sasso_Fluttuante_1",11); rock("Sasso_Fluttuante_2",12); rock("Sasso_Fluttuante_3",13)
