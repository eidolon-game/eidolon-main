"""Re-time the #112 study and direct the filament through a local flexion wave."""

import hashlib
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
DIGEST = "cc47fef8d02684e68af86ec51f9a49b3202abcfaaf5311b4df63adfa745d2122"
TAKE = "B_Leech_DirectedStrike"
STRIKE = 51.0
RECOVER = 61.8
CYCLE = 133.8
END = 268
SPINE = ["Spine_0" + str(i) for i in range(1, 7)] + ["Mantle"]


def read(work):
    src = work / "Leech.glb"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == DIGEST
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 60
    s.frame_start, s.frame_end = 0, END - 1
    bpy.ops.import_scene.gltf(
        filepath=str(src), bone_heuristic="BLENDER", merge_vertices=False
    )
    rig = bpy.data.objects["MortarLeech_Rig"]
    mesh = bpy.data.objects["MortarLeech"]
    assert len(mesh.data.vertices) == 71501 and len(mesh.data.polygons) == 129608
    assert len(rig.data.bones) == 12
    rig.animation_data.use_nla = False
    (act,) = bpy.data.actions
    assert act.name.startswith("A_MortarLeech_AnchoredStudy") and tuple(
        act.frame_range
    ) == (0, 360)
    rig.animation_data.action = act
    s.frame_set(0)
    return s, rig, mesh, act


# Normalised source samples at 24 Hz, not engine events. Keep unequal intervals
# for opening, preload, lash and the smaller settling sway.
mapping = np.array(
    [
        [0, 0],
        [4, 2.1],
        [12, 17],
        [19, 27],
        [30, 44],
        [34, 48],
        [39, 51],
        [44, 56],
        [51, 64],
        [58, 65],
        [61.8, 66],
        [70, 77],
        [83, 90],
        [103, 109],
        [116, 123],
        [130, 142],
        [133.8, 144],
    ]
)
warp = PchipInterpolator(*mapping.T)


def smooth(t):
    x = np.clip(t, 0.0, 1.0)
    return (3.0 - 2.0 * x) * x * x


def sources(s, rig, names):
    out = []
    for f in range(145):
        s.frame_set(int(f * 2.5), subframe=(f * 2.5) % 1)
        out.append([rig.pose.bones[n].rotation_quaternion[:] for n in names])
    return np.degrees(
        Rotation.from_quat(np.array(out).reshape(-1, 4)[:, [1, 2, 3, 0]]).as_rotvec()
    ).reshape(len(out), len(names), 3)


def compose(f, tracks, names):
    # All local rotations use the imported rest axes. No translations or scale keys.
    def phase(t):
        if t < 5:
            return float(warp(t)) * smooth(t / 5)
        if t > 128:
            return 144 - (144 - float(warp(t))) * smooth((CYCLE - t) / (CYCLE - 128))
        return float(warp(t))

    def track(j, t):
        i = min(143, int(t))
        return tracks[i, j] * (i + 1 - t) + tracks[i + 1, j] * (t - i)

    aimed = smooth((f - 34) / 16.9) * smooth((77 - f) / 15.2)
    result = []
    for j, n in enumerate(names):
        t = f
        if n.startswith("Hook"):
            # Offset the first opening and preserve the original closing arc.
            t -= 2.0 * (int(n[-1]) - 1) * smooth(f / 10) * smooth((39 - f) / 13)
        v = track(j, phase(t))
        if n in SPINE:
            k = SPINE.index(n)
            # The base leads the crown on both release and recoil.
            pulse = smooth((f - 35 - 0.61 * k) / (16 - 0.61 * k)) * smooth(
                (76 + 0.68 * k - f) / (18 + 0.68 * k)
            )
            mask = (
                1
                - 0.63 * smooth(f / 9) * smooth((32 - f) / 10)
                - 0.68 * smooth((f - 76) / 15) * smooth((CYCLE - f) / 15)
            )
            v *= mask
            v[1:] *= 1 - 0.97 * aimed
            v[0] += [7.0, 7.4, 7.6, 7.5, 7.2, 6.1, 4.4][k] * pulse
            v[0] -= 1.6 * np.exp(-(((f - 81 - 0.5 * k) / 5) ** 2))
        elif n == "Filament":
            v[2] *= 1 - aimed
            v[0] += 2 * aimed
        result.append(v)
    q = Rotation.from_rotvec(np.radians(result)).as_quat()
    return [Quaternion(x) for x in q[:, [3, 0, 1, 2]]]


def build(work):
    sc, rig, _mesh, act = read(work)
    names = [b.name for b in rig.data.bones if b.name != "Root"]
    tracks = sources(sc, rig, names)
    for tr in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(tr)
    act.use_fake_user = True
    rig.animation_data.action = bpy.data.actions.new(TAKE)
    prior = {}
    # One period is baked exactly, with repeat modifiers for continuous playback.
    for i in range(round(5 * CYCLE) + 1):
        f = i / 5
        for n, q in zip(names, compose(f, tracks, names)):
            b = rig.pose.bones[n]
            b.rotation_mode = "QUATERNION"
            if n in prior:
                q.make_compatible(prior[n])
            prior[n] = q.copy()
            b.rotation_quaternion = q
            b.keyframe_insert("rotation_quaternion", frame=f, group=n)
    for fc in rig.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
        mod = fc.modifiers.new(type="CYCLES")
        mod.mode_before = mod.mode_after = "REPEAT"
    for i in range(2):
        for f, tag in [
            (0, "Prepare"),
            (34, "Draw"),
            (51, "Strike"),
            (61.8, "Recovery"),
            (81, "Recoil"),
        ]:
            sc.timeline_markers.new(
                tag + " " + str(i + 1), frame=int(np.ceil(i * CYCLE + f))
            )
    sc.frame_set(0)
    rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Leech.blend"), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
