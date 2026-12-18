"""Blender 5.x — MODELLI V3 "ben fatti" per La Gola.
Corpi ORGANICI FUSI: scheletro di metaball (sfere/ellissoidi/capsule) -> mesh -> voxel remesh -> displacement
(pelle/scaglie/ossa) -> decimate. Niente più primitive staccate. Stessi nomi SM_* della v1/v2, quindi il codice
di gioco non cambia. Esporta in D:/LaGola/Content_Raw/Meshes/ (sovrascrive).
Esegui in Blender: Scripting > Apri > Esegui (circa 3-6 minuti). Oppure con il modulo bpy in Python."""
import bpy, math, random, os, mathutils
OUT = os.environ.get("GOLA_OUT", "D:/LaGola/Content_Raw/Meshes"); os.makedirs(OUT, exist_ok=True)
random.seed(21)
V = mathutils.Vector

def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    for m in list(bpy.data.metaballs): bpy.data.metaballs.remove(m)

class Body:
    """Costruttore organico: aggiungi sfere/capsule, poi bake() restituisce una mesh unica."""
    def __init__(self, name, res=0.07, thr=0.5):
        self.name = name; self.mb = bpy.data.metaballs.new(name); self.mb.resolution = res; self.mb.threshold = thr
        self.ob = bpy.data.objects.new(name, self.mb); bpy.context.collection.objects.link(self.ob); self.extra = []
    def ball(self, loc, r, size=None, neg=False):
        e = self.mb.elements.new(); e.co = loc; e.radius = r; e.use_negative = neg
        if size: e.type = 'ELLIPSOID'; e.size_x, e.size_y, e.size_z = size
        return e
    def cap(self, a, b, r, neg=False):
        a = V(a); b = V(b); d = b - a; e = self.mb.elements.new(); e.type = 'CAPSULE'; e.co = (a + b) / 2; e.radius = r; e.size_x = max(0.01, d.length / 2); e.use_negative = neg
        e.rotation = V((1, 0, 0)).rotation_difference(d.normalized()); return e
    def chain(self, pts, r0, r1):
        for i in range(len(pts) - 1): self.cap(pts[i], pts[i + 1], r0 + (r1 - r0) * i / max(1, len(pts) - 2))
    def hard(self, o): self.extra.append(o)  # parte rigida (corno, dente, arma) unita alla fine
    def bake(self, voxel=0.05, disp=0.035, scale=0.12, depth=3, ratio=0.3, skin='CLOUDS'):
        bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = self.ob; self.ob.select_set(True)
        bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object
        m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier="rm")
        if disp > 0:
            d = o.modifiers.new("disp", 'DISPLACE'); t = bpy.data.textures.new("n", skin)
            if skin == 'CLOUDS': t.noise_scale = scale; t.noise_depth = depth
            elif skin == 'VORONOI': t.noise_scale = scale; t.noise_intensity = 1.0   # scaglie
            elif skin == 'MUSGRAVE' or skin == 'MARBLE': t.noise_scale = scale
            d.texture = t; d.strength = disp; bpy.ops.object.modifier_apply(modifier="disp")
        dec = o.modifiers.new("dec", 'DECIMATE'); dec.ratio = ratio; bpy.ops.object.modifier_apply(modifier="dec")
        if self.extra:
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
            for x in self.extra: x.select_set(True)
            bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o = bpy.context.active_object
        o.name = self.name; bpy.ops.object.shade_smooth(); return o

def cone(loc, r, d, rot=(0, 0, 0), v=10): bpy.ops.mesh.primitive_cone_add(radius1=r, depth=d, location=loc, rotation=rot, vertices=v); return bpy.context.active_object
def cube(loc, s, rot=(0, 0, 0)): bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.scale = s; return o
def cyl(loc, r, d, rot=(0, 0, 0), v=12): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v); return bpy.context.active_object
def ico(loc, r, sub=2): bpy.ops.mesh.primitive_ico_sphere_add(radius=r, location=loc, subdivisions=sub); return bpy.context.active_object
def torus(loc, R, r, rot=(0, 0, 0)): bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, major_radius=R, minor_radius=r, major_segments=32, minor_segments=12); return bpy.context.active_object
def horn(base, tip, r, v=8):
    """corno curvo: cono orientato da base a punta"""
    a = V(base); b = V(tip); d = b - a; o = cone(((a + b) / 2), r, d.length, v=v); o.rotation_euler = V((0, 0, 1)).rotation_difference(d.normalized()).to_euler(); return o
