"""Interruption and return. Distances are external to both rigs."""

from pathlib import Path
import math, sys, types, hashlib
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path[:0] = [str(H.parent), str(W)]
import motion as m
import continuity as hero

BASE = "b7683008c71609aa6c1308eb739b13a26c79d0cfb16bbcc3ec327664766ad08d"
A = m.TAKE
B = "Passo"
WALL = "Parete"
Q = "Q_Lato"
CASES = {
    B: (1, 0, "B_Passo", 84.4),
    "Vicino": (2, -9, "B_Vicino", 83.6),
    "Obliquo": (1, 9, "B_Lontano", 85.4),
    WALL: (2, 90, "Q_Lato", 69),
    Q: (0, 90, "Q_Lato", 69),
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def at(s, f):
    s.frame_set(int(f), subframe=f % 1)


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


def new(name):
    a = bpy.data.actions.new(name)
    a.use_fake_user = True
    return a


class Lane:
    def __init__(self, label):
        self.label = label
        self.name = B if label == A else label
        drop, self.yaw, self.kael, self.hit_pose = CASES[self.name]
        self.drop = drop
        self.h = m.STOP - 23 * drop
        self.total = m.path(self.h)
        self.ready = self.h + 129
        self.end = self.ready + self.total / (2.30 / 60)
        self.hold = label == A
        self.side = self.name in (WALL, Q)
        self.delay = (84 if self.side else self.h) - self.hit_pose
        self.lock = (
            6.9
            if self.side
            else self.total + 2.80 + (self.advance(self.h) if self.name == B else 0)
        )
        self.bias = 0.0
        self.settle = 0.0 if self.name == Q else 0.67 if self.name == WALL else 0.374
        self.half = (self.end - self.ready) / (2 * round((self.end - self.ready) / 31))
        self.steps = [self.make_steps(j) for j in range(4)]
        self.limb = types.FunctionType(m.limb.__code__, dict(vars(m), footprint=self.foot))

    def advance(self, f):
        return 0.11 * m.ramp((f - self.delay - 74) / 20)

    def distance(self, f):
        if self.hold or f <= self.ready:
            return min(m.path(f), self.total)
        return max(0, self.total - (f - self.ready) * (2.30 / 60))

    def track(self, f):
        x, z, delta = 0, 0, 0
        if self.side:
            q = max(86, 102 + f - 84)
            d, z, _ = hero.track(q)
            x = hero.D1 - d - 0.56
        if self.name == B:
            delta = self.advance(f)
        return Vector((0, -self.distance(f), 0)), Vector((x, -self.lock + delta, z))

    def make_steps(self, j):
        shift = 23 * self.drop
        src = m.STEPS[j]
        front = j < 2
        steps = src[: -1 - self.drop]
        if front:
            # Keep the last front pair on the brake, then step back under load.
            if self.name == WALL:
                a, end, d, q = steps[-1]
                steps[-1] = (a, end, d - 0.16, q)
            a, end, d, q = src[-1]
            steps.append((a - shift, end - shift, self.total - self.settle, q))
        else:
            a, end, d, q = src[-1]
            # Preload the trailing leg as the head reaches the far side of the rotated knee.
            if self.name == "Obliquo" and j == 3:
                a -= 0.8
            steps.append((a - shift, end - shift, self.total - self.settle, 0.22))
        # During reverse the actor controls displacement. One diagonal stays under load.
        half = self.half
        lift = self.ready + (-0.5 if j in (0, 3) else 0.5) * half
        while lift < self.end - 1.0e-6:
            land = min(self.end, lift + half - 1.0)
            mid = lift + 1.5 * half - 0.5
            first = max(0, self.distance(mid) - self.settle * m.ramp((self.ready + 35 - mid) / 35))
            if lift + 2 * half >= self.end - 1.0e-6:
                first = 0.0
            steps.append((lift, land, first, 0.135 if land < self.end else 0.082))
            lift += 2 * half
        return steps

    def foot(self, f, j):
        advance = 0.0
        z = tilt = side = 0.0
        for a, end, d, lift in self.steps[j]:
            if f <= a:
                break
            if f >= end:
                advance = d
                continue
            t = (f - a) / (end - a)
            pulse = math.sin(math.pi * t) ** 2
            advance += (d - advance) * m.ramp(t)
            z = lift * pulse
            side = 0.055 * pulse * (-1) ** j
            tilt = (
                min(10, lift * 47)
                * pulse
                * math.cos(math.pi * t)
                * (-1 if a > self.ready - 12 else 1)
            )
            break
        return np.array([side, self.distance(f) - advance, z]), tilt

    def body(self, f):
        join = m.STOP - 23 * self.drop - 2.65909
        t = min(280, f + 23 * self.drop)
        sway, push, dz, pitch = [
            float(fn(f) + (fn(t) - fn(f)) * m.ramp((f - join + 5) / 5))
            if f < join
            else float(fn(t))
            for fn in (m.sway, m.push, m.dz, m.pitch)
        ]
        if f <= self.h:
            push += self.bias * m.ramp((f - self.h + 6) / 6)
        elif self.name != Q:
            brace = self.settle - self.bias
            dt = f - self.h
            if self.name == WALL:
                push += self.bias + brace * min(1, dt / 6) ** 0.85
            else:
                recoil = 1 - max(0, 1 - dt / 5.6) ** 1.4
                push += (
                    self.bias + brace * recoil + 0.068 * m.ramp(dt / 3.5) * m.ramp((9 - dt) / 4.5)
                )
        wind = m.ramp((f - 30) / 7) * m.ramp((self.h + 8 - f) / 8)
        nod = 2.2 * math.sin(math.pi * (f - 37) / 10) * m.ramp((48 - f) / 9) if f > 37 else 0
        release = m.ramp((f - self.h - 15) / 8) * m.ramp((self.ready - f) / 8)
        if f >= self.ready - 10:
            phase = (f - self.ready) * math.pi / self.half
            gain = m.ramp((f - self.ready + 10) / 10) * m.ramp((self.end - f) / 10)
            sway += 0.046 * math.sin(phase) * gain
            pitch += 1.6 * math.cos(phase * 2) * gain
            dz -= (0.062 + 0.023 * math.sin(phase * 2)) * gain
            push = self.settle * m.ramp((self.ready + 35 - f) / 35)
        body = m.transform(
            m.BODY,
            m.Rotation.from_euler("xyz", [pitch, sway * 36, sway * 29], degrees=True).as_matrix(),
            m.BODY + [sway, push, dz],
        )
        return body, 16 * wind + nod, release

    def pose(self, f, low):
        body, pitch, release = self.body(f)
        return np.array(
            [
                np.eye(4),
                body,
                *[body @ a for a in m.hinges(pitch, release)],
                *[mat for j in range(4) for mat in self.limb(f, j, body, low[j])],
            ]
        )


def activate(s, label):
    c = Lane(label)
    name = c.name
    s.objects[m.RIG].animation_data.action = bpy.data.actions[label]
    k = s.objects["Kael"]
    k.rotation_mode = "XYZ"
    k.rotation_euler.z = -math.pi / 2 if c.side else math.radians(180 + c.yaw)
    k.animation_data.action = bpy.data.actions["R02_" + name]
    s.objects["Percorso"].animation_data.action = bpy.data.actions["Percorso_" + label]
    s.objects["Giocatore"].animation_data.action = bpy.data.actions["Giocatore_" + name]
    s.objects["Ostacolo"].hide_set(label != WALL)
    s.frame_end = math.ceil(c.end) + 5
    at(s, c.h)


def points(obj):
    co = np.empty(3 * len(obj.data.vertices), "f")
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3).astype(float)


