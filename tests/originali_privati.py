"""Prove su file sintetici. Eseguire con Python 3.11 o successivo."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
from conserva_originali import conserve, distinct_pairs


class PrivateFiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / 'sorgente'
        self.dst = self.root / 'consegna'
        self.key = 'Content_Raw/Audio/voce.wav'
        self.file = self.source / self.key
        self.file.parent.mkdir(parents=True)
        self.file.write_bytes(b'prova')
        self.sha = hashlib.sha256(b'prova').hexdigest()
        self.index = {self.key: self.sha}

    def run_copy(self, verify=False):
        return conserve(self.source, self.dst, self.index, verify)

    def test_roundtrip(self):
        self.assertEqual(self.run_copy(), (1, 1))
        self.assertEqual(self.run_copy(), (1, 0))
        self.assertEqual(self.run_copy(True), (1, 0))
        self.assertEqual((self.dst / self.key).read_bytes(), self.file.read_bytes())

    def test_verify_does_not_copy(self):
        with self.assertRaises(FileNotFoundError):
            self.run_copy(True)
        self.assertFalse(self.dst.exists())

    def test_source_changed(self):
        self.file.write_bytes(b'variante')
        with self.assertRaises(RuntimeError):
            self.run_copy()
        self.assertFalse(self.dst.exists())

    def test_conflict(self):
        self.run_copy()
        dest = self.dst / self.key
        dest.write_bytes(b'precedente')
        with self.assertRaises(RuntimeError):
            self.run_copy()
        self.assertEqual(dest.read_bytes(), b'precedente')

    def test_private_only(self):
        (self.dst / '.git').mkdir(parents=True)
        with self.assertRaises(ValueError):
            self.run_copy()

    def test_bad_path(self):
        for path in ('../escape', 'Content_Raw/../c', 'Content_Raw/C:/d',
                     'Content_Raw//o', 'Content_Raw/x:ads', 'Content_Raw/q\\r', 'Content/oggetto'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                conserve(self.source, self.dst, {path: self.sha})
        self.assertFalse(self.dst.exists())

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            distinct_pairs([(self.key, self.sha)] * 2)
        with self.assertRaises(ValueError):
            conserve(self.source, self.dst, {self.key: self.sha, self.key.upper(): self.sha})

    def test_nested_target(self):
        with self.assertRaises(ValueError):
            conserve(self.source, self.source / 'copia', self.index)


if __name__ == '__main__':
    unittest.main()