def eye(loc, r=0.05): return ico(loc, r, 1)
def export(o, name):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/SM_{name}.fbx", use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE'); print("exported", name); clear()

# =====================================================================
#  COSTRUTTORI ANATOMICI
# =====================================================================
def quadruped(name, L=2.0, R=0.55, H=1.1, res=None, heads=1, neck_up=0.5, head_len=1.3, tail=(1, 0.12), horns=0, spikes=0, mane=False, bulk=1.0, jaw=True, skin='CLOUDS', disp=0.035, scale=0.12):
    """L lunghezza tronco, R raggio torace, H altezza spalla."""
    b = Body(name, res=res or min(0.07, R * 0.16), thr=0.45)
    b.cap((-L * 0.38, 0, H), (L * 0.38, 0, H + R * 0.05), R * 0.82 * bulk)         # tronco (capsula: robusta)
    b.ball((L * 0.42, 0, H + R * 0.1), R * 0.8 * bulk)                              # torace
    b.ball((-L * 0.42, 0, H - R * 0.05), R * 0.72 * bulk)                           # anche
    for i in range(heads):
        off = (i - (heads - 1) / 2) * R * 1.1
        nb = (L * 0.6, off * 0.5, H + R * 0.3); nt = (L * 0.6 + R * 0.9, off, H + R * 0.3 + neck_up * R * 2)
        b.cap(nb, nt, R * 0.33); b.ball(nt, R * 0.3)
        hc = (nt[0] + R * 0.35, off, nt[2] + R * 0.08); b.ball(hc, R * 0.42, (head_len, 0.85, 0.8))   # cranio
        if jaw: b.cap((hc[0] + R * 0.1, off, hc[2] - R * 0.25), (hc[0] + R * 0.75 * head_len, off, hc[2] - R * 0.3), R * 0.16)  # mascella
        b.hard(eye((hc[0] + R * 0.38 * head_len, off + R * 0.22, hc[2] + R * 0.12), R * 0.07)); b.hard(eye((hc[0] + R * 0.38 * head_len, off - R * 0.22, hc[2] + R * 0.12), R * 0.07))
        for k in range(horns): s = -1 if k % 2 == 0 else 1; b.hard(horn((hc[0] - R * 0.1, off + s * R * 0.25, hc[2] + R * 0.35), (hc[0] - R * 0.6, off + s * R * 0.7, hc[2] + R * 1.3), R * 0.09))
        if mane: b.chain([(hc[0] - R * 0.3, off, hc[2] + R * 0.4), (nb[0], off, nb[2] + R * 0.6), (L * 0.2, off, H + R * 0.9)], R * 0.2, R * 0.12)
    for sx in (-L * 0.38, L * 0.38):
        for sy in (-R * 0.55, R * 0.55):
            top = (sx, sy, H - R * 0.1); knee = (sx - 0.12 * (1 if sx > 0 else -1), sy * 1.1, H * 0.5); foot = (sx + 0.05, sy * 1.15, 0.08)
            b.ball(top, R * 0.36 * bulk); b.cap(top, knee, R * 0.3 * bulk); b.cap(knee, foot, R * 0.22 * bulk); b.ball(foot, R * 0.22, (1.4, 1, 0.8))
    if tail: b.chain([(-L * 0.55, 0, H + R * 0.15), (-L * 0.55 - tail[0] * 0.5, 0, H + R * 0.5), (-L * 0.55 - tail[0], 0, H + R * 0.6 + tail[0] * 0.3)], R * tail[1] * 2, R * tail[1] * 0.6)
    for i in range(spikes): b.hard(horn((-L * 0.45 + i * L * 0.9 / max(1, spikes), 0, H + R * 0.55), (-L * 0.5 + i * L * 0.9 / max(1, spikes), 0, H + R * 1.3), R * 0.12))
    return b.bake(voxel=0.05, disp=disp, scale=scale, skin=skin)

