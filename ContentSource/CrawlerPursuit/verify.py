"""World space contacts for two separately bound models."""

import hashlib
import itertools
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))

from motion import (
    BASE,
    BITE,
    END,
    HERE,
    MARKS,
    PATH,
    REACH,
    SPEED,
    TAGS,
    WORK,
    A,
    B,
    actor,
    check,
    load,
    pair,
    rot,
    track,
    turn,
    yaw,
)


def xyz(obj, graph):
    verts = obj.evaluated_get(graph).data.vertices
    x = np.empty(len(verts) * 3, dtype="f")
    verts.foreach_get("co", x)
    return x.reshape(-1, 3).astype(float)


def faces(obj):
    return np.array([p.vertices[:] for p in obj.data.polygons])


def bvh(x, t):
    return BVHTree.FromPolygons(x.tolist(), t.tolist(), all_triangles=True)


def poses(rig, names):
    return np.array([rig.pose.bones[n].matrix for n in names])


def frame(scene, f):
    scene.frame_set(int(f), subframe=f % 1)


def breakdown():
    mesh = bpy.data.objects["Crawler"]
    fs = faces(mesh)
    matid = np.array([p.material_index for p in mesh.data.polygons])
    teeth = np.unique(fs[matid == 6])
    assert mesh.data.materials[6].name == "Worn tooth enamel"
    labels = np.array(
        [
            mesh.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name
            for v in mesh.data.vertices
        ]
    )
    ref = np.array([v.co[:] for v in mesh.data.vertices])
    toes = [
        np.flatnonzero((labels == "foot" + tag) & (ref[:, 2] < 1e-4)) for tag in TAGS
    ]
    assert set(map(len, toes)) == {24}
    sections = []
    for tag in TAGS:
        indices = np.flatnonzero(
            np.isin(labels, ["upper" + tag, "shin" + tag, "foot" + tag])
        )
        sub = fs[np.isin(fs, indices).all(1)]
        sections.append((indices, np.searchsorted(indices, sub)))
    head_idx = np.flatnonzero(np.isin(labels, ["head", "jaw_1", "jaw_-1"]))
    triangles = fs[np.isin(fs, head_idx).all(1)]
    head_tri = np.searchsorted(head_idx, triangles)
    return mesh, fs, teeth, toes, sections, head_idx, head_tri


def hits(p, sections, head_idx, head_tri):
    head = bvh(p[head_idx], head_tri)
    legs = [bvh(p[idx], t) for idx, t in sections]
    found = []
    for j, k in itertools.combinations(range(6), 2):
        if legs[j].overlap(legs[k]):
            found.append([TAGS[j], TAGS[k]])
    for j, leg in enumerate(legs):
        if leg.overlap(head):
            found.append([TAGS[j], "head"])
    return found


def support(feet, thorax, res=4):
    low = feet[:, :, :, 2].min(2) < 0.0005
    windows = {}
    marks = np.zeros((len(feet), 6, 3))
    step_drift = np.zeros((len(feet), 6))
    for j, tag in enumerate(TAGS):
        windows[tag] = []
        for a, b in np.flatnonzero(np.diff(np.r_[False, low[:, j], False])).reshape(
            -1, 2
        ):
            block = feet[a:b, j]
            series = 1000 * np.linalg.norm(
                block[:, :, :2] - block[0, :, :2], axis=2
            ).max(1)
            step_drift[a:b, j] = series
            windows[tag].append([a / res, (b - 1) / res, round(float(series.max()), 5)])
            marks[a:b, j, :2] = block[0, :, :2].mean(0)
            marks[a:b, j, 2] = 1
    centers = feet.mean(2)
    margins = []
    for i, stance in enumerate(low):
        eq = ConvexHull(centers[i, stance, :2]).equations
        margins.append(float(-1000 * (eq @ np.r_[thorax[i, :2], 1]).max()))
    return windows, marks, step_drift, margins


def world(f):
    r = np.eye(4)
    r[:3, :3] = rot(yaw(f))
    r[:3, 3] = actor(f)
    k = np.eye(4)
    k[:3, :3] = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    k[:3, 3] = track(f)
    return r, k


def capture(s, r, names, action, offset=0):
    r.animation_data.action = bpy.data.actions[action]
    data = []
    for i in range(8 * END + 1):
        frame(s, offset + i / 8)
        data.append(poses(r, names))
    return np.array(data)


