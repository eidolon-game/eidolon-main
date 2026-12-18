"""Errante_Citta (gli Erranti in piazza: gente svuotata dal Grigiore, ferma, curva, che fissa il vuoto) e Fonte_Benedetta (dungeon)."""
import sys, math, random; sys.path.insert(0,'./bl')
import bpy, bmesh
from mathutils import Vector as V, Quaternion
import props

def errante():
    from humanoid import Humanoid
    from common import mat, setmat, prim, join, export_static, applyall, active, OUT
    h=Humanoid("Errante_tmp",keys={"Magro":1.2,"Viso_Vecchio":0.6},skin=(0.55,0.55,0.56))
    sh=h.mat("sudario",(0.42,0.42,0.44),0.95)
    h.wear([dict(name="Sudario",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf"],thick=0.02,zmin=0.15,m=sh)])
    rig=h.rig
    pose={"spine02":[((1,0,0),0.25)],"spine03":[((1,0,0),0.1)],"neck01":[((1,0,0),0.35)],"head":[((1,0,0),0.35),((0,0,1),0.2)],
          "upperarm01.L":[((0,1,0),0.65)],"upperarm01.R":[((0,1,0),-0.65)],"lowerarm01.L":[((1,0,0),-0.15)],"lowerarm01.R":[((1,0,0),-0.1)],
          "upperleg01.L":[((1,0,0),-0.08)],"lowerleg01.L":[((1,0,0),0.12)]}
    for pb in rig.pose.bones:
        q=Quaternion()
        for ax,ang in pose.get(pb.name,[]):
            R=rig.data.bones[pb.name].matrix_local.to_3x3().to_quaternion(); q=(R.inverted()@Quaternion(V(ax),ang)@R)@q
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=q
    bpy.context.view_layer.update()
    hd=rig.matrix_world@rig.pose.bones["head"].head; hdt=rig.matrix_world@rig.pose.bones["head"].tail
    parts=[]
    for o in [h.mesh]+list(getattr(h,"garments",[]) or []):
        if not any(m.type=='ARMATURE' for m in o.modifiers): mm=o.modifiers.new("Armature",'ARMATURE'); mm.object=rig
        active(o)
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        o.parent=None; parts.append(o)
    for o in [x for x in bpy.data.objects if x.type=='MESH' and x not in parts]: bpy.data.objects.remove(o)
    bpy.data.objects.remove(rig)
    ey=mat("M_Errante_Occhi",(0.55,0.6,0.75),0.1,0,(0.35,0.4,0.6)); hood=mat("M_Errante_Cappuccio",(0.36,0.36,0.38),0.95)
    c=hd.lerp(hdt,0.5); fwd=V((0,-1,0))
    pass
    o=join(parts); o.name="SM_Errante_Citta"; bpy.ops.object.shade_smooth()
    export_static(o,OUT+"/Meshes/SM_Errante_Citta.fbx"); print("ERR",len(o.data.polygons))

def fonte():
    from env_kit2 import clear, rock_block, mat, setmat, prim, join, save, TAU, OUT
    clear(); st=mat("M_Fonte_Pietra",(0.7,0.68,0.62),0.7); wt=mat("M_Fonte_Acqua",(0.35,0.6,0.8),0.02,0,(0.2,0.45,0.7)); gd=mat("M_Fonte_Oro",(0.85,0.65,0.25),0.25,1.0)
    wax=mat("M_Dec_Cera",(0.9,0.86,0.75),0.6); fl=mat("M_Dec_Fiamma",(1,0.7,0.3),0.4,0,(1,0.6,0.2)); ps=[]
    for k in range(8):   # vasca ottagonale
        a=k/8*TAU; p=V((math.cos(a)*1.05,math.sin(a)*1.05,0.35)); b=props._box(p,(0.25,0.85,0.7),rot=(0,0,a),bev=0.15); setmat(b,st); ps.append(b)
    base=prim("cylinder",radius=1.2,depth=0.15,vertices=8,location=(0,0,0.075)); setmat(base,st); ps.append(base)
    w=prim("cylinder",radius=0.95,depth=0.04,vertices=8,location=(0,0,0.6)); setmat(w,wt); ps.append(w)
    col=props._cyl(V((0,0,0.6)),V((0,0,1.7)),0.13,12); setmat(col,st); ps.append(col)
    bowl=prim("uv_sphere",radius=0.35,location=(0,0,1.75),segments=20,ring_count=10); bowl.scale=(1,1,0.35)
    bm=bmesh.new(); bm.from_mesh(bowl.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>0.02],context='VERTS'); bm.to_mesh(bowl.data); bm.free()
    so=bowl.modifiers.new("s",'SOLIDIFY'); so.thickness=0.04; setmat(bowl,st); ps.append(bowl)
    w2=prim("cylinder",radius=0.32,depth=0.02,vertices=20,location=(0,0,1.74)); setmat(w2,wt); ps.append(w2)
    sun=prim("torus",major_radius=0.22,minor_radius=0.025,location=(0,0,2.1),rotation=(math.pi/2,0,0)); setmat(sun,gd); ps.append(sun)   # sole del Concilio
    for k in range(12): a=k/12*TAU; r=props._cone(V((math.cos(a)*0.24,0,2.1+math.sin(a)*0.24)),V((math.cos(a)*0.34,0,2.1+math.sin(a)*0.34)),0.025,0,4); setmat(r,gd); ps.append(r)
    for k in range(4):   # rivoli d'acqua che cadono dalla coppa
        a=k/4*TAU+0.4; s=props._cone(V((math.cos(a)*0.33,math.sin(a)*0.33,1.73)),V((math.cos(a)*0.4,math.sin(a)*0.4,0.62)),0.018,0.01,6); setmat(s,wt); ps.append(s)
    for k in range(6):
        a=k/6*TAU; p=V((math.cos(a)*1.05,math.sin(a)*1.05,0.7)); c=props._cyl(p,p+V((0,0,0.18)),0.03,8); setmat(c,wax); ps.append(c)
        f=prim("uv_sphere",radius=0.022,location=p+V((0,0,0.21)),segments=8,ring_count=6); f.scale=(1,1,2); setmat(f,fl); ps.append(f)
    o=join(ps); o.name="SM_Fonte_Benedetta"; bpy.ops.object.shade_smooth()
    from common import export_static
    export_static(o,OUT+"/Meshes/SM_Fonte_Benedetta.fbx"); print("FONTE",len(o.data.polygons))

if __name__=="__main__":
    w=sys.argv[-1]
    if w in("all","errante"): errante()
    if w in("all","fonte"): fonte()
