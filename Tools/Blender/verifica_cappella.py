"""Controllo dei GLB della cappella senza Blender né Unreal. Solo libreria standard."""
import json
import math
import struct
import sys
from pathlib import Path


def check(path, expected_cm):
    raw = path.read_bytes()
    magic, version, length, size, kind = struct.unpack_from("<4sIII4s", raw)
    if (magic, version, length, kind) != (b"glTF", 2, len(raw), b"JSON"):
        raise ValueError(f"{path.name}: intestazione errata")
    doc = json.loads(raw[20:20+size])
    count, tag = struct.unpack_from("<I4s", raw, 20+size)
    if tag != b"BIN\0" or count+28+size != length or "uri" in doc["buffers"][0]:
        raise ValueError(f"{path.name}: dati binari incompleti o esterni")
    if any("bufferView" not in img for img in doc.get("images", [])):
        raise ValueError(f"{path.name}: immagine esterna")
    node, = doc["nodes"]
    if any(k in node for k in ("matrix", "scale", "rotation", "translation")):
        raise ValueError(f"{path.name}: trasformazioni non applicate")
    mesh, = doc["meshes"]
    positions = []
    tris = 0
    for part in mesh["primitives"]:
        fields = part["attributes"]
        if not {"NORMAL", "POSITION", "TEXCOORD_0"} <= fields.keys():
            raise ValueError(f"{path.name}: attributi assenti")
        if not 0 <= part.get("material", -1) < len(doc["materials"]):
            raise ValueError(f"{path.name}: materiale mancante")
        positions.append(doc["accessors"][fields["POSITION"]])
        tris += doc["accessors"][part["indices"]]["count"] // 3
    lo = [min(p["min"][i] for p in positions) for i in range(3)]
    hi = [max(p["max"][i] for p in positions) for i in range(3)]
    # glTF ha l'asse verticale Y, in gioco è Z.
    cm = [round(100*(hi[i]-lo[i]), 2) for i in (0, 2, 1)]
    if not 0 < tris <= 6000 or abs(lo[1]) > .0001 or any(
            abs(a-b) > .1 for a, b in zip(cm, expected_cm)):
        raise ValueError(f"{path.name}: scala, base o geometria errata")
    print(f"{path.name}  {cm} cm  {tris} triangoli  {len(doc['materials'])} materiali")
    return cm


def verify(root):
    folder = root / "OggettiDungeon/Cenere"
    altar = check(folder / "AltareCenere.glb", (168, 90, 110))
    check(folder / "LumeCenere.glb", (81.4, 43, 175))
    wax = check(folder / "CeroCenere.glb", (8.5, 8.5, 23.5))
    # Controllo conservativo nel sistema locale della mensa (ruota insieme ai ceri).
    radius = math.hypot(*wax[:2])/2
    spots = [(-54, 9), (-42, -6), (56, 13)]
    for i, point in enumerate(spots):
        if any(abs(point[k])+radius > altar[k]/2-2.3 for k in (0, 1)):
            raise ValueError("Cero oltre lo smusso della mensa")
        if any(math.dist(point, prev) <= 2*radius for prev in spots[:i]):
            raise ValueError("Ceri sovrapposti")
    print("Ceri separati e interni alla mensa")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
