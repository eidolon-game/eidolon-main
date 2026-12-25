"""First Descent #244 isolated rehearsal. Units m, 60 frames/s, 120 or 240 samples/s."""

import sys, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix
from scipy.interpolate import CubicSpline, PchipInterpolator

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path[:0] = [str(H), str(H.parent / "UpperBody"), str(W)]
import glb
import motion as upper

m = upper.prior()
NAMES = ("Dodge", "Hit", "Light", "Jump")
STEPS = dict(Dodge=4, Hit=4, Light=2, Jump=2)
END = dict(Dodge=60, Hit=68, Light=27, Jump=96)
OFFSET = dict(Dodge=102, Hit=97, Light=97, Jump=0)
BLADE = "0a13146b06a84069ce42aa4d5371b2740f8ae306d8cd7c79fe63809997804dff"
CRAWLER = "2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f"
RULES = "7300ca82677324fb932e07ea8b2acce4e5ec1049a07804d278f12c8d21f2da69"
STUDY = W / "Armato_R02.blend"


def R(axis, d):
    return Matrix.Rotation(math.radians(d), 3, axis)


# #208 + #247. Mesh origin already 15 mm below centre of grip.
AXIS = R("Z", 7.709) @ R("X", 89.861) @ R("Z", 87.255)
BIND = AXIS.to_4x4()
BIND.translation = Vector((-0.330442, -0.083063, 0.798733))


def socket(r):
    return r.data.bones["Hand.R"].matrix_local.inverted() @ BIND


def frame(s, f):
    s.frame_set(int(f), subframe=f % 1)


def curve(data, smooth=False):
    arr = np.array(data, float)
    if smooth:
        return CubicSpline(arr[:, 0], arr[:, 1:], bc_type="clamped")
    return PchipInterpolator(arr[:, 0], arr[:, 1:])


def ease(t):
    x = min(1.0, max(0.0, t))
    return x * x * (3 - 2 * x)


def pulse(f, start, peak, hold, end):
    return ease((f - start) / (peak - start)) * ease((end - f) / (end - hold))


def ik(u, h, t, start, end, pole):
    chord = end - start
    axis = chord.normalized()
    pole = (pole - axis * pole.dot(axis)).normalized()
    a = ((h - u).length_squared - (t - h).length_squared + chord.length_squared) / (
        2 * chord.length
    )
    b2 = (h - u).length_squared - a * a
    if b2 < 0:
        raise ValueError((chord.length, b2))
    joint = start + axis * a + math.sqrt(b2) * pole
    return (
        (h - u).rotation_difference(joint - start).to_matrix(),
        (t - h).rotation_difference(end - joint).to_matrix(),
    )


# Motion is generated from the same unguarded entry as the response, with both soles loaded.
# f, lateral transfer, fore/aft, compression, yaw, lean, opposing arm, opposing elbow
LOAD = curve(
    [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [4, 0.018, 0.024, 0.032, -11, -1, 8, 7],
        [7, 0.028, 0.022, 0.050, -18, 2, 14, 17],
        [10, 0.004, -0.027, 0.083, 3, 11, 1, 18],
        [13, -0.032, -0.067, 0.111, 22, 18, -22, 27],
        [16, -0.037, -0.075, 0.114, 27, 19, -34, 23],
        [19, -0.023, -0.056, 0.080, 21, 14, -27, 18],
        [23, 0.004, -0.012, 0.025, 4, 4, -6, 9],
        [27, 0, 0, 0, 0, 0, 0, 0],
    ],
    True,
)
# f, wrist target, blade yaw (from forward), elevation, roll
CUT = curve(
    [
        [0, -0.31, -0.13, 0.91, -1, 8, 2],
        [4, -0.426, -0.126, 1.027, -27, 36, -9],
        [7, -0.567, -0.182, 1.224, -51, 48, -23],
        [9, -0.530, -0.335, 1.225, -45, 39, -24],
        [11, -0.382, -0.505, 1.048, -24, 14, -16],
        [13, -0.210, -0.601, 0.872, 4, -4, -1],
        [14.5, -0.106, -0.637, 0.805, 15, -8, 5],
        [16, -0.034, -0.648, 0.785, 25, -10, 11],
        [18, -0.042, -0.588, 0.780, 33, -7, 14],
        [21, -0.205, -0.431, 0.822, 20, 1, 10],
        [24, -0.311, -0.238, 0.877, 5, 8, 5],
        [27, -0.30, -0.128, 0.909, 0, 8, 3],
    ],
    True,
)

