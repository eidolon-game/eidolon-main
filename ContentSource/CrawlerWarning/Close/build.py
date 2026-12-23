"""Reapply the audited knee curves only. Keep both sides of the armed interaction."""

import sys
from pathlib import Path
import bpy
import numpy as np

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(H.parent))
from Counter import build as prior
from Counter.build import (
    heavy as heavy,
    frame as frame,
    glb as glb,
    a as a,
    START as START,
    END as END,
    place as place,
)

CASES = {k: prior.CASES[k] for k in ("Stretto", "Sinistra", "Destra", "Rifiuto")}
STUDY = W / "Stretto_R02.blend"
OLD = H.parent / "Counter/studio.blend"
FIX = W / "Exit.blend"
CHAIN = ("upper_1_0", "foot_1_0")


def name(key):
    d, ang, _, _ = CASES[key]
    return f"K_{d}_{ang:+d}"


def sources():
    assert glb.digest(OLD) == "f5d867e06a453317cb912503d939976d826b0b28ff98ae9bd418bf1bd7ac3019"
    assert glb.digest(FIX) == "8b709059cb9ca2211ca7f7de6d62321b44464ac7549c81f1e839cbdb7e38cc01"


def build():
    sources()
    s, r, enemy, player, target, grip = prior.setup()
    with bpy.data.libraries.load(str(OLD)) as (_, lib):
        lib.actions = [
            prefix + "B_" + key for key in CASES for prefix in ("", "Distanza_", "Morso_")
        ]
    with bpy.data.libraries.load(str(FIX)) as (_, lib):
        lib.actions = [name(key) for key in CASES]
    keep = set()
    for key in CASES:
        for prefix in ("", "Distanza_", "Morso_"):
            p = bpy.data.actions[prefix + "B_" + key]
            control = p.copy()
            control.name = prefix + "A_" + key
            p.use_fake_user = control.use_fake_user = True
            keep.update([control.name, p.name])
        fixed = bpy.data.actions[name(key)]
        actual = bpy.data.actions["Morso_B_" + key]
        channels = 0
        for fc in actual.fcurves:
            if fc.data_path.split('"')[1] not in CHAIN or not fc.data_path.endswith(
                "rotation_quaternion"
            ):
                continue
            base = fixed.fcurves.find(fc.data_path, index=fc.array_index)
            handles = np.array([p.co[:] for p in fc.keyframe_points])
            sample = np.array([p.co[:] for p in base.keyframe_points])
            assert np.array_equal(handles[:, 0], sample[:, 0])
            mask = (handles[:, 0] > 80) & (handles[:, 0] < 97)
            assert np.array_equal(handles[~mask], sample[~mask])
            assert mask.sum() == 67
            fc.keyframe_points.foreach_set("co", sample.astype("f").ravel())
            fc.update()
            channels += 1
        assert channels == 8
    for o in s.objects:
        o.hide_viewport = False
    place(s, "Stretto")
    for act in list(bpy.data.actions):
        if act.name not in keep:
            bpy.data.actions.remove(act)
    for rig in [enemy, r]:
        rig.hide_set(True)
    s.frame_start, s.frame_end = START, END
    for f, tag in [
        (64, "Preavviso"),
        (80, "Primo raccordo"),
        (85, "Prima flessione"),
        (93, "Seconda flessione"),
        (97, "Morso"),
        (172, "Ripresa"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    s.frame_set(85)
    a.upper.frame_model()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for o in player:
        if o != r:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
