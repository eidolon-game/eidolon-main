"""FAUNA 2: piccoli animali che strisciano o svolazzano (static mesh animate dal codice). Testa verso -Y come il pipistrello.
Scarabeo (Cripte di Sale, Pietra), Granchietto (Lago, Mare), Verme (Ventre), Falena (Bosco, Caldera), Farfalla_Ottone (Tempo: meccanica)."""
import sys, math; sys.path.insert(0,'./bl')
from common import *
import props
OUTF=OUT+"/Meshes"
def save(o,n): o.name="SM_Fauna_"+n; bpy.ops.object.shade_smooth(); export_static(o,f"{OUTF}/SM_Fauna_{n}.fbx"); print("F",n,len(o.data.polygons))
def legs(ps, m, n, y0, y1, w, h, r=0.004):
    for i in range(n):
        y=y0+(y1-y0)*i/max(1,n-1)
        for sx in(1,-1):
            a=V((sx*w*0.5,y,h)); b=V((sx*w*1.1,y+0.01*(i-1),h*1.2)); c=V((sx*w*1.5,y+0.015*(i-1),0))
            for p,q in ((a,b),(b,c)): l=props._cyl(p,q,r,4); setmat(l,m); ps.append(l)
def beetle():
    clear(); sh=mat("M_Scarabeo",(0.05,0.07,0.06),0.15,0.6); lg=mat("M_Scarabeo_Zampe",(0.03,0.03,0.03),0.5)
    b=Body("b",res=0.004,thr=0.5); b.ball(V((0,0.005,0.014)),0.02,(1,1.4,0.6)); b.ball(V((0,-0.021,0.012)),0.012,(1.1,0.8,0.7)); b.ball(V((0,-0.012,0.013)),0.014,(1.1,1.0,0.65))
    o=b.bake(voxel=0.003,ratio=0.5); setmat(o,sh); ps=[o]; legs(ps,lg,3,-0.015,0.02,0.02,0.012,0.002)
    for sx in(1,-1): a=props._cyl(V((sx*0.005,-0.036,0.015)),V((sx*0.012,-0.05,0.022)),0.0015,4); setmat(a,lg); ps.append(a)
    save(join(ps),"Scarabeo")
def crab():
    clear(); sh=mat("M_Granchietto",(0.55,0.2,0.1),0.35); lg=mat("M_Granchietto_Zampe",(0.6,0.28,0.15),0.4); ey=mat("M_Granchietto_Occhi",(0.02,0.02,0.02),0.1)
    b=Body("c",res=0.004,thr=0.5); b.ball(V((0,0,0.015)),0.03,(1.4,1,0.5)); o=b.bake(voxel=0.003,ratio=0.5); setmat(o,sh); ps=[o]
    legs(ps,lg,4,-0.01,0.02,0.035,0.012,0.003)
    for sx in(1,-1):
        for p,q in ((V((sx*0.03,-0.015,0.015)),V((sx*0.045,-0.04,0.02))),): l=props._cyl(p,q,0.004,5); setmat(l,lg); ps.append(l)
        cl=prim("uv_sphere",radius=0.011,location=(sx*0.047,-0.048,0.02),segments=10,ring_count=6); cl.scale=(0.8,1.3,0.7); setmat(cl,sh); ps.append(cl)
        e=prim("uv_sphere",radius=0.004,location=(sx*0.01,-0.03,0.03),segments=8,ring_count=6); setmat(e,ey); ps.append(e)
    save(join(ps),"Granchietto")
def worm():
    clear(); fl=mat("M_Verme",(0.6,0.3,0.32),0.25,0,(0.08,0.01,0.01)); b=Body("w",res=0.004,thr=0.5)
    for i in range(48): t=i/47; b.ball(V((0.012*math.sin(t*6),-0.06+0.14*t,0.009)),0.009*(1-0.45*abs(t-0.3)))
    o=b.bake(voxel=0.003,ratio=0.5); setmat(o,fl); save(o,"Verme")
def moth(name, body, wing, eye_glow=None, brass=False):
    clear(); bm=mat(f"M_{name}_Corpo",body,0.5,1.0 if brass else 0.0); wm=mat(f"M_{name}_Ali",wing,0.4 if brass else 0.7,0.9 if brass else 0.0, eye_glow if brass else None)
    b=Body("m",res=0.003,thr=0.5); b.ball(V((0,0,0)),0.007,(0.8,2.4,0.8)); b.ball(V((0,-0.016,0.001)),0.006)
    o=b.bake(voxel=0.002,ratio=0.5); setmat(o,bm); ps=[o]
    for sx in(1,-1):
        for (y0,y1,span) in ((-0.012,0.004,0.05),(0.002,0.02,0.035)):
            vs=[(0,y0,0),(sx*span*0.6,y0-0.01,0.003),(sx*span,(y0+y1)/2,0.002),(sx*span*0.7,y1+0.008,0),(0,y1,0)]
            me=bpy.data.meshes.new("w"); me.from_pydata(vs,[],[tuple(range(5))]); w=bpy.data.objects.new("w",me); bpy.context.collection.objects.link(w)
            so=w.modifiers.new("s",'SOLIDIFY'); so.thickness=0.0008; applyall(w); setmat(w,wm); ps.append(w)
        if brass:   # ingranaggino sull'ala
            g=prim("cylinder",radius=0.008,depth=0.002,vertices=10,location=(sx*0.022,-0.004,0.004)); setmat(g,bm); ps.append(g)
        a=props._cyl(V((sx*0.002,-0.02,0.003)),V((sx*0.01,-0.034,0.012)),0.0007,3); setmat(a,bm); ps.append(a)
    save(join(ps),name)
if __name__=="__main__":
    beetle(); crab(); worm()
    moth("Falena",(0.2,0.17,0.13),(0.45,0.4,0.32))
    moth("Farfalla_Ottone",(0.55,0.4,0.15),(0.75,0.6,0.25),eye_glow=(0.25,0.18,0.05),brass=True)
