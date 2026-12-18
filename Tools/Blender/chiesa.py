# LA CHIESA DELLA FIAMMA VIGILE (15 nov) — Brendon: "non voglio un tempio, voglio una chiesa per la religione".
# Chiesa di borgo romanico-gotica in pietra, a misura vera (metri): navata con contrafforti, finestre ogivali, rosone, portale strombato,
# abside semicircolare, campanile con cella campanaria e cuspide; in cima, al posto della croce, la FIAMMA di ferro del culto.
# Facciata verso -Y (la porta del gioco sta a y = -2,56 m), navata verso +Y. Nomi dei materiali riconosciuti da GolaCittaMateriali.cpp:
# pietra -> old_stone_wall, tegole -> coppi, legno -> legno scrostato; vetro e ferro restano col loro colore.
# Uso: blender.exe -b -P chiesa.py  ->  D:\LaGola\Content_Raw\Env\SM_Soglia_Chiesa.fbx
import bpy, bmesh, math, random
from mathutils import Vector as V, noise
OUT = r"D:\LaGola\Content_Raw\Env\SM_Soglia_Chiesa.fbx"
rng = random.Random(7)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

def mat(nome, col, rough=0.8, metal=0.0, emis=None):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emis: b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = 1.0
    return m
PIETRA = mat("M_Pietra_Chiesa", (0.55, 0.52, 0.48)); PIETRA2 = mat("M_Pietra_Cornici", (0.62, 0.6, 0.55))
TEGOLE = mat("M_Tegole_Chiesa", (0.35, 0.33, 0.32)); LEGNO = mat("M_Legno_Portale", (0.3, 0.2, 0.12))
VETRO = mat("M_Vetro_Piombato", (0.02, 0.02, 0.025), 0.15)   # vetro scuro senza bagliore: in gioco sembrava un pannello chiaro; FERRO = mat("M_Ferro_Fiamma", (0.12, 0.11, 0.1), 0.5, 1.0)
FERRO = mat("M_Ferro_Fiamma", (0.12, 0.11, 0.1), 0.5, 1.0)
BRONZO = mat("M_Ferro_Campana", (0.35, 0.25, 0.12), 0.4, 1.0)
parts = []
def link(o, m): o.data.materials.clear(); o.data.materials.append(m); parts.append(o); return o
def box(c, s, m, bev=0.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bev > 0: b = o.modifiers.new("b", 'BEVEL'); b.width = bev; b.segments = 1
    return link(o, m)
def cyl(c, r, h, m, n=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=n, location=c, rotation=rot); return link(bpy.context.object, m)
def prisma(pts2d, y0, y1, m, asse='Y'):
    """estrude un profilo (x,z) lungo Y da y0 a y1"""
    me = bpy.data.meshes.new("p"); bm = bmesh.new(); n = len(pts2d)
    a = [bm.verts.new((x, y0, z)) for x, z in pts2d]; b = [bm.verts.new((x, y1, z)) for x, z in pts2d]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); return link(o, m)
def ogiva(cx, z0, w, h, n=10):
    """profilo di un arco a sesto acuto (x,z), base a z0, larghezza w, altezza totale h"""
    r = w * 0.85; pts = [(cx - w / 2, z0), (cx + w / 2, z0)]; za = z0 + h - math.sqrt(max(r * r - (r - w / 2) ** 2, 0))
    arco = []   # lato destro, dall'imposta alla chiave (centro dell'arco a sinistra)
    amax = math.acos((r - w / 2) / r)
    for i in range(n + 1): ang = amax * i / n; arco.append((cx + w / 2 - r + r * math.cos(ang), za + r * math.sin(ang)))
    pts += arco
    for x, z in reversed(arco[:-1]): pts.append((2 * cx - x, z))
    return pts
def finestra_lato(xf, y, z0, w, h, verso):
    """finestra ogivale su una parete laterale: cornice di pietra e davanti il vetro piombato"""
    for spess, mm, sc, sporg, dz in ((0.16, PIETRA2, 1.28, 0.04, -0.15), (0.1, VETRO, 1.0, 0.13, 0.0)):
        prof = [(px * sc, (pz - z0) * sc + z0 + dz) for px, pz in ogiva(0, z0, w, h)]
        o = prisma(prof, -spess / 2, spess / 2, mm); o.rotation_euler = (0, 0, math.pi / 2); o.location = (xf + verso * sporg, y, 0)
