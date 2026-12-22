# Perforatore · passaggio per il collaudo UE

**Import UE 5.9.0, profilo GPU, partita e packaging Win64 NON ESEGUITI.** Prima la revisione di Simba. La prova eventuale spetta a Brendon quando compatibile con [#91](https://github.com/eidolon-game/eidolon-main/issues/91), [#92](https://github.com/eidolon-game/eidolon-main/issues/92) e la disponibilità dell’host Windows. Simone è il solo referente dell’eventuale integrazione.

## Corrispondenza

Sul [ticket #124](https://github.com/eidolon-game/eidolon-main/issues/124) collegare il commento **CONSEGNATO** e confermare **PRESO IN CARICO** sullo stesso commit, file e SHA-256. Controllare [manifest](manifest.json) e [impronte](SHA256SUMS).

| Testa | Byte | SHA-256 |
| --- | ---: | --- |
| `ContentSource/MineBorer/SM_MineBorer_Head.glb` | 9 927 676 | `7508c966c9999ff7764d917055f7f49a71d1fec3a5cbdbb02294ba9390c848d7` |
| `ContentSource/ReviewBorerHead/Head.glb` | 9 423 528 | `94bc7141588c3a57affcf744ecd6aac080af8c1dad7fa1e41e8a4eff35cfbc54` |

Il [controllo ufficiale](../../scripts/import_mine_borer.py#L63-L96) richiede i nomi, le impronte e il conteggio triangoli dei quattro master. La copia di studio ha una propria impronta e non è intercambiabile direttamente con il pacchetto ufficiale. Tenere separate le due destinazioni di prova, inclusi materiali e texture omonimi. Lasciare intatti il manifest di produzione, i pacchetti condivisi e la mappa.

## Prove da registrare

1. **Import isolato.** Annotare versione, piattaforma, opzioni di Interchange e avvisi. Verificare il nodo `SM_MineBorer_Head`, 18 616 triangoli, sei primitive e quattro materiali con normale. Allineare secondo la conversione del progetto e i [pivot del manifest di partenza](../MineBorer/manifest.json). Testa a (99, 0, 36) cm rispetto all’attore. Verificare assi e scala con corpo e piastre originali. Escludere il ripiego sulle primitive di base e controllare che la mesh sia quella importata.
2. **Materiali.** Base sRGB, normali tangenti e canale verde secondo la conversione glTF. Rugosità lineare in G, metallo a zero sui minerali. Controllare i riferimenti alle mappe `R07`, l’ambra senza emissione, il taglio della pupilla e le giunzioni dei due bordi orbitali. Verificare mipmap, riflessi radenti e stabilità della cresta nelle due direzioni di vista. Sei mappe originali sono ancora da 768².
3. **Prova con attori e audio disattivato.** Riprendere lo stesso [incontro facoltativo del piano 21](../../docs/game/first-playtest.md#L250-L257) a parità di camera, luce ed esposizione, di fronte e da una nicchia. Verificare che il capo si distingua durante la preparazione di 0,9 s e torni alla posa iniziale all’impatto. Controllare la cerniera con il torace, l’apertura delle piastre, l’ingombro rispetto agli ostacoli, la fascia di pericolo, la visuale del giocatore e l’arresto anticipato della carica. Separare i difetti preesistenti di locomozione dalla revisione visiva. Ripetere con audio.
4. **Costo.** Confrontare a cache calda nelle stesse condizioni. Registrare hardware, qualità, risoluzione, tempi CPU/GPU, sezioni e chiamate di disegno, formato delle texture, memoria e streaming. Il vantaggio in byte sul file sorgente non quantifica il costo del materiale nel motore.

Brendon registra **ESITO** con ambiente, valori, difetti e riferimenti verificabili, distinguendo import e prova in gioco. Scrivere **NON ESEGUITO** per i controlli omessi. **RICEVUTO** spetta a Simone dopo il riscontro. Nessun merge richiesto.