def rest(r, names):
    return np.array([r.data.bones[n].matrix_local for n in names])


def pursuit_test():
    # Equivalent fixed-step geometric integration from the preview, not a simulation of collision sweeps.
    target = np.array([track(f)[:2] for f in range(END + 1)])
    xy = np.array(PATH)[:, :2]
    distance = np.linalg.norm(target - xy, axis=1)
    step = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    before = np.linalg.norm(target[1:] - xy[:-1], axis=1)
    limit = np.clip(before - REACH, 0, SPEED / 60)
    limit[:BITE] = 0
    assert abs(step - limit).max() < 1e-9
    assert np.flatnonzero(step > 1e-8).tolist() == list(range(33, 81))
    assert distance[BITE] > REACH and min(distance[34:81]) > REACH
    assert np.max(np.abs(distance[81:] - REACH)) < 1e-8
    return {
        "hz": 60,
        "assumptions": "Player updated first, unblocked plane. 60 Hz stock reach. Linear interpolation of actor position between ticks.",
        "external_speed_m_s": SPEED,
        "reach_m": REACH,
        "first_move": 34,
        "last_move": 81,
        "travel_m": float(step.sum()),
        "last_step_m": step[80],
        "actor_xyz_m": PATH,
        "radius_m": distance.tolist(),
    }


def extract():
    path = HERE / "Pursuit.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    r = bpy.data.objects["CrawlerRig"]
    r.hide_set(False)
    s = bpy.context.scene
    assert set(bpy.data.actions.keys()) == {A, B}
    names = [b.name for b in r.data.bones]
    assert len(names) == 22
    ref = rest(r, names)
    raw = {}
    qerr = {}
    hierarchy = [b.parent.name if b.parent else None for b in r.data.bones]
    assert names[:4] == ["root", "head", "jaw_-1", "jaw_1"]
    for m, label in zip("AB", [A, B]):
        action = bpy.data.actions[label]
        assert len(action.fcurves) == 91 and all(
            len(c.keyframe_points) == 433
            and "scale" not in c.data_path
            and c.data_path not in ("rotation_euler", "location")
            for c in action.fcurves
        )
        quats = np.array(
            [
                [
                    [p.co.y for p in fc.keyframe_points]
                    for fc in action.fcurves
                    if fc.data_path == b.path_from_id("rotation_quaternion")
                ]
                for b in r.pose.bones
            ]
        ).transpose(0, 2, 1)
        qerr[m] = float(abs(np.linalg.norm(quats, axis=2) - 1).max())
        assert qerr[m] < 1e-5 and (quats[:, :-1] * quats[:, 1:]).sum(2).min() > 0
        raw[m] = capture(s, r, names, label)
    s, r = load()
    assert np.array_equal(rest(r, names), ref)
    assert [b.parent.name if b.parent else None for b in r.data.bones] == hierarchy
    with bpy.data.libraries.load(check(WORK / "Turn.blend", BASE)) as (_, lib):
        lib.actions = [turn.B]
    src = capture(s, r, names, turn.B)
    with bpy.data.libraries.load(str(path)) as (_, lib):
        lib.actions = [A, B]
    err = {
        "A_vs_238": float(abs(raw["A"] - src).max()),
        "through_bite": float(
            abs(raw["A"][: 8 * BITE + 1] - raw["B"][: 8 * BITE + 1]).max()
        ),
        "head_and_jaw_axes": float(
            abs(raw["A"][:, :4, :3, :3] - raw["B"][:, :4, :3, :3]).max()
        ),
        "from_96": float(abs(raw["A"][8 * 96 :] - raw["B"][8 * 96 :]).max()),
    }
    print(err, flush=True)
    print("normalized", qerr, flush=True)
    assert max(err.values()) < 1e-5
    info = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bones": names,
        "errors": err,
        "norm_error": qerr,
        "pursuit": pursuit_test(),
        "parents": hierarchy,
        "reload_hz": 480,
        "frames": 109,
        "enamel_and_ground_hz": 480,
        "bvh_hz": 480,
        "contact_threshold_mm": 0.5,
    }
    cache = {
        "names": names,
        "yaw": np.array([np.degrees(yaw(f)) for f in range(END + 1)]),
        "actor": np.array(PATH),
        "track": np.array([track(f) for f in range(END + 1)]),
    }
    return s, r, raw, ref, info, cache


