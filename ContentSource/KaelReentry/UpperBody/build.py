"""Compose #208 on #232 without resampling any support or root channels."""
import hashlib
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Quaternion

HERE = Path(__file__).resolve().parent
PILOT, ARMS, WORK = map(lambda x: Path(x).resolve(), sys.argv[-3:])
sys.path.insert(0, str(ARMS))
import motion as upper

BASE = HERE.parent / 'Reentry.blend'
ARM_FILE = ARMS / 'KaelArms.blend'
A, B, LIGHT = 'A_Taglio_232', 'B_Ripartenza_47', 'Ripartenza_17'
START, END = 120, 218
DIGITS = upper.digits('L') + upper.digits('R')
NAMES = upper.UPPER + DIGITS


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    assert sha(BASE) == '8d4ba4a1c03d5888fee3871570abf78df8ad066fddba43cc5193e3406d794689'
    assert sha(ARM_FILE) == '200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4'
    with bpy.data.libraries.load(str(BASE)) as (_, lib):
        lib.actions = ['B_Kael_Reentry']
    with bpy.data.libraries.load(str(ARM_FILE)) as (_, lib):
        lib.actions = [upper.B]
    return bpy.data.actions['B_Kael_Reentry'], bpy.data.actions[upper.B]


def read(action):
    curves = {(c.data_path.split('"')[1], c.array_index): c for c in action.fcurves}
    def sample(bone, f):
        if (bone, 0) not in curves:
            assert bone in DIGITS
            return Quaternion()
        return Quaternion([curves[bone, i].evaluate(f) for i in range(4)]).normalized()
    return sample


def compose(base, arms):
    previous, running = read(base), read(arms)
    def pose(n, f, cut):
        if f <= START:
            return running(n, f)
        if cut:
            return previous(n, f)
        # Lead with the thorax, let the palm finish pronation after the elbow.
        span = {'Chest': 11, 'Head': 12, 'Arm': 12, 'Forearm': 13, 'Hand': 14}.get(n.split('.')[0], 16)
        u = min(1., (f - START) / span)
        goal = running(n, (f - 146) % 36)
        if u == 1:
            return goal
        return running(n, f).slerp(goal, u**3 * (10 + u * (-15 + 6*u)))
    for label in [A, B]:
        act = base.copy()
        act.name = label
        act.use_fake_user = True
        for c in list(act.fcurves):
            if c.data_path.split('"')[1] in upper.UPPER:
                act.fcurves.remove(c)
        for n in NAMES:
            upper.insert(act, n, [pose(n, i/4, label == A) for i in range(4*END+1)])
    portable = act.copy()
    portable.name = LIGHT
    portable.use_fake_user = True
    for c in list(portable.fcurves):
        if c.data_path.split('"')[1] in DIGITS:
            portable.fcurves.remove(c)
    return act


if __name__ == '__main__':
    scene, rig = upper.prior().load_pilot(PILOT)
    upper.add_digits(rig)
    rig.animation_data.action = compose(*sources())
    for item in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(item)
    for act in list(bpy.data.actions):
        if act.name not in (A, B, LIGHT):
            bpy.data.actions.remove(act)
    scene.frame_end = END
    for f, name in [(72,'Frenata'),(102,'Q'),(115,'Contatto'),(120,'W'),(124,'Spinta S'),(128,'Appoggio D'),(146,'Corsa S'),(182,'Ciclo S')]:
        scene.timeline_markers.new(name, frame=f)
    scene.frame_set(120)
    upper.frame_model()
    bpy.context.preferences.filepaths.save_version = 0
    rig.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / 'Kael_W_R02.blend'), compress=True)
    rig.hide_set(False)
    for obj in list(scene.objects):
        if obj != rig:
            bpy.data.objects.remove(obj, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'studio.blend'), compress=True)
