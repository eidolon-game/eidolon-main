"""One charge, with the carrier controlled separately from the hooves."""

import sys
from pathlib import Path
import math
import hashlib
import bpy
import numpy as np
from mathutils import Vector
from scipy.interpolate import PchipInterpolator

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path[:0] = [str(H.parent), str(W)]
import motion as m
import continuity as hero

A = m.TAKE
B = "B_Passo"
MISS = "Q_Lato"
CASES = {B: (84.4, 0, 1.81805), "B_Vicino": (83.6, -9, 1.66388), "B_Lontano": (85.4, 9, 1.66211)}
BASE = "8cb71cd3f2768948415c191674051d040798d1215572e75a11014b8ec15beb84"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def at(s, f):
    s.frame_set(int(f), subframe=f % 1)


def walk(f):
    return 0.110 * m.smooth((f - 74) / 20)


class Course:
    def __init__(self, label):
        self.label = label
        self.free = label == MISS
        self.h, self.yaw, self.extra = CASES[B if label in (A, MISS) else label]
        self.lock = 0.2 * (self.h - 69) + self.extra
        self.n = 3 if self.free else 1
        if self.free:
            self.h = 114.0
            self.yaw = 90
        self.total = 0.2 * (self.h - 69)
        self.ready = self.h + (51 if self.free else 69)
        self.back = round((self.total - 0.04) / 0.035, 1)
        self.end = self.ready + self.back
        self.stride = (self.h - 69) / self.n
        self.curve = self.torso()
        self.plants = {n: self.stances(n) for n in m.LEGS}

    def d(self, f):
        if self.label == A or f <= self.ready:
            return max(0, min(self.total, (f - 69) * 0.2))
        return self.total - 0.035 * min(self.back, f - self.ready)

    def track(self, f):
        x, z, delta = 0, 0, 0
        if self.free:
            q = max(86, 102 + f - 69)
            x, z, _ = hero.track(q)
            x = hero.D1 - x
        elif self.label in (B, A):
            delta = walk(f)
        return Vector((0, -self.d(f), 0)), Vector((x, -self.lock + delta, z))

    def torso(self):
        points = m.keys[:3].tolist()
        points.append(m.keys[3].tolist())
        for j in range(self.n):
            for row in m.keys[4:13]:
                t = row[0]
                if j == self.n - 1 and t >= 81.6:
                    break
                points.append([69 + (j + (t - 69) / 15.4) * self.stride, *row[1:]])
        for t in (97, 98.4):
            p = m.curve(t)
            p[1] = (-0.046 if t == 97 else -0.113) * (0.55 if self.free else 1)
            points.append([self.h - (99.8 - t) * self.stride / 15.4, *p])
        # Brace, recoil and replant, without the head roll of the obstacle response.
        kick = 1 if not self.free else 0.5
        for dt, x, y, z, pitch, roll, bend, yaw, twist in [
            (0, 0.009, -0.181 * kick, -0.134, 1, -1, 12, 0, 0),
            (0.6, 0.009, -0.154 * kick, -0.149, 2, -1, 14, 0, 0),
            (2.2, 0.012, -0.044 * kick, -0.208, 4, -3, 20, 1, -2),
            (4.6, 0.025, 0.071 * kick, -0.184, 2, -4, 9, 2, -2),
            (8.2, 0.024, 0.089 * kick, -0.126, -4, -3, -7, 1, -1),
            (13.2, 0.014, 0.062, -0.150, -1, -2, -3, 1, -1),
            (19.2, -0.011, 0.052, -0.180, 3, 2, 8, 2, -4),
            (29, -0.018, 0.047, -0.128, 1, 1, 4, 0, -1),
            (38, 0.008, 0.021, -0.078, -1, -0.5, 2, -3, 1),
            (46, 0, 0.008, -0.027, 0, 0, -1, 0, 0),
        ]:
            points.append([self.h + dt, x, y, z, pitch, roll, bend, yaw, twist])
        points.append([self.ready, 0, 0, 0, 0, 0, 0, 0, 0])
        return PchipInterpolator(*[np.array(points)[:, part] for part in (0, slice(1, None))])

    def stances(self, n):
        ref = m.plants[n]
        front = n.startswith("Fore")
        st = [ref[0]]
        for j in range(self.n if front else self.n - 1):
            t, _, y, x = ref[1]
            a = round(69 + (j + (t - 69) / 15.4) * self.stride, 1)
            st.append((a, a + 2.9, y + 0.2 * (t - 69) - self.d(a), x))
        t, _, y, x = ref[-2]
        rest = {"Fore_L": 35, "Fore_R": 25, "Hind_L": 17, "Hind_R": 7}[n]
        st.append((self.h + t - 99.8, self.h + rest, y + 6.16 - self.total, x))
        # Lift the first diagonal before reversal, then transfer to the second pair.
        first = n in ("Hind_R", "Fore_L")
        half = self.back / (2 * round(self.back / 21))
        lead = -half / 2 if first else half / 2
        t = self.ready + lead
        st.append((self.h + rest + 9, t, -self.total, 0))
        while t < self.end - 1.0e-5:
            a = min(self.end, t + half - 1)
            c = t + 2 * half
            y = -self.d((a + c) / 2) + (0.103 if front else -0.018)
            if c >= self.end - 1.0e-4:
                c = self.end + 14
                y = -self.d(self.end)
            st.append((a, c, y, 0.012 * min(1, max(0, (self.end - c) / half))))
            t = c
        return st

    def foot(self, f, n):
        sign = 1 if n.endswith("L") else -1
        front = n.startswith("Fore")

        def rate(time):
            if 69 < time < self.h:
                return 0.2
            if self.ready < time < self.end:
                return -0.035
            return 0

        for i, (a, c, y, dx) in enumerate(self.plants[n]):
            if a - 1.0e-6 <= f <= c + 1.0e-6:
                return Vector((sign * dx, y + self.d(f), 0)), 0, 0
            if f < a:
                _, last, y0, x0 = self.plants[n][i - 1]
                t = (f - last) / (a - last)
                air = math.sin(math.pi * t)
                run = last < self.h
                v = min(a - last, 4.2) if run else a - last
                rel = (y0 + self.d(last)) * (1 - m.smooth(t)) + (y + self.d(a)) * m.smooth(t)
                rel += v * (rate(last) * t * (1 - t) ** 2 - rate(a) * t * t * (1 - t))
                lift = (0.322 if front else 0.281) if run else 0.094
                if a >= self.end - 0.01:
                    lift = 0.048
                if front and last > self.h - 6 and run:
                    lift = 0.208
                z = lift * air**1.43 * (1 + 0.14 * math.cos(math.pi * t))
                xx = x0 + (dx - x0) * m.smooth(t) + (0.05 if run else 0.012) * air**2
                pitch = (
                    (22 if run else -6 if a >= self.ready else 6)
                    * air**1.62
                    * math.cos(math.pi * t)
                )
                return Vector((sign * xx, rel, z)), pitch, air**1.5
        raise ValueError((n, f, self.plants[n][-1]))

    def pose(self, f, chains):
        x, y, z, pitch, roll, bend, yaw, twist = self.curve(min(f, self.ready))
        if f > self.ready - 9:
            u = (f - self.ready) / self.back
            phase = 2 * math.pi * u * round(self.back / 21)
            gain = m.smooth((f - self.ready + 9) / 9) * m.smooth((self.end - f) / 8)
            x = 0.016 * gain * math.cos(phase)
            z = min(z, -gain * (0.078 + 0.012 * math.cos(2 * phase)))
            roll = 1.3 * gain * math.sin(phase)
            pitch = 1.0 * gain * math.sin(2 * phase)
            bend = -pitch * 1.25
            yaw = 3 * gain * math.sin(phase)
        # The plate turns towards the open side as the right foreleg braces.
        yaw += 5.9 * m.smooth((f - self.h - 1.6) / 3.3) * m.smooth((self.h + 31 - f) / 8)
        body = m.rot(1, roll) @ m.rot(0, pitch)
        head = m.rot(2, yaw) @ m.rot(1, twist) @ m.rot(0, bend)
        delta = Vector((x, y, z))
        targets = {}
        for n, rest in chains.items():
            hip = m.CENTER + delta + body @ (rest[0] - m.CENTER)
            offset, angle, tuck = self.foot(f, n)
            ankle = rest[2] + offset
            radius = (rest[1] - rest[0]).length + (rest[2] - rest[1]).length - 0.006
            allowed = math.sqrt(radius**2 - (hip - ankle).xy.length_squared)
            delta.z -= max(0, hip.z - ankle.z - allowed)
            targets[n] = ankle, m.rot(0, angle), tuck
        q = {"Barrel": body, "Head": head}
        for n, (ankle, hoof, tuck) in targets.items():
            front = n.startswith("Fore")
            rest = chains[n]
            hip = m.CENTER + delta + body @ (rest[0] - m.CENTER)
            fold = (0.025 * m.smooth((self.ready - f) / 21) if front else 0) + (
                0.053 if front else -0.12
            ) * tuck
            upper, lower = m.solve(rest, hip, ankle, fold)
            q["Upper_" + n] = body.inverted() @ upper
            q["Shank_" + n] = upper.inverted() @ lower
            q["Hoof_" + n] = lower.inverted() @ hoof
        return q, {"Barrel": delta}