def limbs(s, r, raw, ref, info, cache):
    names = info["bones"]
    mesh, _fs, teeth, toes, sections, hi, ht = breakdown()
    graph = bpy.context.evaluated_depsgraph_get()
    inv = np.linalg.inv(ref)
    front = []
    for m, label in zip("AB", (A, B)):
        r.animation_data.action = bpy.data.actions[label]
        skin = []
        feet = []
        cross = []
        floor = []
        extent = []
        point = []
        for i in range(END * 8 + 1):
            f = i / 8
            frame(s, f)
            w, _k = world(f)
            mat = poses(r, names)
            p = xyz(mesh, graph) @ w[:3, :3].T + w[:3, 3]
            overlaps = hits(p, sections, hi, ht)
            if overlaps:
                cross.append([f, overlaps])
            skin.append(w @ mat @ inv)
            feet.append(p[toes])
            floor.append(float(p[:, 2].min()))
            direction = -w[:3, 1]
            extent.append(float((p @ direction).max()))
            point.append(float((p[teeth] @ direction).max()))
        feet = np.array(feet)
        skin = np.array(skin)
        front.append(np.array(extent))
        body = (skin[:, 0] @ [0, 0.03, 0.38, 1])[:, :3]
        windows, marks, drift, margins = support(feet, body, 8)
        origin = np.array([world(i / 8)[0] for i in range(END * 8 + 1)])
        error = float(abs(skin - origin[:, None] @ raw[m] @ inv).max())
        speed = np.linalg.norm(np.diff(feet.mean(2), axis=0), axis=2) * 480
        planted = marks[:, :, 2].sum(1)
        cache[m] = skin[::8].astype("f")
        cache[m + "feet"] = feet[::8].mean(2)
        cache[m + "marks"] = marks[::8]
        cache[m + "drift"] = drift[::8].max(1)
        cache[m + "body"] = body[::8]
        cache[m + "peak"] = np.maximum.accumulate(drift.max(1))[::8]
        cache[m + "count"] = planted[::8]
        cache[m + "margin"] = np.array(margins)[::8]
        cache[m + "speed"] = np.r_[0, speed.max(1).reshape(-1, 8).max(1)]
        cache[m + "max_speed"] = np.maximum.accumulate(cache[m + "speed"])
        fastest_i, fastest_j = np.unravel_index(speed.argmax(), speed.shape)
        chasing = slice(8 * BITE, 8 * 96 + 1)
        info[m] = {
            "max_reloaded_skin_error": error,
            "support_frames_and_xy_drift_mm": windows,
            "drift_max_mm": float(drift.max()),
            "peak_by_frame_mm": {
                str(f): round(float(drift[: f * 8 + 1].max()), 5) for f in MARKS
            },
            "worst_leg": TAGS[int(np.unravel_index(drift.argmax(), drift.shape)[1])],
            "worst_frame": int(np.unravel_index(drift.argmax(), drift.shape)[0]) / 8,
            "worst_by_leg_mm": drift.max(0).round(5).tolist(),
            "toe_max_speed_m_s": speed.max(0).round(4).tolist(),
            "speed_peak_leg_start_f": [TAGS[fastest_j], int(fastest_i) / 8],
            "pursuit_margin_mm": round(min(margins[chasing]), 4),
            "pursuit_margin_f": BITE + int(np.argmin(margins[chasing])) / 8,
            "pursuit_drift_mm": float(drift[chasing].max()),
            "after_stop_mm": float(drift[8 * 81 :].max()),
            "steps": [
                {
                    "foot": TAGS[j],
                    "frames": [a, b],
                    "travel_xyz_m": float(
                        np.linalg.norm(
                            np.diff(
                                feet[int(8 * a) : int(8 * b) + 1, j].mean(axis=1),
                                axis=0,
                            ),
                            axis=1,
                        ).sum()
                    ),
                    "chord_xy_m": float(
                        np.linalg.norm(
                            feet[int(8 * b), j, :, :2].mean(axis=0)
                            - feet[int(8 * a), j, :, :2].mean(axis=0)
                        )
                    ),
                    "max_m_s": float(speed[int(8 * a) : int(8 * b), j].max()),
                }
                for j, a, b in [
                    (0, 36.5, 43.5),
                    (1, 43.5, 54),
                    (0, 54, 62),
                    (1, 62, 70),
                    (0, 70, 78),
                    (1, 78, 86),
                ]
            ],
            "thorax_min_margin_mm": round(min(margins), 4),
            "margin_frame": int(np.argmin(margins)) / 8,
            "fewest_feet": int(planted.min()),
            "min_surface_z_mm": min(floor) * 1000,
            "crossings": cross,
            "thorax_xyz_m": {str(f): body[8 * f].round(6).tolist() for f in MARKS},
            "enamel_axial_reach_at_bite_m": point[BITE * 8],
        }
        print(
            m,
            "max drift, margin, contacts, floor, err",
            drift.max(),
            min(margins),
            planted.min(),
            min(floor),
            error,
            "cross",
            cross[:4],
            flush=True,
        )
    return np.maximum(*front)


