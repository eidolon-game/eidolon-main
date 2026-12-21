"""Un solo log UE per chiamata. python -B Tools/verifica_passaggi_piano.py partita.log

0 = percorso documentato senza aiuti segnalati, 1 = insufficiente o assistito,
2 = errore o sessione incoerente. Nessun esito certifica la manualità.
Su 5087fcc PartitaTick entra direttamente nel piano, campiona la chiave e
termina per tempo o piano massimo. PERF mostra la posizione, non la causa.

PASSO_PIANO è una proposta per le azioni confermate, assente in 5087fcc.
[PASSO_PIANO] id=<32 hex> seq=1 aiuti=0 da=0 a=1 via=gabbia
[PASSO_PIANO] id=<32 hex> seq=2 aiuti=0 da=1 a=1 via=chiave
[PASSO_PIANO] id=<32 hex> seq=3 aiuti=0 da=1 a=2 via=uscita
Alternative: argano all'ingresso, corda o pietra al ritorno (1 -> 0).
"""
import argparse
import json
from pathlib import Path
import re

PREFISSO = re.compile(r"^(?:\[[0-9.:-]+\]\[ *\d+\])?(?:LogTemp|LogInit): (?:Display: |Warning: )?")
PARAMETRI = re.compile(r"durata (\d+) s, piani (\d+)-(\d+)(, invulnerabile)?")
NOTA = re.compile(r"\[ *(\d+\.\d)s piano (\d+)\] (.+)")
VITA = re.compile(r"vita -?\d+/\d+, chiave ([01]), uccisi -?\d+, nemico più vicino .+ a \d+ m")
FINE = re.compile(r"FINE: piano raggiunto (\d+), nemici uccisi -?\d+, morti (\d+), blocchi (\d+), monete -?\d+")
PERF = re.compile(r"\| (Soglia|piano (\d+)) \(-?\d+ -?\d+ -?\d+\) \| ms:")
RIPRESA = re.compile(r"\[RIPRESA\] id=(\d+) letto=([01]) monete=-?\d+ livello=\d+ profondo=(\d+) checkpoint=\d+ verifica=([01])")
PASSO = re.compile(r"\[PASSO_PIANO\] id=([A-Fa-f0-9]{32}) seq=([1-9]\d{0,8}) aiuti=(\d{1,10}) "
                   r"da=([01]) a=([012]) via=(gabbia|argano|chiave|uscita|corda|pietra)")
VIE = {"gabbia": (0, 1), "argano": (0, 1), "chiave": (1, 1),
       "uscita": (1, 2), "corda": (1, 0), "pietra": (1, 0)}
ORDINE = ({"gabbia", "argano"}, {"chiave", "corda", "pietra"}, {"uscita", "corda", "pietra"})