def biped(name, h=1.8, bulk=1.0, arms=2, arm_len=1.0, head=True, hunch=0.0, legs=True, hood=False, belly=0.0, skin='CLOUDS', disp=0.03, scale=0.1, horns=0, claws=False):
    w = 0.22 * bulk; b = Body(name, res=min(0.06, w * 0.33), thr=0.4)
    hip = (0, 0, h * 0.5); chest = (hunch * 0.15, 0, h * 0.75); neck = (hunch * 0.3, 0, h * 0.86)
    b.ball(hip, w * 1.05, (1.1, 0.9, 0.85)); b.cap(hip, chest, w * 0.9); b.ball(chest, w * 1.15, (1.25, 0.85, 1.0))   # bacino, busto, torace
    if belly > 0: b.ball((hunch * 0.05, 0.05, h * 0.6), w * (1.0 + belly), (1.2, 1.0, 1.0))
    b.ball((chest[0], 0, chest[2] + w * 0.15), w * 0.9, (1.6, 0.9, 0.8))                                       # spalle
    if head:
        b.cap(chest, neck, w * 0.35); hc = (neck[0] + hunch * 0.1, 0, h * 0.93); b.ball(hc, w * 0.62, (1.0, 0.9, 1.15))
        b.cap((hc[0] + w * 0.2, 0, hc[2] - w * 0.3), (hc[0] + w * 0.55, 0, hc[2] - w * 0.4), w * 0.22)         # mascella
        b.hard(eye((hc[0] + w * 0.5, w * 0.25, hc[2] + w * 0.1), w * 0.08)); b.hard(eye((hc[0] + w * 0.5, -w * 0.25, hc[2] + w * 0.1), w * 0.08))
        for k in range(horns): s = -1 if k % 2 == 0 else 1; b.hard(horn((hc[0], s * w * 0.3, hc[2] + w * 0.4), (hc[0] - w * 0.4, s * w * 0.9, hc[2] + w * 1.5), w * 0.1))
        if hood: b.hard(cone((hc[0], 0, hc[2] + w * 0.1), w * 0.95, w * 1.6, v=14))
    for i in range(arms):
        s = -1 if i % 2 == 0 else 1; z = h * 0.8 - (i // 2) * 0.22
        sh = (chest[0], s * w * 1.4, z); el = (chest[0] + 0.05, s * w * 1.9, z - 0.42 * arm_len); hd = (chest[0] + 0.25, s * w * 1.7, z - 0.85 * arm_len)
        b.ball(sh, w * 0.42); b.cap(sh, el, w * 0.3); b.ball(el, w * 0.3); b.cap(el, hd, w * 0.26); b.ball(hd, w * 0.3, (1.4, 0.85, 0.8))
        if claws:
            for c in range(3): b.hard(horn((hd[0] + 0.05, hd[1] + (c - 1) * w * 0.2, hd[2]), (hd[0] + 0.3, hd[1] + (c - 1) * w * 0.25, hd[2] - 0.12), w * 0.06))
    if legs:
        for s in (-1, 1):
            hp = (0, s * w * 0.55, h * 0.48); kn = (0.03, s * w * 0.6, h * 0.26); ft = (0.08, s * w * 0.65, 0.06)
            b.cap(hp, kn, w * 0.42); b.ball(kn, w * 0.36); b.cap(kn, ft, w * 0.33); b.ball(ft, w * 0.4, (1.9, 0.9, 0.8))
    else:
        b.cap(hip, (0, 0, 0.1), w * 1.1)  # veste a colonna (Yuki-onna, Spettro)
    return b.bake(voxel=0.045, disp=disp, scale=scale, skin=skin)

def serpent(name, n=14, L=6.0, R=0.4, head_r=0.55, legs=False, wave=0.5, fins=0):
    b = Body(name)
    pts = [(i * L / n - L * 0.4, math.sin(i * 0.7) * wave, R + abs(math.sin(i * 0.45)) * R * 0.6) for i in range(n)]
    for i in range(n - 1): b.cap(pts[i], pts[i + 1], R * (1 - 0.6 * i / n))
    hc = (pts[0][0] - R * 0.5, pts[0][1], pts[0][2] + R * 0.3); b.ball(hc, head_r, (1.4, 1.0, 0.8))
    b.cap((hc[0] - head_r * 0.3, hc[1], hc[2] - head_r * 0.45), (hc[0] - head_r * 1.2, hc[1], hc[2] - head_r * 0.5), head_r * 0.25)
    b.hard(eye((hc[0] - head_r * 0.6, hc[1] + head_r * 0.4, hc[2] + head_r * 0.2), head_r * 0.1)); b.hard(eye((hc[0] - head_r * 0.6, hc[1] - head_r * 0.4, hc[2] + head_r * 0.2), head_r * 0.1))
    if legs:
        for i in (2, 5):
            for s in (-1, 1): b.cap((pts[i][0], pts[i][1] + s * R * 0.8, pts[i][2]), (pts[i][0] + 0.2, pts[i][1] + s * R * 1.6, 0.05), R * 0.35)
    for i in range(fins): b.hard(cone((pts[i * 3 + 1][0], pts[i * 3 + 1][1], pts[i * 3 + 1][2] + R * 0.8), R * 0.5, R * 1.2, v=6))
    return b.bake(voxel=0.05, disp=0.03, scale=0.08, skin='VORONOI')

# =====================================================================
#  BLOCCO 1 — CRIPTE DI SALE
# =====================================================================
export(quadruped("Ratto_Sale", L=1.2, R=0.3, H=0.42, head_len=1.6, tail=(1.3, 0.08), bulk=1.1, scale=0.06), "Ratto_Sale")
o = biped("Berretto_Rosso", h=1.3, bulk=1.35, arm_len=0.8, belly=0.3); hat = cone((0.05, 0, 1.45), 0.26, 0.5, v=12); pick = cube((0.5, 0.18, 0.75), (0.05, 0.55, 0.05)); pickhead = cube((0.5, 0.45, 0.75), (0.3, 0.08, 0.06))
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in (o, hat, pick, pickhead)]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "Berretto_Rosso")
export(biped("Ghoul", h=1.75, bulk=0.75, arm_len=1.5, hunch=0.6, claws=True, disp=0.045), "Ghoul")
export(biped("Scheletro_Sale", h=1.8, bulk=0.5, arm_len=1.0, disp=0.06, scale=0.05), "Scheletro_Sale")
export(quadruped("Barghest", L=1.7, R=0.42, H=0.95, head_len=1.4, mane=True, bulk=1.05), "Barghest")
export(biped("Esploratore_Smarrito", h=1.75, bulk=0.95, hood=True), "Esploratore_Smarrito")
o = biped("Soldato_Aurenne", h=1.85, bulk=1.15); helm = ico((0.03, 0, 1.78), 0.19, 2); sword = cube((0.45, -0.35, 1.0), (0.05, 0.03, 1.1)); shield = cyl((0.1, 0.5, 1.1), 0.38, 0.05, rot=(math.pi / 2, 0, 0), v=20)
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in (o, helm, sword, shield)]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "Soldato_Aurenne")
# Mimic: cassa con bocca carnosa
b = Body("Mimic", res=0.05, thr=0.45); b.ball((0, 0, 0.3), 0.55, (1.0, 0.75, 0.8)); b.ball((0, 0, 0.62), 0.3, (1.0, 0.8, 0.8)); b.cap((0.0, 0, 0.7), (0.45, 0, 0.72), 0.14)  # lingua
for i in range(7):
    for s in (-1, 1): b.hard(horn((-0.42 + i * 0.14, s * 0.3, 0.55), (-0.42 + i * 0.14, s * 0.2, 0.72), 0.03))