def body_test(s, r, info, cache, front):
    k = pair(s)
    kn = [b.name for b in k.data.bones]
    kinv = np.linalg.inv(rest(k, kn))
    current = k.animation_data.action
    with bpy.data.libraries.load(check(WORK / "Kael.blend", turn.DODGE)) as (_, lib):
        lib.actions = [turn.runner.TAKE]
    original = capture(s, k, kn, turn.runner.TAKE, turn.START)
    shifted = capture(s, k, kn, current.name)
    info["kael_shift_error_480_hz"] = float(abs(original - shifted).max())
    assert info["kael_shift_error_480_hz"] < 1e-5
    graph = bpy.context.evaluated_depsgraph_get()
    objs = [o for o in s.objects if o.type == "MESH" and o.find_armature() == k]
    assert len(objs) == 17
    sole = bpy.data.objects["Kael | Guardolo"]
    q = np.array([v.co[:] for v in sole.data.vertices])
    ids = [
        np.flatnonzero((q[:, 0] * sign > 0) & (abs(q[:, 2]) < 1e-5)) for sign in (1, -1)
    ]
    assert [len(i) for i in ids] == [97, 97]
    reach = []
    mats = []
    feet = []
    for i in range(END * 8 + 1):
        f = i / 8
        frame(s, f)
        w, h = world(f)
        direction = -w[:3, 1]
        axis = h[:3, :3].T @ direction
        lo = min(float((xyz(o, graph) @ axis).min()) for o in objs)
        reach.append(float(lo + h[:3, 3] @ direction))
        if i % 2 == 0:
            mats.append(h @ poses(k, kn) @ kinv)
        feet.append(xyz(sole, graph)[ids] @ h[:3, :3].T + h[:3, 3])
        if i % 240 == 0:
            print("Kael", f, flush=True)
    gap = np.array(reach) - front
    arr = np.array(feet)
    contacts = {}
    drifts = {}
    for j, tag in enumerate("LR"):
        mask = arr[:, j, :, 2].min(1) < 0.002
        contacts[tag] = [
            [a / 8, (b - 1) / 8]
            for a, b in np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(
                -1, 2
            )
        ]
        # As in #208, anchor each vertex when it enters the 2 mm band.
        peak = 0.0
        for pt in arr[:, j].transpose(1, 0, 2):
            for start, finish in np.flatnonzero(
                np.diff(np.r_[False, pt[:, 2] < 0.002, False])
            ).reshape(-1, 2):
                xy = pt[start:finish, :2] - pt[start, :2]
                peak = max(peak, np.linalg.norm(xy, axis=1).max())
        drifts[tag] = float(peak * 1000)
    assert max(drifts.values()) < 1
    info["kael"] = {
        "bones": kn,
        "f0_on_208": turn.START,
        "support_480_hz": contacts,
        "max_vertex_drift_mm": drifts,
        "min_sole_mm": float(arr[:, :, :, 2].min() * 1000),
        "launch_frame": turn.Q,
        "landing_frame": turn.runner.LAND - turn.START,
    }
    info["distance"] = {
        "approach_axis_test_hz": 480,
        "lower_bound_min_m": float(gap.min()),
        "lower_bound_min_frame": int(gap.argmin()) / 8,
        "lower_bound_at_bite_m": float(gap[BITE * 8]),
        "radius_at_bite_m": float(np.linalg.norm(track(BITE)[:2])),
        "f_x_y_z_yaw_deg_gap_m": [
            [
                f,
                *np.round(track(f), 6),
                round(float(np.degrees(yaw(f))), 4),
                round(float(gap[f * 8]), 5),
            ]
            for f in MARKS
        ],
    }
    print("gap", gap.min(), gap[BITE * 8], "Kael", contacts, flush=True)
    cache["Knames"] = kn
    cache["K"] = np.array(mats)[::4].astype("f")
    cache["gap"] = gap[::8]
    assert gap.min() > 0


