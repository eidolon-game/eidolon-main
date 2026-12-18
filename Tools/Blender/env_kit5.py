"""KIT 5: più arredo per i biomi che ne avevano poco.
LAGO (21-30): Barca_Affondata, Canneto, Pontile_Marcio
CALDERA di fuoco freddo (31-40): Cristalli_Ghiaccio, Esploratore_Congelato, Stalattiti_Ghiaccio
MARE (41-50): Ancora_Gigante, Costole_Balena, Conchiglia_Gigante"""
import sys; sys.path.insert(0,'./bl')
from env_kit2 import *
from env_kit2 import _emissive_cracks
import random

def _plank(a, b, w, t, m, rot_roll=0.0):
    d=(b-a); L=d.length; o=props._box((a+b)/2,(w,L,t),bev=0.08)
    o.rotation_euler=V((0,1,0)).rotation_difference(d.normalized()).to_euler(); o.rotation_euler.rotate_axis('Y',rot_roll); setmat(o,m); return o

# ------------------------------------------------------------------ LAGO
def lago():
    clr(); wood=mat("M_Lago_Legno_Marcio",(0.16,0.12,0.08),0.85); wet=mat("M_Lago_Legno_Bagnato",(0.08,0.07,0.05),0.35); alga=mat("M_Lago_Alghe",(0.07,0.16,0.08),0.7)
    iron=mat("M_Lago_Ferro",(0.18,0.15,0.12),0.6,0.7); lamp=mat("M_Lago_Lanterna",(0.9,0.75,0.4),0.3,0,(1.0,0.7,0.3))
    rng=random.Random(2)
    # barca affondata a metà: scafo a coste, fasciame rotto, inclinata, prua fuori dall'acqua
    ps=[]
    for i in range(9):                                       # costole
        y=-1.6+i*0.4; w=1.0*math.sin(math.pi*(i+0.5)/9)+0.15
        for sx in(1,-1):
            pts=[V((0,y,0.05)),V((sx*w*0.7,y,0.25)),V((sx*w,y,0.75)),V((sx*w*1.05,y,1.05))]
            for a,b in zip(pts,pts[1:]): c=props._cyl(a,b,0.045,6); setmat(c,wet); ps.append(c)
    keel=props._cyl(V((0,-1.9,0.3)),V((0,1.9,0.05)),0.07,8); setmat(keel,wet); ps.append(keel)
    for row in range(5):                                     # fasciame (alcune assi mancano)
        for sx in(1,-1):
            if rng.random()<0.3: continue
            z=0.25+row*0.2; y0=-1.5+rng.uniform(0,0.3); y1=1.5-rng.uniform(0,0.5)
            ws=lambda y: 1.0*math.sin(math.pi*((y+1.6)/3.6))+0.15
            ps.append(_plank(V((sx*ws(y0)*(0.7+0.07*row),y0,z)),V((sx*ws(y1)*(0.7+0.07*row),y1,z)),0.04,0.18,wood))
    pole=props._cyl(V((0,0.2,0.2)),V((0.3,0.1,2.4)),0.06,8); setmat(pole,wood); ps.append(pole)   # albero spezzato
    for k in range(6):
        p=V((rng.uniform(-0.8,0.8),rng.uniform(-1.5,1.5),rng.uniform(0.2,0.9)))
        for i in range(4): s=prim("uv_sphere",radius=0.06*(1-0.15*i),location=p+V((0,0,-0.12*i)),segments=8,ring_count=6); s.scale=(0.5,1,1.6); setmat(s,alga); ps.append(s)
    ln=props._cyl(V((0.3,0.1,2.4)),V((0.3,0.1,2.15)),0.008,4); setmat(ln,iron); ps.append(ln)
    lb=prim("uv_sphere",radius=0.09,location=(0.3,0.1,2.05),segments=12,ring_count=8); setmat(lb,lamp); ps.append(lb)
    for o in ps: o.rotation_euler.rotate_axis('X',0.0)
    g=join(ps); g.rotation_euler=(0.28,0.15,0); applyall(g); g.location.z-=0.35; applyall(g)
    save("Barca_Affondata",[g])
    # canneto: ciuffo di canne con pannocchie scure e foglie piegate
    clr(); reed=mat("M_Lago_Canna",(0.32,0.3,0.16),0.7); top=mat("M_Lago_Pannocchia",(0.18,0.1,0.05),0.8); ps=[]
    for k in range(38):
        a=rng.random()*TAU; r=rng.uniform(0,0.55); p=V((math.cos(a)*r,math.sin(a)*r,0)); h=rng.uniform(1.3,2.4); lean=V((rng.uniform(-0.25,0.25),rng.uniform(-0.25,0.25),0))
        q=p+V((0,0,h))+lean; c=props._cone(p,q,0.012,0.005,5); setmat(c,reed); ps.append(c)
        if k%3==0: t=props._cyl(q-V((0,0,0.05))-lean*0.02,q+V((0,0,0.15)),0.022,6); setmat(t,top); ps.append(t)
        if k%2==0:
            m=p+(q-p)*rng.uniform(0.3,0.6); d=V((math.cos(a),math.sin(a),0.4)).normalized()
            lf=props._cone(m,m+d*rng.uniform(0.4,0.7)+V((0,0,-0.2)),0.025,0.0,3); lf.scale=(1,1,1); setmat(lf,reed); ps.append(lf)
    save("Canneto",ps)
    # pontile marcio: pali storti, assi mancanti, una corda che pende in acqua
    clr(); ps=[]; rope=mat("M_Lago_Corda",(0.35,0.28,0.18),0.9)
    for i in range(5):
        for sx in(-0.75,0.75):
            p=props._cyl(V((sx,i*1.2,-1.2)),V((sx+rng.uniform(-0.08,0.08),i*1.2+rng.uniform(-0.08,0.08),0.55+rng.uniform(-0.1,0.2))),0.09,8); setmat(p,wet); ps.append(p)
    for k in range(22):
        if rng.random()<0.18: continue
        y=-0.3+k*0.24; tilt=rng.uniform(-0.06,0.06) if rng.random()<0.3 else 0
        b=props._box(V((rng.uniform(-0.03,0.03),y,0.45+tilt*3)),(1.8,0.2,0.05),bev=0.1); b.rotation_euler=(tilt,0,rng.uniform(-0.04,0.04)); setmat(b,wood if k%4 else wet); ps.append(b)
    for sx in(-0.82,0.82): rail=props._cyl(V((sx,-0.3,0.48)),V((sx,4.9,0.48)),0.05,6); setmat(rail,wood); ps.append(rail)
    ps.append(props.chains([V((0.75,4.8,0.6)),V((0.85,5.0,0.0)),V((0.8,5.1,-0.8))],0.02,rope))
    save("Pontile_Marcio",ps)

