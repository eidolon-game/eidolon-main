"""LA BOCCA — dai riferimenti di Brendon: bocca di carne con anelli di denti, gola a spirale, muro di anime urlanti, argano marcio."""
import sys; sys.path.insert(0,'./bl')
from common import *
from mathutils import Quaternion, noise
import mh_body, props
OUTM=OUT+"/Meshes"; os.makedirs(OUTM,exist_ok=True)
random.seed(7); TAU=2*math.pi
FLESH=(0.42,0.2,0.2); GUM=(0.55,0.25,0.27); TOOTH=(0.86,0.82,0.7)
def deform_noise(o, amp, sc, oct=3):
    for v in o.data.vertices:
        n=noise.fractal(v.co*sc,1.0,2.0,oct); v.co+=v.normal*amp*n
def tooth_mesh(kind, h):
    """dente umano realistico: corona squadrata e lucida, colletto, radice rastremata"""
    w={"incisor":0.62,"canine":0.55,"molar":0.85}[kind]*h; d={"incisor":0.35,"canine":0.5,"molar":0.8}[kind]*h
    o=prim("cube",size=1,location=(0,0,0)); o.scale=(w,d,h); applyall(o)
    ss=o.modifiers.new("s",'SUBSURF'); ss.levels=3; applyall(o)
    for v in o.data.vertices:
        z=v.co.z/h+0.5          # 0 radice .. 1 punta
        taper=0.55+0.45*min(1,z/0.45)      # radice più stretta
        if kind=="canine": taper*=1.0-0.55*max(0,(z-0.6)/0.4)
        v.co.x*=taper; v.co.y*=taper
        if kind=="incisor" and z>0.8: v.co.y*=0.6
        if kind=="molar" and z>0.85: v.co.z-= h*0.06*(math.cos(v.co.x/w*12)*math.cos(v.co.y/d*12))
        v.co.z+=h*0.5
    return o
