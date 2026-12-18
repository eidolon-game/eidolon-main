import bpy, math, random, os, mathutils, bmesh
V = mathutils.Vector
OUT = os.environ.get("GOLA_OUT", "/mnt/user-data/outputs/LaGola_UE/Content_Raw")
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
class Body:
    def __init__(self, name, res=0.02, thr=0.5):
        self.name=name; self.mb=bpy.data.metaballs.new(name); self.mb.resolution=res; self.mb.render_resolution=res; self.mb.threshold=thr
        self.ob=bpy.data.objects.new(name,self.mb); bpy.context.collection.objects.link(self.ob)
    def ball(self, loc, r, size=None, neg=False, stiff=2.0):
        e=self.mb.elements.new(); e.co=loc; e.radius=r; e.use_negative=neg; e.stiffness=stiff
        if size: e.type='ELLIPSOID'; e.size_x,e.size_y,e.size_z=size
        return e
    def cap(self, a, b, r, stiff=1.6):
        a=V(a); b=V(b); d=b-a; e=self.mb.elements.new(); e.type='CAPSULE'; e.co=(a+b)/2; e.radius=r; e.size_x=max(0.005,d.length/2); e.stiffness=stiff
        e.rotation=V((1,0,0)).rotation_difference(d.normalized()); return e
    def bake(self, voxel=0.012, ratio=0.5):
        bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=self.ob; self.ob.select_set(True)
        bpy.ops.object.convert(target='MESH'); o=bpy.context.active_object
        m=o.modifiers.new("rm",'REMESH'); m.mode='VOXEL'; m.voxel_size=voxel; m.use_smooth_shade=True; bpy.ops.object.modifier_apply(modifier="rm")
        if ratio<1: d=o.modifiers.new("dec",'DECIMATE'); d.ratio=ratio; bpy.ops.object.modifier_apply(modifier="dec")
        o.name=self.name; bpy.ops.object.shade_smooth(); return o
def mat(name, col, rough=0.6, metal=0.0, emit=None):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    m.diffuse_color=(*col,1); m.roughness=rough; m.metallic=metal
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=3
    return m
def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def join(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for x in objs: x.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); return bpy.context.active_object
def applyall(o):
    active(o); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def prim(kind, **kw):
    getattr(bpy.ops.mesh, "primitive_%s_add"%kind)(**kw); return bpy.context.active_object
def export_static(o, path):
    active(o); os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE')
