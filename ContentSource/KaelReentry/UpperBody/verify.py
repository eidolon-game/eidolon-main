"""Reopen the actions, then bind to an independent R02. Requires the #208 study."""
import importlib.util
import sys
import json
from pathlib import Path
import numpy as np
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as k


def module(path, alias):
    spec = importlib.util.spec_from_file_location(alias, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


v = module(k.ARMS / 'verify.py', 'check_208')
v.ref = module(k.HERE.parent / 'motion.py', 'reentry')
file = k.HERE / 'studio.blend'
bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False)
scene, rig = bpy.context.scene, bpy.data.objects['Kael']
assert scene.render.fps == 60 and scene.frame_end == k.END
assert rig.animation_data.action.name == k.B
names = [n.name for n in rig.data.bones]
assert len(names) == 47
base, arms = k.sources()
low = set(names) - set(k.NAMES)
poses = v.channels(base, low)
for label in [k.A, k.B, k.LIGHT]:
    act = bpy.data.actions[label]
    assert v.channels(act, low) == poses
    assert all('Root' not in fc.data_path and 'scale' not in fc.data_path for fc in act.fcurves)
assert v.channels(bpy.data.actions[k.LIGHT], names) == v.channels(bpy.data.actions[k.B], set(names)-set(k.DIGITS))
prior = v.take(scene, rig, arms.name, names)[0]
reference = v.take(scene, rig, k.B, names)[0]
assert np.isfinite(reference).all()
info = dict(blender=bpy.app.version_string, source=k.sha(file), base=k.sha(k.BASE),
            upper=k.sha(k.ARM_FILE), samples=len(reference), hz=480,
            same_lower_keys=sum(map(len, poses.values())),
            before_W_error=v.delta(reference[:961], prior[:961]),
            run_error=v.delta(reference[146*8:], prior[:72*8+1]))
assert max(info['before_W_error'], info['run_error']) < 5e-6, info
s, r = k.upper.prior().load_pilot(k.PILOT)
k.upper.add_digits(r)
with bpy.data.libraries.load(str(file)) as (_, lib):
    lib.actions = [k.A, k.B]
inv = np.linalg.inv(np.array([r.data.bones[n].matrix_local for n in names]))
cache = {'names': names, 'track': np.array([v.ref.track(f) for f in range(k.END+1)])}
sole = s.objects['Kael | Guardolo']
for label, act in [('A', k.A), ('B', k.B)]:
    anim, feet, _ = v.take(s, r, act, names, sole)
    cache[label] = anim[::8] @ inv
    cache[label+'xyz'] = anim[::8, :, :3, 3]
    cache[label+'feet'] = feet[::8]
    if label == 'A':
        baseline = feet
    else:
        info['sole_difference_mm'] = 1000*v.delta(feet, baseline)
        info['rebind_error'] = v.delta(anim, reference)
    wrist = anim[118*8:148*8+1, :, :3, 3][:, [names.index('Hand.'+side) for side in "LR"]]
    def peak(arr):
        return float(np.linalg.norm(arr, axis=-1).max()*1000)
    info[label] = dict(wrist_step_480_mm=peak(np.diff(wrist, axis=0)),
                       wrist_step_60_mm=peak(np.diff(wrist[::8], axis=0)),
                       wrist_second_difference_60_mm=peak(np.diff(wrist[::8], n=2, axis=0)))
np.savez(k.WORK / 'poses.npz', **cache)
print(info, flush=True)
assert info['sole_difference_mm'] < .001 and info['rebind_error'] < 5e-6
assert info['B']['wrist_step_480_mm'] < info['A']['wrist_step_480_mm']
assert info['B']['wrist_second_difference_60_mm'] < info['A']['wrist_second_difference_60_mm']
info['surfaces'] = v.hits(s, r, step=4)
(k.HERE / 'proof/checks.json').write_text(json.dumps(info, indent=2)+'\n')
assert not info['surfaces']['intersections']