def build_mouth():
    clear(); parts=[]
    mf=mat("M_Bocca_Carne",FLESH,0.35); mg=mat("M_Bocca_Gengiva",GUM,0.3); mt=mat("M_Bocca_Denti",TOOTH,0.35); md=mat("M_Bocca_Gola",(0.12,0.04,0.05),0.4)
    R=4.2; r=1.5
    lip=prim("torus",major_radius=R,minor_radius=r,major_segments=160,minor_segments=48,location=(0,0,0)); applyall(lip)
    for v in lip.data.vertices:  # labbro gonfio, irregolare, piegato verso il basso all'interno
        a=math.atan2(v.co.y,v.co.x); rr=V((v.co.x,v.co.y,0)).length
        v.co.z+=0.35*math.sin(a*3)+0.2*math.sin(a*7)
        if rr<R: v.co.z-=(R-rr)*0.45
    deform_noise(lip,0.35,0.6,4); deform_noise(lip,0.06,3.0,2); setmat(lip,mf); parts.append(lip)
    # gola: tubo a spirale con anelli cartilaginei
    seg=[]; N=60; depth=16.0
    me=bpy.data.meshes.new("gola"); bm=bmesh.new(); rings=[]
    for i in range(N+1):
        t=i/N; z=-0.6-depth*t; rad=(R-r*0.7)*(1-0.62*t)+0.25*math.sin(t*40)*(1-t)
        tw=t*5.0; ring=[]
        for k in range(48):
            a=k/48*TAU+tw; rr2=rad*(1+0.07*math.sin(a*3+t*20))
            ring.append(bm.verts.new((math.cos(a)*rr2+math.sin(t*6)*0.6*t,math.sin(a)*rr2,z)))
        rings.append(ring)
    for i in range(N):
        for k in range(48): bm.faces.new([rings[i][k],rings[i][(k+1)%48],rings[i+1][(k+1)%48],rings[i+1][k]])
    bm.to_mesh(me); bm.free(); g=bpy.data.objects.new("gola",me); bpy.context.collection.objects.link(g)
    ss=g.modifiers.new("ss",'SUBSURF'); ss.levels=1; applyall(g); bpy.ops.object.shade_smooth()
    for p in g.data.polygons: p.flip()
    g.data.update(); deform_noise(g,0.25,0.9,3); setmat(g,md); parts.append(g)
    # anelli di denti: 3 file sul labbro interno + file che scendono nella gola
    rows=[(R-r*0.55,0.35,1.15,34),(R-r*0.85,-0.45,0.9,32),(R-r*1.0,-1.3,0.7,30),(2.25,-3.2,0.55,28),(1.85,-6.2,0.45,24),(1.45,-10.0,0.35,20)]
    for ri,(rad,z,h,n) in enumerate(rows):
        tt=[]
        for k in range(n):
            a=k/n*TAU+ri*0.13; kind=random.choice(["incisor","incisor","canine","molar","molar"]) if ri<3 else random.choice(["canine","incisor"])
            hh=h*random.uniform(0.75,1.25); t=tooth_mesh(kind,hh)
            # orientamento: punta verso il centro e verso il basso (bocca che inghiotte)
            inward=V((-math.cos(a),-math.sin(a),0.35 if ri==0 else -0.2)).normalized()
            t.rotation_euler=V((0,0,1)).rotation_difference(inward).to_euler(); t.rotation_euler.rotate_axis('Z',random.uniform(-0.3,0.3))
            t.location=(math.cos(a)*rad,math.sin(a)*rad,z+0.15*math.sin(a*3)); applyall(t)
            if random.random()<0.12:  # dente rotto/marcio
                for v in t.data.vertices:
                    if v.co.z>z: v.co+= (V((math.cos(a),math.sin(a),0))*0.04)
            setmat(t,mt); tt.append(t)
        parts.append(join(tt))
    # gengive sotto i denti
    for (rad,z,h,n) in rows[:3]:
        gm=prim("torus",major_radius=rad+0.08,minor_radius=h*0.45,major_segments=96,minor_segments=16,location=(0,0,z-h*0.3)); applyall(gm); deform_noise(gm,0.08,2.0,2); setmat(gm,mg); parts.append(gm)
    # tendini e fili di saliva/carne tesi attraverso il labbro
    for k in range(26):
        a=random.uniform(0,TAU); a2=a+random.uniform(0.2,0.7)
        p0=V((math.cos(a)*(R+0.3),math.sin(a)*(R+0.3),0.6)); p1=V((math.cos(a2)*(R-1.2),math.sin(a2)*(R-1.2),-0.8))
        tb=Body("tend",res=0.05,thr=0.5)
        for i in range(12): t=i/11; tb.ball(p0.lerp(p1,t)+V((0,0,-0.4*math.sin(t*math.pi))),0.12*(1-0.5*math.sin(t*math.pi)))
        o=tb.bake(voxel=0.04,ratio=0.4); setmat(o,mg); parts.append(o)
    o=join(parts); o.name="SM_La_Bocca"; bpy.ops.object.shade_smooth()
    export_static(o, OUTM+"/SM_La_Bocca.fbx"); print("bocca", len(o.data.polygons))