ELEVATION = curve(
    [
        [0, 0],
        [11, 0],
        [12, 0.04],
        [13, 0.32],
        [13.5, 1.05],
        [14, 2.7],
        [14.5, 4.67],
        [15, 5.63],
        [16, 5.7],
        [18, 3.8],
        [22, 0],
        [27, 0],
    ]
)


def light(r, f, D, pelvis, rest):
    # Limit blending at the entry/exit only. Root and foot orientations stay unchanged.
    u = pulse(f, 0, 4, 22, 27)
    if not u:
        return pelvis
    dx, y, down, yaw, lean, back, flex = LOAD(f)
    pelvis += Vector((dx, y, -down))
    D["Pelvis"] = R("Z", yaw * 0.30) @ R("X", lean * 0.2) @ D["Pelvis"]
    D["Spine"] = R("Z", yaw * 0.60) @ R("X", lean * 0.65) @ D["Spine"]
    D["Chest"] = R("Z", yaw) @ R("X", lean) @ D["Chest"]
    D["Head"] = R("Z", yaw * 0.12) @ R("X", lean * 0.70) @ D["Head"]
    for side, sign in [("R", -1), ("L", 1)]:
        a, k, c = [n + "." + side for n in ("Thigh", "Shin", "Foot")]
        hip = pelvis + D["Pelvis"] @ (rest[a] - rest["Pelvis"])
        ankle = r.pose.bones[c].head.copy()
        knee = r.pose.bones[k].head.copy()
        # At the two boundaries blend the bend plane into the original one.
        pole = (knee - r.pose.bones[a].head).normalized()
        line = (ankle - r.pose.bones[a].head).normalized()
        pole = (pole - line * pole.dot(line)).normalized()
        D[a], D[k] = ik(
            rest[a], rest[k], rest[c], hip, ankle, pole.lerp(Vector((sign * 0.22, -1, 0)), u)
        )
    D["Arm.L"] = R("Z", yaw * 0.6) @ R("X", -back) @ R("Y", -15 * u) @ D["Arm.L"]
    D["Forearm.L"] = R("Z", yaw * 0.5) @ R("Y", -15 * u) @ R("X", -back - flex) @ D["Forearm.L"]
    D["Hand.L"] = R("Z", yaw * 0.6) @ R("Y", -15 * u) @ R("X", -back - flex) @ D["Hand.L"]
    shoulder = pelvis.copy()
    for par, child in [("Pelvis", "Spine"), ("Spine", "Chest"), ("Chest", "Arm.R")]:
        shoulder += D[par] @ (rest[child] - rest[par])
    x, y, z, az, el, bank = CUT(f)
    el += float(ELEVATION(f)[0]) - 0.0645 * pulse(f, 10, 12, 14, 15)
    wrist = Vector((x, y, z))
    fore = "Forearm.R"
    target = wrist - shoulder
    if target.length > 0.544:
        wrist = shoulder + target.normalized() * 0.544
    a, b = ik(
        rest["Arm.R"], rest[fore], rest["Hand.R"], shoulder, wrist, Vector((-0.64, 0.74, -0.70))
    )
    # In bind, +Z of the weapon points 7.7 degrees toward the centre.
    hand = R("Z", az) @ R("X", -el) @ R("Y", bank) @ R("Z", -7.709)
    for n, M in [("Arm.R", a), (fore, b), ("Hand.R", hand)]:
        D[n] = D[n].to_quaternion().slerp(M.to_quaternion(), u).to_matrix()
    return pelvis


def adapt(name, f, D):
    if name == "Jump":
        a = pulse(f, 5, 20, 44, 71)
        b = pulse(f, 9, 24, 49, 74)
        shoulder = R("X", 36 * a) @ R("Z", -6 * a)
        fore = R("X", 46 * a) @ R("Z", -5 * a)
        hand = R("X", 65 * b) @ R("Z", -8 * b)
    elif name == "Dodge":
        a = pulse(f, -6, 4, 13, 39)
        b = pulse(f, -7, 5, 15, 50)
        shoulder = R("Z", -22 * a)
        fore = R("Z", -33 * a)
        hand = R("Z", -28 * b) @ R("X", 44 * pulse(f, -6, 3, 10, 19)) @ R("Y", -25 * a)
    else:
        return
    for part, turn in [("Arm.R", shoulder), ("Forearm.R", fore), ("Hand.R", hand)]:
        D[part] = turn @ D[part]


