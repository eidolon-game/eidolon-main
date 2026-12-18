"""SCUDO dello Scudiero (SM_Scudo -> /Game/LaGola/Meshes): scudo a mandorla di assi, bordo e umbone di ferro, cinghie,
emblema dipinto della Gilda (una gola stilizzata con denti). Impugnatura all'origine, asse lungo +Z, faccia verso +X (socket hand_l)."""
import sys, math; sys.path.insert(0,'./bl')
from common import *
from mathutils import Vector as V
import bmesh, props

def outline(t, W=0.32, H=0.82):
    """profilo a mandorla: t 0..1 lungo il contorno; parte alta dritta, punta in basso"""
    a=t*math.tau; x=math.sin(a); z=math.cos(a)
    if z<0: x*=1-0.55*(-z)**1.6     # si stringe verso la punta
    return V((0, x*W, (z*0.5+0.12)*H if z>=0 else z*0.62*H+0.12*H))

def build():
    clear()
    wood=mat("M_Scudo_Legno",(0.32,0.2,0.11),0.75); paint=mat("M_Scudo_Vernice",(0.42,0.05,0.05),0.6); iron=mat("M_Scudo_Ferro",(0.2,0.19,0.18),0.4,0.9)
    leather=mat("M_Scudo_Cuoio",(0.25,0.15,0.08),0.8); bone=mat("M_Scudo_Denti",(0.85,0.8,0.68),0.4)
    N=64; pts=[outline(i/N) for i in range(N)]
    # tavola: faccia leggermente bombata verso +X
    bm=bmesh.new(); c=bm.verts.new((0.035,0,0.05)); vs=[bm.verts.new((p.x+0.03*math.cos(p.y*2.5),p.y,p.z)) for p in pts]
    for i in range(N): bm.faces.new((c,vs[i],vs[(i+1)%N]))
    me=bpy.data.meshes.new("tavola"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("tavola",me); bpy.context.collection.objects.link(o)
    sd=o.modifiers.new("s",'SUBSURF'); sd.levels=2; so=o.modifiers.new("so",'SOLIDIFY'); so.thickness=0.025; so.offset=-1; applyall(o)
    # assi: la vernice copre la parte alta, sotto si vede il legno graffiato
    me=o.data; me.materials.append(wood); me.materials.append(paint)
    for p in me.polygons: p.material_index=1 if (p.center.z>0.05 and p.normal.x>0.5 and math.sin(p.center.y*40)>-0.85) else 0
    ps=[o]
    for i in range(N): ps.append(props._cyl(pts[i]+V((0.04,0,0)),pts[(i+1)%N]+V((0.04,0,0)),0.012,6))     # bordo di ferro
    for p in ps[1:]: setmat(p,iron)
    boss=prim("uv_sphere",radius=0.085,location=(0.05,0,0.12),segments=20,ring_count=10); boss.scale=(0.55,1,1); setmat(boss,iron); ps.append(boss)
    for k in range(8):   # chiodi
        a=k/8*math.tau; r=prim("uv_sphere",radius=0.012,location=(0.065,math.sin(a)*0.11,0.12+math.cos(a)*0.11),segments=8,ring_count=6); setmat(r,iron); ps.append(r)
    # emblema: arco di denti attorno all'umbone (la Gola)
    for k in range(9):
        a=math.pi*(0.15+0.7*k/8); p=V((0.07,math.cos(a)*0.2,0.12+math.sin(a)*0.2)); tip=p+V((0.0,-math.cos(a)*0.06,-math.sin(a)*0.06))
        t=props._cone(p,tip,0.018,0,5); setmat(t,bone); ps.append(t)
    # retro: impugnatura e cinghie (l'origine è sull'impugnatura)
    grip=props._cyl(V((-0.04,-0.07,0)),V((-0.04,0.07,0)),0.018,8); setmat(grip,leather); ps.append(grip)
    for z in(-0.18,0.3):
        st=props._box(V((-0.012,0,z)),(0.01,0.5,0.05),bev=0.1); setmat(st,leather); ps.append(st)
    for o_ in ps: active(o_); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    sh=join(ps); sh.name="SM_Scudo"; bpy.ops.object.shade_smooth()
    export_static(sh, OUT+"/Meshes/SM_Scudo.fbx"); print("SCUDO",len(sh.data.polygons))
if __name__=="__main__": build()
