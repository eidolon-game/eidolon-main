# La Gola — goblin "realistico" (prova di modellazione procedurale): corpo gracile e gobbo, testa grande, naso adunco,
# orecchie a punta, occhi gialli, denti storti, straccio e pugnale. Pelle con variazione di colore, pori e subsurface.
# blender.exe -b D:\LaGola\Content_Raw\Modelli\goblin.blend --python D:\LaGola\Tools\Blender\goblin_realistico.py
import bpy, bmesh, math, random
from mathutils import Vector
random.seed(3)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

def nuovo(nome, data):
    o = bpy.data.objects.new(nome, data); bpy.context.collection.objects.link(o); return o
def attiva(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

# --- CORPO: scheletro di vertici + Skin (gracile, gobbo, braccia lunghe) ---
punti = {
 'bacino':(0,0,0.52),'pancia':(0,0.02,0.64),'petto':(0,0.07,0.76),'collo':(0,0.13,0.86),'testa':(0,0.16,0.92),
 'anca_s':(0.08,0,0.50),'ginocchio_s':(0.11,-0.06,0.28),'caviglia_s':(0.10,0.0,0.05),'piede_s':(0.11,-0.11,0.02),
 'anca_d':(-0.08,0,0.50),'ginocchio_d':(-0.11,-0.04,0.28),'caviglia_d':(-0.10,0.02,0.05),'piede_d':(-0.11,-0.09,0.02),
 'spalla_s':(0.13,0.08,0.80),'gomito_s':(0.22,0.0,0.62),'polso_s':(0.24,-0.12,0.48),'mano_s':(0.25,-0.18,0.40),
 'spalla_d':(-0.13,0.08,0.80),'gomito_d':(-0.21,0.03,0.60),'polso_d':(-0.20,-0.10,0.44),'mano_d':(-0.20,-0.15,0.36)}
spigoli = [('bacino','pancia'),('pancia','petto'),('petto','collo'),('collo','testa'),
 ('bacino','anca_s'),('anca_s','ginocchio_s'),('ginocchio_s','caviglia_s'),('caviglia_s','piede_s'),
 ('bacino','anca_d'),('anca_d','ginocchio_d'),('ginocchio_d','caviglia_d'),('caviglia_d','piede_d'),
 ('petto','spalla_s'),('spalla_s','gomito_s'),('gomito_s','polso_s'),('polso_s','mano_s'),
 ('petto','spalla_d'),('spalla_d','gomito_d'),('gomito_d','polso_d'),('polso_d','mano_d')]
raggi = {'bacino':0.085,'pancia':0.09,'petto':0.085,'collo':0.035,'testa':0.04,'anca_s':0.05,'ginocchio_s':0.032,'caviglia_s':0.022,'piede_s':0.03,
 'anca_d':0.05,'ginocchio_d':0.032,'caviglia_d':0.022,'piede_d':0.03,'spalla_s':0.04,'gomito_s':0.026,'polso_s':0.02,'mano_s':0.03,
 'spalla_d':0.04,'gomito_d':0.026,'polso_d':0.02,'mano_d':0.03}
me = bpy.data.meshes.new('corpo'); nomi = list(punti)
me.from_pydata([punti[n] for n in nomi], [(nomi.index(a), nomi.index(b)) for a, b in spigoli], [])
corpo = nuovo('Goblin_Corpo', me)
corpo.modifiers.new('skin', 'SKIN')
for i, n in enumerate(nomi):
    r = raggi[n]; corpo.data.skin_vertices[0].data[i].radius = (r, r * (0.85 if n in ('pancia', 'petto', 'bacino') else 1.0))
corpo.data.skin_vertices[0].data[0].use_root = True
corpo.modifiers.new('sub', 'SUBSURF').levels = 2
attiva(corpo)
for m in list(corpo.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)

# --- TESTA: cranio grande, mascella stretta, naso adunco, arcate, orbite incavate ---
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=0.11, location=(0, 0.17, 1.0))
testa = bpy.context.active_object; testa.name = 'Goblin_Testa'
bm = bmesh.new(); bm.from_mesh(testa.data)
for v in bm.verts:
    p = v.co.copy(); x, y, z = p.x, p.y, p.z
    p.z *= 1.05; p.y *= 1.08
    if z < 0: p.y *= 0.92; p.x *= 1.0 - 0.25 * (-z / 0.11)
    d = math.hypot(x / 0.03, (z + 0.005) / 0.035)
    if d < 1.0 and y < 0: p.y -= 0.09 * (1 - d) ** 1.6; p.z -= 0.025 * (1 - d) ** 2
    for s in (-1, 1):
        db = math.hypot((x - s * 0.035) / 0.03, (z - 0.035) / 0.012)
        if db < 1 and y < 0: p.y -= 0.012 * (1 - db)
        de = math.hypot((x - s * 0.036) / 0.022, (z - 0.018) / 0.016)
        if de < 1 and y < 0: p.y += 0.012 * (1 - de)
    v.co = p