def clip(s, r, name, before, src):
    r.animation_data.action = src
    label = ("A_" if before else "B_") + name
    action = bpy.data.actions.new(label)
    action.use_fake_user = True
    axes = {p.name: p.matrix_local.to_3x3() for p in r.data.bones}
    rest = {p.name: p.head_local.copy() for p in r.data.bones}
    rotations = {n: [] for n in axes if n != "Root"}
    locs = []
    steps = STEPS[name]
    for i in range(steps * END[name] + 1):
        f = i / steps
        frame(s, OFFSET[name] + (0.0 if name == "Light" or (name == "Hit" and before) else f))
        pelvis = r.pose.bones["Pelvis"].head.copy()
        D = {p.name: p.matrix.to_3x3() @ axes[p.name].inverted() for p in r.pose.bones}
        if not before:
            if name == "Light":
                pelvis = light(r, f, D, pelvis, rest)
            else:
                adapt(name, f, D)
        locs.append(axes["Pelvis"].inverted() @ (pelvis - rest["Pelvis"]))
        for n in rotations:
            par = r.pose.bones[n].parent.name
            q = (axes[n].inverted() @ D[par].transposed() @ D[n] @ axes[n]).to_quaternion()
            rotations[n].append(q.normalized())
    for n, qs in rotations.items():
        upper.insert(action, n, qs, step=1 / steps)
    keys(action, 'pose.bones["Pelvis"].location', np.array(locs), np.arange(len(locs)) / steps)
    return action


def keys(action, path, values, times):
    for j, col in enumerate(np.array(values).T):
        fc = action.fcurves.new(path, index=j)
        pts = fc.keyframe_points
        pts.add(len(times))
        pts.foreach_set("co", np.c_[times, col].astype("f").ravel())
        for pt in pts:
            pt.interpolation = "LINEAR"
        fc.update()


def load(s, path):
    prev = set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), bone_heuristic="BLENDER")
    added = [o for o in s.objects if o not in prev]
    a = next(o for o in added if o.type == "ARMATURE")
    act = a.animation_data.action or a.animation_data.nla_tracks[0].strips[0].action
    for t in list(a.animation_data.nla_tracks):
        a.animation_data.nla_tracks.remove(t)
    a.animation_data.action = act
    return added, a, act


def save_glb(s, r, name):
    mats = {n: [] for n in r.pose.bones.keys()}
    r.animation_data.action = bpy.data.actions["B_" + name]
    steps = STEPS[name]
    for i in range(steps * END[name] + 1):
        frame(s, i / steps)
        for n in mats:
            mats[n].append(np.array(r.pose.bones[n].matrix))
    glb.emit(
        W / "A_Kael_Jump.glb",
        H / ("A_Kael_" + name + ".glb"),
        {n: np.array(v) for n, v in mats.items()},
        60 * steps,
    )


def place(s, name, side="B", distance=1.40, angle=0.0):
    r = s.objects["Kael"]
    r.animation_data.action = bpy.data.actions[side + "_" + name]
    s.objects["Percorso"].animation_data.action = bpy.data.actions["Path_" + name]
    enemy = s.objects["Bersaglio"]
    theta = math.radians(angle)
    enemy.location = (distance * math.sin(theta), -distance * math.cos(theta), 0)
    enemy.rotation_euler.z = math.pi + theta
    s.objects["CrawlerRig"].animation_data.action = bpy.data.actions[
        "Morso" if name == "Hit" else "Attesa"
    ]
    s.objects["Crawler"].hide_set(name not in ("Hit", "Light"))
    s.objects["Crawler"].hide_render = name not in ("Hit", "Light")
    s.frame_start = 0
    s.frame_end = END[name]
    s.frame_set({"Hit": 8, "Dodge": 12, "Light": 14, "Jump": 39}[name])


