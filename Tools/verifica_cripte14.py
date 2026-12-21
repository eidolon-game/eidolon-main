"""Verifica di un singolo ingresso con -provaatelier -diagcripte09. Non valuta i pixel."""
from pathlib import Path
import re
import sys
from collections import Counter


def verifica(registro):
    righe = [r.split("[CRIPTE14] ",1)[1] for r in registro.splitlines() if "[CRIPTE14] " in r]
    origini = {}
    viste = {}
    riepiloghi = []
    for riga in righe:
        campi = dict(re.findall(r"(\w+)=([^\s]+)",riga))
        if riga.startswith("atelier_31 "):
            riepiloghi.append(campi)
            continue
        if not (riga.startswith("origine ") or campi.get("prop")=="1"):
            continue
        gruppo = origini if riga.startswith("origine ") else viste
        numero = campi.get("id","")
        if not numero.isdigit() or numero in gruppo:
            raise ValueError("ID assente o ripetuto. Usare un singolo ingresso.")
        gruppo[numero] = campi
    if len(riepiloghi)!=1 or not re.fullmatch(r"[1-9]\d*x[1-9]\d*", riepiloghi[0].get("vista","")):
        raise ValueError("Riepilogo o area dello scatto assente")
    if Counter(o.get("forma") for o in origini.values()) != {"Cube":8,"Sphere":4}:
        raise ValueError("Attesi 8 cubi e 4 sfere all'origine")
    if origini.keys()!=viste.keys():
        raise ValueError("ID diversi fra origine e scatto")
    for n,v in viste.items():
        if v.get("forma")!=origini[n]["forma"] or v.get("fisica")!="1":
            raise ValueError("Forma fisica cambiata o simulazione spenta per "+n)
        if v.get("radice_visibile")!="0" or not v.get("figlio","").startswith(("SM_Rockfall","SM_N01_flora_A")):
            raise ValueError("Detrito scoperto o modello inatteso per "+n)
    if riepiloghi[0].get("detriti")!="12" or riepiloghi[0].get("scoperti")!="0":
        raise ValueError("Conteggio incoerente")
    return [v.get("pixel","?") for v in viste.values() if v.get("in_campo")=="1"]


if __name__=="__main__":
    if len(sys.argv)!=2:
        sys.exit("Indicare il registro di una singola prova atelier")
    try:
        punti=verifica(Path(sys.argv[1]).read_text(encoding="utf-8",errors="replace"))
    except ValueError as exc:
        sys.exit(str(exc))
    print("12 detriti rivestiti con fisica attiva. Centri proiettati",punti)
    print("Confrontare con atelier_31 e provare presa, rotazione e rilascio.")
