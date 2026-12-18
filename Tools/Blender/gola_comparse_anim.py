"""Trasferisce le azioni locali del cittadino alle comparse di La Gola.
Blender in background, dopo -- indicare Content_Raw e un nuovo FBX privato.
"""
import math
from pathlib import Path
import sys
import bpy
from mathutils import Quaternion

source, output = map(Path, sys.argv[sys.argv.index('--') + 1:])
if output.exists() or output.suffix.lower() != '.fbx':
    raise ValueError('Indicare un FBX nuovo')
if not bpy.app.background:
    raise RuntimeError('Usare Blender in background')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30


def load_rig(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path), automatic_bone_orientation=False,
                             primary_bone_axis='Y', secondary_bone_axis='X')
    rig, = [o for o in bpy.data.objects if o not in before and o.type == 'ARMATURE']
    return rig


target = load_rig(source / 'NPC/SK_Umano_01_UomoAdulto.fbx')
if bpy.data.actions:
    raise ValueError('Il modello di destinazione deve essere in posa di riposo')
actor = load_rig(source / 'Creatures/SK_Cittadino_1.fbx')
actions = {a.name.split('|')[-1]: a for a in bpy.data.actions}
roles = {'CivIdle': 'Idle', 'CivIdle2': 'Idle', 'CivIdle3': 'Idle', 'CivIdle4': 'Idle',
         'CivWalk': 'Walk', 'CivRun': 'Run', 'Attack': 'Attack', 'Attack2': 'Attack2',
         'Hurt': 'Hurt', 'Death': 'Death', 'Talk': 'Talk', 'Sit': 'Sit',
         'Work': 'Work', 'Drink': 'Drink', 'Eat': 'Eat'}
# Il secondo segmento delle ossa sdoppiate include la rotazione del primo.
pairs = {'pelvis': 'pelvis_root', 'spine_01': 'spine04', 'spine_02': 'spine03',
         'spine_03': 'spine01', 'neck_01': 'neck03', 'head': 'head'}
for side in ('l', 'r'):
    for dst, src in [('clavicle', 'shoulder01'), ('upperarm', 'upperarm02'),
                     ('lowerarm', 'lowerarm02'), ('thigh', 'upperleg02'),
                     ('calf', 'lowerleg02'), ('foot', 'foot')]:
        pairs[dst + '_' + side] = src + '.' + side.upper()
    pairs['hand_' + side] = 'hand_' + side

target.animation_data_create()
bones = target.data.bones
if len(bones) != 53 or len(actor.data.bones) != 164:
    raise ValueError('Rig non riconosciuti')
rest = {b.name: b.matrix_local.to_quaternion() for b in bones}
parent = {b.name: b.parent.name if b.parent else None for b in bones}
order = sorted(pairs, key=lambda n: len(bones[n].parent_recursive))
source_rest = {k: (actor.matrix_world @ actor.data.bones[v].matrix_local).to_quaternion()
               for k, v in pairs.items()}
world = target.matrix_world.to_quaternion()
if world.rotation_difference(actor.matrix_world.to_quaternion()).angle > 0.001:
    raise ValueError('Orientamento dei due FBX incoerente')
expected = {}
for role, src in roles.items():
    action = actions[src]
    actor.animation_data.action = action
    actor.animation_data.action_slot = action.slots[0]
    start, end = map(round, action.frame_range)
    # Varianti di attesa con un lieve spostamento dello sguardo, senza spostare i piedi.
    glance = {'CivIdle2': 9, 'CivIdle3': -12, 'CivIdle4': 6}.get(role, 0)
    axis = (1, 0, 0) if role == 'CivIdle4' else (0, 0, 1)
    target.animation_data.action = None
    target_action = bpy.data.actions.new(role)
    target_action.use_fake_user = True
    target.animation_data.action = target_action
    previous = {}
    samples = []
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        pose = {}
        for name in order:
            src_bone = actor.pose.bones[pairs[name]]
            rotation = (actor.matrix_world @ src_bone.matrix).to_quaternion()
            delta = rotation @ source_rest[name].inverted()
            if name == 'head' and glance:
                phase = (frame - start) / (end - start)
                delta = Quaternion(axis, math.radians(glance) * math.sin(math.pi * phase)**2) @ delta
            pose[name] = world.inverted() @ delta @ world @ rest[name]
            p = parent[name]
            parent_pose = pose[p] if p in pose else rest[p]
            basis = rest[name].inverted() @ rest[p] @ parent_pose.inverted() @ pose[name]
            basis.normalize()
            if name in previous and previous[name].dot(basis) < 0:
                basis.negate()
            previous[name] = basis.copy()
            pb = target.pose.bones[name]
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = basis
            pb.keyframe_insert('rotation_quaternion', frame=frame-start+1, group=name)
        samples.append({k: v.copy() for k, v in pose.items()})
    expected[role] = samples
    print('[TRASFERIMENTO]', src, role, len(samples), flush=True)

target.animation_data.action = None
for a in actions.values():
    bpy.data.actions.remove(a, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
target.select_set(True)
bpy.context.view_layer.objects.active = target
for bone in target.pose.bones:
    bone.matrix_basis.identity()
output.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.fbx(filepath=str(output), use_selection=True, object_types={'ARMATURE'},
    axis_forward='-Z', axis_up='Y', primary_bone_axis='Y', secondary_bone_axis='X',
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', use_armature_deform_only=False,
    add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
    bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0)

# Rilettura su un rig nuovo. Verifica anche le oscillazioni entro la stessa clip.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
result = load_rig(output)
clips = {a.name.split('|')[-1]: a for a in bpy.data.actions}
if set(clips) != set(expected) or len(result.data.bones) != 53:
    raise ValueError('Insieme di clip o scheletro inatteso ' + str(sorted(clips)))
for role, action in clips.items():
    result.animation_data.action = action
    result.animation_data.action_slot = action.slots[0]
    first, last = map(round, action.frame_range)
    frames = expected[role]
    if last - first + 1 != len(frames):
        raise ValueError('Durata alterata ' + role)
    error = motion = 0.0
    for i, sample in enumerate(frames):
        scene.frame_set(first + i)
        for name, desired in sample.items():
            actual = result.pose.bones[name].matrix.to_quaternion()
            angle = min(1.0, abs(desired.normalized().dot(actual.normalized())))
            error = max(error, math.degrees(2*math.acos(angle)))
            motion = max(motion, 1 - abs(frames[0][name].dot(actual)))
    print('[RILETTURA]', role, len(frames), round(error, 4), round(motion, 6), flush=True)
    if error > 0.25 or motion < 0.000001:
        raise ValueError('Rotazione o movimento inatteso ' + role)
print('[VERIFICATO]', len(clips), 'clip', sum(map(len, expected.values())), 'fotogrammi', flush=True)
