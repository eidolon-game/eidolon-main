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
    "SM_Veyr_Abiti",
    (0, -0.85, 0.45),
    0,
    (0.58, -0.984, 0.956),
    (1.20, -0.76, 1.56),
    (0, -0.85, 0.506),
)
