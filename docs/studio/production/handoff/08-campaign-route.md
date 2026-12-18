# Consegna a integrazione · Campagna 08

Sorgenti e prove locali del 17 dicembre 2026. Responsabile funzionale 08 su incarico della direzione. Integrazione e contratti restano a 00, verifiche Win64 a 19. Nessuna PR, pubblicazione o modifica dei remoti. Questa consegna lascia invariati i file 08.md proposti da Quest.

## Revisioni di riferimento

| Repository | integration/studio | Dipendenza studio/cloud-foundation | Copertura del ramo di dipendenza |
| --- | --- | --- | --- |
| Game | 82dc045 | `863c0e14770bf5b4361c750bc9a2bda28c209f97` | 218 file, 13 Markdown, 21 prove C++ standalone, 2 workflow, 4 GLB e 3 WAV. Campagna IT/EN con 26 capitoli, 4 epiloghi, Valdris e generazione fino al piano 21. |
| Docs | de96384 | `bfd1fdcd97c18706aa3b871cad7301357aaf8f9a` | 41 file, 40 Markdown. Storia, regole di accesso, roadmap, proprietà, dipendenze, decisioni su Edran e finale IV, criteri di rilascio, registri e consegne. |
| Tools | b0b03fc | `fbe3975cad233f2cd7542de212f8f8d72f51c528` | 17 Markdown, 51 script Python, 48 GLB, 118 PNG e 22 WAV. Validatori e sonda UE eseguiti. Nessun file modificato. |

Le tre basi cloud discendono dalle rispettive integration/studio. Rispetto a queste ultime sono cambiati 200 file Game, 23 Docs e 291 Tools. Lavorare sulla base cloud è necessario per usare il percorso delle mappe già esistenti. Non riprodurre le PR storiche Game #4–6. Le tre revisioni locali Prima Discesa `d4d3aa3`, `2699969`, `6bb4604` non risultano nelle cronologie acquisite e GitHub non le ha risolte. Lo scarto rispetto al bundle di 00 resta da misurare.

Ultima verifica del lotto D, 57 PR aperte. Docs #21 a `f911ee8` resta una proposta, D002 e UE 5.6 restano la base. Nessuna issue in-progress o prenotazione in integration/studio, commento di 19 in Docs #20 per il ramo Win64. Nessun file in comune con le modifiche Game #23, #30, #31. Tools #18 riguarda la demo web. Controllare ancora i rami prima di applicare le patch su una base diversa.

## Moduli e innesti

- Game `feature/08-campaign-route` a `e939bc232e774c0e77f296ed31660b96e70185d7`. Moduli in `Source/Eidolon/Quest/Route/`, generatori in `scripts/create_route_*.py`, test in `tests/route_*`, istruzioni e prove in `docs/handoff/08-campaign-route.md`. Il ramo non è autosufficiente per UBT senza gli innesti.
- Game `feature/08-route-hooks` a `318ef39d857fdf5f39214116b50a7bfe7d7c32ba` contiene le proposte per i file condivisi a partire dal primo modulo. La patch 02 isola soltanto il delta finale sui sei file. Non applicare due volte il primo lotto.
- Game `feature/08-route-fixture` a `a2acc859a0e3de3af0668a48db86a3005fd67242` è la copia combinata locale per il collaudo. Il codice verificato a `de59764` è identico, cambia soltanto la consegna Markdown. Nessun merge. Le due patch Game applicate in ordine su una copia di `863c0e1` ricostruiscono esattamente il tree `b0bfd1f917c5fa33b59c55e3a29b83176f2a7b11`.
- Docs `feature/08-campaign-route` dalla base sopra. Storico di ownership in `production/claims/08-campaign-route.md`, archiviato a consegna avvenuta. Documento attuale in `production/handoff/08-campaign-route.md`. Roadmap condivisa invariata.

## Cosa deve integrare 00

Confrontare prima con il bundle Prima Discesa. I sei file da rivedere sono `Source/Eidolon/EidolonCampaignSubsystem.h` per l'accesso circoscritto alla copia dello stato, `Source/Eidolon/EidolonArenaEnemy.h` e `.cpp` per evitare il doppio accredito, `Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp` per la ripresa, `scripts/create_authored_campaign_maps.py` e `scripts/Package-Windows.ps1` per ammettere i 224 nomi nel cook. Chiedere a 19 di verificare anche la lunghezza della riga UAT e i tre WAV originali segnalati come modificati da LFS, i cui contenuti grezzi coincidono con HEAD. Nessun intervento su controlli, HUD, manifest narrativo, schema di salvataggio, asset o workflow.

Il percorso provvisorio copre 79 piani aggiuntivi, il ritorno alla Gilda, gli obiettivi dei capitoli 4–26, i 100 piani della Scala e i quattro esiti. Due chiavi, un punto relazione e le ricompense facoltative sono scelte di prova. Restano da validare con 07 e 09. Stanze, segnaletica, dialoghi aggiuntivi, stazioni per il ritorno alle missioni, varianti dei nemici e dei luoghi sono sostituibili. I 224 nomi e le impronte geometriche non dimostrano 200 livelli rifiniti, un mondo aperto continuo o una durata di gioco.

## Esito e blocchi

24 eseguibili C++17 riusciti, tre prove Python, tre suite della campagna con ASan e UBSan. I percorsi automatici dal Custode si basano su una fixture. Il prologo e l'Abisso sono coperti dalle rispettive prove separate. Nessuna partita continua osservata. Controlli negativi per spawn, azioni remote, replay, salvataggi incoerenti e ripresa. `Eidolon.Campaign.RouteSerialization` aggiunta, da eseguire in UE. Le patch antecedenti di #25 e #27 sono incluse nella base. La #28 in Arena legacy resta aperta.

Sul sistema Linux mancano UE e PowerShell. Le prove con runtime obbligatorio falliscono esplicitamente. Da eseguire su Win64 build, automazione inclusa la serializzazione in memoria, generazione dei pacchetti, cook, lancio del file bat e percorso con tastiera e controller. M2 e M3 restano da accettare dopo queste prove. I comandi e il percorso manuale sono nella consegna Game.
