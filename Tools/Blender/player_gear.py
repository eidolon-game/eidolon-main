"""EQUIPAGGIAMENTO DEL PROTAGONISTA: un set per classe, come SKELETAL MESH sullo stesso scheletro di SK_Gola_Corpo.
I vestiti sono 'seconda pelle' estratta dal corpo con TUTTE le 46 morph: in Unreal seguono gli slider del creatore
(leader pose + stesse morph). Le parti dure (spallacci, cappello) sono rigide sull'osso."""
import sys; sys.path.insert(0,'./bl')
from humanoid import *
from outfit import garment
import props

def gear(set_name, defs_fn, rigid=None):
    h=Humanoid("Gola_Corpo",keys={},morphs_keep=True,skin=(0.78,0.6,0.5))
    body=h.mesh; M=mats(); defs=defs_fn(M)
    gs=[]
    for d in defs:
        g=garment(body,**d)
        if g:
            if "sol" in g.modifiers: g.modifiers.remove(g.modifiers["sol"])   # con le morph non si può applicare il solidify: guscio singolo
            gs.append(g)
    parts=[]
    for obj,bn in (rigid(h,M) if rigid else []):
        applyall(obj); obj.shape_key_add(name="Basis") if False else None
        vg=obj.vertex_groups.new(name=bn); vg.add(list(range(len(obj.data.vertices))),1.0,'REPLACE'); parts.append(obj)
    # le parti rigide devono avere le stesse shape key (vuote) per unirsi alle mesh con morph
    names=[k.name for k in body.data.shape_keys.key_blocks]
    for o in parts:
        for n in names: o.shape_key_add(name=n,from_mix=False).value=0.0
    objs=gs+parts
    for g in objs:
        for m in list(g.modifiers):
            if m.type=='ARMATURE': g.modifiers.remove(m)
    bpy.ops.object.select_all(action='DESELECT')
    for x in objs: x.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active
    for kb in o.data.shape_keys.key_blocks: kb.value=0.0
    o.name="SK_Gola_Set_"+set_name; o.parent=h.rig; md=o.modifiers.new("Armature",'ARMATURE'); md.object=h.rig
    smooth_by_angle(o)
    bpy.data.objects.remove(body)
    path=f"{OUT}/Creatures/SK_Gola_Set_{set_name}.fbx"
    bpy.ops.wm.save_as_mainfile(filepath=f"./bl/blend/Gola_Set_{set_name}.blend")
    export_rig_fbx(h.rig,o,path); print("SET",set_name,len(o.data.vertices),len(o.data.shape_keys.key_blocks),flush=True)

def mats(h_dummy=None):
    return dict(leather=mat("M_Set_Cuoio",(0.24,0.14,0.07),0.65),dark=mat("M_Set_Stoffa",(0.07,0.07,0.08),0.85),red=mat("M_Set_Rosso",(0.35,0.04,0.04),0.8),
                steel=mat("M_Set_Acciaio",(0.45,0.45,0.48),0.28,1.0),gold=mat("M_Set_Oro",(0.8,0.6,0.22),0.3,1.0),green=mat("M_Set_Verde",(0.13,0.18,0.1),0.85),
                linen=mat("M_Set_Lino",(0.7,0.65,0.55),0.9),boots=mat("M_Set_Stivali",(0.1,0.07,0.05),0.6))
H=1.75
def shell_part(body, region, off, thick, m, rough=0.0, seed=0):
    """pezzo rigido che segue la pelle: facce del corpo (posa di riposo) dentro 'region', spinte fuori di 'off' e ispessite"""
    me=body.data; bm=bmesh.new(); bm.from_mesh(me); bm.normal_update()
    nb=bmesh.new(); vmap={}
    for f in bm.faces:
        if not all(region(v.co) for v in f.verts): continue
        vs=[]
        for v in f.verts:
            if v.index not in vmap:
                w=math.sin(v.co.x*170+seed)*math.sin(v.co.z*150) if rough else 0.0
                vmap[v.index]=nb.verts.new(v.co+v.normal*(off+rough*w))
            vs.append(vmap[v.index])
        try: nb.faces.new(vs)
        except ValueError: pass
    bm.free(); m2=bpy.data.meshes.new("pezzo"); nb.to_mesh(m2); nb.free()
    o=bpy.data.objects.new("pezzo",m2); bpy.context.collection.objects.link(o)
    so=o.modifiers.new("s",'SOLIDIFY'); so.thickness=thick; so.offset=1; sd=o.modifiers.new("sd",'SUBSURF'); sd.levels=1; applyall(o)
    setmat(o,m); return o
def _dist(a,b): return (V(a)-V(b)).length
def pauldrons(h, M, big=False):
    out=[]
    for s,sx in(("L",1),("R",-1)):
        b=h.rig.data.bones[f"upperarm01.{s}"]; j=b.head_local
        reg=lambda c,j=j,sx=sx: _dist(c,j) < (0.14 if big else 0.115) and c.z > j.z-(0.07 if big else 0.05) and c.x*sx > abs(j.x)-0.06
        p=shell_part(h.mesh, reg, 0.012, 0.012 if big else 0.009, M["steel"])
        rim=None
        out.append((p,b.name))
    return out
