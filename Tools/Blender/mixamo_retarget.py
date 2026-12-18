"""La Gola — riadatta animazioni Mixamo (scheletro mixamorig, posa a T) al corpo del giocatore (MakeHuman, posa ad A).
Uso: blender -b --python mixamo_retarget.py -- <cartella_fbx_mixamo> <uscita.fbx>
L'elenco delle animazioni (file -> nome azione) e' in LISTA qui sotto. Ogni azione esce come 'Armature|<Nome>' e in Unreal diventa A_Gola_Corpo_<Nome>.
Metodo: per ogni osso mappato, rotazione nel mondo della sorgente rispetto alla sua posa di riposo, applicata alla posa di riposo del bersaglio
gia' allineata alla direzione dell'osso sorgente (cosi' la posa a T e quella ad A combaciano). Il bacino resta sul posto (niente spostamento
orizzontale: lo fa il gioco), si tiene solo l'alzarsi e abbassarsi, scalato con l'altezza."""
import bpy, sys, os
from mathutils import Matrix, Vector, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:]
SRC_DIR, OUT = argv[0], argv[1]
GOLA_FBX = "D:/LaGola/Content_Raw/Creatures/SK_Gola_Corpo.fbx"

LISTA = [
    ("great sword slash.fbx", "Pesante"),
    ("great sword slash (3).fbx", "Squarcio"),
    ("standing melee attack downward.fbx", "Rintocco"),
    ("standing melee attack backhand.fbx", "Spezzaguardia"),
    ("standing melee attack 360 high.fbx", "Mietitura"),
    ("great sword slide attack.fbx", "AffondoPesante"),
    ("standing melee attack kick ver. 1.fbx", "Spallata"),
    ("great sword jump attack.fbx", "Picchiata"),
    ("sword and shield slash.fbx", "Leggero1"),
    ("sword and shield slash (2).fbx", "Leggero2"),
    ("sword and shield slash (3).fbx", "Leggero3"),
]

# bersaglio (Gola) <- sorgente (Mixamo)
MAPPA = {
    "pelvis_root": "Hips",
    "spine05": "Spine", "spine04": "Spine", "spine03": "Spine1", "spine02": "Spine1", "spine01": "Spine2",
    "neck01": "Neck", "neck02": "Neck", "neck03": "Neck", "head": "Head",
    "clavicle.L": "LeftShoulder", "shoulder01.L": "LeftShoulder", "upperarm01.L": "LeftArm", "upperarm02.L": "LeftArm",
    "lowerarm01.L": "LeftForeArm", "lowerarm02.L": "LeftForeArm", "hand_l": "LeftHand",
    "clavicle.R": "RightShoulder", "shoulder01.R": "RightShoulder", "upperarm01.R": "RightArm", "upperarm02.R": "RightArm",
    "lowerarm01.R": "RightForeArm", "lowerarm02.R": "RightForeArm", "hand_r": "RightHand",
    "upperleg01.L": "LeftUpLeg", "upperleg02.L": "LeftUpLeg", "lowerleg01.L": "LeftLeg", "lowerleg02.L": "LeftLeg", "foot.L": "LeftFoot",
    "upperleg01.R": "RightUpLeg", "upperleg02.R": "RightUpLeg", "lowerleg01.R": "RightLeg", "lowerleg02.R": "RightLeg", "foot.R": "RightFoot",
}

