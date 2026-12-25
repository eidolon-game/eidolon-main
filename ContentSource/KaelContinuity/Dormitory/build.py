"""F–G. Delegate the identical step and the binocular target constraint to Guild."""

import sys
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent))
from Guild import build as pose

W = pose.W
sha = pose.sha
assert (
    sha(H.parent / "Guild/build.py")
    == "aa9b6564ca5616a8830d85adc4a761ece99e85a90ba343145618eaaae889aee9"
)
END = 222
BED = "a3d243859621383736f8fd009e80f9614aaf2383071b4592d25d929c60701bb0"
SET = {
    "Right": (BED, (2.70, 1.9, 0), 90),
    "Left": (BED, (-2.70, 1.9, 0), 90),
    "Lamp": (
        "b33b096a60ed39508046f06548a16152705168dc5413040b3ee55ea1e2313f27",
        (1.87, 3.10, 1.04),
        0,
    ),
}
# Presentation fixture. Coordinates are local to env_study_dormitory.
CASES = {
    "Centro": (1.05, 1.50, 134, 192),
    "Sinistra": (-0.28, 1.16, 127, 192),
    "Testata": (1.32, 2.01, 123, 192),
    "Rinuncia": (1.05, 1.50, 134, 102),
}
FILE = "Cuccetta_R02.blend"
LAMP = (1.87, 2.935, 1.224)
PILLOW = (2.65, 2.59, 0.563)
RECRUIT = (2.15, 1.58, 1.68)
MONITOR = (1.76, 2.53, 1.65)
CUES = [
    (45, "Ingresso", MONITOR, 1, -1, 0, 0),
    (60, "Sorvegliante", MONITOR, 2, 1, 0, 3),
    (76, "Lume", LAMP, 4, 2, 0, 1),
    (93, "Cuscino", PILLOW, 11, 0, 0, 0),
    (103, "Ispezione", PILLOW, 12, -2, 0, 0),
    (123, "Recluta", RECRUIT, 1, -3, 0, 6),
    (130, "Stivali", RECRUIT, 2, -1, 0, 2),
    (146, "Giusto", PILLOW, 8, 2, 8, 2),
    (158, "Lyra", PILLOW, 10, 2, 0, 1),
    (176, "Attesa", PILLOW, 8, -1, 0, 0),
]
CHECKS = [60, 76, 93, 103, 123, 130, 158, 176]
SURFACES = {76: "Lamp", 93: "Right", 103: "Right", 158: "Right", 176: "Right"}
for n in ["H", "END", "CASES", "SET", "FILE", "CUES", "CHECKS", "SURFACES"]:
    setattr(pose, n, globals()[n])
EYES, START = pose.EYES, pose.START
channels, play, sample = pose.channels, pose.play, pose.sample
if __name__ == "__main__":
    pose.build()
