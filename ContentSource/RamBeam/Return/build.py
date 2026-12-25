"""Interruption of an already active retreat. 60 fps, metres, yaw about Z."""

from pathlib import Path
import math, sys
import bpy
import numpy as np
from mathutils import Vector

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(H.parent))
from Player import build as old
from Player.build import m, hero, at as at

C = old.Course(old.MISS)
START = 145
HOLD = 64
STUDY = W / "Rientro_R02.blend"
# Stop frame, lane crossing angle, walk phase, longitudinal separation at midpoint (metres).
CASES = {
    "Sinistra": (212.4, -5, 56, 1.53946),
    "Diagonale": (239.5, 0, 30, 1.52425),
    "Destra": (276.6, 6, 46, 1.52399),
    "Libera": (239.5, 0, 23, 1.58),
}
WIDTH = 0.092


def scenario(key):
    f, yaw, phase, gap = CASES[key]
    return (
        f,
        math.radians(yaw),
        phase,
        gap,
        0 if key == "Libera" else 86 if key == "Sinistra" else HOLD,
    )


def path(key, f):
    h, a, phase, gap, hold = scenario(key)
    dt = f - h - 4
    x = 0.872 * dt / 60
    return Vector((x * math.cos(a) + (2.61 if not hold else 0), gap - C.d(h) + x * math.sin(a), 0))


def virtual(key, f):
    h, a, phase, gap, hold = scenario(key)
    return f - min(hold, max(0.0, f - h))


def end(key):
    return int(C.end + scenario(key)[4] + 8)


def activate(s, key, side="B"):
    for ob, act in [
        ("Ram", side + "_" + key),
        ("Carica", "Rientro_" + key),
        ("Kael", "Kael_" + key),
        ("Giocatore", "Passo_" + key),
    ]:
        s.objects[ob].animation_data.action = bpy.data.actions[act]
    s.objects["Kael"].rotation_euler.z = math.pi / 2 + scenario(key)[1]
    s.frame_start, s.frame_end = START, end(key)
    s.frame_set(round(CASES[key][0] + 4))


def stance(h, n):
    return next(
        (
            (last, start)
            for (_, last, _, _), (start, *_) in zip(C.plants[n], C.plants[n][1:])
            if last < h < start
        ),
        None,
    )


class Return:
    def __init__(self, key):
        self.key = key
        self.h, _, _, _, self.hold = scenario(key)
        self.release = self.h + self.hold
        self.moving = {n: stance(self.h, n) for n in m.LEGS}

    def foot(self, f, t, n):
        if not self.moving[n] or not self.hold or f <= self.h:
            return C.foot(t, n)
        a, c = self.moving[n]
        if t >= c:
            return C.foot(t, n)
        p, angle, tuck = C.foot(self.h, n)
        q = p.copy()
        q.y += 0.155
        q.z = 0
        if f <= self.release:
            u = min(1.0, (f - self.h) / 6.0)
            rate = (C.foot(self.h + 0.01, n)[0] - C.foot(self.h - 0.01, n)[0]) / 0.02
            rate.y += 0.035
            return (
                p.lerp(q, m.smooth(u)) + rate * (6 * u * (1 - u) ** 2),
                angle * (1 - m.smooth(u)),
                tuck * (1 - m.smooth(u)),
            )
        # Finish the abbreviated step without moving a planted hoof.
        u = (t - self.h) / (c - self.h)
        r = C.foot(c, n)[0]
        r.y += 0.035 * (c - self.h)
        off = q.lerp(r, m.smooth((u - 0.12) / 0.76))
        off.y -= 0.035 * (t - self.h)
        air = math.sin(math.pi * u) ** 2
        off.z = 0.044 * air
        return off, 0, 0.33 * air

    def pose(self, f, chains):
        t = virtual(self.key, f)
        q, loc = C.pose(t, chains)
        delta = loc["Barrel"]
        body = q["Barrel"]
        if 156 < t < 165:
            x, y, z, pitch, roll, bend, yaw, twist = C.curve(t)
            w = m.smooth((165 - t) / 9)
            delta.x += x * w
            body = body.slerp(m.rot(1, roll) @ m.rot(0, pitch), w)
            q["Barrel"] = body
            q["Head"] = q["Head"].slerp(m.rot(2, yaw) @ m.rot(1, twist) @ m.rot(0, bend), w)
        if t > 398:
            # Keep knee reserve as the last diagonal closes.
            delta.z -= 0.022 * m.smooth((t - 398) / 6) * m.smooth((421 - t) / 6)
        if self.hold and self.h < f < self.release + 9:
            age = f - self.h
            # The hindquarters absorb the stop. Relax the spine, keep looking down the lane.
            relax = m.smooth(age / 12) * m.smooth((self.release + 9 - f) / 9)
            brake = m.smooth(age / 4) * m.smooth((17 - age) / 13)
            pulse = math.sin(2 * math.pi * (age - 9) / 94)
            delta = delta.lerp(Vector((0, -0.021, -0.078 + 0.006 * pulse)), relax)
            delta.y += 0.040 * brake
            delta.z -= 0.026 * brake
            body = body.slerp(m.rot(0, 1.2), relax) @ m.rot(0, -2.2 * brake)
            q["Head"] = q["Head"].slerp(
                m.rot(2, 3 * pulse) @ m.rot(0, 3.8 + 1.3 * pulse), relax
            ) @ m.rot(0, 3.5 * brake)
            q["Barrel"] = body
        targets = {}
        for n, rest in chains.items():
            off, angle, tuck = self.foot(f, t, n)
            ankle = rest[2] + off
            front = n.startswith("Fore")
            side = 1 if n.endswith("L") else -1
            widen = Vector((side * WIDTH if front else 0, 0, 0))
            if front:
                loc["Upper_" + n] = widen
            hip = m.CENTER + body @ (rest[0] + widen - m.CENTER)
            radius = (rest[1] - rest[0]).length + (rest[2] - rest[1]).length - 0.006
            allowed = math.sqrt(radius**2 - (hip + delta - ankle).xy.length_squared)
            delta.z = min(delta.z, ankle.z + allowed - hip.z)
            targets[n] = hip, ankle, angle, tuck
        loc["Barrel"] = delta
        for n, (hip, ankle, angle, tuck) in targets.items():
            front = n.startswith("Fore")
            fold = (0.025 * m.smooth((C.ready - t) / 21) if front else 0) + (
                0.053 if front else -0.12 + 0.05 * m.smooth((t - 396) / 9)
            ) * tuck
            up, lo = m.solve(chains[n], hip + delta, ankle, fold)
            q["Upper_" + n] = body.inverted() @ up
            q["Shank_" + n] = up.inverted() @ lo
            q["Hoof_" + n] = lo.inverted() @ m.rot(0, angle)
        return q, loc


