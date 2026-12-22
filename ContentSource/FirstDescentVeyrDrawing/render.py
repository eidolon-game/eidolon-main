import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
from home import pair

pair(
    ROOT,
    "SM_Veyr_Disegno",
    (-0.4, -0.08, 0.8),
    -8,
    (-0.518, -0.388, 1.38),
    (-0.84, -1.04, 1.56),
    (-0.40, -0.08, 0.807),
)
