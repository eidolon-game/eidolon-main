"""Prove sintetiche. Con GOLA_LOG_LG18 impostata su Saved/Logs, anche due log reali separati."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "Tools"), str(ROOT / "tests")]
import verifica_discesa_estesa as estesa
from test_prova_discesa import ID, TRACCIA, sintetico

COMANDO = ("LogInit: Command Line: /Game/LaGola/Maps/Gola -game -salta -provadiscesa "
           "-discesaestesa -unattended -chiudidiscesa -novideo -GolaLeggera "
           '-ExecCmds="scalability 0,gola.Risoluzione 62,gola.FpsMax 30,t.MaxFPS 30"')
TRACCIA_2 = (TRACCIA
             + f"id={ID} seq=3 ms=199000 aiuti=1 evento=chiave 1\n"
             + f"id={ID} seq=4 ms=241000 aiuti=1 evento=uscita_giocata 1\n"
             + f"id={ID} seq=5 ms=250000 aiuti=1 evento=ingresso 2\n")
PREF = "[2026.12.22-01.02.03:010][  4]LogTemp: Display: "
PASSO = PREF + f"[PASSO_PIANO] id={ID} seq="
ESTESA = PREF + f"[DISCESA_ESTESA] id={ID} evento="
AVVIO = ESTESA + "avvio piano=1 aiuti=1"
CHIAVE = PASSO + "2 aiuti=1 da=1 a=1 via=chiave"
USCITA = PASSO + "3 aiuti=1 da=1 a=2 via=uscita"
ARRIVO = ESTESA + "arrivo piano=2 aiuti=1"
FINE = "[PARTITA] [151.2s piano 2] FINE: piano raggiunto 2, nemici uccisi 5, morti 0, blocchi 1, monete 19"
EXIT = "[2026.12.22-01.02.03:020][  5]LogExit: Exiting."
CLOSED = "[2026.12.22-01.02.03:030][  5]Log file closed, 12/22/26 02:02:03"


def registro(molo=True):
    passi = [s.rstrip() for s in sintetico(molo)]
    via = "gabbia" if molo else "argano"
    return "\r\n".join(["Log file open, 12/22/26 01:59:30", COMANDO, *passi[:-2],
                        "LogTemp: [Gola] piano 1: 1532 caselle calpestabili, 34 mostri",
                        PASSO + f"1 aiuti=1 da=0 a=1 via={via}", *passi[-2:], AVVIO,
                        "[PARTITA] [  6.6s piano 1] BLOCCATO a (0,0,90) verso (0,100)",
                        CHIAVE, USCITA, ARRIVO, EXIT, CLOSED, ""])


class DiscesaEstesa(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.log = Path(tmp.name) / "prova.log"
        self.traccia = Path(tmp.name) / "Saved" / "Tracce" / (ID + ".txt")
        self.traccia.parent.mkdir(parents=True)
        self.traccia.write_bytes(TRACCIA_2.encode())
        self.originale = registro()
        self.log.write_bytes(self.originale.encode())

    def rifiuta(self, log):
        self.log.write_bytes(log.encode())
        esito = estesa.verifica(self.log, self.traccia)
        self.assertFalse(esito["assistita_coerente"], esito)
        self.assertFalse(esito["partita_manuale_verificata"])

    def test_due_accessi_sintetici(self):
        for molo in (True, False):
            with self.subTest(molo=molo):
                dati = registro(molo).replace(ARRIVO, FINE + "\r\n" + ARRIVO) if molo else registro(False)
                self.log.write_bytes(dati.encode("utf-8-sig"))
                ok = estesa.verifica(self.log, self.traccia)
                self.assertTrue(ok["assistita_coerente"], ok)
                self.assertFalse(ok["partita_manuale_verificata"])
                self.assertFalse(ok["provenienza_verificata"])
                self.assertEqual(ok["accesso"], "gabbia" if molo else "argano")
                self.assertEqual(ok["righe_log"]["arrivo"], dati.splitlines().index(ARRIVO) + 1)
                self.assertEqual(self.traccia.read_bytes(), TRACCIA_2.encode())
                self.assertEqual(self.log.read_bytes(), dati.encode("utf-8-sig"))

    def test_segnali_obbligatori_unici(self):
        for r in self.originale.splitlines(keepends=True):
            if "[PARTITA]" in r or "[Gola]" in r:
                continue
            with self.subTest(riga=r):
                self.rifiuta(self.originale.replace(r, ""))
                self.rifiuta(self.originale.replace(r, r + r))

    def test_ordine_e_frammenti(self):
        for a, b in ((AVVIO, CHIAVE), (CHIAVE, USCITA), (USCITA, ARRIVO), (ARRIVO, EXIT)):
            with self.subTest(a=a):
                self.rifiuta(self.originale.replace(a, "#").replace(b, a).replace("#", b))
        self.rifiuta(self.originale + self.originale)
        self.rifiuta(self.originale[:-1])
        self.rifiuta(self.originale.replace(AVVIO, AVVIO + " extra"))

    def test_riscontri_e_riuso_primo_tratto(self):
        for vecchio, nuovo in (("x=158 y=6960", "x=158 y=6300"), ("evento=stabile", "evento=ko_tempo"),
                               ("via=gabbia", "via=argano"), ("via=uscita", "via=pietra"),
                               ("da=1 a=2", "da=1 a=0"), ("seq=2", "seq=1"),
                               ("piano=2", "piano=1"), ("aiuti=1", "aiuti=2")):
            with self.subTest(campo=vecchio):
                self.assertIn(vecchio, self.originale)
                self.rifiuta(self.originale.replace(vecchio, nuovo))
        for r in self.originale.splitlines():
            if ID in r:
                with self.subTest(riga=r):
                    self.rifiuta(self.originale.replace(r, r.replace(ID, "B" * 32)))
                    if "aiuti=" in r:
                        self.rifiuta(self.originale.replace(r, r.replace("aiuti=1", "aiuti=0")))

    def test_comandi(self):
        for k in estesa.RICHIESTI:
            with self.subTest(assente=k):
                self.rifiuta(self.originale.replace("-" + k, f'-log="file -{k}"'))
        for opzione in ("-partita", "-PartitaDio", "-partitainizio=1", "-partitapiani=2",
                        "-guidata", "-salta", "-collaudo", "-arena", "-nomostri", "-provaripresa=7",
                        "-rileggipartita", "-camminata", "-foto", '-ExecCmds="god"'):
            with self.subTest(opzione=opzione):
                self.rifiuta(self.originale.replace(COMANDO, COMANDO + " " + opzione))

    def test_ko_e_discontinuita(self):
        for r in ("[PARTITA] [  8.0s piano 1] MORTO", "[PARTITA] durata 60 s, piani 1-2, invulnerabile",
                  "[PARTITA] [  8.0s piano 1] salto al piano 2 (giro dei biomi)",
                  "[PARTITA] [  8.0s piano 1] scendo al piano 1", "[PARTITA] [  8.0s piano 0] vita 22/50",
                  "[PARTITA] [  1.0s piano 1] KO", "[PARTITA] [  8.0s piano 1] timeout",
                  "[Gola] piano 1: 1152 caselle calpestabili, 21 mostri",
                  "[PERF] fps 30 | Soglia (0 1 2) | ms:", "[RIPRESA] id=18", "[TRACCIA_GOLA] errore",
                  ESTESA + "ko_morte piano=1 aiuti=1", "Fatal error: prova"):
            with self.subTest(record=r):
                self.rifiuta(self.originale.replace(CHIAVE, r + "\r\n" + CHIAVE))
        self.rifiuta(self.originale.replace(ARRIVO, FINE.replace("morti 0", "morti 1") + "\r\n" + ARRIVO))

    def test_sosta_e_campioni(self):
        fermo = "[ANOMALIA] bloccato (spinge ma non si muove) fermo 4.0s | ultima sicura (1 2 3) su 1"
        vita = ("[PARTITA] [ 15.8s piano 1] vita 94/100, chiave 0, uccisi 2, "
                "nemico più vicino Berretto Rosso a 16 m")
        testo = self.originale.replace(CHIAVE, "\r\n".join([fermo, vita, CHIAVE]))
        self.log.write_bytes(testo.encode())
        esito = estesa.verifica(self.log, self.traccia)
        self.assertTrue(esito["assistita_coerente"], esito)
        self.rifiuta(testo.replace("4.0s", "10.0s"))
        self.rifiuta(testo.replace("chiave 0", "chiave 1"))
        self.rifiuta(testo.replace("bloccato (spinge ma non si muove)", "sotto la mappa"))

    def test_traccia(self):
        for dati in ("", TRACCIA, TRACCIA_2[:-1], TRACCIA_2 * 2, TRACCIA_2.replace("inizio prova", "inizio ripresa"),
                     TRACCIA_2.replace(ID, "B" * 32), TRACCIA_2.replace("aiuti=0", "aiuti=1"),
                     TRACCIA_2.replace("aiuti=1", "aiuti=2"), TRACCIA_2.replace("seq=3", "seq=4"),
                     TRACCIA_2.replace("199000", "10"), TRACCIA_2.replace("uscita_giocata 1", "ingresso 2"),
                     TRACCIA_2.replace("ingresso 2", "ingresso 3"), TRACCIA_2.replace("chiave 1", "chiave 2")):
            with self.subTest(dati=dati):
                self.traccia.write_bytes(dati.encode())
                self.rifiuta(self.originale)

    def test_cli(self):
        for codice in (0, 1, 2):
            out = io.StringIO()
            if codice == 1:
                self.log.write_bytes(self.originale.replace(ARRIVO, "").encode())
            t = self.traccia if codice != 2 else self.traccia.with_name("F" * 32 + ".txt")
            with redirect_stdout(out):
                self.assertEqual(estesa.main([str(self.log), str(t)]), codice)
            self.assertFalse(json.loads(out.getvalue())["partita_manuale_verificata"])

    @unittest.skipUnless(os.getenv("GOLA_LOG_LG18"), "Log storici esterni non indicati")
    def test_registri_reali_separati_e_uniti(self):
        cartella = Path(os.environ["GOLA_LOG_LG18"])
        arrivo = cartella / "lg18_arrivo_20261220_041521.log"
        scale = cartella / "lg18_scale_20261220_040800.log"
        t = cartella.parent / "Tracce" / "87E523604283E722D0210DA1602483D7.txt"
        self.assertTrue(estesa.prima.leggi(arrivo, t)["assistita_coerente"])
        self.assertIn(b"FINE: piano raggiunto 2", scale.read_bytes())
        comando = next(s for s in arrivo.read_text(encoding="utf-8-sig", errors="replace").splitlines()
                       if s.startswith("LogInit: Command Line: "))
        # Solo verifica del profilo grafico con il nuovo parametro, senza alterare la prova reale.
        estesa.controlla_comandi(comando.removeprefix("LogInit: Command Line: ") + " -discesaestesa")
        for a, b in ((arrivo, scale), (scale, arrivo)):
            with self.subTest(file=a.name):
                for traccia in (t, self.traccia):
                    esito = estesa.verifica(a, traccia)
                    self.assertFalse(esito["assistita_coerente"])
                    self.assertIn("discesaestesa" if a == arrivo else "-partita", esito["motivo"])
                self.log.write_bytes(a.read_bytes() + b.read_bytes())
                self.assertFalse(estesa.verifica(self.log, t)["assistita_coerente"])


if __name__ == "__main__":
    unittest.main()
