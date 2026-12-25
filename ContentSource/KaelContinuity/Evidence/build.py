"""Kit sizes in metres. Only the solids used by the local inspection study."""


def furniture():
    oak, rail = [], []
    oak.append(((0, 0, 0.775), (1.6, 0.8, 0.05)))
    for x in (-0.72, 0.72):
        for y in (-0.32, 0.32):
            rail.append(((x, y, 0.375), (0.082, 0.082, 0.75)))
    for sign in (-1, 1):
        cy = sign * 0.85
        oak.append(((0, cy, 0.425), (0.45, 0.45, 0.05)))
        for x in (-0.201, 0.201):
            rail.append(((x, cy - sign * 0.199, 0.20), (0.045, 0.045, 0.4)))
            rail.append(((x, cy + sign * 0.199, 0.45), (0.045, 0.045, 0.9)))
        oak.append(((0, cy + sign * 0.199, 0.81), (0.36, 0.037, 0.13)))
    return [((0.29, 0.135, 0.064), oak), ((0.18, 0.076, 0.034), rail)]


"""Casa Veyr. Interactive C6 presentation. Each inspection is a separate action."""
import sys
from pathlib import Path
import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
sys.path.insert(0, str(H.parent))
from Guild import build as pose

W, sha = pose.W, pose.sha
assert (
    sha(H.parent / "Guild/build.py")
    == "aa9b6564ca5616a8830d85adc4a761ece99e85a90ba343145618eaaae889aee9"
)
END = 179
ITEMS = {
    "Drawing": (
        "6dec1670bb9ad09322be556bf020b0af9cc31b9f6141c1c4b9109e44c69e86bc",
        (-0.4, -0.08, 0.8),
        -8,
    ),
    "Clothes": (
        "909e906565154a09f1c623b929662a91aaaa045743927dfb8e124f15765d302d",
        (0, -0.85, 0.45),
        0,
    ),
    "Record": (
        "667e1fc1fabbef09f6b380f909d76bded230a0295bead3a141b1dc8990943930",
        (0.4, -0.08, 0.8),
        8,
    ),
}
# Table and both chairs are separate from the original three rigid meshes.
SET = {**ITEMS, "Support": None}
CASES = {
    "Centro": (-1.07, -1.03, 148, 149),
    "J_Lato": (-1.32, -0.86, 130, 149),
    "J_Esci": (-0.95, -1.14, 150, 106),
    "K": (1.29, -0.99, -94, 149),
    "K_Lato": (1.44, -1.38, -112, 149),
    "K_Esci": (1.15, -1.22, -107, 106),
    "L": (1.1, -0.99, -149, 149),
    "L_Lato": (1.34, -0.88, -128, 149),
    "L_Esci": (0.99, -1.15, -151, 106),
}
FILE = "Reperti_R02.blend"
# Focus on the drawn face and sword, the stitched cuff and the reserved UV strip.
TARGETS = {
    "J": [
        (-0.384, 0.002, 0.804),
        (-0.384, 0.002, 0.804),
        (-0.292, 0.005, 0.805),
        (-0.91, 0.54, 1.56),
    ],
    "K": [
        (0.108, -0.836, 0.548),
        (0.069, -0.888, 0.550),
        (0.069, -0.888, 0.550),
        (-0.91, -0.79, 1.63),
    ],
    "L": [
        (0.459, -0.068, 0.834),
        (0.504, -0.062, 0.833),
        (0.548, -0.055, 0.831),
        (0.98, 0.61, 1.71),
    ],
}


def which(case):
    return "J" if case == "Centro" else case[0]


def beats(key):
    a, b, c, d = TARGETS[key]
    power = {"J": 10, "K": 16, "L": 12}[key]
    hand = {"J": 4, "K": 2, "L": -1}[key]
    weight = {"J": 3, "K": -3, "L": -2}[key]
    return [
        (45, "Arresto", a, 4, 0, 0, 0),
        (63, "Prima mira", a, power * 0.85, weight, 0, hand),
        (79, "Esame", b, power, weight, 0, hand),
        (93, "Dettaglio", c, power + 1, weight * 0.6, 0, hand * 0.7),
        (102, "Domanda", c, power, weight * 0.3, 0, hand * 0.5),
        (123, "Risposta", d, 2, -weight * 0.7, 0, 4),
        (132, "Ascolto", d, 2, -weight * 0.6, 0, 2),
    ]


def channels(case):
    rows = beats(which(case))
    return PchipInterpolator(
        [row[0] for row in rows], [list(row[2]) + list(row[3:]) for row in rows]
    )


CUES = beats("J")
CHECKS = [63, 79, 93, 123, 132]


def zone(key):
    return {f: {"J": "Drawing", "K": "Clothes", "L": "Record"}[key] for f in CHECKS[:3]}


SURFACES = zone("J")
for n in ["H", "END", "CASES", "FILE", "CUES", "CHECKS", "channels"]:
    setattr(pose, n, globals()[n])
pose.SET = ITEMS
EYES, START = pose.EYES, pose.START
play, sample = pose.play, pose.sample


def support(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    s = bpy.context.scene
    points = []
    tri = []
    for _, boxes in furniture():
        for center, size in boxes:
            start = len(points)
            for i in range(8):
                unit = np.array([1 if (i >> k) & 1 else -1 for k in range(3)])
                points.append(tuple(center + np.array(size) * unit * 0.5))
            for a, b, c, d in [
                (0, 2, 3, 1),
                (4, 5, 7, 6),
                (0, 1, 5, 4),
                (1, 3, 7, 5),
                (2, 6, 7, 3),
                (0, 4, 6, 2),
            ]:
                tri.extend([(start + a, start + b, start + c), (start + a, start + c, start + d)])
    mesh = bpy.data.meshes.new("Support")
    mesh.from_pydata(points, [], tri)
    obj = bpy.data.objects.new("Support", mesh)
    s.collection.objects.link(obj)
    material = bpy.data.materials.new("Oak")
    material.diffuse_color = (0.21, 0.094, 0.035, 1)
    mesh.materials.append(material)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


if __name__ == "__main__":
    pose.build()
    for path in [H / "studio.blend", W / FILE]:
        support(path)
