"""Additional camera controls at the same reach and shoulder offset."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from render import camera, frame, lighting, setup

for d, key in [(0, "centre"), (0.56, "right")]:
    for variant in ("A", "B"):
        s, ob, hero, light, point = setup(Path(sys.argv[-1]), variant, d)
        lighting(light, False)
        camera(s, hero, point)
        frame(s, 21, ROOT / "proof" / (key + "_" + variant + ".png"), (960, 540), 5)
