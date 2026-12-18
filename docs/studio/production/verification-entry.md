# Prima Discesa · ingresso campagna e ripresa · 17 dicembre 2026

[Indice](coordination-first-descent.md) · [Stato](first-descent.md) · [Campagna 08 e conflitti](handoff/08-integration.md) · [QA Win64](handoff/19-win64.md) · [Revisione visiva](handoff/visual-review-02.md).

## Stato verificato

Ramo locale `feature/00-campaign-entry-staging`. Discende dallo [staging](verification-staging.md) e include il supplemento Docs 819aa5f. Nessuna modifica ai candidati congelati, alla storia o ai master. M1, M2 e M3 restano aperte.

| Repo | Base di questo incremento | Revisione da usare |
|---|---|---|
| Game | 38a7e27f7db29da60d574f247881af05938c8554 | `d2def393a8f7d454c7a48b74ae0f8ed603577fb2` |
| Tools | ccb1114f0595d1503dae31f3e56765bd00cb63b0 | `17c09447a56646c309cd2638013fc2a72e224a1f` |
| Docs | 819aa5f63099896b6217d6991e4c241ec7bba222 | revisione contenente questo rapporto. Il bundle parte da 21bcadacc2e5de19a3f2bb2b78bec9e7bee7ffeb |

Da una directory contenente i tre repository ripristinati agli SHA di questo supplemento, eseguire con Python 3.10+, PowerShell 7, Git e un compilatore C++17

```sh
set -eu
(cd eidolon-game && python3 -B scripts/verify_portable.py)
(cd eidolon-game && pwsh -NoProfile -File tests/test_campaign_cook.ps1)
(cd eidolon-tools && python3 -B scripts/validate_project.py ../eidolon-game)
(cd eidolon-tools && python3 -B -m unittest discover -s tests -v)
(cd eidolon-tools && python3 -B scripts/check_crawler_r1.py)
(cd eidolon-docs/production/evidence-entry && sha256sum -c SHA256SUMS)
out=$(mktemp -d)
for suite in campaign_motion campaign_route; do
  c++ -std=c++17 -Wall -Wextra -Werror -pedantic -g -fsanitize=address,undefined \
    -fno-sanitize-recover=all "eidolon-game/tests/$suite.cpp" -o "$out/$suite"
  "$out/$suite"
done
```

| Controllo | Riscontro e limiti |
|---|---|
| [Game](evidence-entry/portable-final.log) | In copia separata pulita, 26 suite C++17 e 15 test Python superati. Verificati elenchi, layout e metadati dei generatori, incluse le modalità interattive di 2 e 5. Nessuna generazione UE |
| [Sanitizer](evidence-entry/san.log) | ASan e UBSan superati da campaign_motion e campaign_route. Nessuna prova di UBT o disco |
| [Cook](evidence-entry/cook-clean.log) | 11 casi su file sintetici in PowerShell 7.5.4 Linux. Al primo avvio la cache standard era in sola lettura. HOME temporanea scrivibile per il processo ha risolto. Nessuna invocazione di UAT |
| [Tools](evidence-entry/tools.log) e [layout](evidence-entry/layout.log) | 10 test superati. Il conflitto simulato ha rivelato la necessità di aggiornare l'indice dopo read-tree, corretta e riprovata. Parser QA su log sintetici. Nessun playtest |
| [R1](evidence-entry/r1.json) | Sul file esistente 93 primitive su 174 senza tangenti. Lo strumento verifica anche lunghezza, finitezza e segno delle tangenti presenti. Nessuna patch R1–R3 ricevuta |
| [Staging 08](evidence-entry/08.log) | Clone dedicato, 5 file su 6 cambiati rispetto alla base del produttore. Nessun diff ricevuto. Interruzione prima di git apply con codice 2 |

## Contratto di ingresso · 00 → 06/08/16/17

Game `World/EidolonCampaignEntry.h`, blob `d0f02ed102e98c6adaf477db87a3f540762825aa`. Il sottosistema restituisce una copia in `ReadRouteCheckpoint()`. Non memorizzare puntatori allo stato. La modalità dipende da `-EidolonAuthoredCampaign`. Valdris senza flag indirizza al launcher. La scrittura nei livelli di campagna con slot Arena e in Arena con slot campagna viene rifiutata. Separare le prove della campagna dalla demo storica.

