"""FAMIGLI (SM_Famiglio_* -> /Game/LaGola/Meshes): rifatti. Testa verso -Y (il codice li gira nella direzione in cui vanno).
Corvo di Sela (ali spiegate, penne, occhi d'ambra), Lucciola Amara (addome che brilla, ali di vetro), Salamandra di Brannoc (creste di fuoco),
Spettro del Grigiore (sudario che si sfilaccia in basso, occhi e mani d'ossa)."""
import sys, math, random; sys.path.insert(0,'./bl')
from common import *
import props
OUTF=OUT+"/Meshes"
def save(o,n): o.name="SM_Famiglio_"+n; bpy.ops.object.shade_smooth(); export_static(o,f"{OUTF}/SM_Famiglio_{n}.fbx"); print("FAM",n,len(o.data.polygons))
def blade(a,b,w,t,m):
    """piuma/penna: losanga sottile da a a b"""
    a=V(a); b=V(b); d=b-a; side=d.cross(V((0,0,1))).normalized()*w; mid=a+d*0.4
    me=bpy.data.meshes.new("p"); me.from_pydata([a,mid+side,b,mid-side],[],[(0,1,2,3)]); o=bpy.data.objects.new("p",me); bpy.context.collection.objects.link(o)
    so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=t; applyall(o); setmat(o,m); return o

def corvo():
    clear(); fe=mat("M_Corvo_Piume",(0.03,0.03,0.04),0.35,0.1); bk=mat("M_Corvo_Becco",(0.08,0.07,0.06),0.3); ey=mat("M_Corvo_Occhi",(1,0.6,0.1),0.1,0,(1,0.55,0.1))
    b=Body("c",res=0.006,thr=0.5)
    for i in range(8): t=i/7; b.ball(V((0,-0.02+0.2*t,0.2-0.02*t)),0.055*(1-0.45*t)+0.012,(0.9,1.3,0.85))   # corpo
    b.ball(V((0,-0.11,0.235)),0.045)                                                                          # testa
    o=b.bake(voxel=0.005,ratio=0.5); setmat(o,fe); ps=[o]
    ps.append(props._cone(V((0,-0.145,0.235)),V((0,-0.22,0.225)),0.018,0.002,8)); setmat(ps[-1],bk)          # becco
    for sx in(1,-1):
        e=prim("uv_sphere",radius=0.008,location=(sx*0.03,-0.135,0.25),segments=8,ring_count=6); setmat(e,ey); ps.append(e)
        for k in range(9):   # remiganti: ala spiegata a ventaglio
            r=0.06+0.035*k; a=0.15+0.09*k
            ps.append(blade(V((sx*0.04,0.0+0.01*k,0.21)),V((sx*(0.06+r),0.03+0.06*math.sin(a)+0.012*k,0.22+0.03*math.cos(a*2))),0.022,0.004,fe))
    for k in range(7): a=(k/6-0.5)*0.9; ps.append(blade(V((0,0.17,0.19)),V((math.sin(a)*0.07,0.32,0.18)),0.018,0.003,fe))   # coda a ventaglio
    for sx in(1,-1): ps.append(props._cyl(V((sx*0.015,0.04,0.16)),V((sx*0.02,0.06,0.11)),0.004,5)); setmat(ps[-1],bk)        # zampe raccolte
    save(join(ps),"Corvo")

def lucciola():
    clear(); bd=mat("M_Lucciola_Corpo",(0.08,0.06,0.04),0.4); gl=mat("M_Lucciola_Luce",(1.0,0.9,0.45),0.2,0,(1.0,0.85,0.35)); wg=mat("M_Lucciola_Ali",(0.8,0.85,0.9),0.05,0,(0.08,0.08,0.06))
    b=Body("l",res=0.003,thr=0.5); b.ball(V((0,-0.04,0.1)),0.016); b.ball(V((0,-0.01,0.1)),0.02,(1,1.3,0.9))
    o=b.bake(voxel=0.0025,ratio=0.5); setmat(o,bd); ps=[o]
    ab=prim("uv_sphere",radius=0.028,location=(0,0.04,0.095),segments=16,ring_count=10); ab.scale=(0.9,1.5,0.85); setmat(ab,gl); ps.append(ab)   # addome luminoso
    for sx in(1,-1):
        ps.append(blade(V((sx*0.01,-0.01,0.115)),V((sx*0.09,0.03,0.13)),0.022,0.0008,wg))
        ps.append(blade(V((sx*0.01,0.0,0.112)),V((sx*0.07,0.07,0.12)),0.018,0.0008,wg))
        ps.append(props._cyl(V((sx*0.006,-0.05,0.11)),V((sx*0.03,-0.11,0.14)),0.0015,4)); setmat(ps[-1],bd)    # antenne
        for k in range(3): ps.append(props._cyl(V((sx*0.012,-0.03+0.015*k,0.09)),V((sx*0.03,-0.03+0.02*k,0.065)),0.0015,4)); setmat(ps[-1],bd)
    save(join(ps),"Lucciola")

