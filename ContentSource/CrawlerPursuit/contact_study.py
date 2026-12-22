"""Measured foot contacts under delayed targeting. Offline test only."""

import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import (
    BITE,
    END,
    HERE,
    REACH,
    SPEED,
    TAGS,
    WORK,
    B,
    check,
    linear,
    load,
    pair,
    phase,
    rot,
    smooth,
    track,
)
from verify import breakdown, frame, hits, peak_stance, poses, rest, support, xyz

SRC = "91bf1ed37b5623309907e4aadbdb26f3480c7141ac42071f5723ff85413e0edb"
LABELS = ["A_Lag_Pursuit", "B_Lag_Plant"]
OUT = HERE / "ContactStudy.blend"
DATA = WORK / "study"
DATA.mkdir(exist_ok=True)
LIMIT = 0.0005


def trial(hz, lag):
    F = np.float32
    dt = F(1 / hz)
    duration = F(0.55)
    wind = duration
    cool = F(0)
    bite = None
    p = np.zeros(3)
    ticks = []
    for n in range(hz * 2):
        d = np.array(track(max(0, n - lag) * 60 / hz)) - p
        d[2] = 0
        radius = np.linalg.norm(d)
        if n:
            cool = max(F(0), cool - dt)
            if bite is None:
                wind -= dt
                if wind <= 0:
                    bite = n
                    cool = F(1.25)
            elif radius > REACH:
                p += d * (min(SPEED * float(dt), radius - REACH) / radius)
        if bite is None:
            t = (F(1) - wind / duration) * duration
        elif cool <= 0:
            t = F(0)
        else:
            t = duration if cool >= F(1.8) - duration else F(1.8) - cool
        ticks.append([60 * float(t), np.arctan2(d[0], -d[1]), *p])
        if bite is not None and cool <= 0:
            break
    return np.array(ticks), bite


def rig():
    bpy.ops.wm.open_mainfile(filepath=check(HERE / "Pursuit.blend", SRC), load_ui=False)
    r = bpy.data.objects["CrawlerRig"]
    r.hide_set(False)
    r.animation_data.action = bpy.data.actions[B]
    return bpy.context.scene, r


def orient(b):
    return b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted()


class Hold:
    def __init__(self, windows, method):
        self.windows = windows
        self.method = method
        self.on = False
        self.offset = Vector((0, 0, 0))
        self.turn = 0.0

    def target(self, pt, yaw, z, f):
        # Pad the lock to protect subframes close to touchdown or liftoff.
        if z < (0.0015 if self.method == "stride" else LIMIT):
            if not self.on:
                self.anchor = pt.copy()
                self.bearing = yaw
            self.offset = self.anchor - pt
            self.offset.z = 0
            self.turn = math.remainder(self.bearing - yaw, math.tau)
            self.on = True
            return self.offset, self.turn
        self.on = False
        w = 1 - smooth((z - LIMIT) / 0.025)
        if self.method == "stride":
            span = next(
                (
                    (x[1], y[0])
                    for x, y in zip(self.windows, self.windows[1:])
                    if x[1] - 0.125 <= f < y[0] + 0.125
                ),
                None,
            )
            w = 1 - phase(f, *span) if span else 0
        if w == 0:
            self.offset = Vector((0, 0, 0))
            self.turn = 0.0
        return w * self.offset, w * self.turn


def solve(chain, target, angle, parent, qs):
    up, shin, foot = chain
    hip, knee, ankle = [b.head.copy() for b in chain]
    old = ankle - hip
    new = target - hip
    a, b = (knee - hip).length, (ankle - knee).length
    reserve = a + b - new.length
    if reserve <= 0.0001:
        new *= (a + b - 0.0001) / new.length
        target = hip + new
    axis = new.normalized()
    pole = old.rotation_difference(new) @ (knee - hip)
    pole = (pole - axis * axis.dot(pole)).normalized()
    along = (a * a - b * b + new.length_squared) / (2 * new.length)
    bend = a * a - along * along
    assert bend > 0
    joint = hip + axis * along + math.sqrt(bend) * pole
    for bone, delta in (
        (up, (knee - hip).rotation_difference(joint - hip).to_matrix()),
        (shin, (ankle - knee).rotation_difference(target - joint).to_matrix()),
        (foot, rot(angle)),
    ):
        ref = bone.bone.matrix_local.to_3x3()
        world = delta @ orient(bone)
        qs[bone.name] = (
            (ref.inverted() @ parent.transposed() @ world @ ref)
            .to_quaternion()
            .normalized()
        )
        parent = world
    return reserve


