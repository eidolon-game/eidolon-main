# 08 → 00 · mappa dei cinque punti da riconciliare

Stato al 17 dicembre 2026. Fonte unica per la proposta della chat 4, il testo di Eidolon-08-handoff.md, già letto. Il confronto dei nomi con lo staging è quello registrato in Docs 89afc19, `production/handoff/08-integration.md` e `production/evidence-entry/08.log`. Nessuna nuova richiesta Library o proxy. Non sono disponibili le patch. Queste sono aree di sovrapposizione, senza conferma di conflitti riga per riga.

Base Game dichiarata `863c0e14770bf5b4361c750bc9a2bda28c209f97`. Moduli `e939bc232e774c0e77f296ed31660b96e70185d7`, innesti `318ef39d857fdf5f39214116b50a7bfe7d7c32ba`, copia combinata `a2acc859a0e3de3af0668a48db86a3005fd67242`. Identificativi riportati dal produttore. Nessuna inclusione nel candidato Game d2def39.

| Percorso Game e responsabili | Scopo riferito da 08 | Vincolo del candidato e verifica richiesta |
|---|---|---|
| Source/Eidolon/EidolonCampaignSubsystem.h · 00/06/08 | Accesso circoscritto a una copia dello stato | Conservare schema 1, lettura per valore, slot e sonde. Verificare pubblicazione solo dopo la scrittura riuscita e nessun doppio accredito al nuovo tentativo |
| Source/Eidolon/EidolonArenaEnemy.h · 00/02/08 | Esclusione del credito Arena negli incontri della campagna | Conservare gli accessori protetti del Crawler. Verificare che una sconfitta produca una sola ricevuta con identità e autorità valide |
| Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp · 00/08/16 | Ripresa della campagna estesa da Valdris | Conservare interazioni, sonde, marker e flag di avvio. Verificare il confine 3→4 con destinazione 2, la separazione dell'uscita dopo il Custode e il rifiuto delle mappe mancanti |
| scripts/create_authored_campaign_maps.py · 00/17/19 | Generatori e nuovi nomi del percorso lungo | Preservare Valdris e i 21 piani del candidato, inclusi 2 e 5 interattivi. Confrontare ordine, unicità e modalità dei 224 nomi solo quando disponibili |
| scripts/Package-Windows.ps1 · 00/19 | Cook del percorso lungo | Mantenere launcher Campaign e controlli della preview. Misurare la riga UAT con nomi e percorsi reali. Verificare in una build estesa separata manifesto, automazione RouteSerialization e passaggio 21→22 |

Il sesto percorso, `Source/Eidolon/EidolonArenaEnemy.cpp`, aveva lo stesso blob della base nel confronto già registrato. Verificare insieme all'header prima di adottare il meccanismo di accredito. Nessuna conclusione di applicabilità. Il proprietario Build conserva il workflow e la PR #30. Il candidato corto resta distinto dalla proposta estesa e dalla migrazione a UE 5.8.
