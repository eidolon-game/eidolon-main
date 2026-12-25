"""In-place jump transitions. Displacement is stored separately on the carrier."""

import sys, hashlib
import bpy
import numpy as np
from pathlib import Path
from mathutils import Vector
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(H.parent))
import motion as m

OFF = 24
END = 114
# input speed, time from last ground sample to landing, first airborne sample, stance
CASES = {
    "Traccia": (1.55, 0.807, 0.034, 0),
    "Corsa": (4.0, 0.773, 0.0, 0),
    "Sprint": (6.5, 0.773, 0.0, 1),
    "Breve": (4.0, 0.600, 0.0, 1),
}
V = PchipInterpolator(
    [0, 0.034, 0.807, 0.910, 0.943, 1.476, 2.0], [1.55, 1.55, 0.242, 0, 0.842, 1.6, 1.6]
)
D = V.antiderivative()
Z = CubicHermiteSpline([0, 0.034, 0.39, 0.807], [0, 0.161, 1.02, 0], [5, 4.673, 0, -4.32])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def land(case):
    return OFF + CASES[case][1] * 60


def clock(case):
    return np.unique(
        np.r_[
            np.arange(0, END + 0.01, 0.125),
            land(case),
            land(case) + 5,
            OFF + CASES[case][2] * 60,
            [OFF + 60 * t for t in [0.034, 0.91, 0.943, 1.476]],
        ]
    )


def path(case, f):
    u, d, _, _ = CASES[case]
    t = (f - OFF) / 60
    if case == "Traccia":
        return (
            u * t if t < 0 else float(D(t) - D(0)),
            float(Z(t)) if 0 < t < d else 0,
            u if t < 0 else float(V(t)),
        )
    return u * t, max(0, 5 * t * (1 - t / d)), u


