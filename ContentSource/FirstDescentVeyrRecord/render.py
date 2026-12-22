import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
from home import pair, place
from room import block, plaster, view

pair(
    ROOT,
    "SM_Veyr_Nascite",
    (0.4, -0.08, 0.8),
    8,
    (0.596, -0.482, 1.565),
    (0.91, -1.03, 1.56),
    (0.40, -0.08, 0.825),
)
place(ROOT.parent / "FirstDescentVeyrDrawing", "SM_Veyr_Disegno", (-0.4, -0.08, 0.8), -8)
place(ROOT.parent / "FirstDescentVeyrClothes", "SM_Veyr_Abiti", (0, -0.85, 0.45), 0)
wall = plaster("Calce laterale", (0.32, 0.273, 0.207), (1, 1, 1))
beam = plaster("Trave", (0.078, 0.039, 0.022), (7, 8, 0.52))
block((-2.94, 0, 1.51), (0.15, 4.2, 3.02), wall)
for j in (-1.6, 0, 1.92):
    block((-2.85, j, 1.51), (0.15, 0.16, 3.02), beam)
block((-2.8, 0, 0.115), (0.17, 4.2, 0.23), beam)
view(ROOT / "proof/insieme.png", (1.93, -1.62, 1.88), (0, -0.22, 0.7), 31, True)