o = b.bake(voxel=0.035, disp=0.02, scale=0.08); box = cube((0, 0, 0.3), (1.05, 0.75, 0.6)); lid = cube((0.1, 0, 0.9), (1.05, 0.75, 0.12), rot=(0, -0.95, 0))
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in (o, box, lid)]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "Mimic")
# Annis Faccia Blu (boss 10): gigantessa magra, testa enorme, artigli
export(biped("Annis_Faccia_Blu", h=2.7, bulk=1.25, arm_len=1.9, claws=True, hunch=0.3, disp=0.04), "Annis_Faccia_Blu")
# Gashadokuro (miniboss): scheletro gigante
export(biped("Gashadokuro", h=4.0, bulk=0.9, arm_len=1.3, disp=0.08, scale=0.06), "Gashadokuro")

# =====================================================================
#  BLOCCO 2 — BOSCO ROVESCIATO
# =====================================================================
b = Body("Spiritello_Leshy", res=0.05); b.cap((0, 0, 0.05), (0, 0, 1.0), 0.17); b.ball((0, 0, 0.75), 0.22)
for i in range(6): a = i * 1.05; b.cap((0, 0, 0.55 + i * 0.08), (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.9 + i * 0.15), 0.05)
b.hard(eye((0.17, 0.08, 0.8), 0.04)); b.hard(eye((0.17, -0.08, 0.8), 0.04)); export(b.bake(voxel=0.035, disp=0.05, scale=0.06), "Spiritello_Leshy")
# Jorogumo: ragno con busto femminile
b = Body("Jorogumo", res=0.06); b.cap((-0.45, 0, 0.5), (0.35, 0, 0.55), 0.42); b.ball((0.55, 0, 0.6), 0.32)
for i in range(8):
    a = i * math.pi / 4 + 0.35; r1 = (math.cos(a) * 0.35, math.sin(a) * 0.35, 0.6); r2 = (math.cos(a) * 0.9, math.sin(a) * 0.9, 1.0); r3 = (math.cos(a) * 1.4, math.sin(a) * 1.4, 0.05)
    b.cap(r1, r2, 0.07); b.cap(r2, r3, 0.05)
