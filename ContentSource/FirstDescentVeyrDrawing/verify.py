import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
from inspect_asset import inspect

inspect(
    ROOT,
    "SM_Veyr_Disegno",
    "env_asset_veyr_drawing",
    ["Paper", "Drawing"],
    1,
    [35.201, 37.866, 1.822],
    "piano del tavolo sotto il centro del disegno, alto verso +Y",
)
