"""Controlla un solo scontro completo per registro, senza usare i dati di altri tentativi."""
import argparse
from pathlib import Path
import re


def verifica(lines, sonno):
    avvio = False
    fine = False
    passi = []
    for riga in lines:
        if "[VARN]" not in riga and "[EPILOGO]" not in riga:
            continue
        if "[VARN]" in riga and sonno:
            raise ValueError("Il gigante si è svegliato nel ramo del canto")
        if "Ripiego integrale" in riga:
            raise ValueError("Ripiego geometrico")
        if "[VARN] Pronto" in riga or "[EPILOGO] sonno seconda_fase" in riga:
            if avvio:
                raise ValueError("Più tentativi nel registro")
            if sonno != ("[EPILOGO]" in riga) or (not sonno and "Pronto pezzi=14 regia=1" not in riga):
                raise ValueError("Avvio o camera non validi")
            avvio = True
        if "[VARN] Gesto=" in riga:
            gesto = re.search(r"Gesto=([0-9]+) ", riga)
            if not avvio or fine or not gesto or int(gesto[1]) != len(passi):
                raise ValueError("Gesto fuori sequenza")
            passi.append(int(gesto[1]))
        if "[VARN] Fine regia" in riga:
            if fine or passi != list(range(8)):
                raise ValueError("Controllo restituito senza sequenza completa")
            fine = True
        if "[EPILOGO] concluso" in riga:
            if not avvio or fine != (not sonno) or f"sonno={int(sonno)}" not in riga:
                raise ValueError("Chiusura incoerente")
            if sonno:
                fine = True
    if not avvio or not fine:
        raise ValueError("Prova incompleta")
    return "Sonno e fase aggiuntiva conclusi" if sonno else "14 pezzi, gesti 0-7 e fine regia"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("registro", type=Path)
    p.add_argument("--sonno", action="store_true")
    args = p.parse_args()
    with args.registro.open(encoding="utf-8-sig", errors="replace") as stream:
        print(verifica(stream, args.sonno))