def channel(name):
    a = bpy.data.actions.new(name)
    a.use_fake_user = True
    return a


def make(key, chains):
    h, yaw, phase, gap, hold = scenario(key)
    times = np.arange(START * 10, end(key) * 10 + 1) / 10
    old.insert(
        channel("Rientro_" + key),
        "",
        "location",
        times,
        [(0, -C.d(virtual(key, t)), 0) for t in times],
    )
    old.insert(
        channel("Passo_" + key),
        "",
        "location",
        [START, end(key)],
        [path(key, t) for t in [START, end(key)]],
    )
    kael = channel("Kael_" + key)
    ts = np.arange(START * 8, end(key) * 8 + 1) / 8
    for fc in bpy.data.actions["C_Appoggi"].fcurves:
        d = kael.fcurves.new(fc.data_path, index=fc.array_index)
        values = [fc.evaluate(((f - h - 4 + phase) % 60) / 2) for f in ts]
        d.keyframe_points.add(len(ts))
        d.keyframe_points.foreach_set("co", np.c_[ts, values].astype("f").ravel())
        for pt in d.keyframe_points:
            pt.interpolation = "LINEAR"
        d.update()
    calc = Return(key)
    print(key, calc.moving, flush=True)
    for side in "AB":
        data = []
        for f in times:
            if side == "A":
                t = f - hold if f >= h + hold else f
                if key == "Sinistra" and h < f < h + hold:
                    t = h + (f - h) * (256 / 3) / hold
                q, loc = C.pose(t, chains)
                for n in ["Upper_Fore_L", "Upper_Fore_R"]:
                    loc[n] = Vector((0, 0, 0))
            else:
                q, loc = calc.pose(f, chains)
            data.append((f, q, loc))
        old.action(side + "_" + key, data)


def build():
    assert (
        old.sha(H.parent / "Player/studio.blend")
        == "a1315fc44950a9795bebaedc5c57dd6e48fd3c38dd385556de8aa1a3de2b80bf"
    )
    assert (
        old.sha(W / "Walk.blend")
        == "79092c13558558b3007dc1eef6a1a12162c7282afcbc85d6d875bf7deada94ec"
    )
    assert old.sha(H.parent / "Ram.blend") == old.BASE
    s, k = hero.load_pilot(W.parent / "Kael.glb")
    player = list(s.objects)
    for t in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(t)
    with bpy.data.libraries.load(str(H.parent / "Ram.blend")) as (_, lib):
        lib.objects = ["Ram", "MarrowRam19"]
    for o in lib.objects:
        s.collection.objects.link(o)
    with bpy.data.libraries.load(str(W / "Walk.blend")) as (_, lib):
        lib.actions = ["C_Appoggi"]
    r = s.objects["Ram"]
    k.rotation_mode = "XYZ"
    for name, group in [("Carica", [r, s.objects["MarrowRam19"]]), ("Giocatore", player)]:
        carrier = bpy.data.objects.new(name, None)
        carrier.animation_data_create()
        carrier.empty_display_size = 0.04
        s.collection.objects.link(carrier)
        for obj in group:
            if not obj.parent:
                obj.parent = carrier
    chains = {
        leg: [r.data.bones[n + "_" + leg].head_local.copy() for n in ("Upper", "Shank", "Hoof")]
        for leg in m.LEGS
    }
    for key in CASES:
        make(key, chains)
    activate(s, "Diagonale")
    for act in list(bpy.data.actions):
        if act.name not in {
            p + "_" + key for key in CASES for p in ["A", "B", "Kael", "Passo", "Rientro"]
        }:
            bpy.data.actions.remove(act)
    for t, tag in [
        (165, "Ripartenza"),
        (240, "Stop a 239,5"),
        (246, "Quattro appoggi"),
        (244, "Incrocio"),
        (304, "Libero a 303,5"),
        (485, "Base"),
    ]:
        s.timeline_markers.new(tag, frame=t)
    r.hide_set(True)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for ob in player:
        if ob != k:
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
