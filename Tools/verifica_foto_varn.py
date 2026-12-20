"""Confronta il registro del passo 83 con i PNG originali della stessa sessione.

    python -B Tools/verifica_foto_varn.py Saved/Logs/<registro>.log [--mappa]

Una serie integra va ancora guardata. Il passo 83 usa aiuti e non misura gli fps.
"""
import argparse
import re
import struct
import zlib
from pathlib import Path

NOMI = ("Abel", "Soglia", "Risveglio", "Varn", "Mano", "Bocca", "AbelSpalla",
        "Presa", "Costola", "Salita", "Occhio", "Caduta", "Nerys", "Camera",
        "Cuore", "Ritorno", "Epilogo")
TAG = "[FOTOVARN] "
GUID = r"([a-fA-F0-9]{32})"
INIZIO = re.compile(r"inizio=" + GUID + r" passo=83 assistito=1")
SCATTO = re.compile(r"richiesta=(varn_" + GUID + r"_(\d{2})_([A-Za-z]+)\.png)"
                    r" fase=(\d+) passo=(\d+) t=(\d+\.\d+) qte=(\d+)"
                    r" regia=([01]) pezzi=(\d+) vene=(\d+) mappa=([01])")
ERRORE = re.compile(r"Fatal error:|Assertion failed:|Unhandled Exception|LowLevelFatalError|"
                    r"\[VARN\] Ripiego|\[NERYS\] ripiego|\[CUORE\] ripiego", re.I)


def leggi_serie(righe, mappa=False):
    """I nomi dei file vengono dal testo convalidato. Nessun recupero da altri log."""
    sessione, richieste, gesti = None, {}, []
    regia = fine_regia = camera = epilogo = False
    for riga in righe:
        if ERRORE.search(riga):
            raise ValueError("Ripiego o errore del gioco")
        if "[VARN] Pronto" in riga:
            if (not sessione or regia or "[VARN] Pronto pezzi=14 regia=1 " not in riga):
                raise ValueError("Regia mancante o ripetuta")
            regia = True
        if "[VARN] Gesto=" in riga:
            gesto = re.search(r"\[VARN\] Gesto=([0-7]) ", riga)
            if not regia or fine_regia or not gesto or int(gesto[1]) != len(gesti):
                raise ValueError("Gesti fuori sequenza")
            gesti.append(int(gesto[1]))
        if "[VARN] Fine regia" in riga:
            if fine_regia or len(gesti) != 8:
                raise ValueError("Camera restituita senza i sette gesti e la caduta")
            fine_regia = True
        if "[CUORE] camera=" in riga:
            if not fine_regia or camera or f"[CUORE] camera=1 vene={3-int(mappa)} deciso=0 " not in riga:
                raise ValueError("Camera di Varn o numero di vene non attesi")
            camera = True
        if "[EPILOGO] concluso" in riga:
            if not camera or epilogo or "sonno=0" not in riga:
                raise ValueError("Chiusura assente o ramo diverso")
            epilogo = True
        if TAG not in riga:
            continue
        dato = riga.partition(TAG)[2].strip()
        if avvio := INIZIO.fullmatch(dato):
            if sessione or not int(avvio[1], 16):
                raise ValueError("Il registro deve contenere una sola sessione")
            sessione = avvio[1]
            continue
        s = SCATTO.fullmatch(dato)
        if not s or s[2] != sessione:
            raise ValueError("Richiesta non valida o sessione estranea")
        nome, i = s[1], int(s[3])
        if i >= len(NOMI) or s[4] != NOMI[i] or (richieste and i <= max(richieste)):
            raise ValueError("Nome, ordine o numero di foto errato")
        fase, passo = int(s[5]), int(s[6])
        qte, obiettivo, pezzi, vene, carta = map(int, s.group(8, 9, 10, 11, 12))
        if fase != (1 if i == 0 else 2 if i == 1 else 3 if i <= 12 else 4 if i <= 15 else 5):
            raise ValueError(f"{nome} fuori fase")
        if 2 <= i <= 11 and (not regia or fine_regia or not obiettivo or pezzi != 14 or
                            qte != max(0, i-4) or (i >= 4 and len(gesti) != i-3)):
            raise ValueError(f"Regia o gesto non validi in {nome}")
        if i == 12 and (not fine_regia or passo != 8 or camera):
            raise ValueError("Nerys fuori dalla Balza")
        if 13 <= i <= 15 and (not camera or epilogo or pezzi != 0 or passo != i-13 or
                              carta != int(mappa) or vene != (int(mappa) if i == 13 else 3)):
            raise ValueError(f"Stato del cuore incoerente in {nome}")
        if i == 16 and not epilogo:
            raise ValueError("Epilogo anticipato")
        richieste[i] = nome
    obbligatorie = set(range(17))
    if not mappa:
        obbligatorie.discard(12)
    mancanti = sorted(obbligatorie.difference(richieste))
    if mancanti:
        raise ValueError("Scatti mancanti: " + ", ".join(NOMI[i] for i in mancanti))
    return list(richieste.values())


