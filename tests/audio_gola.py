"""Verifica senza Editor del manifesto audio. I WAV privati non sono in Git."""
import importlib.util
import json
import hashlib
import os
from pathlib import Path
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "Content/Python/gola_unione_audio.py"
SPEC = importlib.util.spec_from_file_location("audio_gola", SOURCE)
audio = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audio)


class AudioGola(unittest.TestCase):
    def test_hash_stream(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "audio.wav"
            data = bytes(range(256)) * 8192 + b"fine"
            path.write_bytes(data)
            self.assertEqual(audio.digest_file(path), hashlib.sha256(data).hexdigest())

    def test_bad_index(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            index = path / "test.json"
            for group, (count, _) in audio.GROUPS.items():
                with self.subTest(group=group):
                    entries = {f"Content_Raw/{group}/S_{i}.wav": "0"*64 for i in range(count)}
                    index.write_text(json.dumps(entries), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Indice non riconosciuto"):
                        audio.source_list(path, index, group)

    @unittest.skipUnless(os.getenv("GOLA_ORIGINALI") and os.getenv("GOLA_INDICE_ORIGINALI"),
                         "Richiede gli originali privati e l'indice")
    def test_originals(self):
        raw = Path(os.environ["GOLA_ORIGINALI"])
        index = Path(os.environ["GOLA_INDICE_ORIGINALI"])
        rows = [r for g in audio.GROUPS for r in audio.source_list(raw, index, g)]
        self.assertEqual(len(set(dest.casefold() for _, dest, *_ in rows)), 1134)
        self.assertEqual(sum(loop for *_, loop in rows), 64)
        self.assertEqual(sum("/Voci/" in dest for _, dest, *_ in rows), 1051)
        self.assertTrue(all(dest.startswith("/Game/LaGola/") for _, dest, *_ in rows))


if __name__ == "__main__":
    unittest.main()
