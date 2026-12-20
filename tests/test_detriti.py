"""Contratto del registro dei corpi fisici e dei rispettivi rivestimenti."""
import runpy
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
verifica = runpy.run_path(str(root / 'Tools/verifica_cripte14.py'))['verifica']

def campione():
    righe = []
    for i in range(12):
        forma = 'Cube' if i < 8 else 'Sphere'
        righe += [f'[CRIPTE14] origine id={i} forma={forma}',
                  f'[CRIPTE14] id={i} forma={forma} prop=1 fisica=1 radice_visibile=0 figlio=SM_RockfallA in_campo=1 pixel=6,7']
    righe.append('[CRIPTE14] atelier_31 vista=960x540 detriti=12 scoperti=0')
    return '\n'.join(righe)

class Detriti(unittest.TestCase):
    def test_isolamento(self):
        codice = (root/'Source/LaGola/GolaRocceAiCubi.cpp').read_text(encoding="utf-8-sig")
        for testo in ('Piano >= 1 && Piano <= 10','ActorHasTag(TEXT("prop"))','ECC_PhysicsBody',
                      'Vista->SetupAttachment(Corpo)','Vista->BodyInstance.bAutoWeld = false',
                      'Vista->SetCollisionEnabled(ECollisionEnabled::NoCollision)',
                      'Corpo->SetVisibility(false, false)'):
            self.assertIn(testo, codice)
        self.assertNotIn('Corpo->SetSimulatePhysics',codice)

    def test_corrispondenza(self):
        self.assertEqual(len(verifica(campione())),12)

    def test_rifiuta_ambiguita(self):
        for vecchio,nuovo in (('id=2 ','id=3 '),('fisica=1','fisica=0'),('radice_visibile=0','radice_visibile=1'),
                              ('forma=Cube','forma=Sphere'),('figlio=SM_Rockfall','figlio=Cube'),('detriti=12','detriti=10')):
            with self.subTest(vecchio), self.assertRaises(ValueError):
                verifica(campione().replace(vecchio,nuovo,1))

if __name__ == '__main__':
    unittest.main()