def peak_stance(feet, tick0):
    stance = feet[:, :, :, 2].min(2) < 0.0005
    drift = np.zeros(stance.shape)
    for k in range(6):
        for a, b in np.flatnonzero(np.diff(np.r_[False, stance[:, k], False])).reshape(
            -1, 2
        ):
            v = feet[a:b, k, :, :2] - feet[a, k, :, :2]
            drift[a:b, k] = 1000 * np.linalg.norm(v, axis=2).max(1)
    i, j = np.unravel_index(drift.argmax(), drift.shape)
    return {
        "peak_mm": float(drift[i, j]),
        "worst_sample": int(i),
        "leg": TAGS[j],
        "from_bite_mm": float(drift[tick0:].max()),
        "min_supports": int(stance.sum(1).min()),
    }


def tick_study(s, r):
    # Keep Kael's trajectory unchanged. Only sample it and step the preview clocks.
    r.animation_data.action = bpy.data.actions[B]
    mesh, _, _, toes, *_ = breakdown()
    graph = bpy.context.evaluated_depsgraph_get()

    def at(f, y, p):
        frame(s, f)
        return xyz(mesh, graph)[toes] @ np.array(rot(y)).T + p

    fine = np.array(
        [at(i / 16, yaw(i / 16), np.array(actor(i / 16))) for i in range(END * 16 + 1)]
    )
    result = {"fine_960_hz": peak_stance(fine, 16 * BITE), "ticks": []}
    assert result["fine_960_hz"]["peak_mm"] < 0.5
    F = np.float32
    for hz in (30, 60, 120):
        for lag in (0, 1):
            dt = F(1 / hz)
            duration = F(0.55)
            remaining = duration
            cool = F(0)
            bite = None
            p = np.zeros(3)
            feet = []
            moving = []
            length = 0.0
            for n in range(hz * 2):
                d = np.array(track(max(0, n - lag) * 60 / hz)) - p
                d[2] = 0
                radius = np.linalg.norm(d)
                if n:
                    cool = max(F(0), cool - dt)
                    if bite is None:
                        remaining -= dt
                        if remaining <= 0:
                            bite = n
                            at_bite = radius
                            cool = F(1.25)
                    elif radius > REACH:
                        step = min(SPEED * float(dt), radius - REACH)
                        p += d * (step / radius)
                        if step > 1e-8:
                            moving.append(n)
                        length += step
                if bite is None:
                    t = (F(1) - remaining / duration) * duration
                elif cool <= 0:
                    t = F(0)
                else:
                    t = duration if cool >= F(1.8) - duration else F(1.8) - cool
                feet.append(at(60 * float(t), np.arctan2(d[0], -d[1]), p))
                if bite is not None and cool <= 0:
                    break
            assert bite is not None and at_bite > REACH and cool <= 0
            row = dict(
                hz=hz,
                target_lag_ticks=lag,
                bite_tick=bite,
                radius_at_bite_m=float(at_bite),
                first_move=moving[0],
                last_move=moving[-1],
                travel_m=float(length),
                return_to_pose_0=n,
                **peak_stance(np.array(feet), bite),
            )
            result["ticks"].append(row)
            print("ticks", row, flush=True)
    return result


def run():
    s, r, raw, ref, info, cache = extract()
    front = limbs(s, r, raw, ref, info, cache)
    info["sensitivity_B"] = tick_study(s, r)
    body_test(s, r, info, cache, front)
    np.savez(WORK / "poses.npz", **cache)
    (HERE / "proof/checks.json").write_text(
        json.dumps(info, indent=2, allow_nan=False) + "\n"
    )
    for m in "AB":
        t = info[m]
        assert t["max_reloaded_skin_error"] < 1e-5 and t["fewest_feet"] >= 3
        assert t["min_surface_z_mm"] > -0.5 and not t["crossings"]
        assert t["thorax_min_margin_mm"] > 0
    assert info["B"]["drift_max_mm"] < 0.5
    assert max(info["B"]["toe_max_speed_m_s"]) < 7
    assert info["B"]["pursuit_margin_mm"] > 10
    assert info["A"]["drift_max_mm"] > 200 and info["B"]["pursuit_drift_mm"] < 0.5


if __name__ == "__main__":
    run()
