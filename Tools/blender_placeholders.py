"""Blender 4.x/5.x: procedural low-poly placeholder creatures/props for La Gola.
Run in Blender: Scripting workspace > Open > this file > Run Script.  Exports FBX to D:/LaGola/Content_Raw/Meshes/
Everything is built from primitives + subdivision + displacement so it reads as a creature silhouette, not a cube."""
import bpy, bmesh, math, random, os
OUT = "D:/LaGola/Content_Raw/Meshes"; os.makedirs(OUT, exist_ok=True)
random.seed(5)

def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)

def joined(name, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name
    bpy.ops.object.shade_smooth(); return o

def sphere(loc, r, seg=12): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg//2); return bpy.context.active_object
def cyl(loc, r, d, rot=(0,0,0), v=10): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v); return bpy.context.active_object
def cone(loc, r, d, rot=(0,0,0), v=8): bpy.ops.mesh.primitive_cone_add(radius1=r, depth=d, location=loc, rotation=rot, vertices=v); return bpy.context.active_object
def cube(loc, s): bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.scale = s; return o

def roughen(o, strength=0.08, levels=1):
    m = o.modifiers.new("sub", 'SUBSURF'); m.levels = levels; m.render_levels = levels
    d = o.modifiers.new("disp", 'DISPLACE'); t = bpy.data.textures.new("n", 'CLOUDS'); t.noise_scale = 0.4; d.texture = t; d.strength = strength
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="sub"); bpy.ops.object.modifier_apply(modifier="disp")

def limb(a, b, r):
    (ax,ay,az),(bx,by,bz) = a,b; d = math.dist(a,b); mid = ((ax+bx)/2,(ay+by)/2,(az+bz)/2)
    o = cyl(mid, r, d, v=8); dirv = (bx-ax, by-ay, bz-az)
    o.rotation_euler = (math.atan2(math.hypot(dirv[0],dirv[1]), dirv[2]), 0, math.atan2(dirv[1], dirv[0])); return o

def export(o, name):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/SM_{name}.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE'); print("exported", name)

# ---------- Quadruped base (used for Chimera, Barghest, Kelpie, cavalcatura) ----------
def quadruped(name, body_len=2.0, body_r=0.5, leg_h=1.0, heads=1, tail=True, horns=False, spikes=0):
    parts = []
    b = sphere((0,0,leg_h+body_r), body_r); b.scale = (body_len/body_r*0.5, 1, 0.85); parts.append(b)
    for sx in (-1,1):
        for sy in (-0.35,0.35):
            parts.append(limb((sx*body_len*0.35, sy*body_r*1.2, leg_h+body_r*0.6), (sx*body_len*0.4, sy*body_r*1.3, 0.05), body_r*0.22))
    for i in range(heads):
        off = (i - (heads-1)/2) * body_r * 0.9
        neck = limb((body_len*0.45, off*0.6, leg_h+body_r*1.1), (body_len*0.75, off, leg_h+body_r*1.9), body_r*0.28); parts.append(neck)
        h = sphere((body_len*0.85, off, leg_h+body_r*2.0), body_r*0.42); h.scale = (1.4,0.9,0.9); parts.append(h)
        if horns: parts += [cone((body_len*0.8, off+s*body_r*0.25, leg_h+body_r*2.4), body_r*0.08, body_r*0.6, rot=(s*0.5,0.3,0)) for s in (-1,1)]
    if tail: parts.append(limb((-body_len*0.5, 0, leg_h+body_r*1.1), (-body_len*0.95, 0, leg_h+body_r*1.9), body_r*0.15))
    for i in range(spikes): parts.append(cone((-body_len*0.4 + i*body_len*0.8/max(1,spikes), 0, leg_h+body_r*1.85), body_r*0.12, body_r*0.5))
    o = joined(name, parts); roughen(o, 0.05); return o

