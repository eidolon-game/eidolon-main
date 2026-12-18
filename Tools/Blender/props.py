import sys; sys.path.insert(0,'./bl')
from common import *
def _cyl(a,b,r,v=12):
    a=V(a);b=V(b);d=b-a;o=prim("cylinder",radius=r,depth=d.length,vertices=v,location=(a+b)/2); o.rotation_euler=V((0,0,1)).rotation_difference(d.normalized()).to_euler(); applyall(o); return o
def _box(c,s,rot=(0,0,0),bev=0.2):
    o=prim("cube",size=1,location=c,rotation=rot); o.scale=s; applyall(o)
    if bev: b=o.modifiers.new("b",'BEVEL'); b.width=min(s)*bev; b.segments=2; applyall(o)
    return o
def _cone(a,b,r1,r2=0,v=12):
    a=V(a);b=V(b);d=b-a;o=prim("cone",radius1=r1,radius2=r2,depth=d.length,vertices=v,location=(a+b)/2); o.rotation_euler=V((0,0,1)).rotation_difference(d.normalized()).to_euler(); applyall(o); return o
def grip_frame(h, side="r"):
    """punto di presa e direzione 'verso l'alto' dell'arma nella mano (A-pose)"""
    b=h.rig.data.bones["hand_"+side]; p=b.head_local.lerp(b.tail_local,0.55)
    return p
def pickaxe(p, L=0.9, m_wood=None, m_iron=None):
    h=_cyl(p+V((0,0,-0.15*L)),p+V((0,0,0.85*L)),0.018); h.data.materials.append(m_wood)
    hd=_cone(p+V((0,0.0,0.8*L)),p+V((0,-0.3*L,0.72*L)),0.03,0.004,8); hd2=_cone(p+V((0,0.0,0.8*L)),p+V((0,0.22*L,0.76*L)),0.028,0.006,8)
    for x in (hd,hd2): x.data.materials.append(m_iron)
    return join([h,hd,hd2])
def pike(p, L=2.2, m_wood=None, m_iron=None):
    s=_cyl(p+V((0,0,-0.6)),p+V((0,0,L-0.6)),0.02); s.data.materials.append(m_wood)
    t=_cone(p+V((0,0,L-0.6)),p+V((0,0,L-0.15)),0.05,0.0,4); t.scale=(1,0.3,1); applyall(t); t.data.materials.append(m_iron)
    ax=_box(p+V((0,-0.09,L-0.72)),(0.012,0.16,0.14)); ax.data.materials.append(m_iron)
    hook=_cone(p+V((0,0.02,L-0.72)),p+V((0,0.14,L-0.62)),0.02,0,6); hook.data.materials.append(m_iron)
    return join([s,t,ax,hook])
def sword(p, L=0.85, m_iron=None, m_leather=None, wide=1.0):
    bl=_box(p+V((0,0,0.12+L*0.5)),(0.008,0.05*wide,L),bev=0.0)
    bm=bmesh.new(); bm.from_mesh(bl.data)
    for v in bm.verts:
        if v.co.z>p.z+0.12+L*0.85: v.co.y*=0.15
    bm.to_mesh(bl.data); bm.free(); bl.data.materials.append(m_iron)
    g=_box(p+V((0,0,0.11)),(0.03,0.2*wide,0.025)); g.data.materials.append(m_iron)
    hd=_cyl(p+V((0,0,-0.1)),p+V((0,0,0.1)),0.016); hd.data.materials.append(m_leather)
    pm=prim("uv_sphere",radius=0.025,location=p+V((0,0,-0.11)),segments=12,ring_count=6); pm.data.materials.append(m_iron)
    return join([bl,g,hd,pm])
def shield(c, r=0.32, m_wood=None, m_iron=None, normal=(1,0,0)):
    d=prim("cylinder",radius=r,depth=0.035,vertices=28,location=c); d.rotation_euler=V((0,0,1)).rotation_difference(V(normal)).to_euler(); applyall(d); d.data.materials.append(m_wood)
    b=prim("uv_sphere",radius=r*0.25,location=V(c)+V(normal)*0.02,segments=16,ring_count=8); b.scale=(1,1,1); applyall(b); b.data.materials.append(m_iron)
    rim=prim("torus",major_radius=r,minor_radius=0.012,location=c); rim.rotation_euler=V((0,0,1)).rotation_difference(V(normal)).to_euler(); applyall(rim); rim.data.materials.append(m_iron)
    return join([d,b,rim])
def bone_club(p, L=0.8, m_bone=None, m_iron=None):
    import humanoid
    s=humanoid.bone_mesh(p+V((0,0,-0.1)),p+V((0,0,L)),0.03,knob=2.2); s.data.materials.clear(); s.data.materials.append(m_bone)
    parts=[s]
    for k in range(6):
        a=k*1.05; q=p+V((math.cos(a)*0.07,math.sin(a)*0.07,L*0.85)); n=_cone(q,q+V((math.cos(a)*0.08,math.sin(a)*0.08,0.02)),0.012,0,6); n.data.materials.append(m_iron); parts.append(n)
    return join(parts)
