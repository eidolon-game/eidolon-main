"""Directed pursuit after a second Dodge. Blender 4.3.2, metres and frames at 60 Hz."""

import sys, math
from pathlib import Path
from functools import lru_cache
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion

H = Path(__file__).resolve().parent
W = Path(sys.argv[-1]).resolve()
sys.path.insert(0, str(W))
from prior import build as prior
from prior.build import glb as glb, a, frame as frame, heavy as heavy

STUDY = W / "Curva_R02.blend"
BASE = H.parent / "Breakaway/studio.blend"
START = 144
CASES = dict(
    Destra=(-90, 148, None),
    Sinistra=(90, 155, None),
    Diagonale=(-45, 150, None),
    Pietra=(-90, 148, 187),
)
TAGS = [f"_{s}_{i}" for s in (-1, 1) for i in range(3)]
FIRST = 143.25


def turn(t):
    u = min(12, max(0, t))
    return (0.25 * u * u if u < 2 else u - 1 if u <= 10 else 10 - 0.25 * (12 - u) ** 2) / 10


def player(key, f):
    angle, fire, stop = CASES[key]
    dt = max(0, f - fire)
    theta = math.radians(angle)
    d, h, _ = a.m.track(dt + 102)
    mag = d - a.m.D1
    return np.array(
        [-math.sin(theta) * mag, a.m.D3 - a.m.D1 + math.cos(theta) * mag, h]
    ), math.pi + theta * turn(dt)


@lru_cache(None)
def trajectory(key):
    angle, fire, stop = CASES[key]
    c = np.zeros((340, 3))
    c[:98, 1] = -1.3
    yaw = np.zeros(len(c)) + math.pi
    for i in range(98, len(c)):
        dv = player(key, i)[0] - c[i - 1]
        dv[2] = 0
        dist = np.linalg.norm(dv)
        yaw[i] = math.pi - math.atan2(dv[0], dv[1])
        step = min(0.03, max(0.0, dist - 1.4))
        c[i] = c[i - 1] + dv / dist * step
        if i == stop or step < 1.0e-7:
            last = i if i == stop else i - 1
            c[i:] = c[i]
            yaw[i:] = yaw[i]
            break
    return c, yaw, last, last + 12


END = max(trajectory(k)[3] for k in CASES)


def spin(angle):
    return Matrix.Rotation(float(angle), 3, "Z")


