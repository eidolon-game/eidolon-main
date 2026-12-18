# 08 → 00 → 08/17/19/20 · prova di integrazione

**Passaggio copiabile del 17 dicembre 2026.** Rapporto della chat 4 ricevuto. Applicazione delle patch reali bloccata prima di `git apply`. Nessun modulo 08 presente in questa revisione di Prima Discesa. [Prove locali](../verification-entry.md) · [Contratti preesistenti](campaign-systems.md) · [Confronto dei blob](../evidence-entry/08.log).

## Ricevuta

La sola disponibilità dei metadati non permette di controllare SHA256SUMS o tree. Non sono presenti gli oggetti indicati nei checkout o le relative punte nei ref esaminati alle 17:48 UTC.

| Consegna dichiarata dal produttore | Riferimento |
|---|---|
| Base Game Cloud | `863c0e14770bf5b4361c750bc9a2bda28c209f97` |
| Nuovi moduli feature/08-campaign-route | `e939bc232e774c0e77f296ed31660b96e70185d7` |
| Innesti feature/08-route-hooks | `318ef39d857fdf5f39214116b50a7bfe7d7c32ba` |
| Combinazione feature/08-route-fixture | `a2acc859a0e3de3af0668a48db86a3005fd67242` |
| Tree atteso dopo 01 e 02 sulla sola Cloud | `b0bfd1f917c5fa33b59c55e3a29b83176f2a7b11` |
| Docs da bfd1fdcd97c18706aa3b871cad7301357aaf8f9a | `f6f9acdeec80dd5a9c0f4fc98dd2641a6169c479` |

08 riferisce un percorso provvisorio 22–100, ritorno alla Gilda, capitoli 4–26, Scala e quattro esiti, con 24 suite C++, tre verifiche Python e tre suite sotto sanitizer. Non riprodotto da 00. Nessun avanzamento di M3 dedotto. Le scelte su chiavi, relazione, ricompense e dialoghi restano da riesaminare con 07/09. Gli innesti servono ai moduli per UBT. Evitare di applicare i moduli insieme a una copia già combinata.

## Risposta di integrazione

Clone locale separato a `d2def393a8f7d454c7a48b74ae0f8ed603577fb2`, pulito. Dei sei percorsi indicati cinque differiscono rispetto a Cloud. Sono **sovrapposizioni**, l'esito dei singoli hunk è sconosciuto.

| Percorso relativo a Game | Decisione |
|---|---|
| Source/Eidolon/EidolonCampaignSubsystem.h | Conservare lettura per valore, flag di avvio e vita del profilo QA. Esaminare l'accesso di 08 alla copia dello stato e il rollback. Nessun secondo writer |
| Source/Eidolon/EidolonArenaEnemy.h | Mantenere gli accessori protetti di portata, preparazione e recupero del Crawler. Recensire separatamente l'esclusione del credito Arena |
| Source/Eidolon/EidolonArenaEnemy.cpp | Blob uguale a Cloud. OnLethalDamage precede il broadcast. Provare una sola ricompensa dopo il commit, morte ripetuta, spawn fallito e scrittura rifiutata |
| Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp | Conservare capitoli 1–3, marker, conferma di Riven, avviso alla Gilda e sonde. Dopo il Custode 08 deve poter riprendere CampaignChapter04 e poi capitoli, Scala e partita conclusa. Non usare il piano Arena |
| scripts/create_authored_campaign_maps.py | Salvaguardare import di Prima Discesa, selezione interattiva 2/5, limite C++ e identità 1–21. Separare l'elenco esteso ordinato dalle 22 mappe correnti |
| scripts/Package-Windows.ps1 | Conservare launcher Campaign e validazione del cook. Non sostituire i controlli con la sola esistenza dei file. Verificare su Windows lunghezza effettiva del comando UAT coi 224 nomi e i percorsi reali |

**Dipendenze ulteriori emerse.** Il nuovo header di 00 è `World/EidolonCampaignEntry.h` per riservare `Quest/Route/EidolonCampaignRoute.h` al produttore. Il limite 21 e l'uscita fisica verso Valdris di `Dungeons/EidolonAuthoredAbyssGameMode.cpp` richiedono un adattatore esplicito sulla variante estesa. Un file 022 isolato non abilita l'ingresso. La preview breve deve continuare a funzionare. Il passaggio dopo 100 richiede una destinazione narrativa, senza riaprire il boss o concedere il Sigillo in anticipo. La convalida PowerShell `scripts/build/Test-CampaignCook.ps1`, richiamata anche da Studio, e il controllo Tools `report_first_descent.py` hanno perimetro breve. Per la versione estesa occorrerà verificare l'intero elenco e richiedere anche `Eidolon.Campaign.RouteSerialization`. La prova PowerShell corrente accetta 22 mappe e rifiuta il manifesto sintetico di 224. I nomi di prova della Scala non sono un contratto.

Le eccezioni in .gitattributes di Prima Discesa risolvono già l'anomalia LFS segnalata sui tre WAV MineBorer nella copia Linux. I tre hash senza filtri coincidono con HEAD. Ripetere su Win64 senza rinormalizzare gli asset. Il test 08 `route_packages.py` va chiamato esplicitamente, perché la discovery predefinita cerca test*.py. Ricontrollare i suoi riferimenti alle vecchie funzioni. Preservare i controlli #25 e #27 e tenere separato #28.

## Ripresa della prova

Dalla radice dei tre checkout usare un percorso nuovo. Il comando senza --pack è stato provato, si ferma dopo la preparazione con codice 2. Occorre una copia autorizzata accessibile dei due diff e di SHA256SUMS o del bundle equivalente. Nessuna richiesta di pubblicazione.

```sh
python3 -B eidolon-tools/scripts/check_route_08.py eidolon-game \
  d2def393a8f7d454c7a48b74ae0f8ed603577fb2 ./verifica-08-nuova \
  --pack "$PACK"
```

PACK indica la cartella estratta con `patch/01-moduli-game.patch`, `patch/02-innesti-game.patch` e `SHA256SUMS`. Verificare la provenienza, leggere i diff, poi controllare il tree dichiarato su Cloud e i due innesti ordinati sulla copia di staging. Lo strumento lavora su un clone separato, si ferma al primo errore e non esegue il codice del produttore. Il controllo dell'indice, il conflitto e il ripristino del tree sono stati provati su un repository sintetico. Non eseguire la variante combinata prima della riconciliazione. Dopo la revisione ripetere le suite portabili, `python3 -B tests/route_packages.py -v`, sanitizer e automazione UE. Registrare a parte le prove di attraversamento 21→22, Ricorda, Custode, quattro finali, salvataggio corrotto e ripresa.
