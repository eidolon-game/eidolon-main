"""Prove leggere delle regole Tam. Nessun avvio di Unreal o di un compilatore."""
import ast
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Source" / "LaGola"
CPP = (SRC / "GolaTam.cpp").read_text(encoding="utf-8")
ITEM = (SRC / "GolaTamOggetti.cpp").read_text(encoding="utf-8")
RULES = (SRC / "GolaTamRegole.h").read_text(encoding="utf-8")
BASE = None


def regola(nome):
    """Legge direttamente i predicati C++ interi/booleani, senza eseguire codice esterno."""
    args, expr = re.search(r"constexpr bool " + nome + r"\(([^)]*)\)\s*\{\s*return ([^;]+);", RULES).groups()
    nomi = [a.split()[-1] for a in args.split(",")]
    tree = ast.parse(expr.replace("&&", " and ").replace("||", " or ").replace("!", " not ").strip(),
                     mode="eval").body
    cmp = {ast.Eq: lambda a, b: a == b, ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b,
           ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b}

    def esegui(*valori):
        env = dict(zip(nomi, valori, strict=True))

        def visita(n):
            if isinstance(n, ast.Name):
                return env[n.id]
            if isinstance(n, ast.Constant):
                return n.value
            if isinstance(n, ast.BoolOp):
                op = all if isinstance(n.op, ast.And) else any
                return op(visita(v) for v in n.values)
            if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                return not visita(n.operand)
            if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult):
                return visita(n.left) * visita(n.right)
            if isinstance(n, ast.Compare) and len(n.ops) == 1:
                return cmp[type(n.ops[0])](visita(n.left), visita(n.comparators[0]))
            raise ValueError(ast.dump(n))
        return visita(tree)
    return esegui


salvato, parte, letto, incontro, bersaglio, attivabile = map(
    regola, ("Salvato", "Parte", "Letto", "Incontro", "Bersaglio", "Attivabile"))


class Regole(unittest.TestCase):
    def test_scelta(self):
        for decisione, vivo, perso in itertools.product(("", "A", "B"), (False, True), (False, True)):
            self.assertEqual(salvato(decisione == "A", decisione == "B", vivo, perso),
                             not perso and (decisione == "A" or (decisione == "B" and vivo)))

    def test_finestra_notte_e_recupero(self):
        for p, h, salto in itertools.product((49, 50, 60, 70, 71, 75), (0, 5.99, 6, 12, 21.99, 22, 23), (0, 1)):
            self.assertEqual(parte(True, False, p, h, salto),
                             p > 70 or (50 <= p <= 70 and (salto or not 6 <= h < 22)))
            self.assertFalse(parte(True, True, p, h, salto))
            self.assertFalse(parte(False, False, p, h, salto))

    def test_visita_sela(self):
        for valori in itertools.product((False, True), repeat=3):
            self.assertEqual(letto(*valori), valori == (True, False, False))

    def test_caduta_reale(self):
        for valori in itertools.product((74, 75, 76), (74, 75), *[(False, True)] * 4):
            self.assertEqual(incontro(*valori), valori == (75, 75, True, True, False, True))

    def test_bersagli(self):
        for valori in itertools.product(*[(False, True)] * 4, (74, 75), (75,), (0, 800**2, 801**2)):
            self.assertEqual(bersaglio(*valori), valori[:5] == (True, False, False, False, 75)
                             and valori[-1] <= 640000)

    def test_attivazione(self):
        for valori in itertools.product((0, 1, 75, 101, 102), *[(False, True)] * 3):
            self.assertEqual(attivabile(*valori), valori[0] in (1, 75, 101)
                             and valori[1:] == (False, True, False))

    def test_simulazione_ricarica(self):
        # Modello dei soli segni serializzati, non esegue il codice del GameMode.
        for scelta, vivo, atteso in [("A", True, 1), ("B", True, 1), ("B", False, 0), ("", True, 0)]:
            flags = set()
            if parte(salvato(scelta == "A", scelta == "B", vivo, not vivo), False, 50, 23, False):
                flags.add("tam_sceso_notte")
            premi = []
            for _ in range(3):
                flags = set(json.loads(json.dumps(sorted(flags))))
                if "tam_cronomante_fine" not in flags and incontro(75, 75, True, True, False, True):
                    flags.update(["tam_cronomante_fine", "tam_ciondolo"])
                    premi.append("ciondolo")
                    if "tam_sceso_notte" in flags:
                        flags.add("tam_clessidra")
                        premi.append("clessidra")
                if "tam_ciondolo" in flags and "tam_ciondolo_reso" not in flags:
                    flags.add("tam_ciondolo_reso")
                    premi.append("reso")
            self.assertEqual((premi.count("ciondolo"), premi.count("clessidra"), premi.count("reso")),
                             (1, atteso, 1))
            usi = []
            for p, vicini in [(75, False), (75, True), (75, True), (76, True), (75, True)]:
                flags = set(json.loads(json.dumps(sorted(flags))))
                key = f"tam_clessidra_usata_{p}"
                if vicini and attivabile(p, False, "tam_clessidra" in flags, key in flags):
                    flags.add(key)
                    usi.append(p)
            self.assertEqual(usi, [75, 76] if atteso else [])


