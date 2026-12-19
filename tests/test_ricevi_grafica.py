"""Prove offline del ricevitore con ZIP sintetici, senza asset di progetto."""
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
import ricevi_grafica as grafica


def archivio(*nomi, metodo=zipfile.ZIP_STORED, dati=b'abc'):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', compression=metodo) as z:
        for nome in nomi:
            z.writestr(nome, b'' if isinstance(nome, str) and nome.endswith('/') else dati)
    return stream.getvalue()


def sha(dati):
    return hashlib.sha256(dati).hexdigest()


class Verifica(unittest.TestCase):
    def respingi(self, dati):
        with self.assertRaises((ValueError, zipfile.BadZipFile)):
            grafica.inventario(io.BytesIO(dati), sha(dati), len(dati), 123)

    def test_percorsi(self):
        for nome in ('../x', 'a/../x', './x', '/x', '//host/x', 'a//x', r'C:\x',
                     'x:flusso', 'x.', 'x ', 'a /x', 'NUL.TXT', 'con .txt', 'lPt²/a',
                     'CoM1', 'AUX', 'x|y', 'x*', '?', 'a\x02', 'x' * 256):
            with self.subTest(nome=nome):
                self.respingi(archivio(nome))
        # ZipInfo normalizza i separatori in scrittura su Windows.
        self.respingi(archivio('a-b').replace(b'a-b', b'a\\b'))
        self.respingi(archivio('x-y').replace(b'x-y', b'x\0y'))

    def test_collisioni(self):
        for nomi in [('A/x', 'a/X'), ('a', 'A/x'), ('a/x', 'a'), ('a/', 'A'),
                     ('è', 'e\u0300')]:
            with self.subTest(nomi=nomi):
                self.respingi(archivio(*nomi))

    def test_link_e_dispositivi(self):
        for attributi in (stat.S_IFLNK << 16, stat.S_IFIFO << 16, 0x400, 0x10):
            voce = zipfile.ZipInfo('link')
            voce.external_attr = attributi
            self.respingi(archivio(voce))

    def test_integrita(self):
        dati = archivio('nome')
        self.respingi(dati.replace(b'abc', b'abx'))
        self.respingi(dati[:-9])
        # Il CRC di una voce vuota non deve nascondere altri dati compressi.
        falso = bytearray(archivio('a', metodo=zipfile.ZIP_DEFLATED))
        indice = falso.index(b'PK\x01\x02')
        for offset in (14, 22, indice + 16, indice + 24):
            falso[offset:offset + 4] = bytes(4)
        self.respingi(falso)
        self.respingi(b'non zip')
        self.respingi(archivio('vuoto/'))
        with self.assertRaises(ValueError):
            grafica.inventario(io.BytesIO(dati), 'f' * 64, len(dati), 123)

    def test_limiti(self):
        self.respingi(archivio('x', metodo=zipfile.ZIP_DEFLATED, dati=b'0' * 100000))
        for limite, valore in [('MAX_VOCI', 1), ('MAX_FILE', 2), ('MAX_TOTALE', 5)]:
            with patch.object(grafica, limite, valore):
                self.respingi(archivio('a', 'b'))

    def test_metadati_obbligatori(self):
        for firma, misura, codice in [('x', 1, 123), ('a' * 64, 0, 123), ('b' * 64, 1, -1),
                                       ('a' * 64, 1, '123'), ('a' * 64, grafica.MAX_ZIP + 1, 123)]:
            with self.assertRaisesRegex(ValueError, 'ID asset'):
                grafica.ricevi('assente', firma, misura, codice, 'deposito')


@unittest.skipIf(os.name == 'nt' and grafica.PROGETTO.drive.upper() != 'D:', 'Serve un clone su D')
class Deposito(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Solo copie sintetiche in una nuova cartella esterna al clone, nessuna pulizia distruttiva.
        base = grafica.PROGETTO.parent if os.name == 'nt' else None
        cls.root = Path(tempfile.mkdtemp(prefix='test-ricevi-', dir=base))
        cls.sorgente = cls.root / 'prova.zip'
        cls.dati = archivio('Modelli/', 'Modelli/a.glb', 'b.png', metodo=zipfile.ZIP_DEFLATED)
        cls.sorgente.write_bytes(cls.dati)

    def setUp(self):
        self.deposito = self.root / self._testMethodName
        self.cartella = self.deposito / sha(self.dati)
        self.copia = self.cartella / 'pacchetto.zip'

    def ricevi(self, codice=123):
        return grafica.ricevi(self.sorgente, sha(self.dati).upper(), len(self.dati), codice, self.deposito)

    def test_ricevuta_idempotente(self):
        ricevuta = self.ricevi()
        rapporto = json.loads(ricevuta.read_text(encoding='utf-8'))
        self.assertEqual(rapporto['asset_id'], 123)
        self.assertEqual(rapporto['riepilogo'], {'numero_file': 2, 'bytes_espansi': 6})
        self.assertEqual(rapporto['file'], [
            {'percorso': nome, 'bytes': 3, 'sha256': sha(b'abc')} for nome in ('Modelli/a.glb', 'b.png')])
        self.assertEqual(self.copia.read_bytes(), self.dati)
        self.assertEqual(set(self.cartella.iterdir()), {ricevuta, self.copia})
        with patch.object(grafica, 'pubblica', side_effect=AssertionError('Riscrittura')):
            self.assertEqual(self.ricevi(), ricevuta)
        self.assertNotEqual(self.ricevi(456), ricevuta)

    def test_conflitti(self):
        self.cartella.mkdir(parents=True)
        for path in (self.copia, self.cartella / 'ricevuta-123.json'):
            path.write_bytes(b'locale')
            with self.assertRaises(ValueError):
                self.ricevi()
            self.assertEqual(path.read_bytes(), b'locale')

    def test_nessuna_copia_invalida(self):
        for atteso, misura in [('a' * 64, len(self.dati)), (sha(self.dati), len(self.dati) + 1)]:
            with self.assertRaises(ValueError):
                grafica.ricevi(self.sorgente, atteso, misura, 123, self.deposito)
        self.assertFalse(self.deposito.exists())
        with self.assertRaisesRegex(ValueError, 'esterno'):
            grafica.ricevi(self.sorgente, sha(self.dati), len(self.dati), 123, grafica.PROGETTO)


if __name__ == '__main__':
    unittest.main()