b.cap((0.6, 0, 0.8), (0.65, 0, 1.25), 0.17); b.ball((0.65, 0, 1.3), 0.22, (0.9, 0.8, 1.3)); b.ball((0.7, 0, 1.65), 0.14); b.hard(cone((0.68, 0, 1.75), 0.2, 0.6, v=12))
for s in (-1, 1): b.cap((0.62, s * 0.22, 1.5), (0.95, s * 0.35, 1.2), 0.05)
export(b.bake(voxel=0.04, disp=0.025, scale=0.08), "Jorogumo")
export(quadruped("Peluda", L=1.9, R=0.5, H=0.9, spikes=6, tail=(1.0, 0.14), skin='VORONOI', scale=0.1), "Peluda")
# Strzyga: due teste, ali
b = Body("Strzyga", res=0.06); o = None
bp = biped("Strzyga_base", h=1.8, bulk=0.85, claws=True)
h2 = Body("Strzyga_h2"); h2.ball((0.02, 0.2, 1.62), 0.13); h2.cap((0, 0.12, 1.45), (0.02, 0.2, 1.6), 0.07); h2.hard(eye((0.13, 0.25, 1.65), 0.025)); h2o = h2.bake(voxel=0.03, disp=0.02)
wings = [cube((s * 0.7, -0.12, 1.25), (1.0, 0.03, 0.55), rot=(0, 0, s * 0.35)) for s in (-1, 1)]
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [bp, h2o] + wings]; bpy.context.view_layer.objects.active = bp; bpy.ops.object.join(); export(bpy.context.active_object, "Strzyga")
export(quadruped("Nue", L=1.7, R=0.45, H=0.95, head_len=1.1, tail=(1.6, 0.1), mane=True, skin='VORONOI'), "Nue")
export(biped("Pellegrino_Senza_Volto", h=2.5, arms=6, head=False, bulk=0.85, arm_len=1.7, hunch=0.2, disp=0.05), "Pellegrino_Senza_Volto")
# Leshy Antico (boss 20): albero camminante
b = Body("Leshy_Antico", res=0.09, thr=0.45); b.cap((0, 0, 0.2), (0, 0, 4.2), 0.75); b.ball((0, 0, 2.6), 1.0, (1.1, 0.9, 1.2))
for i in range(7): a = i * 0.9; b.cap((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.5), (math.cos(a) * 1.9, math.sin(a) * 1.9, 0.05), 0.2)
for s in (-1, 1): b.cap((s * 0.7, 0, 3.1), (s * 1.8, 0.3, 2.6), 0.22); b.cap((s * 1.8, 0.3, 2.6), (s * 2.6, 0.5, 1.4), 0.17)
for i in range(9): a = i * 0.7; b.cap((0, 0, 4.0), (math.cos(a) * 1.6, math.sin(a) * 1.6, 4.6 + (i % 3) * 0.5), 0.12)
b.hard(eye((0.75, 0.25, 2.9), 0.1)); b.hard(eye((0.75, -0.25, 2.9), 0.1)); export(b.bake(voxel=0.07, disp=0.12, scale=0.2, skin='CLOUDS'), "Leshy_Antico")
# Chimera (boss 20 alt): 3 teste, corna
export(quadruped("Chimera", L=2.3, R=0.6, H=1.15, heads=3, horns=2, spikes=4, mane=True, tail=(1.4, 0.14), bulk=1.1), "Chimera")