# ------------------------------------------------------------------ CALDERA (fuoco freddo / ghiaccio)
def caldera():
    clr(); ice=mat("M_Caldera_Ghiaccio",(0.65,0.85,0.98),0.05,0,(0.1,0.3,0.5)); deep=mat("M_Caldera_Ghiaccio_Profondo",(0.15,0.35,0.6),0.1,0,(0.05,0.2,0.45))
    rock=mat("M_Caldera_Roccia",(0.18,0.2,0.24),0.8); rng=random.Random(6)
    # cristalli di ghiaccio: grappolo di prismi esagonali su una base di roccia
    ps=[rock2(1.2,1.1,0.5,V((0,0,0.2)),0.06,2.0,3,rock)]
    for k in range(13):
        a=rng.random()*TAU; tilt=rng.uniform(0.0,0.7); d=V((math.cos(a)*math.sin(tilt),math.sin(a)*math.sin(tilt),math.cos(tilt))); L=rng.uniform(0.6,2.2); r=rng.uniform(0.08,0.22)
        b=V((math.cos(a)*rng.uniform(0,0.4),math.sin(a)*rng.uniform(0,0.4),0.35))
        body=props._cyl(b,b+d*L,r,6); setmat(body,ice if k%3 else deep); ps.append(body)
        tip=props._cone(b+d*L,b+d*(L+r*1.6),r,0,6); setmat(tip,ice); ps.append(tip)
    save("Cristalli_Ghiaccio",ps)
    # esploratore congelato: un Discensore vero (corpo MakeHuman in posa), fermo a metà passo con la torcia alzata,
    # preso dal ghiaccio fino alla vita; croste di brina gli salgono addosso
    from humanoid import Humanoid
    from mathutils import Quaternion
    h=Humanoid("Esploratore_tmp",keys={"Maschile":1,"Magro":0.6},skin=(0.5,0.58,0.65))
    cloth=h.mat("mantello",(0.17,0.16,0.18),0.85)
    h.wear([dict(name="Giubba",regions=["torso","upperarm","pelvis","thigh"],thick=0.015,zmin=0.55,zmax=1.55,m=cloth)])
    rig=h.rig
    pose={"upperarm01.R":[((1,0,0),-2.3)],"lowerarm01.R":[((1,0,0),-0.5)],"upperarm01.L":[((1,0,0),-0.9),((0,1,0),0.3)],"lowerarm01.L":[((1,0,0),-0.7)],
          "upperleg01.L":[((1,0,0),-0.45)],"lowerleg01.L":[((1,0,0),0.35)],"upperleg01.R":[((1,0,0),0.3)],"lowerleg01.R":[((1,0,0),0.55)],"foot.R":[((1,0,0),-0.3)],
          "spine02":[((1,0,0),0.12)],"head":[((1,0,0),-0.25)],"neck01":[((1,0,0),-0.1)]}
    for pb in rig.pose.bones:
        q=Quaternion()
        for ax,ang in pose.get(pb.name,[]):
            R=rig.data.bones[pb.name].matrix_local.to_3x3().to_quaternion(); q=(R.inverted()@Quaternion(V(ax),ang)@R)@q
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=q
    bpy.context.view_layer.update()
    hand=rig.matrix_world@rig.pose.bones["hand_r"].tail
    parts=[]
    for o in [h.mesh]+list(getattr(h,"garments",[]) or []):
        if not any(m.type=='ARMATURE' for m in o.modifiers): mm=o.modifiers.new("Armature",'ARMATURE'); mm.object=rig
        active(o)
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        o.parent=None; parts.append(o)
    for o in [x for x in bpy.data.objects if x.type=='MESH' and x not in parts]: bpy.data.objects.remove(o)
    bpy.data.objects.remove(rig)
    for mt in list(h.mesh.data.materials): pass
    ice=mat("M_Caldera_Ghiaccio",(0.65,0.85,0.98),0.05,0,(0.1,0.3,0.5)); deep=mat("M_Caldera_Ghiaccio_Profondo",(0.15,0.35,0.6),0.1,0,(0.05,0.2,0.45))
    rock=mat("M_Caldera_Roccia",(0.18,0.2,0.24),0.8); torch=mat("M_Caldera_Torcia",(0.25,0.18,0.1),0.8); flame=mat("M_Caldera_Fiamma_Ferma",(0.6,0.85,1.0),0.2,0,(0.4,0.8,1.0))
    tr=props._cyl(hand+V((0,0,-0.15)),hand+V((0.03,-0.05,0.45)),0.025,6); setmat(tr,torch)
    fl=prim("uv_sphere",radius=0.07,location=hand+V((0.04,-0.06,0.58)),segments=10,ring_count=8); fl.scale=(1,1,2.0); setmat(fl,flame)
    blk=rock2(1.0,0.9,0.85,V((0,0,0.38)),0.09,1.6,11,ice,vox=0.05,ratio=0.35)
    ps=parts+[tr,fl,blk]
    zs=[(o.matrix_world@v.co) for o in parts for v in list(o.data.vertices)[::37]]
    for k in range(26):                                            # croste di brina sul corpo (sopra il blocco)
        p=rng.choice([q for q in zs if 0.85<q.z<1.7])
        cr=prim("ico_sphere",radius=rng.uniform(0.03,0.07),subdivisions=1,location=p); cr.scale=(1,0.7,1.5); setmat(cr,ice); ps.append(cr)
    for k in range(9):
        a=rng.random()*TAU; b=V((math.cos(a)*0.55,math.sin(a)*0.5,0.2)); d=V((math.cos(a)*0.4,math.sin(a)*0.4,1)).normalized()
        c=props._cone(b,b+d*rng.uniform(0.4,1.1),rng.uniform(0.06,0.12),0,6); setmat(c,deep if k%2 else ice); ps.append(c)
    save("Esploratore_Congelato",ps)
    clr(); rock=mat("M_Caldera_Roccia",(0.18,0.2,0.24),0.8)
    # stalattiti di ghiaccio: grappolo che pende dal soffitto (pivot in alto)
    clr(); ps=[rock2(1.4,1.2,0.35,V((0,0,-0.1)),0.05,2.0,8,rock)]
    for k in range(18):
        a=rng.random()*TAU; r=rng.uniform(0,0.55); p=V((math.cos(a)*r,math.sin(a)*r,-0.2)); L=rng.uniform(0.5,2.4)
        c=props._cone(p,p+V((rng.uniform(-0.05,0.05),rng.uniform(-0.05,0.05),-L)),rng.uniform(0.06,0.16),0.0,7); setmat(c,ice if k%4 else deep); ps.append(c)
    save("Stalattiti_Ghiaccio",ps)

