"""Esamina un solo file di Saved/Tracce senza avviare il gioco.

Uso dalla radice del progetto: python -B Tools/collauda_percorso.py Saved/Tracce/<id>.txt
0 = manuale integrale da confermare, 1 = prova insufficiente, 2 = errore.
Un file locale non certifica da solo né la provenienza né la vittoria.
"""
import argparse
import json
from pathlib import Path
import re

if __package__:
    from . import verifica_percorso as vp
else:
    import verifica_percorso as vp


def scegli(file):
    """Niente ricerca del tentativo più recente, concatenazione o log UE."""
    p = Path(file)
    if p.parent == Path("."):
        p = Path("Saved/Tracce") / p
    if p.is_symlink():
        raise ValueError("Scegli il file originale, senza collegamenti.")
    p = p.resolve(strict=True)
    if p.parent.name != "Tracce" or p.parent.parent.name != "Saved" or not p.is_file():
        raise ValueError("Serve un singolo file nella cartella Saved/Tracce.")
    if not re.fullmatch(r"[a-fA-F0-9]{32}\.txt", p.name) or not int(p.stem, 16):
        raise ValueError("Nome atteso dal gioco: 32 cifre esadecimali e .txt.")
    return p


def attesi(eventi):
    """Alternative dopo il prefisso già convalidato. Non inventare tappe pre-caricamento."""
    if not eventi:
        return sorted(vp.AVVII)
    ripresa = eventi[0] == "inizio ripresa"
    if ripresa and len(eventi) == 1:
        return ["ingresso N", "avamposto N", "finale_fondo 101"]
    passi = tuple(eventi[1:])
    prossimi = set()
    for percorso in vp.PERCORSI:
        if ripresa:
            if passi[0] not in percorso:
                continue
            percorso = percorso[percorso.index(passi[0]):]
        if len(passi) < len(percorso) and percorso[:len(passi)] == passi:
            prossimi.add(percorso[len(passi)])
    # Il lettore riconosce le vecchie tracce, ma il gioco attuale non emette questo evento.
    prossimi.discard("cuore_acceso")
    return sorted(prossimi)


def suggerimento(evento):
    if evento.startswith("inizio "):
        return "Manca l'avvio del tentativo."
    if evento.startswith("ingresso "):
        return "Verificare il caricamento del piano dopo l'interazione di discesa."
    if evento.startswith("chiave "):
        return "Verificare la raccolta della chiave del piano."
    if evento.startswith("tana_aperta "):
        return "Verificare l'apertura della tana con la chiave."
    if evento.startswith("ninna_"):
        return "Al 100 controllare la coppia e, per Canta, i sette versi e la divinità rimasta."
    if evento.startswith("padroni_sconfitti "):
        return "Controllare l'esito dello scontro nella tana."
    if evento.startswith("uscita_giocata "):
        return "Verificare l'interazione con l'uscita o il gancio della Bocca."
    if "avamposto" in evento:
        return "Controllare ingresso e discesa dall'avamposto."
    return {
        "finale_fondo 101": "Controllare il passaggio dall'uscita del 100 al fondo della Gola.",
        "abel_prima_fase": "Controllare la conclusione della prima fase di Abel al 101.",
        "offerta_accettata": "L'offerta è facoltativa. Verificare anche la fase a Soglia.",
        "soglia_servi_superata": "Verificare il superamento dei servi a Soglia.",
        "gigante_qte 7/7": "Controllare il completamento dei sette comandi del gigante.",
        "finale_gigante": "Controllare il caricamento dell'interno del gigante.",
        "vene 3/3": "Controllare che sia registrata la terza vena.",
        "bevi": "Bevi richiede onore negativo. Se l'offerta è stata accettata, Brucia è escluso.",
        "abel_seconda_fase": "Dopo il canto Abel resta al 101 senza risvegliare il gigante.",
        "abel_riemerso": "Senza alleanza deve ancora avvenire il duello con Abel.",
        "abel_sconfitto": "Controllare la conclusione effettiva dello scontro con Abel.",
        "fine finale_fatto": "Manca la chiusura del finale, anche se Abel risulta sconfitto.",
    }.get(evento, "Verificare il passaggio indicato nel registro della stessa partita.")


