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
    "SM_Veyr_Nascite",
    "env_asset_veyr_birth_record",
    ["Hide", "Clasp", "Ribbon", "Edge", "Folio", "Verso"],
    1,
    [46.26, 38.1714, 3.497],
    "piano del tavolo sotto il centro del dorso, testa verso +Y",
)
