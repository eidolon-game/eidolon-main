"""Python 3 standard. Argomenti: radice progetto, cartella Content, cartella GLB."""
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys
import unittest


if len(sys.argv) != 4:
    raise SystemExit("Uso: gilda_orwen.py PROGETTO CONTENT CARTELLA_GLB")
root, content, glb = map(Path, sys.argv[1:])
name = "Source/LaGola/GolaGameMode.cpp"
src = (root / name).read_text(encoding="utf-8-sig")
room = src[src.index("void AGolaGameMode::EnterInterior"):src.index("void AGolaGameMode::ExitInterior")]
desk = room[room.index("if (bGuild && Ct) if (UStaticMesh* EidDesk"):room.index("const FString CL = bGuild")]
scale = float(re.search(r"MzScalaBanco = ([\d.]+)f;", desk)[1])
height = scale * float(re.search(r"MzPianoBanco = ([\d.]+)f \* MzScalaBanco;", desk)[1])


def mesh(suffix):
    """Un nodo senza trasformazioni. glTF in metri, Y verticale. Legge solo geometria."""
    ident = "SM_Guild_" + suffix
    folder = content / "Eidolon/Modelli" / ident
    asset = (folder / (ident + ".uasset")).read_bytes()
    raw = (glb / (ident + ".glb")).read_bytes()
    digest = re.search(rb'FileMD5"\s*:\s*"([a-f0-9]{32})"', asset)
    if not digest or hashlib.md5(raw).hexdigest().encode() != digest[1]:
        raise ValueError("Sorgente diversa dal file importato per " + ident)
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + size])
    if len(doc["nodes"]) != 1 or set(doc["nodes"][0]) - {"mesh", "name"}:
        raise ValueError("Controllare le trasformazioni del modello " + ident)

    def values(index):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        start = 28 + size + view.get("byteOffset", 0) + a.get("byteOffset", 0)
        fmt = {5123: "<H", 5125: "<I", 5126: "<3f"}[a["componentType"]]
        stride = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt, raw, start + i * stride) for i in range(a["count"])]

    faces = {}
    for prim in doc["meshes"][0]["primitives"]:
        material = doc["materials"][prim["material"]]["name"]
        xyz = [tuple(x * 100 for x in v) for v in values(prim["attributes"]["POSITION"])]
        idx = [v[0] for v in values(prim["indices"])]
        faces.setdefault(material, []).extend(
            tuple(xyz[i] for i in idx[k:k+3]) for k in range(0, len(idx), 3))
    return folder, asset, faces


def points(faces):
    return [p for triangles in faces.values() for tri in triangles for p in tri]


