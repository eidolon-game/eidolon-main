"""PROIETTILI dei mostri (SM_Proiettile_* -> /Game/LaGola/Meshes). Puntano verso +X, centrati sull'origine, ~0.5 m.
Spina (bestie), Anima (non morti e spiriti: teschio con fiamma azzurra), Fuoco (demoni), Ghiaccio, Bile (erranti e draghi)."""
import sys, math, random; sys.path.insert(0,'./bl')
from common import *
from mathutils import Vector as V
import props

def out(o, name):
    o.name="SM_Proiettile_"+name; bpy.ops.object.shade_smooth(); export_static(o, OUT+f"/Meshes/SM_Proiettile_{name}.fbx"); print("P",name,len(o.data.polygons))

def all_():
    rng=random.Random(4)
    # SPINA: aculeo d'osso con barbe, punta scura
    clear(); bone=mat("M_Pr_Osso",(0.85,0.8,0.68),0.45); tip=mat("M_Pr_Punta",(0.15,0.08,0.06),0.3)
    ps=[props._cone(V((-0.3,0,0)),V((0.18,0,0)),0.035,0.015,10),props._cone(V((0.18,0,0)),V((0.32,0,0)),0.015,0,8)]
    setmat(ps[0],bone); setmat(ps[1],tip)
    for k in range(6): a=k/6*math.tau; b=V((-0.05+0.06*(k%2),math.cos(a)*0.03,math.sin(a)*0.03)); c=props._cone(b,b+V((-0.07,math.cos(a)*0.04,math.sin(a)*0.04)),0.01,0,5); setmat(c,bone); ps.append(c)
    out(join(ps),"Spina")
    # ANIMA: teschio con scia di fiamma fredda
    clear(); sk=mat("M_Pr_Teschio",(0.8,0.85,0.9),0.4,0,(0.2,0.4,0.6)); fl=mat("M_Pr_Fiamma_Anima",(0.3,0.6,1.0),0.2,0,(0.3,0.7,1.0))
    b=Body("sk",res=0.012,thr=0.5); b.ball(V((0.05,0,0.02)),0.09,(1.1,0.95,1)); b.ball(V((0.12,0,-0.05)),0.05,(0.8,0.9,0.6))
    for sy in(1,-1): b.ball(V((0.13,sy*0.035,0.02)),0.028,neg=True)
    s=b.bake(voxel=0.01,ratio=0.5); setmat(s,sk); ps=[s]
    for k in range(7):
        a=k/7*math.tau; r=0.04+0.02*(k%2); c=props._cone(V((-0.02,math.cos(a)*r,math.sin(a)*r)),V((-0.38-0.08*(k%3),math.cos(a)*r*0.4,math.sin(a)*r*0.4+0.03)),0.035,0,6); setmat(c,fl); ps.append(c)
    for sy in(1,-1): e=prim("uv_sphere",radius=0.018,location=(0.135,sy*0.035,0.02),segments=8,ring_count=6); setmat(e,fl); ps.append(e)
    out(join(ps),"Anima")
    # FUOCO: palla di fuoco con lingue che si allungano indietro
    clear(); core=mat("M_Pr_Nucleo",(1.0,0.85,0.4),0.2,0,(1.0,0.75,0.3)); fire=mat("M_Pr_Fuoco",(1.0,0.35,0.05),0.3,0,(1.0,0.3,0.03))
    c=prim("ico_sphere",radius=0.09,subdivisions=3,location=(0.05,0,0)); setmat(c,core); ps=[c]
    for k in range(12):
        a=rng.random()*math.tau; e=rng.uniform(-0.8,0.8); d=V((-1,math.cos(a)*0.5,math.sin(a)*0.5+e*0.2)).normalized()
        f=props._cone(V((0.05,0,0))+d*0.05,V((0.05,0,0))+d*rng.uniform(0.25,0.45),rng.uniform(0.04,0.07),0,7); setmat(f,fire); ps.append(f)
    out(join(ps),"Fuoco")
    # GHIACCIO: scheggia esagonale con frammenti
    clear(); ice=mat("M_Pr_Ghiaccio",(0.7,0.88,1.0),0.05,0,(0.15,0.35,0.6))
    ps=[props._cyl(V((-0.22,0,0)),V((0.15,0,0)),0.05,6),props._cone(V((0.15,0,0)),V((0.32,0,0)),0.05,0,6)]
    for k in range(4): a=k/4*math.tau+0.4; b=V((-0.1,math.cos(a)*0.05,math.sin(a)*0.05)); ps.append(props._cone(b,b+V((-0.12,math.cos(a)*0.05,math.sin(a)*0.05)),0.02,0,5))
    for p in ps: setmat(p,ice)
    out(join(ps),"Ghiaccio")
    # BILE: goccia di bile verde che cola, con bolle
    clear(); bile=mat("M_Pr_Bile",(0.45,0.7,0.1),0.05,0,(0.25,0.5,0.05)); b=Body("bl",res=0.015,thr=0.5)
    b.ball(V((0.06,0,0)),0.09)
    for i in range(6): t=i/5; b.ball(V((-0.05-0.25*t,0,-0.01*t)),0.06*(1-0.7*t)+0.01)
    o=b.bake(voxel=0.012,ratio=0.5); setmat(o,bile); ps=[o]
    for k in range(5): s=prim("uv_sphere",radius=rng.uniform(0.012,0.025),location=(rng.uniform(-0.25,0.1),rng.uniform(-0.08,0.08),rng.uniform(-0.06,0.08)),segments=8,ring_count=6); setmat(s,bile); ps.append(s)
    out(join(ps),"Bile")
if __name__=="__main__": all_()