def rise(f):
    if f < 15 or f >= 76:
        return 0.0
    t = (f - 15) * 0.773 / 61
    wall = (5 - math.sqrt(25 - 2 * 9.8 * 1.08)) / 9.8
    return 5 * t - 4.9 * t * t if t < wall else max(0, 1.08 - 4.9 * (t - wall) ** 2)


def path(name, f):
    if name == "Dodge":
        d, z, _ = m.track(102 + f)
        return (0, m.D1 - d, z)
    if name == "Jump":
        return (0, 0, rise(f))
    return (0, 0, 0)


def build():
    assert glb.digest(W / "ValdrisRecruitSword.glb") == BLADE
    assert glb.digest(W / "Crawler.glb") == CRAWLER and glb.digest(W / "SceneRules.h") == RULES
    assert (
        glb.digest(W / "Hit.blend")
        == "e7a6abcf3fa35d1219d3d8371b1171619e7f46bdf808d898d99d4cd6293fbb72"
    )
    src = H.parent / "UpperBody/KaelArms.blend"
    assert glb.digest(src) == "200d269df14cc07e642c18e086483f27dcd290518a6d6d13a46eb9ba31d149c4"
    s, r = m.load_pilot(W.parent / "Kael.glb")
    r.name = "Kael"
    player = list(s.objects)
    for t in list(r.animation_data.nla_tracks):
        r.animation_data.nla_tracks.remove(t)
    for o in player:
        o.hide_viewport = o != r
    for p, label in [(src, "Kael_Arms_R02_17"), (W / "Hit.blend", "B_Kael_Recoil")]:
        with bpy.data.libraries.load(str(p)) as (_, lib):
            lib.actions = [label]
    extra, j, jump = load(s, W / "A_Kael_Jump.glb")
    assert all(
        np.max(abs(np.array(j.data.bones[n].matrix_local) - np.array(r.data.bones[n].matrix_local)))
        < 2e-6
        for n in r.data.bones.keys()
    )
    keep = []
    for name in NAMES:
        origin = (
            jump
            if name == "Jump"
            else bpy.data.actions["Kael_Arms_R02_17" if name == "Dodge" else "B_Kael_Recoil"]
        )
        for before in (True, False):
            keep.append(clip(s, r, name, before, origin).name)
        if name != "Jump":
            save_glb(s, r, name)
        print(name, "OK", flush=True)
    for o in extra:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in player:
        o.hide_viewport = False

    def empty(name):
        o = bpy.data.objects.new(name, None)
        s.collection.objects.link(o)
        o.empty_display_size = 0.04
        return o

    transport = empty("Percorso")
    for o in player:
        if not o.parent:
            o.parent = transport
    transport.animation_data_create()
    for name in NAMES:
        a = bpy.data.actions.new("Path_" + name)
        a.use_fake_user = True
        keep.append(a.name)
        times = np.arange(END[name] * 16 + 1) / 16
        keys(a, "location", [path(name, f) for f in times], times)
    # Bone-parent offset in Blender is measured from the tail. The grip excludes UE scale and axis conversions.
    sword = empty("Valdris")
    sword.parent = r
    sword.parent_type = "BONE"
    sword.parent_bone = "Hand.R"
    sword.matrix_basis = Matrix.Translation((0, -r.data.bones["Hand.R"].length, 0)) @ socket(r)
    old = set(s.objects)
    bpy.ops.import_scene.gltf(filepath=str(W / "ValdrisRecruitSword.glb"))
    for o in set(s.objects) - old:
        o.parent = sword
    target = empty("Bersaglio")
    parts, enemy, bite = load(s, W / "Crawler.glb")
    for o in parts:
        if not o.parent:
            o.parent = target
    for name in ["Morso", "Attesa"]:
        a = bite.copy()
        a.name = name
        a.use_fake_user = True
        keep.append(a.name)
        for fc in a.fcurves:
            val = fc.evaluate(0.0)
            for pt in fc.keyframe_points:
                pt.co.x -= 33
                if name == "Attesa":
                    pt.co.y = val
                pt.interpolation = "LINEAR"
            fc.update()
    place(s, "Light")
    for a in list(bpy.data.actions):
        if a.name not in keep:
            bpy.data.actions.remove(a)
    for rig in [enemy, r]:
        rig.hide_set(True)
    upper.frame_model()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for o in player:
        if o != r:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
