"""Prova offline della carta di Nerys. Python -B, nessun accesso in scrittura."""
from pathlib import Path
import math
import re
from itertools import combinations, product

root = Path(__file__).resolve().parents[1]
src = root / "Source/LaGola"
hud = (src / "GolaHUD.cpp").read_text(encoding="utf-8-sig")
finale = (src / "GolaFinale.cpp").read_text(encoding="utf-8-sig")

dialogue = hud.split("void AGolaHUD::DrawDialogue(", 1)[1].split("\n}", 1)[0]
guard = 'if (GM->CurDlg.Id == TEXT("fin_nerys_mappa")) {'
assert hud.count(guard) == 1
code = dialogue.split(guard)[1].split("\n\t}", 1)[0]
assert "GM->Choose" not in code and "EKeys" not in code
assert "MzNota(" not in hud.replace(code, "")
for token in ("W / 1060.f", "H / 600.f", "(MzSpazio - 8.f) / 304.f", "W - 316 * MzScala",
              "MzY = 16 * MzScala", "300 * MzScala, 284 * MzScala", "MzRigheVoce - 1) * 20 * S",
              "139 + 690 * 0.05f", "139 - 900 * 0.05f", "MzV / 3.f * 2.f * PI + 0.5f",
              "150 - 65 * FMath::Cos(MzA)", "139 - 65 * FMath::Sin(MzA)", "if (MzV == 2)"):
    assert token in code, token
inside = finale.split("void AGolaGameMode::FinaleDentro(")[1].split("\n}", 1)[0]
for token in ("0, 900, 200", "1300.f", "2.f * PI + 0.5f"):
    assert token in inside, token

# Ingresso concordato con il PM. L'asse destro del giocatore che guarda +Y e' -X.
def project(x, y):
    return 150-x*.05, 139-y*.05

player = project(0, -690)
heart = project(0, 900)
veins = [project(1300*math.cos(a), 1300*math.sin(a)) for a in (.5+i*math.tau/3 for i in range(3))]
left, right, cut = veins
assert left[0] < player[0] < right[0] and abs(cut[0]-player[0]) < 2
assert all(heart[1] < v[1] < player[1] < cut[1] < 233 for v in veins[:2])
print("OK pianta locale (x,y)", [tuple(round(c, 1) for c in v) for v in [player, *veins, heart]])

# Ingombri massimi delle targhette su pergamena, inclusi i margini di GetTextSize.
def rect(x, y, w, h):
    return x-w/2, y-h/2, x+w/2, y+h/2

def separate(a, b):
    return a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]

notes = []
for title, x, y, w in re.findall(r'MzNota\(TEXT\("([^"]+)"\), (.*?), (.*?), (\d+), Mz', code):
    if title == "Apri":
        assert x == "MzVX < 150 ? 49 : 251" and y == "MzVY"
        notes += [rect(cx, v[1], int(w)+4, 22) for cx, v in [(49,left),(251,right)]]
    else:
        cy = {"MzVY": cut[1], "MzTuY": player[1]}.get(y, y)
        notes.append(rect(int(x), float(cy), int(w)+4, 22))
assert len(notes) == 8
for label in ("Apri le due vene, poi vai al cuore.", "Ingresso sud", "Interrotta", "Cuore", "Tu"):
    assert 'TEXT("' + label + '")' in code
marks = [rect(*player, 22, 24), rect(*heart, 24, 22)] + [rect(*v, 20, 20) for v in veins]
for a in notes + marks:
    assert 4 < a[0] < a[2] < 296 and 4 < a[1] < a[3] < 280, a
for a, b in combinations(notes + marks, 2):
    assert separate(a, b), (a,b)
print("OK 8 scritte e 5 simboli separati entro la cornice")

sizes = [(960,540),(1024,768),(1280,720),(1600,900),(1920,1080),(2560,1080),(2560,1440),(3840,2160)]
count = 0
min_gap, min_scale = math.inf, math.inf
for (w,h), zoom, rows, choices in product(sizes, range(80,131,5), range(1,5), range(4)):
    s = min(2.4,max(.8,h/720*1.15))*zoom/100
    ph = (110 + max(1,choices)*28 + (rows-1)*20)*s
    py = h - ph - 30*s
    m = min(w/1060, max(s,h/600), (py-8)/304)
    x,y = w-316*m,16*m
    gap = py-y-284*m
    assert .7*w <= x < x+300*m < w and y > 0 and gap >= 8
    if choices:
        assert (52 + 20*rows + (choices-1)*28 + 22)*s <= ph-24*s
    if (w,h,zoom,rows,choices) == (960,540,100,3,2):
        print(f"960x540 100%, 3 righe e 2 risposte: x={x:.1f}..{x+300*m:.1f}, y={y:.1f}..{y+284*m:.1f}, dialogo da {py:.1f}, spazio {gap:.1f} px")
    min_gap, min_scale = min(min_gap, gap), min(min_scale,m)
    count += 1
print(f"OK {count} casi, zoom 80..130%, 1..4 righe, 0..3 risposte. Spazio minimo {min_gap:.1f} px, scala minima {min_scale:.3f}.")
print("Verifica matematica. Font effettivo, scena e camera richiedono la prova in gioco.")
