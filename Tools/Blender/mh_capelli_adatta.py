"""(20 nov) Capelli MakeHuman adattati alla testa MetaHuman (stesso metodo di mh_abiti_adatta.py: scheletro nelle proporzioni MetaHuman, poi scala del cranio e shrinkwrap sul volto).
1) importa il corpo MetaHuman (glTF esportato da gola_mh_esporta_corpo.py) e un personaggio MakeHuman vestito (Content_Raw/NPC)
2) mette lo scheletro MakeHuman nelle proporzioni MetaHuman: ogni osso va dalla giuntura MetaHuman alla successiva (gli abiti, legati
   allo scheletro MakeHuman, si allungano e si spostano con lui)
3) gli abiti vengono spinti fuori dal corpo dove entrerebbero (shrinkwrap "fuori", 12 mm: a 6 mm le spalle bucavano le maniche piegando il braccio)
4) esporta gli abiti come mesh statica (senza scheletro): pesi e scheletro MetaHuman li mette gola_mh_abiti_import.py in Unreal,
   cosi l'orientamento delle ossa resta quello vero.
Uso: blender -b --python mh_abiti_adatta.py -- <npc.fbx> <uscita.fbx> [anteprima.png]
"""
import bpy, sys, mathutils, math
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NPC = argv[0] if len(argv) > 0 else "D:/LaGola/Content_Raw/NPC/SK_Umano_02_DonnaAdulta.fbx"
OUT = argv[1] if len(argv) > 1 else "D:/LaGola/Content_Raw/MetaHuman/SM_MH_Capelli_Treccia.fbx"
PREV = argv[2] if len(argv) > 2 else OUT.replace(".fbx", "_anteprima.png")
MH = "D:/LaGola/Content_Raw/MetaHuman/SKM_Body_MH.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=MH)
mh_arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
mh_body = max((o for o in bpy.context.scene.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
for o in list(bpy.context.scene.objects):
    if o.type == 'MESH' and o != mh_body: bpy.data.objects.remove(o)
J = {b.name: mh_arm.matrix_world @ b.head_local for b in mh_arm.data.bones}
mh_names = set(J.keys())

prima = set(bpy.context.scene.objects)
bpy.ops.import_scene.fbx(filepath=NPC)
nuovi = [o for o in bpy.context.scene.objects if o not in prima]
arm = next(o for o in nuovi if o.type == 'ARMATURE')
capelli = [o for o in nuovi if o.type == 'MESH' and any(k in o.name.lower() for k in ("braid", "short0", "bob0", "long0", "ponytail", "hair"))]
corpo_npc = next((o for o in nuovi if o.type == 'MESH' and o.name.endswith("_Corpo")), None)
for o in nuovi:
    if o.type == 'MESH' and o not in capelli and o != corpo_npc: bpy.data.objects.remove(o)
print("CAPELLI", [o.name for o in capelli], "corpo", corpo_npc.name if corpo_npc else None)

# --- 2) scheletro MakeHuman nelle proporzioni MetaHuman
DEST = {   # osso MakeHuman -> (giuntura MetaHuman di partenza, giuntura MetaHuman di arrivo)
    "pelvis": ("pelvis", "spine_01"), "spine_01": ("spine_01", "spine_03"), "spine_02": ("spine_03", "spine_05"), "spine_03": ("spine_05", "neck_01"),
    "neck_01": ("neck_01", "head"),
}
for s in ("l", "r"):
    DEST.update({"clavicle_" + s: ("clavicle_" + s, "upperarm_" + s), "upperarm_" + s: ("upperarm_" + s, "lowerarm_" + s), "lowerarm_" + s: ("lowerarm_" + s, "hand_" + s),
                 "thigh_" + s: ("thigh_" + s, "calf_" + s), "calf_" + s: ("calf_" + s, "foot_" + s), "foot_" + s: ("foot_" + s, "ball_" + s)})
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for eb in arm.data.edit_bones: eb.inherit_scale = 'NONE'
bpy.ops.object.mode_set(mode='POSE')
aw = arm.matrix_world; awi = aw.inverted()
def ordine(b, out):
    out.append(b)
    for c in b.children: ordine(c, out)
seq = []
for b in arm.data.bones:
    if b.parent is None: ordine(b, seq)
for b in seq:
    pb = arm.pose.bones[b.name]
    rest = b.matrix_local.copy()                          # spazio dell'armatura
    h0 = rest.to_translation(); t0 = (b.tail_local - b.head_local)
    if b.name in DEST and all(n in mh_names for n in DEST[b.name]):
        a, z = DEST[b.name]; h1 = awi @ J[a]; t1 = (awi @ J[z]) - h1
        if t1.length < 1e-4: t1 = t0.copy()
        q = t0.normalized().rotation_difference(t1.normalized())
        sc = t1.length / max(t0.length, 1e-4)
        rot = (q.to_matrix() @ rest.to_3x3()).normalized()
        m = mathutils.Matrix.Translation(h1) @ rot.to_4x4() @ mathutils.Matrix.Diagonal((1.0, sc, 1.0, 1.0))
        pb.matrix = m
    elif b.name in mh_names and b.parent is None:
        pb.matrix = mathutils.Matrix.Translation(awi @ J[b.name]) @ rest.to_3x3().to_4x4()
    bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode='OBJECT')

# --- 3) capelli: seguono la testa (posa), poi scalati sulla misura del cranio MetaHuman e spinti fuori dal volto
prima_v = set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath="D:/LaGola/Content_Raw/MetaHuman/SKM_Face_MH.glb")
fv = [o for o in bpy.context.scene.objects if o not in prima_v]
volto = max((o for o in fv if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
farm = next((o for o in fv if o.type == 'ARMATURE'), None)
if farm and "head" in farm.data.bones:   # il volto esportato ha un'origine sua: lo si porta sulla giuntura della testa del corpo
    delta = (farm.matrix_world @ farm.data.bones["head"].head_local) - J["head"]
    volto.parent = None; volto.matrix_world = mathutils.Matrix.Translation(-delta) @ volto.matrix_world
    print("VOLTO spostato di", tuple(round(x, 3) for x in delta))
for o in fv:
    if o != volto: bpy.data.objects.remove(o)
deps = bpy.context.evaluated_depsgraph_get()
def larghezza_testa(o, z0):
    ev = o.evaluated_get(deps); me = ev.to_mesh(); mw = o.matrix_world
    xs = [(mw @ v.co) for v in me.vertices]; xs = [p for p in xs if p.z > z0]
    w = (max(p.x for p in xs) - min(p.x for p in xs)) if xs else 0.0; ev.to_mesh_clear(); return w
jh = J["head"]
w_mh = larghezza_testa(volto, jh.z + 0.02)
w_npc = larghezza_testa(corpo_npc, (arm.matrix_world @ arm.pose.bones["head"].head).z + 0.02) if corpo_npc else w_mh
s = w_mh / max(w_npc, 1e-4)
print("CRANIO mh %.3f npc %.3f scala %.3f" % (w_mh, w_npc, s))
cap = []
for o in capelli:
    ev = o.evaluated_get(deps); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps)
    n = bpy.data.objects.new(o.name.split(".")[-1], me); bpy.context.scene.collection.objects.link(n); n.matrix_world = o.matrix_world.copy()
    bpy.context.view_layer.objects.active = n; bpy.ops.object.select_all(action='DESELECT'); n.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    hp = arm.matrix_world @ arm.pose.bones["head"].head
    for v in n.data.vertices: v.co = jh + (v.co - hp) * s
    sw = n.modifiers.new("fuori", 'SHRINKWRAP'); sw.target = volto; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'OUTSIDE'; sw.offset = 0.003
    for md in list(n.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    for i, uvl in enumerate(n.data.uv_layers): uvl.name = "UVMap" if i == 0 else "UVMap_%d" % i
    cap.append(n)
for o in capelli: bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT')
for n in cap: n.select_set(True)
bpy.context.view_layer.objects.active = cap[0]
if len(cap) > 1: bpy.ops.object.join()
ch = bpy.context.view_layer.objects.active; ch.name = "SM_MH_Capelli"
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = 900; sc.render.resolution_y = 600
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.6
mh_body.hide_render = True
for ang, nome in [(0, "fronte"), (90, "lato"), (180, "retro")]:
    r = math.radians(ang); cam.location = (2.0 * math.sin(r) + jh.x, -2.0 * math.cos(r) + jh.y, jh.z + 0.05); cam.rotation_euler = (math.radians(90), 0, r)
    sc.render.filepath = PREV.replace(".png", "_%s.png" % nome); bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action='DESELECT'); ch.select_set(True); bpy.context.view_layer.objects.active = ch
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={'MESH'}, path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE', add_leaf_bones=False)
print("ESPORTATO", OUT, len(ch.data.vertices))
