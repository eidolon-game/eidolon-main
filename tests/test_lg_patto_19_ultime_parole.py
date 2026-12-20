"""LG-PATTO-19-ia. Canone, sorgenti e modello di ricerca, senza UE o testi privati.

Prima dell'integrazione: python -B tests/test_lg_patto_19_ultime_parole.py --base DIR
Dopo l'integrazione: python -B tests/test_lg_patto_19_ultime_parole.py
"""
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = None
if "--base" in sys.argv:
    i = sys.argv.index("--base")
    BASE = Path(sys.argv[i + 1])
    del sys.argv[i:i + 2]


def leggi(rel):
    if BASE and "GolaUltimeParole" not in rel:
        return subprocess.check_output(["git", "show", "5087fcc:" + rel], cwd=BASE).decode("utf-8-sig")
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def sorgente(nome):
    return leggi("Source/LaGola/Gola" + nome)


CPP = sorgente("UltimeParole.cpp")
H = sorgente("UltimeParole.h")
GM = sorgente("GameMode.cpp")
FOE = sorgente("Foe.cpp")
VELLUTO = sorgente("Velluto.cpp")
NINNA = sorgente("Ninna.cpp")
INDIZI = leggi("docs/gola/Docs/Lore/INDIZI_PER_PIANO.md")
TRAMA = leggi("docs/gola/Docs/Lore/TRAMA.md")
CATALOGO = {int(p): (a, b) for a, b, p in re.findall(
    r'^\s*Boss\(TEXT\("([^"]+)"\), TEXT\("([^"]+)"\), (\d+),', GM, re.M)}
DATI = CPP.split("FVoce Canone[] = {", 1)[1].split("\n    };", 1)[0]
RIGHE = re.findall(r'\{\s*TEXT\("([^"]+)"\),\s*\{([^}]+)\}\s*\}', DATI)
TESTO = re.compile(r'TEXT\("([^"]+)"\)')
TITOLI = TESTO.findall(CPP.split("Titoli[] = {", 1)[1].split("};", 1)[0])
SPECIALI = set(TESTO.findall(CPP.split("Speciali[] = {", 1)[1].split("};", 1)[0]))
BREVI = set(re.findall(r'K == TEXT\("([^"]+)"\)', CPP))
PIANI = sorted((set(CATALOGO) - {25, 45, 70, 75, 100}) | {69})


def chiave(nome):
    nome = " ".join(nome.removeprefix("\ufeff").replace("’", "'").lower().split())
    for suffisso in TITOLI:
        nome = nome.removesuffix(suffisso.lower())
    return nome


def riservata(k):
    return re.split("[ ,]", k, maxsplit=1)[0] in SPECIALI or k in BREVI


VOCI = {chiave(n): frase for frase, nomi in RIGHE for n in TESTO.findall(nomi)}


def cerca(nome, righe=()):
    """Modello del contratto. Nessuna apertura del file facoltativo."""
    k = chiave(nome)
    if k in VOCI:
        return VOCI[k]
    if not k or riservata(k):
        return ""
    extra = {}
    for riga in righe:
        if riga.strip().startswith("#") or riga.count("|") != 1:
            continue
        sx, dx = riga.strip().split("|")
        a, b = chiave(sx), dx.strip()
        if not a or not b or riservata(a) or a.startswith("#"):
            continue
        if a in extra and extra[a] != b:
            extra[a] = ""
        else:
            extra[a] = b
    return extra.get(k, "")


def frase_indizi(piano):
    riga = next(r for r in INDIZI.splitlines() if r.startswith("- **")
                and f"({piano})**" in r and '*"' in r)
    return re.findall(r'\*"([^"]+)"\*', riga)[-1]