# =====================================================================
#  BLOCCO 3 — LAGO
# =====================================================================
export(quadruped("Kelpie", L=2.0, R=0.45, H=1.3, head_len=1.5, neck_up=0.9, mane=True, tail=(1.0, 0.12), skin='VORONOI', scale=0.07), "Kelpie")
export(biped("Annegata", h=1.7, bulk=1.25, hunch=0.5, belly=0.4, disp=0.02), "Annegata")
export(quadruped("Cinghiale_Guerra", L=1.9, R=0.6, H=0.85, head_len=1.2, spikes=3, bulk=1.2, tail=(0.4, 0.06)), "Cinghiale_Guerra")
export(serpent("Grootslang_Giovane", n=14, L=6.0, R=0.42, head_r=0.6, legs=True), "Grootslang_Giovane")
# Coro degli Annegati: colonna di corpi fusi
b = Body("Coro_Annegati", res=0.07, thr=0.45)
for i in range(9): a = i * 0.8; r = 0.45 + (i % 3) * 0.1; b.ball((math.cos(a) * r, math.sin(a) * r, 0.4 + i * 0.3), 0.35, (0.9, 0.8, 1.2)); b.ball((math.cos(a) * r * 1.3, math.sin(a) * r * 1.3, 0.85 + i * 0.3), 0.16)
b.cap((0, 0, 0.1), (0, 0, 3.0), 0.5); export(b.bake(voxel=0.05, disp=0.04, scale=0.1), "Coro_Annegati")
# Nuckelavee (boss 30): cavallo senza pelle con cavaliere fuso
hb = quadruped("Nuckelavee", L=2.2, R=0.5, H=1.25, head_len=1.4, tail=(0.8, 0.1), disp=0.05, scale=0.07)
rb = Body("Nuck_rider"); rb.cap((0.2, 0, 1.6), (0.3, 0, 2.6), 0.28); rb.ball((0.35, 0, 2.8), 0.3, (1.0, 0.9, 1.2))
for s in (-1, 1): rb.cap((0.3, s * 0.3, 2.45), (0.9, s * 0.55, 1.5), 0.12); rb.cap((0.9, s * 0.55, 1.5), (1.3, s * 0.5, 1.4), 0.09)
rb.hard(eye((0.6, 0, 2.85), 0.09)); ro = rb.bake(voxel=0.04, disp=0.04)
bpy.ops.object.select_all(action='DESELECT'); hb.select_set(True); ro.select_set(True); bpy.context.view_layer.objects.active = hb; bpy.ops.object.join(); export(bpy.context.active_object, "Nuckelavee")