Il capitolo 3 si conclude al secondo colloquio alla Gilda, solo dopo Riven e cursore 7. Scrittura riuscita prima della pubblicazione in memoria. Piano 1 implicito valido al capitolo 4. Il primo obiettivo di viaggio è il 2 con revisione 1. `Plan` distingue stato invalido, destinazione e fine della preview. `Resolve` controlla target, revisione e disponibilità, senza ripiegare su un piano già superato. `PlanExit` confronta il piano autenticato con l'ultima ricevuta. A fine 21 la scala della sola preview permette il rientro fisico a Valdris, senza evento narrativo. Nessun accesso al 22 per semplice presenza di un file. L'uscita estesa richiederà l'adattatore di 08.

## Criteri QA · riscontro a QA indipendente

Verificato il [diff di Game #30](https://github.com/eidolon-game/eidolon-game/pull/30/files) allo SHA `72562e30e4a5988d648845e62b5eb7df94e9ae98`. PR aperta sul ramo di Build. Il lettore del log cerca nome mappa e una riga LogLoad indipendenti. Lo screenshot primario può cambiare per cause estranee. Watch osserva i file fino alla chiusura del primo processo. Il campo played resta da compilare. 00 non modifica la PR e non esegue la cattura. [Riscontro sulla CI senza UE](handoff/visual-review-02.md).

| Evidenza richiesta | Copertura e decisione |
|---|---|
| Build e avvio dal launcher | 19 conserva packaging e launcher. Verificare commit, versione effettiva, hash, mappe e avvio originale in ambiente di prova dedicato senza dati personali. Nessuna acquisizione dell'intero monitor |
| Mappa e movimento | In Development dopo il controllo della mappa e dei marker, la nuova sonda registra Valdris e almeno 100 cm netti di cammino con input continuo. Le prove scartano immobilità, salto di posizione e interruzione. Confermare il personaggio in movimento nella sola finestra di gioco |
| Obiettivo | Prima registrazione alla Gilda, dopo due scritture confermate. Verificare il nuovo obiettivo e il marker all'ingresso. Nessuna inferenza dalla differenza fra immagini |
| Salvataggio isolato | Il precedente ea5627f registrava scrittura e lettura. Ora 2044485 usa uno slot sintetico per GUID in Development. Profilo richiesto ma non valido blocca l'IO. Controllare slot inizialmente vuoto, poi occupato |
| Chiusura e ripresa | Due processi, stesso profilo, identificativi diversi, chiusura prima del secondo avvio. Confrontare capitolo 2, cursore 1, revisione 0 e obiettivo abyss_floor_1 ricaricato in Valdris. Ripetere con profilo fresco in caso di PID riusato. Vietato attribuire al giocatore i risultati di una fixture |
| Partita documentata | Rimane necessaria. Annotare autore della prova, commit, hash, dispositivo, lingua, obiettivo, contatto, morte, ripresa e anomalie. Verificare inquadrature V1–V3, Crawler, tempi CPU/GPU e accessibilità. Conservare prove locali private. Nessuna pubblicazione |

Per la coppia diagnostica usare **esclusivamente il nuovo staging** e il protocollo in Game `docs/first-descent-staging.md`. Dal percorso Tools, `python3 -B scripts/check_campaign_resume.py "$FIRST_LOG" "$SECOND_LOG" --package "$LOCAL_WIN64_ZIP" --commit "$GAME_SHA"`. Nessun accesso al desktop. Il digest del pacchetto e lo SHA dichiarato richiedono confronto con il manifesto di Build. Il comando non autentica da solo l'origine dei log. Lascia la verifica umana pendente.

Nessun host Windows online selezionabile al controllo. Il client desktop risultava offline. Necessario un host di prova autorizzato con Win64, UE 5.6, toolchain e GPU. Nessun nuovo tentativo di build nella sessione Linux. La proposta 5.8 di Docs #21 resta separata.
