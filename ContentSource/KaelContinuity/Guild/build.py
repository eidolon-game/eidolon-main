"""C5 • Gilda. Poses 120 Hz, scene 30 Hz, metres. All cues are visual."""

import sys, math, hashlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix
from scipy.interpolate import PchipInterpolator

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W))
import legs
from legs import smooth as ease, yaw

# Start of turn on the common timebase. Earlier interruption frees the pose sooner.
END = 240
CASES = {
    "Centro": (-0.21, -0.98, 180, 210),
    "Obliquo": (-0.46, -1.06, 169, 210),
    "Vicino": (-0.08, -0.85, 192, 210),
    "Rinuncia": (-0.21, -0.98, 180, 116),
}
SET = {
    "Desk": ("43ef6736b2fa5e946c194ff4b76a9c13c72effefa65f875709fac8b99f0c8c46", (0, 0, 0), 0),
    "Ledger": (
        "63ad7f9811b36b4b1a13faf20cfe626a0e1214605123c8367353456688759082",
        (-0.33, -0.06, 1.05),
        7,
    ),
}
FILE = "Gilda_R02.blend"
# sample number, cue, focus, trunk pitch, sideways weight, nod, leading hand
CUES = [
    (45, "Arresto", (-0.33, -0.06, 1.08), 6, 0, 0, 0),
    (59, "Registro", (-0.33, -0.06, 1.08), 8, 2, 0, 3),
    (74, "001", (-0.22, 0.64, 1.65), 1, 1, 0, 1),
    (88, "002", (-0.22, 0.64, 1.65), 2, -1, 6, 6),
    (101, "Un momento", (-0.22, 0.64, 1.65), 5, -3, 11, 8),
    (117, "Risposta", (-0.22, 0.64, 1.65), 3, -2, 0, 2),
    (134, "003", (-1.72, 0.45, 1.56), 2, 3, 0, 1),
    (147, "Corridoio", (-1.72, 0.45, 1.56), 2, 3, 0, 0),
    (162, "004", (-0.22, 0.64, 1.65), 1, 1, -2, 9),
    (177, "Casa", (-0.22, 0.64, 1.65), 2, 0, 0, 4),
    (185, "005", (-0.22, 0.64, 1.65), 2, -1, 4, 0),
    (193, "Congedo", (-0.22, 0.64, 1.65), 2, -2, 0, 1),
]
CHECKS = [59, 74, 117, 134, 147, 177, 196]
SURFACES = {59: "Ledger"}
START = 45
# Rest-space centroid of both corneas, skinned 100% to Head in the pinned pilot.
EYES = (0.0, -0.13751446, 1.658)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def curve(a, path, values, times):
    for j, x in enumerate(np.array(values).T):
        c = a.fcurves.new(path, index=j)
        pts = c.keyframe_points
        pts.add(len(times))
        pts.foreach_set("co", np.c_[times, x].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        c.update()


def play(s, case, label):
    s.objects["Percorso"].animation_data.action = bpy.data.actions["Mondo_" + case]
    s.objects["Kael"].animation_data.action = bpy.data.actions[label + "_" + case]
    s.frame_set(59)


def phase(f, end):
    return min(210, 60 + 2 * min(f, START) + 2 * max(0, f - end))


def route(case, f):
    x, y, a, end = CASES[case]
    d, _, _, angle = legs.path(phase(f, end))
    return Vector((x, y, 0)) + yaw(a) @ Vector((0, 1.962 - d, 0)), a + angle


def channels(case):
    return PchipInterpolator(
        [row[0] for row in CUES], [list(row[2]) + list(row[3:]) for row in CUES]
    )


def sample(c, f):
    return c(float(np.clip(f, START, CUES[-1][0])))


def fk(q, bones, n):
    p = bones[n].parent
    m = bones[n].bone.matrix_local
    transform = fk(q, bones, p.name) if p else Matrix.Identity(4)
    return transform @ m @ q[n].to_matrix().to_4x4() @ m.inverted()


def orient(q, bones, n, rot):
    base = bones[n].bone.matrix_local.to_3x3()
    q[n] = (base.inverted() @ rot @ base).to_quaternion() @ q[n]


def pitch(a):
    return Matrix.Rotation(math.radians(a), 3, "X")


def lean(a):
    return Matrix.Rotation(math.radians(a), 3, "Y")


def proposal(f, case, pose, bones, rest, c):
    q, loc = pose
    x, y, az, end = CASES[case]
    origin, ang = route(case, f)
    # Support and head have separate clocks. The common pivot is unchanged outside the hold.
    if f <= START or f >= end:
        return q, loc
    start = ease((f - START) / 14)
    release = ease((end - f) / 12)
    active = start * release
    target = Vector(sample(c, f)[:3])
    bend, weight, nod, swing = sample(c, f - 4)[3:]
    breath = math.sin((f - 52) * 0.077)
    base = bones["Pelvis"].bone.matrix_local.to_3x3()
    shift = Vector(
        (0.01 * weight + 0.006 * breath, 0.0015 * bend, -0.003 - 0.00085 * bend + 0.002 * breath)
    )
    loc = loc + base.inverted() @ shift * active
    pelvis = rest["Pelvis"] + base @ loc
    rot = {"Pelvis": base @ q["Pelvis"].to_matrix() @ base.inverted()}
    for side, sign in zip("LR", (1, -1)):
        # Pose at Pivot F150 is a double plant. Keep the same knee pole through both seams.
        direction = Vector((sign * 0.11 * math.sin(math.pi / 3), -1, 0))
        legs.solve(
            bones, rest, q, pelvis, rot, side, Vector((sign * 0.098, 0, 0.085)), yaw(0), direction
        )
    local = yaw(-az) @ (Vector(sample(c, f - 4)[:3]) - origin)
    swivel = math.degrees(math.atan2(local.x, -local.y))
    for n, w in [("Spine", 0.42), ("Chest", 0.58)]:
        orient(
            q,
            bones,
            n,
            yaw(swivel * 0.34 * active * w)
            @ pitch((bend + 0.48 * breath) * active * w)
            @ lean(0.43 * weight * w * active),
        )
    for side, sign in zip("LR", (1, -1)):
        k = sample(c, f - (7 if sign == 1 else 10))[-1] * (1 if sign == 1 else 0.4)
        orient(
            q,
            bones,
            "Arm." + side,
            lean(-sign * (abs(swivel) * 0.095 + 1.6) * active)
            @ pitch((-bend * 0.82 - k * 0.7) * active),
        )
        orient(q, bones, "Forearm." + side, pitch((-k * 0.78) * active))
        orient(q, bones, "Hand." + side, pitch(sample(c, f - 12)[-1] * 0.18 * active))
    # Aim from the actual joint in the shifted pose. No eye bones on R02.
    F = fk(q, bones, "Head")
    head = F @ rest["Head"] + base @ loc
    look = F.to_3x3() @ Vector((0, -1, 0))
    ray = (yaw(-az) @ (target - origin) - head).normalized()
    offset = yaw(math.degrees(math.atan2(ray.x, -ray.y)))
    # The midpoint is above the joint. Solve in the sagittal plane, including
    # the eye offset as the head rotates. Preserve the directed nod.
    delta = Vector(EYES) - rest["Head"]
    assert abs(delta.x) < 1e-5
    radius = (yaw(-az) @ (target - origin) - head).length
    correction = math.degrees(math.asin(delta.z / radius))
    aim = offset @ pitch(nod + correction) @ offset.transposed() @ ray
    rot = look.rotation_difference(aim)
    orient(
        q,
        bones,
        "Head",
        F.to_3x3().transposed()
        @ Matrix.Identity(3).to_quaternion().slerp(rot, active).to_matrix()
        @ F.to_3x3(),
    )
    return q, loc


def build():
    assert sha(W.parent / "Kael.glb") == legs.PILOT
    assert (
        sha(W / "Pivot.blend") == "bb3ff7f75b00cff9b5aca81de442b1875a190c71079da3d4c7e65f63e5fd95ab"
    )
    assert sha(W / "legs.py") == "31f0e24cf4e84f64b2739fb923e6b65aa34e3869c4023148b9ccc713d293233c"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = 30
    s.frame_start, s.frame_end = 0, END
    bpy.ops.import_scene.gltf(filepath=str(W.parent / "Kael.glb"), bone_heuristic="BLENDER")
    player = list(s.objects)
    k = s.objects["Kael"]
    for tr in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(tr)
    for o in player:
        o.hide_viewport = o.type == "MESH"
    with bpy.data.libraries.load(str(W / "Pivot.blend")) as (_, lib):
        lib.actions = [legs.TAKE]
    rest = {b.name: b.head_local.copy() for b in k.data.bones}
    saved = []
    times = np.arange(END * 4 + 1) / 4
    # Read the unchanged walk, final step and exit once.
    stock = {
        f: legs.sample(s, k, bpy.data.actions[legs.TAKE], float(f))
        for f in np.arange(60, 210.1, 0.5)
    }
    for case in CASES:
        c = channels(case)
        print(case, flush=True)
        carrier = bpy.data.actions.new("Mondo_" + case)
        curve(carrier, "location", [route(case, f)[0] for f in times], times)
        curve(
            carrier,
            "rotation_euler",
            [(0, 0, math.radians(route(case, f)[1])) for f in times],
            times,
        )
        saved.append(carrier)
        for label in "AB":
            samples = []
            for f in times:
                q, p = stock[phase(f, CASES[case][-1])]
                raw = ({n: r.copy() for n, r in q.items()}, p.copy())
                samples.append(
                    raw if label == "A" else proposal(f, case, raw, k.pose.bones, rest, c)
                )
            action = bpy.data.actions.new(label + "_" + case)
            saved.append(action)
            for n in k.data.bones.keys():
                if n == "Root":
                    continue
                seq = [q[n] for q, p in samples]
                for prev, r in zip(seq, seq[1:]):
                    r.make_compatible(prev)
                curve(action, 'pose.bones["' + n + '"].rotation_quaternion', seq, times)
            curve(action, 'pose.bones["Pelvis"].location', [p for q, p in samples], times)
    for a in saved:
        a.use_fake_user = True
    for n, (digest, xyz, angle) in SET.items():
        src = W / (n + ".glb")
        assert sha(src) == digest
        before = set(s.objects)
        bpy.ops.import_scene.gltf(filepath=str(src))
        (o,) = set(s.objects) - before
        assert o.type == "MESH"
        o.name = n
        o.rotation_mode = "XYZ"
        o.rotation_euler.z = math.radians(angle)
        o.location = xyz
    for o in player:
        o.hide_viewport = False
    parent = bpy.data.objects.new("Percorso", None)
    s.collection.objects.link(parent)
    parent.animation_data_create()
    parent.empty_display_size = 0.05
    k.parent = parent
    play(s, "Centro", "B")
    for act in list(bpy.data.actions):
        if act not in saved:
            bpy.data.actions.remove(act)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for f, n, *_ in CUES + [(CASES["Centro"][-1], "Uscita")]:
        s.timeline_markers.new(n, frame=f)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / FILE), compress=True)
    for o in player:
        if o != k:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
