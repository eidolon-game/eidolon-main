"""Blender 4.x/5.x — ONDATA 2 di modelli segnaposto per La Gola (low-poly procedurali).
Esegui in Blender: Scripting > Apri > questo file > Esegui.  Esporta FBX in D:/LaGola/Content_Raw/Meshes/
Copre tutti i mostri ancora senza mesh, i 4 famigli, la Bocca con argano, la fonte benedetta, sassi/cristalli
fluttuanti, pianta_su, gli NPC di Soglia, arco e pistola."""
import bpy, math, random, os
OUT = "D:/LaGola/Content_Raw/Meshes"; os.makedirs(OUT, exist_ok=True)
random.seed(11)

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
def cube(loc, s, rot=(0,0,0)): bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.scale = s; return o
def ico(loc, r, sub=1): bpy.ops.mesh.primitive_ico_sphere_add(radius=r, location=loc, subdivisions=sub); return bpy.context.active_object
def torus(loc, R, r, rot=(0,0,0)): bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, major_radius=R, minor_radius=r, major_segments=24, minor_segments=8); return bpy.context.active_object
def roughen(o, strength=0.08, levels=1, scale=0.4):
    m = o.modifiers.new("sub", 'SUBSURF'); m.levels = levels; m.render_levels = levels
    d = o.modifiers.new("disp", 'DISPLACE'); t = bpy.data.textures.new("n", 'CLOUDS'); t.noise_scale = scale; d.texture = t; d.strength = strength
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="sub"); bpy.ops.object.modifier_apply(modifier="disp")
def limb(a, b, r):
    (ax,ay,az),(bx,by,bz) = a,b; d = math.dist(a,b); mid = ((ax+bx)/2,(ay+by)/2,(az+bz)/2)
    o = cyl(mid, r, d, v=8); dirv = (bx-ax, by-ay, bz-az)
    o.rotation_euler = (math.atan2(math.hypot(dirv[0],dirv[1]), dirv[2]), 0, math.atan2(dirv[1], dirv[0])); return o
