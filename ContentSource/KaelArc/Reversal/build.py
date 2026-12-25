"""Reversal on a free floor. 60 fps. Rotation and position stay off the rig."""

from pathlib import Path
import math, sys, hashlib
import bpy
import numpy as np
from mathutils import Vector, Matrix
from scipy.interpolate import PchipInterpolator

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W / "k" / "UpperBody"))
import motion as upper

m = upper.prior()
R = m.rot
ease = m.ease
V = Vector
START, END = 36, 159
T = np.arange(START * 4, END * 4 + 1) / 4
CASES = dict(
    Sinistra=90,
    Destra=-90,
    Obliquo=135,
    ObliquoR=-135,
    Inverso=180,
    InversoR=-180,
    Lascia=180,
    LasciaR=-180,
)
STUDY = W / "Inversione_R02.blend"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def at(s, f):
    s.frame_set(int(f), subframe=f % 1)


def place(s, key, side="B"):
    r = s.objects["Kael"]
    r.animation_data.action = bpy.data.actions[side + "_" + key]
    r.parent.animation_data.action = bpy.data.actions["Percorso_" + key]
    s.frame_set(90)


def yaw(angle):
    return R("Z", angle)


def lerp(A, B, t):
    return A.to_quaternion().slerp(B.to_quaternion(), t).to_matrix()


def pulse(t, lo, mid, hi):
    return ease((t - lo) / (mid - lo)) * ease((hi - t) / (hi - mid))