class Gilda(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {s: mesh(s) for s in ("RegistrationDesk", "Ledger", "RecruitBed")}

    def test_perimetro_e_riserva(self):
        self.assertIn('bGuild = Kind == TEXT("guild")', room)
        self.assertIn("AActor* Ct = Box(FVector(0, D / 2 - 170, 55)", room)
        self.assertIn("if (bGuild && Ct) if (UStaticMesh* EidDesk = LoadObject", desk)
        self.assertEqual(room.count("Prop(EidDesk,"), 1)
        self.assertEqual(room.count("Prop(EidLed,"), 1)
        self.assertEqual(desk.count("FLinearColor(1, 1, 1, 0), false"), 2)
        self.assertIn("if (BaseMat && Col.A > 0.f)", src)
        self.assertIn("SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics", src)

    def test_registrazione_e_uscita(self):
        self.assertIn("if (!I.Actor || I.Actor->IsHidden()) continue", src)
        self.assertNotIn("Ct->SetActorHiddenInGame", desk)
        self.assertIn("MzBloccoBanco->SetVisibility(false)", desk)
        self.assertIn("Interactables.Add({Ct, Kind, CL})", room)
        self.assertIn('if (K == "guild") { Flags.Add("obj_gilda")', src)
        self.assertIn('StartDialogue("gilda")', src)
        self.assertIn('if (K == "exit") { ExitInterior(); return; }', src)
        self.assertIn("if (Dist > 340.f || FMath::Abs(D.Z) > 300.f)", src)
        self.assertIn("bGuild ? 1600.f", room)
        self.assertIn("O + FVector(0, D / 2 - 170, MzPianoBanco / 2.f)", desk)
        self.assertLess(1600 / 2 - 170 - 490, 340)
        self.assertLess(abs(100 - height / 2), 300)

    def test_dimensioni_collisione(self):
        self.assertIn("EidK = -1; EidK <= 1; EidK += 2", desk)
        self.assertIn("EidK * 121.f, D / 2 - 170, 0", desk)
        self.assertIn("FVector(1.f, 1.1f, MzScalaBanco)", desk)
        self.assertIn("FRotator(0, 180.f, 0)", desk)
        self.assertIn("Ct->SetActorScale3D(FVector(4.82f, 0.88f, MzPianoBanco / 100.f))", desk)
        x, y, z = zip(*points(self.models["RegistrationDesk"][2]))
        self.assertAlmostEqual(min(y), 0, places=2)
        self.assertAlmostEqual(242 + max(x) - min(x), 482, delta=1)
        self.assertAlmostEqual((max(z) - min(z)) * 1.1, 88, delta=2)
        self.assertAlmostEqual(max(y) * scale, 114.1, delta=.2)  # Punta della piuma.
        self.assertGreater(630 - 44 - 490, 90)

    def test_registro_appoggiato_senza_ostacoli(self):
        self.assertIn("43.f, D / 2 - 170, MzPianoBanco), FVector(1.f)", desk)
        self.assertIn("FRotator(0, 170.f, 0)", desk)
        piano = self.models["RegistrationDesk"][2]
        libro = points(self.models["Ledger"][2])
        self.assertAlmostEqual(min(y for x, y, z in libro), 0, places=3)
        # Facce orizzontali ampie del piano, escludendo accessori e sottopiano.
        quote = []
        for tri in piano["M_OakPolished"]:
            (x, y, z), (u, v, w), (r, s, t) = tri
            area = abs((x-u)*(z-t) - (x-r)*(z-w)) / 2
            if area > 1500 and min(y, v, s) > 102:
                quote.extend([y, v, s])
        self.assertGreaterEqual(len(quote), 12)
        self.assertGreater(134 * .85 - max(quote) * scale, 24)
        self.assertGreaterEqual(height, max(quote) * scale)
        self.assertLess(height - min(quote) * scale, .3)
        # Proiezione conservativa del libro sul banco destro, inclusa la ceralacca.
        a = math.radians(180 - 170)
        c, s = math.cos(a), math.sin(a)
        dx = max(abs(x)*c + abs(z)*s for x, y, z in libro)
        dz = max(abs(z)*c + abs(x)*s for x, y, z in libro) / 1.1
        self.assertLess(121 - 43 + dx, 111)
        self.assertLess(dz, 39)
        for mat, triangles in piano.items():
            for tri in triangles:
                xs, ys, zs = zip(*tri)
                if max(ys)*scale <= height or min(zs) > dz or max(zs) < -dz:
                    continue
                for centro in (121-43, 43-121):
                    self.assertTrue(max(xs) < centro-dx or min(xs) > centro+dx, mat)

    def test_letto_solo_a_casa(self):
        self.assertEqual(room.count('Ph(TEXT("old_bed_frame")'), 1)
        self.assertIn('if (Kind == TEXT("casa_mia")) { Ph(TEXT("old_bed_frame"), FVector(-Hw + 140, Hd - 130, 0), 0.f, 1.f, true)', room)
        self.assertIn('if (!M && FCString::Strcmp(Id, TEXT("old_bed_frame")) == 0)', room)
        self.assertIn('Interactables.Add({Bed, TEXT("letto")', room)
        self.assertIn('SaveGame(TEXT("letto"))', src)
        self.assertNotIn("RecruitBed", desk)
        _, y, _ = zip(*points(self.models["RecruitBed"][2]))
        self.assertAlmostEqual(min(y), 0, places=3)
        self.assertAlmostEqual(max(y), 95, places=2)

    def test_pacchetti_materiali_e_texture(self):
        for key, (folder, asset, faces) in self.models.items():
            path = "/Game/Eidolon/Modelli/" + folder.name + "/"
            self.assertIn(path + folder.name + "." + folder.name, room)
            self.assertIn(b"CollisionPrims\x00\x02\x00\x00\x001\x00", asset)
            self.assertEqual(len(faces), {"RegistrationDesk": 6, "Ledger": 3, "RecruitBed": 4}[key])
            for mat in faces:
                self.assertIn((path + mat).encode(), asset, mat)
                package = (folder / (mat + ".uasset")).read_bytes()
                for suffix in ("BC", "N", "ORM"):
                    tex = "T_" + mat[2:] + "_" + suffix
                    self.assertIn((path + tex).encode(), package, tex)
                    with (folder / (tex + ".uasset")).open("rb") as f:
                        self.assertEqual(f.read(4), bytes.fromhex("c1832a9e"))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