def apply(v, a):
    return v @ a[:3, :3].T + a[:3, 3]


def calibrate(s, c, head, player):
    body, pitch, release = c.body(c.h)
    local = points(head) + m.PIV["Head"]
    tip = apply(local, body @ m.hinges(pitch, release)[0])
    if c.name == WALL:
        return -tip[:, 1].min() - 2.38 + 0.00025
    if c.side:
        return 0.0
    at(s, c.h)
    dep = bpy.context.evaluated_depsgraph_get()
    tri = np.array([p.vertices[:] for p in head.data.polygons])
    shells = []
    for o in player:
        if o.type != "MESH" or not o.find_armature():
            continue
        v = apply(points(o.evaluated_get(dep)), np.array(o.matrix_world)) + [0, c.total, 0]
        if v[:, 1].max() < -3:
            continue
        shells.append(
            (
                o.name,
                BVHTree.FromPolygons(
                    v.tolist(), [tuple(p.vertices) for p in o.data.polygons], all_triangles=True
                ),
            )
        )

    def overlaps(y):
        a = BVHTree.FromPolygons((tip + [0, y, 0]).tolist(), tri.tolist(), all_triangles=True)
        return [name for name, t in shells if a.overlap(t)]

    lo, hi = -0.48, 0.28
    assert overlaps(lo) and not overlaps(hi)
    for _ in range(14):
        mid = (lo + hi) / 2
        if overlaps(mid):
            lo = mid
        else:
            hi = mid
    print(c.name, "impact", overlaps(lo), hi, flush=True)
    return hi + 0.00023


