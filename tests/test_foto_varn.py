"""Prove del lettore con registri di laboratorio. Non sono partite."""
import re
import struct
import sys
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
import verifica_foto_varn as vf


def registro(incontro=False, carta=False):
    guid = "23DE" * 8
    yield f"[FOTOVARN] inizio={guid} passo=83 assistito=1"
    for i, nome in enumerate(vf.NOMI):
        if i == 2:
            yield "[VARN] Pronto pezzi=14 regia=1 piazza=1.22 orlo=2.19"
        if 4 <= i <= 11:
            yield f"[VARN] Gesto={i-4} t={i+4.5}"
        if i == 12:
            yield "[VARN] Fine regia, controllo restituito"
            if not incontro:
                continue
        if i == 13:
            yield f"[CUORE] camera=1 vene={3-int(carta)} deciso=0 attori=10"
        if i == 16:
            yield "[EPILOGO] concluso sonno=0"
        fase = [1, 2] + [3]*11 + [4]*3 + [5]
        passo = [0]*12 + [8, 0, 1, 2, 3]
        pezzi = 14 if 2 <= i <= 11 else 0
        qte = min(7, max(0, i-4))
        vene = 0 if i < 13 else int(carta) if i == 13 else 3
        yield (f"LogTemp: Display: [FOTOVARN] richiesta=varn_{guid}_{i:02}_{nome}.png "
               f"fase={fase[i]} passo={passo[i]} t=0.000 qte={qte} regia={int(pezzi>0)} "
               f"pezzi={pezzi} vene={vene} mappa={int(carta and i >= 13)}")


class Serie(unittest.TestCase):
    def test_senza_nerys_o_con_rifiuto(self):
        self.assertEqual(len(vf.leggi_serie(registro())), 16)
        self.assertEqual(len(vf.leggi_serie(registro(True))), 17)

    def test_con_mappa(self):
        self.assertEqual(len(vf.leggi_serie(registro(True, True), True)), 17)
        for incontro, carta, attesa in [(0, 1, 1), (1, 1, 0), (1, 0, 1), (0, 0, 1)]:
            with self.subTest(incontro=incontro, carta=carta, attesa=attesa), self.assertRaises(ValueError):
                vf.leggi_serie(registro(incontro, carta), attesa)

    def test_nessuna_riga_indispensabile_puo_mancare(self):
        righe = list(registro(True, True))
        for i in range(len(righe)):
            with self.subTest(i=i), self.assertRaises(ValueError):
                vf.leggi_serie(righe[:i] + righe[i+1:], True)

    def test_non_combina_sessioni(self):
        r = list(registro())
        for invalido in [r+r, r[:7]+[s.replace("23DE", "AABB") for s in r[7:]],
                         r[:7]+r[5:], ["[VARN] Ripiego integrale"]+r,
                         r+["Fatal error: xxx"], r+["[NERYS] ripiego dialogo senza inquadratura"]]:
            with self.assertRaises(ValueError):
                vf.leggi_serie(invalido)

    def test_rifiuta_una_prova_diversa(self):
        log = "\n".join(registro())
        for prima, dopo in [("regia=1", "regia=0"), ("pezzi=14", "pezzi=13"),
                            ("qte=3", "qte=4"), ("fase=2", "fase=1"), ("Gesto=3", "Gesto=5"),
                            ("sonno=0", "sonno=1"), ("vene=3", "vene=1"), ("_07_Presa", "_07_Mano"),
                            ("_10_Occhio", "_10_../test"), ("pezzi=14 vene=0", "pezzi=12 vene=0")]:
            with self.subTest(prima=prima), self.assertRaises(ValueError):
                vf.leggi_serie(log.replace(prima, dopo).splitlines())

    def test_contratto_cpp(self):
        cpp = (ROOT / "Source/LaGola/GolaFotoVarn.cpp").read_text(encoding="utf-8-sig")
        nomi = re.findall(r'TEXT\("(\w+)"\)', cpp.split("Nomi[] = {", 1)[1].split("};", 1)[0])
        self.assertEqual(nomi, list(vf.NOMI))
        for token in ("!UE_BUILD_SHIPPING", 'TEXT("collaudo")', 'TEXT("fotovarn")',
                      "FScreenshotRequest::IsScreenshotRequested", "FGuid::NewGuid", "FileExists"):
            self.assertIn(token, cpp)
        self.assertNotRegex(cpp, r"SetActor|SetViewTarget|QtePremi|SetControlRotation|DealDamage|SaveGame|->Choose")
        self.assertEqual(cpp.count("::RequestScreenshot("), 1)


def campione():
    # Struttura PNG in memoria per provare il parser binario e i controlli CRC.
    def blocco(tipo, corpo):
        return struct.pack(">I", len(corpo)) + tipo + corpo + struct.pack(">I", zlib.crc32(tipo+corpo))
    testa = struct.pack(">IIBBBBB", 320, 180, 8, 6, 0, 0, 0)
    dati = zlib.compress(bytes(1281*180))
    return (b"\x89PNG\r\n\x1a\n" + blocco(b"IHDR", testa) +
            blocco(b"IDAT", dati[:8]) + blocco(b"IDAT", dati[8:]) + blocco(b"IEND", b""))


class File(unittest.TestCase):
    def test_png_danneggiato(self):
        dati = campione()
        self.assertEqual(vf.controlla_png(dati)[0], (320, 180))
        for valore in [b"", dati[1:], dati[:-1], dati+b"x", dati[:45]+b"z"+dati[46:]]:
            with self.assertRaises(ValueError):
                vf.controlla_png(valore)

    def test_mancante_o_ripetuto(self):
        with self.assertRaises(ValueError):
            vf.controlla_file(ROOT, ["nessuna_foto.png"])
        with patch.object(Path, "read_bytes", return_value=campione()):
            with self.assertRaisesRegex(ValueError, "identico"):
                vf.controlla_file(Path(__file__).parent, [Path(__file__).name]*2)


if __name__ == "__main__":
    unittest.main()