# =====================================================================
#  BLOCCO 4 — CALDERA BIANCA
# =====================================================================
export(quadruped("Salamandra_Brina", L=1.6, R=0.3, H=0.32, head_len=1.4, spikes=6, tail=(1.6, 0.1), skin='VORONOI', scale=0.06), "Salamandra_Brina")
b = Body("Fuoco_Freddo", res=0.05, thr=0.4)
for i in range(7): b.ball((random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), 0.25 + i * 0.22), 0.36 - i * 0.04, (1.0, 1.0, 1.4))
export(b.bake(voxel=0.035, disp=0.06, scale=0.1), "Fuoco_Freddo")
export(biped("Jotun_Caldera", h=3.4, bulk=1.9, arm_len=1.6, horns=2, belly=0.2, disp=0.06, scale=0.15), "Jotun_Caldera")
export(biped("Yuki_Onna", h=2.2, bulk=0.8, legs=False, arm_len=1.1, disp=0.01), "Yuki_Onna")
o = biped("Discensore_Gelato", h=1.8, bulk=1.05, hood=True); ice = [ico((random.uniform(-0.3, 0.3), random.uniform(-0.25, 0.25), random.uniform(0.3, 1.6)), random.uniform(0.07, 0.15), 1) for _ in range(9)]; pick = cube((0.5, 0.15, 1.0), (0.04, 0.65, 0.04))
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [o, pick] + ice]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "Discensore_Gelato")
# Cuore di Ghiaccio: cristallo gigante
b = Body("Cuore_Ghiaccio", res=0.08); b.ball((0, 0, 1.5), 1.1, (0.8, 0.8, 1.4))
cr = b.bake(voxel=0.06, disp=0.3, scale=0.5, skin='VORONOI'); shards = [horn((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.6), (math.cos(a) * 1.5, math.sin(a) * 1.5, 1.9), 0.2, v=6) for a in [i * math.pi / 4 for i in range(8)]]; heart = ico((0, 0, 1.5), 0.45, 2)
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [cr, heart] + shards]; bpy.context.view_layer.objects.active = cr; bpy.ops.object.join(); export(bpy.context.active_object, "Cuore_Ghiaccio")
o = biped("Surtr_Capovolto", h=4.2, bulk=2.2, arm_len=1.9, horns=2, disp=0.08, scale=0.2); sword = cube((1.4, 0.4, 2.1), (0.14, 0.05, 3.4)); crown = [horn((math.cos(a) * 0.25, math.sin(a) * 0.25, 4.0), (math.cos(a) * 0.5, math.sin(a) * 0.5, 4.7), 0.06, v=6) for a in [i * math.pi / 3 for i in range(6)]]
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [o, sword] + crown]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "Surtr_Capovolto")

# =====================================================================
#  CAVALCATURE, FAMIGLI, NPC
# =====================================================================
export(quadruped("Cavalcatura_Cavallo", L=2.1, R=0.5, H=1.4, head_len=1.6, neck_up=1.0, mane=True, tail=(0.9, 0.1), disp=0.02), "Cavalcatura_Cavallo")
export(quadruped("Cavalcatura_Cervo", L=1.9, R=0.42, H=1.45, head_len=1.4, neck_up=1.1, horns=4, tail=(0.3, 0.06), disp=0.02), "Cavalcatura_Cervo")
export(quadruped("Famiglio_Salamandra", L=0.7, R=0.13, H=0.13, head_len=1.4, spikes=3, tail=(0.7, 0.1), skin='VORONOI', scale=0.03), "Famiglio_Salamandra")
b = Body("Famiglio_Corvo", res=0.03, thr=0.5); b.ball((0, 0, 0.2), 0.12, (1.7, 1.0, 1.0)); b.ball((0.2, 0, 0.28), 0.075); b.cap((-0.18, 0, 0.2), (-0.36, 0, 0.18), 0.04)
b.hard(cone((0.31, 0, 0.27), 0.03, 0.11, rot=(0, math.pi / 2, 0), v=8)); [b.hard(cube((0, s * 0.17, 0.23), (0.28, 0.24, 0.015), rot=(s * 0.3, 0, 0))) for s in (-1, 1)]; b.hard(eye((0.24, 0.05, 0.31), 0.015)); b.hard(eye((0.24, -0.05, 0.31), 0.015))
export(b.bake(voxel=0.015, disp=0.01, scale=0.03, ratio=0.5), "Famiglio_Corvo")
b = Body("Famiglio_Lucciola", res=0.02, thr=0.5); b.ball((0, 0, 0.1), 0.06, (1.6, 1.0, 1.0)); b.ball((0.07, 0, 0.11), 0.045); [b.hard(cube((0, s * 0.07, 0.13), (0.09, 0.12, 0.004))) for s in (-1, 1)]
export(b.bake(voxel=0.01, disp=0.0, ratio=0.5), "Famiglio_Lucciola")
export(biped("Famiglio_Spettro", h=1.1, bulk=0.5, legs=False, arm_len=0.6, disp=0.01), "Famiglio_Spettro")
export(biped("NPC_Sela", h=1.72, bulk=0.85, hood=True), "NPC_Sela")
o = biped("NPC_Ghorza", h=2.0, bulk=1.35, arm_len=1.2); tusks = [horn((0.15, s * 0.07, 1.78), (0.22, s * 0.1, 1.92), 0.02, v=6) for s in (-1, 1)]
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [o] + tusks]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "NPC_Ghorza")
o = biped("NPC_Brannoc", h=1.45, bulk=1.4, arm_len=0.8, belly=0.3); beard = cone((0.14, 0, 1.15), 0.16, 0.5, v=10); hammer = cube((0.5, 0.15, 0.9), (0.06, 0.06, 0.75)); hh = cube((0.5, 0.15, 1.3), (0.22, 0.14, 0.14))
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in (o, beard, hammer, hh)]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "NPC_Brannoc")
o = biped("NPC_Orwen", h=1.85, bulk=1.0); cloak = cone((0, 0, 0.9), 0.42, 1.5, v=16)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); cloak.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "NPC_Orwen")
o = biped("NPC_Maud", h=1.6, bulk=0.85, hood=True); basket = cyl((0.38, 0.12, 0.9), 0.16, 0.22, v=12)
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); basket.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); export(bpy.context.active_object, "NPC_Maud")
export(biped("NPC_Oste", h=1.75, bulk=1.3, belly=0.5), "NPC_Oste")
export(biped("Errante_Citta", h=1.75, bulk=0.72, hunch=0.7, arm_len=1.2, disp=0.02), "Errante_Citta")

