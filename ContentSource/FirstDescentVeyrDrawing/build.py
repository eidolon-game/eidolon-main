import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT),
    str(ROOT.parent / "FirstDescentVeyrDrawing"),
    str(ROOT.parent / "FirstDescentDormLamp"),
]
from math import cos, radians, sin

from workshop import deliver, start, surface

from paper import page, rotate

start()
ink, paper = surface(ROOT, "Drawing"), surface(ROOT, "Paper")
for j, (w, h, angle, dx, dy) in enumerate(
    [(27, 33, 12, 1.3, 1.2), (27.5, 35, -6, -1.3, 0.45), (28, 35, 0, 0, 0)]
):

    def shape(x, y, u, v, j=j, angle=angle, dx=dx, dy=dy):
        corner = u**9 * v**6 + 0.55 * (1 - u) ** 10 * (1 - v) ** 8
        wave = 0.044 * (sin(y * 1.41 + j) + cos(x * 1.8))
        X, Y = rotate(x + wave - 0.87 * corner, y + wave - 0.41 * corner, radians(angle))
        z = 0.036 * (1 + sin(0.53 * X + 0.32 * Y)) + 0.048 * (1 - cos(0.49 * X - 0.22 * Y))
        z += j * 0.113 + ([0.015, 0.04, 1.37][j]) * corner + 0.042 * (2 * u - 1) ** 8
        return X + dx, Y + dy, z

    page(
        ["Fondo", "Foglio obliquo", "Noah e Kael"][j],
        ink if j == 2 else paper,
        (w, h),
        shape,
        24,
        30,
        0.059,
    )
proxy = page(
    "Inviluppo", None, (33, 39), lambda x, y, u, v: (x, y + 0.6, 0), 1, 1, 1.1, smooth=False
)
deliver(ROOT, "SM_Veyr_Disegno", "env_asset_veyr_drawing", [proxy])
