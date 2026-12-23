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
    def test_distinct_pairs(self):
        for code,subject in [('208G','ValdrisRecruitSword.glb'),('216W','abyss_ossuary_tick')]:
            found=[r for r in self.rows if r['caso']==code]
            self.assertEqual(len(found),1)
            self.assertEqual(found[0]['asset'],subject)
            self.assertEqual(found[0]['esito'],m.BL)
            self.assertTrue(any(r['asset']==subject and r['esito'] in (m.BLOCK,m.TODO) for r in self.rows))

    def test_context_is_not_promotion(self):
        for case,studies in self.report['related_studies_only'].items():
            runtime=[r for r in self.rows if r['tipo']=='runtime' and r['caso']==case]
            self.assertEqual(len(runtime),1,case)
            self.assertIn(runtime[0]['esito'],[m.BLOCK,m.TODO])
            self.assertTrue(all(c in m.PACKS for c in studies))
        for case in ('208Q','236G','208F','208O','208R'):
            self.assertEqual(sum(r['caso']==case and r['esito']==m.BL for r in self.rows),1)

    def test_interrupted_actions(self):
        for case,required in [('Q.freno','208F'),('Q.indietro','208R'),('Q.ostacolo','208O'),('Abisso 2 · OssuaryTick','216P'),('Abisso 3 · LintelMantis','218P'),('Abisso 5 · MarrowRam','220P'),('Abisso 7 · MortarLeech','222P'),('Abisso 21 · MineBorer','224P')]:
            self.assertIn(required,self.report['related_studies_only'][case])
            self.assertTrue(any(r['caso']==case and r['esito']==m.BLOCK for r in self.rows))
        self.assertEqual({r['asset'] for r in self.rows if r['caso']=='216P' and r['esito']==m.BL},
                         {m.K,'abyss_ossuary_tick'})

        self.assertEqual({r['asset'] for r in self.rows if r['caso']=='218P' and r['esito']==m.BL},
                         {m.K,'abyss_lintel_mantis'})

        self.assertEqual({r['asset'] for r in self.rows if r['caso']=='220P' and r['esito']==m.BL},
                         {m.K,'abyss_marrow_ram'})

        self.assertEqual({r['asset'] for r in self.rows if r['caso']=='222P' and r['esito']==m.BL},
                         {m.K,'abyss_mortar_leech'})

        self.assertEqual({r['asset'] for r in self.rows if r['caso']=='224P' and r['esito']==m.BL},
                         {m.K,'abyss_mine_borer'})

    def test_bite_branches(self):
        for code in ('236E','240B','236D','236S'):
            rows=[r for r in self.rows if r['prova'].split()[:1]==[code]]
            self.assertEqual({r['asset'] for r in rows},{m.K,m.C})
            self.assertEqual(len(rows),2)
        for key in ('sconfitta','ferita','rincorsa'):
            runtime,=[r for r in self.rows if r['tipo']=='runtime' and r['caso']==key]
            self.assertEqual(runtime['esito'],m.BLOCK)

    def test_scene(self):
        for clip in ['Dodge','Hit','Light','Jump']:
            rows={r['caso']:r for r in self.rows if r['caso'].endswith('.'+clip)}
            self.assertEqual(rows['UE.'+clip]['esito'],m.BLOCK)
            self.assertEqual(rows['scena.'+clip]['esito'],m.BL)
            self.assertEqual(self.report['related_studies_only']['UE.'+clip],['208A'])
            self.assertNotEqual(rows['UE.'+clip]['fonte'],rows['scena.'+clip]['fonte'])

    def test_updated_sequences(self):
        for key,code in [('ripeti','208C'),('devia','208C'),('bersaglio','236M'),('varco.armato','214A'),('salto.corsa','212J'),('passo','226W'),('C','208E'),('DE','208D'),('FG','208B'),('J','208V'),('K','208V'),('L','208V'),('pesante','208P'),('risposta','234R'),('ferita.uscita','236E'),('zampa','236E'),('ferita.Q','240B'),('rincorsa','240B'),('sconfitta','236D'),('fine.morso','236D'),('sprint','230F'),('inversione','226I'),('passo.guardia','236S'),('passo.morso','236S')]:
            rec,=[r for r in self.rows if r['caso']=='locale.'+key]
            self.assertEqual(rec['esito'],m.BL)
            self.assertEqual(rec['prova'].split()[0],code)
            self.assertIn(code,sum(self.report['related_studies_only'].values(),[]))
        self.assertIn('489/490',next(r['limite_o_prossimo_test'] for r in self.rows if r['caso']=='uscita' and r['tipo']=='runtime'))
        self.assertIn(m.S['scene']['testComponent'],self.report['sources'].values())
    def test_casa(self):
        for key in ('208D','208B','208V'):
            p = m.PACKS[key]
            checks = json.loads(m.git('show',p['sha']+':'+p['source'].replace('studio.blend','proof/checks.json')))
            self.assertEqual(len(checks['mesh']),9 if key=='208V' else 4)
            self.assertTrue(all(not rec['intersections'] for rec in checks['mesh'].values()))
            if key=='208B':
                self.assertEqual(checks['total_camera_rays'],1008)
                self.assertFalse(checks['camera_rays']['Testata']['93']['offset_cm']['45']['center'])
            if key=='208V':
                self.assertEqual(len(checks['replay']),6)
                self.assertEqual(checks['detail_visible_of_27']['near0.15'],27)
                self.assertEqual(checks['detail_visible_of_27']['art'],21)
                self.assertTrue(all(not rec['0.15']['miss'] for rec in checks['reading'].values()))
    def test_damage(self):
        for key in ('208P','234R'):
            p = m.PACKS[key]
            checks = json.loads(m.git('show',p['sha']+':'+p['source'].replace('studio.blend','proof/checks.json')))
            if key=='208P':
                self.assertEqual(len([v for k,v in checks['contact'].items() if k.startswith('B') and v['gap_mm'] is not None]),5)
                self.assertEqual(checks['isolated_cpp']['first_repeat_tick'],{'30':29,'60':58,'120':115})
            else:
                self.assertEqual(len(checks['cpp']),30)
                self.assertEqual(checks['regression']['Letale']['disappearance_B'],78)
                self.assertEqual(sum(r['at']==97 for r in checks['contact'].values()),5)
                self.assertTrue(all(not r['pairs'] for r in checks['contact'].values()))
    def test_moving_pairs(self):
        for key,actor,case in [('216M','abyss_ossuary_tick','Abisso 2 · OssuaryTick'),
                               ('220R','abyss_marrow_ram','Abisso 5 · MarrowRam')]:
            pack=m.PACKS[key]
            rows=[r for r in self.rows if r['prova'].split()[:1]==[key]]
            self.assertEqual(len(rows),2)
            self.assertEqual({r['asset'] for r in rows},{m.K,actor})
            self.assertIn(key,self.report['related_studies_only'][case])
            report=json.loads(m.git('show',pack['sha']+':'+pack['source'].replace('studio.blend','proof/checks.json')))
            self.assertEqual(len(report['cases']),4)
            if key=='216M':
                self.assertEqual(sum(r['A']['hits'] for r in report['cases'].values()),277)
                self.assertFalse(any(r['B']['hits'] for r in report['cases'].values()))
                self.assertGreater(report['cases']['Passaggio']['B']['bound_mm'],157)
                self.assertTrue(all(v['B']['contact_cm_s'][1]>120 for n,v in report['cases'].items() if n!='Passaggio'))
            else:
                self.assertEqual(report['earlier_release']['count'],65)
                self.assertTrue(all(not r['contact']['hit_frames'] and not r['joints']['shoulder'] for r in report['cases'].values()))
                self.assertEqual(len(report['contract']['simulated']),33)
        groups=list(self.report['summary']['by_sequence'].values())
        self.assertCountEqual([code for g in groups for code in g['packages']],list(m.PACKS))
        self.assertEqual(sum(g['cases'] for g in groups),sum(r['esito']==m.BL for r in self.rows))

    def test_close(self):
        pack=m.PACKS['234C']
        src=pack['source'].replace('studio.blend','proof/checks.json')
        report=json.loads(m.git('show',pack['sha']+':'+src))
        self.assertEqual(report['baseline'],m.PACKS['234R']['sha256'])
        self.assertEqual(set(report['cases']),{'Stretto','Sinistra','Destra','Rifiuto'})
        self.assertEqual(sum(len(d['A']['head']) for d in report['cases'].values()),58)
        self.assertFalse(any(d['B']['head'] or d['B']['between'] or d['contact']['pairs'] for d in report['cases'].values()))
        self.assertTrue(all(d['contact']['at']==97 for d in report['cases'].values()))
        self.assertIsNone(report['cases']['Rifiuto']['blade']['gap'])
        for case in ('leggero','impatto','vicino'):
            self.assertIn('234C',self.report['related_studies_only'][case])
    def test_stride(self):
        ref=m.PACKS['240F']
        data=json.loads(m.git('show',ref['sha']+':'+ref['source'].replace('studio.blend','proof/checks.json')))
        self.assertEqual(data['reference'],m.PACKS['240B']['sha256'])
        cases=list(data['cases'].values())
        self.assertEqual(sum(r['reference']['n'] for r in cases),562)
        self.assertEqual(sum(r['corrected']['instants'] for r in cases),3444)
        self.assertFalse(any(r['corrected']['n'] or r['delta']['kael'] or r['delta']['valdris'] for r in cases))
        self.assertTrue(all(r['stance_b']['slip_mm']<.125 and r['stance_b']['support']>=3 for r in cases))
        self.assertEqual(len(data['joins']),4)
        self.assertTrue(all(max(r['kael_at_146'],r['crawler_at_143'],r['blade_at_146'])<5e-6 for r in data['joins'].values()))
        self.assertIn('240F',self.report['related_studies_only']['rincorsa'])
    def test_corner_plate(self):
        def read(code):
            ref=m.PACKS[code]
            return json.loads(m.git('show',ref['sha']+':'+ref['source'].replace('studio.blend','proof/checks.json')))
        corner=read('240C')
        self.assertEqual(len(corner['cpp']),66)
        self.assertEqual(corner['no_warning_after_3s'],{'30':6,'60':13,'120':2})
        self.assertTrue(all(v['between']['slip_mm']<.028 and not v['pair']['self'] for v in corner['cases'].values()))
        self.assertGreater(corner['cases']['Pietra']['pair']['wall']['kael_bound_mm'],304)
        self.assertIn('240C',self.report['related_studies_only']['rincorsa'])
        plate=read('224C')
        self.assertEqual(plate['baseline'],m.PACKS['224P']['sha256'])
        cases=list(plate['cases'].values())
        self.assertEqual(sum(r['plate']['A'] for r in cases),1922)
        self.assertEqual(sum(r['plate']['samples'] for r in cases),3412)
        self.assertFalse(any(r['plate']['B'] or r['plate']['flips'] for r in cases))
        self.assertEqual(sum(r['touch']['frames'] for r in cases),2727)
        self.assertIn('224C',self.report['related_studies_only']['Abisso 21 · MineBorer'])
    def test_motion(self):
        def read(code):
            ref=m.PACKS[code]
            return json.loads(m.git('show',ref['sha']+':'+ref['source'].replace('studio.blend','proof/checks.json')))
        turn=read('226I')
        self.assertEqual(len(turn['tests']),8)
        self.assertTrue(all(not r['skin']['hits'] and r['B']['sole']['drift_mm']<.55 for r in turn['tests'].values()))
        self.assertEqual(turn['input']['scenarios'],144)
        sprint=read('230F')
        self.assertEqual(sprint['cpp']['cases'],48)
        self.assertTrue(all(r['B']['peak_tip_mm']<50 for r in sprint['clips'].values()))
        guard=read('236S')
        self.assertEqual(len(guard['cpp']),48)
        self.assertEqual(len(guard['cases']),4)
        self.assertTrue(all(not r['pairB']['pairs'] and not r['pairB']['self'] for r in guard['cases'].values()))
        self.assertGreater(guard['at_f97']['Fuori']['mm'],100)
        self.assertTrue(all(r['esito']==m.BLOCK for r in self.rows if r['tipo']=='runtime'))
    def test_evidence(self):
        used=set()
        for r in self.rows:
            status=r['esito']
            self.assertIn(status,m.STATES)
            if r['tipo']=='proposta':
                self.assertEqual(status,m.BLOCK)
            if status==m.BL:
                code=r['prova'].split()[0]
                used.add(code)
                proof=m.PACKS[code]
                self.assertIn(proof['checks'],r['prova'])
                self.assertEqual(proof['blend'],r['fonte'])
                self.assertEqual(len(proof['hashes']),7 if code=='208A' else 4)
                self.assertIn(proof['sha256'][:12],r['rig'])
            else:
                self.assertIn(status,[m.BLOCK,m.NA,m.TODO,'in lavorazione'])
                self.assertFalse(r['prova'])
        self.assertEqual(used,set(m.PACKS))
if __name__=='__main__':
    unittest.main()