bm.to_mesh(testa.data); bm.free()
testa.modifiers.new('sub', 'SUBSURF').levels = 1

for s in (-1, 1):   # orecchie lunghe a punta, piegate all'indietro
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.035, radius2=0.002, depth=0.17, location=(s * 0.13, 0.20, 1.03))
    o = bpy.context.active_object; o.name = 'Goblin_Orecchio'
    o.scale = (0.35, 1.0, 1.0); o.rotation_euler = (math.radians(-70), 0, math.radians(s * -80))
    o.modifiers.new('sub', 'SUBSURF').levels = 2
for s in (-1, 1):   # occhi gialli
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.016, location=(s * 0.036, 0.085, 1.018))
    bpy.context.active_object.name = 'Goblin_Occhio'
for k in range(6):  # denti storti
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.004, radius2=0.0008, depth=0.016, location=(-0.03 + k * 0.012, 0.085, 0.955))
    o = bpy.context.active_object; o.name = 'Goblin_Dente'
    o.rotation_euler = (math.radians(180 + random.uniform(-15, 15)), math.radians(random.uniform(-10, 10)), 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.1, depth=0.14, location=(0, 0.0, 0.47))
straccio = bpy.context.active_object; straccio.name = 'Goblin_Straccio'; straccio.scale = (1.05, 0.95, 1)
bm = bmesh.new(); bm.from_mesh(straccio.data)
for v in bm.verts:
    if v.co.z < 0: v.co.z += random.uniform(-0.04, 0.02); v.co.x *= 1.15; v.co.y *= 1.15
bm.to_mesh(straccio.data); bm.free()
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.25, -0.22, 0.38)); lama = bpy.context.active_object
lama.name = 'Goblin_Pugnale'; lama.scale = (0.008, 0.02, 0.16); lama.rotation_euler = (math.radians(-30), 0, 0)

# --- MATERIALI ---
def pelle():
    m = bpy.data.materials.new('Pelle_Goblin'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 60; noise.inputs['Detail'].default_value = 12
    ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].color = (0.10, 0.13, 0.05, 1); e[1].color = (0.30, 0.33, 0.16, 1)
    nt.links.new(noise.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    try:
        b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Radius'].default_value = (0.9, 0.5, 0.3)
    except Exception: pass
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 180
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35
    nt.links.new(vor.outputs['Distance'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m
def semplice(n, col, rough=0.5, met=0.0, emis=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = met
    if emis:
        b.inputs['Emission Color'].default_value = emis; b.inputs['Emission Strength'].default_value = 1.5
    return m
mp = pelle(); mo = semplice('Occhi', (0.9, 0.75, 0.1, 1), 0.05, emis=(1, 0.7, 0.1, 1)); md = semplice('Denti', (0.75, 0.68, 0.45, 1), 0.4)
ms = semplice('Straccio', (0.18, 0.12, 0.07, 1), 0.95); ml = semplice('Lama', (0.35, 0.33, 0.3, 1), 0.35, 0.9)
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    o.data.materials.clear()
    o.data.materials.append(mo if 'Occhio' in o.name else md if 'Dente' in o.name else ms if 'Straccio' in o.name else ml if 'Pugnale' in o.name else mp)
    for p in o.data.polygons: p.use_smooth = True

# --- SCENA ---
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.render.resolution_x = 900; sc.render.resolution_y = 1100
w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.01, 0.01, 0.012, 1)
def luce(n, loc, en, col, size):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = en; l.color = col; l.size = size; o = nuovo(n, l); o.location = loc
    o.rotation_euler = (Vector((0, 0.1, 0.75)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
luce('chiave', (0.9, -1.2, 1.6), 180, (1, 0.85, 0.7), 0.8); luce('riempi', (-1.2, -0.8, 0.9), 40, (0.6, 0.7, 1), 1.2); luce('contorno', (0, 1.4, 1.5), 160, (1, 0.6, 0.3), 0.6)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0)); pav = bpy.context.active_object; pav.data.materials.append(semplice('Pav', (0.05, 0.045, 0.04, 1), 0.9))
cam = bpy.data.cameras.new('Cam'); cam.lens = 70; co = nuovo('Cam', cam); co.location = (0.55, -1.65, 0.95)
co.rotation_euler = (Vector((0, 0.05, 0.68)) - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
sc.render.filepath = r'D:\LaGola\Content_Raw\Modelli\goblin_v1.png'
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_mainfile()
