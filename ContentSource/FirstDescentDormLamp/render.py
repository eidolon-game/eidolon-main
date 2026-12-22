"""Reimport and compare the same aisle without and with one lamp."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from room import sconce, study, view

args = sys.argv[sys.argv.index("--") + 1 :]
out = ROOT / "proof"
study(Path(args[0]), "preview" in args)
objects = sconce()


def aisle(key):
    view(out / (key + ".png"), (0.45, -1.69, 1.56), (0.45, 2.8, 1.06))


view(out / "vicino.png", (1.52, 2.17, 1.423), (1.87, 2.978, 1.196), 54, False)
aisle("gioco")
for o in objects:
    o.hide_render = True
aisle("senza")