def salamandra():
    clear(); sk=mat("M_Salamandra_Pelle",(0.35,0.08,0.03),0.4); fl=mat("M_Salamandra_Fiamma",(1,0.45,0.08),0.3,0,(1,0.4,0.05)); ey=mat("M_Salamandra_Occhi",(1,0.9,0.3),0.1,0,(1,0.85,0.2))
    rng=random.Random(2); b=Body("s",res=0.01,thr=0.5); pts=[]
    for i in range(70):
        t=i/69; y=-0.6+1.25*t; x=0.06*math.sin(t*6); z=0.16-0.06*t; r=0.07*(1-abs(t-0.2)*1.1)+0.012
        b.ball(V((x,y,z)),max(r,0.015),(1.2,1,0.75)); pts.append(V((x,y,z)))
    b.ball(V((0,-0.66,0.17)),0.065,(1.1,1.3,0.7))                                                             # testa larga
    o=b.bake(voxel=0.009,ratio=0.5); setmat(o,sk); ps=[o]
    for sx in(1,-1):
        for yy in(-0.42,-0.05):   # zampe: coscia, gamba, piede a dita
            k=V((sx*0.07,yy,0.13)); g=V((sx*0.16,yy-0.02,0.12)); f=V((sx*0.19,yy-0.03,0.01))
            ps.append(props._cone(k,g,0.03,0.022,8)); ps.append(props._cone(g,f,0.022,0.015,8))
            for d in(-1,0,1): ps.append(props._cone(f,f+V((sx*0.03,-0.03+0.03*d,0)),0.01,0.002,5))
    for q in ps[1:]: setmat(q,sk)
    for i in range(3,60,6):   # cresta di fuoco lungo la schiena
        p=pts[i]; h=0.09+0.05*rng.random(); ps.append(props._cone(p+V((0,0,0.05)),p+V((rng.uniform(-0.02,0.02),0.03,0.05+h)),0.025,0,7)); setmat(ps[-1],fl)
    for sx in(1,-1): e=prim("uv_sphere",radius=0.014,location=(sx*0.045,-0.72,0.2),segments=10,ring_count=6); setmat(e,ey); ps.append(e)
    tip=pts[-1]; ps.append(props._cone(tip,tip+V((0,0.15,0.05)),0.03,0,8)); setmat(ps[-1],fl)                 # coda che arde
    save(join(ps),"Salamandra")

def spettro():
    clear(); cl=mat("M_Spettro_Sudario",(0.55,0.58,0.65),0.6,0,(0.08,0.09,0.12)); bn=mat("M_Spettro_Ossa",(0.8,0.78,0.7),0.5); ey=mat("M_Spettro_Occhi",(0.6,0.75,1.0),0.1,0,(0.5,0.7,1.0))
    rng=random.Random(6); ps=[]
    b=Body("w",res=0.012,thr=0.5)
    for i in range(14): t=i/13; b.ball(V((0,0.0,0.95-0.75*t)),0.12+0.05*t,(1,0.8,1))                         # corpo del sudario
    b.ball(V((0,0.0,1.03)),0.14,(0.95,1.1,1.15)); b.ball(V((0,-0.11,0.99)),0.085,neg=True)                     # cappuccio aperto sul vuoto
    o=b.bake(voxel=0.01,ratio=0.5); setmat(o,cl); ps.append(o)
    for k in range(14):   # brandelli che si sfilacciano in basso
        a=k/14*math.tau; p=V((math.cos(a)*0.15,math.sin(a)*0.12,0.22)); ps.append(props._cone(p,p+V((math.cos(a)*0.04,math.sin(a)*0.04,-rng.uniform(0.12,0.22))),0.035,0,5)); setmat(ps[-1],cl)
    for sx in(1,-1):
        e=prim("uv_sphere",radius=0.013,location=(sx*0.028,-0.06,0.99),segments=10,ring_count=6); setmat(e,ey); ps.append(e)
        ps.append(props._cone(V((sx*0.12,0.0,0.88)),V((sx*0.16,-0.07,0.62)),0.06,0.045,10)); setmat(ps[-1],cl)    # manica
        for f in range(4):   # mani d'ossa che escono dalle maniche
            ps.append(props._cyl(V((sx*0.16,-0.08,0.61)),V((sx*(0.15+0.012*f),-0.15-0.01*f,0.55-0.015*f)),0.006,5)); setmat(ps[-1],bn)
    save(join(ps),"Spettro")

if __name__=="__main__":
    corvo(); lucciola(); salamandra(); spettro()
