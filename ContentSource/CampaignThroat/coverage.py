"""Count throat hits from Kael's camera with actual rig, room and actor. In Blender."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from render import camera, setup


def tree(objects):
    points, triangles, throat = [], [], set()
    deps = bpy.context.evaluated_depsgraph_get()
    for source in objects:
        if source.type != "MESH" or not source.data.materials:
            continue
        o = source.evaluated_get(deps)
        start = len(points)
        points.extend(o.matrix_world @ v.co for v in o.data.vertices)
        for t in o.data.loop_triangles:
            if o.data.materials[t.material_index].name == "Exposed throat":
                throat.add(len(triangles))
            triangles.append(tuple(start + v for v in t.vertices))
    return BVHTree.FromPolygons(points, triangles, all_triangles=True), throat


def view(kael, d):
    s, ob, hero, _key, point = setup(kael, "B", d)
    camera(s, hero, point)
    s.frame_set(21)
    cam = s.camera.matrix_world
    env, _ = tree([o for o in s.objects if o != ob and not o.hide_render])
    result = {}
    for frame in [0, 11, 21, 28, 33, 60, 108]:
        s.frame_set(frame)
        creature, ids = tree([ob])
        hits = []
        alone = 0
        # 960x540 sample centres. The crop includes the entire moving head.
        cx = round(480 - point[0] * 110)
        for y in range(240, 390):
            for x in range(cx - 68, cx + 68):
                direction = (
                    cam.to_3x3() @ Vector(((x + 0.5 - 480) / 480, (270 - y - 0.5) / 480, -1))
                ).normalized()
                _, _, i, depth = creature.ray_cast(cam.translation, direction)
                if i not in ids:
                    continue
                alone += 1
                if env.ray_cast(cam.translation, direction, depth)[0] is None:
                    hits.append((x, y))
        assert not any(x in (cx - 68, cx + 67) or y in (240, 389) for x, y in hits)
        result[frame] = {"alone": alone, "visible": len(hits)}
        if d < 0 and frame == 21:
            (ROOT / "proof/mask.json").write_text(json.dumps(hits, separators=(",", ":")) + "\n")
    return result


kael = Path(sys.argv[-1])
report = {str(d): view(kael, d) for d in (-0.56, 0, 0.56)}
print(report)
(ROOT / "proof/coverage.json").write_text(json.dumps(report, indent=2) + "\n")