class UltimeParole(unittest.TestCase):
    def test_api_senza_effetti(self):
        firma = "FString GolaUltimeParole(const FString& Nome)"
        self.assertIn(firma + ";", H)
        self.assertEqual(CPP.count(firma), 1)
        for estraneo in ("ShowArea(", "SetGlobalTimeDilation(", "SaveGame(", "Flags.Add(",
                         "SetTimer(", "GolaIndizioDialogo(", "StartsWith(", "OnFoeDied("):
            self.assertNotIn(estraneo, CPP)
        funzione = CPP.split(firma, 1)[1]
        self.assertLess(funzione.index("Canone"), funzione.index("Riservata(K)"))
        self.assertLess(funzione.index("Riservata(K)"), funzione.index("LeggiExtra()"))
        self.assertIn("K.Equals(Alias, ESearchCase::IgnoreCase)", funzione)
        self.assertIn("return Extra.FindRef(K);", funzione)

    def test_canone_e_catalogo(self):
        self.assertEqual(len(RIGHE), len(PIANI))
        self.assertEqual(len(VOCI), sum(len(TESTO.findall(n)) for _, n in RIGHE))
        self.assertTrue(all(1 <= len(TESTO.findall(n)) <= 6 for _, n in RIGHE))
        self.assertEqual(set(CATALOGO), set(range(5, 101, 5)))
        self.assertEqual(set(VOCI.values()), {frase_indizi(p) for p in PIANI})
        for p in PIANI:
            nomi = CATALOGO[p] if p != 69 else ("Morrigan, la Regina del Velluto", "morrigan_risparmiata")
            for nome in nomi:
                with self.subTest(piano=p, nome=nome):
                    self.assertEqual(cerca(nome), frase_indizi(p))
                    self.assertEqual(cerca(" \t" + nome.upper() + "  "), frase_indizi(p))

    def test_quattro_rivelazioni(self):
        for p, nome, frase in (
            (5, "Annis", "Il re è sceso con un fagotto. È risalito con le mani vuote."),
            (69, "morrigan_risparmiata", "Quello nella tua culla non è tuo fratello."),
            (80, "Ouroboros", "Un re, un patto, un fratello. Ogni mille anni."),
            (95, "Prima Gola", "Ho acceso la Fiamma sul mio scudiero. Il fagotto era il mio fratellino. Ora è il tuo."),
        ):
            self.assertIn(frase, TRAMA)
            self.assertEqual(frase_indizi(p), frase)
            self.assertEqual(cerca(nome, [nome + "|Vecchia battuta incompleta."]), frase)
        for forma in ("La Prima Gola Sazia", "La Prima Gola che Ricorda"):
            self.assertEqual(cerca(forma), frase_indizi(95))

    def test_forme_titoli_e_collisioni(self):
        self.assertEqual(cerca("Annis dalle Mille Dita"), frase_indizi(5))
        self.assertEqual(cerca("Annis che Culla"), frase_indizi(5))
        self.assertEqual(cerca("Re delle Ossa Cave"), frase_indizi(10))
        self.assertEqual(cerca("Hafgufa l’Arcipelago"), frase_indizi(50))
        self.assertEqual(cerca("Ouroboros  Nuovo, l’Ingordo di Brina, Divoratore di Uomini, l’Errante — l’Asceso"), frase_indizi(80))
        self.assertEqual(cerca("La Lingua Sazia"), frase_indizi(85))
        self.assertEqual(cerca("La Prima Gola Sazia"), frase_indizi(95))
        for n in ("", " ", "Anni", "Annisia", "Annis di un altro luogo", "Re", "La", "Madre", "Prima",
                  "Gola", "La Prima Gola Falsa", "OuroborosX", "Morrigan II", "Il Patto", "La Lingua di fuoco"):
            self.assertEqual(cerca(n), "", n)

    def test_silenzio_e_scene_separate(self):
        self.assertIn("tace, e si sentono le campane", INDIZI)
        self.assertIn("una perla con il riflesso di Nyx che canta", INDIZI)
        esclusi = [n for p in (25, 45, 70, 75, 100) for n in CATALOGO[p]]
        esclusi += ["Tam", "Cronomante che Ricorda", "Rahu, il Divoratore di Soli", "Rahu dell'Eclissi",
                    "Bakunawa Senza Luna", "Nyx, Madre della Notte", "Abel, la voce nel buio",
                    "Scarlatta, Regina del Fuoco", "La Regina del Velluto", "Le Regine e Morrigan", "Ysmera"]
        for n in esclusi:
            self.assertEqual(cerca(n, [n + "|Doppione"]), "", n)
        self.assertIn("Diglielo a Sela", sorgente("Tam.cpp"))
        self.assertIn("prossima eclissi", sorgente("Cult.cpp"))
        self.assertIn("Riprenditela. E prenditi anche lui", sorgente("Bakunawa.cpp"))

    def test_file_facoltativo_sintetico(self):
        self.assertIn("FPaths::FileExists(File)", CPP)
        self.assertIn("FFileHelper::LoadFileToStringArray", CPP)
        self.assertIn("Precedente->Empty()", CPP)
        righe = ["", "# Prova|No", "|No", "La|Ambigua", "Terzo | ", "A|B|C",
                 "Custode Locale|Uno", "custode locale|Due", "Custode Locale|Uno", "   Altro Nome  | Sì. "]
        for dati in (righe, righe[::-1]):
            self.assertEqual(cerca("Altro Nome", dati), "Sì.")
            for n in ("La", "A", "Terzo", "Custode Locale", "Altro Nome Esteso", "Altro"):
                self.assertEqual(cerca(n, dati), "")

    def test_eventi_di_base(self):
        self.assertIn("GMv->VellutoArresa(this); return;", FOE)
        self.assertIn('TEXT("Morrigan, la Regina del Velluto")', VELLUTO)
        self.assertIn('Flags.Add(TEXT("morrigan_risparmiata"))', VELLUTO)
        self.assertIn("FlagVerso(6)", NINNA)
        self.assertNotIn("Il settimo non lo canta nessuno", CPP)
        if BASE:
            self.assertIn("F->BossName.StartsWith(Pw.Key)", GM)
            self.assertIn("GolaTam::Caduta(this, F)", GM)
            self.assertNotIn("Quello nella tua culla", NINNA + VELLUTO)
            self.assertNotIn("Il Patto", {n for forme in CATALOGO.values() for n in forme})


if __name__ == "__main__":
    unittest.main(verbosity=2)