def helmet_shell(h, M):
    hd=h.rig.data.bones["head"]
    def reg(c):   # calotta fino alla fronte e sopra le orecchie, la nuca scende di più
        if c.z < 1.50 or V((c.x,c.y+0.05,0)).length > 0.14: return False
        a=abs(math.atan2(c.x,-(c.y+0.05))); hl = 1.625 if a<0.6 else 1.6 if a<1.9 else 1.55
        return c.z > hl
    cap=shell_part(h.mesh, reg, 0.012, 0.01, M["steel"])
    nasal=props._box(V((0,-0.158,1.60)),(0.018,0.012,0.07),bev=0.2); setmat(nasal,M["steel"])
    return [(cap,"head"),(nasal,"head")]
def hood(h, M):
    def reg(c):   # cappuccio: tutta la testa tranne il viso, scende su collo e spalle
        if c.z < 1.42 or V((c.x,c.y+0.04,0)).length > 0.16: return False
        face = c.y < -0.085 and c.z < 1.66 and abs(c.x) < 0.075
        return not face
    o=shell_part(h.mesh, reg, 0.03, 0.012, M["green"], rough=0.004)
    tip=props._cone(V((0,0.05,1.64)),V((0,0.16,1.5)),0.06,0.0,10); setmat(tip,M["green"])   # punta del cappuccio che ricade dietro
    return [(o,"head"),(tip,"head")]
def spadaccino():
    defs=lambda M: [dict(name="Giubba",regions=["torso","upperarm","lowerarm","pelvis","thigh"],thick=0.018,zmin=H*0.42,m=M["leather"]),
          dict(name="Pettorale",regions=["torso"],thick=0.03,zmin=H*0.6,zmax=H*0.8,pred=lambda c: c.y<0.02,m=M["steel"]),
          dict(name="Calzoni",regions=["thigh","calf"],thick=0.012,zmax=H*0.45,m=M["dark"]),
          dict(name="Stivali",regions=["calf","foot"],thick=0.02,zmax=H*0.27,m=M["boots"]),
          dict(name="Bracciali",regions=["lowerarm"],thick=0.022,m=M["steel"])]
    def rig(h,M): return pauldrons(h,M)
    gear("Spadaccino",defs,rig)
def scudiero():
    defs=lambda M: [dict(name="Cotta",regions=["torso","upperarm","lowerarm","pelvis","thigh"],thick=0.022,zmin=H*0.38,m=M["steel"]),
          dict(name="Tabarro",regions=["torso","pelvis","thigh"],thick=0.035,zmin=H*0.33,zmax=H*0.8,pred=lambda c: abs(c.x)<0.16,m=M["red"]),
          dict(name="Gambali",regions=["thigh","calf","foot"],thick=0.025,zmax=H*0.42,m=M["steel"])]
    def rig(h,M): return helmet_shell(h,M)+pauldrons(h,M,big=True)
    gear("Scudiero",defs,rig)
def arciere():
    defs=lambda M: [dict(name="Tunica",regions=["torso","upperarm","pelvis","thigh"],thick=0.018,zmin=H*0.36,m=M["green"]),
          dict(name="Mantellina",regions=["torso","upperarm"],thick=0.035,zmin=H*0.68,pred=lambda c: c.y>0.0,m=M["dark"]),
          dict(name="Calzoni",regions=["thigh","calf"],thick=0.012,zmax=H*0.4,m=M["leather"]),
          dict(name="Stivali",regions=["calf","foot"],thick=0.02,zmax=H*0.3,m=M["boots"]),
          dict(name="Guanti",regions=["hand","lowerarm"],thick=0.008,m=M["leather"])]
    gear("Arciere",defs,hood)
def pistolero():
    defs=lambda M: [dict(name="Spolverino",regions=["torso","upperarm","lowerarm","pelvis","thigh","calf"],thick=0.025,zmin=H*0.14,m=M["dark"]),
          dict(name="Gilet",regions=["torso"],thick=0.032,zmin=H*0.55,zmax=H*0.8,pred=lambda c: c.y<-0.02,m=M["red"]),
          dict(name="Stivali",regions=["calf","foot"],thick=0.022,zmax=H*0.32,m=M["boots"])]
    def rig(h,M):
        hd=h.rig.data.bones["head"]; top=hd.head_local.lerp(hd.tail_local,0.75)
        brim=prim("cylinder",radius=0.24,depth=0.012,vertices=32,location=top+V((0,0,0.0))); crown=props._cone(top,top+V((0,0,0.15)),0.11,0.09,24)
        band=prim("torus",major_radius=0.105,minor_radius=0.012,location=top+V((0,0,0.02))); setmat(band,M["gold"]); hat=join([brim,crown]); setmat(hat,M["dark"])
        return [(hat,"head"),(band,"head")]
    gear("Pistolero",defs,rig)
if __name__=="__main__":
    for f in (spadaccino,scudiero,arciere,pistolero):
        try: f()
        except Exception as e:
            import traceback; print("FAIL",f.__name__,e); traceback.print_exc()
