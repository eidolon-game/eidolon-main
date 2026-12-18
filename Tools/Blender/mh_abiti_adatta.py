"""(20 nov) Abiti medievali MakeHuman adattati al corpo modello MetaHuman.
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
OUT = argv[1] if len(argv) > 1 else "D:/LaGola/Content_Raw/MetaHuman/SM_MH_Abiti_Vichingo.fbx"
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
abiti = [o for o in nuovi if o.type == 'MESH' and any(k in o.name.lower() for k in ("tunic", "pants", "boots", "shirt", "dress", "robe", "vest", "shoes", "trousers", "coat", "cloak"))]
for o in nuovi:
    if o.type == 'MESH' and o not in abiti: bpy.data.objects.remove(o)
print("ABITI", [o.name for o in abiti])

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

# --- 3) abiti cotti nella posa nuova, poi fuori dal corpo
uniti = []
deps = bpy.context.evaluated_depsgraph_get()
for o in abiti:
    ev = o.evaluated_get(deps); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps)
    n = bpy.data.objects.new(o.name.split(".")[-1], me); bpy.context.scene.collection.objects.link(n); n.matrix_world = o.matrix_world.copy()
    sw = n.modifiers.new("fuori", 'SHRINKWRAP'); sw.target = mh_body; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'OUTSIDE'; sw.offset = 0.012
    sm = n.modifiers.new("liscio", 'CORRECTIVE_SMOOTH'); sm.factor = 0.5; sm.iterations = 4; sm.scale = 1.0
    bpy.context.view_layer.objects.active = n
    for md in list(n.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    for i, uvl in enumerate(n.data.uv_layers): uvl.name = "UVMap" if i == 0 else "UVMap_%d" % i   # stesso nome su tutti: unendo, Blender accoppia le UV per nome (prima tunica e pantaloni le perdevano)
    uniti.append(n)
for o in abiti: bpy.data.objects.remove(o)
bpy.data.objects.remove(arm)
bpy.ops.object.select_all(action='DESELECT')
for n in uniti: n.select_set(True)
bpy.context.view_layer.objects.active = uniti[0]
bpy.ops.object.join(); abito = bpy.context.view_layer.objects.active; abito.name = "SM_MH_Abiti"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
print("ABITO", len(abito.data.vertices), "materiali", [m.name for m in abito.data.materials])

# --- anteprima: davanti, lato, dietro (Workbench)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = 1200; sc.render.resolution_y = 700
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.0
for i, (ang, nome) in enumerate([(0, "fronte"), (90, "lato"), (180, "retro")]):
    r = math.radians(ang); cam.location = (3.0 * math.sin(r), -3.0 * math.cos(r), 0.9); cam.rotation_euler = (math.radians(90), 0, r)
    sc.render.filepath = PREV.replace(".png", "_%s.png" % nome); bpy.ops.render.render(write_still=True)

# --- 4) esporta solo gli abiti
bpy.ops.object.select_all(action='DESELECT'); abito.select_set(True); bpy.context.view_layer.objects.active = abito
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={'MESH'}, path_mode='COPY', embed_textures=True, mesh_smooth_type='FACE', add_leaf_bones=False)
print("ESPORTATO", OUT)
