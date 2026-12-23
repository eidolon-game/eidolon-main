"""Upper-body pass on #208. All distances in metres except the hand fitting table."""

import hashlib
import importlib.util
import itertools
import math
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "Kael.blend"
DIGEST = "f3c51dffdc98205f18932f67bc2c23d3a7a72a73c2fef62a959e457e21684c47"
A, B, PORTABLE, REST = (
    "A_Continuity_R2",
    "B_Kael_Arms_47",
    "Kael_Arms_R02_17",
    "Kael_Idle_Hands_47",
)
UPPER = ["Chest", "Head"] + [
    p + "." + s for s in "LR" for p in ("Arm", "Forearm", "Hand")
]
# Left-hand centres (mm), mirrored for the right. CMC/MCP/IP/tip on thumb.
LANDMARKS = {
    "Thumb": [[346, -112, 875], [321, -132, 843], [306, -144, 821], [289, -156, 801]],
    "Index": [[357, -129, 808], [349, -136, 762], [341, -140, 735], [334, -143, 716]],
    "Middle": [[365, -105, 805], [364, -104, 755], [357, -103, 724], [352, -103, 698]],
    "Ring": [[372, -81, 806], [376, -78, 761], [370, -74, 731], [365, -69, 706]],
    "Little": [[377, -59, 813], [378, -54, 780], [374, -50, 760], [370, -45, 742]],
}


def digits(s):
    return [f"{d}{i + 1}.{s}" for d in LANDMARKS for i in range(3)]


def skin(points):
    """Return vertex id, side, bone names and weights. Pure geometry, independent of vertex order."""
    for side, sign in zip("LR", (1, -1)):
        ids = np.flatnonzero((points[:, 0] * sign > 0.26) & (points[:, 2] < 0.900))
        v = np.round(points[ids] * [sign * 1000, 1000, 1000], 3)
        p = np.array(list(LANDMARKS.values()), float)
        axes = np.diff(p, axis=1)
        lens = np.linalg.norm(axes, axis=2)
        u = axes / lens[:, :, None]
        dv = v[:, None, None] - p[None, :, :3]
        along = np.sum(dv * u, axis=3)
        residual = dv - u * np.clip(along, 0, lens)[..., None]
        dist2 = np.sum(residual**2, axis=3).min(axis=2)
        # Blend through the web at the base, keep the moving phalanges independent.
        width = np.clip((v[:, 2] - 788) * 0.21, 1.05, 9.0)
        influence = np.exp(
            (dist2.min(1, keepdims=True) - dist2) / (2 * width[:, None] ** 2)
        )
        influence /= influence.sum(1, keepdims=True)

        def smoothstep(x):
            t = np.clip(x, 0, 1)
            return t * t * (3 - 2 * t)

        axis = u.copy()
        axis[:, 1:] = (u[:, 1:] + u[:, :-1]) / 2
        progress = (dv * axis).sum(3)
        bands = np.array(
            [[20, 12, 9], [18, 10, 8], [18, 10, 8], [18, 10, 8], [16, 8, 7]]
        )
        gates = smoothstep(0.5 + 0.5 * progress / bands)
        gates[:, 0, :] *= (
            smoothstep((365 - v[:, 0]) / 30)[:, None]
            * smoothstep((-v[:, 1] - 80) / 35)[:, None]
            * smoothstep((889 - v[:, 2]) / 22)[:, None]
        )
        gates = np.minimum.accumulate(gates, axis=2)
        part = -np.diff(gates, axis=2, append=0) * influence[:, :, None]
        weights = np.column_stack(
            [np.maximum(0, 1 - part.sum((1, 2))), part.reshape(-1, 15)]
        )
        weights[weights < 0.002] = 0
        weights /= weights.sum(1, keepdims=True)
        assert (weights > 0).sum(1).max() <= 4
        mask = weights[:, 0] < 1
        yield ids[mask], side, ["Hand." + side, *digits(side)], weights[mask]