def keys(act, path, rows, times=T):
    for j, col in enumerate(np.array(rows).T):
        c = act.fcurves.new(path, index=j)
        pts = c.keyframe_points
        pts.add(len(times))
        pts.foreach_set("co", np.c_[times, col].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        c.update()


def action(name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    return act


S = Matrix.Diagonal((-1.0, 1.0, 1.0))


def mirror(name):
    if name.endswith((".L", ".R")):
        return name[:-1] + ("L" if name.endswith("R") else "R")
    return name


def reflect(p, D):
    return S @ p, {name: S @ D[mirror(name)] @ S for name in D}


def travel(t, angle, release):
    # Analytic braking along the old heading. New axial speed begins at zero.
    d = t / 15 if t <= 0 else 0.4 * (1 - max(0, 1 - t / 12) ** 2)
    u = max(0, t - 12)
    speed = min(36, u)
    dist = speed * speed / 1080 + max(0, u - 36) / 15
    if release and u > 5:
        v = min(8, u - 5)
        dist = (25 + 10 * v * (1 - v / 16)) / 1080
    return V((0, -d, 0)) + yaw(angle) @ V((0, -dist, 0))


def facing(t, angle):
    return angle * ease(t / 32)


def arrival(t, angle, release):
    center = travel(t, abs(angle), release)
    return (S @ center if angle < 0 else center), facing(t, angle)


def joint(D, rest, hip, tag, foot, orient, rel):
    u, l, z = [part + "." + tag for part in ("Thigh", "Shin", "Foot")]
    a = rest[l] - rest[u]
    b = rest[z] - rest[l]
    axis = foot - hip
    unit = axis.normalized()
    pole = yaw(0.30 * rel) @ V(((0.11 if tag == "L" else -0.11), -1, 0))
    pole = (pole - unit * unit.dot(pole)).normalized()
    x = (axis.length_squared + a.length_squared - b.length_squared) / (2 * axis.length)
    assert abs(x) < a.length, (tag, axis.length, a.length + b.length)
    knee = unit * x + pole * math.sqrt(a.length_squared - x * x)
    D[u] = a.rotation_difference(knee).to_matrix()
    D[l] = b.rotation_difference(axis - knee).to_matrix()
    D[z] = orient


Y = V((0, -0.4, 0))


def ankle(p, D, rest, tag):
    u, l, z = [part + "." + tag for part in ("Thigh", "Shin", "Foot")]
    return (
        p
        + D["Pelvis"] @ (rest[u] - rest["Pelvis"])
        + D[u] @ (rest[l] - rest[u])
        + D[l] @ (rest[z] - rest[l])
    )


class Turn:
    def __init__(self, src, rest, angle, release):
        self.rest, self.a, self.stop = rest, angle, release
        self.src = src
        self.first = src[72 * 4]
        self.last = src[0]
        self.weight = PchipInterpolator(
            [0, 5, 11, 16, 22, 28, 34, 41, 46, 51],
            [
                (0.016, 0.834),
                (0.055, 0.753),
                (0.034, 0.721),
                (-0.035, 0.752),
                (-0.031, 0.733),
                (0.039, 0.769),
                (0.006, 0.771),
                (-0.037, 0.766),
                (-0.018, 0.845),
                (0.016, 0.834),
            ],
        )

    def target(self, t, tag):
        a, end, rest = self.a, self.stop, self.rest
        z = "Foot." + tag
        h = rest[z].z
        lift = V((0, 0, 1))

        def swing(lo, hi, fr, to, ori, goal, clear, offset=V()):
            u = min(1.0, max(0.0, (t - lo) / (hi - lo)))
            w = ease((u - 0.09) / 0.82)
            amp = math.sin(math.pi * u) ** 1.55
            return fr.lerp(to, w) + lift * (clear * amp) + offset * (4 * w * (1 - w)), lerp(
                ori, goal, w
            )

        first = ankle(*self.first, rest, tag)
        rot = self.first[1][z]
        final = travel(51, a, end)
        last = final + yaw(a) @ ankle(*self.last, rest, tag)
        lastrot = yaw(a) @ self.last[1][z]
        if tag == "L":
            if t <= 11:
                p, D = self.src[round(4 * (72 + t))]
                return travel(t, a, end) + ankle(p, D, rest, tag), D[z]
            first = V((0.078, -0.29, h))
            ordinary = travel(22, a, False) + yaw(a) @ V((0.145, -0.212, h))
            release = ease((t - 17) / 5.5) if end else 0
            dest = ordinary.lerp(final + yaw(a) @ rest[z], release)
            c = (0.85 + 0.15 * release) * a
            if end or t <= 29:
                return swing(11, 23, first, dest, yaw(0), yaw(c), 0.13, V((0.086, 0.072, 0)))
            if t <= 39:
                axis = yaw(c) @ R("X", 24 * ease((t - 29) / 8))
                pivot = dest + yaw(c) @ V((0, -0.213, -h))
                off = axis @ V((0, 0.213, h))
                if t <= 37:
                    return pivot + off, axis
            axis = yaw(c) @ R("X", 24)
            start = dest + yaw(c) @ V((0, -0.213, -h)) + axis @ V((0, 0.213, h))
            return swing(37, 51, start, last, axis, lastrot, 0.147)
        yaw1 = 0.36 * a
        mid = Y + yaw(yaw1) @ V((-0.182, -0.034, h)) + V((-0.079, 0, 0))
        if t <= 23:
            # The right shoe already trails in the air as the left heel lands.
            u = min(1, t / 11)
            w = ease(u / 0.9)
            p = first.lerp(mid, w) + V(
                (-0.128 * 4 * w * (1 - w), 0, 0.022 * math.sin(math.pi * u) ** 2)
            )
            velocity = 4 * (first - ankle(*self.src[287], rest, tag) + V((0, -1 / 60, 0)))
            p += velocity * t * max(0, 1 - t / 5) ** 2
            return p, lerp(rot, yaw(yaw1), w)
        dest = (
            final + yaw(a) @ rest[z]
            if end
            else travel(35, a, end) + yaw(a) @ V((-0.104, -0.245, h))
        )
        if end or t <= 39:
            return swing(23, 35, mid, dest, yaw(yaw1), yaw(a), 0.154, V((0.106, -0.025, 0)))
        axis = yaw(a) @ R("X", 32 * ease((t - 39) / 6))
        pivot = dest + yaw(a) @ V((0, -0.213, -h))
        off = axis @ V((0, 0.213, h))
        if t <= 45:
            return pivot + off, axis
        u = (t - 45) / 6
        velocity = yaw(a) @ (
            4 * (ankle(*self.src[1], rest, tag) - ankle(*self.last, rest, tag) + V((0, -1 / 60, 0)))
        )
        p = (pivot + off).lerp(last, ease(u)) + velocity * (t - 51) * u * u
        return p + lift * (0.023 * math.sin(math.pi * u) ** 2), lerp(axis, lastrot, ease(u))

    def pose(self, t):
        if t <= 0:
            return self.src[round((72 + t) * 4)]
        if t >= 51:
            return self.src[648 if self.stop else round((t - 51) % 36 * 4)]
        a = self.a
        az = facing(t, a)
        p0, D0 = self.src[round((72 + min(18, t)) * 4)]
        p1, D1 = self.src[648 if self.stop else round((t - 51) % 36 * 4)]
        idle = self.src[648]
        x, h = self.weight(t)
        p = V((x, 0, h))
        gain = ease((t - 30) / 21)
        p = p.lerp(p1, gain)
        D = {n: lerp(lerp(d, idle[1][n], ease((t - 5) / 20)), D1[n], gain) for n, d in D0.items()}
        for name, frac in [("Head", 0.63), ("Chest", 0.3), ("Spine", 0.17), ("Pelvis", -0.09)]:
            ahead = (facing(t + 6, a) - az) * ease(t / 6)
            D[name] = yaw(ahead * frac) @ D[name]
        for tag, direction in zip("LR", (1, -1)):
            for name, spread in [("Arm", 13), ("Forearm", 7), ("Hand", 4)]:
                n = name + "." + tag
                D[n] = R("Y", -direction * spread * pulse(t, 2, 22, 47)) @ D[n]
            target, orient = self.target(t, tag)
            hip = p + D["Pelvis"] @ (self.rest["Thigh." + tag] - self.rest["Pelvis"])
            fore = orient @ V((0, -1, 0))
            angle = math.degrees(math.atan2(fore.x, -fore.y))
            rel = (angle - az + 180) % 360 - 180
            joint(
                D,
                self.rest,
                hip,
                tag,
                yaw(-az) @ (target - travel(t, a, self.stop)),
                yaw(-az) @ orient,
                rel,
            )
        return p, D


def build():
    assert (
        digest(W / "Arms.blend")
        == "200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4"
    )
    s, r = m.load_pilot(W.parent / "Kael.glb")
    r.name = "Kael"
    for tr in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(tr)
    with bpy.data.libraries.load(str(W / "Arms.blend")) as (_, lib):
        lib.actions = [upper.PORTABLE]
    r.animation_data.action = lib.actions[0]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    rest = {q.name: q.head_local.copy() for q in r.data.bones}
    axes = {q.name: q.matrix_local.to_3x3() for q in r.data.bones}
    src = {}
    for i in [*range(361), 648]:
        at(s, i / 4)
        src[i] = (
            r.pose.bones["Pelvis"].head.copy(),
            {p.name: p.matrix.to_3x3() @ axes[p.name].inverted() for p in r.pose.bones},
        )
    center = bpy.data.objects.new("Centro", None)
    s.collection.objects.link(center)
    center.empty_display_size = 0.05
    center.animation_data_create()
    for ob in s.objects:
        if not ob.parent and ob != center:
            ob.parent = center
    prepared = {}
    for key, a in CASES.items():
        end = key.startswith("Lascia")
        sig = abs(a), end
        if sig not in prepared:
            turn = Turn(src, rest, *sig)
            rows = []
            for f in T:
                try:
                    rows.append(turn.pose(f - 72))
                except Exception:
                    print(key, f, flush=True)
                    raise
            prepared[sig] = rows
        if "--test" in sys.argv:
            continue
        path = action("Percorso_" + key)
        times = np.arange(16 * START, 16 * END + 1) / 16
        moves = [arrival(f - 72, a, end) for f in times]
        keys(path, "location", [v for v, y in moves], times)
        keys(path, "rotation_euler", [(0, 0, math.radians(y)) for v, y in moves], times)
        for side in "AB":
            act = action(side + "_" + key)
            rotations = {n: [] for n in rest if n != "Root"}
            locs = []
            for i, f in enumerate(T):
                p, D = (
                    prepared[sig][i]
                    if side == "B" or f <= 72
                    else src[648 if end and f >= 89 else round((f - 72) % 36 * 4)]
                )
                if a < 0:
                    p, D = reflect(p, D)
                locs.append(axes["Pelvis"].inverted() @ (p - rest["Pelvis"]))
                for n in rotations:
                    parent = r.pose.bones[n].parent.name
                    q = (
                        axes[n].inverted() @ D[parent].transposed() @ D[n] @ axes[n]
                    ).to_quaternion()
                    if rotations[n]:
                        q.make_compatible(rotations[n][-1])
                    rotations[n].append(q.normalized())
            for n, vals in rotations.items():
                keys(act, f'pose.bones["{n}"].rotation_quaternion', vals)
            keys(act, 'pose.bones["Pelvis"].location', locs)
    if "--test" in sys.argv:
        return
    for ob in s.objects:
        ob.hide_viewport = False
    place(s, "Inverso")
    for act in list(bpy.data.actions):
        if act.name.split("_")[-1] not in CASES:
            bpy.data.actions.remove(act)
    s.frame_start, s.frame_end = START, END
    for f, tag in [
        (72, "Input"),
        (84, "Freno"),
        (89, "Rilascio facoltativo"),
        (104, "Volta"),
        (123, "Ciclo"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    r.hide_set(True)
    upper.frame_model()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for ob in list(s.objects):
        if ob not in (r, center):
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
