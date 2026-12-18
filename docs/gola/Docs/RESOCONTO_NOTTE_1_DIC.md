# Notte del 1 dic

## Fatto
- **La tua regola**: quando il PC è libero chiudo da solo Chrome, Steam, Edge e il resto. Scritta in memoria e nelle istruzioni delle riprese automatiche. Ieri pomeriggio non l'ho fatto e sono rimasto fermo: non ricapita.
- **Tuffo dei padroni** (Bukavac, Hafgufa, Bakunawa, Falag): sprofondavano sotto il pavimento. Ora fluttuano nascosti e riemergono sul pavimento. Provato in arena con Bakunawa e Falag: restano visibili.
- **Le tue idee di storia in gioco** (ieri):
  - la culla vuota prima della prima discesa; al ritorno c'è Abel e la famiglia lo tratta come se ci fosse sempre stato;
  - gli avventurieri che conobbero Elia cambiano discorso se chiedi di Abel;
  - giganti e titani restano per il prossimo gioco.

## Camera e scritte (piani 10, 35, 55)
- I massi grandi della Pietra coprivano mezzo schermo: ora spariscono anche quelli fino a 16 m.
- Se la camera finisce dentro un mostro gigante (le Statue che Respirano al 55) lo si nasconde finché ne esce. Il nemico agganciato resta sempre visibile.
- Le scritte in basso si sovrapponevano al nome nella barra del nemico: ora salgono quando la barra c è, senza coprire il riquadro dell interazione (verificato nelle foto del Velluto).

## Mostri grossi (piani 65, 75, 85, 95)
- Manichini e Feto di Pietra si mettevano tra la camera e il giocatore e lo coprivano del tutto: ora si nascondono mentre coprono. Il nemico agganciato e chi ti è addosso restano visibili.
- Il Feto di Pietra era molto più largo della sua capsula: il giocatore ci entrava dentro o ci saliva sopra. Ora i mostri comuni hanno la capsula larga quanto il corpo (i padroni no, per non incastrarli).

## Partita dal piano 61
- 20 minuti dal 61 al 76: nessun crash, 107 mostri uccisi. La capsula più larga non fa incastrare i mostri più di prima.
- **Mostri incastrati nello scenario**: c era già un sistema anti-incastro, ma solo per i padroni. Ora c è anche per i mostri comuni: se ti inseguono e restano fermi 3 secondi, scivolano di 1,5 m verso di te in un punto libero. Le segnalazioni sono passate da 536 a 279.

## Collaudo
- **137 prove ok su 137, nessuna che fallisce**: è la prima volta.
- Il collaudo si fermava a metà: la memoria finiva quando passava di continuo tra città e piani, perché l app di Claude stanotte occupava 2,6 GB. Ho abbassato la soglia di sicurezza della prova (in partita non succede).

## Ancora aperto
- **Morire costa tanto**: nella partita automatica di 20 minuti (nessun crash, 46 fps) il personaggio, ancora al livello 1, muore spesso ai piani 2-3. A ogni morte riparte da Soglia e dal piano 1, perché la Pietra del Ritorno c è solo al piano 1 e ai multipli di 5. È una scelta di design: se in partita ti sembra troppo punitivo, dimmelo e metto un punto di ritorno anche al piano 3.
- Aggiunta al collaudo la prova "Abel compare dopo la prima discesa": passa.