def export(o, name):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/SM_{name}.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE'); print("exported", name)
def biped(name, h=1.8, arms=2, head=True, bulk=1.0, arm_len=1.0, hood=False, hunch=0.0):
    parts = []
    torso = sphere((hunch*0.1,0,h*0.6), 0.25*bulk); torso.scale = (1, 0.8, 1.6); torso.rotation_euler = (0, hunch, 0); parts.append(torso)
    for s in (-1,1): parts.append(limb((s*0.1, 0, h*0.38), (s*0.14, 0, 0.05), 0.07*bulk))
    for i in range(arms):
        s = -1 if i % 2 == 0 else 1; z = h*0.78 - (i//2)*0.18
        parts.append(limb((s*0.25*bulk, 0, z), (s*0.45*bulk, 0.15, z - 0.5*arm_len), 0.05*bulk))
    if head:
        hd = sphere((hunch*0.25, 0, h*0.92), 0.14*bulk); parts.append(hd)
        if hood: parts.append(cone((hunch*0.25, 0, h*0.95), 0.2*bulk, 0.4, v=10))
    o = joined(name, parts); roughen(o, 0.04); return o
def quadruped(name, body_len=2.0, body_r=0.5, leg_h=1.0, heads=1, tail=True, horns=False, spikes=0):
    parts = []
    b = sphere((0,0,leg_h+body_r), body_r); b.scale = (body_len/body_r*0.5, 1, 0.85); parts.append(b)
    for sx in (-1,1):
        for sy in (-0.35,0.35): parts.append(limb((sx*body_len*0.35, sy*body_r*1.2, leg_h+body_r*0.6), (sx*body_len*0.4, sy*body_r*1.3, 0.05), body_r*0.22))
    for i in range(heads):
        off = (i - (heads-1)/2) * body_r * 0.9
        parts.append(limb((body_len*0.45, off*0.6, leg_h+body_r*1.1), (body_len*0.75, off, leg_h+body_r*1.9), body_r*0.28))
        hd = sphere((body_len*0.85, off, leg_h+body_r*2.0), body_r*0.42); hd.scale = (1.4,0.9,0.9); parts.append(hd)
        if horns: parts += [cone((body_len*0.8, off+s*body_r*0.25, leg_h+body_r*2.4), body_r*0.08, body_r*0.6, rot=(s*0.5,0.3,0)) for s in (-1,1)]
    if tail: parts.append(limb((-body_len*0.5, 0, leg_h+body_r*1.1), (-body_len*0.95, 0, leg_h+body_r*1.9), body_r*0.15))
    for i in range(spikes): parts.append(cone((-body_len*0.4 + i*body_len*0.8/max(1,spikes), 0, leg_h+body_r*1.85), body_r*0.12, body_r*0.5))
    o = joined(name, parts); roughen(o, 0.05); return o

# ================= MOSTRI BLOCCO 1 (cripte di sale) =================
# Ratto di sale: corpo basso, muso a punta, coda lunga
p = [sphere((0,0,0.25), 0.25)]; p[0].scale = (1.8,1,0.8); p.append(cone((0.55,0,0.25), 0.14, 0.4, rot=(0,math.pi/2,0))); p.append(limb((-0.4,0,0.2),(-1.1,0.1,0.3),0.03))
for s in (-1,1):
    for x in (-0.25,0.25): p.append(limb((x,s*0.2,0.15),(x,s*0.25,0.02),0.04))
o = joined("Ratto_Sale", p); roughen(o, 0.04); export(o, "Ratto_Sale"); clear()
# Berretto Rosso: nano tozzo con cappello a cono e piccone
o = biped("Berretto_Rosso", h=1.3, bulk=1.3, arm_len=0.8); hat = cone((0,0,1.35), 0.22, 0.45, v=10); pick = cube((0.55,0.1,0.8), (0.05,0.5,0.05)); o = joined("Berretto_Rosso", [o, hat, pick]); export(o, "Berretto_Rosso"); clear()
# Ghoul: curvo, braccia lunghe
o = biped("Ghoul", h=1.7, bulk=0.8, arm_len=1.5, hunch=0.5); export(o, "Ghoul"); clear()
# Scheletro di sale: biped sottile con costole (tori)
o = biped("Scheletro_Sale", h=1.8, bulk=0.55, arm_len=1.0); ribs = [torus((0,0,1.0+i*0.08), 0.16, 0.015, rot=(0,0,0)) for i in range(4)]; o = joined("Scheletro_Sale", [o]+ribs); export(o, "Scheletro_Sale"); clear()
# Mimic: cassa grande con denti e lingua
c = cube((0,0,0.3), (1.0,0.7,0.6)); l = cube((0.1,0,0.85), (1.02,0.72,0.12), rot=(0,-0.9,0)); teeth = [cone((-0.4+i*0.16, s*0.3, 0.62), 0.03, 0.14, rot=(0 if s<0 else math.pi,0,0)) for i in range(6) for s in (-1,1)]; tongue = sphere((0.3,0,0.65), 0.15); tongue.scale=(2,0.7,0.4)
o = joined("Mimic", [c,l,tongue]+teeth); export(o, "Mimic"); clear()

# ================= BLOCCO 2 (bosco rovesciato) =================
# Spiritello di Leshy: tronchetto con rami e occhi
t = cyl((0,0,0.5), 0.18, 1.0, v=8); roughen(t, 0.08, 1, 0.25); br = [limb((0,0,0.6+i*0.15),(math.cos(i*2.1)*0.6, math.sin(i*2.1)*0.6, 0.9+i*0.2),0.04) for i in range(5)]
o = joined("Spiritello_Leshy", [t]+br); export(o, "Spiritello_Leshy"); clear()
# Jorogumo: ragno con busto femminile
body = sphere((0,0,0.5), 0.45); body.scale=(1.4,1,0.7); legs = [limb((math.cos(a)*0.3, math.sin(a)*0.3, 0.5),(math.cos(a)*1.3, math.sin(a)*1.3, 0.05),0.04) for a in [i*math.pi/4+0.3 for i in range(8)]]
bust = sphere((0.5,0,1.1), 0.2); bust.scale=(1,0.8,1.6); head = sphere((0.5,0,1.5), 0.13); hair = cone((0.5,0,1.55), 0.18, 0.35, rot=(math.pi,0,0), v=10)
o = joined("Jorogumo", [body,bust,head,hair]+legs); roughen(o, 0.03); export(o, "Jorogumo"); clear()
# Strzyga: umanoide con due teste e ali di pipistrello
o = biped("Strzyga", h=1.8, bulk=0.85); h2 = sphere((0.08,0.18,1.65), 0.12); wings = [cube((s*0.6,-0.1,1.2),(0.9,0.03,0.5), rot=(0,0,s*0.3)) for s in (-1,1)]
o = joined("Strzyga", [o,h2]+wings); export(o, "Strzyga"); clear()
# Nue: chimera giapponese — scimmia/tigre/serpente
o = quadruped("Nue", 1.7, 0.42, 0.9, heads=1, tail=False); snake = limb((-0.9,0,1.3),(-1.9,0.3,1.9),0.08); sh = sphere((-1.95,0.33,1.95), 0.12)
o = joined("Nue", [o,snake,sh]); export(o, "Nue"); clear()
# Leshy Antico (boss 20): albero gigante camminante
trunk = cyl((0,0,2.0), 0.7, 4.0, v=12); roughen(trunk, 0.2, 1, 0.5); roots = [limb((math.cos(a)*0.5, math.sin(a)*0.5, 0.4),(math.cos(a)*1.8, math.sin(a)*1.8, 0.05),0.14) for a in [i*math.pi/3 for i in range(6)]]
crown = ico((0,0,4.6), 1.6, 2); roughen(crown, 0.5, 1, 0.6); arms = [limb((s*0.6,0,3.0),(s*2.6,0.4,2.0),0.16) for s in (-1,1)]; face = [sphere((0.65,s*0.25,2.8),0.09) for s in (-1,1)]
o = joined("Leshy_Antico", [trunk,crown]+roots+arms+face); export(o, "Leshy_Antico"); clear()

# ================= BLOCCO 3 (lago) =================
# Annegata: biped gonfia, testa bassa
o = biped("Annegata", h=1.7, bulk=1.2, hunch=0.4); export(o, "Annegata"); clear()
# Grootslang giovane: serpente-elefante
segs = [sphere((i*0.55, math.sin(i*0.8)*0.3, 0.35), 0.36 - i*0.025) for i in range(10)]; hd = sphere((-0.5,0,0.5), 0.5); hd.scale=(1.3,1,0.9); tusks = [cone((-0.9, s*0.25, 0.35), 0.06, 0.6, rot=(0,-math.pi/2,0)) for s in (-1,1)]; trunk = limb((-0.95,0,0.4),(-1.7,0,0.1),0.09)
o = joined("Grootslang_Giovane", segs+[hd,trunk]+tusks); roughen(o, 0.04); export(o, "Grootslang_Giovane"); clear()

# ================= BLOCCO 4 — CALDERA BIANCA =================
# Salamandra di Brina: lucertola bassa con cresta di ghiaccio
o = quadruped("Salamandra_Brina", 1.6, 0.3, 0.35, heads=1, spikes=5); export(o, "Salamandra_Brina"); clear()
# Fuoco Freddo: fiamma fluttuante (coni impilati rovesciati)
fl = [cone((random.uniform(-0.15,0.15), random.uniform(-0.15,0.15), 0.3+i*0.25), 0.35-i*0.06, 0.6, v=7) for i in range(4)]; core = ico((0,0,0.5), 0.25, 1)
o = joined("Fuoco_Freddo", fl+[core]); export(o, "Fuoco_Freddo"); clear()
# Jotun della Caldera: gigante biped tozzo con corna di ghiaccio
o = biped("Jotun_Caldera", h=3.4, bulk=1.9, arm_len=1.6); horns = [cone((s*0.2, 0, 3.3), 0.08, 0.7, rot=(s*0.6,0,0)) for s in (-1,1)]; o = joined("Jotun_Caldera", [o]+horns); export(o, "Jotun_Caldera"); clear()
# Yuki-onna: figura sottile, veste a cono, senza gambe
veste = cone((0,0,0.8), 0.45, 1.6, v=14); busto = sphere((0,0,1.75), 0.2); busto.scale=(1,0.7,1.3); head = sphere((0,0,2.1), 0.13); hair = cone((0,0,2.0), 0.22, 0.9, v=12); arms=[limb((s*0.2,0,1.85),(s*0.55,0.2,1.4),0.04) for s in (-1,1)]
o = joined("Yuki_Onna", [veste,busto,head,hair]+arms); export(o, "Yuki_Onna"); clear()
# Discensore Gelato: esploratore congelato con picozza
o = biped("Discensore_Gelato", h=1.8, bulk=1.05); ice = [ico((random.uniform(-0.3,0.3), random.uniform(-0.2,0.2), random.uniform(0.3,1.6)), random.uniform(0.06,0.14), 0) for _ in range(8)]; pick = cube((0.55,0.1,1.0),(0.04,0.6,0.04))
o = joined("Discensore_Gelato", [o,pick]+ice); export(o, "Discensore_Gelato"); clear()
# Cuore di Ghiaccio (miniboss 35): cristallo gigante con cuore interno
cr = ico((0,0,1.5), 1.4, 1); cr.scale=(0.8,0.8,1.3); roughen(cr, 0.15, 1, 0.9); heart = ico((0,0,1.5), 0.45, 1); shards = [cone((math.cos(a)*1.0, math.sin(a)*1.0, 0.3), 0.18, 1.2, rot=(math.cos(a)*0.5, math.sin(a)*0.5, 0), v=6) for a in [i*math.pi/4 for i in range(8)]]
o = joined("Cuore_Ghiaccio", [cr,heart]+shards); export(o, "Cuore_Ghiaccio"); clear()
# Surtr Capovolto (boss 40): gigante di ghiaccio con spada di fuoco freddo
o = biped("Surtr_Capovolto", h=4.2, bulk=2.2, arm_len=1.9); sword = cube((1.3,0.3,2.0),(0.12,0.05,3.2)); crown = [cone((math.cos(a)*0.22, math.sin(a)*0.22, 4.05), 0.05, 0.5) for a in [i*math.pi/3 for i in range(6)]]
o = joined("Surtr_Capovolto", [o,sword]+crown); export(o, "Surtr_Capovolto"); clear()

# ================= FAMIGLI =================
body = sphere((0,0,0.2), 0.12); body.scale=(1.6,1,1); head = sphere((0.2,0,0.28), 0.07); beak = cone((0.3,0,0.27), 0.03, 0.1, rot=(0,math.pi/2,0)); wings=[cube((0,s*0.15,0.22),(0.25,0.22,0.02), rot=(s*0.3,0,0)) for s in (-1,1)]; tail = cube((-0.22,0,0.2),(0.15,0.08,0.02))
o = joined("Famiglio_Corvo", [body,head,beak,tail]+wings); export(o, "Famiglio_Corvo"); clear()
o = ico((0,0,0.1), 0.08, 2); wings=[cube((0,s*0.08,0.12),(0.08,0.12,0.005)) for s in (-1,1)]; o = joined("Famiglio_Lucciola", [o]+wings); export(o, "Famiglio_Lucciola"); clear()
o = quadruped("Famiglio_Salamandra", 0.7, 0.12, 0.12, heads=1, spikes=3); export(o, "Famiglio_Salamandra"); clear()
veil = cone((0,0,0.5), 0.3, 1.0, v=12); head = sphere((0,0,1.05), 0.12); eyes=[sphere((0.1,s*0.05,1.07),0.02) for s in (-1,1)]; o = joined("Famiglio_Spettro", [veil,head]+eyes); export(o, "Famiglio_Spettro"); clear()

# ================= PROP: LA BOCCA (porta d'uscita ultimi 10 piani) + ARGANO =================
gum = torus((0,0,0.0), 3.2, 0.9); roughen(gum, 0.2, 1, 0.6); throat = cyl((0,0,-2.5), 2.4, 5.0, v=20); lips = torus((0,0,0.5), 3.4, 0.5)
teeth = [cone((math.cos(a)*2.6, math.sin(a)*2.6, 0.9), 0.22, 0.9, rot=(math.sin(a)*0.5, -math.cos(a)*0.5, 0), v=6) for a in [i*math.pi/9 for i in range(18)]]
faces = []
for i in range(14):
    a = i*2*math.pi/14; r = random.uniform(4.2, 5.5); f = sphere((math.cos(a)*r, math.sin(a)*r, random.uniform(0.3,1.6)), 0.38); f.scale=(0.9,0.6,1.1); f.rotation_euler=(0,0,a); faces.append(f)
beam = cube((3.8,0,2.5),(0.35,0.35,5.0), rot=(0,0.4,0)); arm = cube((0.8,0,4.6),(6.5,0.3,0.3)); drum = cyl((3.8,0.5,4.2), 0.4, 0.8, rot=(math.pi/2,0,0), v=10); chain = cyl((0,0,2.3), 0.05, 4.6, v=6); hook = torus((0,0,0.1), 0.25, 0.05, rot=(math.pi/2,0,0))
o = joined("La_Bocca", [gum,throat,lips,beam,arm,drum,chain,hook]+teeth+faces); export(o, "La_Bocca"); clear()

# ================= PROP: FONTE BENEDETTA =================
basin = cyl((0,0,0.35), 1.2, 0.7, v=20); inner = cyl((0,0,0.75), 1.0, 0.1, v=20); pillar = cyl((0,0,1.3), 0.18, 1.2, v=10); top = sphere((0,0,2.0), 0.3); drops=[cone((math.cos(a)*0.3, math.sin(a)*0.3, 1.5), 0.04, 0.5, rot=(math.cos(a)*0.4, math.sin(a)*0.4, 0), v=5) for a in [i*math.pi/2 for i in range(4)]]
o = joined("Fonte_Benedetta", [basin,inner,pillar,top]+drops); export(o, "Fonte_Benedetta"); clear()

# ================= PROP: GRAVITÀ ROTTA =================
for k in range(3):
    o = ico((0,0,0), random.uniform(0.4,0.9), 1); o.scale=(random.uniform(0.7,1.4), random.uniform(0.7,1.4), random.uniform(0.5,1.0)); roughen(o, 0.25, 1, 0.5); export(o, f"Sasso_Fluttuante_{k+1}"); clear()
for k in range(2):
    shards = [cone((random.uniform(-0.3,0.3), random.uniform(-0.3,0.3), 0.4), random.uniform(0.12,0.25), random.uniform(0.8,1.6), rot=(random.uniform(-0.4,0.4), random.uniform(-0.4,0.4), 0), v=6) for _ in range(5+k*3)]
    base = ico((0,0,0.1), 0.45, 1); o = joined(f"Cristallo_{k+1}", shards+[base]); export(o, f"Cristallo_{k+1}"); clear()
# pianta che cresce verso il basso (radici in alto): esportata "dritta", nel gioco è ruotata
stem = cyl((0,0,0.8), 0.06, 1.6, v=6); leaves = [cube((math.cos(a)*0.35, math.sin(a)*0.35, 1.2+i*0.1),(0.6,0.18,0.02), rot=(0,-0.5,a)) for i,a in enumerate([j*1.3 for j in range(6)])]; bulb = sphere((0,0,1.7), 0.18)
o = joined("Pianta_Su", [stem,bulb]+leaves); export(o, "Pianta_Su"); clear()

# ================= NPC DI SOGLIA =================
o = biped("NPC_Sela", h=1.7, bulk=0.9, hood=True); export(o, "NPC_Sela"); clear()                         # erborista/quest
o = biped("NPC_Ghorza", h=2.0, bulk=1.35, arm_len=1.2); tusks=[cone((0.12, s*0.06, 1.8), 0.02, 0.12) for s in (-1,1)]; o = joined("NPC_Ghorza", [o]+tusks); export(o, "NPC_Ghorza"); clear()   # orca
o = biped("NPC_Brannoc", h=1.45, bulk=1.4, arm_len=0.8); beard = cone((0.1,0,1.2), 0.14, 0.45, v=8); hammer = cube((0.5,0.1,0.9),(0.06,0.06,0.7)); o = joined("NPC_Brannoc", [o,beard,hammer]); export(o, "NPC_Brannoc"); clear()  # fabbro nano
o = biped("NPC_Orwen", h=1.85, bulk=1.0); cloak = cone((0,0,0.9), 0.4, 1.4, v=12); o = joined("NPC_Orwen", [o,cloak]); export(o, "NPC_Orwen"); clear()  # capogilda
o = biped("NPC_Maud", h=1.6, bulk=0.85, hood=True); basket = cyl((0.35,0.1,0.9), 0.15, 0.2, v=10); o = joined("NPC_Maud", [o,basket]); export(o, "NPC_Maud"); clear()  # erborista
o = biped("NPC_Oste", h=1.75, bulk=1.3); apron = cube((0.2,0,1.0),(0.05,0.45,0.7)); o = joined("NPC_Oste", [o,apron]); export(o, "NPC_Oste"); clear()
o = biped("Errante_Citta", h=1.75, bulk=0.75, hunch=0.6); export(o, "Errante_Citta"); clear()     # Errante per strada (Grigiore)

# ================= ARMI =================
bow = torus((0,0,0.6), 0.55, 0.025, rot=(0,math.pi/2,0)); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.bisect(plane_co=(0,0,0.6), plane_no=(1,0,0), clear_inner=True); bpy.ops.object.mode_set(mode='OBJECT')
string = cyl((0.0,0,0.6), 0.006, 1.1, v=4); grip = cyl((-0.55,0,0.6), 0.035, 0.18, v=8); o = joined("Arco", [bow,string,grip]); export(o, "Arco"); clear()
barrel = cyl((0.25,0,0.05), 0.025, 0.5, rot=(0,math.pi/2,0), v=10); drum = cyl((0.0,0,0.03), 0.055, 0.1, rot=(0,math.pi/2,0), v=8); grip = cube((-0.12,0,-0.1),(0.06,0.04,0.2), rot=(0,0.4,0)); hammer = cube((-0.08,0,0.09),(0.03,0.02,0.06))
o = joined("Pistola", [barrel,drum,grip,hammer]); export(o, "Pistola"); clear()
print("ONDATA 2 ESPORTATA in", OUT)