def analizza(righe):
    """Le prove riportano il numero della prima riga pertinente, a partire da uno."""
    prove, aiuti, errori = {}, {}, {}
    ultimo = inizio = limite = durata = tempo = fine = None
    accesso = motivo_fine = None
    comandi = note = morti = blocchi = campioni = 0
    id_qa = id_ripresa = id_passo = None
    ripresa = lettura = automatica = False
    con_chiave = False
    costruito = None
    salto = None
    sequenza, contatore = [], 0
    riga = 0

    def errore(causa):
        errori.setdefault(causa, riga)

    def prova(nome):
        prove.setdefault(nome, riga)

    def osserva(piano):
        nonlocal ultimo, salto, con_chiave, costruito
        if not 0 <= piano <= 101:
            errore("piano_fuori_intervallo")
            return
        if sequenza and sequenza[-1] in ("gabbia", "argano", "chiave") and piano != 1:
            errore("uscita_senza_marcatore")
        if piano == 1:
            costruito = None
        if salto is not None and piano != ultimo:
            if piano == salto:
                prova("destinazione_salto")
            else:
                errore("destinazione_salto_incoerente")
            salto = None
        elif ultimo == 1 and piano == 2:
            prova("cambio_1_2_osservato")
            if con_chiave:
                prova("piano_2_dopo_chiave")
        elif ultimo == 1 and piano == 0:
            prova("ritorno_a_soglia_osservato")
            if con_chiave:
                prova("soglia_dopo_chiave")
        if piano != 1 or ultimo != 1:
            con_chiave = False
        if piano == 1:
            prova("presenza_piano_1")
        ultimo = piano

    for riga, raw in enumerate(righe, 1):
        s = PREFISSO.sub("", raw.rstrip("\r\n").removeprefix("\ufeff"), count=1)
        if re.search(r"Fatal error:|Unhandled Exception|LowLevelFatalError|Assertion failed:", s, re.I):
            errore("arresto_anomalo")
        if s.startswith("Command Line:"):
            comandi += 1
            if comandi > 1 or durata or note or sequenza or ultimo is not None:
                errore("piu_sessioni")
            opzioni = set(re.findall(r'(?:^|[\s"])-([a-z]+)(?=[=\s"]|$)', s.lower()))
            automatica = "partita" in opzioni
            lettura = "rileggipartita" in opzioni
            if "partitadio" in opzioni:
                aiuti["invulnerabile"] = riga
            if opzioni & {"collaudo", "foto", "camminata", "prova", "provadiscesa", "arena",
                          "annotastrati", "salta", "guidata", "provaripresa", "provastoria", "girodecine"}:
                prova("modo_prova")
            if m := re.search(r"(?:^|\s)-provaripresa=(\d+)(?=\s|$)", s, re.I):
                id_qa = m[1]
            continue
        if s.startswith("[TRACCIA_GOLA]"):
            errore("traccia_interrotta")
        if m := re.fullmatch(r"\[Gola\] piano (\d+): \d+ caselle calpestabili, \d+ mostri", s):
            # La generazione non è una visita. Serve un riscontro successivo.
            costruito = int(m[1])
            if costruito in (1, 2):
                prova(f"generato_{costruito}")
            continue
        if s.startswith("[ANOMALIA]"):
            prova("anomalia")
            copie = re.search(r" ultima sicura \([^)]+\) su (\d+)$", s)
            fermo = re.search(r" fermo (\d+\.\d)s ", s)
            if not copie:
                errore("anomalia_incompleta")
            elif int(copie[1]):
                if "bloccato (spinge ma non si muove)" not in s:
                    aiuti.setdefault("riposizionamento", riga)
                elif not fermo or float(fermo[1]) >= 10:
                    # La durata della spinta è arrotondata a un decimale.
                    aiuti.setdefault("riposizionamento_possibile", riga)
            continue
        if s.startswith("[RIPRESA]"):
            m = RIPRESA.fullmatch(s)
            scrittura = re.fullmatch(r"\[RIPRESA\] id=(\d+) scrittura monete=-?\d+ livello=\d+ profondo=\d+ checkpoint=\d+", s)
            if not (m or scrittura) or id_ripresa is not None or fine:
                errore("record_ripresa_incoerente")
                continue
            id_ripresa = (m or scrittura)[1]
            if id_qa and id_qa != id_ripresa:
                errore("slot_diverso")
            if m:
                ripresa = True
                prova("lettura_slot")
                if m[2] != "1" or m[4] != "1" or int(m[3]) < (inizio or 1) or note or sequenza:
                    errore("ripresa_non_verificata")
            else:
                prova("scrittura_slot")
            continue
        if s.startswith("[PERF] ") and not fine:
            if m := PERF.search(s):
                osserva(int(m[2] or 0))
            continue
        if s.startswith("[PASSO_PIANO]"):
            m = PASSO.fullmatch(s)
            if not m or not int(m[1], 16) or fine:
                errore("marcatore_non_valido")
                continue
            ident, seq, totale, da, a, via = m.groups()
            if (ident != (id_passo or ident) or int(seq) != len(sequenza)+1
                    or not contatore <= int(totale) <= 2147483647):
                errore("sessione_ordine_o_aiuti")
                continue
            if (len(sequenza) >= 3 or via not in ORDINE[len(sequenza)]
                    or (int(da), int(a)) != VIE[via] or ultimo not in (None, int(da))
                    or (not sequenza and (accesso or ripresa or lettura or "presenza_piano_1" in prove))
                    or (len(sequenza) == 2 and (sequenza[-1] != "chiave" or not con_chiave))):
                errore("passaggio_fuori_ordine")
                continue
            id_passo, contatore = ident, int(totale)
            if contatore:
                aiuti.setdefault("contatore", riga)
            sequenza.append(via)
            prova(via)
            if len(sequenza) == 1:
                accesso = via
            osserva(int(a))
            if via == "chiave":
                con_chiave = True
            continue
        if not s.startswith("[PARTITA]"):
            continue
        corpo = s.removeprefix("[PARTITA] ")
        if fine:
            errore("note_dopo_fine")
            continue
        if m := PARAMETRI.fullmatch(corpo):
            if durata is not None or note or sequenza:
                errore("piu_sessioni")
            durata, inizio, limite = map(int, m.groups()[:3])
            automatica = True
            if not 1 <= inizio <= 100 or limite < inizio or not durata:
                errore("limiti_non_validi")
            if m[4]:
                aiuti.setdefault("invulnerabile", riga)
            continue
        m = NOTA.fullmatch(corpo)
        if not m:
            errore("nota_incompleta")
            continue
        note += 1
        automatica = True
        t, piano, testo = float(m[1]), int(m[2]), m[3]
        if tempo is not None and t < tempo:
            errore("tempo_regredito")
        tempo = t
        if piano > 101:
            errore("piano_fuori_intervallo")
        if m := FINE.fullmatch(testo):
            fine = dict(riga=riga, secondi=t, piano=piano, morti=int(m[2]), blocchi=int(m[3]))
            if int(m[1]) != piano or morti != fine["morti"] or blocchi != fine["blocchi"]:
                errore("riepilogo_incoerente")
            elif piano == 2 and costruito == 2 and ultimo == 1:
                osserva(2)
            if durata is not None:
                # DurataSec è stampata senza decimali, PartitaT ne ha uno.
                if piano > limite:
                    motivo_fine = "limite_piano" if t < durata - 0.5 else "limite_piano_e_tempo_possibile"
                elif t >= durata - 0.5:
                    motivo_fine = "timeout"
                else:
                    errore("fine_prematura")
            continue
        if m := re.fullmatch(r"(ri)?scendo al piano (\d+)", testo):
            if piano != int(m[2]) or piano != (inizio or piano) or piano == 0:
                errore("ingresso_incoerente")
            if m[1]:
                prova("rientro_automatico")
                aiuti.setdefault("rientro_automatico", riga)
            elif accesso or note != 1 or ripresa or lettura:
                errore("secondo_avvio_o_ripresa")
            else:
                accesso = "diretto"
                prova("ingresso_diretto")
            ultimo = None
            osserva(piano)
        elif testo == "ripresa verificata, rientro nel piano":
            if not ripresa or accesso or note != 1 or piano != inizio:
                errore("ripresa_senza_verifica")
            accesso = "ripresa"
            prova("rientro_da_slot")
            osserva(piano)
        elif m := re.fullmatch(r"salto al piano (\d+) \(giro dei biomi\)", testo):
            osserva(piano)
            if salto or int(m[1]) != piano + 1 or not 1 <= piano < 100:
                errore("salto_incoerente")
            salto = int(m[1])
            aiuti.setdefault("salto_automatico", riga)
            prova("salto_automatico")
        elif testo == "MORTO":
            morti += 1
            prova("morte")
            con_chiave = False
            ultimo = None
        elif m := VITA.fullmatch(testo):
            campioni += 1
            osserva(piano)
            if piano == 1:
                con_chiave = m[1] == "1"
                prova("chiave_presente" if m[1] == "1" else "chiave_assente")
        elif testo.startswith("BLOCCATO a ("):
            blocchi += 1
            prova("blocco")
        elif not testo.startswith(("caccio il portatore della chiave:", "bevo l'acqua benedetta",
                                   "NON RIESCO A COLPIRE ", "aggiramento scale interrotto, ricalcolo",
                                   "deviazione percorsa a (", "scale: guida (")):
            errore("nota_sconosciuta")

    if lettura and not ripresa:
        errore("manca_lettura_slot")
    continua = not (errori or morti or ripresa or "rientro_automatico" in prove or "salto_automatico" in prove)
    completa = continua and len(sequenza) == 3
    valida = completa and not aiuti and not automatica and not id_ripresa and "modo_prova" not in prove
    stato = ("non_valida" if errori else "sequenza_documentata" if completa else
             "parziale" if prove or fine else "nessuna_prova")
    return dict(stato=stato, automatica=automatica, accesso=accesso, ripresa=ripresa,
                id_slot_qa=id_ripresa, durata_prevista=durata, limite_piano=limite,
                prima_discesa_giocata=bool(sequenza) and not errori,
                chiave_1_osservata="chiave_presente" in prove or "chiave" in prove,
                piano_2_osservato_dopo_chiave="piano_2_dopo_chiave" in prove and not errori,
                soglia_osservata_dopo_chiave="soglia_dopo_chiave" in prove and not errori,
                chiave_1_raccolta="chiave" in prove and not errori,
                uscita_1_2_giocata="uscita" in prove and continua,
                ritorno_volontario=bool({"corda", "pietra"} & prove.keys()) and continua,
                aiuti=aiuti, morti=morti, blocchi=blocchi, campioni_vita=campioni,
                fine=fine, motivo_fine=motivo_fine or ("indeterminato" if fine else "incompleta"),
                sequenza=sequenza, id_passaggi=id_passo, prove=prove, errori=errori,
                riscontro_completo=valida, partita_manuale_certificata=False)


def leggi(file):
    p = Path(file)
    prima = p.stat()
    if not p.is_file():
        raise ValueError("Scegli un solo file di log.")
    with p.open("rb") as f:
        if prima.st_size:
            f.seek(-1, 2)
            if f.read(1) != b"\n":
                raise ValueError("Ultima riga troncata.")
            f.seek(0)
        risultato = analizza(r.decode("utf-8", errors="replace") for r in f)
    dopo = p.stat()
    if (prima.st_ino, prima.st_mtime_ns, prima.st_size) != (dopo.st_ino, dopo.st_mtime_ns, dopo.st_size):
        raise ValueError("Log cambiato durante la lettura.")
    return risultato


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    try:
        esito = leggi(parser.parse_args(argv).log)
    except (OSError, ValueError) as exc:
        print(json.dumps(dict(stato="errore_lettura", riscontro_completo=False, motivo=str(exc))))
        return 2
    print(json.dumps(esito, indent=2))
    if esito["errori"]:
        return 2
    return 0 if esito["riscontro_completo"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
