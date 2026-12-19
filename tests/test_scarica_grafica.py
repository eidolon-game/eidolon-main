import io
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
import scarica_grafica as app


class Scambio(unittest.TestCase):
    def setUp(self):
        z = io.BytesIO()
        with zipfile.ZipFile(z, 'w') as archive:
            archive.writestr('prova.txt',b'prova')
        self.content = z.getvalue()
        self.sha = hashlib.sha256(self.content).hexdigest()
        self.info = dict(name='file.zip', size=len(self.content), digest='sha256:'+self.sha,
                         state='uploaded', id=11)

    def download(self, path, data):
        with patch.object(app,'apri',side_effect=[io.BytesIO(json.dumps(self.info).encode()),io.BytesIO(data)]) as m:
            receipt = app.scarica(11,self.sha,len(self.content),path)
            return receipt, m.call_count

    def test_deposito_nel_progetto_rifiutato_prima_della_rete(self):
        with patch.object(app, 'apri') as richiesta:
            with self.assertRaisesRegex(ValueError, 'deposito esterno'):
                app.scarica(11, self.sha, len(self.content), app.PROGETTO / 'Saved')
            richiesta.assert_not_called()

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p,n = self.download(d,self.content)
            self.assertEqual(n,2)
            self.assertEqual(json.loads(p.read_bytes())['sha256'],self.sha)
            self.assertEqual(self.download(d,b''),(p,1))

    def test_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            for data in (b'',self.content+b'!',self.content[:-1]+b'!'):
                with self.assertRaises(ValueError):
                    self.download(d,data)
            self.info['size'] += 1
            with self.assertRaises(ValueError):
                self.download(d,self.content)
            self.assertFalse(list(Path(d).iterdir()))

    def test_redirect(self):
        for url in ('https://githubusercontent.com.example.net/data','http://objects.githubusercontent.com/'):
            with self.assertRaises(ValueError):
                app.apri(url,'application/octet-stream',False)


if __name__=='__main__':
    unittest.main()
