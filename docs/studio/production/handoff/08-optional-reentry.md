# Eidolon · 08 · Rientro da checkpoint e obiettivi facoltativi

**Nessun blocco silenzioso o premio duplicabile riprodotto nelle prove mirate.** L'esito più utile per il collaudo riguarda il punto 3 del capitolo 25. Chi ha scelto Iris al 17 e ha lasciato in sospeso il segnale trova entrambe le azioni sullo stesso attore. M per il segnale ed E per Iris, in entrambi gli ordini e con una ricarica fra i due, portano allo stesso stato sui 29 campi del salvataggio.

Il reparto 08 consegna a 00 e 20 due nuovi file di prova e le istruzioni. Il ramo locale `feature/08-optional-reentry` dipende dal mapping di authoring precedente. Non servono modifiche al gioco. Per integrare solo le prove usare `tests/continuity/optional_reentry.py` e `tests/continuity/optional_reentry.h`. La matrice da ripetere in UE è in `docs/handoff/08-optional-reentry.md`. La prenotazione è archiviata in `production/handoff/08-optional-reentry-history.md`.

| Riferimento locale del 17 dicembre 2026 | SHA |
| --- | --- |
| Game, base di authoring | `91d6de0443d2784b14c1cecc28900133b0c5466c` |
| Game, sole prove | `c2db82bd25fdf780ad346c648cd0d389b2e7b518` |
| Game con handoff | `4d25ad7b48cfe7d85a725af6b029a60ec0debdff` |
| Tree Game | `eabd2a2d49705bec130a92bf6e38c55db8c1e287` |
| Docs, base di authoring | `47df20c7310dd136c2457b9194d59c3efd32c901` |
| Docs, prenotazione | `77b88e820988b36b81a635f99cf74cc624a08e86` |
| Tools invariato | `fbe3975cad233f2cd7542de212f8f8d72f51c528` |

## Ripetizione

Da Game eseguire `python3 -B tests/continuity/optional_reentry.py`. Per confrontare anche i dati consegnati con il mapping usare `--plan ../Eidolon-08-authoring/dati/piano.json`. I comandi non scrivono mappe. Il piano mantiene SHA-256 `5eba96ee1f78d7d69f37abbbbe8117c7ffccd93ae30744d0edf96c7e1bcc7569`.

- Saltando Edran nel capitolo 6, il diario rimane recuperabile dopo l'incontro tardivo al 17. Una seconda visita a Iris non aggiunge relazione e le battute di Riven e Selene rispettano l'ordine.
- Al 22 il passaggio non si apre prima della scomparsa. La scrittura fallita conserva Noah. La conferma seguita da ricarica e ripetizione incrementa una sola volta la revisione di realtà.
- Al 25 rimane un solo diario dopo errore di scrittura, ricarica, recupero e ulteriore tentativo. Al 26 il segnale da solo non sblocca Libertà. Il tasto 4 lascia il salvataggio invariato e la guida mostra l'aiuto residuo. Completato l'aiuto, la scelta compare anche dopo il rientro. La prova termina prima della selezione.

I quattro percorsi completi erano già coperti. In questa verifica si è usata la fixture del capitolo 4 del test di serializzazione, poi il port di produzione per preparare le tappe e i callback reali per i tentativi mirati. Validatore sorgente e test standalone riusciti. Esecuzione C++17 riuscita anche con ASan e UBSan. Il controllo ha rilevato cinque regressioni artificiali su copie temporanee. Nessuna di queste modifiche è nelle patch.

## Dipendenze aperte

Lo slot e gli attori sono simulati. Senza editor, mappe o build UE 5.6 rimangono da verificare i livelli effettivi, visibilità e collisioni, input fisico, HUD, caricamento dei pacchetti e lettura dei file SaveGame dal disco dopo il riavvio. Nessun gameplay osservato. Nessun ritocco a prologo, punti di ingresso, schema, generatori o file comuni. Gli SHA locali di Prima Discesa di Integrazione restano esterni alla prova. Verificati rami, assegnazioni e 57 PR aperte sui tre repository senza variazioni, Docs #21 resta una proposta. Nessun push, merge o pubblicazione.
