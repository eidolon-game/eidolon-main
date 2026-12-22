"""Casi reali per Prima Discesa e piani di compilazione minimi in cartella temporanea."""
import copy
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "qa_win64"))
import riuso_kit as kit


def sample(overlap=False):
    offset = 2 if overlap else 4
    doc = {
        "buffers": [{"byteLength": 8}],
        "bufferViews": [{"buffer": 0, "byteLength": 4},
                        {"buffer": 0, "byteOffset": offset, "byteLength": 4}],
        "images": [{"bufferView": 0}, {"bufferView": 1}],
    }
    text = json.dumps(doc).encode()
    text += b" " * (-len(text) % 4)
    header = struct.pack("<4s4I", b"glTF", 2, 36 + len(text), len(text), 0x4E4F534A)
    return header + text + struct.pack("<I4s", 8, b"BIN\0") + b"12345678"


class Images(unittest.TestCase):
    def test_reference(self):
        report = kit.image_report(kit.sources())
        self.assertEqual((8, 62, 23), (report["glb_identici"], report["immagini"],
                                       report["distinte"]))
        self.assertEqual(48318464, report["byte_originali"])
        self.assertEqual(36012458, report["byte_con_indice"])
        self.assertEqual("7232dce903fab8f54e5334e93602c928a83ee996468652dd26130a7d454a7cda",
                         report["sha256_archivio_in_ram"])

    def test_order_and_identity(self):
        files = {"b.glb": sample(), "a.glb": sample()}
        data, _ = kit.pack(files)
        self.assertEqual(data, kit.pack(dict(reversed(list(files.items()))))[0])
        self.assertEqual(2, kit.verify(data, files))
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            self.assertEqual(2, sum(name.startswith("i/") for name in archive.namelist()))

    def test_invalid_binary(self):
        for data in (b"", sample()[:-1], sample(True), b"gltF" + sample()[4:]):
            with self.subTest(length=len(data)), self.assertRaises(ValueError):
                kit.segments(data)

    def test_modified_bytes_or_missing(self):
        files = {"a.glb": sample()}
        data, _ = kit.pack(files)
        for replacement in (None, b"0000"):
            stream = io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(data)) as archives, zipfile.ZipFile(stream, "w") as out:
                for key in archives.namelist():
                    blob = replacement if key.startswith("i/") else archives.read(key)
                    if blob is not None:
                        out.writestr(key, blob)
            with self.assertRaises((ValueError, KeyError)):
                kit.verify(stream.getvalue(), files)

    def test_omitted_model(self):
        data, _ = kit.pack({"a": sample()})
        with self.assertRaises(ValueError):
            kit.verify(data, {"a": sample(), "b": sample()})


class Facades(unittest.TestCase):
    def test_catalogue(self):
        report = kit.facade_report()
        self.assertEqual((30, 30, 240), (report["facciate"], report["diverse"],
                                         report["posizioni"]))
        self.assertEqual(85, report["revisione_finestra"])
        self.assertEqual(30, report["facciate_con_finestra"])
        self.assertEqual(29, report["facciate_invariate"])
        self.assertEqual(1, report["sostituzione_locale"])

    def test_every_house(self):
        for number in range(30):
            grid = kit.facade(number)
            changed = kit.change_window(grid)
            self.assertEqual(1, sum(x != y for x, y in zip(grid, changed)))
            self.assertEqual(grid, kit.change_window(changed))

    def test_invalid(self):
        for grid in ([5] * 8, [0] * 8, [2, 5, 0, 0, 0, 5, 0, 0],
                     [2, 5, 0, 0, 0, 0, 0, 0], [2, 5, 0, 0, 0, 2, 0, 6], []):
            with self.subTest(grid=grid), self.assertRaises(ValueError):
                kit.checked(grid)

    def test_overlap(self):
        with self.assertRaises(ValueError):
            kit.placements([(0, kit.facade(0)), (0, kit.facade(1))])