def collauda(file):
    p = scegli(file)
    prima = p.stat()
    letti = []
    errore_formato = None

    def righe(f):
        nonlocal errore_formato
        # Il produttore scrive record ASCII terminati da LF, evento lungo al massimo 32.
        # Una riga incompleta non deve diventare la chiusura della partita.
        while raw := f.readline(256):
            if not raw.endswith(b"\n") or b"\r" in raw or not raw.isascii():
                errore_formato = "Riga troncata o formato diverso dallo scrittore del gioco."
                yield ""
                return
            s = raw[:-1].decode("ascii")
            m = vp.RECORD.fullmatch(s)
            if not m:
                errore_formato = "Record malformato o estraneo."
            elif m[1].lower() != p.stem.lower():
                errore_formato = "ID diverso dal nome del file, possibile miscela di tentativi."
            elif int(m[4]) > 2147483647 or str(int(m[3])) != m[3]:
                errore_formato = "Tempo o contatore incompatibile con GolaTraccia.cpp."
            if errore_formato:
                yield ""
                return
            letti.append(m)
            yield s

    with p.open("rb") as f:
        verifica = vp.verifica_traccia(righe(f))
    dopo = p.stat()
    if (prima.st_ino, prima.st_size, prima.st_mtime_ns) != (dopo.st_ino, dopo.st_size, dopo.st_mtime_ns):
        raise ValueError("Traccia modificata durante la lettura. Ripetere a scrittura terminata.")

    # Il lettore si arresta sul primo errore. In caso di calo degli aiuti il suo
    # numero di riga indica il valore precedente, non il primo record da escludere.
    errore = verifica["stato"] == "non_valida"
    scarto = letti.pop() if errore and not errore_formato else None
    prefisso = vp.verifica_traccia(m[0] for m in letti) if errore else verifica
    eventi = [m[5] for m in letti]
    prossimi = attesi(eventi)
    ultima = None
    if letti:
        m = letti[-1]
        ultima = dict(riga=len(letti), evento=m[5], ms=int(m[3]))
    piano = next((int(e.split()[1]) for e in reversed(eventi)
                  if e.startswith(("ingresso ", "finale_fondo "))), None)

    esclusioni = []
    if errore:
        esclusioni.append(errore_formato or verifica["motivo"])
    if prefisso["ripresa"]:
        esclusioni.append("Ripresa. Il percorso precedente non è documentato.")
    if prefisso["avvio"] in ("prova", "guidata"):
        esclusioni.append("Avvio di prova o guidato.")
    if prefisso["aiuti"]:
        esclusioni.append("Aiuti registrati.")
    if prefisso["storica"]:
        esclusioni.append("Formato storico senza scelta esplicita al cuore.")
    if not prefisso["fine_osservata"]:
        esclusioni.append("Manca la chiusura del finale.")
    candidata = (not esclusioni and verifica["percorso_verificabile"]
                 and verifica["avvio"] == "manuale" and verifica["sequenza_completa"]
                 and verifica["ramo"] is not None)

    anomalia = None
    if errore:
        anomalia = dict(riga=len(letti)+1, evento=scarto[5] if scarto else None,
                        motivo=errore_formato or verifica["motivo"])
    nota = suggerimento(prossimi[0]) if prossimi else None
    if prefisso["ripresa"] and len(eventi) == 1:
        nota = "Serve una tappa riconoscibile dopo il caricamento del salvataggio."
    if (scarto and prefisso["ripresa"] and len(eventi) == 1
            and scarto[5] in ("gigante_qte 7/7", "finale_gigante")):
        nota = ("Ripresa durante il finale possibile in FinaleRiprendi. "
                "Questo ingresso non è supportato dal verificatore.")
    elif errore and prefisso["fine_osservata"]:
        nota = "Dati dopo la chiusura. Non unire tentativi diversi."
    elif prefisso["storica"]:
        nota = "La traccia storica non distingue Brucia da Bevi."
    elif candidata:
        nota = "Controllare provenienza, slot e riscontri di gioco della stessa sessione."

    return dict(file=str(p), id_file=p.stem, stato=verifica["stato"],
                avvio=prefisso["avvio"], modalita=prefisso["modalita"],
                aiuti=prefisso["aiuti"], prima_assistenza=prefisso["prima_assistenza"],
                ripresa=prefisso["ripresa"], ramo=prefisso["ramo"],
                offerta_accettata=prefisso["offerta_accettata"], storica=prefisso["storica"],
                ultimo_ingresso=piano, ultima_tappa=ultima, prima_anomalia=anomalia,
                primo_passaggio_mancante=prossimi, indicazione=nota, esclusioni=esclusioni,
                manuale_da_confermare=candidata, provenienza_verificata=False,
                vittoria_certificata=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traccia", type=Path, help="Percorso del file oppure nome in Saved/Tracce")
    args = parser.parse_args(argv)
    try:
        esito = collauda(args.traccia)
    except (OSError, ValueError, RuntimeError) as exc:
        esito = dict(stato="errore_lettura", motivo=str(exc), manuale_da_confermare=False,
                     vittoria_certificata=False)
    print(json.dumps(esito, indent=2))
    if esito["stato"] in ("non_valida", "errore_lettura"):
        return 2
    return 0 if esito["manuale_da_confermare"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
