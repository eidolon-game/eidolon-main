"""Riscontro volontario del risveglio nel registro della prova fotografica."""
import argparse
import math
from pathlib import Path
import re


def leggi(righe):
    forma=None
    modelli=materiali=disegno=None
    via=None
    foto={}
    raggi=set()
    id_foto=set()
    ultimo=-1.
    finita=False
    for riga in righe:
        if "[VARN] Pronto pezzi=" in riga:
            if forma or finita or "pezzi=14 regia=1" not in riga:
                raise ValueError("attesa una sola regia con 14 parti")
            forma=True
        if "[VARN_ATTESA]" in riga:
            if not forma or via is not None or finita:
                raise ValueError("sequenza di preparazione errata")
            campi=dict(re.findall(r"(\w+)=([^\s,]+)",riga))
            if "t" not in campi:
                raise ValueError("manca il tempo di preparazione")
            t=float(campi["t"])
            if not math.isfinite(t) or t<0 or t<ultimo:
                raise ValueError("tempi di preparazione incoerenti")
            ultimo=t
            if "esito" in campi:
                if campi["esito"]!="pronto" or t<.23 or t>24.:
                    raise ValueError("tempo scaduto o prontezza assente")
                conferme=int(campi.get("conferme",0))
                if (modelli,materiali,disegno)!=(0,0,0) or not (
                        int(campi.get("campioni",0))>=conferme>=3 and int(campi.get("unici",0))>0):
                    raise ValueError("prove di disegno incomplete")
                via=t
            elif "disegno" in campi:
                disegno=int(campi["disegno"])
            else:
                modelli=int(campi.get("modelli",-1))
                materiali=int(campi.get("materiali",-1))
        if "[FOTOVARN] inizio=" in riga:
            avvio=re.search(r"inizio=([A-Fa-f0-9]{32})\s+passo=83 assistito=1",riga)
            if not avvio or id_foto:
                raise ValueError("intestazione della prova non riconosciuta")
            id_foto.add(avvio[1].upper())
            continue
        if "[FOTOVARN]" in riga:
            if not id_foto:
                raise ValueError("manca l'inizio del passo 83")
            m=re.search(r"richiesta=varn_([A-Fa-f0-9]{32})_(\d\d)_[A-Za-z0-9_]+\.png",riga)
            if not m:
                raise ValueError("nome foto non riconosciuto")
            id_foto.add(m[1].upper())
            i=int(m[2])
            if 2<=i<=11:
                if via is None or finita or "fase=3 " not in riga or "regia=1 " not in riga or "pezzi=14 " not in riga:
                    raise ValueError("immagine senza conferma del disegno")
                if i!=len(foto)+2:
                    raise ValueError("ordine delle viste errato")
                foto[i]=m[0].split("=")[1]
        if "[VARN_PRESA] gesto=" in riga:
            m=re.search(r"gesto=(0|3)\s",riga)
            if not m or via is None or finita or "liberi=5/5 ostacolo=-" not in riga or m[1] in raggi:
                raise ValueError("inquadratura della mano non dimostrata")
            raggi.add(m[1])
        if "[VARN] Fine regia" in riga:
            if via is None or finita:
                raise ValueError("fine regia senza riscontro")
            finita=True
    if not finita or len(foto)!=10 or len(id_foto)!=1 or raggi!={"0","3"}:
        raise ValueError("sequenza incompleta o di più tentativi")
    return via,foto


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("registro",type=Path)
    cli.add_argument("--foto",type=Path,required=True)
    arg=cli.parse_args()
    try:
        with arg.registro.open(encoding="utf-8-sig",errors="replace") as f:
            tempo,foto=leggi(f)
        for nome in foto.values():
            with (arg.foto/nome).open("rb") as f:
                h=f.read(24)
                if (len(h)!=24 or h[:8]!=b"\x89PNG\r\n\x1a\n" or h[12:16]!=b"IHDR"
                        or min(int.from_bytes(h[i:i+4],"big") for i in (16,20))<64):
                    raise ValueError(f"{nome} non riconosciuta")
        print(f"Avvio dopo {tempo:.3f} s, ricevute 10/10, mano 5/5 su entrambi i gesti.")
        print("Ispezionare comunque tutti gli scatti. Il registro non certifica la resa.")
    except (OSError,ValueError) as err:
        print("Verifica incompleta:",err)
        return 2
    return 0


if __name__=="__main__":
    raise SystemExit(main())
