"""Vestiti come 'seconda pelle' estratta dal corpo: ereditano pesi E morph, quindi seguono gli slider del creatore."""
import sys; sys.path.insert(0,'./bl')
from common import *
def bone_w(o):
    names=[g.name for g in o.vertex_groups]; W=[{} for _ in o.data.vertices]
    for v in o.data.vertices:
        for g in v.groups: W[v.index][names[g.group]]=g.weight
    return W
def has(wd, keys):  # peso totale su ossa che contengono una delle stringhe
    return sum(w for b,w in wd.items() if any(k in b for k in keys))
REG={
 "torso":["spine","breast","clavicle","pelvis","shoulder01"],
 "neck":["neck"],"head":["head","jaw","eye","ear","nose","lip","oris","temporal","levator","risorius","cheek","tongue","special","oculi","orbicularis","brow","lid"],
 "upperarm":["upperarm"],"lowerarm":["lowerarm"],"hand":["hand_","wrist","finger","metacarpal"],
 "thigh":["upperleg"],"calf":["lowerleg"],"foot":["foot","toe"],"pelvis":["pelvis","root"],
}
def garment(body, name, regions, thick=0.012, zmin=-9, zmax=9, m=None, pred=None, push=0.0, smooth=1):
    W=bone_w(body); bm_sel=set()
    keys=sum((REG[r] for r in regions),[])
    for v in body.data.vertices:
        if v.co.z<zmin or v.co.z>zmax: continue
        if has(W[v.index],keys)>0.5 and (pred is None or pred(v.co)): bm_sel.add(v.index)
    if not bm_sel: return None
    g=body.copy(); g.data=body.data.copy(); g.name=name; bpy.context.collection.objects.link(g)
    for mo in list(g.modifiers):
        if mo.type!='ARMATURE': g.modifiers.remove(mo)
    bm=bmesh.new(); bm.from_mesh(g.data)
    bm.verts.ensure_lookup_table()
    kill=[f for f in bm.faces if not all(v.index in bm_sel for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for _ in range(6):   # bordo pulito: liscia solo l'orlo del vestito (niente scalini)
        bnd=[v for v in bm.verts if v.is_boundary]
        bmesh.ops.smooth_vert(bm, verts=bnd, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(g.data); bm.free()
    # spinge fuori lungo la normale su TUTTE le shape key
    g.data.update(); 
    nrm=[v.normal.copy() for v in g.data.vertices]
    if g.data.shape_keys:
        for kb in g.data.shape_keys.key_blocks:
            for i,d in enumerate(kb.data): d.co=d.co+nrm[i]*(thick+push)
    else:
        for i,v in enumerate(g.data.vertices): v.co=v.co+nrm[i]*(thick+push)
    g.data.materials.clear()
    if m: g.data.materials.append(m)
    so=g.modifiers.new("sol",'SOLIDIFY'); so.thickness=thick*0.6; so.offset=-1
    # sposta solidify prima dell'armatura
    while g.modifiers.find("sol")>0: 
        active(g); bpy.ops.object.modifier_move_up(modifier="sol")
    return g
def finalize(objs):
    """applica solidify (le shape key bloccano apply: allora lo saltiamo e teniamo guscio singolo)"""
    for g in objs:
        if not g: continue
        if "sol" in g.modifiers and not g.data.shape_keys:
            g.modifiers["sol"].use_rim=True; g.modifiers["sol"].thickness=max(0.006,g.modifiers["sol"].thickness)
            active(g); bpy.ops.object.modifier_apply(modifier="sol")
            sm=g.modifiers.new("cs",'CORRECTIVE_SMOOTH') if False else None
        elif "sol" in g.modifiers: g.modifiers.remove(g.modifiers["sol"])