def log(s): print("[RETARGET] " + s, flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 30
bpy.ops.import_scene.fbx(filepath=GOLA_FBX, automatic_bone_orientation=False, primary_bone_axis='Y', secondary_bone_axis='X')
tgt = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
tgt.name = "Armature"
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for a in list(bpy.data.actions): bpy.data.actions.remove(a)   # solo le azioni nuove nel file d'uscita
if tgt.animation_data is None: tgt.animation_data_create()
Tw = tgt.matrix_world.to_3x3().normalized(); TwI = Tw.inverted()
tb = tgt.data.bones
order = []   # ossa in ordine padre -> figli
def visit(b):
    order.append(b.name)
    for c in b.children: visit(c)
for b in tb:
    if b.parent is None: visit(b)
RestT = {b.name: b.matrix_local.copy() for b in tb}   # spazio armatura
hips_h_t = (tgt.matrix_world @ tb["pelvis_root"].head_local).z

done = 0
for fname, act_name in LISTA:
    path = os.path.join(SRC_DIR, fname)
    if not os.path.exists(path): log("manca " + fname); continue
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
    new = [o for o in bpy.data.objects if o not in before]
    src = next((o for o in new if o.type == 'ARMATURE'), None)
    if not src or not src.animation_data or not src.animation_data.action: log("niente animazione in " + fname); continue
    sact = src.animation_data.action
    f0, f1 = int(sact.frame_range[0]), int(sact.frame_range[1])
    pre = "mixamorig:" if "mixamorig:Hips" in src.pose.bones else ""
    Sw = src.matrix_world
    sb = src.data.bones
    # riposo della sorgente nel mondo (rotazione) e direzione
    RestS = {n: (Sw @ sb[pre + n].matrix_local).to_3x3().normalized() for n in set(MAPPA.values())}
    DirS = {n: ((Sw @ sb[pre + n].tail_local) - (Sw @ sb[pre + n].head_local)).normalized() for n in set(MAPPA.values())}
    hips_h_s = (Sw @ sb[pre + "Hips"].head_local).z
    ratio = hips_h_t / max(0.01, hips_h_s)
    # allineamento del riposo del bersaglio alla direzione della sorgente (nel mondo)
    Align = {}
    for t, s in MAPPA.items():
        Rt = (Tw @ RestT[t].to_3x3()).normalized()
        dt = (Rt @ Vector((0, 1, 0))).normalized()
        q = dt.rotation_difference(DirS[s]) if t != "pelvis_root" else Quaternion()
        Align[t] = q.to_matrix() @ Rt
    act = bpy.data.actions.new("Armature|" + act_name)
    tgt.animation_data.action = act
    for pb in tgt.pose.bones: pb.rotation_mode = 'QUATERNION'
    base_hips = None
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f)
        PoseS = {n: (Sw @ src.pose.bones[pre + n].matrix).to_3x3().normalized() for n in set(MAPPA.values())}
        hp = Sw @ src.pose.bones[pre + "Hips"].head
        if base_hips is None: base_hips = hp.copy()
        Marm = {}
        for n in order:
            b = tb[n]
            if b.parent:
                P = Marm[b.parent.name]
                Mrest = P @ RestT[b.parent.name].inverted() @ RestT[n]
            else:
                Mrest = RestT[n].copy()
            if n in MAPPA:
                s = MAPPA[n]
                Wt = PoseS[s] @ RestS[s].inverted() @ Align[n]      # rotazione nel mondo voluta
                Rarm = TwI @ Wt
                M = Rarm.to_4x4(); M.translation = Mrest.translation
                if n == "pelvis_root":   # alzarsi/abbassarsi del bacino, niente spostamento orizzontale
                    dz = (hp.z - base_hips.z) * ratio
                    M.translation = Mrest.translation + TwI @ Vector((0, 0, dz))
            else:
                M = Mrest
            Marm[n] = M
            basis = Mrest.inverted() @ M
            pb = tgt.pose.bones[n]
            if n in MAPPA:
                loc, rot, _ = basis.decompose()
                pb.rotation_quaternion = rot
                pb.keyframe_insert("rotation_quaternion", frame=f - f0 + 1, group=n)
                if n == "pelvis_root":
                    pb.location = loc; pb.keyframe_insert("location", frame=f - f0 + 1, group=n)
    # via la sorgente
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    act.use_fake_user = True
    done += 1
    log("ok %s (%d fotogrammi) da %s" % (act_name, f1 - f0 + 1, fname))

tgt.animation_data.action = None
for pb in tgt.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
for a in list(bpy.data.actions):
    if not a.name.startswith("Armature|"): bpy.data.actions.remove(a)
bpy.ops.object.select_all(action='DESELECT')
for m in meshes: m.select_set(True)
tgt.select_set(True); bpy.context.view_layer.objects.active = tgt
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z',
    add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
    bake_anim_simplify_factor=0.5, mesh_smooth_type='EDGE', use_armature_deform_only=False, primary_bone_axis='Y', secondary_bone_axis='X')
log("FINE: %d animazioni in %s" % (done, OUT))
