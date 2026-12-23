"""Close lateral transfer. Two local actions share one physical time line."""

import importlib.util
import math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix

H = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("reach", H.parent / "Reach/build.py")
u = importlib.util.module_from_spec(spec)
spec.loader.exec_module(u)
m, W = u.m, u.W
assert u.sha(Path(u.__file__)) == "62fa657b8e699c98e471b1a0623bec7d0b76fe9fef2461c4c693301b5b0f9a92"
# Distance, angle at F97, signed lateral step, retreat.
CASES = [
    (1.17, 12, 0.14, 0.0),
    (1.10, 7, -0.12, 0.0),
    (1.23, -16, 0.16, 0.0),
    (1.46, 0, -0.028, 0.16),
]
T = np.arange(64 * 4, 172 * 4 + 1) / 4


def frame(s, f):
    s.frame_set(int(f), subframe=f % 1)


def track(i, f):
    d, b, step, back = CASES[i]
    if back:
        f += 13
    p = u.ease((f - 81) / 32)
    pos = Vector((step * (p - 0.5), -d - back * (p - 0.5), 0))
    return pos, math.atan2(pos.x, -pos.y)


def step_pose(bones, rest, i, f):
    d, b, step, back = CASES[i]
    if back:
        f += 13
    delta = m.rot("Z", -180 - b) @ Vector((step, -back, 0))
    follow = 1 if delta.x > 0 else -1
    pace = u.ease((f - 81) / 32)
    left = u.ease((f - 70) / 11) * (1 - u.ease((f - 90) / 14))
    right = u.ease((f - 91) / 14) * (1 - u.ease((f - 115) / 12))
    carry = follow * (right - left)
    dip = u.ease((f - 69) / 13) * (1 - u.ease((f - 111) / 17))
    sway = math.sin((pace - 0.5) * math.pi * 2) * dip
    D = {p.name: p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted() for p in bones}
    pelvis = bones["Pelvis"].head + Vector((0.070 * carry, 0, -0.060 * dip - 0.026 * abs(carry)))
    for n, turn, side in [("Pelvis", 3, 2), ("Spine", -5, 4), ("Chest", -9, 6), ("Head", -2, -1)]:
        D[n] = (
            m.rot("Z", turn * sway * follow) @ m.rot("X", 6 * dip) @ m.rot("Y", side * carry) @ D[n]
        )
    for side, sign in [("L", 1), ("R", -1)]:
        leg, shin, foot = [x + "." + side for x in ("Thigh", "Shin", "Foot")]
        hip = pelvis + D["Pelvis"] @ (rest[leg] - rest["Pelvis"])
        t = (f - (78 if follow == sign else 99)) / 16
        phase = max(0, min(1, t))
        offset = delta * (u.ease((t - 0.10) / 0.80) - pace)
        offset.z = 0.064 * math.sin(phase * math.pi) ** 2
        ankle = rest[foot] + offset
        D[foot] = Matrix.Identity(3)
        a, bend = rest[shin] - rest[leg], rest[foot] - rest[shin]
        length = (ankle - hip).length
        chord = (ankle - hip).normalized()
        pole = Vector((sign * 0.115 * dip, -1, 0))
        pole = (pole - chord * pole.dot(chord)).normalized()
        along = (length**2 + a.length_squared - bend.length_squared) / (2 * length)
        assert a.length_squared > along**2, (i, f, side, length)
        knee = hip + along * chord + math.sqrt(a.length_squared - along**2) * pole
        D[leg] = a.rotation_difference(knee - hip).to_matrix()
        D[shin] = bend.rotation_difference(ankle - knee).to_matrix()
        for part, flex, spread in [("Arm", 0, 12), ("Forearm", 17, 12), ("Hand", 15, 11)]:
            n = part + "." + side
            D[n] = (
                m.rot("Z", -6 * sway * follow)
                @ m.rot("X", -flex * dip + 13 * sign * carry)
                @ m.rot("Y", -sign * spread * dip)
                @ D[n]
            )
    return local(bones, pelvis, D, "Pelvis")


def local(bones, pelvis, D, base):
    qs = {}
    for p in bones:
        n = p.name
        if n == "Root":
            continue
        axis = p.bone.matrix_local.to_3x3()
        up = D[p.parent.name] if p.parent else Matrix.Identity(3)
        qs[n] = (axis.inverted() @ up.transposed() @ D[n] @ axis).to_quaternion()
    a = bones[base].bone
    return a.matrix_local.to_3x3().inverted() @ (pelvis - a.head_local), qs


def retract(bones, angle, amount):
    # Solve local feet so yaw of the whole actor never sweeps a planted foot.
    shift = Vector((0, amount, 0))
    undo = Matrix.Rotation(-angle, 3, "Z")
    D = {p.name: p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted() for p in bones}
    for tag in u.TAGS:
        a, b, c = [p + tag for p in ("upper", "shin", "foot")]
        top, knee, end = [bones[n].head.copy() for n in (a, b, c)]
        prev = end - top
        start = top + shift
        target = undo @ end
        axis = target - start
        unit = axis.normalized()
        pole = prev.rotation_difference(axis) @ (knee - top)
        pole = (pole - unit * pole.dot(unit)).normalized()
        x = ((knee - top).length_squared - (end - knee).length_squared + axis.length_squared) / (
            2 * axis.length
        )
        h2 = (knee - top).length_squared - x * x
        assert h2 > 0, (tag, h2, amount)
        joint = start + x * unit + math.sqrt(h2) * pole
        D[a] = (knee - top).rotation_difference(joint - start).to_matrix() @ D[a]
        D[b] = (end - knee).rotation_difference(target - joint).to_matrix() @ D[b]
        D[c] = undo @ D[c]
    return local(bones, bones["root"].head + shift, D, "root")