def stonify(o, amp=0.05, sc=0.9):
    """pietra non perfetta: suddivide e gonfia appena le superfici"""
    o.modifiers.new("r", 'REMESH').voxel_size = 0.18; o.modifiers["r"].mode = 'VOXEL'
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="r")
    for v in o.data.vertices: v.co += v.normal * amp * noise.fractal(v.co * sc, 0.8, 2.0, 3)

# ---------------- NAVATA ----------------
Y0, Y1, XW, H = -2.45, 9.5, 4.0, 9.0
for k in range(3): box((0, Y0 - 0.9 + k * 0.3, 0.12 + k * 0.0), (6.4 - k * 0.6, 0.6, 0.24 + k * 0.24), PIETRA2, 0.02)   # gradini del sagrato
navata = box((0, (Y0 + Y1) / 2, H / 2), (XW * 2, Y1 - Y0, H), PIETRA, 0); stonify(navata, 0.06)
zoc = box((0, (Y0 + Y1) / 2, 0.45), (XW * 2 + 0.3, Y1 - Y0 + 0.3, 0.9), PIETRA2, 0.05)   # zoccolo
corn = box((0, (Y0 + Y1) / 2, H + 0.1), (XW * 2 + 0.5, Y1 - Y0 + 0.2, 0.25), PIETRA2, 0.04)   # cornicione
# tetto a capanna ripido, con le tegole a file
P = 4.8
for sx in (-1, 1):
    L = math.hypot(XW + 0.5, P); nfile = int(L / 0.32)
    for i in range(nfile):
        t = (i + 0.5) / nfile; x = sx * (XW + 0.5) * (1 - t); z = H + 0.2 + P * t
        box((x, (Y0 + Y1) / 2, z), (0.36, Y1 - Y0 + 0.9, 0.07), TEGOLE, 0.01, (0, sx * math.atan2(P, XW + 0.5), 0))
cyl((0, (Y0 + Y1) / 2, H + 0.25 + P), 0.14, Y1 - Y0 + 0.9, TEGOLE, 8, (math.pi / 2, 0, 0))   # colmo
# timpano della facciata (triangolo di pietra) e del retro
for y, d in ((Y0 - 0.02, -1), (Y1 - 0.4, 1)):
    o = prisma([(-XW - 0.3, H), (XW + 0.3, H), (0, H + P + 0.2)], y, y + 0.42, PIETRA)
# contrafforti a gradoni
for sx in (-1, 1):
    for k in range(5):
        y = Y0 + 0.9 + k * 2.4
        box((sx * (XW + 0.45), y, 3.2), (0.9, 0.8, 6.4), PIETRA2, 0.04)
        box((sx * (XW + 0.3), y, 7.0), (0.6, 0.7, 1.6), PIETRA2, 0.04)
        box((sx * (XW + 0.7), y, 6.55), (0.6, 0.8, 0.5), PIETRA2, 0.02, (0, sx * 0.6, 0))
        if k < 4: finestra_lato(sx * (XW + 0.01), y + 1.2, 3.2, 1.1, 4.0, sx)
# contrafforti d'angolo in facciata
for sx in (-1, 1): box((sx * (XW - 0.1), Y0 - 0.35, 4.5), (0.9, 0.9, 9.0), PIETRA2, 0.04)

# ---------------- FACCIATA: portale strombato e rosone ----------------
for k in range(4):   # archivolti: archi sempre più piccoli e più indietro
    w = 3.4 - k * 0.45; h = 5.4 - k * 0.45
    prisma(ogiva(0, 0.0, w, h), Y0 - 0.5 + k * 0.12, Y0 - 0.36 + k * 0.12, PIETRA2 if k % 2 == 0 else PIETRA)
prisma(ogiva(0, 0.0, 1.6, 3.3), Y0 - 0.14, Y0 - 0.06, LEGNO)   # battenti (la porta vera del gioco sta davanti)
box((0, Y0 - 0.55, 0.15), (3.8, 0.4, 0.3), PIETRA2, 0.02)
# rosone: cerchio di vetro, anello di pietra, raggi
rz = 7.0
cyl((0, Y0 - 0.06, rz), 1.35, 0.1, VETRO, 32, (math.pi / 2, 0, 0))
bpy.ops.mesh.primitive_torus_add(major_radius=1.42, minor_radius=0.16, location=(0, Y0 - 0.12, rz), rotation=(math.pi / 2, 0, 0)); link(bpy.context.object, PIETRA2)
for k in range(12):
    a = k / 12 * 2 * math.pi
    box((math.cos(a) * 0.68, Y0 - 0.12, rz + math.sin(a) * 0.68), (1.3, 0.1, 0.07), PIETRA2, 0.01, (0, -a, 0))
