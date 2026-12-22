"""Audit the assembled rigid pose. Broad contacts are tested separately from use in hand."""

import json
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "SM_NoahWoodenSword.blend"), load_ui=False)
deps = bpy.context.evaluated_depsgraph_get()
parts = {o.name: o for o in bpy.context.scene.objects if not o.name.startswith("UCX_")}
trees = {n: BVHTree.FromObject(o, deps) for n, o in parts.items()}


def one(name):
    (item,) = [n for n in parts if n.startswith(name)]
    return item


stave = one("Split")
cross = one("Crosspiece")


def closest(a, b):
    return min(trees[b].find_nearest(v.co)[3] for v in parts[a].data.vertices) * 1000


def check_interface(x, z):
    p = Vector((x * 0.01, -0.0067, z * 0.01))
    return max(trees[n].find_nearest(p)[3] for n in (stave, cross)) * 1000


dist = max(check_interface(x, z) for x in (-1, 0, 1) for z in (5, 5.8, 6.6))
assert dist < 0.01
# Distance to an external face alone would accept a cord floating behind both pieces.
wraps = {}
for item in parts:
    if item.startswith("Lashing"):
        wraps[item] = [round(closest(item, n), 5) for n in (stave, cross)]
        assert max(wraps[item]) < 0.1
links = {n: [m for m in parts if n != m and trees[n].overlap(trees[m])] for n in parts}
visited = {stave, cross}
for _ in range(len(parts)):
    visited.update(m for n in list(visited) for m in links[n])
assert visited == set(parts), set(parts) - visited
grip = min(v.co.z * 1000 for n, o in parts.items() if n != stave for v in o.data.vertices)
print(grip)
grip_in_hand = min(
    v.co.z * 1000
    for n, o in parts.items()
    if n != stave
    for v in o.data.vertices
    if v.co.xy.length < 0.015
)
print(grip_in_hand)
assert grip_in_hand > 34
report = {
    "stave_to_crosspiece_max_offset_mm_9_points": dist,
    "lowest_other_z_mm": grip,
    "free_above_pivot_radius_15_mm": grip_in_hand,
    "min_vertex_surface_distances_mm_stave_crosspiece": wraps,
    "components_touching_assembly": len(visited),
    "scope": "Static assembly. Intentional overlap of fibres within each turn and at tied ends. No hand, load, or simulation.",
}
print(report)
(ROOT / "proof/contact.json").write_text(json.dumps(report, indent=2) + "\n")