def key_rig(c, r, low, times):
    a = new(c.name)
    rest = np.array([r.data.bones[n].matrix_local for n in m.NAMES])
    inv = np.linalg.inv(rest)
    parents = [m.NAMES.index(r.data.bones[n].parent.name) for n in m.NAMES[1:]]
    skin = np.stack([c.pose(f, low) for f in times])
    loc = inv[None, 1:] @ np.linalg.inv(skin[:, parents]) @ skin[:, 1:] @ rest[None, 1:]
    for j, n in enumerate(m.NAMES[1:]):
        q = m.Rotation.from_matrix(loc[:, j, :3, :3]).as_quat()[:, [3, 0, 1, 2]]
        insert(a, n, "rotation_quaternion", times, q)
        if j == 0 or j >= 4:
            insert(a, n, "location", times, loc[:, j, :3, 3])
    return a.name


def build():
    assert sha(H.parent / "Borer.blend") == BASE
    assert (
        sha(W / "Ram.blend") == "a1315fc44950a9795bebaedc5c57dd6e48fd3c38dd385556de8aa1a3de2b80bf"
    )
    low = m.read(W)[-1]
    s, k = hero.load_pilot(W.parent / "Kael.glb")
    k.name = "Kael"
    player = list(s.objects)
    for t in list(k.animation_data.nla_tracks):
        k.animation_data.nla_tracks.remove(t)
    with bpy.data.libraries.load(str(H.parent / "Borer.blend")) as (_, lib):
        lib.objects = [m.RIG, *["SM_MineBorer_" + n for n in m.PIV]]
        lib.actions = [A]
    for o in lib.objects:
        s.collection.objects.link(o)
    mob = lib.objects
    with bpy.data.libraries.load(str(W / "Ram.blend")) as (_, lib):
        lib.actions = ["Kael_" + n for n in ["B_Vicino", "B_Passo", "B_Lontano", "Q_Lato"]]
    rig = s.objects[m.RIG]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -Lane(WALL).total - 2.46, 0.40))
    wall = bpy.context.object
    wall.name = "Ostacolo"
    wall.scale = (4.4, 0.16, 0.80)
    carriers = []
    for name, group in [("Percorso", mob), ("Giocatore", player)]:
        o = bpy.data.objects.new(name, None)
        s.collection.objects.link(o)
        o.animation_data_create()
        o.empty_display_size = 0.05
        for child in group:
            if not child.parent:
                child.parent = o
        carriers.append(o)
    keep = [A]
    bpy.data.actions[A].use_fake_user = True
    for label in [A, *CASES]:
        c = Lane(label)
        print(label, c.h, c.total, c.ready, c.end, flush=True)
        times = np.unique(
            np.round(
                np.r_[
                    np.arange(1550) / 10,
                    np.arange(620, int((c.end + 6) * 4)) / 4,
                    c.h,
                    c.ready,
                    c.end,
                    hero.LAND - 18,
                    *[np.array(t)[:, :2].ravel() for t in c.steps],
                ],
                5,
            )
        )
        for j, o in enumerate(carriers):
            if label == A and j == 1:
                continue
            a = new(o.name + "_" + label)
            keep.append(a.name)
            insert(a, "", "location", times, [c.track(f)[j] for f in times])
            o.animation_data.action = a
        if label == A:
            continue
        a = bpy.data.actions["Kael_" + c.kael].copy()
        a.name = "R02_" + label
        keep.append(a.name)
        a.use_fake_user = True
        for fc in a.fcurves:
            for pt in fc.keyframe_points:
                pt.co.x += c.delay
            fc.update()
        k.animation_data.action = a
        k.rotation_mode = "XYZ"
        k.rotation_euler.z = -math.pi / 2 if c.side else math.radians(180 + c.yaw)
        c.bias = calibrate(s, c, s.objects["SM_MineBorer_Head"], player)
        s[label + "bias"] = c.bias
        keep.append(key_rig(c, rig, low, times))
    activate(s, B)
    for a in list(bpy.data.actions):
        if a.name not in keep:
            bpy.data.actions.remove(a)
    for f, tag in [
        (0, "Approccio"),
        (30, "Preparazione"),
        (84, "Carica"),
        (118, "Passo • impatto a 117,659"),
        (133, "Passo • esposizione"),
        (247, "Passo • rientro"),
        (375, "Passo • riposo"),
    ]:
        s.timeline_markers.new(tag, frame=f)
    s.frame_start = 0
    rig.hide_set(True)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Perforatore_Kael.blend"), compress=True)
    for o in player:
        if o != k:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
