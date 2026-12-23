"""Rebuild from the pin set, including all binary digests. Run with Python 3."""
import csv
import io
import json
import unittest
import matrix as m

class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tsv,cls.json=m.generate()
        cls.rows=list(csv.DictReader(io.StringIO(cls.tsv),delimiter='\t'))
        cls.report=json.loads(cls.json)

    def test_committed_files(self):
        for file,expected in [('matrix.tsv',self.tsv),('evidence.json',self.json)]:
            self.assertEqual((m.H/file).read_bytes(),expected.encode(),file)
    def test_unique(self):
        keys=set()
        for r in self.rows:
            key=r['asset'],r['caso']
            self.assertNotIn(key,keys)
            keys.add(key)
            for x in r:
                if x!='prova':
                    self.assertTrue(r[x].strip(),(key,x))
                    self.assertFalse(set('\t\n\r')&set(r[x]),key)
    def test_coverage(self):
        expected={'scena':84,'piano':200,'specifica':81,'file':51,'impronta':147,'livello':47,
                  'regia':30,'profilo':13,'audio':62,'studio':13}
        for k,n in expected.items():
            self.assertEqual(self.report['summary']['types'][k],n,k)
        self.assertEqual(sum(r['caso'].startswith('anim.') for r in self.rows),22)
        self.assertEqual(sum(r['caso']=='bestiario' for r in self.rows),46)
        self.assertEqual(sum(' → ' in r['caso'] for r in self.rows if r['tipo']=='specifica'),63)
        self.assertEqual(len(m.S['reference']),17)
        self.assertEqual(len(m.PACKS),19+len(m.S['updates']))
    def test_evidence(self):
        used=set()
        for r in self.rows:
            status=r['esito']
            self.assertIn(status,m.STATES)
            if r['tipo']=='proposta':
                self.assertEqual(status,m.BLOCK)
            if status==m.BL:
                code=r['caso']
                used.add(code)
                proof=m.PACKS[code]
                self.assertIn(proof['checks'],r['prova'])
                self.assertEqual(proof['blend'],r['fonte'])
                self.assertEqual(len(proof['hashes']),4)
                self.assertIn(proof['sha256'][:12],r['rig'])
            else:
                self.assertIn(status,[m.BLOCK,m.NA,m.TODO,'in lavorazione'])
                self.assertFalse(r['prova'])
        self.assertEqual(used,set(m.PACKS))
if __name__=='__main__':
    unittest.main()
