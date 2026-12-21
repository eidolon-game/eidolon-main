"""LG-TRAMA-02-QA. Analisi statica di LaGola e confronto con oracolo_finali.

python -B tests/test_trama02_fasi_ripresa.py --root . -v
Non avvia UE, non compila e non legge partite o registri. Le segnalazioni
riguardano la struttura del sorgente e vanno riviste se cambia l'implementazione.
"""
import argparse
import importlib.util
import operator
from pathlib import Path
import re
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


def blocco(src, firma):
    p = src.index("{", src.index(firma) + len(firma))
    livello = 0
    for m in re.finditer(r'"(?:\\.|[^"\\])*"|[{}]', src[p:]):
        if m[0] == "{":
            livello += 1
        elif m[0] == "}":
            livello -= 1
            if not livello:
                return src[p+1:p+m.start()]
    raise ValueError(f"Blocco troncato: {firma}")


def confronto(src, nome):
    m = re.search(re.escape(nome) + r"\s*(<=|>=|<|>)\s*(-?\d+)\.?f?\b", src)
    if not m:
        raise ValueError(f"Soglia non riconosciuta per {nome}")
    op = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}[m[1]]
    return lambda x: op(x, int(m[2]))


class FasiRipresa(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("oracolo_finali", ROOT / "tests/oracolo_finali.py")
        cls.o = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.o)

        def leggi(nome):
            testo = (ROOT / "Source/LaGola" / nome).read_text(encoding="utf-8-sig")
            return re.sub(r'//[^\n]*|/\*.*?\*/', '', testo, flags=re.S)

        cls.f, cls.g, cls.c, cls.hud, cls.h, cls.foe = map(leggi, (
            "GolaFinale.cpp", "GolaGameMode.cpp", "GolaCult.cpp", "GolaHUD.cpp",
            "GolaGameMode.h", "GolaFoe.cpp"))
        cls.tick = blocco(cls.f, "void AGolaGameMode::FinaleTick(")
        cls.ripresa = blocco(cls.f, "void AGolaGameMode::FinaleRiprendi(")
        cls.entra = blocco(cls.f, "void AGolaGameMode::EnterFinale(")
        cls.fine = blocco(cls.f, "void AGolaGameMode::FinaleFine(")
        cls.usa = blocco(cls.g, "void AGolaGameMode::Interact(")
        cls.decidi = blocco(cls.f, "void AGolaGameMode::FinaleScegli(")

    def avanza(self, stato, *eventi):
        for evento in eventi:
            stato = self.o.attese(stato)[evento]
        return stato

    def ordine(self, src, *parti):
        pos = 0
        for parte in parti:
            pos = src.find(parte, pos)
            self.assertGreaterEqual(pos, 0, f"Passaggio assente o fuori ordine: {parte}")
            pos += len(parte)

    def test_firme_finale_e_canto(self):
        def tipi(args):
            return [re.sub(r"\s*\w+$", "", a.replace("class ", "").strip()).replace(" ", "")
                    for a in args.split(",") if a.strip()]

        for nome in ("FinaleChiudi", "FinaleRiprendi", "FinaleScegli", "FinaleTick",
                     "FinaleInteract", "FinaleDentro", "FinaleFine", "FinaleAbel", "QtePremi"):
            proto = re.search(r"(\w+\*?)\s+" + nome + r"\(([^)]*)\);", self.h)
            corpo = re.search(r"(\w+\*?)\s+AGolaGameMode::" + nome + r"\(([^)]*)\)", self.f)
            self.assertTrue(proto and corpo, nome)
            self.assertEqual((proto[1], tipi(proto[2])), (corpo[1], tipi(corpo[2])), nome)
        firma = r"bool\s+GolaConfermaCanto\(([^)]*)\)"
        self.assertEqual(tipi(re.search(firma, self.c)[1]), tipi(re.search(firma, self.f)[1]))

    def test_abel_iniziale_assente_o_gia_morto(self):
        self.ordine(self.tick, "case 1:", "FinPasso == 0 && (!A || A->bDead)",
                    "EnterCity(); break;", "A->HP <= A->MaxHP / 3.f",
                    "GolaEpilogo::Seconda(this, A); break;", 'TEXT("fin_villaggio")')
        self.ordine(self.foe, "HP -= Dmg;", "MzFin->FinFase == 1", "MzFin->FinPasso != 2",
                    "MzFin->FinAbel.Get() == this", "HP = FMath::Max(HP, MaxHP / 3.f)")

    def test_soglie_offerta_e_bevi(self):
        offerta = blocco(self.f, "bool Offerta(")
        karma = confronto(offerta, "World.Onore")
        asse = confronto(offerta, "World.AsseGola")
        self.assertIn("&& !Canto(GM)", offerta)
        self.assertIn("&& GM->World.AsseGola", offerta)
        self.assertIn('World.Onore < 0.f ? TEXT("Bevi") : nullptr', self.f)
        vietato = confronto(self.decidi.split("if (bMzBevi &&")[1], "World.Onore")
        for k in (-61, -60, -59, -1, 0, 1):
            for a in (59, 60, 61):
                s = self.avanza(self.o.Stato(k, a), *self.o.ORDINARIO)
                self.assertEqual(karma(k) and asse(a), "accetta" in self.o.attese(s), (k, a))
                if s.fase == "offerta":
                    s = self.avanza(s, "rifiuta")
                self.assertEqual(not vietato(k), "bevi" in self.o.attese(self.avanza(s, *self.o.CUORE)))

    def test_vittoria_e_scelta_uniche(self):
        self.ordine(self.fine, "P->HP <= 0.f", 'TEXT("finale_fatto")', "FinPasso != 2",
                    "FinSquarci != 3", 'bMzBevi == Flags.Contains(TEXT("fin_brucia"))',
                    "if (!bMzPatto)", "!FinAbel.IsValid() || !FinAbel->bDead",
                    'Flags.Add(TEXT("finale_fatto"))', 'SaveGame(TEXT("finale_fatto"))')
        self.ordine(self.decidi, 'TEXT("fin_cuore")', "FinFase != 4", "FinPasso != 0",
                    "FinSquarci != 3", "FinPasso = 1", 'SaveGame(TEXT("scelta_cuore"))')

    def test_ripresa_scelta_e_seconda_fase(self):
        self.ordine(self.hud, 'TEXT("Continua")', "GM->LoadGame()", "GM->EnterCity()",
                    "P->StartPlay()", "GM->FinaleRiprendi()")
        self.ordine(self.g, "S->Flags = Flags.Array()", "S->DeepestFloor = DeepestFloor",
                    "Flags = TSet<FString>(S->Flags)", "DeepestFloor = S->DeepestFloor")
        self.ordine(self.ripresa, 'TEXT("finale_fatto")', 'TEXT("fin_iniziato")',
                    'TEXT("fin_dentro")', "!GolaEpilogo::Canto(this)", "FinaleDentro(MzP)", "EnterFinale()")
        self.ordine(self.entra, 'TEXT("fin_ombra")', "GolaEpilogo::Seconda(")
        dentro = blocco(self.f, "void AGolaGameMode::FinaleDentro(")
        self.ordine(dentro, 'TEXT("fin_bevi")', 'TEXT("fin_brucia")',
                    "if (bMzDeciso)", "FinSquarci = 3", "FinPasso = 1", "!bMzDeciso && v < 3")

    def test_mancata_comparsa_non_conclude_duello(self):
        # Se SpawnNyxAt fallisce, uccidere il solo Erebo non basta per il 101.
        self.assertFalse(self.o.attese(self.o.Stato(presenti=frozenset(), sconfitte={"Erebo"})))
        morte = blocco(self.g, "void AGolaGameMode::OnFoeDied(")
        gancio = self.usa.split('if (K == "bocca")')[1].split("BoccaDescent = 6.f")[0]
        avvio = blocco(self.c, "void AGolaGameMode::CoppiaInizia(")
        self.assertIn("SpawnNyxAt", avvio)
        manca_guardia = ("MzAltro && !MzAltro->bDead" in morte
                          and "Brains[MzIndice].bAlive = false" in morte
                          and "CoppiaNyx.IsValid() && !CoppiaNyx->bDead" in gancio
                          and "duello_nyx" not in gancio and "duello_nyx" not in morte.split("bMzDuello =")[-1]
                          and "if" not in avvio.split("SpawnNyxAt")[0])
        self.assertFalse(manca_guardia, "Nyx assente + Erebo sconfitto: gancio accessibile senza due morti né canto")

    def test_argano_non_riavvia_una_fase_attiva(self):
        self.ordine(self.tick, "EnterCity(); FinFase = 2", "FinUccisi = 0", "FinFase = 3")
        prima = self.usa.split('TEXT("fin_iniziato")')[0]
        self.assertIn("FinaleRiprendi();", self.usa)
        self.assertTrue(re.search(r"FinFase\s*(?:==\s*0|!=\s*0|>\s*0|==\s*2)",
                                  prima + self.ripresa),
                        "A Soglia stairs_down può riavviare il villaggio durante l'assedio")

    def test_ripresa_dopo_villaggio(self):
        qte = self.avanza(self.o.Stato(), *self.o.ORDINARIO, "villaggio_superato")
        self.assertEqual(qte.fase, "qte")
        self.assertIn('SaveGame(TEXT("uscita"))', self.hud)
        fine_villaggio = self.tick.split("if (FinUccisi >= FinServiTot && !bMzAttendi)")[1].split("case 3:")[0]
        self.assertIn("FinFase = 3", fine_villaggio)
        self.assertTrue(("Flags.Add(" in fine_villaggio or "S->FinFase" in self.g)
                        and re.search(r"qte|gigante|FinFase\s*=\s*3", self.ripresa + self.entra, re.I),
                        "Uscita nella fase 3: il checkpoint fin_villaggio ripete la fase 2")

    def test_karma_neutro_non_assegna_esito_estremo(self):
        canto = self.fine.split("const bool bMzNyx =")[1].split("else if (bMzBevi)")[0]
        sacro = confronto(canto, "bMzSacro = World.Onore")
        vuoto = confronto(canto, "bMzVuoto = World.Onore")
        for k in (-20, -19, 0, 19, 20):
            self.assertEqual((sacro(k), vuoto(k)), (k >= 20, k <= -20))
        for sesso, caduta, flag, titolo in (("uomo", "Erebo", "alba", "L'alba"),
                                            ("donna", "Nyx", "notte", "La notte senza fine")):
            with self.subTest(sesso=sesso):
                s = self.avanza(self.o.Stato(sesso=sesso, versi=self.o.SETTE),
                                "sconfitta_" + caduta, *self.o.CANTO)
                ramo = canto.split("else if (bMzNyx)")[-1] if "else if (bMzNyx)" in canto else ""
                self.assertFalse('Flags.Add(TEXT("esito_' + flag + '"))' in ramo
                                 and 'MzTitolo = TEXT("' + titolo + '")' in ramo
                                 and "neutr" not in ramo.lower() and "else if" not in ramo,
                                 f"Karma 0: atteso {s.esito}, salvato esito_{flag} con titolo {titolo}")

    def test_obiettivo_dentro_varn(self):
        obiettivo = blocco(self.g, "bool AGolaGameMode::CurrentObjective(")
        disegna = blocco(self.hud, "void AGolaHUD::DrawObjective(")
        prima = obiettivo.split("Esci dall'edificio")[0] + disegna.split("GM->CurrentObjective")[0]
        self.assertFalse("Esci dall'edificio" in obiettivo and "finale_gigante" not in prima
                         and "FinFase" not in prima and "FinSquarci" not in prima,
                         "Dentro Varn a piano 0 l'obiettivo indica una porta inesistente")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--root", type=Path, default=ROOT)
    args, altri = parser.parse_known_args()
    ROOT = args.root
    print("Solo controlli statici. Nessun collaudo UE.", file=sys.stderr)
    unittest.main(argv=[sys.argv[0], *altri])