cyl((0, Y0 - 0.14, rz), 0.25, 0.14, PIETRA2, 16, (math.pi / 2, 0, 0))

# ---------------- ABSIDE ----------------
ab = cyl((0, Y1, 3.6), XW - 0.3, 7.2, PIETRA, 32); stonify(ab, 0.05)
bpy.ops.mesh.primitive_cone_add(radius1=XW + 0.1, radius2=0.2, depth=3.2, vertices=32, location=(0, Y1, 8.8)); link(bpy.context.object, TEGOLE)
for k in range(5):
    a = -math.pi / 2 + (k + 0.5) / 5 * math.pi; c = V((math.sin(a) * (XW - 0.2), Y1 + math.cos(a) * (XW - 0.2), 0))
    box((c.x * 1.06, c.y + (c.y - Y1) * 0.06, 3.3), (0.6, 0.6, 6.6), PIETRA2, 0.03, (0, 0, -a))

# ---------------- CAMPANILE ----------------
TX, TY, TS, TH = XW + 2.0, Y0 + 1.6, 3.8, 21.0
tor = box((TX, TY, TH / 2), (TS, TS, TH), PIETRA, 0); stonify(tor, 0.05)
for z in (6.5, 13.0): box((TX, TY, z), (TS + 0.3, TS + 0.3, 0.3), PIETRA2, 0.03)   # marcapiani
for sx in (-1, 1):
    for sy in (-1, 1): box((TX + sx * TS / 2, TY + sy * TS / 2, TH / 2), (0.55, 0.55, TH + 0.2), PIETRA2, 0.03)   # spigoli rinforzati
# feritoie
for z in (4.0, 9.5):
    for sx in (-1, 1): box((TX + sx * (TS / 2 + 0.01), TY, z), (0.06, 0.25, 1.1), VETRO, 0)
# cella campanaria: bifore aperte su quattro lati (buio dentro) e la campana
for ang in range(4):
    a = ang * math.pi / 2
    for off in (-0.62, 0.62):
        o = prisma(ogiva(0, 0, 0.95, 2.6), -0.08, 0.08, VETRO); o.rotation_euler = (0, 0, a); o.location = (TX + math.sin(a) * (TS / 2 + 0.02) + math.cos(a) * off, TY - math.cos(a) * (TS / 2 + 0.02) + math.sin(a) * off, 16.3)
box((TX, TY, TH + 0.15), (TS + 0.5, TS + 0.5, 0.3), PIETRA2, 0.04)
bpy.ops.mesh.primitive_cone_add(radius1=0.75, radius2=0.35, depth=1.1, vertices=20, location=(TX, TY, 17.4)); link(bpy.context.object, BRONZO)
# cuspide ottagonale con pinnacoli
bpy.ops.mesh.primitive_cone_add(radius1=TS * 0.62, radius2=0.08, depth=11.0, vertices=8, location=(TX, TY, TH + 0.3 + 5.5), rotation=(0, 0, math.pi / 8)); link(bpy.context.object, TEGOLE)
for sx in (-1, 1):
    for sy in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(radius1=0.3, radius2=0.02, depth=2.0, vertices=8, location=(TX + sx * TS / 2, TY + sy * TS / 2, TH + 1.3)); link(bpy.context.object, PIETRA2)
# la FIAMMA VIGILE in cima: asta, anello e fiamma di ferro battuto
cyl((TX, TY, TH + 11.6), 0.05, 1.8, FERRO, 8)
bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.04, location=(TX, TY, TH + 12.4), rotation=(math.pi / 2, 0, 0)); link(bpy.context.object, FERRO)
for k, (dx, hh) in enumerate(((0, 1.0), (-0.16, 0.6), (0.16, 0.7))):
    bpy.ops.mesh.primitive_cone_add(radius1=0.14, radius2=0.0, depth=hh, vertices=8, location=(TX + dx, TY, TH + 12.4 + hh / 2 - 0.1)); link(bpy.context.object, FERRO)

# ---------------- unisci ed esporta ----------------
for o in parts:
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); ch = bpy.context.object; ch.name = "SM_Soglia_Chiesa"
ch.rotation_euler = (0, 0, math.pi)   # (15 nov) l esportazione FBX ribalta Y: senza questo giro in gioco la facciata guardava indietro
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for p in ch.data.polygons: p.use_smooth = False
import os; os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', axis_forward='-Y', axis_up='Z')
print("CHIESA", len(ch.data.polygons), "facce", ch.dimensions[:], flush=True)