def crown_nails(c, r=0.11, m_iron=None, n=12):
    ring=prim("torus",major_radius=r,minor_radius=0.012,location=c); applyall(ring); ring.data.materials.append(m_iron); ps=[ring]
    for k in range(n):
        a=k/n*6.2832; q=V(c)+V((math.cos(a)*r,math.sin(a)*r,0)); x=_cone(q,q+V((math.cos(a)*0.02,math.sin(a)*0.02,0.09+0.03*(k%2))),0.008,0.002,5); x.data.materials.append(m_iron); ps.append(x)
    return join(ps)
def helmet(c, r=0.13, m_iron=None, nasal=True, horns=False):
    hb=prim("uv_sphere",radius=r,location=c,segments=24,ring_count=12); hb.scale=(0.95,1.05,0.9); applyall(hb)
    bm=bmesh.new(); bm.from_mesh(hb.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-r*0.1],context="VERTS"); bm.to_mesh(hb.data); bm.free()
    so=hb.modifiers.new("s",'SOLIDIFY'); so.thickness=0.01; applyall(hb); hb.data.materials.append(m_iron); ps=[hb]
    if nasal: n=_box(V(c)+V((0,-r*0.95,-r*0.25)),(0.015,0.01,r*0.7)); n.data.materials.append(m_iron); ps.append(n)
    if horns:
        for sx in(1,-1): x=_cone(V(c)+V((sx*r*0.8,0,r*0.2)),V(c)+V((sx*r*1.8,0.05,r*1.3)),0.03,0.003,8); x.data.materials.append(m_iron); ps.append(x)
    return join(ps)
def banner(p, H=2.4, m_wood=None, m_cloth=None):
    s=_cyl(p+V((0,0,-0.6)),p+V((0,0,H-0.6)),0.018); s.data.materials.append(m_wood)
    cb=_cyl(p+V((-0.02,0,H-0.7)),p+V((0.5,0,H-0.7)),0.012); cb.data.materials.append(m_wood)
    me=bpy.data.meshes.new("cl"); pts=[p+V((0,0,H-0.7)),p+V((0.5,0,H-0.7)),p+V((0.45,0.03,H-1.5)),p+V((0.05,-0.02,H-1.45))]
    me.from_pydata(pts,[],[[0,1,2,3]]); ob=bpy.data.objects.new("cl",me); bpy.context.collection.objects.link(ob); ss=ob.modifiers.new("ss",'SUBSURF'); ss.levels=3; so=ob.modifiers.new("so",'SOLIDIFY'); so.thickness=0.006; applyall(ob)
    for v in ob.data.vertices: v.co.y+=0.03*math.sin(v.co.z*9)+0.02*math.sin(v.co.x*12)
    ob.data.materials.append(m_cloth)
    return join([s,cb,ob])
def chains(pts, r=0.012, m_iron=None):
    ls=[]
    for i in range(len(pts)-1):
        a=V(pts[i]);b=V(pts[i+1]); d=(b-a).normalized(); n=max(1,int((b-a).length/(r*3.2)))
        for k in range(n):   # maglie ovali NEL piano della catena, alternate di 90 gradi attorno alla direzione: si incastrano
            q=a.lerp(b,(k+0.5)/n); t=prim("torus",major_radius=r*1.6,minor_radius=r*0.5,major_segments=12,minor_segments=6,location=(0,0,0))
            t.scale=(1.0,1.45,1.0); applyall(t)                      # ovale lungo Y
            rot=V((0,1,0)).rotation_difference(d)                    # Y del toro -> direzione della catena
            from mathutils import Quaternion as _Q
            if k%2: rot=_Q(d,1.5708)@rot
            t.rotation_mode='QUATERNION'; t.rotation_quaternion=rot; t.location=q; applyall(t); t.data.materials.append(m_iron); ls.append(t)
    return join(ls)
def skull_necklace(c, R=0.16, m_bone=None, n=7):
    ps=[]
    for k in range(n):
        a=math.pi*(0.15+0.7*k/(n-1)); q=V(c)+V((math.cos(a)*R,-math.sin(a)*R*0.8,-0.05*math.sin(a)))
        s=prim("uv_sphere",radius=0.028,location=q,segments=10,ring_count=6); s.scale=(0.9,1,1.05); applyall(s); s.data.materials.append(m_bone); ps.append(s)
    return join(ps)
def lantern(p, m_iron=None, m_glow=None):
    f=_box(p,(0.08,0.08,0.12),bev=0.1); f.data.materials.append(m_iron)
    g=prim("uv_sphere",radius=0.035,location=p,segments=10,ring_count=6); g.data.materials.append(m_glow)
    hk=_cyl(p+V((0,0,0.06)),p+V((0,0,0.12)),0.004); hk.data.materials.append(m_iron)
    return join([f,g,hk])