# ------------------------------------------------------------------ MARE
def mare():
    clr(); iron=mat("M_Mare_Ferro",(0.2,0.14,0.1),0.7,0.6); rust=mat("M_Mare_Ruggine",(0.45,0.2,0.08),0.85,0.3); barn=mat("M_Mare_Cirripedi",(0.6,0.58,0.5),0.9)
    bone=mat("M_Mare_Osso",(0.78,0.74,0.62),0.65); alga=mat("M_Mare_Alghe",(0.06,0.18,0.12),0.7); shell=mat("M_Mare_Conchiglia",(0.85,0.72,0.62),0.35)
    nacre=mat("M_Mare_Madreperla",(0.85,0.8,0.9),0.1,0.4,(0.15,0.1,0.2)); rng=random.Random(9)
    # ancora gigante conficcata di sbieco, con catena
    ps=[props._cyl(V((0,0,0)),V((0,0,3.2)),0.14,10)]
    ring=prim("torus",major_radius=0.32,minor_radius=0.07,location=(0,0,3.45),rotation=(math.pi/2,0,0)); ps.append(ring)
    stock=props._cyl(V((-1.0,0,2.8)),V((1.0,0,2.8)),0.09,8); ps.append(stock)
    for sx in(1,-1):
        pts=[V((0,0,0.1))]+[V((sx*1.3*math.sin(t*1.6),0,0.1+1.3*(1-math.cos(t*1.6)))) for t in (0.25,0.5,0.75,1.0)]
        for a,b in zip(pts,pts[1:]): ps.append(props._cyl(a,b,0.12,8))
        fl=props._cone(pts[-1],pts[-1]+V((sx*0.25,0,0.55)),0.32,0.0,4); fl.scale=(1,0.35,1); ps.append(fl)
    for o in ps: setmat(o,iron)
    for k in range(30):
        o=rng.choice(ps[:1]+ps[3:]); p=V((rng.uniform(-0.12,0.12),rng.uniform(-0.12,0.12),rng.uniform(0.2,2.6)))
        b=prim("cone",radius1=0.05,radius2=0.02,depth=0.05,vertices=6,location=p); setmat(b,barn); ps.append(b)
    ps.append(props.chains([V((0,0,3.45)),V((0.6,0.3,3.0)),V((1.4,0.6,1.2)),V((1.9,0.8,0.0))],0.06,rust))
    a=join(ps); a.rotation_euler=(0,0.35,0.2); applyall(a); a.location.z-=0.6; applyall(a)
    save("Ancora_Gigante",[a])
    # costole di balena: arco di costole che spuntano dalla sabbia, alghe appese
    clr(); ps=[]
    for i in range(7):
        y=i*1.1; h=3.2*math.sin(math.pi*(i+1)/8)+0.6
        for sx in(1,-1):
            pts=[V((sx*1.8,y,-0.3)),V((sx*1.95,y,h*0.5)),V((sx*1.3,y,h*0.9)),V((sx*0.35,y,h))]
            for j,(a,b) in enumerate(zip(pts,pts[1:])): c=props._cone(a,b,0.17-0.04*j,0.13-0.04*j,8); setmat(c,bone); ps.append(c)
            if rng.random()<0.6:
                p=pts[2]
                for k in range(5): s=prim("uv_sphere",radius=0.06,location=p+V((0,0,-0.18*k)),segments=8,ring_count=6); s.scale=(0.6,1,1.8); setmat(s,alga); ps.append(s)
    vert=props._cyl(V((0,-0.6,-0.2)),V((0,7.4,-0.2)),0.28,10); setmat(vert,bone); ps.append(vert)
    for i in range(14): v=props._cyl(V((0,-0.4+i*0.55,-0.2)),V((0,-0.4+i*0.55,0.35)),0.12,6); setmat(v,bone); ps.append(v)
    save("Costole_Balena",ps)
    # conchiglia gigante socchiusa, perla che brilla dentro
    clr(); ps=[]
    for half,(rx,z0) in enumerate(((0.0,0.0),(-0.5,0.05))):
        me=bpy.data.meshes.new("valva"); vs=[]; fs=[]; N=24; M=10
        for i in range(N+1):
            a=math.pi*0.1+math.pi*0.8*i/N
            for j in range(M+1):
                t=j/M; r=1.6*t; rib=0.06*abs(math.sin(i*1.5))*t
                vs.append((math.cos(a)*r,math.sin(a)*r*0.9-0.6,(0.45+rib)*math.sin(t*math.pi*0.9)*(1 if half==0 else -0.8)))
        for i in range(N):
            for j in range(M): k=i*(M+1)+j; fs.append((k,k+1,k+M+2,k+M+1))
        me.from_pydata(vs,[],fs); o=bpy.data.objects.new("valva",me); bpy.context.collection.objects.link(o)
        so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=0.05; applyall(o)
        o.rotation_euler=(rx if half else 0.0,0,0); o.location.z=0.5+z0; applyall(o); setmat(o,shell); ps.append(o)
    inner=prim("uv_sphere",radius=0.95,location=(0,0.25,0.5),segments=20,ring_count=10); inner.scale=(1.3,0.9,0.25); setmat(inner,nacre); ps.append(inner)
    pearl=prim("uv_sphere",radius=0.22,location=(0,0.35,0.72),segments=20,ring_count=12); setmat(pearl,mat("M_Mare_Perla",(0.95,0.93,1.0),0.05,0,(0.7,0.7,0.9))); ps.append(pearl)
    save("Conchiglia_Gigante",ps)

if __name__=="__main__":
    w=sys.argv[-1]; clear()
    if w in("all","lago"): lago()
    if w in("all","caldera"): caldera()
    if w in("all","mare"): mare()