class Dependencies(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)

    def write(self, entry, source, paths):
        data = {"Data": {"Source": source, "Includes": paths}}
        (self.directory / (entry + ".dep.json")).write_text(json.dumps(data), encoding="utf-8")

    def test_scoped(self):
        self.write("one", "a.cpp", ["root/Source/Eidolon/Foo.h", r"root\Source\Eidolon\foo.h",
                                    "root/Source/Altro/Foo.h", "root/Source/Eidolon/Dir/A.hpp"])
        self.write("two", "b.cpp", ["proj/Source/Eidolon/Foo.h"])
        self.assertEqual({"unita": 2, "intestazioni_piu_usate": {"foo.h": 2, "dir/a.hpp": 1}},
                         kit.header_counts(self.directory))

    def test_ambiguous_source(self):
        self.write("one", "a.cpp", ["root/Source/Eidolon/B.h"])
        self.write("two", "A.cpp", ["root/Source/Eidolon/B.h"])
        with self.assertRaises(ValueError):
            kit.header_counts(self.directory)

    def test_empty(self):
        with self.assertRaises(ValueError):
            kit.header_counts(self.directory)


class Build(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.first = Path(tmp.name) / "old.json"
        self.last = Path(tmp.name) / "new.json"
        self.receipt = Path(tmp.name) / "Passo0.process.json"
        self.actions = [
            {"Id": i, "Type": "Compile", "StatusDescription": source,
             "WorkingDirectory": "project", "CommandPath": "cl.exe",
             "CommandArguments": "@" + source + ".rsp", "CommandVersion": "1",
             "ResponseFileContents": ["A"], "ProducedItems": [source + ".obj"]}
            for i, source in enumerate(("SharedPCH.Test.cpp", "B.cpp"))]
        self.remaining = [dict(copy.deepcopy(self.actions[1]), Id=0)]
        self.first.write_text(json.dumps({"Actions": self.actions}), encoding="utf-8")
        self.save()

    def save(self, **overrides):
        data = {"fase": "Passo0", "codice": 0, "arresto": "", "secondi": 119.043}
        data.update(overrides)
        self.receipt.write_text(json.dumps(data), encoding="utf-8")

    def compare(self):
        self.last.write_text(json.dumps({"Actions": self.remaining}), encoding="utf-8")
        return kit.compare(self.first, self.last)

    def test_renumbered(self):
        report = self.compare()
        self.assertEqual(1, report["riuscite_nel_primo"])
        self.assertEqual(119.043, report["di_cui_pch"])

    def test_failed_or_cancelled(self):
        for values in ({"codice": 1}, {"arresto": "risorse"}):
            self.save(**values)
            self.assertEqual(1, self.compare()["non_riuscite"])
            self.assertEqual(0, self.compare()["secondi_precedenti"])

    def test_missing(self):
        self.receipt.unlink()
        self.assertEqual(1, self.compare()["senza_ricevuta"])
        self.assertEqual(0, self.compare()["riuscite_nel_primo"])

    def test_bad_receipt(self):
        for values in ({"codice": False}, {"fase": "Passo2"}, {"secondi": -1},
                       {"secondi": float("inf")}, {"secondi": float("nan")}):
            self.save(**values)
            with self.assertRaises(ValueError):
                self.compare()

    def test_different_plan(self):
        for key in ("CommandVersion", "CommandPath", "CommandArguments",
                    "ResponseFileContents", "ProducedItems", "WorkingDirectory"):
            value = self.remaining[0][key]
            self.remaining[0][key] = ["other"] if isinstance(value, list) else "other"
            with self.subTest(field=key), self.assertRaises(ValueError):
                self.compare()
            self.remaining[0][key] = value

    def test_repeated_output(self):
        self.remaining.append(dict(copy.deepcopy(self.remaining[0]), Id=1))
        with self.assertRaises(ValueError):
            self.compare()


if __name__ == "__main__":
    unittest.main()
