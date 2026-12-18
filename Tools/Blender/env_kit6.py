"""KIT 6: il fondo. VENTRE (81-90) e LA BOCCA (91-100) erano quasi vuoti.
VENTRE: Villi (prato di villi intestinali), Pozza_Acida (ossa che si sciolgono in una pozza verde), Cuore_nel_Muro (cuore che pulsa incastrato in una parete)
BOCCA: Ugola (pende dal soffitto), Dente_Cariato (molare gigante marcio con la radice esposta), Inghiottiti (discensori incastrati nella gengiva), Fili_di_Saliva (pendono)"""
import sys; sys.path.insert(0,'./bl')
from env_kit2 import *
import random

def _flesh():
    return dict(fl=mat("M_Ventre_Carne",(0.45,0.15,0.17),0.35), vn=mat("M_Ventre_Vena",(0.3,0.02,0.06),0.3,0,(0.4,0.0,0.05)),
                bf=mat("M_Bocca_Carne",(0.45,0.12,0.12),0.35), bv=mat("M_Bocca_Vene",(0.25,0.03,0.06),0.4,0,(0.25,0.0,0.02)), th=mat("M_Bocca_Dente",(0.85,0.8,0.68),0.35))

def _vein(pts, r, m):
    out=[]
    for a,b in zip(pts,pts[1:]): c=props._cyl(a,b,r,6); setmat(c,m); out.append(c)
    return out

def ventre():
    M=_flesh(); rng=random.Random(4)
    # prato di villi: dita di carne umide che ondeggiano (il vento qui è un respiro)
    clr(); tip=mat("M_Ventre_Villo_Punta",(0.7,0.3,0.3),0.2,0,(0.25,0.03,0.03)); ps=[]
    base=prim("cylinder",radius=1.3,depth=0.15,vertices=24,location=(0,0,0.0)); setmat(base,M["fl"]); ps.append(base)
    for k in range(70):
        a=rng.random()*TAU; r=1.2*math.sqrt(rng.random()); p=V((math.cos(a)*r,math.sin(a)*r,0.05)); h=rng.uniform(0.35,1.0); bend=V((rng.uniform(-0.15,0.15),rng.uniform(-0.15,0.15),0))
        b=Body("v",res=0.02,thr=0.5)
        for i in range(22): t=i/21; b.ball(p+V((0,0,h*t))+bend*t*t,0.08*(1-0.25*t)+0.02)
        o=b.bake(voxel=0.02,ratio=0.4); setmat(o,M["fl"]); ps.append(o)
        if k%3==0: s=prim("uv_sphere",radius=0.05,location=p+V((0,0,h))+bend,segments=8,ring_count=6); setmat(s,tip); ps.append(s)
        if k>55: break
    save("Villi",ps)
    # pozza acida: ossa e un elmo che si sciolgono in un liquido verde che brilla
    clr(); acid=mat("M_Ventre_Acido",(0.45,0.8,0.15),0.05,0,(0.35,0.8,0.1)); bone=mat("M_Ventre_Osso_Sciolto",(0.75,0.72,0.55),0.5); iron=mat("M_Ventre_Ferro_Corroso",(0.25,0.28,0.18),0.6,0.6)
    ps=[]; rim=prim("torus",major_radius=1.25,minor_radius=0.18,location=(0,0,0.05)); rim.scale=(1,0.8,0.6); setmat(rim,M["fl"]); ps.append(rim)
    pool=prim("cylinder",radius=1.2,depth=0.04,vertices=28,location=(0,0,0.08)); pool.scale=(1,0.8,1); setmat(pool,acid); ps.append(pool)
    for k in range(9):
        a=rng.random()*TAU; r=rng.uniform(0.1,0.8); p=V((math.cos(a)*r,math.sin(a)*r*0.8,0.1)); d=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(0.0,0.4))).normalized()
        c=props._cyl(p-d*0.25,p+d*0.25,0.035,6); setmat(c,bone); ps.append(c)
        for e in(p-d*0.25,p+d*0.25): s=prim("uv_sphere",radius=0.055,location=e,segments=8,ring_count=6); setmat(s,bone); ps.append(s)
    sk=prim("uv_sphere",radius=0.13,location=(0.35,-0.2,0.16),segments=14,ring_count=8); sk.scale=(1,1.15,0.9); setmat(sk,bone); ps.append(sk)
    hm=prim("uv_sphere",radius=0.2,location=(-0.4,0.25,0.12),segments=16,ring_count=8); bm=bmesh.new(); bm.from_mesh(hm.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-0.02],context='VERTS'); bm.to_mesh(hm.data); bm.free()
    so=hm.modifiers.new("s",'SOLIDIFY'); so.thickness=0.015; hm.rotation_euler=(0.6,0.3,0); setmat(hm,iron); ps.append(hm)
    for k in range(10): b=prim("uv_sphere",radius=rng.uniform(0.03,0.08),location=(rng.uniform(-0.9,0.9),rng.uniform(-0.7,0.7),0.11),segments=10,ring_count=6); b.scale=(1,1,0.6); setmat(b,acid); ps.append(b)   # bolle
    save("Pozza_Acida",ps)
    # cuore nel muro: un cuore enorme incastrato in una parete di carne, arterie che entrano nella roccia
    clr(); heart=mat("M_Ventre_Cuore",(0.5,0.05,0.07),0.25,0,(0.5,0.02,0.03)); fat=mat("M_Ventre_Grasso",(0.85,0.75,0.45),0.4); ps=[]
    wall=rock2(2.6,0.6,3.2,V((0,0.3,1.6)),0.08,1.2,21,M["fl"]); ps.append(wall)
    b=Body("h",res=0.03,thr=0.5); b.ball(V((0,-0.25,1.7)),0.55,(1.0,0.85,1.15)); b.ball(V((0.25,-0.3,1.35)),0.4); b.ball(V((-0.2,-0.2,2.05)),0.32)
    o=b.bake(voxel=0.025,ratio=0.5); setmat(o,heart); ps.append(o)
    for sx,col in ((1,M["vn"]),(-1,M["vn"]),(0.3,heart)):
        ps+=_vein([V((sx*0.25,-0.3,2.15)),V((sx*0.45,-0.25,2.6)),V((sx*0.9,0.0,2.9)),V((sx*1.3,0.2,3.0))],0.11,col)
    for k in range(6): s=prim("uv_sphere",radius=rng.uniform(0.08,0.15),location=(rng.uniform(-0.4,0.4),-0.55,rng.uniform(1.3,2.1)),segments=10,ring_count=6); setmat(s,fat); ps.append(s)
    for k in range(10):
        a=rng.random()*TAU; p=V((math.cos(a)*0.6,-0.35,1.7+math.sin(a)*0.75)); ps+=_vein([p,p+V((math.cos(a)*0.6,0.2,math.sin(a)*0.5)),p+V((math.cos(a)*1.1,0.3,math.sin(a)*0.9))],0.03,M["vn"])
    save("Cuore_nel_Muro",ps)

