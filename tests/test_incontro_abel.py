"""Invarianti dei sorgenti e distanze sul piano. Per la visibilità serve il giro in Unreal."""
from pathlib import Path
import math
import re
import unittest

SRC = Path(__file__).resolve().parents[1] / 'Source' / 'LaGola'


def leggi(nome):
    return (SRC / nome).read_text(encoding="utf-8-sig")


class Incontro(unittest.TestCase):
    def test_asset_dopo_il_ritorno(self):
        stagno = leggi('GolaStagno.cpp').split('void GolaStagnoCostruisci(', 1)[1]
        for risorsa in ('Disco', 'Cubo', 'MAcqua'):
            assegnazioni = [r for r in stagno.splitlines() if f'* {risorsa} = LoadObject<' in r]
            self.assertEqual(len(assegnazioni), 1)
            self.assertNotIn('static', assegnazioni[0])
        ordine = ('IsValid(W)', 'W->GetWorldSettings()', 'IsValid(Outer)', 'IsValid(Disco) && IsValid(MAcqua)',
                  '::Create(MAcqua, Outer)', 'if (IsValid(MStagno))', 'M->SetVectorParameterValue', 'Pezzo(Disco')
        pos = [stagno.index(t) for t in ordine]
        self.assertEqual(pos, sorted(pos))
        self.assertNotIn('return;', stagno[pos[3]:stagno.index('FRandomStream R')])

    def test_punto_di_partenza(self):
        fondo = leggi('GolaFinale.cpp').split('void AGolaGameMode::EnterFinale()', 1)[1]
        def punto(nome):
            match = re.search(nome + r' = GOF \+ FVector\(([^)]+)\)', fondo)
            return tuple(map(float, match[1].split(',')))
        x, y, z = punto('MzIngresso')
        a, b, _ = punto('MzDuello')
        self.assertEqual((x, y, z), (-1140, -1220, 120))
        self.assertEqual(math.hypot(a-x, b-y), 1900)
        self.assertIn('FinaleAbel(MzDuello, false)', fondo)
        self.assertIn('SetControlRotation(FRotator(-6.5, MzYaw, 0.))', fondo)
        # Il braccio da 470 cm e lo scostamento laterale restano dentro la parete.
        self.assertLess(math.hypot(x, y) + 470 + 115 + 210, 2850)
        self.assertIn('GolaMiraFondo(this, GOF + FVector(350.f, 470.f, 0.f)', fondo)

    def test_foto_precedono_azioni(self):
        prova = leggi('GolaProvaCuore83.inl').split('bool Avanzamento(', 1)[1]
        self.assertIn('if (!Foto || GolaFotoVarnRichiesta(GM, Indice)) return true;', prova)
        self.assertIn('if (Attesa > 12.f) Errore = Motivo;', prova)
        self.assertIn('Nessun Servo comparso', prova)
        for fase, indice, azione in [(1, 0, 'GM->FinAbel->HP ='), (3, 1, 'Colpisci(F,'), (6, 13, 'Avanti(7)')]:
            blocco = prova.split(f'case {fase}:', 1)[1].split(f'case {fase+1}:', 1)[0]
            self.assertLess(blocco.index(f'if (!MzScatto({indice},'), blocco.index(azione))
        self.assertNotIn('MzScatto', leggi('GolaFinale.cpp'))

    def test_ramo_non_fotografico(self):
        foto = leggi('GolaFotoVarn.cpp').split('void GolaFotoVarn(', 1)[1]
        self.assertIn('TEXT("collaudo")', foto)
        self.assertIn('TEXT("fotovarn")', foto)
        self.assertLess(foto.index('if (!bAbilitata) return;'), foto.index('OnHUDPostRender.AddStatic'))
        self.assertNotIn('RequestScreenshot', leggi('GolaProvaCuore83.inl'))


if __name__ == '__main__':
    unittest.main()