def controlla_png(dati):
    """UE produce PNG RGB/RGBA a 8 bit. Rifiuta file incompleti o corrotti."""
    if dati[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Firma PNG assente")
    pos, forma, flusso = 8, None, bytearray()
    while pos + 12 <= len(dati):
        n = struct.unpack_from(">I", dati, pos)[0]
        tipo, fine = dati[pos+4:pos+8], pos+8+n
        if fine+4 > len(dati) or zlib.crc32(dati[pos+4:fine]) != struct.unpack_from(">I", dati, fine)[0]:
            raise ValueError("PNG troncato o CRC errato")
        corpo, pos = dati[pos+8:fine], fine+4
        if tipo == b"IHDR":
            if forma or n != 13 or pos != 33:
                raise ValueError("Intestazione PNG non valida")
            w, h, bit, colore, comp, filtro, inter = struct.unpack(">IIBBBBB", corpo)
            if (not (320 <= w <= 4096 and 180 <= h <= 2304) or bit != 8 or
                    colore not in (2, 6) or comp or filtro or inter):
                raise ValueError("Dimensioni o formato inattesi")
            forma = w, h
            riga = w*(3 if colore == 2 else 4)+1
        elif tipo == b"IDAT" and forma:
            flusso.extend(corpo)
        elif tipo == b"IEND" and forma:
            if n or pos != len(dati) or not flusso:
                raise ValueError("Chiusura PNG non valida")
            z = zlib.decompressobj()
            grezzo = z.decompress(flusso, riga*h+1)
            if (not z.eof or z.unused_data or len(grezzo) != riga*h or
                    any(v > 4 for v in grezzo[::riga])):
                raise ValueError("Dati dei pixel non validi")
            return forma, grezzo
    raise ValueError("PNG incompleto")


def controlla_file(cartella, nomi):
    precedente = forma = None
    for nome in nomi:
        foto = cartella / nome
        if foto.is_symlink() or not foto.is_file() or foto.stat().st_size > 48*1024*1024:
            raise ValueError(f"File mancante o non valido: {nome}")
        try:
            nuova, dati = controlla_png(foto.read_bytes())
        except (ValueError, zlib.error) as exc:
            raise ValueError(f"{nome}: {exc}") from exc
        if (forma and forma != nuova) or dati == precedente:
            raise ValueError(f"Formato cambiato o fotogramma identico al precedente: {nome}")
        forma, precedente = nuova, dati
    return forma


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registro", type=Path)
    parser.add_argument("--foto", type=Path, help="Cartella Foto di una copia archiviata")
    parser.add_argument("--mappa", action="store_true", help="Richiede l'incontro con Nerys e due vene rimaste")
    args = parser.parse_args()
    cartella = args.foto or args.registro.resolve().parent.parent / "Foto"
    try:
        with args.registro.open(encoding="utf-8-sig", errors="replace") as lettore:
            nomi = leggi_serie(lettore, args.mappa)
        w, h = controlla_file(cartella, nomi)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Serie insufficiente. {exc}\n")
    print(f"Passo 83 assistito, {len(nomi)} file integri {w}×{h}. Controllare ogni inquadratura.")
    for nome in nomi:
        print(cartella / nome)


if __name__ == "__main__":
    main()
