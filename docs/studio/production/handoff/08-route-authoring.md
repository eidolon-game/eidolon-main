# Eidolon · Consegna 08 a integrazione · Dati per le mappe dei capitoli 4–26

**Il mapping è verificato sui dati sorgente e sul generatore con editor simulato. Restano da controllare le mappe effettive con UE 5.6.** I file di gioco, l'ingresso di campagna, i generatori, il prologo, il packaging e gli asset non sono stati modificati. Il delta di Game aggiunge due script, un file di test e un handoff.

## Per 00 e 19

- Applicare `patch/authoring-game.patch` su Game F e `patch/authoring-docs.patch` su Docs F. Le patch alla base A–F sono separate per chi deve ricostruire la prova dalle revisioni cloud. Gli innesti sotto responsabilità di 00 rimangono nella patch 02.
- Consultare `dati/piano.json`, `dati/assegnazioni.csv` e i 23 estratti `dati/capitoli/`. Il JSON è una proiezione controllabile delle assegnazioni di F. Lasciare invariato il manifest di packaging e continuare a usare il generatore esistente. Per una scena personalizzata i due tag devono identificare lo stesso TargetPoint, anche se l'artista ne cambia il nome.
- Eseguire `python3 -B scripts/route_authoring.py --dry-run` per il prospetto, poi i test indicati in `docs/handoff/08-route-authoring.md`. La trasformazione opera in memoria e produce i risultati su standard output. Il controllo rigoroso rifiuta un bersaglio mancante, un ruolo doppio, una classe incompatibile o una scena incompleta.
- Dopo la generazione nella copia UE di prova, eseguire `scripts/audit_route_chapters_ue.py` con UnrealEditor-Cmd in un processo separato. Lo script carica i livelli già presenti senza salvarli. Verificare stato di uscita zero e messaggio `EIDOLON_ROUTE_ACTORS_VERIFIED=23` nel log della stessa esecuzione. Il comando PowerShell e i limiti sono nel documento Game allegato.
- Per il collaudo del capitolo 17 raggiungere Riven al 2 e Selene al 4. Nel 26 l'offerta è al 4, la battaglia all'1 e le scelte sbloccate al 6. Provare l'uscita generica al posto dell'interlocutore e verificare che il checkpoint rimanga invariato.

## Provenienza

17 dicembre 2026, ramo locale `feature/08-route-authoring`. Ownership 08 limitata agli script isolati, ai test di questa consegna e alla documentazione. Nessuna nuova PR, pubblicazione, modifica dei remoti o dei contratti condivisi. Verificate 57 PR aperte e le assegnazioni, nessuna variazione rilevata tra inizio e fine. Docs #21 a `f911ee8` resta una proposta. I tre commit di Prima Discesa locali a 00 non sono disponibili in queste cronologie e non sono necessari per eseguire la trasformazione su F.

| Riferimento | SHA |
| --- | --- |
| Game F, base | `3b830826a77357aa3192253e2638f831540453db` |
| Game, codice e prove | `49ef56598fb74b556693c3fe0753e3f85b743bfb` |
| Game, aggiunto solo handoff | `91d6de0443d2784b14c1cecc28900133b0c5466c` |
| Tree Game | `0c8dea7f7301aa586540b3ab3548881afc58eff4` |
| Docs F, base | `7c667d04104313aea7512f6e0a1938e35448e022` |
| Docs, prenotazione | `ec96dbaf36aa2f675f8f30316488283f15ac450c` |
| Tools cloud, invariato | `fbe3975cad233f2cd7542de212f8f8d72f51c528` |

## Evidenze

100 azioni distinte, 232 riferimenti dopo l'espansione dei ruoli ricorrenti, 165 assegnazioni di ruolo e 230 TargetPoint previsti, inclusi i 23 spawn. Coordinate e tag confrontati con le chiamate del generatore F in un editor simulato. Proiezione predefinita, trasformazione da inventario, ripetizione e verifica rigorosa producono lo stesso JSON. SHA-256 su Linux `5eba96ee1f78d7d69f37abbbbe8117c7ffccd93ae30744d0edf96c7e1bcc7569`.

Riusciti otto test di authoring, sei controlli di packaging, validatori e quattro percorsi standalone. Il codice di gioco e lo schema dei salvataggi sono invariati. I tre WAV della base segnalati da LFS sono esclusi dal delta. L'host non dispone del modulo Python `unreal`, di mappe .umap o del manifest ufficiale di una generazione. Controllo obbligatorio UE e avvio del lettore fuori dal motore terminati con stato 1. Nessuna rigenerazione, ispezione di pacchetti UE, build o partita osservata.