def screaming_body(seed, pose="reach"):
    """un'anima: corpo MakeHuman in posa (braccia protese, bocca spalancata), cotto e decimato"""
    random.seed(seed)
    body,rig=mh_body.build(name="Anima%d"%seed, keys={k:v for k,v in mh_body.KEYS.items() if k in("Magro","Anziano_M","Anziano_F","Maschile","Femminile","Viso_Vecchio","Gracile")}, groups=("body",), reset=False)
    sk=body.data.shape_keys.key_blocks
    sk["Magro"].value=random.uniform(0.5,1.2); sk["Viso_Vecchio"].value=random.uniform(0,1)
    if random.random()<0.5: sk["Maschile"].value=1; sk["Anziano_M"].value=random.uniform(0,1)
    else: sk["Femminile"].value=1; sk["Anziano_F"].value=random.uniform(0,1)
    def rot(n,ax,a):
        pb=rig.pose.bones.get(n)
        if not pb: return
        b=rig.data.bones[n]; R=b.matrix_local.to_3x3().to_quaternion(); pb.rotation_mode='QUATERNION'
        pb.rotation_quaternion=(R.inverted()@Quaternion(V(ax),a)@R)@pb.rotation_quaternion
    rot("jaw",(1,0,0),random.uniform(0.35,0.55)); rot("head",(1,0,0),-random.uniform(0.1,0.5)); rot("head",(0,0,1),random.uniform(-0.5,0.5))
    for s,sg in(("L",1),("R",-1)):
        rot(f"upperarm01.{s}",(1,0,0),-random.uniform(1.2,2.6)); rot(f"upperarm01.{s}",(0,1,0),-sg*random.uniform(-0.3,0.4))
        rot(f"lowerarm01.{s}",(1,0,0),-random.uniform(0.0,1.2))
        for f in range(1,6):
            for j in(1,2,3): rot(f"finger{f}-{j}.{s}",(1,0,0),-random.uniform(0.1,0.6))
        rot(f"upperleg01.{s}",(1,0,0),-random.uniform(0,0.8))
    rot("spine02",(1,0,0),-random.uniform(0,0.4))
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    o=bpy.data.objects.new("anima",me); bpy.context.collection.objects.link(o)
    bpy.data.objects.remove(body); bpy.data.objects.remove(rig)
    d=o.modifiers.new("d",'DECIMATE'); d.ratio=0.16; applyall(o)
    return o
def build_wall(W=10.0, H=7.0, n=150, name="SM_Muro_Anime"):
    clear(); bodies=[]
    for i in range(n): bodies.append(screaming_body(100+i))
    mflesh=mat("M_Anime_Pelle",(0.55,0.5,0.47),0.55); mrock=mat("M_Anime_Roccia",(0.22,0.2,0.2),0.8)
    random.seed(3)
    for i,o in enumerate(bodies):
        sc=random.uniform(0.85,1.2); o.scale=(sc,sc,sc)
        o.rotation_euler=(random.uniform(-0.25,0.25),random.uniform(-math.pi,math.pi) if random.random()<0.35 else random.uniform(-0.7,0.7),random.uniform(-0.35,0.35))
        o.location=(random.uniform(-W/2+0.7,W/2-0.7),random.uniform(-0.3,0.05),random.uniform(0.1,H-2.0)); applyall(o); setmat(o,mflesh)
    # parete di roccia/carne che ingloba le anime
    pl=prim("grid",x_subdivisions=120,y_subdivisions=90,size=1); pl.scale=(W,H,1); pl.rotation_euler=(math.pi/2,0,0); pl.location=(0,0.15,H/2-0.6); applyall(pl)
    for v in pl.data.vertices: v.co.y+=0.15*noise.fractal(v.co*0.8,1,2,4)
    so=pl.modifiers.new('so','SOLIDIFY'); so.thickness=0.5; so.offset=-1; applyall(pl)
    setmat(pl,mrock)
    o=join(bodies+[pl]); o.name=name
    rm=o.modifiers.new("r",'REMESH'); rm.mode='VOXEL'; rm.voxel_size=0.022; applyall(o)   # le anime si fondono nella parete
    dd=o.modifiers.new("d",'DECIMATE'); dd.ratio=0.22; applyall(o); setmat(o,mflesh)
    for p in o.data.polygons: p.material_index=0
    bpy.ops.object.shade_smooth()
    export_static(o, OUTM+f"/{name}.fbx"); print("muro",len(o.data.polygons))
