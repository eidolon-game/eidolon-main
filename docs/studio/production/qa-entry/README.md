# Verifica d'integrazione · Prima Discesa / Ingresso

17 dicembre 2026 UTC · 00 e QA · ramo locale `qa/00-entry-candidate`. **Esito positivo solo per sorgenti e simulazioni.** M1 e M2 aperte. Nessuna compilazione, esecuzione Win64, prova di salvataggio reale o accettazione visiva. Questo fascicolo si usa accanto ai tre checkout congelati. Nessun file dei tre candidati va sostituito con i file QA.

[Provenienza](provenance.json) · [Procedura Win64](win64.md) · [Cinque sovrapposizioni con 08](conflicts-08.md) · [Hash delle prove e dei file](SHA256SUMS)

## 1. Provenienza

| Candidato locale | Revisione Git confermata |
|---|---|
| Game | `d2def393a8f7d454c7a48b74ae0f8ed603577fb2` |
| Tools | `17c09447a56646c309cd2638013fc2a72e224a1f` |
| Docs | `89afc19ce14ee7b82293925e8e65c6200d4b0d85` |

Il [manifesto sorgente](provenance.json) specifica commit e tree di ogni checkout, basi Cloud e staging, SHA-256 di entrambi gli ZIP sorgente e dei sei bundle al loro interno. Per il launcher è registrato il digest ASCII con fine riga LF, incluso il newline finale, ricavato dalle sette righe della ricetta Game. Il manifesto del futuro pacchetto Studio resta separato. Nessuno degli ZIP sorgente contiene una build verificata.

Per ripristinare partire dal LEGGIMI di Eidolon-Prima-Discesa-Staging.zip e dalle tre basi Cloud autorizzate. Estrarre Eidolon-Prima-Discesa-Ingresso.zip accanto e usare il suo restore.sh su tre cloni dello staging in una destinazione nuova. Per la verifica usare Git, Python 3.10+, compilatore C++17 e PowerShell 7. Eseguire da questa cartella con ROOT uguale alla directory dei tre checkout puliti, ZIP alla cartella contenente i due ZIP.

```bash
set -eu
sha256sum -c SHA256SUMS
python3 -B verify.py "$ROOT" sources --archives "$ZIP"
```

[Risultato](evidence/source-check.json) · [Tre scambi di revisione rifiutati](evidence/provenance-rejections.log). Per ogni controllo negativo è stata presentata una directory temporanea che puntava a due copie corrette e a una del precedente staging. Il comando ha rifiutato il repository errato prima delle prove. La pulizia Git non rileva prodotti ignorati. Per compilare partire da un'altra copia nuova.

## 2. Contratto capitolo 3 → 4

[Prova esistente](evidence/boundary.log) · [Quattro regressioni aggiuntive](evidence/boundary-rejections.log). Riutilizzato Game/tests/campaign_route.cpp con assert attivi. Riven confermato, cursore 7, avvertimento alla Gilda e nessun finale. Il test tiene separati lo stato originale e la proposta. Prima della conferma non apre alcun piano. Con capitolo 4 confermato, obiettivi a zero ed entrambe le ricevute, il piano 1 implicito dà destinazione 2 e revisione 1. Rifiutati salto di piano e revisione superata. Una mappa mancante lascia lo stato invariato. La scrittura fallita è simulata trattenendo la proposta. La conversazione, la presenza del giocatore e la persistenza su disco richiedono UE.

```bash
out=$(mktemp -d)
c++ -std=c++17 -Wall -Wextra -Werror -pedantic -UNDEBUG "$ROOT/eidolon-game/tests/campaign_route.cpp" -o "$out/route"
"$out/route"
c++ -std=c++17 -Wall -Wextra -Werror -pedantic -I "$ROOT/eidolon-game/Source/Eidolon" boundary_rejections.cpp -o "$out/boundary"
"$out/boundary"
(cd "$ROOT/eidolon-game" && python3 -B -m unittest discover -s tests -p test_campaign_route.py -v)
```

Il file QA chiama direttamente CanFinishSecondDay e Plan del candidato. Copre quattro anomalie prima della conferma, una per volta. Ricevuta già emessa, credito obiettivo inatteso, piano già contabilizzato o Ricorda anticipato impediscono sia la chiusura del giorno sia l'accesso al viaggio. Non sono stati creati nuovi test di capitoli o finali.

## 3. Gate di consegna e riavvio

```bash
(cd "$ROOT/eidolon-game" && pwsh -NoProfile -File tests/test_campaign_cook.ps1)
(cd "$ROOT/eidolon-tools" && python3 -B -m unittest discover -s tests -p test_campaign_resume.py -v)
(cd "$ROOT/eidolon-tools" && python3 -B -m unittest discover -s tests -p test_descent_report.py -v)
python3 -B regress.py "$ROOT"
```

[Cook, 11 casi](evidence/cook.log) · [Sei test Tools esistenti](evidence/existing.log) · [Esiti per caso](evidence/regressions.log).

| Fonte | Esito osservato |
|---|---|
| Tools check_campaign_resume.py sul primo e sul secondo log | 16 rifiuti attesi con codice 1 e nessuna ricevuta di successo. Verificati mappa iniziale o ripresa errata, capitolo, cursore, revisione, obiettivo, scrittura al posto di caricamento, processo mancante o sovrapposto, identità, fallimento della scrittura e immobilità |
| Collegamento QA fra sorgenti, Studio e ricevuta | 8 rifiuti attesi per commit, mappa, UE, digest cook, startup nel cook, due launcher alterati e digest ZIP. Uno dei launcher aveva la riga corretta dopo un'uscita anticipata |
| Controlli positivi | Una coppia sintetica accettata dal verificatore esistente e un'associazione simulata accettata. Il test esercita anche i comandi package e link. Nessun eseguibile nella fixture. Playtest umano sempre pendente |

La registrazione alla Gilda usata per il riavvio è al capitolo 2. La verifica isolata del capitolo 3 → 4 non dimostra un secondo avvio in quel punto. Le sonde attuali non certificano il ripristino dettagliato del capitolo 4. Richiesto un controllo manuale dedicato.

## Decisione QA

Usare i gate di Game e Tools del candidato. Ricrearli in parallelo rischierebbe di produrre esiti diversi. Il controllo dei log da solo calcola il digest del file fornito e registra il commit dichiarato. Per questo il supplemento verifica il legame con il manifesto Studio e l'intero launcher prima dell'avvio, poi confronta la ricevuta del medesimo pacchetto. Non autentica l'origine dei log o il processo in esecuzione. Verificare anche il percorso osservato, l'archivio estratto e l'esito manuale. Nessuna automazione ha effettuato installazioni, acquisizioni o pubblicazioni.

I tre blocchi del protocollo Win64 hanno superato il [controllo sintattico PowerShell](evidence/protocol-syntax.log) su Linux. Nessuna operazione Windows eseguita.
