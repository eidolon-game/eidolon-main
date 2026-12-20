"""Convalida una singola esecuzione assistita, senza attribuirle una discesa ordinaria."""
from pathlib import Path
import math
import re
import sys


def verifica(testo):
    inizio = re.findall(r"\[CUORE83\] assistita=1 mappa=([01]) rifiuto=([01]) bevi=([01])",testo)
    if len(inizio)!=1 or testo.count("[CUORE83] assistita=")!=1:
        raise ValueError("Richiesta una sola sessione assistita")
    mappa,rifiuto,bevi = map(int,inizio[0])
    if mappa and rifiuto:
        raise ValueError("Scelte incompatibili")
    n = 3-mappa
    azioni = re.findall(r"\[CUORE83\] azione=(\w+) distanza=([\d.]+) prima=(\d+) dopo=(\d+)",testo)
    attese = [("fin_squarcia",i,i+1) for i in range(mappa,3)] + [("fin_fuoco",3,3)]
    if len(azioni)!=n+1 or testo.count("[CUORE83] azione=")!=n+1:
        raise ValueError("Numero di interazioni errato")
    for (tipo,d,a,b), attesa in zip(azioni,attese):
        dist = float(d)
        if (tipo,int(a),int(b))!=attesa or not math.isfinite(dist) or not 0<dist<=340:
            raise ValueError("Interazione incoerente o fuori portata")
    if testo.count("[NERYS] mappa ricevuta")!=mappa:
        raise ValueError("Vantaggio senza riscontro")
    if testo.count("[EPILOGO] concluso sonno=0")!=1 or "[EPILOGO] concluso sonno=1" in testo:
        raise ValueError("Epilogo assente o diverso")
    if testo.count("[CUORE83] nerys=")!=mappa+rifiuto:
        raise ValueError("Incontro con Nerys non confermato")
    esito = "esito_tredicesimo" if bevi else "esito_promessa"
    eventi = ["[CUORE83] assistita=1"]
    if mappa or rifiuto:
        eventi.append("[CUORE83] nerys=" + ("accettata" if mappa else "rifiutata"))
    eventi += ["[CUORE83] azione="+a[0] for a in attese]
    eventi += ["[EPILOGO] concluso sonno=0", "[CUORE83] esito="+esito, "[COLLAUDO] OK",
               f"fase 11, tasti 7/7, vene {n}, mappa {mappa}, epilogo verificato","[COLLAUDO] FINE 1 ok 0 ko"]
    indice = 0
    for evento in eventi:
        idx = testo.find(evento,indice)
        if idx<0:
            raise ValueError("Evento assente o fuori ordine " + evento)
        indice=idx+len(evento)
    if "[COLLAUDO] KO" in testo or testo.count("[COLLAUDO] FINE")!=1 or testo.count("[CUORE83] esito=")!=1:
        raise ValueError("Errore di collaudo o registro misto")
    return f"Prova assistita, {n} vene, mappa={mappa}, rifiuto={rifiuto}, {esito}"


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Indicare il registro di -collaudo -collaudodal=83 -solofinale")
    try:
        print(verifica(Path(sys.argv[1]).read_text(encoding="utf-8-sig",errors="replace")))
    except ValueError as exc:
        raise SystemExit(str(exc))
