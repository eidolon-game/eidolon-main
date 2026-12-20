"""Valuta una sola sessione LaGola. Nessun avvio del gioco, nessuna scrittura.

I log correnti sono campioni, mai una ricevuta di vittoria. --traccia verifica
la sequenza dichiarata, senza autenticare il file o attestare una vittoria.
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

NOTA = re.compile(r"\[\s*([0-9]{1,9}\.[0-9])s piano (-?[0-9]{1,5})\] (.+)")
PARAMETRI = re.compile(r"durata [0-9]+ s, piani ([0-9]{1,4})-[0-9]+(, invulnerabile)?")
FINE = re.compile(r"FINE: piano raggiunto (-?[0-9]{1,5}), nemici uccisi -?[0-9]+, "
                  r"morti ([0-9]{1,9}), blocchi ([0-9]{1,9}), monete -?[0-9]+")
PREFISSO = re.compile(r"^(?:\[[0-9.:-]+\]\[ *[0-9]+\])?"
                      r"(?:LogTemp|LogInit): (?:Warning: |Display: |Log: )?")
ERRORE = re.compile(r"Fatal error:|Unhandled Exception|Assertion failed:|LowLevelFatalError",
                    re.IGNORECASE)
MODI = {"collaudo", "foto", "camminata", "annotastrati", "girodecine", "arena",
        "provaripresa", "rileggipartita", "provastoria"}


def analizza(righe):
    """Analisi dei log UE o di partita.txt. Le righe di file diversi non si uniscono."""
    modi, aiuti, rischi, errori = {}, {}, {}, {}
    piani, cambi, salti, blocchi, prime_note = [], [], [], [], {}
    campioni, generati, chiavi = set(), set(), set()
    conteggi = Counter()
    inizio = fine = parametri = tempo = None
    numero = 0

    for numero, raw in enumerate(righe, 1):
        riga = raw.strip().removeprefix("\ufeff")
        if not riga:
            continue
        if ERRORE.search(riga):
            errori.setdefault("arresto_anomalo", numero)
        s = PREFISSO.sub("", riga, count=1)
        if s.startswith("Command Line:"):
            conteggi["comandi"] += 1
            if conteggi["comandi"] > 1:
                errori.setdefault("piu_avvii", numero)
            opzioni = set(re.findall(r'(?:^|[\s"])-([a-z]+)(?=[=\s"]|$)', s.lower()))
            for modo in sorted(opzioni & MODI):
                modi.setdefault(modo, numero)
            if "partitadio" in opzioni:
                aiuti.setdefault("invulnerabile", numero)
            if "partita" in opzioni:
                modi.setdefault("partita_automatica", numero)
            continue
        if s.startswith("PARTITA AUTOMATICA"):
            conteggi["intestazioni"] += 1
            if conteggi["intestazioni"] > 1 or tempo is not None:
                errori.setdefault("piu_sessioni", numero)
            modi.setdefault("partita_automatica", numero)
            continue
        if s.startswith(("COLLAUDO LA GOLA", "[TEST]", "[COLLAUDO]")) or re.match(
                r"(OK|KO)\s+Finale: Abel", s):
            modi.setdefault("collaudo", numero)
            if "Finale: Abel" in s:
                modi.setdefault("prova_isolata_abel", numero)
            continue
        if s.startswith(("CAMMINATA A PIEDI", "[CAMMINATA]")):
            modi.setdefault("camminata", numero)
            continue
        if m := re.match(r"\[PRECARICA\] giro: piano ([0-9]{1,4}) costruito", s):
            modi.setdefault("annotastrati", numero)
            aiuti.setdefault("ingresso_diretto_precarica", numero)
            generati.add(int(m[1]))
            continue
        if m := re.match(r"\[MEMORIA\] fase=piano piano=([0-9]{1,4}) ", s):
            generati.add(int(m[1]))
            continue
        if s.startswith("[RIPRESA]") and "verifica=0" in s:
            errori.setdefault("ripresa_fallita", numero)
        if s.startswith(("[ARENA]", "[FOTO]", "[CLIP]", "[RIPRESA]", "[PROVASTORIA]")):
            modi.setdefault(s[1:s.index("]")].lower(), numero)
            continue
        if s.startswith("[ANOMALIA]"):
            conteggi["anomalie"] += 1
            # GolaSentinella non sposta chi spinge contro un muro.
            if "bloccato (spinge ma non si muove)" not in s:
                if re.search(r"ultima sicura \([^)]+\) su [1-9][0-9]*$", s):
                    aiuti.setdefault("rientro_sentinella", numero)
                elif not s.endswith(" su 0"):
                    rischi.setdefault("anomalia_incompleta", numero)
            continue
        if s.startswith("[PERF]"):
            if m := re.search(r"\| piano ([0-9]{1,4}) \(", s):
                campioni.add(int(m[1]))
            if m := re.search(r"\| interno:(finale_fondo|finale_gigante|avamposto) ", s):
                conteggi[m[1]] += 1
            continue
        if m := re.match(r"\[Gola\] piano ([0-9]{1,4}): [0-9]+ caselle calpestabili,", s):
            generati.add(int(m[1]))
            continue
        if s.startswith(("[PERCORSO_GOLA]", "[RAGGIUNGIBILE]", "[SEZIONI]")):
            conteggi["diagnostica_mappa"] += 1
            continue

        marcata = s.startswith("[PARTITA]")
        nota = s.removeprefix("[PARTITA]").strip()
        if marcata and (m := PARAMETRI.fullmatch(nota)):
            if parametri is not None or tempo is not None:
                errori.setdefault("piu_sessioni", numero)
            parametri = int(m[1])
            modi.setdefault("partita_automatica", numero)
            if m[2]:
                aiuti.setdefault("invulnerabile", numero)
            continue
        m = NOTA.fullmatch(nota)
        if not m:
            if marcata or re.match(r"\[\s*[0-9.]+s piano\b", nota):
                errori.setdefault("nota_illeggibile", numero)
            continue

        modi.setdefault("partita_automatica", numero)
        t, piano, testo = float(m[1]), int(m[2]), m[3]
        if fine is not None:
            errori.setdefault("note_dopo_fine", numero)
        if tempo is not None and t < tempo:
            errori.setdefault("tempo_regredito", numero)
        tempo = t
        if not 0 <= piano <= 101:
            errori.setdefault("piano_fuori_intervallo", numero)
        prime_note.setdefault(piano, numero)
        if not piani or piani[-1] != piano:
            if piani and piano > piani[-1] + 1 and not testo.startswith("riscendo al piano "):
                cambi.append({"riga": numero, "da": piani[-1], "a": piano})
            if piani and piano < piani[-1]:
                conteggi["ritorni"] += 1
            piani.append(piano)

        if m := re.fullmatch(r"(ri)?scendo al piano ([0-9]{1,4})", testo):
            if int(m[2]) != piano or not 1 <= piano <= 100:
                errori.setdefault("ingresso_incoerente", numero)
            if m[1]:
                conteggi["rientri"] += 1
            else:
                if inizio is not None or conteggi["note"]:
                    errori.setdefault("nuovo_inizio", numero)
                inizio = piano
                if parametri is not None and parametri != piano:
                    errori.setdefault("parametri_incoerenti", numero)
        elif m := re.fullmatch(r"salto al piano ([0-9]{1,4})(?: \(giro dei biomi\))?", testo):
            salti.append({"riga": numero, "da": piano, "a": int(m[1])})
            aiuti.setdefault("salto_forzato", numero)
            if not 1 <= piano < 100 or int(m[1]) != piano + 1:
                errori.setdefault("salto_incoerente", numero)
        elif testo.startswith("salto al piano"):
            errori.setdefault("salto_illeggibile", numero)
        elif testo.startswith("ripresa verificata"):
            modi.setdefault("ripresa", numero)
        elif testo == "MORTO":
            conteggi["morti"] += 1
        elif testo.startswith("BLOCCATO a "):
            rischi.setdefault("tentativo_sblocco_automatico", numero)
            blocchi.append({"riga": numero, "s": t, "piano": piano, "dettaglio": testo})
        elif testo.startswith("NON RIESCO A COLPIRE"):
            conteggi["bersagli_abbandonati"] += 1
        elif testo.startswith("vita "):
            if ", chiave 1," in testo:
                chiavi.add(piano)
        elif m := FINE.fullmatch(testo):
            fine = int(m[1])
            if (fine, int(m[2]), int(m[3])) != (piano, conteggi["morti"], len(blocchi)):
                errori.setdefault("riepilogo_incoerente", numero)
        elif testo.startswith("FINE:"):
            errori.setdefault("riepilogo_illeggibile", numero)
        elif not testo.startswith(("caccio il portatore", "bevo l'acqua")):
            rischi.setdefault("nota_sconosciuta", numero)
        conteggi["note"] += 1

    lacune = []
    if not piani:
        lacune.append("nessuna_nota_partita")
    else:
        if inizio != 1:
            lacune.append("partenza_da_1_non_documentata")
        if parametri is None:
            lacune.append("parametri_assenti")
        if fine is None:
            lacune.append("riepilogo_assente")
        if cambi:
            lacune.append("passaggi_non_osservati")
        if not set(range(1, 101)).issubset(piani):
            lacune.append("copertura_1_100_incompleta")
    lacune.extend(["discese_e_padroni_non_attestati", "assenza_aiuti_non_attestata",
                   "sconfitta_finale_abel_non_attestata"])
    if errori:
        stato = "non_valida"
    elif salti:
        stato = "salti_forzati"
    elif aiuti:
        stato = "assistita"
    elif modi.keys() - {"partita_automatica"}:
        stato = "prova_tecnica"
    elif piani or campioni or conteggi["finale_fondo"] or conteggi["finale_gigante"]:
        stato = "parziale"
    else:
        stato = "nessuna_prova"
    return dict(stato=stato, vittoria_verificata=False, righe=numero, modi=modi,
                inizio=inizio, fine=fine, piani_osservati=piani, prime_note=prime_note, salti=salti,
                discontinuita=cambi, aiuti=aiuti, rischi=rischi, errori=errori,
                lacune=lacune, blocchi=blocchi, conteggi=dict(conteggi),
                chiave_osservata=sorted(chiavi), piani_generati=sorted(generati),
                piani_perf=sorted(campioni))


AVVII = {"inizio nuova_partita": "manuale", "inizio guidata": "guidata",
         "inizio prova": "prova", "inizio ripresa": "ripresa"}
NINNE = ("ninna_nyx", "ninna_erebo")


def percorso_atteso(ramo="cuore_acceso", offerta=False):
    """Senza argomenti conserva il percorso storico completo, inclusa la chiusura."""
    if ramo not in (*NINNE, "brucia", "bevi", "cuore_acceso") or (offerta and ramo != "bevi"):
        raise ValueError("ramo o offerta incompatibili")
    yield "inizio nuova_partita"
    for piano in range(1, 101):
        yield f"ingresso {piano}"
        yield f"chiave {piano}"
        if piano % 10 == 0:
            yield f"tana_aperta {piano}"
            if piano == 100 and ramo in NINNE:
                yield ramo
            else:
                yield f"padroni_sconfitti {piano}"
        yield f"uscita_giocata {piano}"
        if piano in (20, 40, 60, 80):
            yield f"avamposto {piano}"
            yield f"discesa_avamposto {piano}"
    yield from ("finale_fondo 101", "abel_prima_fase")
    if ramo in NINNE:
        yield "abel_seconda_fase"
    else:
        if offerta:
            yield "offerta_accettata"
        yield from ("soglia_servi_superata", "gigante_qte 7/7", "finale_gigante",
                    "vene 3/3", ramo)
        if not offerta:
            yield "abel_riemerso"
    yield from ("abel_sconfitto", "fine finale_fatto")


# Ogni sequenza è completa. Un evento può solo ridurre le alternative rimaste.
# La prima riga identifica l'avvio e viene verificata separatamente.
PERCORSI = tuple(tuple(percorso_atteso(ramo, offerta))[1:] for ramo, offerta in (
    ("brucia", False), ("bevi", False), ("bevi", True),
    ("ninna_nyx", False), ("ninna_erebo", False), ("cuore_acceso", False),
))
RECORD = re.compile(r"id=([a-zA-Z0-9_-]{1,64}) seq=([1-9][0-9]{0,8}) "
                    r"ms=([0-9]{1,16}) aiuti=(0|[1-9][0-9]{0,9}) evento=(.+)")


def verifica_traccia(righe):
    """Controlla ordine e ramo dichiarati. Un file da solo non prova la provenienza."""
    sessione = avvio = ramo = prima_assistenza = None
    numero = aiuti = posizione = 0
    ultimo_ms = ingresso_ms = -1
    offerta = storica = finita = False
    possibili = PERCORSI

    def esito(stato, motivo, riga):
        modalita = "assistita" if avvio == "prova" or aiuti else avvio
        return dict(stato=stato, motivo=motivo, riga=riga, sessione=sessione,
                    avvio=avvio, modalita=modalita, aiuti=aiuti,
                    prima_assistenza=prima_assistenza, ramo=ramo, storica=storica,
                    offerta_accettata=offerta, ripresa=avvio == "ripresa", fine_osservata=finita,
                    sequenza_completa=finita and avvio != "ripresa" and stato != "non_valida",
                    percorso_verificabile=stato == "traccia_coerente",
                    provenienza_verificata=False)

    def alternative():
        return " oppure ".join(sorted({p[posizione] for p in possibili}))

    for numero, raw in enumerate(righe, 1):
        if finita:
            return esito("non_valida", "dati dopo la chiusura", numero)
        m = RECORD.fullmatch(raw.rstrip("\r\n"))
        if not m:
            return esito("non_valida", "formato o riga estranea", numero)
        if sessione is None:
            sessione = m[1]
        if sessione != m[1] or int(m[2]) != numero or int(m[3]) < ultimo_ms:
            return esito("non_valida", "sessione, ordine o tempo incoerenti", numero)
        if numero == 1 and int(m[3]) != 0:
            return esito("non_valida", "orologio iniziale non azzerato", numero)
        ultimo_ms = int(m[3])
        if int(m[4]) < aiuti:
            return esito("non_valida", f"aiuti diminuiti fra righe {numero-1} e {numero}", numero-1)
        aiuti = int(m[4])
        if aiuti and prima_assistenza is None:
            prima_assistenza = numero
        evento = m[5]
        if numero == 1:
            avvio = AVVII.get(evento)
            if not avvio:
                return esito("non_valida", "avvio sconosciuto o mancante", numero)
            continue

        if avvio == "ripresa" and numero == 2:
            # Una ripresa può cominciare più avanti. Nessun credito per il prefisso.
            if not evento.startswith(("ingresso ", "avamposto ", "finale_fondo ")) or evento not in PERCORSI[0]:
                return esito("non_valida", "ripresa senza ingresso identificabile", numero)
            posizione = PERCORSI[0].index(evento)

        compatibili = tuple(p for p in possibili if p[posizione] == evento)
        if not compatibili:
            return esito("non_valida", f"atteso {alternative()}", numero)
        possibili = compatibili
        posizione += 1
        if evento.startswith("ingresso ") or evento == "finale_fondo 101":
            ingresso_ms = ultimo_ms
        if (evento.startswith("uscita_giocata ") or evento == "abel_sconfitto") and ultimo_ms == ingresso_ms:
            return esito("non_valida", "durata nulla sul piano", numero)
        if evento in (*NINNE, "brucia", "bevi"):
            ramo = evento
        elif evento == "cuore_acceso":
            # Nessuna scelta esplicita nella traccia storica.
            storica = True
        elif evento == "offerta_accettata":
            offerta = True
        elif evento == "fine finale_fatto":
            finita = True

    if not numero:
        return esito("nessuna_prova", "manca l'avvio", 1)
    if avvio == "ripresa":
        return esito("ripresa", "sessione ripresa, discesa integrale non attestata", numero)
    if not finita:
        return esito("parziale", f"manca {alternative()}", numero + 1)
    if avvio == "prova" or aiuti:
        return esito("assistita", "avvio di prova o aiuti durante il percorso", prima_assistenza or 1)
    if avvio == "guidata":
        return esito("guidata", "sequenza completa in modalità guidata", numero)
    return esito("traccia_coerente", "controllare la provenienza della traccia", numero)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="un solo registro UTF-8, anche con BOM")
    parser.add_argument("--traccia", action="store_true",
                        help="legge una traccia dedicata con id, seq, ms, aiuti ed evento")
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf-8-sig") as f:
            rapporto = verifica_traccia(f) if args.traccia else analizza(f)
    except (OSError, UnicodeError) as exc:
        rapporto = dict(stato="errore_lettura", motivo=str(exc))
    rapporto["file"] = str(args.file)
    print(json.dumps(rapporto, indent=2))
    if rapporto["stato"] in ("errore_lettura", "non_valida"):
        return 2
    return 0 if rapporto.get("percorso_verificabile") else 1


if __name__ == "__main__":
    raise SystemExit(main())