def prior():
    spec = importlib.util.spec_from_file_location(
        "continuity", HERE.parent / "motion.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Upper-arm pitch (+back), abduction, absolute forearm pitch, inward aim,
# palm roll, wrist deviation, wrist flexion, grip. Reach leads elbow recoil.
STRIDE = np.array(
    [
        [0, 44, 13, -30, 3, 7, 7, 1, 0.66],
        [4, 31, 14, -37, 2, 10, 4, 2, 0.58],
        [9, 1, 13, -78, 13, 16, 3, 0, 0.54],
        [14, -23, 10, -119, 23, 8, 6, -3, 0.64],
        [18, -26, 9, -128, 24, 4, 3, -4, 0.71],
        [22, -17, 10, -113, 23, 5, -3, -5, 0.74],
        [27, 9, 13, -74, 12, 12, -7, -3, 0.70],
        [32, 38, 14, -39, 4, 6, -2, 0, 0.69],
        [36, 44, 13, -30, 3, 7, 7, 1, 0.66],
    ]
)
stride = CubicSpline(STRIDE[:, 0], STRIDE[:, 1:], bc_type="periodic")
# Left and right have different tasks after the left sole starts braking.
# The hands follow through after the centre of mass stops and open on landing.
EVENTS = [
    [76, 32, 17, -36, 4, 16, 6, 1, 0.58, -25, 13, -119, 21, 11, 0, -3, 0.63],
    [81, 4, 20, -68, 10, 27, 7, -1, 0.38, -5, 18, -85, 13, 30, -5, -4, 0.36],
    [86, -23, 17, -96, 16, 36, 3, -4, 0.24, 22, 20, -44, 5, 38, -8, -2, 0.22],
    [91, -19, 14, -91, 13, 26, -4, -1, 0.32, 27, 16, -35, 3, 26, 1, 3, 0.30],
    [95, -2, 14, -70, 10, 15, -5, 1, 0.45, 19, 14, -48, 7, 17, 5, 1, 0.43],
    [100, 34, 16, -30, 1, 13, 4, 4, 0.66, 2, 15, -81, 12, 12, 7, -3, 0.62],
    [102, 47, 15, -17, 0, 10, 8, 3, 0.73, -9, 14, -102, 16, 8, 9, -3, 0.72],
    [106, 59, 13, -2, -3, 7, 12, 2, 0.68, -30, 10, -130, 19, 1, 5, -5, 0.80],
    [109, 53, 14, -8, -5, 11, 10, 0, 0.52, -32, 10, -133, 19, 4, -1, -6, 0.76],
    [112, 34, 18, -34, -4, 22, 6, -2, 0.36, -19, 16, -115, 15, 19, -6, -5, 0.57],
    [115, 10, 23, -67, 1, 36, 1, -4, 0.23, 9, 23, -83, 4, 39, -9, -6, 0.29],
    [118, -11, 24, -95, 6, 49, -6, -7, 0.14, 28, 28, -52, -6, 50, -7, -8, 0.14],
    [121, -23, 21, -107, 12, 46, -7, -8, 0.17, 42, 26, -28, -7, 44, 2, -6, 0.12],
    [125, -25, 16, -104, 15, 33, -2, -4, 0.27, 47, 21, -16, -3, 26, 8, -3, 0.20],
    [130, -10, 14, -77, 12, 20, 6, 0, 0.37, 33, 16, -27, 1, 15, 7, 0, 0.31],
    [135, 14, 15, -39, 4, 13, 8, 2, 0.49, 8, 15, -54, 7, 10, 3, 2, 0.43],
    [141, 23, 16, -18, 2, 12, 2, 3, 0.43, -8, 14, -65, 10, 9, -3, 1, 0.47],
    [147, 13, 15, -18, 2, 12, -2, 1, 0.35, -7, 14, -50, 7, 12, -4, 1, 0.39],
    [154, 0, 15, -27, 1, 15, -3, 1, 0.26, 3, 15, -24, 2, 14, 3, 1, 0.28],
    [162, 2, 18, -19, 0, 10, 0, 0, 0.30, 2, 18, -19, 0, 10, 0, 0, 0.30],
    [168, 2, 18, -19, 0, 10, 0, 0, 0.30, 2, 18, -19, 0, 10, 0, 0, 0.30],
]


def splice(rows, first, velocity):
    data = np.array([[72, *first], *rows])
    return CubicSpline(
        data[:, 0], data[:, 1:], bc_type=((1, velocity), (1, np.zeros_like(velocity)))
    )


event = splice(EVENTS, np.r_[stride(0), stride(18)], np.r_[stride(0, 1), stride(18, 1)])


# Shoulder girdle at the existing Chest, gaze independently stabilised.
def girdle(f):
    t = math.pi * (f - 1.6) / 18
    return np.array(
        [10.8 * math.cos(t), 3.7 * math.sin(t + 0.38), 1.1 * math.sin(2 * t - 0.65)]
    )


def rate(f):
    return (girdle(f + 0.001) - girdle(f - 0.001)) / 0.002


settle = splice(
    [
        [76, 8, 3, -2],
        [81, 0, 5, -4],
        [86, -10, 2, -1],
        [91, -11, -3, 2],
        [96, -4, -5, 0],
        [102, 11, -6, 0],
        [107, 18, -4, 0],
        [112, 15, 1, -1],
        [115, 9, 5, -2],
        [119, -1, 8, 2],
        [125, -13, 4, 0],
        [130, -10, -3, -1],
        [136, 1, -5, 0],
        [142, 5, -2, 1],
        [148, 1, 1, 0],
        [155, -2, 1, 0],
        [162, 0, 0, 0],
    ],
    girdle(72),
    rate(72),
)


def channels(f, s):
    if f <= 72:
        return stride((f + (18 if s == "R" else 0)) % 36)
    return event(min(f, 162)).reshape(2, 8)[int(s == "R")]


def add_digits(rig):
    import bpy
    from mathutils import Vector

    scene = bpy.context.scene
    bpy.context.view_layer.objects.active = rig
    rig.hide_set(False)
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = rig.data.edit_bones
    for s, k in zip("LR", (1, -1)):
        for d, points in LANDMARKS.items():
            parent = bones["Hand." + s]
            for j, (a, b) in enumerate(itertools.pairwise(points)):
                child = bones.new(f"{d}{j + 1}.{s}")
                child.parent = parent
                child.head = Vector(np.array(a) * [k, 1, 1] / 1000)
                child.tail = Vector(np.array(b) * [k, 1, 1] / 1000)
                child.use_connect = j > 0
                parent = child
    bpy.ops.object.mode_set(mode="OBJECT")
    obj = scene.objects["Kael | Oliva"]
    verts = np.array([v.co[:] for v in obj.data.vertices])
    for ids, s, names, w in skin(verts):
        groups = [obj.vertex_groups[names[0]]] + [
            obj.vertex_groups.new(name=n) for n in names[1:]
        ]
        assert all(groups[0].weight(int(i)) == 1 for i in ids)
        groups[0].remove(ids.tolist())
        for i, j in zip(*np.where(w > 0)):
            groups[j].add([int(ids[i])], float(w[i, j]), "REPLACE")
    assert len(rig.data.bones) == 47


def hand_pose(f, s, base, rot):
    """MCP leads PIP/DIP. The ulnar side closes further, thumb opposes the palm."""
    k = 1 if s == "L" else -1
    pose = {}
    grip = [channels(f - 0.42 * j, s)[-1] for j in range(7)]
    for idx, d in enumerate(LANDMARKS):
        for j in range(3):
            g = grip[j + max(0, idx - 1)]
            if g > 0.69:
                g = 0.69 + 0.025 * math.tanh((g - 0.69) / 0.025)
            name = f"{d}{j + 1}.{s}"
            if idx == 0:
                delta = rot("X", (7 + g * 12, 4 + g * 10, 2 + g * 12)[j]) @ rot(
                    "Z", -k * (g * 6 if j == 0 else 0)
                )
            else:
                angle = (5 + g * 44, 6 + g * 64, 4 + g * 34)[j] * (0.79 + 0.092 * idx)
                spread = (9, 0, -4, -11)[idx - 1] * (0.42 + 0.45 * g)
                converge = (-12, -1, 8, 24)[idx - 1] * (0.52 + 0.6 * g)
                delta = (
                    rot("Z", k * converge if not j else 0)
                    @ rot("X", spread if not j else 0)
                    @ rot("Y", k * angle)
                )
            pose[name] = (base[name].transposed() @ delta @ base[name]).to_quaternion()
    return pose


def gesture(f, rest, base, orig, ref):
    from mathutils import Vector

    rot = ref.rot
    # Keep the R2 spine and absolute head orientation. Only use the chest to
    # drive the shared shoulder girdle. Arm orientations are in character space.
    _, world = ref.pose(f, rest)
    yaw, tilt, lean = girdle(f % 36) if f <= 72 else settle(min(f, 162))
    lean += ref.period(f % 36)[5] if f <= 72 else ref.body(min(162, f))[5]
    world["Chest"] = rot("Z", yaw) @ rot("X", lean) @ rot("Y", tilt)
    down = Vector((0, 0, -1))
    pose = {}
    for side, k in zip("LR", (1, -1)):
        arm, fore, hand = [n + "." + side for n in ("Arm", "Forearm", "Hand")]
        a, out, el, yaw, roll, dev, bend, _ = channels(f, side)
        # Upper arm follows a conical path. The folded forearm converges towards
        # the sternum as it rises, instead of pointing parallel to the travel line.
        # The fingers curl towards the trousers on the backswing. Carry the elbow
        # outside the folded thigh, with a much smaller lateral drift of the wrist.
        back = ref.ease((el + 85) / 52)
        catch = (
            ref.ease((f - 93) / 7) * (1 - ref.ease((f - 102) / 6)) if side == "L" else 0
        )
        follow = (
            ref.ease((f - 127) / 9) * (1 - ref.ease((f - 144) / 9))
            if side == "L"
            else 0
        )
        out += back * 5 + catch * 4 + follow * 3
        upper = rot("X", a) @ rot("Y", -out * k) @ down
        world[arm] = (rest[fore] - rest[arm]).rotation_difference(upper).to_matrix()
        plane = (
            rot("Y", -k * (6 * back + 3 * catch + 3 * follow))
            @ rot("Z", -k * yaw)
            @ rot("X", el)
        )
        world[fore] = (
            plane
            @ rot("Z", -k * 0.43 * roll)
            @ (rest[hand] - rest[fore]).rotation_difference(down).to_matrix()
        )
        axis = Vector((k * 0.365, -0.105, 0.805)) - rest[hand]
        world[hand] = (
            plane
            @ rot("Z", -k * (roll + 13))
            @ rot("X", dev)
            @ rot("Y", k * bend)
            @ axis.rotation_difference(down).to_matrix()
        )
        pose.update(hand_pose(min(f, 162), side, base, rot))
    parents = {
        "Chest": "Spine",
        "Head": "Chest",
        "Arm": "Chest",
        "Forearm": "Arm",
        "Hand": "Forearm",
    }
    for n in UPPER:
        part, _, side = n.partition(".")
        parent = parents[part] + ("." + side if part in ("Forearm", "Hand") else "")
        q = (
            base[n].inverted() @ world[parent].transposed() @ world[n] @ base[n]
        ).to_quaternion()
        if f >= 147:
            q = q.slerp(orig[n], ref.ease((f - 147) / 15))
        pose[n] = orig[n] if f >= 162 else q
    return pose


def insert(act, n, samples, step=0.25):
    data = np.array(samples, dtype="f")
    data /= np.linalg.norm(data, axis=1, keepdims=True)
    dot = np.sum(data[1:] * data[:-1], axis=1)
    data[1:] *= np.cumprod(np.where(dot < 0, -1, 1))[:, None]
    for i in range(4):
        fc = act.fcurves.new(
            f'pose.bones["{n}"].rotation_quaternion', index=i, action_group=n
        )
        pts = fc.keyframe_points
        pts.add(len(data))
        pts.foreach_set(
            "co",
            np.column_stack([np.arange(len(data)) * step, data[:, i]])
            .astype("f")
            .ravel(),
        )
        for p in pts:
            p.interpolation = "LINEAR"
        fc.update()


def frame_model():
    import bpy
    from mathutils import Vector

    bpy.ops.object.select_all(action="DESELECT")
    for area in bpy.context.screen.areas:
        if area.type != "VIEW_3D":
            continue
        view = area.spaces.active
        view.region_3d.view_distance = 2.95
        view.region_3d.view_location = (0.0, -0.1, 0.88)
        view.region_3d.view_rotation = Vector((2.28, 1.62, -0.24)).to_track_quat(
            "-Z", "Y"
        )
        view.overlay.show_overlays = False
        view.shading.type = "SOLID"
        view.shading.color_type = "TEXTURE"
        view.shading.show_cavity = True
        view.shading.cavity_type = "WORLD"


def build(path, work, quick=False):
    import bpy

    ref = prior()
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == DIGEST
    scene, r = ref.load_pilot(path)
    with bpy.data.libraries.load(str(ORIGINAL)) as (_, data):
        data.actions = [ref.TAKE]
    a = bpy.data.actions[ref.TAKE]
    a.name = A
    a.use_fake_user = True
    r.animation_data.action = a
    add_digits(r)
    rest = {b.name: b.head_local.copy() for b in r.data.bones}
    base = {b.name: b.matrix_local.to_3x3() for b in r.data.bones}
    b = a.copy()
    b.name = PORTABLE
    b.use_fake_user = True
    old = {}
    for fc in list(b.fcurves):
        name = fc.data_path.split('"')[1]
        if name in UPPER:
            old[name, fc.array_index] = np.array(
                [pt.co[1] for pt in fc.keyframe_points]
            )
            b.fcurves.remove(fc)
    from mathutils import Quaternion

    samples = [
        gesture(
            i / 4,
            rest,
            base,
            {n: Quaternion([old[n, j][i] for j in range(4)]) for n in UPPER},
            ref,
        )
        for i in range(4 * ref.END + 1)
    ]
    for n in UPPER:
        insert(b, n, [p[n] for p in samples])
    full = b.copy()
    full.name = B
    full.use_fake_user = True
    idle = bpy.data.actions.new(REST)
    idle.use_fake_user = True
    for n in digits("L") + digits("R"):
        insert(a, n, [(1, 0, 0, 0)] * 2, ref.END)
        insert(full, n, [p[n] for p in samples])
        insert(idle, n, [samples[-1][n]] * 2, ref.END)
    r.animation_data.action = full
    for f, label in ref.MARKS.items():
        scene.timeline_markers.new(label, frame=f)
    scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version = 0
    if not quick:
        frame_model()
        r.hide_set(True)
        bpy.ops.wm.save_as_mainfile(
            filepath=str(work / "KaelArms_R02.blend"), compress=True
        )
        r.hide_set(False)
    for o in list(scene.objects):
        if o != r:
            bpy.data.objects.remove(o, do_unlink=True)
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    for action in list(bpy.data.actions):
        if action.name not in (A, B, PORTABLE, REST):
            bpy.data.actions.remove(action)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "KaelArms.blend"), compress=True)


if __name__ == "__main__":
    path, work, *args = sys.argv[sys.argv.index("--") + 1 :]
    build(Path(path).resolve(), Path(work).resolve(), "--quick" in args)