def sample(s, r, ticks, bite, *, cross=True, method="stride"):
    mesh, _, _, toes, sections, hi, ht = breakdown()
    graph = bpy.context.evaluated_depsgraph_get()
    bones = r.pose.bones
    chains = [[bones[n + tag] for n in ("upper", "shin", "foot")] for tag in TAGS]
    windows = json.loads((HERE / "proof/checks.json").read_text())["B"][
        "support_frames_and_xy_drift_mm"
    ]
    states = [Hold(windows[tag], method) for tag in TAGS]
    stream = []
    feet = [[], []]
    body = []
    reserve = []
    changes = []
    overlaps = []
    for i, (f, theta, *p) in enumerate(ticks):
        frame(s, float(f))
        turn = rot(theta)
        pts = xyz(mesh, graph)[toes] @ np.array(turn).T + p
        feet[0].append(pts)
        root = orient(bones["root"])
        body.append(
            turn
            @ (
                bones["root"].matrix
                @ bones["root"].bone.matrix_local.inverted()
                @ Vector((0, 0.03, 0.38))
            )
            + Vector(p)
        )
        qs = {b.name: b.rotation_quaternion.copy() for b in bones}
        a = qs.copy()
        for state, chain, foot, tag in zip(states, chains, pts, TAGS):
            ankle = chain[-1].head.copy()
            height = float(foot[:, 2].min())
            bearing = theta
            if method == "stride":
                x_axis = orient(chain[-1]).col[0]
                bearing += math.atan2(x_axis.y, x_axis.x)
            offset, angle = state.target(
                Vector(p) + turn @ ankle, bearing, height, float(f)
            )
            target = ankle + turn.transposed() @ offset
            if method == "stride" and height >= LIMIT:
                hip, knee = chain[0].head, chain[1].head
                reach = (knee - hip).length + (ankle - knee).length
                current = (ankle - hip).length
                cap = max(current, reach - 0.015)
                v = target - hip
                if v.length > cap:
                    target = hip + v.normalized() * cap
            changes.append((offset.length, i, tag))
            reserve.append((solve(chain, target, angle, root, qs), i, tag))
        stream.append((bones["root"].location.copy(), a, qs))
        for n, q in qs.items():
            bones[n].rotation_quaternion = q
        bpy.context.view_layer.update()
        points = xyz(mesh, graph)
        feet[1].append(points[toes] @ np.array(turn).T + p)
        if cross:
            over = hits(points, sections, hi, ht)
            if over:
                overlaps.append([i, over])
    report = {
        "A": peak_stance(np.array(feet[0]), bite),
        "B": peak_stance(np.array(feet[1]), bite),
        "reach_m": min(reserve),
        "offset_m": max(changes),
        "crossings": overlaps,
    }
    for j, m in enumerate("AB"):
        arr = np.array(feet[j])
        ws, _, _, margin = support(arr, np.array(body), 1)
        report[m]["min_margin_mm"] = min(margin)
        report[m]["min_margin_sample"] = int(np.argmin(margin))
        report[m]["stance_count"] = sum(len(v) for v in ws.values())
        speed = np.linalg.norm(np.diff(arr.mean(2), axis=0), axis=2)
        report[m]["speed_peak_sample_leg_delta"] = [
            int(speed.argmax() // 6),
            TAGS[speed.argmax() % 6],
            float(speed.max()),
        ]
    return report, stream


def dense(ticks, sub):
    return np.array(
        [
            np.interp(
                np.arange((len(ticks) - 1) * sub + 1) / sub, np.arange(len(ticks)), col
            )
            for col in ticks.T
        ]
    ).T


def sweep():
    s, r = rig()
    refs = json.loads((HERE / "proof/checks.json").read_text())["sensitivity_B"][
        "ticks"
    ]
    reports = []
    for ref in refs:
        hz, lag = ref["hz"], ref["target_lag_ticks"]
        ticks, bite = trial(hz, lag)
        row = {"hz": hz, "target_delay_ticks": lag, "bite_tick": bite}
        row["ticks"], _ = sample(s, r, ticks, bite)
        assert abs(row["ticks"]["A"]["peak_mm"] - ref["peak_mm"]) < 0.00001
        if lag:
            for rate, method in [(480, "stride")] + (
                [(240, "height")] if hz == 30 else []
            ):
                # Stop before the reset to time zero. It is not a reverse traversal.
                sub = rate // hz
                curve = dense(ticks[:-1], sub)
                rec, _ = sample(s, r, curve, bite * sub, method=method)
                row[f"{method}_{rate}"] = rec
                print(
                    hz,
                    method,
                    rate,
                    rec["reach_m"],
                    rec["crossings"][:4],
                    rec["B"],
                    flush=True,
                )
        for key in ["ticks", "stride_480"]:
            if key not in row:
                continue
            stat = row[key]
            assert not stat["crossings"] and stat["reach_m"][0] > 0
            assert stat["B"]["peak_mm"] < 0.5 and stat["B"]["min_margin_mm"] > 0
        reports.append(row)
        print("ok", hz, lag, flush=True)
    (DATA / "sweep.json").write_text(json.dumps(reports, indent=2, allow_nan=False))


SUB = 8


def build():
    s, r = rig()
    ticks, bite = trial(60, 1)
    assert len(ticks) == END + 2 and bite == BITE
    curve = dense(ticks[:-1], SUB)
    debug, stream = sample(s, r, curve, bite * SUB, cross=False)
    assert debug["reach_m"][0] > 0
    bones = r.pose.bones
    r.rotation_mode = "QUATERNION"
    for j, label in enumerate(LABELS):
        act = bpy.data.actions.new(label)
        act.use_fake_user = True
        r.animation_data.action = act
        prev = {}
        for i, ((loc, a, b), (_, theta, *p)) in enumerate(zip(stream, curve)):
            f = i / SUB
            for n, q in (a, b)[j].items():
                bone = bones[n]
                if n in prev and q.dot(prev[n]) < 0:
                    q.negate()
                prev[n] = q
                bone.rotation_mode = "QUATERNION"
                bone.rotation_quaternion = q
                bone.keyframe_insert("rotation_quaternion", frame=f, group=n)
            bones["root"].location = loc
            bones["root"].keyframe_insert("location", frame=f, group="root")
            r.location = p
            r.rotation_quaternion = rot(theta).to_quaternion()
            r.keyframe_insert("location", frame=f, group="Studio")
            r.keyframe_insert("rotation_quaternion", frame=f, group="Studio")
        linear(act)
    for a in list(bpy.data.actions):
        if a.name not in LABELS:
            bpy.data.actions.remove(a)
    for f, text in [(19, "Peak lag"), (30, "Front leg bends"), (36, "Second support")]:
        s.timeline_markers.new(text, frame=f)
    s.frame_set(19)
    r.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), compress=True)


