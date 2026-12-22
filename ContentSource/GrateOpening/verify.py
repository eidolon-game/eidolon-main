"""Rebind to a new import and test a vertical swing against the actual stone shell."""

import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import END, GATE, HERE, PIN, ROOM, SIGNAL, load


def mesh(o):
    xyz = np.empty(len(o.data.vertices) * 3, dtype="f")
    o.data.vertices.foreach_get("co", xyz)
    return xyz.reshape(-1, 3).astype(float), np.array(
        [p.vertices[:] for p in o.data.polygons]
    )


def sample(scene, gate):
    frames = []
    for i in range(END * 4 + 1):
        scene.frame_set(i // 4, subframe=(i % 4) * 0.25)
        frames.append(np.array(gate.matrix_world))
    return np.stack(frames)


def verify(work):
    source = HERE / "Grate.blend"
    bpy.ops.wm.open_mainfile(filepath=str(source))
    sc = bpy.context.scene
    o = bpy.data.objects["SM_Descent_Grate"]
    assert len(bpy.data.actions) == 1 and len(bpy.data.armatures) == 0
    assert len(o.animation_data.action.fcurves) == 4 and not o.modifiers
    assert all(i.packed_file for i in bpy.data.images if i.source == "FILE")
    raw = sample(sc, o)
    before = mesh(o)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    room = load(work / "Shell.glb", ROOM)
    gate = load(work / "Grate.glb", GATE)
    with bpy.data.libraries.load(str(source)) as (_, data):
        data.actions = ["B_Grate_Open"]
    gate.rotation_mode = "XYZ"
    gate.animation_data_create().action = bpy.data.actions["B_Grate_Open"]
    poses = sample(bpy.context.scene, gate)
    verts, tris = mesh(gate)
    assert np.array_equal(before[0], verts) and np.array_equal(before[1], tris)
    assert np.allclose(poses, raw, atol=1e-6)
    pin = np.array([*PIN, 0, 1.0])
    rot = poses[:, :3, :3]
    assert np.allclose(rot.transpose((0, 2, 1)) @ rot, np.eye(3), atol=1e-6)
    assert np.min(np.linalg.det(rot)) > 0.999999
    pin_err = np.linalg.norm((poses @ pin - pin)[:, :2], axis=1).max()
    xyz, faces = mesh(room)
    lo, hi = xyz[faces].min(1), xyz[faces].max(1)
    pick = ((hi > [-1, -0.4, -0.01]) & (lo < [1, 1.75, 2.50])).all(1)
    parts = faces[pick]
    tree = BVHTree.FromPolygons(xyz.tolist(), parts.tolist(), all_triangles=True)
    floor_hits = []
    wall_hits = []
    readings = []
    clearance = 1.0
    faces = tris.tolist()
    for i, m in enumerate(poses):
        f = i / 4
        points = verts @ m[:3, :3].T + m[:3, 3]
        # All triangles in a conservative box around the entire swept volume.
        assert (points.min(0) > [-1, -0.4, -0.01]).all() and (
            points.max(0) < [1, 1.75, 2.50]
        ).all()
        clearance = min(clearance, 0.750 - abs(points[:, 0]).max())
        pair = tree.overlap(
            BVHTree.FromPolygons(points.tolist(), faces, all_triangles=True)
        )
        if pair:
            top = xyz[parts[[x for x, y in pair]], 2].max()
            (floor_hits if top < 0.01 else wall_hits).append(f)
        readings.append(
            [
                f,
                math.degrees(math.atan2(m[1, 0], m[0, 0])),
                points[:, 2].min() * 1000,
                points[:, 0].max() * 100,
            ]
        )
    t = np.arange(len(poses)) / 240 - SIGNAL / 60
    low, high = verts[:, :2].min(0), verts[:, :2].max(0)

    # A rectangle bounds the entire leaf in its local XY axes. A negative margin
    # flags possible obstruction. It does not assert a real collision with a bar.
    leaf = BVHTree.FromPolygons(verts.tolist(), faces, all_triangles=True)

    def margin(x, d, v):
        center = np.column_stack([np.full(len(t), x), -d + np.maximum(0, t) * v])
        local = np.einsum("ni,nij->nj", center - poses[:, :2, 3], poses[:, :2, :2])
        bound = (
            np.linalg.norm(np.maximum(0, np.maximum(low - local, local - high)), axis=1)
            - 0.42
        )
        # The capsule is the union of balls on the central axis. Sample balls at
        # 3 cm spacing for a one-sided test. A hit is sufficient to prove overlap.
        sampled = np.full(len(poses), np.inf)
        for i in np.flatnonzero(bound <= 0.25):
            lx, ly = local[i]
            sampled[i] = (
                min(
                    leaf.find_nearest((lx, ly, 0.423 + 0.03 * k - poses[i, 2, 3]))[3]
                    for k in range(37)
                )
                - 0.42
            )
        return bound, sampled

    tests = []
    for x in [-0.10, 0.0, 0.20]:
        for v in [4.0, 6.5, 8.5]:
            for d in [0.55, 1.40, 2.50, 3.50, 4.45, 6.00]:
                gap, ball = margin(x, d, v)
                actual = np.flatnonzero(ball < 0)
                status = np.flatnonzero(gap < 0)
                tests.append(
                    [
                        100 * x,
                        100 * v,
                        round(100 * d),
                        round(float(100 * gap.min()), 3),
                        None if len(status) == 0 else float(status[0] / 4),
                        None if len(actual) == 0 else float(actual[0] / 4),
                        None
                        if len(actual) == 0
                        else round(float(-100 * ball.min()), 3),
                    ]
                )
    assert all(row[5] is None or row[4] <= row[5] for row in tests)
    assert tests[21][3] > 0 and tests[27][5] is not None
    angles = np.array(readings)[:, 1]
    result = {
        "blender": bpy.app.version_string,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "sample_hz": 240,
        "lateral_margin_mm": float(1000 * clearance),
        "room_test_triangles": len(parts),
        "grate_triangles": len(tris),
        "rebind_max_abs": float(abs(poses - raw).max()),
        "pin_xy_mm": float(pin_err * 1000),
        "max_degrees": float(angles.max()),
        "rebound_degrees": float(90 - angles[336:].min()),
        "initial_floor_contact_frames": floor_hits,
        "stone_contact_frames": wall_hits,
        "bounds_xy_m": [low.tolist(), high.tolist()],
        "motion_fields": ["frame", "angle_degrees", "lowest_mm", "rightmost_cm"],
        "motion_60hz": np.round(np.array(readings)[::4], 6).tolist(),
        "envelope_fields": [
            "lateral_cm",
            "speed_cm_s",
            "start_distance_cm",
            "min_margin_cm",
            "first_possible_overlap_frame",
            "first_confirmed_visual_overlap_frame",
            "max_sampled_ball_intrusion_cm",
        ],
        "envelope": tests,
    }
    (HERE / "proof/checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        {
            k: v if not isinstance(v, list) else [len(v), v[-1] if v else None]
            for k, v in result.items()
        }
    )
    assert clearance > 0.001
    assert not wall_hits and max(floor_hits, default=0) <= 28 and pin_err < 1e-6
    assert max(angles) < 90.001 and min(angles) > -1e-6


if __name__ == "__main__":
    verify(Path(sys.argv[-1]).resolve())
