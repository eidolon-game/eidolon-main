"""Game-distance and close inspection of the handover prop."""

import math
import sys
from pathlib import Path

import bpy

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "CampaignNoahSword"))
from views import setup, shoot

arg = sys.argv[1]
s, key = setup(0, 0.224)
bpy.ops.import_scene.gltf(
    filepath=str(root / ("proof/blockout.glb" if arg == "A" else "SM_AegisSeal.glb"))
)
target = list(bpy.context.selected_objects)
shoot(
    s,
    key,
    root,
    arg,
    0.224,
    0,
    {
        "game": ((0.196, -0.86, 0.078), (0, 0, 0), 50),
        "close": ((-0.048, -0.211, 0.035), (0, 0, 0), 59),
    },
    "--test" in sys.argv,
)
if "--test" not in sys.argv and arg == "B":
    for ob in target:
        ob.rotation_mode = "XYZ"
        ob.rotation_euler.z = math.pi
    shoot(s, key, root, arg, 0.224, 0, {"back": ((0.122, -0.191, 0.046), (0, 0, 0), 57)})
