"""Confirm a continuous assembly and compare grip dimensions to the reference GLB."""

import json
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent


def limits(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / file))
    pts = [o.matrix_world @ v.co for o in bpy.context.scene.objects for v in o.data.vertices]
    return [[round(f(c) * 1000, 4) for c in zip(*pts)] for f in (min, max)]


before = limits("proof/blockout.glb")
after = limits("SM_AegisSeal.glb")
proxy = limits("UCX_SM_AegisSeal.glb")
assert before == after == proxy == [[-40, -12.5, -40], [40, 12.5, 40]], (before, after, proxy)
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "SM_AegisSeal.blend"), load_ui=False)
deps = bpy.context.evaluated_depsgraph_get()
parts = {
    o.name: BVHTree.FromObject(o, deps)
    for o in bpy.context.scene.objects
    if not o.name.startswith("UCX_")
}
visited = {"Hammered octagonal body"}
for i in range(len(parts)):
    found = {
        a
        for a in parts
        if a not in visited and any(parts[a].overlap(parts[b]) for b in sorted(visited))
    }
    visited.update(found)
    if not found:
        break
assert set(parts) == visited, sorted(set(parts) - visited)
report = {
    "reference_mm": before,
    "output_mm": after,
    "proxy_mm": proxy,
    "parts_in_contact_network": len(visited),
    "scope": "Relief seated into backing. Rigid static geometry only. No hand, socket or animation.",
}
print(report)
(ROOT / "proof/contact.json").write_text(json.dumps(report, indent=2) + "\n")
