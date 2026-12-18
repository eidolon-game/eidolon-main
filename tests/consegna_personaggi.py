"""Prove sintetiche del ripristino dei personaggi, senza pacchetti privati."""
from pathlib import Path
import tempfile
import hashlib
import unittest
import json
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
import ripristina_consegna as delivery


class Personaggi(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.source = root / 'risorse'
        self.test = root / 'collaudo'
        self.index = root / 'indice.json'
        self.folder = 'Content/LaGola/NPC/Umani/'
        self.asset = self.folder + 'SK_Prova.uasset'
        self.src = self.source / self.asset
        self.dst = self.test / self.asset
        self.src.parent.mkdir(parents=True)
        self.src.write_bytes(b'corpo')
        self.index.write_text(json.dumps({self.asset: delivery.digest(self.src)}), encoding='utf-8')
        for change in (patch.object(delivery, 'ROOT', self.test),
                       patch.dict(delivery.PERSONAGGI, {delivery.digest(self.index): (self.folder, 1)})):
            change.start()
            self.addCleanup(change.stop)

    def test_idempotente(self):
        for _ in range(2):
            delivery.restore(self.source, self.index, personaggi=True)
        self.assertEqual(self.dst.read_bytes(), self.src.read_bytes())

    def test_conflitto(self):
        self.dst.parent.mkdir(parents=True)
        self.dst.write_bytes(b'locale')
        with self.assertRaises(RuntimeError):
            delivery.restore(self.source, self.index, personaggi=True)
        self.assertEqual(self.dst.read_bytes(), b'locale')

    def test_indice_estraneo(self):
        self.index.write_text('{}', encoding='utf-8')
        with self.assertRaises(ValueError):
            delivery.restore(self.source, self.index, personaggi=True)
        self.assertFalse(self.dst.exists())

    def test_sorgente_modificata(self):
        self.src.write_bytes(b'diverso')
        with self.assertRaises(RuntimeError):
            delivery.restore(self.source, self.index, personaggi=True)
        self.assertFalse(self.dst.exists())

    def test_mappa_e_dati_rimangono_obbligatori(self):
        for options in ({}, {'dati_gola': True}, {'dati_gola': True, 'personaggi': True}):
            with self.assertRaises(ValueError):
                delivery.restore(self.source, self.index, **options)
        self.assertFalse(self.dst.exists())


if __name__ == '__main__':
    unittest.main()
