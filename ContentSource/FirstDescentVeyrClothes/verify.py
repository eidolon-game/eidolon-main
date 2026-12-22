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
    "SM_Veyr_Abiti",
    "env_asset_veyr_folded_clothes",
    ["Linen", "Madder", "Braid"],
    1,
    [31.816, 28.843, 11.398],
    "piano della seduta al centro della pila, collo verso +Y",
)