def activate(s, label):
    test = Course(label)
    name = B if label == A else label
    r, k = s.objects["Ram"], s.objects["Kael"]
    r.animation_data.action = bpy.data.actions[label]
    k.animation_data.action = bpy.data.actions["Kael_" + name]
    k.rotation_mode = "XYZ"
    k.rotation_euler.z = -math.pi / 2 if test.free else math.radians(180 + test.yaw)
    for carrier, case in [("Carica", label), ("Giocatore", name)]:
        s.objects[carrier].animation_data.action = bpy.data.actions[carrier + "_" + case]
    s.frame_end = 222 if label == A else math.ceil(test.end) + 10
    at(s, test.h)


def insert(act, n, kind, frames, values):
    a = np.array(values)
    if kind == "rotation_quaternion":
        dots = (a[1:] * a[:-1]).sum(1)
        a[1:] *= np.cumprod(np.where(dots < 0, -1.0, 1.0))[:, None]
    for j, col in enumerate(a.T):
        path = ('pose.bones["' + n + '"].' if n else "") + kind
        fc = act.fcurves.new(path, index=j, action_group=n or "Studio")
        pts = fc.keyframe_points
        pts.add(len(frames))
        pts.foreach_set("co", np.c_[frames, col].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        fc.update()


def action(label, data):
    a = bpy.data.actions.new(label)
    a.use_fake_user = True
    for kind, j in [("rotation_quaternion", 1), ("location", 2)]:
        for n in data[0][j]:
            insert(a, n, kind, [p[0] for p in data], [p[j][n] for p in data])
    return a


def response(s, k, label):
    if label == MISS:
        a = bpy.data.actions["Kael_Arms_R02_17"].copy()
        a.name = "Kael_" + MISS
        a.use_fake_user = True
        for fc in a.fcurves:
            val = fc.evaluate(86)
            for pt in fc.keyframe_points:
                pt.co.x -= 33
                if pt.co.x < 53:
                    pt.co.y = val
            fc.update()
        return a
    hit = CASES[label][0]
    bones = k.pose.bones
    rest = {p.name: p.head_local.copy() for p in k.data.bones}
    bases = {p.name: p.matrix_local.to_3x3() for p in k.data.bones}
    k.animation_data.action = bpy.data.actions["B_Kael_Recoil"]
    frames = []
    for i in range(10 * 166 + 1):
        f = i / 10
        if i % 10 and (f < 65 or f > hit + 52):
            continue
        at(s, 97 + min(0, f - hit))
        basis = {p.name: p.matrix.to_3x3() @ bases[p.name].inverted() for p in bones}
        time = f - hit

        def pulse(start, peak, end):
            return m.smooth((time - start) / (peak - start)) * m.smooth((end - time) / (end - peak))

        force = pulse(0.25, 7, 37)
        delay = pulse(3, 12, 43)
        brace = pulse(1, 10, 39)
        shift = math.sin(math.pi * max(0, min(1, (f - 65) / 40))) if label == B else 0
        offset = Vector(
            (
                0.022 * force + 0.025 * shift,
                0.107 * force,
                -0.125 * brace - 0.022 * force - 0.038 * shift,
            )
        )
        R = basis.copy()
        for n, w, t in [
            ("Pelvis", 0.12, force),
            ("Spine", 0.65, force),
            ("Chest", 1, force),
            ("Head", 0.82, delay),
        ]:
            R[n] = (
                hero.rot("X", -18 * w * t)
                @ hero.rot("Z", -11 * w * t)
                @ hero.rot("Y", 3 * w * t)
                @ basis[n]
            )
        pelvis = bones["Pelvis"].head + offset
        for tag, sign in [("L", 1), ("R", -1)]:
            thigh, shin, foot = [n + "." + tag for n in ("Thigh", "Shin", "Foot")]
            hip = pelvis + R["Pelvis"] @ (rest[thigh] - rest["Pelvis"])
            ankle = bones[foot].head.copy()
            if label == B:
                step = max(0, min(1, (f - (67 if tag == "R" else 87)) / 15))
                ankle += Vector(
                    (
                        0,
                        walk(f) - 0.11 * m.smooth((step - 0.0625) / 0.875),
                        0.07 * math.sin(math.pi * step) ** 2,
                    )
                )
            a, c = rest[shin] - rest[thigh], rest[foot] - rest[shin]
            vec = ankle - hip
            u = vec.normalized()
            pole = Vector((sign * 0.21 * brace, -1, 0))
            pole = (pole - u * pole.dot(u)).normalized()
            x = (vec.length_squared + a.length_squared - c.length_squared) / (2 * vec.length)
            assert x < a.length, (f, x, a.length)
            knee = hip + u * x + pole * math.sqrt(a.length_squared - x * x)
            R[thigh] = a.rotation_difference(knee - hip).to_matrix()
            R[shin] = c.rotation_difference(ankle - knee).to_matrix()
            for part, start, swing in [("Arm", 2, 14), ("Forearm", 2.8, -25), ("Hand", 3.3, -29)]:
                n = part + "." + tag
                amt = pulse(start, 10 + start, 42 + start)
                R[n] = (
                    hero.rot("Z", -6 * amt)
                    @ hero.rot("Y", -sign * 18 * amt)
                    @ hero.rot("X", swing * amt)
                    @ basis[n]
                )
        q = {}
        for p in bones:
            n = p.name
            if n == "Root":
                continue
            q[n] = (
                bases[n].inverted() @ R[p.parent.name].transposed() @ R[n] @ bases[n]
            ).to_quaternion()
        frames.append((f, q, {"Pelvis": bases["Pelvis"].inverted() @ (pelvis - rest["Pelvis"])}))
    return action("Kael_" + label, frames)


def build():
    assert sha(H.parent / "Ram.blend") == BASE and sha(W / "Ram.glb") == m.DIGEST
    assert (
        sha(W / "KaelArms.blend")
        == "200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4"
    )
    assert (
        sha(W / "Hit.blend") == "e7a6abcf3fa35d1219d3d8371b1171619e7f46bdf808d898d99d4cd6293fbb72"
    )
    s, k = hero.load_pilot(W.parent / "Kael.glb")
    player = list(s.objects)
    for t in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(t)
    with bpy.data.libraries.load(str(H.parent / "Ram.blend")) as (_, lib):
        lib.objects = ["Ram", "MarrowRam19"]
        lib.actions = [A]
    for o in lib.objects:
        s.collection.objects.link(o)
    with bpy.data.libraries.load(str(W / "Hit.blend")) as (_, lib):
        lib.actions = ["B_Kael_Recoil"]
    with bpy.data.libraries.load(str(W / "KaelArms.blend")) as (_, lib):
        lib.actions = ["Kael_Arms_R02_17"]
    r = s.objects["Ram"]
    for o in s.objects:
        o.hide_viewport = o.type == "MESH"
    carriers = []
    for name, group in [("Carica", [r, s.objects["MarrowRam19"]]), ("Giocatore", player)]:
        t = bpy.data.objects.new(name, None)
        s.collection.objects.link(t)
        t.animation_data_create()
        t.empty_display_size = 0.05
        for o in group:
            if not o.parent:
                o.parent = t
        carriers.append(t)
    keep = [A]
    bpy.data.actions[A].use_fake_user = True
    chains = {
        leg: [r.data.bones[n + "_" + leg].head_local.copy() for n in ("Upper", "Shank", "Hoof")]
        for leg in m.LEGS
    }
    first = []
    for f in range(68):
        at(s, f)
        first.append(
            (
                f,
                {p.name: p.rotation_quaternion.copy() for p in r.pose.bones if p.name != "Root"},
                {"Barrel": r.pose.bones["Barrel"].location.copy()},
            )
        )
    for label in [A, *CASES, MISS]:
        c = Course(label)
        print(label, c.h, c.ready, c.end, flush=True)
        if label != A:
            frames = first.copy()
            for i in range(671, round(10 * c.end) + 101):
                frames.append((i / 10, *c.pose(i / 10, chains)))
            keep.append(action(label, frames).name)
            keep.append(response(s, k, label).name)
        for j, t in enumerate(carriers):
            if label == A and j == 1:
                continue
            a = bpy.data.actions.new(t.name + "_" + label)
            a.use_fake_user = True
            keep.append(a.name)
            times = np.arange(round(10 * c.end) + 101) / 10
            insert(a, "", "location", times, [c.track(f)[j] for f in times])
    for o in s.objects:
        o.hide_viewport = False
    activate(s, B)
    for a in list(bpy.data.actions):
        if a.name not in keep:
            bpy.data.actions.remove(a)
    for f, tag in [
        (0, "Prima raschiata"),
        (36, "Seconda raschiata"),
        (69, "Carica"),
        (84, "Stop a 84,4"),
        (87, "Compressione"),
        (154, "Ritorno"),
        (241, "Base"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    s.frame_start = 0
    s.frame_set(85)
    r.hide_set(True)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Ariete_Kael.blend"), compress=True)
    for o in player:
        if o != k:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
