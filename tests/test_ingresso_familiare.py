from pathlib import Path
import unittest

root = Path(__file__).resolve().parents[1] / 'Source/LaGola'
def fonte(file):
    return (root / file).read_text(encoding="utf-8-sig")

villaggio = fonte("GolaFinale.cpp").split("case 2: {   // IL VILLAGGIO")[1].split("case 3:")[0]
famiglia = fonte("GolaFamigliaFinale.inl")

class Servo(unittest.TestCase):
    def test_creazione_effettiva(self):
        ultimi = ['GolaVarchiServi(', 'SpawnActorDeferred<AGolaFoe>', 'DontSpawnIfColliding',
                  'F->Init(', 'F->Indole = 0', 'F->bRinforziFatti = true', 'F->LastKnown = P->GetActorLocation()',
                  'F->Suspicion = 1.f', 'F->FinishSpawning(Uscita)', 'if (!IsValid(F)',
                  'GolaRiscontroServo(F, Uscita, bCasa)', 'Flags.Add(TEXT("fam_servi"))',
                  'FinServi.Add(F)', 'if (bCasa) ++FinServiTot']
        ordine = [villaggio.index(x) for x in ultimi]
        self.assertEqual(ordine, sorted(ordine))
        self.assertEqual(villaggio.count('SpawnActorDeferred'), 1)
        self.assertNotIn("FRand",villaggio)
        self.assertIn("FinOndaT = .50f",fonte("GolaFinale.cpp"))
        self.assertIn("1.5f : .35f",villaggio)

    def test_ondate(self):
        self.assertIn('FMath::Min3(4, Restano - Vivi, 14 - Vivi)',villaggio)
        self.assertIn('Creati >= N || Vivi >= 14',villaggio)
        self.assertIn('if (bMzCasa) MzOndata(10, true)',villaggio)
        for rimasti in range(32):
            for vivi in range(min(rimasti,14)+1):
                for accessi in range(11):
                    n = min(4,rimasti-vivi,14-vivi)
                    normali = min(accessi,n)
                    casa = min(accessi,14-vivi-normali)
                    self.assertLessEqual(vivi+normali+casa,14)
                    self.assertEqual((rimasti+casa)-(vivi+normali+casa),rimasti-vivi-normali)

    def test_genitore(self):
        self.assertIn('Strage(GM) ? Padre : Madre',famiglia)
        self.assertIn('AlFondo == EGenitore::Isaia && GM->Flags.Contains(TEXT("fam_morta_mamma"))) return EGenitore::Eva',famiglia)
        self.assertIn('AlFondo == EGenitore::Eva && GM->Flags.Contains(TEXT("fam_morto_papa"))) return EGenitore::Isaia',famiglia)
        self.assertIn('GM->Flags.Contains(TEXT("fam_servi"))',famiglia)
        for nome, corpo in [('Isaia, servo di Abel',1), ('Eva, serva di Abel',2)]:
            self.assertIn(nome,villaggio)
            self.assertIn(f'TEXT("{nome}"),TEXT("Cittadino_{corpo}")',fonte("GolaFoe.cpp"))
        self.assertNotIn("Mira",villaggio)
        self.assertIn("FinUccisi >= FinServiTot && !bMzAttendi",villaggio)

if __name__ == "__main__":
    unittest.main()