def insert(a, path, data):
    for j, x in enumerate(np.array(data).T):
        c = a.fcurves.new(path, index=j)
        pts = c.keyframe_points
        pts.add(len(T))
        pts.foreach_set("co", np.c_[T, x].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        c.update()


def action(label, samples, bone):
    a = bpy.data.actions.new(label)
    a.use_fake_user = True
    for n in samples[0][1]:
        qs = []
        for _, q in samples:
            if qs:
                q[n].make_compatible(qs[-1])
            qs.append(q[n])
        insert(a, 'pose.bones["' + n + '"].rotation_quaternion', qs)
    insert(a, 'pose.bones["' + bone + '"].location', [p for p, _ in samples])
    return a


def path(label, i, hero):
    a = bpy.data.actions.new(label)
    a.use_fake_user = True
    if hero:
        insert(a, "location", [track(i, f)[0] for f in T])
        insert(a, "rotation_euler", [(0, 0, math.radians(180 + CASES[i][1])) for f in T])
    else:
        insert(a, "rotation_euler", [(0, 0, track(i, f)[1]) for f in T])
    return a


def use(s, i=0, side="B"):
    for name, prefix in [
        ("Kael", "Step"),
        ("CrawlerRig", side),
        ("Movimento", "Move"),
        ("Mira", "Aim"),
    ]:
        s.objects[name].animation_data.action = bpy.data.actions[prefix + str(i)]
    s.frame_set(97)


def calibrate(s, k, c, i, layers):
    k.animation_data.action = bpy.data.actions["Step" + str(i)]
    frame(s, 97)
    d, angle, _, _ = CASES[i]
    target = u.tree(*u.target(layers, d, angle))
    obj = s.objects["Crawler"]
    v = u.vertices(obj)
    tri = u.faces(obj)
    enamel = np.unique(tri[[p.material_index == 6 for p in obj.data.polygons]])
    lo, hi = 0.0, 0.42
    for _ in range(19):
        mid = (lo + hi) / 2
        if target.overlap(u.tree(v + [0, mid, 0], tri)):
            lo = mid
        else:
            hi = mid
    delta = hi + 0.00029 if i < 3 else 0
    q = min((target.find_nearest(v[j] + [0, delta, 0])[-1], j) for j in enamel)
    print(i, "reduction", delta, "tooth", q, flush=True)
    return delta


def build():
    s, k, c = u.setup()
    layers = u.parts(s, k)
    k.location = (0, 0, 0)
    k.rotation_quaternion = (1, 0, 0, 0)

    rest = {b.name: b.head_local.copy() for b in k.data.bones}
    for i, case in enumerate(CASES):
        for o in s.objects:
            o.hide_viewport = o.type == "MESH"
        k.animation_data.action = bpy.data.actions[m.A]
        poses = []
        for f in T:
            frame(s, f)
            poses.append(step_pose(k.pose.bones, rest, i, f))
        action("Step" + str(i), poses, "Pelvis")
        for o in s.objects:
            o.hide_viewport = False
        amount = calibrate(s, k, c, i, layers)
        for o in s.objects:
            o.hide_viewport = o.type == "MESH"
        for side in "AB":
            poses = []
            for f in T:
                frame(s, f)
                mid = amount if side == "B" else min(0.15, max(0.0, 1.4 - case[0]))
                dy = mid * u.ease((f - 82) / 12) * u.ease((117 - f) / 15)
                if side == "B" and i != 3:
                    # Follow the moving contact patch, then hold clearance through the exit step.
                    x = f - 97.0
                    slope = (0.002, -0.010, -0.010)[i]
                    dy = mid * u.ease((f - 82) / 12) * u.ease((130 - f) / 28)
                    dy += (slope * x + 0.034 * x * x) * math.exp(-1.7 * x * x)
                yaw = track(i, f)[1]
                poses.append(retract(c.pose.bones, yaw if side == "B" else 0.0, dy))
            act = action(side + str(i), poses, "root")
            act["shorten_m"] = mid
        path("Move" + str(i), i, True)
        path("Aim" + str(i), i, False)
    for o in s.objects:
        o.hide_viewport = False
    for actor, n in [(k, "Movimento"), (c, "Mira")]:
        parent = bpy.data.objects.new(n, None)
        s.collection.objects.link(parent)
        parent.empty_display_size = 0.035
        parent.animation_data_create()
        for o in list(s.objects):
            if (o == actor or o.find_armature() == actor) and not o.parent:
                o.parent = parent
        actor.hide_set(True)
    use(s)
    for a in list(bpy.data.actions):
        if not any(
            a.name == prefix + str(i)
            for prefix in ["Step", "Move", "Aim", "A", "B"]
            for i in range(len(CASES))
        ):
            bpy.data.actions.remove(a)
    for f, n in [
        (64, "Preavviso"),
        (78, "Passo"),
        (97, "Risoluzione"),
        (115, "Due appoggi"),
        (172, "Ripresa"),
    ]:
        s.timeline_markers.new(n, frame=f)
    s.frame_start = 64
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Bersaglio_R02.blend"), compress=True)
    for o in list(s.objects):
        if o not in [k, c, s.objects["Crawler"], k.parent, c.parent]:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