# =====================================================================
#  PROP ORGANICI: LA BOCCA (gengive di carne) — gli altri prop restano dalla v2
# =====================================================================
b = Body("La_Bocca", res=0.12, thr=0.45)
for i in range(20): a = i * math.pi / 10; b.ball((math.cos(a) * 3.2, math.sin(a) * 3.2, 0.1), 1.1, (1.0, 1.0, 0.7))
for i in range(20): a = i * math.pi / 10 + 0.15; b.ball((math.cos(a) * 3.6, math.sin(a) * 3.6, 0.7), 0.7)
b.ball((0, 0, -1.2), 2.6, (1, 1, 0.8), neg=True)  # svuota la gola
for i in range(14): a = i * 2 * math.pi / 14; r = random.uniform(4.6, 5.6); b.ball((math.cos(a) * r, math.sin(a) * r, random.uniform(0.3, 1.5)), 0.45, (0.9, 0.6, 1.1))
teeth = [horn((math.cos(a) * 2.6, math.sin(a) * 2.6, 0.9), (math.cos(a) * 2.0, math.sin(a) * 2.0, 1.9), 0.2, v=7) for a in [i * math.pi / 9 for i in range(18)]]
beam = cube((3.9, 0, 2.6), (0.35, 0.35, 5.2), rot=(0, 0.4, 0)); arm = cube((0.8, 0, 4.8), (6.8, 0.3, 0.3)); drum = cyl((3.9, 0.5, 4.4), 0.42, 0.8, rot=(math.pi / 2, 0, 0), v=12); chain = cyl((0, 0, 2.4), 0.05, 4.8, v=6); hook = torus((0, 0, 0.1), 0.25, 0.05, rot=(math.pi / 2, 0, 0)); throat = cyl((0, 0, -3.0), 2.5, 6.0, v=24)
for x in teeth: x.select_set(False)
flesh = b.bake(voxel=0.09, disp=0.08, scale=0.25)
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [flesh, beam, arm, drum, chain, hook, throat] + teeth]; bpy.context.view_layer.objects.active = flesh; bpy.ops.object.join(); export(bpy.context.active_object, "La_Bocca")
print("MODELLI V3 ESPORTATI in", OUT)
