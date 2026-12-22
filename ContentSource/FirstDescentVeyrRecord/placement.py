import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
"""Read the three actual GLBs. Test support edges and separation in the relative study."""
import json
import struct
from hashlib import sha256

import numpy as np


def measure(folder, name, x, y, degrees, half):
    manifest = json.loads((folder / "manifest.json").read_text())
    raw = (folder / name).read_bytes()
    assert manifest["sha256"][name] == sha256(raw).hexdigest()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + length])

    def stream(part, key):
        acc = doc["accessors"][part["attributes"][key]]
        buf = doc["bufferViews"][acc["bufferView"]]
        assert "byteStride" not in buf and acc["componentType"] == 5126
        offset = 28 + length + buf.get("byteOffset", 0) + acc.get("byteOffset", 0)
        size = int(acc["type"][-1])
        return np.frombuffer(raw, "<f4", count=acc["count"] * size, offset=offset).reshape(-1, size)

    angle = np.deg2rad(degrees)
    c, s = np.cos(angle), np.sin(angle)
    points = []
    for part in doc["meshes"][0]["primitives"]:
        rawpos = stream(part, "POSITION")
        local = 100 * rawpos[:, [0, 2, 1]] * [1, -1, 1]
        world = local @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, half[2]]
        points.append(world)
    xyz = np.concatenate(points)
    free = np.min(
        np.asarray(half[:2]) - np.abs(xyz[:, :2] - [0, y if half[2] == 45 else 0]), axis=0
    )
    assert np.min(free) > 0 and 0 <= xyz[:, 2].min() - half[2] < 0.01
    return {
        "asset": manifest["asset_id"],
        "sha256": manifest["sha256"][name],
        "pose_cm": [x, y, half[2]],
        "yaw": degrees,
        "support_clearance_xy_cm": free.round(3).tolist(),
        "bounds_cm": [xyz.min(axis=0).round(3).tolist(), xyz.max(axis=0).round(3).tolist()],
    }


j = measure(
    ROOT.parent / "FirstDescentVeyrDrawing", "SM_Veyr_Disegno.glb", -40, -8, -8, (80, 40, 80)
)
k = measure(
    ROOT.parent / "FirstDescentVeyrClothes", "SM_Veyr_Abiti.glb", 0, -85, 0, (22.5, 22.5, 45)
)
l = measure(ROOT, "SM_Veyr_Nascite.glb", 40, -8, 8, (80, 40, 80))
gap = round(l["bounds_cm"][0][0] - j["bounds_cm"][1][0], 3)
assert gap > 0
result = {
    "unit": "cm",
    "props": [j, k, l],
    "table_gap_x_cm": gap,
    "note": "Relative study only, support heights proposed.",
}
print(result)
(ROOT / "proof/pose.json").write_text(json.dumps(result, indent=2) + "\n")
