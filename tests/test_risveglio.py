"""Prove sintetiche in memoria. Eseguire con python -B tests/test_risveglio.py."""
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
from itertools import product
import json
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
from verifica_risveglio import analizza, confronta, main


AVVIO = "LogInit: Command Line: -partita -provaripresa=7 -provarisveglio -unattended -novideo"
PRIMA = ("[RITO_QA] id=7 fase=prima piano=1 vita=50.0000 massimo=50.0000 "
         "intero=100.0000 monete=9 lacerazione=0.0000")
RISVEGLIO = "[RISVEGLIO] vita=60.0 massimo=100.0 monete=5 lacerazione=5.0"
SALVA = "[ARCHIVIO_TEST] salvato=LaGola_QA_7 byte=64"
DOPO = ("[RITO_QA] id=7 fase=salvato piano=0 vita=60.0000 massimo=100.0000 "
        "intero=0.0000 monete=5 lacerazione=5.0000")
LETTURA = AVVIO + " -rileggipartita"
LETTO = DOPO.replace("fase=salvato", "fase=letto")
PRIMO = (AVVIO, PRIMA, RISVEGLIO, SALVA, DOPO)
SECONDO = (LETTURA, LETTO)


def sostituisci(righe, vecchio, nuovo):
    return tuple(r.replace(vecchio, nuovo) for r in righe)


def cli(copia_a, copia_b, nomi=("uno.log", "due.log", "prima.sav", "dopo.sav")):
    # Anche gli ingressi della CLI sono simulati. Nessun file temporaneo.
    dati = {"uno.log": "\n".join(PRIMO), "due.log": "\n".join(SECONDO),
            "prima.sav": copia_a, "dopo.sav": copia_b}
    def apri(p, mode="r", **kwargs):
        return (BytesIO if mode == "rb" else StringIO)(dati[p.name])
    out, err = StringIO(), StringIO()
    with (patch.object(Path, "resolve", lambda p, **kw: p),
          patch.object(Path, "is_file", lambda p: True),
          patch.object(Path, "samefile", lambda a, b: a == b),
          patch.object(Path, "stat", lambda p: SimpleNamespace(st_size=len(dati[p.name]))),
          patch.object(Path, "open", apri), redirect_stdout(out), redirect_stderr(err)):
        codice = main(nomi)
    return codice, json.loads(err.getvalue() if codice else out.getvalue())