def action(name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    return act


def vec(arr, t):
    return Vector(arr[int(t)]).lerp(Vector(arr[int(t) + 1]), float(t % 1))


def wall(key):
    c, y, last, end = trajectory(key)
    normal = spin(y[last]) @ Vector((0, -1, 0))
    return Vector(c[last]) + normal * 0.5, normal


def motion(act, ts, pos, angles):
    a.keys(act, "location", pos, ts)
    a.keys(
        act, "rotation_euler", np.stack([np.zeros(len(ts)), np.zeros(len(ts)), angles], axis=1), ts
    )


def place(s, key, side="B"):
    r = s.objects["Kael"]
    e = s.objects["CrawlerRig"]
    for o, tag in [
        (r, "Gesto_" + key),
        (r.parent, "Lancio_" + key),
        (e, side + "_" + key),
        (e.parent, "Mira_" + key),
        (s.objects["Ostacolo"], "Blocco_" + key),
    ]:
        o.animation_data.action = bpy.data.actions[tag]
    s.frame_start, s.frame_end = START, trajectory(key)[3]
    s.frame_set(CASES[key][1] + 9)


def depart(D, rest, pelvis, origin, t, turn):
    if not 0 < t < 3:
        return
    carriage, yaw = turn
    T = Matrix.Rotation(-yaw, 3, "Z")
    lag = (1 - a.ease((t - 0.125) / 2.875)) * min(1, 0.125 / t)
    for tag in "LR":
        thigh, shin, foot = [n + "." + tag for n in ("Thigh", "Shin", "Foot")]
        hip = pelvis + D["Pelvis"] @ (rest[thigh] - rest["Pelvis"])
        up = D[thigh] @ (rest[shin] - rest[thigh])
        lo = D[shin] @ (rest[foot] - rest[shin])
        tip = hip + up + lo
        fix = T @ (origin[tag] - carriage)
        fix.z = tip.z
        chord = tip.lerp(fix, lag) - hip
        axis = chord.normalized()
        pole = (up - axis * axis.dot(up)).normalized()
        along = (up.length_squared - lo.length_squared + chord.length_squared) / (2 * chord.length)
        assert along < up.length, (tag, t, along, up.length)
        knee = axis * along + pole * math.sqrt(up.length_squared - along**2)
        D[thigh] = up.rotation_difference(knee).to_matrix() @ D[thigh]
        D[shin] = lo.rotation_difference(chord - knee).to_matrix() @ D[shin]
        D[foot] = Matrix.Rotation(-yaw * lag, 3, "Z") @ D[foot]


def hero(s, r, grip):
    # The second Q starts from the final weight-bearing pose of the earlier rear dodge.
    rest = {p.name: p.head_local.copy() for p in r.data.bones}
    axes = {p.name: p.matrix_local.to_3x3() for p in r.data.bones}
    names = [n for n in axes if n not in grip and n != "Root"]

    def pose():
        return {
            p.name: p.matrix.to_3x3() @ axes[p.name].inverted() for p in r.pose.bones
        }, r.pose.bones["Pelvis"].head.copy()

    r.animation_data.action = bpy.data.actions["B_Mancato"]
    frame(s, 146)
    old, _ = pose()
    origin = {tag: r.pose.bones["Foot." + tag].head.copy() for tag in "LR"}
    r.animation_data.action = bpy.data.actions["B_DaFermo"]
    end = max(trajectory(k)[3] for k in CASES)
    for key, (_, fire, _) in CASES.items():
        ts = np.array(
            sorted(
                set(np.arange(START * 8, end * 8 + 1) / 8)
                | {fire + i / 16 for i in range(1, 48)}
                | {fire + a.m.LAND - 102}
            )
        )
        launch = action("Lancio_" + key)
        pos, angles = zip(*(player(key, t) for t in ts))
        motion(launch, ts, pos, angles)
        # Preserve the endpoint before the delayed launches.
        local = action("Gesto_" + key)
        rotations = {n: [] for n in names}
        locs = []
        for i in ts:
            t = max(0, i - fire)
            frame(s, min(162, 102 + t))
            D, pelvis = pose()
            a.adapt("Dodge", t, D)
            if t < 9:
                for n in names:
                    delay = {
                        "Spine": 0.25,
                        "Chest": 0.5,
                        "Arm": 0.75,
                        "Forearm": 1.25,
                        "Hand": 1.65,
                        "Head": 1.1,
                    }.get(n.split(".")[0], 0)
                    if n.startswith(("Arm", "Forearm", "Hand", "Chest", "Spine", "Head")):
                        D[n] = (
                            old[n]
                            .to_quaternion()
                            .slerp(D[n].to_quaternion(), a.ease((t - delay) / (9 - delay)))
                            .to_matrix()
                        )
            pos_t, yaw = player(key, i)
            rel = Vector((-pos_t[0], a.m.D3 - a.m.D1 - pos_t[1], pos_t[2]))
            depart(D, rest, pelvis, origin, t, (rel, yaw - math.pi))
            locs.append(axes["Pelvis"].inverted() @ (pelvis - rest["Pelvis"]))
            for n in names:
                par = r.pose.bones[n].parent.name
                q = (
                    (axes[n].inverted() @ D[par].transposed() @ D[n] @ axes[n])
                    .to_quaternion()
                    .normalized()
                )
                if rotations[n] and q.dot(rotations[n][-1]) < 0:
                    q.negate()
                rotations[n].append(q)
        for n, qs in rotations.items():
            a.keys(local, f'pose.bones["{n}"].rotation_quaternion', qs, ts)
        a.keys(local, 'pose.bones["Pelvis"].location', locs, ts)
        for n, q in grip.items():
            a.keys(local, f'pose.bones["{n}"].rotation_quaternion', [q, q], [START, end])


def creature(s, rig, key, side):
    rig.animation_data.action = bpy.data.actions["Morso_B_Mancato"]
    frame(s, FIRST)
    bones = rig.pose.bones
    rot = {x.name: x.matrix.to_3x3() @ x.bone.matrix_local.to_3x3().inverted() for x in bones}
    old = {x.name: x.head.copy() for x in bones}
    initial = {x.name: x.rotation_quaternion.normalized() for x in bones}
    axes = {x.name: x.bone.matrix_local.to_3x3() for x in bones}
    rest = {x.name: x.bone.head_local.copy() for x in bones}
    c, y, last, end = trajectory(key)
    _, fire, stop = CASES[key]
    # Reference: rotate the entire straight stride by the current heading.
    # Alternative: keep each support in world space while the heading changes.
    head = y.copy()
    if side == "A":
        distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        c = np.zeros_like(c)
        c[:, 1] = distance - 1.3
        head[:] = math.pi
    raw = c.copy()
    pp = c.copy()
    yy = head.copy()
    for i in range(fire + 1, last + 1):
        radius = min(4, i - fire, last - i)
        pp[i] = np.mean(c[i - radius : i + radius + 1], axis=0)
        yy[i] = np.mean(head[i - radius : i + radius + 1])
    ts = np.arange(FIRST * 4, end * 4 + 1) / 4
    if side == "B":
        # The static block is assumed known. Let the body settle at a safe offset.
        if stop:
            point, normal = wall(key)
            for i in range(stop - 9, end + 3):
                pp[i] -= np.array(normal) * 0.0894 * a.ease((i - stop + 9) / 9)
        motion(
            action("Mira_" + key),
            ts,
            [vec(raw, t) for t in ts],
            np.interp(ts, np.arange(len(y)), y),
        )

    # Lead feet along both position and orientation, grouping short steps in the turn.
    def path(t):
        theta = float(np.interp(t, np.arange(len(head)), yy))
        return vec(pp, t), theta

    pivot, opening = path(FIRST)
    start = {n: pivot + spin(opening) @ old["foot" + n] for n in TAGS}
    edges = [FIRST]
    finish = last + 2.25
    while edges[-1] < finish - 7:
        f = edges[-1]
        edges.append(f + (4.25 if fire - 6 < f < fire + 18 else 5.0))
    left = edges.pop()
    edges.extend(np.linspace(left, finish, 3 if finish - left > 5.75 else 2).tolist())
    print(key, side, last, round(math.degrees(y[last]) - 180, 3), edges, flush=True)
    events = {}
    for n in TAGS:
        events[n] = []
        for i in range(1 - TAGS.index(n) % 2, len(edges) - 1, 2):
            lo, hi = edges[i : i + 2]
            t = last if i >= len(edges) - 3 else min(last, 0.5 * (hi + edges[i + 2]))
            at, yaw = path(t)
            shift = 0.062 * (int(n[-1]) - 1) if t != last else 0.0
            goal = at + spin(yaw) @ (rest["foot" + n] + Vector((0, shift, 0)))
            events[n].append((lo, hi, goal, yaw))

    def target(n, f):
        at = start[n].copy()
        yaw = opening
        for lo, hi, p, h in events[n]:
            if f <= lo:
                break
            if f >= hi:
                at = p.copy()
                yaw = h
                continue
            u = a.ease((f - lo - 0.39) / (hi - lo - 0.78))
            at = at.lerp(p, u)
            yaw = yaw * (1 - u) + h * u
            at.z += min(0.052, 0.0076 * (hi - lo)) * math.sin(math.pi * (f - lo) / (hi - lo)) ** 2
            break
        return at, yaw

    act = action(side + "_" + key)
    locs = []
    turns = {p.name: [] for p in bones}
    for t in ts:
        age = t - FIRST
        u = a.ease(age / 10)
        ramp = a.pulse(t, FIRST, FIRST + 8, last - 10, last)
        at, yaw = path(t)
        tr = vec(raw, t)
        carriage = float(np.interp(t, np.arange(len(head)), head))
        R = spin(carriage)
        phase = math.pi * np.interp(t, edges, np.arange(len(edges)))
        off = Vector((0.008 * math.sin(phase), 0.0, 0.006 * math.cos(2 * phase))) * ramp
        newroot = R.transposed() @ (at - tr) + old["root"] * (1 - u) + off
        locs.append(axes["root"].inverted() @ newroot)
        torso = (
            spin(yaw - carriage)
            @ Matrix.Rotation(0.018 * math.sin(phase) * ramp, 3, "Y")
            @ rot["root"].to_quaternion().slerp(Quaternion(), u).to_matrix()
        )
        pose = {"root": (axes["root"].inverted() @ torso @ axes["root"]).to_quaternion()}
        for name in ["head", "jaw_1", "jaw_-1"]:
            pose[name] = initial[name].slerp(Quaternion(), u)
        for n in TAGS:
            top, low, tip = [p + n for p in ("upper", "shin", "foot")]
            hip = newroot + torso @ rest[top]
            goal, h = target(n, t)
            dst = R.transposed() @ (goal - tr)
            chord = dst - hip
            axis = chord.normalized()
            prior_axis = old[tip] - old[top]
            startp = prior_axis.rotation_difference(chord) @ (old[low] - old[top])
            pole = (rest[tip] - rest[top]).rotation_difference(chord) @ (rest[low] - rest[top])
            if n.endswith("_0"):
                pole = (
                    Matrix.Rotation(
                        (1 if n.startswith("_-") else -1) * math.radians(13) * ramp, 3, axis
                    )
                    @ pole
                )
            pole = startp.lerp(pole, u)
            pole = (pole - axis * pole.dot(axis)).normalized()
            leg = rest[low] - rest[top]
            shin = rest[tip] - rest[low]
            along = (leg.length_squared - shin.length_squared + chord.length_squared) / (
                2 * chord.length
            )
            bend = leg.length_squared - along**2
            assert bend > 0, (key, t, n, bend, chord[:], hip[:])
            mid = hip + axis * along + math.sqrt(bend) * pole
            parent = torso
            for name, before, after in [
                (top, leg, mid - hip),
                (low, shin, dst - mid),
                (tip, None, None),
            ]:
                if before is None:
                    world = spin(h - carriage)
                else:
                    origin = rot[name].to_quaternion().slerp(Quaternion(), u).to_matrix()
                    world = (origin @ before).rotation_difference(after).to_matrix() @ origin
                ref = axes[name]
                pose[name] = (ref.inverted() @ parent.transposed() @ world @ ref).to_quaternion()
                parent = world
        for n, q in pose.items():
            if turns[n] and turns[n][-1].dot(q) < 0:
                q.negate()
            turns[n].append(q)
    for n, qs in turns.items():
        a.keys(act, f'pose.bones["{n}"].rotation_quaternion', qs, ts)
    a.keys(act, 'pose.bones["root"].location', locs, ts)


def build():
    s, r, enemy, player_objects, target, grip = prior.setup()
    assert glb.digest(BASE) == "fec926e6583b9f095269be0893b5ec4fba595244b3ad778380e4f1b758a3f2a8"
    assert (
        glb.digest(W / "Direction.blend")
        == "3df92cf2f8bf676c922b92afeb5800c1e60e573e37f2113a4577e402930b848f"
    )
    with bpy.data.libraries.load(str(BASE)) as (_, lib):
        lib.actions = ["Morso_B_Mancato", "B_Mancato"]
    with bpy.data.libraries.load(str(W / "Direction.blend")) as (_, lib):
        lib.actions = ["B_DaFermo"]
    launch = bpy.data.objects.new("Q", None)
    s.collection.objects.link(launch)
    launch.empty_display_size = 0.05
    launch.animation_data_create()
    for ob in player_objects:
        if not ob.parent:
            ob.parent = launch
    bpy.ops.mesh.primitive_cube_add(size=2)
    barrier = bpy.context.object
    barrier.name = "Ostacolo"
    barrier.scale = (0.34, 0.09, 0.38)
    barrier.animation_data_create()
    for key in CASES:
        for side in "AB":
            creature(s, enemy, key, side)
        pt, n = wall(key)
        pos = pt + n * 0.09 + Vector((0, 0, 0.38 if key == "Pietra" else -5))
        motion(action("Blocco_" + key), [START], [pos], [trajectory(key)[1][-1]])
    hero(s, r, grip)
    for o in s.objects:
        o.hide_viewport = False
    place(s, "Destra")
    for act in list(bpy.data.actions):
        if act.name.split("_")[-1] not in CASES:
            bpy.data.actions.remove(act)
    for rig in [enemy, r]:
        rig.hide_set(True)
    for k, (_, f, _) in CASES.items():
        s.timeline_markers.new("Q " + k, frame=f)
        s.timeline_markers.new("Stop " + k, frame=trajectory(k)[2])
    a.upper.frame_model()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(STUDY), compress=True)
    for o in player_objects:
        if o != r:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    r.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=str(H / "studio.blend"), compress=True)


if __name__ == "__main__":
    build()
