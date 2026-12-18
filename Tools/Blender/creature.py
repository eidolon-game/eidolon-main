"""La Gola — CREATURE RIGGATE v4. Ogni mostro = scheletro + corpo organico fuso costruito SULLE ossa + parti dure
(occhi, denti, corna, artigli, armature) incollate al loro osso + animazioni procedurali per tipo di rig.
Export: FBX con mesh, scheletro e tutte le azioni (Idle, Walk, Run, Attack, Attack2, Hurt, Death, Eat)."""
import sys; sys.path.insert(0,'./bl')
from common import *
from mathutils import Quaternion, Matrix
FPS=30
class Creature:
    def __init__(self, name, res=None, size=1.0):
        clear(); bpy.context.scene.render.fps=FPS
        self.name=name; self.size=size; self.bones={}; self.order=[]; self.hard=[]; self.tags={}
        self.body=Body(name+"_body", res=res or max(0.012,0.025*size), thr=0.55)
        self.mats={}
        self.bone("root",(0,0,0),(0,0.0,0.25*size),None)
    # ---------- scheletro ----------
    def bone(self, n, h, t, parent, tag=None):
        self.bones[n]=(V(h),V(t),parent); self.order.append(n)
        if tag: self.tags.setdefault(tag,[]).append(n)
        return n
    def chain(self, prefix, pts, parent, tag=None, radii=None, body=True, stiff=2.0):
        names=[]; p=parent
        for i in range(len(pts)-1):
            n=f"{prefix}_{i+1:02d}" if len(pts)>2 else prefix
            self.bone(n,pts[i],pts[i+1],p); names.append(n); p=n
            if body and radii:
                r0=radii[i] if i<len(radii) else radii[-1]; r1=radii[i+1] if i+1<len(radii) else r0
                self.tube(pts[i],pts[i+1],r0,r1)
        if tag: self.tags.setdefault(tag,[]).append(names)
        return names
    # ---------- carne ----------
    def blob(self, loc, r, size=None, neg=False): return self.body.ball(loc,r,size,neg)
    def capsule(self, a, b, r, r1=None): return self.tube(a,b,r,r1 if r1 is not None else r)
    def tube(self, a, b, r0, r1):
        a=V(a); b=V(b); L=(b-a).length; n=max(2,int(L/(min(r0,r1)*0.3))+1)
        for k in range(n+1):
            t=k/n; self.body.ball(a.lerp(b,t), r0+(r1-r0)*t, stiff=2.0)
    def part(self, obj, bone, m=None):
        if m: setmat(obj,m)
        self.hard.append((obj,bone)); return obj
    def mat(self, key, col, rough=0.6, metal=0.0, emit=None):
        m=mat(f"M_{self.name}_{key}",col,rough,metal,emit); self.mats[key]=m; return m
    # ---------- parti dure ----------
    def eye(self, loc, r, bone, glow=(1.0,0.5,0.1)):
        e=prim("uv_sphere",radius=r,location=loc,segments=16,ring_count=8); return self.part(e,bone,self.mats.get("eye") or self.mat("eye",(0.05,0.02,0.0),0.1,0,glow))
    def horn(self, base, tip, r, bone, curve=0.0, seg=6, m=None):
        # corno curvo segmentato
        a=V(base); b=V(tip); objs=[]; up=V((0,0,1))
        for i in range(seg):
            t0=i/seg; t1=(i+1)/seg
            p0=a.lerp(b,t0)+up*curve*math.sin(t0*math.pi); p1=a.lerp(b,t1)+up*curve*math.sin(t1*math.pi)
            r0=r*(1-t0*0.92); r1=r*(1-t1*0.92); d=p1-p0
            c=prim("cone",radius1=r0,radius2=r1,depth=d.length*1.05,vertices=10,location=(p0+p1)/2)
            c.rotation_euler=V((0,0,1)).rotation_difference(d.normalized()).to_euler(); objs.append(c)
        o=join(objs); return self.part(o,bone,m or self.mats.get("horn") or self.mat("horn",(0.75,0.7,0.6),0.4))
    def tooth(self, base, tip, r, bone):
        return self.horn(base,tip,r,bone,0.0,2,self.mats.get("tooth") or self.mat("tooth",(0.9,0.86,0.75),0.3))
    def claw(self, base, tip, r, bone): return self.horn(base,tip,r,bone,-0.02*self.size,3,self.mats.get("claw") or self.mat("claw",(0.12,0.1,0.08),0.3))
    def box(self, loc, s, bone, m, rot=(0,0,0)):
        o=prim("cube",size=1,location=loc,rotation=rot); o.scale=s; applyall(o); bev=o.modifiers.new("b",'BEVEL'); bev.width=min(s)*0.15; bev.segments=2; applyall(o); return self.part(o,bone,m)
    def cyl(self, loc, r, d, bone, m, rot=(0,0,0), v=16):
        o=prim("cylinder",radius=r,depth=d,location=loc,rotation=rot,vertices=v); applyall(o); return self.part(o,bone,m)
    def sphere(self, loc, r, bone, m, scale=(1,1,1)):
        o=prim("uv_sphere",radius=r,location=loc,segments=20,ring_count=10); o.scale=scale; applyall(o); return self.part(o,bone,m)
    # ---------- costruzione ----------
    def build(self, skin=(0.4,0.35,0.3), rough=0.7, disp=0.02, dscale=0.1, voxel=None, ratio=0.45, noise='CLOUDS'):
        sz=self.size
        o=self.body.bake(voxel=voxel or max(0.006,0.012*sz), ratio=1.0)
        if disp>0:
            d=o.modifiers.new("disp",'DISPLACE'); t=bpy.data.textures.new("n"+self.name,noise); t.noise_scale=dscale*sz
            if noise=='VORONOI': t.distance_metric='DISTANCE'
            d.texture=t; d.strength=disp*sz; d.mid_level=0.5; active(o); bpy.ops.object.modifier_apply(modifier="disp")
        dec=o.modifiers.new("dec",'DECIMATE'); dec.ratio=ratio; active(o); bpy.ops.object.modifier_apply(modifier="dec")
        sm=o.modifiers.new("sm",'SMOOTH'); sm.factor=0.6; sm.iterations=6; bpy.ops.object.modifier_apply(modifier="sm")
        setmat(o, self.mats.get("skin") or self.mat("skin",skin,rough))
        # armatura
        arm=bpy.data.armatures.new("Armature"); rig=bpy.data.objects.new("Armature",arm); bpy.context.collection.objects.link(rig)
        active(rig); bpy.ops.object.mode_set(mode='EDIT')
        for n in self.order:
            h,t,p=self.bones[n]; e=arm.edit_bones.new(n); e.head=h; e.tail=t if (t-h).length>1e-4 else h+V((0,0,0.02))
        for n in self.order:
            p=self.bones[n][2]
            if p: arm.edit_bones[n].parent=arm.edit_bones[p]
        for e in arm.edit_bones:  # roll stabile: asse Z locale ~ verso l'alto/avanti
            e.align_roll(V((0,-1,0)) if abs(e.vector.normalized().z)>0.8 else V((0,0,1)))
        bpy.ops.object.mode_set(mode='OBJECT')
        # pelle -> pesi automatici (bone heat); il root non deforma
        arm.bones["root"].use_deform=False
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        if len(o.vertex_groups)<2:  # fallback: pesi per vicinanza (envelope)
            bpy.ops.object.parent_set(type='ARMATURE_ENVELOPE')
        # vertici orfani (isole staccate) -> osso più vicino
        segs=[(n,rig.data.bones[n].head_local,rig.data.bones[n].tail_local) for n in self.order if n!="root"]
        def nearest(p):
            best=None;bd=1e9
            for n,a,b in segs:
                ab=b-a; t=max(0,min(1,(p-a).dot(ab)/max(1e-9,ab.length_squared))); d=(a+ab*t-p).length
                if d<bd: bd=d;best=n
            return best
        for v in o.data.vertices:
            if len(v.groups)==0 or sum(g.weight for g in v.groups)<1e-3:
                n=nearest(v.co); vg=o.vertex_groups.get(n) or o.vertex_groups.new(name=n); vg.add([v.index],1.0,'REPLACE')
        # parti dure rigide
        parts=[]
        for obj,bn in self.hard:
            applyall(obj); vg=obj.vertex_groups.new(name=bn); vg.add(list(range(len(obj.data.vertices))),1.0,'REPLACE'); parts.append(obj)
        if parts:
            bpy.ops.object.select_all(action='DESELECT')
            for x in parts: x.select_set(True)
            o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active if parts else o
        o.name="SK_"+self.name; o.parent=rig
        if not any(m.type=='ARMATURE' for m in o.modifiers): mm=o.modifiers.new("Armature",'ARMATURE'); mm.object=rig
        smooth_by_angle(o)
        self.mesh=o; self.rig=rig
        return o,rig
    # ---------- animazione ----------
    def _q(self, n, axis, ang):
        b=self.rig.data.bones[n]; R=b.matrix_local.to_3x3().to_quaternion()
        return R.inverted() @ Quaternion(V(axis), ang) @ R
    def key(self, f, poses, locs=None):
        """poses: {bone: [(axis,ang),...]} in spazio armatura (relativo al genitore)"""
        for pb in self.rig.pose.bones:
            q=Quaternion()
            for ax,ang in poses.get(pb.name,[]): q=self._q(pb.name,ax,ang) @ q
            pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=q; pb.keyframe_insert("rotation_quaternion",frame=f)
            l=(locs or {}).get(pb.name)
            pb.location=V((0,0,0)); 
            if l is not None:
                b=self.rig.data.bones[pb.name]; pb.location=b.matrix_local.to_3x3().inverted() @ V(l)
            pb.keyframe_insert("location",frame=f)
    def action(self, name, frames, fn, loop=True):
        act=bpy.data.actions.new(name); act.use_fake_user=True
        if not self.rig.animation_data: self.rig.animation_data_create()
        self.rig.animation_data.action=act
        for f in range(0,frames+1,2 if frames>20 else 1):
            p,l=fn(f/frames); self.key(f,p,l)
        if loop: p,l=fn(0.0); self.key(frames,p,l)
        tr=self.rig.animation_data.nla_tracks.new(); tr.name=name; st=tr.strips.new(name,0,act); tr.mute=True
        self.rig.animation_data.action=None
        return act
    def export(self, folder=None):
        folder=folder or f"{OUT}/Creatures"; os.makedirs(folder,exist_ok=True)
        path=f"{folder}/SK_{self.name}.fbx"
        bpy.ops.wm.save_as_mainfile(filepath=f"./bl/blend/{self.name}.blend")
        export_rig_fbx(self.rig, self.mesh, path)
        return path
def smooth_by_angle(o, deg=40):
    """liscio sulle superfici curve, spigoli vivi su lame/corna/denti"""
    me=o.data
    for p in me.polygons: p.use_smooth=True
    import bmesh as _bm
    bm=_bm.new(); bm.from_mesh(me); lim=math.radians(deg)
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle(0)>lim: e.smooth=False
    bm.to_mesh(me); bm.free()
def export_rig_fbx(rig, mesh, path):
    ad=rig.animation_data
    if ad:
        for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
        ad.action=None
    for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
    bpy.ops.object.select_all(action='DESELECT'); mesh.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z',
        add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
        bake_anim_simplify_factor=0.5, mesh_smooth_type='EDGE', use_armature_deform_only=False, primary_bone_axis='Y', secondary_bone_axis='X')
os.makedirs("./bl/blend",exist_ok=True)
S=math.sin; C=math.cos; TAU=2*math.pi
X=(1,0,0); Y=(0,1,0); Z=(0,0,1)