class Risveglio(unittest.TestCase):
    def test_due_avvii_e_copie(self):
        codice, dati = cli(bytes(range(64)), bytes(range(64)))
        self.assertEqual((codice, dati["esito"], dati["id"]), (0, "PASS", 7))
        self.assertEqual(dati["letto"], dati["salvato"])
        self.assertEqual(dati["letto"]["massimo"], 100)
        self.assertEqual(dati["righe"]["scrittura"], 4)
        self.assertTrue(dati["copie_identiche"])

    def test_formato_ue_e_automatico_precedente(self):
        pref = "[2026.01.01-00.00.01:000][  4]LogTemp: Display: "
        log = ["\ufeff" + AVVIO + ' -ExecCmds="t.MaxFPS 30,stat fps"',
               pref + "[ARCHIVIO] memoria=PASS", pref + SALVA.replace("64", "96"),
               "LogTemp: messaggio estraneo", *(pref + r for r in PRIMO[1:])]
        dati = analizza(log, SECONDO)
        self.assertEqual((dati["automatico"], dati["byte"]), (3, 64))

    def test_valori_variabili_e_tetto_lacerazione(self):
        prima = ("[RITO_QA] id=7 fase=prima piano=1 vita=37.0000 massimo=61.1250 "
                 "intero=122.2500 monete=12 lacerazione=98.0000")
        morte = "[RISVEGLIO] vita=73.4 massimo=122.2 monete=6 lacerazione=100.0"
        dopo = ("[RITO_QA] id=7 fase=salvato piano=0 vita=73.3500 massimo=122.2500 "
                "intero=0.0000 monete=6 lacerazione=100.0000")
        r = analizza([AVVIO, prima, morte, SALVA, dopo], [LETTURA, dopo.replace("salvato", "letto")])
        self.assertEqual(r["letto"]["monete"], 6)
        self.assertEqual(r["letto"]["lacerazione"], 100)

    def test_arrotondamenti_float32(self):
        def f(n):
            return struct.unpack("f", struct.pack("f", n))[0]
        massimi = (75, 100, 106, 120, 125.125, 132.35, 170, 999, 1200, 1520, 9999.99)
        for massimo, m, l in product(massimi, (0, 1, 2, 9, 101, 2147483647), (0, 1.33, 91, 95, 96, 100)):
            with self.subTest(massimo=massimo, monete=m, lacerazione=l):
                intero = f(massimo)
                meta, vita = f(intero * .5), f(intero * f(.6))
                mon, lac = (m + 1) // 2, min(100, f(f(l) + 5))
                prima = (f"[RITO_QA] id=7 fase=prima piano=1 vita={meta:.4f} massimo={meta:.4f} "
                         f"intero={intero:.4f} monete={m} lacerazione={f(l):.4f}")
                ris = (f"[RISVEGLIO] vita={vita:.1f} massimo={intero:.1f} "
                       f"monete={mon} lacerazione={lac:.1f}")
                salv = (f"[RITO_QA] id=7 fase=salvato piano=0 vita={vita:.4f} massimo={intero:.4f} "
                        f"intero=0.0000 monete={mon} lacerazione={lac:.4f}")
                dati = analizza([AVVIO, prima, ris, SALVA, salv], [LETTURA, salv.replace("salvato", "letto")])
                self.assertEqual(dati["letto"], dati["salvato"])

    def test_fasi_omesse_duplicate_invertite(self):
        for log in (PRIMO, SECONDO):
            def verifica(righe):
                self.assertRaises(ValueError, analizza, *((righe, SECONDO) if log is PRIMO else (PRIMO, righe)))
            for i, r in enumerate(log):
                with self.subTest(i=i, r=r):
                    verifica(log[:i] + log[i+1:])
                    verifica(log[:i] + (r,) + log[i:])
                    if i:
                        verifica(log[:i-1] + (r, log[i-1]) + log[i+1:])

    def test_parametri_obbligatori_e_invulnerabilita(self):
        for token in AVVIO.split()[3:]:
            for nuovo in ("", token + " " + token):
                self.assertRaises(ValueError, analizza, sostituisci(PRIMO, token, nuovo), SECONDO)
                self.assertRaises(ValueError, analizza, PRIMO, sostituisci(SECONDO, token, nuovo))
        for extra in (" -partitadio", " /PARTITADIO", " -collaudo", " -god", ' -ExecCmds="god"'):
            self.assertRaises(ValueError, analizza, (AVVIO + extra, *PRIMO[1:]), SECONDO)
            self.assertRaises(ValueError, analizza, PRIMO, (LETTURA + extra, LETTO))
        self.assertRaises(ValueError, analizza, (LETTURA, *PRIMO[1:]), SECONDO)
        self.assertRaises(ValueError, analizza, PRIMO, (AVVIO, LETTO))
        self.assertRaises(ValueError, analizza, PRIMO + ("[PARTITA] durata 1 s, invulnerabile",), SECONDO)

    def test_id_e_slot(self):
        for errato in ("", "0", "7x", "-7", "2147483648", "8"):
            self.assertRaises(ValueError, analizza, sostituisci(PRIMO, "ripresa=7", "ripresa=" + errato), SECONDO)
        self.assertRaises(ValueError, analizza, PRIMO, sostituisci(SECONDO, "=7 ", "=8 "))
        for slot in ("LaGola_QA_8", "LaGola_0", "LaGola_collaudo", "LaGola_QA_70"):
            self.assertRaises(ValueError, analizza, sostituisci(PRIMO, "LaGola_QA_7", slot), SECONDO)
        self.assertRaises(ValueError, analizza, sostituisci(PRIMO, "] vita=", "] id=8 vita="), SECONDO)

    def test_ko_e_scritture_successive(self):
        for evento in (SALVA, "[ARCHIVIO_TEST] scrittura=bloccata", "[ARCHIVIO] memoria=KO",
                       "[RITO_QA] id=7 fase=ko", "[ARCHIVIO_FINALE] salvato=LaGola_QA_7 byte=64",
                       "[RIPRESA] id=7 scrittura", "Fatal error: prova", "Salvataggio annullato"):
            self.assertRaises(ValueError, analizza, PRIMO + (evento,), SECONDO)
            self.assertRaises(ValueError, analizza, PRIMO, SECONDO + (evento,))
            self.assertRaises(ValueError, analizza, PRIMO, (LETTURA, evento, LETTO))
        self.assertRaises(ValueError, analizza, (AVVIO, SALVA, PRIMA, RISVEGLIO, DOPO), SECONDO)

    def test_risveglio_incoerente(self):
        for vecchio, nuovo in (("60.0", "60.1"), ("100.0", "50.0"), ("monete=5", "monete=4"),
                               ("5.0", "4.9"), ("60.0", "nan"), ("60.0", "inf")):
            log = (AVVIO, PRIMA, RISVEGLIO.replace(vecchio, nuovo), SALVA, DOPO)
            self.assertRaises(ValueError, analizza, log, SECONDO)

    def test_dati_errati_anche_se_ricaricati_uguali(self):
        for vecchio, nuovo in (("piano=1", "piano=2"), ("massimo=50.", "massimo=49."),
                               ("vita=50.", "vita=51."), ("intero=100.", "intero=0."),
                               ("vita=50.", "vita=0."), ("monete=9", "monete=-1")):
            self.assertRaises(ValueError, analizza, sostituisci(PRIMO, vecchio, nuovo), SECONDO)
        for vecchio, nuovo in (("piano=0", "piano=1"), ("intero=0.", "intero=100."),
                               ("massimo=100.", "massimo=50."), ("vita=60.", "vita=30."),
                               ("monete=5", "monete=4"), ("lacerazione=5.", "lacerazione=10.")):
            self.assertRaises(ValueError, analizza, sostituisci(PRIMO, vecchio, nuovo),
                              sostituisci(SECONDO, vecchio, nuovo))
        self.assertRaises(ValueError, analizza, PRIMO, sostituisci(SECONDO, "60.0000", "60.0001"))

    def test_copie_distinte_dimensione_e_ultimo_byte(self):
        for altra in (bytes(63), bytes(65), bytes(63) + b"x"):
            self.assertEqual(cli(bytes(64), altra)[0], 1)
        for nome in ("prima.sav", "LaGola_0.sav", "SaveGames/dopo.sav", "dopo.bin"):
            self.assertEqual(cli(bytes(64), bytes(64), ("uno.log", "due.log", "prima.sav", nome))[0], 1)
        for byte in (0, 31, 67108865):
            self.assertRaises(ValueError, analizza, sostituisci(PRIMO, "byte=64", f"byte={byte}"), SECONDO)
        for altra in (bytes(65536), bytes(65536) + b"x", bytes(65538)):
            self.assertRaises(ValueError, confronta, BytesIO(bytes(65537)), BytesIO(altra), 65537)


if __name__ == "__main__":
    unittest.main(verbosity=2)