def build_winch():
    clear(); parts=[]
    mw=mat("M_Argano_Legno",(0.18,0.13,0.09),0.85); mi=mat("M_Argano_Ferro",(0.2,0.18,0.16),0.5,0.85); mt=mat("M_Catrame",(0.02,0.015,0.012),0.15)
    def beam(a,b,w):
        a=V(a);b=V(b); d=b-a; o=prim("cube",size=1,location=(a+b)/2); o.scale=(w,w,d.length); o.rotation_euler=V((0,0,1)).rotation_difference(d.normalized()).to_euler(); applyall(o)
        ss=o.modifiers.new("b",'BEVEL'); ss.width=w*0.12; ss.segments=2; applyall(o)
        # spacca il legno
        rm=o.modifiers.new("r",'REMESH'); rm.mode='VOXEL'; rm.voxel_size=w*0.12; applyall(o); deform_noise(o,w*0.06,4.0/w*0.25,3)
        dd=o.modifiers.new("d",'DECIMATE'); dd.ratio=0.35; applyall(o); setmat(o,mw); parts.append(o); return o
    beam((-1.5,0,0),(-1.2,0,6.5),0.35); beam((1.5,0,0),(1.2,0,6.5),0.35); beam((-1.6,0,6.4),(4.5,0,6.6),0.32)
    beam((-1.4,0,2.5),(-3.2,0,0),0.25); beam((1.4,0,2.2),(2.6,0,0),0.25); beam((-1.2,0,5.0),(1.0,0,6.4),0.22)
    beam((-0.9,-1.4,0),(-0.9,-1.4,1.8),0.25); beam((0.9,-1.4,0),(0.9,-1.4,1.8),0.25)
    dr=prim("cylinder",radius=0.55,depth=1.6,vertices=32,location=(0,-1.4,1.5),rotation=(0,math.pi/2,0)); applyall(dr); setmat(dr,mw); parts.append(dr)
    for k in range(10): t=prim("torus",major_radius=0.6,minor_radius=0.04,location=(-0.7+k*0.155,-1.4,1.5),rotation=(0,math.pi/2,0)); applyall(t); setmat(t,mi); parts.append(t)
    pul=prim("cylinder",radius=0.3,depth=0.15,vertices=24,location=(3.8,0,6.3),rotation=(math.pi/2,0,0)); applyall(pul); setmat(pul,mi); parts.append(pul)
    c=props.chains([(3.8,0,6.0),(3.85,0.0,2.2)],0.03,mi); parts.append(c)
    c2=props.chains([(0,-1.4,2.05),(3.6,-0.1,6.2)],0.025,mi); parts.append(c2)
    hk=prim("torus",major_radius=0.25,minor_radius=0.05,location=(3.85,0,1.95),rotation=(math.pi/2,0,0)); applyall(hk)
    bm=bmesh.new(); bm.from_mesh(hk.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>1.95 and v.co.x>3.85],context='VERTS'); bm.to_mesh(hk.data); bm.free(); setmat(hk,mi); parts.append(hk)
    # catrame che cola
    for k in range(40):
        p=V((random.uniform(-1.6,4.4),random.uniform(-0.15,0.15),6.45)) if k<25 else V((random.choice([-1.4,1.4]),0,random.uniform(1,6)))
        L=random.uniform(0.3,1.6); tb=Body("tar",res=0.025,thr=0.5)
        for i in range(10): t=i/9; tb.ball(p+V((0,0,-L*t)),0.05*(1-0.6*t)+0.03*(t>0.85))
        o=tb.bake(voxel=0.02,ratio=0.5); setmat(o,mt); parts.append(o)
    o=join(parts); o.name="SM_Argano_Marcio"; bpy.ops.object.shade_smooth()
    export_static(o, OUTM+"/SM_Argano_Marcio.fbx"); print("argano",len(o.data.polygons))
if __name__=="__main__":
    what=sys.argv[-1]
    if what in("all","mouth"): build_mouth()
    if what in("all","winch"): build_winch()
    if what in("all","wall"): build_wall()
