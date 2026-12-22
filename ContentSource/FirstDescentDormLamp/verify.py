import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from inspect_asset import inspect

inspect(
    ROOT,
    "SM_Dorm_Lume",
    "env_asset_dorm_oil_lamp",
    ["Iron", "Brass", "Mica"],
    3,
    [17.42, 25.31, 49.8],
    "centro del fissaggio inferiore sul piano Y=0, fronte -Y",
)
