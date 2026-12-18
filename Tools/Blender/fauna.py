"""FAUNA AMBIENTALE (static mesh piccole, animate dal codice): pipistrello, lucciola, falena di brace."""
import sys; sys.path.insert(0,'./bl')
from common import *
import props
OUTF=OUT+"/Meshes"
def bat():
    clear(); m=mat("M_Pipistrello",(0.06,0.05,0.05),0.6); mem=mat("M_Pipistrello_Ali",(0.12,0.07,0.07),0.7)
    b=Body("bat",res=0.006,thr=0.5); b.ball(V((0,0,0)),0.035,(0.8,1.4,0.8)); b.ball(V((0,-0.05,0.01)),0.025)
    o=b.bake(voxel=0.005,ratio=0.5); setmat(o,m); ps=[o]
    for sx in(1,-1):
        vs=[(0,-0.02,0),(sx*0.08,-0.03,0.01),(sx*0.16,0.0,0.0),(sx*0.13,0.04,0),(sx*0.07,0.03,0),(0,0.03,0)]
        me=bpy.data.meshes.new("w"); me.from_pydata(vs,[],[(0,1,2,3,4,5)]); w=bpy.data.objects.new("w",me); bpy.context.collection.objects.link(w)
        so=w.modifiers.new("s",'SOLIDIFY'); so.thickness=0.003; applyall(w); setmat(w,mem); ps.append(w)
        e=props._cone(V((sx*0.012,-0.06,0.03)),V((sx*0.02,-0.055,0.06)),0.008,0,4); setmat(e,m); ps.append(e)
    o=join(ps); o.name="SM_Fauna_Pipistrello"; export_static(o,f"{OUTF}/SM_Fauna_Pipistrello.fbx")
def firefly():
    clear(); g=mat("M_Lucciola",(0.7,1,0.4),0.3,0,(0.6,1,0.3)); o=prim("ico_sphere",radius=0.012,subdivisions=2); setmat(o,g); o.name="SM_Fauna_Lucciola"; export_static(o,f"{OUTF}/SM_Fauna_Lucciola.fbx")
    clear(); e=mat("M_Brace_Volante",(1,0.45,0.08),0.3,0,(1,0.4,0.05)); o=prim("ico_sphere",radius=0.018,subdivisions=1); o.scale=(1,1,1.6); applyall(o); setmat(o,e); o.name="SM_Fauna_Brace"; export_static(o,f"{OUTF}/SM_Fauna_Brace.fbx")
bat(); firefly(); print("ok")