class Contratti(unittest.TestCase):
    def test_scelta_e_presenza(self):
        for s in ('World.Decisions.FindRef(TEXT("tam"))', '"dec_tam_A"', '"dec_tam_B"', '"tam_morto"',
                  'Tam && Tam->bAlive', 'Tam->bLeftTown = true', 'GM.NpcRigs', 'GM.NpcActors',
                  'SetActorHiddenInGame(true)', 'SetActorEnableCollision(false)', '"npc_tam"',
                  '"sto_npc:tam_muri:tam_notte"', 'Segni.Remove(TEXT("tam_quest"))'):
            self.assertIn(s, CPP)
        self.assertNotIn("FRand", CPP)

    def test_conferme_sela(self):
        for key in ("tam_ciondolo_reso", "tam_sela_letto"):
            self.assertIn(f'Scelta.Flag = TEXT("{key}")', CPP)
            self.assertNotIn(f'Add(TEXT("{key}"))', CPP)
        self.assertIn("GM->DlgNode = 0", CPP)
        self.assertIn("Il letto di Tam è vuoto", CPP)

    def test_sela_non_parla_con_assente(self):
        self.assertIn('Azione == TEXT("parla con Tam")', CPP)
        self.assertIn("Correggi(Sela->Doing)", CPP)
        self.assertIn("Correggi(Passo.Doing)", CPP)

    def test_solo_una_ricompensa(self):
        c = CPP.split("bool Caduta(")[1]
        ordine = ["if (Risolto(*GM)) return true", 'Segni.Add(TEXT("tam_cronomante_fine"))',
                  'Segni.Add(TEXT("tam_ciondolo"))', 'if (Riconosce) Segni.Add(TEXT("tam_clessidra"))',
                  "Sei tu.", "Grazie: qui non finisce mai", "In questa porti", "Diglielo a Sela"]
        pos = [c.index(s) for s in ordine]
        self.assertEqual(pos, sorted(pos))
        self.assertEqual(CPP.count('Add(TEXT("tam_clessidra"))'), 1)
        self.assertIn('Segni.Contains(TEXT("tam_sceso_notte")) && !Segni.Contains(TEXT("tam_morto"))', c)
        for nome in ("Cronomante Cieco", "Cronomante che Vede", "Cronomante che Ricorda"):
            self.assertIn(f'F->BossName == TEXT("{nome}")', CPP)

    def test_tempo_locale(self):
        self.assertNotIn("Materials", ITEM + CPP)
        self.assertNotIn("SetGlobalTimeDilation", ITEM + CPP)
        self.assertLess(ITEM.index("if (Presi.IsEmpty())"), ITEM.index("Flags.Add(Chiave)"))
        for s in ("DurataTam = 5.f", "ScalaTam = 0.5f", "tam_clessidra_usata_%d",
                  "Mondo->GetTimeSeconds() >= Fine", "F->CustomTimeDilation == ScalaTam",
                  "Gestore.ClearTimer(*Timer)", "TWeakObjectPtr<AGolaFoe>"):
            self.assertIn(s, ITEM)

    def test_innesti(self):
        gm = (SRC / "GolaGameMode.cpp").read_text(encoding="utf-8-sig")
        pg = (SRC / "GolaCharacter.cpp").read_text(encoding="utf-8-sig")
        hud = (SRC / "GolaHUD.cpp").read_text(encoding="utf-8-sig")
        morte = gm.split("::OnFoeDied(AGolaFoe* F)")[1]
        self.assertLess(morte.index("GolaTam::GiaCaduto"), morte.index("BestiaryKills"))
        self.assertLess(morte.index("GolaTam::Caduta"), morte.index("World.BossesDead++"))
        self.assertLess(gm.index("GolaTam::Parla"), gm.index("FGolaNpcBrain::WillTalk",gm.index("::TalkToNpc(")))
        self.assertGreaterEqual(gm.count("GolaTam::Aggiorna("), 7)
        self.assertEqual(gm.count('N.Id == TEXT("tam") && N.bLeftTown'), 2)
        for uso in ("Quantita(this, N)", "Descrizione(N)", "Usa(this, N)"):
            self.assertIn("GolaTam::" + uso, pg)
        self.assertIn("Add(GolaTam::Clessidra); Add(GolaTam::Ciondolo);", hud)
        self.assertIn("if (bTr && !GolaTam::Oggetto(N))", hud)

    def test_base_congelata(self):
        if BASE is None:
            self.skipTest("Passare --base <repo> per controllare anche la revisione 866c243")
        def leggi(file):
            return subprocess.check_output(["git", "show", "866c243:Source/LaGola/" + file],
                                           cwd=BASE).decode("utf-8-sig")
        gm = leggi("GolaGameMode.cpp")
        for s in ("S->Flags = Flags.Array()", "Flags = TSet<FString>(S->Flags)", "World = S->World",
                  "S->World = World", "Npcs = S->Npcs", "S->Npcs = Npcs", "S->BossAlive.Add(B.bAlive)",
                  "Brains[i].bAlive = S->BossAlive[i]", 'TEXT("Cronomante che Vede"), 75, true',
                  "Flags.Add(Ch.Flag)", 'OpenDecision(TEXT("tam"))', "DlgNode = Ch.Next"):
            self.assertIn(s, gm, s)
        mondo = leggi("GolaWorld.cpp")
        for s in ('Flags.Add("tam_morto")', "W.Decisions.Add(Id, C)", "X.bAlive = false"):
            self.assertIn(s, mondo, s)
        self.assertIn('!W.Flags.Contains("tam_quest")', leggi("GolaNPC.cpp"))
        self.assertIn("P->UsaOggetto(P->Attivi[0])", leggi("GolaHUD.cpp"))
        self.assertIn("bMini = B.bMini", leggi("GolaFoe.cpp"))


if __name__ == "__main__":
    if "--base" in sys.argv:
        index = sys.argv.index("--base")
        BASE = Path(sys.argv.pop(index + 1))
        sys.argv.pop(index)
    unittest.main(verbosity=2)
