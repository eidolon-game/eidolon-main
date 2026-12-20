"""Solo dati sintetici temporanei. Non si leggono né si modificano partite reali."""
from contextlib import chdir, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

RADICE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RADICE / "Tools"))
import collauda_percorso as cp

ID = "1234ABCD" * 4
INIZIO = "inizio nuova_partita"


def righe(eventi, aiuto=None):
    return [f"id={ID} seq={i} ms={(i-1)*100} aiuti={int(aiuto is not None and i >= aiuto)} "
            f"evento={evento}\n" for i, evento in enumerate(eventi, 1)]


class ProveSintetiche(unittest.TestCase):
    def setUp(self):
        temporanea = tempfile.TemporaryDirectory(dir=RADICE)
        self.addCleanup(temporanea.cleanup)
        self.radice = Path(temporanea.name)
        self.file = self.radice / "Saved" / "Tracce" / (ID + ".txt")
        self.file.parent.mkdir(parents=True)
        self.eventi = list(cp.vp.percorso_atteso("brucia"))

    def leggi(self, dati, candidata=False):
        self.file.write_bytes(dati if isinstance(dati, bytes) else "".join(dati).encode("ascii"))
        esito = cp.collauda(self.file)
        self.assertIs(esito["manuale_da_confermare"], candidata)
        self.assertFalse(esito["vittoria_certificata"])
        self.assertFalse(esito["provenienza_verificata"])
        return esito

    def test_quattro_rami_e_offerta(self):
        for ramo, offerta in [("brucia", False), ("bevi", False), ("bevi", True),
                              ("ninna_nyx", False), ("ninna_erebo", False)]:
            with self.subTest(ramo=ramo, offerta=offerta):
                dati = righe(cp.vp.percorso_atteso(ramo, offerta))
                r = self.leggi(dati, candidata=True)
                self.assertEqual((r["ramo"], r["offerta_accettata"]), (ramo, offerta))
                self.assertEqual(r["ultimo_ingresso"], 101)
                self.assertEqual(r["ultima_tappa"]["evento"], "fine finale_fatto")
                self.assertEqual(r["primo_passaggio_mancante"], [])
                self.assertEqual(r["esclusioni"], [])

    def test_interruzioni_e_bivi(self):
        for tappa, atteso in [
            ("avamposto 20", ["discesa_avamposto 20"]),
            ("tana_aperta 100", ["ninna_erebo", "ninna_nyx", "padroni_sconfitti 100"]),
            ("abel_prima_fase", ["offerta_accettata", "soglia_servi_superata"]),
            ("vene 3/3", ["bevi", "brucia"]),
            ("abel_sconfitto", ["fine finale_fatto"]),
        ]:
            with self.subTest(tappa=tappa):
                r = self.leggi(righe(self.eventi[:self.eventi.index(tappa)+1]))
                self.assertEqual(r["ultima_tappa"]["evento"], tappa)
                self.assertEqual(r["primo_passaggio_mancante"], atteso)
                self.assertIsNone(r["prima_anomalia"])

    def test_offerta_esclude_brucia(self):
        eventi = list(cp.vp.percorso_atteso("bevi", True))
        eventi[eventi.index("bevi")] = "brucia"
        r = self.leggi(righe(eventi))
        self.assertTrue(r["offerta_accettata"])
        self.assertEqual(r["primo_passaggio_mancante"], ["bevi"])
        self.assertEqual(r["prima_anomalia"]["evento"], "brucia")

    def test_salto_rinumerato(self):
        self.eventi.remove("chiave 1")
        r = self.leggi(righe(self.eventi))
        self.assertEqual(r["ultima_tappa"], dict(evento="ingresso 1", ms=100, riga=2))
        self.assertEqual(r["primo_passaggio_mancante"], ["chiave 1"])
        self.assertEqual(r["prima_anomalia"]["riga"], 3)

    def test_avvii_non_manuali(self):
        for avvio in ("guidata", "prova", "ripresa"):
            with self.subTest(avvio=avvio):
                r = self.leggi(righe(["inizio " + avvio] + self.eventi[1:]))
                self.assertEqual(r["avvio"], avvio)
                self.assertTrue(r["esclusioni"])

    def test_aiuto_anche_alla_chiusura(self):
        for i in (1, 7, len(self.eventi)):
            r = self.leggi(righe(self.eventi, i))
            self.assertEqual((r["modalita"], r["aiuti"], r["prima_assistenza"]),
                             ("assistita", 1, i))

    def test_aiuti_in_calo_indica_riga_corretta(self):
        dati = righe(self.eventi)
        dati[1] = dati[1].replace("aiuti=0", "aiuti=1")
        r = self.leggi(dati)
        self.assertEqual(r["prima_anomalia"]["riga"], 3)
        self.assertEqual(r["aiuti"], 1)

    def test_riprese(self):
        for tappa, atteso in [("ingresso 75", "chiave 75"), ("avamposto 80", "discesa_avamposto 80"),
                              ("finale_fondo 101", "abel_prima_fase")]:
            r = self.leggi(righe(["inizio ripresa", tappa]))
            self.assertTrue(r["ripresa"])
            self.assertEqual(r["primo_passaggio_mancante"], [atteso])
        r = self.leggi(righe(["inizio ripresa"] + self.eventi[self.eventi.index("ingresso 75"):], 2))
        self.assertEqual((r["ripresa"], r["modalita"], r["ramo"]), (True, "assistita", "brucia"))

    def test_ripresa_dentro_il_finale(self):
        for tappa in ("gigante_qte 7/7", "finale_gigante"):
            r = self.leggi(righe(["inizio ripresa", tappa]))
            self.assertIn("non è supportato", r["indicazione"])
            self.assertEqual(r["ultima_tappa"]["evento"], "inizio ripresa")

    def test_vecchia_chiusura(self):
        r = self.leggi(righe(cp.vp.percorso_atteso()))
        self.assertTrue(r["storica"])
        self.assertIsNone(r["ramo"])

    def test_due_tentativi_o_id_estraneo(self):
        dati = righe(self.eventi)
        altro = [s.replace(ID, "A"*32) for s in dati]
        for prova in (altro, dati[:4] + altro[4:], dati[:4] + dati, dati + altro,
                      dati + dati, dati + ["\n"]):
            r = self.leggi(prova)
            self.assertEqual(r["stato"], "non_valida")
            self.assertIsNotNone(r["prima_anomalia"])

    def test_record_impossibili(self):
        dati = righe(self.eventi)
        for vecchio, nuovo in [("ms=200", "ms=99"), ("ms=200", "ms=0200"),
                               ("seq=3", "seq=4"), ("aiuti=0", "aiuti=2147483648")]:
            r = self.leggi(dati[:2] + [dati[2].replace(vecchio, nuovo)] + dati[3:])
            self.assertEqual(r["prima_anomalia"]["riga"], 3)

    def test_vuota_e_troncata(self):
        r = self.leggi(b"")
        self.assertIsNone(r["ultima_tappa"])
        self.assertEqual(r["stato"], "nessuna_prova")
        corpo = "".join(righe(self.eventi)).encode("ascii")
        for dati in (corpo[:-1], corpo[:-1]+b"\r\n", corpo[:-1]+b"\xff\n", corpo[:-1]+b"x"*300):
            r = self.leggi(dati)
            self.assertEqual(r["primo_passaggio_mancante"], ["fine finale_fatto"])
            self.assertEqual(r["stato"], "non_valida")

    def test_file_cambia_durante_lettura(self):
        self.file.write_bytes("".join(righe(self.eventi)).encode("ascii"))
        verifica = cp.vp.verifica_traccia

        def modifica(it):
            esito = verifica(it)
            with self.file.open("ab") as f:
                f.write(b"\n")
            return esito

        with patch.object(cp.vp, "verifica_traccia", modifica):
            with self.assertRaisesRegex(ValueError, "modificata"):
                cp.collauda(self.file)

    def test_scelta_file(self):
        self.file.touch()
        with chdir(self.radice):
            self.assertEqual(cp.scegli(self.file.name), self.file.resolve())
        for errato in (self.radice / self.file.name, self.file.with_name("partita.txt"),
                       self.file.with_name("0"*32 + ".txt")):
            errato.touch()
            with self.assertRaises(ValueError):
                cp.scegli(errato)

    def test_cli_json(self):
        for eventi, codice in ((self.eventi, 0), ([INIZIO], 1), (["ingresso 99"], 2), (None, 2)):
            if eventi is not None:
                self.file.write_bytes("".join(righe(eventi)).encode("ascii"))
            with redirect_stdout(io.StringIO()) as out:
                ottenuto = cp.main([str(self.file if eventi else self.radice / "assente.txt")])
            self.assertEqual(ottenuto, codice)
            self.assertFalse(json.loads(out.getvalue())["vittoria_certificata"])


if __name__ == "__main__":
    unittest.main()