def bocca():
    M=_flesh(); rng=random.Random(8)
    # ugola: pende dal soffitto (pivot in alto), lucida di saliva
    clr(); sal=mat("M_Bocca_Saliva",(0.85,0.8,0.75),0.02,0,(0.08,0.06,0.05)); ps=[]
    b=Body("u",res=0.03,thr=0.5)
    for i in range(12): t=i/11; b.ball(V((0.06*math.sin(t*3),0,-0.2-2.6*t)),0.45-0.25*t+0.25*max(0,t-0.75)*4*(1-t)*3)
    b.ball(V((0.0,0,-2.8)),0.38)
    o=b.bake(voxel=0.03,ratio=0.5); setmat(o,M["bf"]); ps.append(o)
    for k in range(5): d=prim("uv_sphere",radius=0.05,location=(rng.uniform(-0.15,0.15),rng.uniform(-0.15,0.15),-3.15-0.15*k),segments=8,ring_count=6); d.scale=(1,1,1.6); setmat(d,sal); ps.append(d)   # goccia che cola
    save("Ugola",ps)
    # dente cariato: molare grande come una casa, smalto rotto, carie nera, radici che affondano nella gengiva
    clr(); rot=mat("M_Bocca_Carie",(0.08,0.06,0.04),0.6); gum=mat("M_Bocca_Gengiva",(0.6,0.22,0.24),0.3); ps=[]
    b=Body("t",res=0.04,thr=0.5)
    for sx in(1,-1):
        for sy in(1,-1): b.ball(V((sx*0.42,sy*0.38,2.35)),0.6); b.ball(V((sx*0.35,sy*0.32,1.5)),0.75)
    b.ball(V((0,0,1.85)),1.05,(1.15,1.05,1.05)); b.ball(V((0,0,1.2)),0.85,(1.1,1.0,0.8))
    for sx in(1,-1): b.ball(V((sx*0.6,0,0.6)),0.45,(0.8,1.4,1)); b.ball(V((sx*0.75,0,-0.1)),0.3,(0.8,1.2,1))   # radici
    o=b.bake(voxel=0.035,ratio=0.45); setmat(o,M["th"]); _emissive_cracks_dark(o,rot); ps.append(o)
    g=rock2(2.6,2.4,0.7,V((0,0,0.35)),0.06,1.4,31,gum); ps.append(g)
    hole=prim("uv_sphere",radius=0.35,location=(0.3,-0.55,2.4),segments=14,ring_count=8); hole.scale=(1,0.5,0.8); setmat(hole,rot); ps.append(hole)
    save("Dente_Cariato",ps)
    # inghiottiti: tre discensori incastrati nella gengiva fino al petto, braccia alzate, uno ancora con la spada
    clr(); from humanoid import Humanoid
    from mathutils import Quaternion
    parts=[]
    for n,(ox,oy,yaw,armL,armR,sink) in enumerate(((0,0,0.2,-2.6,-2.2,0.45),(1.1,0.5,-0.6,-1.2,-2.8,0.6),(-1.0,0.4,0.9,-2.9,-0.6,0.75))):
        import mh_body
        if n==1:   # dal secondo corpo in poi non azzerare la scena (cancellerebbe i corpi già fatti)
            _orig=mh_body.build; mh_body.build=lambda *a,**k: _orig(*a,**dict(k,reset=False))
        h=Humanoid(f"Ingh_{n}",keys={"Maschile":1,"Magro":0.8},skin=(0.42,0.36,0.33))
        cl=h.mat("stracci",(0.12,0.11,0.1),0.9); h.wear([dict(name="Stracci",regions=["torso","upperarm","pelvis","thigh"],thick=0.015,zmin=0.5,zmax=1.55,m=cl)])
        rig=h.rig; pose={"upperarm01.L":[((1,0,0),armL)],"upperarm01.R":[((1,0,0),armR)],"lowerarm01.L":[((1,0,0),-0.4)],"lowerarm01.R":[((1,0,0),-0.5)],"head":[((1,0,0),-0.35)],"spine02":[((1,0,0),-0.15)]}
        for pb in rig.pose.bones:
            q=Quaternion()
            for ax,ang in pose.get(pb.name,[]): R=rig.data.bones[pb.name].matrix_local.to_3x3().to_quaternion(); q=(R.inverted()@Quaternion(V(ax),ang)@R)@q
            pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=q
        bpy.context.view_layer.update(); hand=rig.matrix_world@rig.pose.bones["hand_r"].tail
        objs=[h.mesh]+list(getattr(h,"garments",[]) or [])
        for o in objs:
            if not any(m.type=='ARMATURE' for m in o.modifiers): mm=o.modifiers.new("Armature",'ARMATURE'); mm.object=rig
            active(o)
            for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
            o.parent=None
        if n==0:
            sw=props._box(hand+V((0,0,0.5)),(0.05,0.012,0.9),bev=0.2); setmat(sw,mat("M_Bocca_Spada",(0.5,0.5,0.52),0.3,0.9)); objs.append(sw)
        for o in objs:
            o.name=f"ingh_{n}_{o.name}"; o.rotation_euler=(0,0,yaw); o.location=(ox,oy,-sink); applyall(o)
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<0.15],context='VERTS'); bm.to_mesh(o.data); bm.free()   # sotto la gengiva non c'è niente
            if len(o.data.vertices): parts.append(o)
            else: bpy.data.objects.remove(o)
        for o in [x for x in bpy.data.objects if x.type=='MESH' and x not in parts]: bpy.data.objects.remove(o)
        bpy.data.objects.remove(rig)
    if "_orig" in dir(): pass
    M=_flesh()
    gum=mat("M_Bocca_Gengiva",(0.6,0.22,0.24),0.3); g=rock2(3.6,2.6,0.8,V((0,0.2,0.2)),0.07,1.4,41,gum); parts.append(g)
    for k in range(8): a=rng.random()*TAU; parts+=_vein([V((math.cos(a)*0.5,math.sin(a)*0.4,0.55)),V((math.cos(a)*1.2,math.sin(a)*0.9,0.6)),V((math.cos(a)*1.7,math.sin(a)*1.2,0.45))],0.04,M["bv"])
    save("Inghiottiti",parts)
    # fili di saliva che pendono dal palato (pivot in alto)
    clr(); sal=mat("M_Bocca_Saliva",(0.85,0.8,0.75),0.02,0,(0.08,0.06,0.05)); ps=[]
    for k in range(9):
        p=V((rng.uniform(-1,1),rng.uniform(-1,1),0)); L=rng.uniform(1.2,3.2)
        pts=[p+V((0.06*math.sin(t*5+k),0.04*math.cos(t*4+k),-L*t)) for t in [i/10 for i in range(11)]]
        for i,(a,b_) in enumerate(zip(pts,pts[1:])): c=props._cone(a,b_,0.035-0.002*i,0.033-0.002*i,8); setmat(c,sal); ps.append(c)
        d=prim("uv_sphere",radius=0.07,location=pts[-1]+V((0,0,-0.06)),segments=12,ring_count=8); d.scale=(1,1,1.5); setmat(d,sal); ps.append(d)   # goccia in fondo
    pal=rock2(2.4,2.4,0.3,V((0,0,0.15)),0.05,1.6,51,M["bf"]); ps.append(pal)
    save("Fili_di_Saliva",ps)

def _emissive_cracks_dark(o, m_crack, sc=1.6, th=0.05):
    """carie: macchie nere sullo smalto"""
    _n=noise
    me=o.data; me.materials.append(m_crack); idx=len(me.materials)-1
    for p in me.polygons:
        if abs(_n.noise(p.center*sc))<th or p.center.z>2.6 and abs(_n.noise(p.center*sc*2))<0.25: p.material_index=idx

if __name__=="__main__":
    w=sys.argv[-1]; clear()
    if w in("all","ventre"): ventre()
    if w in("all","bocca"): bocca()
