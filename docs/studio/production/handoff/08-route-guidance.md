# Eidolon · 08 · Indicazioni di campagna e rivelazioni

**Integrazione a 00.** Correzione isolata nel modulo Quest/Route. I suggerimenti di 16 battute indicano ora uno dei nove bersagli prima generici in italiano e inglese. Al 14 e al 19 il suggerimento lascia la scoperta alla scena. Al 22 l'intestazione rimane a Valdris fino all'attraversamento del passaggio, anche ricaricando. Nessuna nuova interfaccia o modifica ai dialoghi, contratti, file condivisi o dati di salvataggio.

**Dipendenza da 00, 05 e 07.** L'HUD continua a disegnare separatamente `Chapter.Objective` alla riga 37 di `EidolonArenaHUD.cpp`. Al capitolo 22 durante `noah_disappeared`, prima del sopralluogo, questa riga dichiara che il mondo ha dimenticato Noah. Gli obiettivi del manifest possono anticipare altre scoperte, tra cui Vareth al 10 e la bambina al 19. Al 4 l'obiettivo indica ancora il Custode dopo la vittoria. La definizione Blueprint `CurrentChapter()` comprende anche battute non ancora ascoltate. Non è stata trovata una UI separata di diario da verificare. Per la revisione usare la colonna `shared_objective` e la matrice in `docs/handoff/08-route-guidance.md`. Il problema visibile al giocatore rimane aperto finché il responsabile non verifica anche questa riga.

## Riferimenti

17 dicembre 2026, ramo locale `feature/08-route-guidance`. Proprietario 08. Verificati rami e assegnazioni dei tre repository, 57 PR aperte senza variazioni. Docs #21 è una proposta. I commit locali del prologo di 00 restano esterni alla prova.

| Riferimento | SHA |
| --- | --- |
| Game base | `4d25ad7b48cfe7d85a725af6b029a60ec0debdff` |
| Game, sola correzione | `b6067fe5c7f6d1e7fb4fce243c6b9bd981cd16bb` |
| Game, prova | `11ac1c297b88fdb84650d9dd0304cb74448b40c8` |
| Game con handoff | `5791c74a078f55f85f637bd80dea2802aa3802ce` |
| Docs base | `d94a75a2aed2a49fecf999fca6ea0833a1e5d2d6` |
| Docs prenotazione | `b812a8a729affce7dd518d45b1f70ab0cb0e9ad0` |
| Tools invariato | `fbe3975cad233f2cd7542de212f8f8d72f51c528` |

## Prova per 20

Da Game eseguire `python3 scripts/validate_source.py` e `python3 -B tests/continuity/guidance.py --report /tmp/eidolon-guidance.tsv`. Riusciti il controllo delle etichette bilingui dei 100 ID F e il confronto delle uscite del GameMode prima e dopo il rientro su 70 checkpoint nelle due lingue. Campionati 23 capitoli e tutte le 44 battute obbligatorie. Invariati i dialoghi vicini e le associazioni nei 140 record. Nessun finale selezionato.

Prova C++17 standalone con servizi motore e slot simulati. Il report contiene testi di trama per uso interno. La verifica della schermata, dei comandi e del caricamento effettivo dei livelli e di SaveGame su disco richiede UE 5.6. Nessuna rigenerazione, build o partita osservata. Nessun push, merge o pubblicazione.
