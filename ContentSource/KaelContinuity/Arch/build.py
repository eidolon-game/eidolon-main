"""Static arch #113. C4 approach from B_Appoggio. Metres, 30 fps."""

from pathlib import Path
import math, sys, hashlib
import bpy
import numpy as np
from mathutils import Vector, Matrix
from scipy.interpolate import CubicSpline, PchipInterpolator

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W))
import legs
from legs import smooth as ease, yaw

END = 180
TIMES = np.arange(END * 4 + 1) / 4
CASES = {
    "Centro": (1.70, 14, 8.0),
    "Interno": (1.51, 14, 8.5),
    "Esterno": (1.89, 14, 7.75),
    "Arresto": (1.70, 6, 8.0),
}
FILES = {
    "Wall": "cf9fd3777c64db804dac7560faa4f426e8371bb23982de4351ffa540b5e6e110",
    "Arch": "b7769998cf7898d6a1c40f80ed78cf5e7d43bdf5a8103a5a148ffdab105d8494",
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def at(s, f):
    s.frame_set(int(f), subframe=f % 1)


def clamp(t):
    return min(1, max(0, t))


def curve(a, path, values):
    for j, x in enumerate(np.array(values).T):
        c = a.fcurves.new(path, index=j)
        pts = c.keyframe_points
        pts.add(len(TIMES))
        pts.foreach_set("co", np.c_[TIMES, x].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        c.update()


def play(s, case, label):
    s.objects["Percorso"].animation_data.action = bpy.data.actions["Mondo_" + case]
    s.objects["Kael"].animation_data.action = bpy.data.actions[label + "_" + case]
    s.frame_set(85)


def R(t):
    return math.sin(math.pi * max(0, min(1, t)))


class Pathway:
    def __init__(self, key):
        rise, self.n, self.period = CASES[key]
        x = np.linspace(0, 6.1, 1201)
        y = rise * np.sin(np.minimum(x / 2.75, 1) * math.pi / 2)
        d = np.r_[0, np.hypot(np.diff(x), np.diff(y)).cumsum()]
        self.pos = CubicSpline(d, np.stack([-x, y, x * 0], axis=1))
        self.start = self.track(0)[1]
        self.turn = PchipInterpolator(
            [0, 5, 14, 24, 36, 39], [0, 0, -29, -84, self.start, self.start]
        )
        self.weight = PchipInterpolator(
            [0, 5, 10, 15, 20, 25, 31, 37, 39],
            [
                [0, 0],
                [0.04, 0.024],
                [0.054, 0.051],
                [0, 0.04],
                [-0.046, 0.06],
                [0, 0.046],
                [0.049, 0.066],
                [-0.018, 0.055],
                [-0.03, 0.044],
            ],
        )

    def dist(self, g):
        t = max(0, min(self.n + 1, g))
        return 0.406 * (
            0.5 * t * t
            if t < 1
            else self.n - 0.5 * (self.n + 1 - t) ** 2
            if t > self.n
            else t - 0.5
        )

    def track(self, g):
        d = self.dist(g)
        u, v, _ = self.pos(d, 1)
        return Vector(self.pos(d)), math.degrees(math.atan2(u, -v))

    def clock(self, f):
        return (f - 39) / self.period

    def path(self, f):
        if f <= 39:
            return Vector(), float(self.turn(f))
        return self.track(self.clock(f))

    def phase(self, f):
        return self.dist(self.clock(f)) * 60 / 0.872

    def target(self, f, sign):
        # Each step moves between two world-space footprints. Split support on the spot.
        def point(a, c, width=0.098):
            return a + yaw(c) @ Vector((sign * width, 0, 0.085))

        prev, angle = point(Vector(), 0), 0
        table = [(16, 26, -90)] if sign > 0 else [(5, 15, -78), (27, 37, self.start)]
        for t, end, c in table:
            width = 0.132 if c in (-78, -90) else 0.098
            goal = point(Vector(), c, width)
            if f < end:
                w = clamp((f - t) / (end - t))
                s = ease((w - 0.075) / 0.85)
                middle = point(
                    Vector(),
                    angle + (c - angle) * s,
                    (0.132 if angle == -78 else 0.098) * (1 - s) + width * s,
                )
                return middle + Vector((0, 0, 0.093 * R(w) ** 1.5)), angle + (c - angle) * s
            prev, angle = goal, c
        g = self.clock(f)
        for i in range(0 if sign > 0 else 1, self.n + 1, 2):
            pos, c = self.track(min(i + 1.5, self.n + 1))
            if i >= self.n - 1:
                pos, c = self.track(self.n + 1)
            goal = point(pos, c)
            if g < i + 1:
                phase = clamp(g - i)
                w = ease((phase - 0.068) / 0.864)
                p = prev.lerp(goal, w) + Vector((0, 0, 0.097 * R(phase) ** 1.45))
                return p, angle + (c - angle) * w
            prev, angle = goal, c
        return prev, angle

    def solve(self, f, pose, bones, rest):
        q, p = pose
        origin, az = self.path(f)
        g = self.clock(f)
        theta = yaw(az)
        mix = ease(g) * ease((self.n + 1 - g))
        if f <= 39:
            x, drop = self.weight(f)
        else:
            x = (-0.03 * math.cos(g * math.pi)) * ease(self.n + 1 - g)
            drop = (0.044 + 0.022 * R(g % 1) ** 2) * ease((self.n + 2.6 - g) / 1.6)
        shift = Vector((x, 0, -drop))
        base = bones["Pelvis"].bone.matrix_local.to_3x3()
        pelvis = rest["Pelvis"] + shift
        p = base.inverted() @ shift
        q["Pelvis"] = q["Pelvis"].slerp(Matrix.Identity(3).to_quaternion(), 1 - 0.42 * mix)
        rot = {"Pelvis": base @ q["Pelvis"].to_matrix() @ base.inverted()}
        for side, sign in zip("LR", (1, -1)):
            target, a = self.target(f, sign)
            ankle = theta.transposed() @ (target - origin)
            direction = yaw((a - az) * 0.52) @ Vector(
                ((0.08 + 0.04 * ease(f / 9) * ease((self.n + 2.6 - g) / 2)) * sign, -1, 0)
            )
            try:
                legs.solve(bones, rest, q, pelvis, rot, side, ankle, yaw(a - az), direction)
            except ValueError as exc:
                raise ValueError((f, side, az, g, ankle[:], pelvis[:])) from exc
        lead = (self.path(min(END, f + 7))[1] - az) * ease(f / 6)
        for n, r in [("Head", 0.56), ("Chest", 0.22), ("Spine", 0.17)]:
            mat = bones[n].bone.matrix_local.to_3x3()
            q[n] = (mat.inverted() @ yaw(lead * r) @ mat).to_quaternion() @ q[n]
        n = "Arm.L"
        mat = bones[n].bone.matrix_local.to_3x3()
        open_arm = Matrix.Rotation(
            math.radians(-8 * ease((f - 8) / 9) * ease((54 - f) / 16)), 3, "Y"
        )
        q[n] = (mat.inverted() @ open_arm @ mat).to_quaternion() @ q[n]
        return q, p


def build():
    assert sha(W.parent / "Kael.glb") == legs.PILOT
    assert (
        sha(W / "Pivot.blend") == "bb3ff7f75b00cff9b5aca81de442b1875a190c71079da3d4c7e65f63e5fd95ab"
    )
    wall = H.parent / "Wall/studio.blend"
    assert sha(wall) == "bad77cbb7964162597ff6368415a8b28f39d56a5b4e729f3b435bc05ece9e3b1"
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
    for path, name in [(wall, "B_Appoggio"), (W / "Pivot.blend", legs.TAKE)]:
        with bpy.data.libraries.load(str(path)) as (_, lib):
            lib.actions = [name]
    k.animation_data.action = bpy.data.actions["B_Appoggio"]
    at(s, 330)
    initial = legs.sample(s, k, bpy.data.actions["B_Appoggio"], 330)
    rest = {b.name: b.head_local.copy() for b in k.data.bones}
    saved = []
    print("start", initial[1], rest["Pelvis"], flush=True)
    for case in CASES:
        route = Pathway(case)
        print(case, route.start, route.path(END), flush=True)
        carrier = bpy.data.actions.new("Mondo_" + case)
        curve(carrier, "location", [route.path(f)[0] for f in TIMES])
        curve(carrier, "rotation_euler", [(0, 0, math.radians(route.path(f)[1])) for f in TIMES])
        saved.append(carrier)
        actions = {"A": [], "B": []}
        for f in TIMES:
            g = route.clock(f)
            walk = legs.sample(s, k, bpy.data.actions[legs.TAKE], float((g * 30) % 60))
            strength = ease((g + 0.28) / 1.6) * ease((route.n + 1.52 - g) / 1.45)
            actions["A"].append(legs.mix(initial, walk, strength))
            actions["B"].append(
                route.solve(f, legs.mix(initial, walk, strength), k.pose.bones, rest)
            )
        for label, samples in actions.items():
            action = bpy.data.actions.new(label + "_" + case)
            saved.append(action)
            for n in k.data.bones.keys():
                if n == "Root":
                    continue
                seq = [q[n] for q, p in samples]
                for prev, r in zip(seq, seq[1:]):
                    r.make_compatible(prev)
                curve(action, 'pose.bones["' + n + '"].rotation_quaternion', seq)
            curve(action, 'pose.bones["Pelvis"].location', [p for q, p in samples])
    for a in saved:
        a.use_fake_user = True
    for o in player:
        o.hide_viewport = False
    for name in FILES:
        src = W / (name + ".glb")
        assert sha(src) == FILES[name]
        bpy.ops.import_scene.gltf(filepath=str(src))
    for n, xyz, angle in [("Parete", (0.1, -0.98, 0), 180), ("Arco", (-3, 1.70, 0), 90)]:
        o = s.objects["SM_A01_" + n]
        o.rotation_mode = "XYZ"
        o.rotation_euler.z = math.radians(angle)
        o.location = xyz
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
    for f, n in [(0, "C4"), (5, "Perno"), (39, "Cammino"), (110, "Arco"), (159, "Attesa")]:
        s.timeline_markers.new(n, frame=f)
    k.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(W / "Arco_R02.blend"), compress=True)
    for o in player:
        if o != k:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    k.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