def curve(a, path, values, t):
    for j, x in enumerate(np.array(values).T):
        c = a.fcurves.new(path, index=j)
        pts = c.keyframe_points
        pts.add(len(t))
        pts.foreach_set("co", np.c_[t, x].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        c.update()


def play(s, case, side):
    s.objects["Kael"].animation_data.action = bpy.data.actions[side + "_" + case]
    s.objects["Percorso"].animation_data.action = bpy.data.actions["Mondo_" + case]
    s.timeline_markers.clear()
    for f, n in [
        (OFF, "Spazio"),
        (round(land(case)), "Contatto"),
        (round(land(case) + 5), "Cambio appoggio"),
    ]:
        s.timeline_markers.new(n, frame=f)
    s.frame_set(OFF)


def build():
    assert (
        sha(H.parent / "Pivot.blend")
        == "bb3ff7f75b00cff9b5aca81de442b1875a190c71079da3d4c7e65f63e5fd95ab"
    )
    assert (
        sha(W / "Sprint.blend")
        == "1581b16902b9ae6d17732a0a9f3c076bce204c2d1d922fd2ad26c812724dccf9"
    )
    s, k, jump = m.read(W.parent / "Kael.glb", W / "Jump.glb")
    s.frame_end = END
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    for src, name in [(H.parent / "Pivot.blend", m.TAKE), (W / "Sprint.blend", "B_Kael_Sprint")]:
        with bpy.data.libraries.load(str(src)) as (_, lib):
            lib.actions = [name]
    base = bpy.data.actions[m.TAKE]
    run = bpy.data.actions["B_Kael_Sprint"]
    bones = k.pose.bones
    rest = {b.name: b.head_local.copy() for b in k.data.bones}
    body = bones["Pelvis"].bone.matrix_local.to_3x3()
    saved = []

    def get(a, f):
        return m.sample(s, k, a, float(f))

    def gait(case, f, post, load=False):
        dt = f - land(case) if post else f - OFF
        if case == "Traccia":
            delta = path(case, f)[0] - path(case, land(case))[0] if post else 1.55 * dt / 60
            phase = (delta * 60 / 0.872 + (0 if post else 21)) % 60
            pose = get(base, phase)
            if load and post:
                q, p = pose
                p += (
                    body.inverted()
                    @ Vector((0.018, 0, -0.116))
                    * (m.smooth((dt + 6) / 11) * m.smooth((16 - dt) / 11))
                )
                pose = m.stabilize((q, p), bones, rest, phase)
            return pose
        fast = case == "Sprint"
        period = 30 if fast else 36
        start = 105 if fast else 0
        phase = (dt + period / 2 * CASES[case][3] + (0 if post else (5.5 if fast else 9))) % period
        pose = get(run, start + phase)
        if load and post and -4 < dt < 11:
            w = m.smooth((dt + 4) / 8) * m.smooth((11 - dt) / 7)
            old = {
                b.name: b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted() for b in bones
            }
            q, p = pose
            p += body.inverted() @ Vector((0, 0, -0.044 * w))
            pelvis = rest["Pelvis"] + body @ p
            for side in "LR":
                n = "Foot." + side
                knee = bones["Shin." + side].head.copy()
                m.solve(
                    bones,
                    rest,
                    q,
                    pelvis,
                    old,
                    side,
                    bones[n].head.copy(),
                    old[n],
                    knee - bones["Thigh." + side].head,
                )
            return q, p
        return pose

    for case, (u, d, delay, leg) in CASES.items():
        times = clock(case)
        contact = land(case)
        carrier = bpy.data.actions.new("Mondo_" + case)
        curve(carrier, "location", [(0, -path(case, f)[0], path(case, f)[1]) for f in times], times)
        saved.append(carrier)
        for side in "AB":
            print(case, side, flush=True)
            out = bpy.data.actions.new(side + "_" + case)
            saved.append(out)
            samples = []
            prev = {}
            for f in times:
                dt = f - contact
                passed = f - OFF
                time = passed / 60 - delay
                if side == "A":
                    if time < 0:
                        pose = gait(case, f, False)
                    elif f >= OFF + 0.943 * 60 if case == "Traccia" else dt >= 5:
                        pose = gait(case, f, True)
                    else:
                        pose = get(jump, 76 + dt if dt >= 0 else 15 + 61 * min(0.999, time / 0.773))
                elif passed <= 0:
                    pose = gait(case, f, False)
                elif dt >= (16 if case == "Traccia" else 11):
                    pose = gait(case, f, True)
                else:
                    # No preload. Unwind the running stride during the start of flight.
                    pose = get(
                        jump,
                        15 + 61 * min(1, passed / (contact - OFF)) if dt < 0 else min(96, 76 + dt),
                    )
                    if passed < 15:
                        q, p = pose
                        ga, la = gait(case, OFF + passed / (1 + passed / 4), False)
                        for n in q:
                            lag = 1.5 if "Hand" in n else 0.7 if "Forearm" in n else 0
                            q[n] = ga[n].slerp(
                                q[n],
                                m.smooth(
                                    (passed - lag) / ((15 if case == "Traccia" else 12) - lag)
                                ),
                            )
                        pose = q, la.lerp(p, m.smooth(passed / 10))
                    elif dt > -15:
                        q, p = pose
                        ga, la = gait(case, f, True, True)
                        for n in q:
                            if n.split(".")[0] in ("Thigh", "Shin", "Foot", "Pelvis"):
                                w = m.smooth((dt + 14) / 13)
                            else:
                                lag = 1.6 if "Hand" in n else 0.9 if "Forearm" in n else 0
                                w = m.smooth((dt + 10 - lag) / (21 - lag))
                            q[n] = q[n].slerp(ga[n], w)
                        pose = q, p.lerp(la, m.smooth((dt + 14) / 13))
                q, p = pose
                for n, r in q.items():
                    if n in prev:
                        r.make_compatible(prev[n])
                    prev[n] = r.copy()
                samples.append((q, p))
            for n in bones.keys():
                if n != "Root":
                    curve(
                        out,
                        'pose.bones["' + n + '"].rotation_quaternion',
                        [q[n] for q, p in samples],
                        times,
                    )
            curve(out, 'pose.bones["Pelvis"].location', [p for q, p in samples], times)
    for o in s.objects:
        o.hide_viewport = False
    for tr in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(tr)
    parent = bpy.data.objects.new("Percorso", None)
    s.collection.objects.link(parent)
    parent.animation_data_create()
    parent.empty_display_size = 0.05
    k.parent = parent
    for a in saved:
        a.use_fake_user = True
    play(s, "Traccia", "B")
    for act in list(bpy.data.actions):
        if act not in saved:
            bpy.data.actions.remove(act)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Salto_R02.blend"), compress=True)
    for o in list(s.objects):
        if o not in [parent, k]:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