# ---------- Biped base (Erranti, Annis, Pellegrino) ----------
def biped(name, h=1.8, arms=2, head=True, bulk=1.0, arm_len=1.0):
    parts = []
    torso = sphere((0,0,h*0.6), 0.25*bulk); torso.scale = (1, 0.8, 1.6); parts.append(torso)
    for s in (-1,1): parts.append(limb((s*0.1, 0, h*0.38), (s*0.14, 0, 0.05), 0.07*bulk))
    for i in range(arms):
        s = -1 if i % 2 == 0 else 1; z = h*0.78 - (i//2)*0.18
        parts.append(limb((s*0.25*bulk, 0, z), (s*0.45*bulk, 0.15, z - 0.5*arm_len), 0.05*bulk))
    if head: hd = sphere((0,0,h*0.93), 0.13*bulk); parts.append(hd)
    o = joined(name, parts); roughen(o, 0.03); return o

clear()
# Creatures
export(quadruped("Chimera", 2.2, 0.55, 1.1, heads=3, horns=True, spikes=4), "Chimera"); clear()
export(quadruped("Barghest", 1.6, 0.4, 0.9, heads=1), "Barghest"); clear()
export(quadruped("Kelpie", 2.0, 0.45, 1.3, heads=1, tail=True), "Kelpie"); clear()
export(quadruped("Cavalcatura_Cavallo", 2.1, 0.5, 1.4, heads=1), "Cavalcatura_Cavallo"); clear()
export(quadruped("Cavalcatura_Cervo", 1.9, 0.42, 1.5, heads=1, horns=True), "Cavalcatura_Cervo"); clear()
export(quadruped("Cinghiale_Guerra", 1.8, 0.6, 0.8, heads=1, spikes=3), "Cinghiale_Guerra"); clear()
export(biped("Esploratore_Smarrito"), "Esploratore_Smarrito"); clear()
export(biped("Soldato_Aurenne", bulk=1.15), "Soldato_Aurenne"); clear()
export(biped("Pellegrino_Senza_Volto", h=2.4, arms=6, head=False, bulk=0.9, arm_len=1.6), "Pellegrino_Senza_Volto"); clear()
export(biped("Annis_Faccia_Blu", h=2.6, arms=2, bulk=1.4, arm_len=1.8), "Annis_Faccia_Blu"); clear()
# Gashadokuro: giant skeleton — ribcage from rings
parts = []; H = 6.0
for i in range(7): r = cyl((0,0,H*0.55 + i*0.22), 0.9 - abs(i-3)*0.08, 0.06, v=16); parts.append(r)
parts.append(limb((0,0,H*0.3),(0,0,H*0.9),0.12)); parts.append(sphere((0,0,H*0.98), 0.55))
for s in (-1,1): parts.append(limb((s*0.3,0,H*0.35),(s*0.5,0,0.1),0.14)); parts.append(limb((s*0.9,0,H*0.85),(s*1.6,0.4,H*0.3),0.1))
o = joined("Gashadokuro", parts); export(o, "Gashadokuro"); clear()
# Nuckelavee: horse + rider fused
h = quadruped("NkHorse", 2.4, 0.55, 1.3); r = biped("NkRider", h=1.9, arms=2, bulk=1.2, arm_len=1.5); r.location = (0.2,0,1.3+0.55*1.4)
o = joined("Nuckelavee", [h, r]); export(o, "Nuckelavee"); clear()
# Coro degli Annegati: blob of bodies with a bell head
parts = [sphere((random.uniform(-0.5,0.5), random.uniform(-0.5,0.5), random.uniform(0.3,1.4)), random.uniform(0.3,0.55)) for _ in range(9)]
parts.append(cone((0,0,2.3), 0.5, 0.9, rot=(math.pi,0,0), v=16)); o = joined("Coro_Annegati", parts); roughen(o, 0.06); export(o, "Coro_Annegati"); clear()
# Props
c = cube((0,0,0.3), (1.0,0.7,0.6)); l = cube((0,0,0.65), (1.02,0.72,0.12)); o = joined("Cassa_Grande", [c,l]); export(o, "Cassa_Grande"); clear()
c = cube((0,0,0.18), (0.6,0.42,0.36)); l = cube((0,0,0.4), (0.62,0.44,0.08)); o = joined("Forziere_Piccolo", [c,l]); export(o, "Forziere_Piccolo"); clear()
bl = cube((0,0,0.5), (0.05,0.015,0.9)); g = cube((0,0,0.02), (0.22,0.04,0.04)); gr = cyl((0,0,-0.12), 0.025, 0.24); o = joined("Spada_Corta", [bl,g,gr]); export(o, "Spada_Corta"); clear()
sh = cyl((0,0,0), 0.45, 0.05, v=24); o = joined("Scudo", [sh]); export(o, "Scudo"); clear()
# Criovulcano (Caldera Bianca landmark)
v = cone((0,0,4), 9, 8, v=24); crater = cyl((0,0,8.2), 2.5, 0.6, v=24); roughen(v, 0.6, 2); o = joined("Criovulcano", [v, crater]); export(o, "Criovulcano"); clear()
print("ALL PLACEHOLDER MESHES EXPORTED to", OUT)