def capture_pair(s, r, names):
    skins = []
    worlds = []
    for label in LABELS:
        r.animation_data.action = bpy.data.actions[label]
        assert len(r.animation_data.action.fcurves) == 98
        mats = []
        motion = []
        for i in range(END * 8 + 1):
            frame(s, i / 8)
            mats.append(poses(r, names))
            motion.append(np.array(r.matrix_world))
        skins.append(np.array(mats))
        worlds.append(np.array(motion))
    return np.array(skins), np.array(worlds)


def verify():
    bpy.ops.wm.open_mainfile(filepath=str(OUT), load_ui=False)
    r = bpy.data.objects["CrawlerRig"]
    r.hide_set(False)
    names = [b.name for b in r.data.bones]
    assert len(names) == 22 and set(bpy.data.actions.keys()) == set(LABELS)
    ref = rest(r, names)
    parents = [b.parent.name if b.parent else None for b in r.data.bones]
    m, w = capture_pair(bpy.context.scene, r, names)
    s, r = load()
    assert np.array_equal(ref, rest(r, names))
    assert [b.parent.name if b.parent else None for b in r.data.bones] == parents
    with bpy.data.libraries.load(str(OUT)) as (_, lib):
        lib.actions = LABELS.copy()
    rebuilt, actor_world = capture_pair(s, r, names)
    timings, bite = trial(60, 1)
    assert bite == BITE
    a = dense(timings[:-1], 8)
    match = []
    for i, (f, yaw, *p) in enumerate(a):
        model = np.eye(4)
        model[:3, :3] = rot(yaw)
        model[:3, 3] = p
        match.append(abs(w[0, i] - model).max())
    errors = {
        "reread_local": float(abs(m - rebuilt).max()),
        "reread_world": float(abs(w - actor_world).max()),
        "same_motion": float(abs(w[0] - w[1]).max()),
        "same_torso_head_jaws": float(abs(m[0, :, :4] - m[1, :, :4]).max()),
        "expected_external": float(max(match)),
    }
    print("checks", errors, flush=True)
    assert max(errors.values()) < 1e-5
    info = {
        "version": bpy.app.version_string,
        "source_sha256": SRC,
        "study_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "labels": LABELS,
        "errors": errors,
        "hz": 60,
        "lag": 1,
        "keys_hz": SUB * 60,
        "review_hz": 480,
        "bones": names,
        "parents": parents,
    }
    inv = np.linalg.inv(ref)
    mesh, _, _, toes, sections, hi, ht = breakdown()
    graph = bpy.context.evaluated_depsgraph_get()
    cache = {
        "names": names,
        "actor": w[0, ::8, :3, 3],
        "yaw": np.degrees(a[::8, 1]),
        "track": np.array([track(f) for f in range(END + 1)]),
    }
    front = []
    for j, mode in enumerate("AB"):
        r.animation_data.action = bpy.data.actions[LABELS[j]]
        skin = w[j, :, None] @ m[j] @ inv
        feet = []
        low = []
        cross = []
        ext = []
        for i, world in enumerate(w[j]):
            frame(s, i / 8)
            pts = xyz(mesh, graph) @ world[:3, :3].T + world[:3, 3]
            over = hits(pts, sections, hi, ht)
            if over:
                cross.append([i / 8, over])
            feet.append(pts[toes])
            low.append(pts[:, 2].min())
            ext.append(float((pts @ (-world[:3, 1])).max()))
        front.append(np.array(ext))
        arr = np.array(feet)
        body = (skin[:, 0] @ [0, 0.03, 0.38, 1])[:, :3]
        windows, marks, drift, margins = support(arr, body, 8)
        speed = np.linalg.norm(np.diff(arr.mean(2), axis=0), axis=2) * 480
        cache[mode] = skin[::8].astype("f")
        cache[mode + "feet"] = arr[::8].mean(2)
        cache[mode + "marks"] = marks[::8]
        cache[mode + "drift"] = drift[::8].max(1)
        cache[mode + "peak"] = np.maximum.accumulate(drift.max(1))[::8]
        cache[mode + "count"] = marks[::8, :, 2].sum(1)
        cache[mode + "body"] = body[::8]
        cache[mode + "margin"] = np.array(margins)[::8]
        inf = peak_stance(arr, bite * 8)
        inf.update(
            windows=windows,
            speed_m_s_max=float(speed.max()),
            speed_peak_frame=int(speed.argmax() // 6) / 8,
            speed_peak_leg=TAGS[speed.argmax() % 6],
            crossings=cross,
            margin_min_mm=min(margins),
            floor_min_mm=float(min(low) * 1000),
            replant_mm=float(drift[86 * 8 :].max()),
        )
        print(mode, {k: v for k, v in inf.items() if k != "windows"}, flush=True)
        info[mode] = inf
    assert np.array_equal(cache["Acount"], cache["Bcount"])
    return s, r, info, cache, np.maximum(*front), w[0]


def bodies(s, r, info, cache, front, world):
    with bpy.data.libraries.load(check(HERE / "Pursuit.blend", SRC)) as (_, lib):
        lib.actions = [B]
    r.animation_data.action = lib.actions[0]
    inv = np.linalg.inv(rest(r, info["bones"]))
    clock, _ = trial(60, 1)
    errors = []
    for f in range(END + 1):
        frame(s, clock[f, 0])
        mat = world[f * 8] @ poses(r, info["bones"]) @ inv
        errors.append(abs(mat - cache["A"][f]).max())
    info["errors"]["A_vs_source_at_ticks"] = float(max(errors))
    assert max(errors) < 1e-5
    k = pair(s)
    names = [b.name for b in k.data.bones]
    kinv = np.linalg.inv(rest(k, names))
    assert len(names) == 17
    objects = [o for o in s.objects if o.type == "MESH" and o.find_armature() == k]
    assert len(objects) == 17
    graph = bpy.context.evaluated_depsgraph_get()
    separation = []
    mats = []
    h = np.eye(4)
    h[:3, :3] = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    for i, w in enumerate(world):
        frame(s, i / 8)
        h[:3, 3] = track(i / 8)
        direction = -w[:3, 1]
        axis = h[:3, :3].T @ direction
        edge = min(float((xyz(o, graph) @ axis).min()) for o in objects)
        separation.append(float(edge + h[:3, 3] @ direction - front[i]))
        if i % 8 == 0:
            mats.append(h @ poses(k, names) @ kinv)
        if i % 240 == 0:
            print("Kael", i / 8, flush=True)
    cache["K"] = np.array(mats).astype("f")
    cache["Knames"] = names
    cache["gap"] = np.array(separation)[::8]
    info["separation"] = {
        "min_m": min(separation),
        "min_f": int(np.argmin(separation)) / 8,
        "at_bite_m": separation[BITE * 8],
    }
    assert min(separation) > 0
    print("body", info["separation"], flush=True)


def between_keys():
    bpy.ops.wm.open_mainfile(filepath=str(OUT), load_ui=False)
    s = bpy.context.scene
    r = bpy.data.objects["CrawlerRig"]
    r.hide_set(False)
    mesh, _, _, toes, *_ = breakdown()
    graph = bpy.context.evaluated_depsgraph_get()
    summary = {}
    for mode, label in zip("AB", LABELS):
        r.animation_data.action = bpy.data.actions[label]
        feet = []
        for i in range(16 * END + 1):
            frame(s, i / 16)
            world = np.array(r.matrix_world)
            feet.append(xyz(mesh, graph)[toes] @ world[:3, :3].T + world[:3, 3])
        series = np.array(feet)
        summary[mode] = peak_stance(series, 16 * BITE)
        _, _, drift, _ = support(series, np.zeros((len(series), 3)), 16)
        summary[mode]["peak_by_frame_mm"] = np.maximum.accumulate(drift.max(1))[
            ::16
        ].tolist()
        summary[mode]["active_by_frame_mm"] = drift.max(1)[::16].tolist()
    print("interpolation", summary, flush=True)
    assert summary["B"]["peak_mm"] < 0.5
    return summary


def finish():
    s, r, info, cache, front, w = verify()
    bodies(s, r, info, cache, front, w)
    info["interpolation_960_hz"] = between_keys()
    info["sensitivity"] = json.loads((DATA / "sweep.json").read_text())
    for mode in "AB":
        q = info[mode]
        assert (
            q["floor_min_mm"] > -0.5
            and q["min_supports"] >= 3
            and not q["crossings"]
            and q["margin_min_mm"] > 0
        )
    assert info["B"]["peak_mm"] < 0.5 and info["A"]["peak_mm"] > 60
    (HERE / "proof/lag.json").write_text(
        json.dumps(info, indent=2, allow_nan=False) + "\n"
    )
    np.savez(DATA / "lag.npz", **cache)


if __name__ == "__main__":
    if "--verify" not in sys.argv:
        build()
    sweep()
    finish()
