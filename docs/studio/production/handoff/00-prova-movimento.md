# 00 · Prova di movimento dalla camera di gioco

18 dicembre 2026 · [Sorgenti, SHA completi, mappa e vincoli del personaggio](00-kael-prima-discesa.md) · [Criteri di revisione degli asset](../../art/asset-fidelity-review.md) · [Hash delle prove](https://github.com/eidolon-game/eidolon-docs/blob/f50d3c6eb36a62bce2cdfff30683c0fea123927b/production/evidence-kael/SHA256SUMS).

**Stato del lotto · 0 su 3 pronti in Unreal.** Kael attende il materiale. Due esportazioni interne sono state riprodotte e controllate in parallelo su copie indipendenti in Blender. Le immagini qui sotto sono confronti di studio. Non c'è ancora una ripresa di gioco di 15 secondi.

| Ambito e responsabili | File o risultato verificato da 00 | Prossima azione |
|---|---|---|
| Kael · 10 corpo e abito, 14 animazioni, 18 import, 01 contratto del pawn | [Verifica offline degli override](00-kael-prima-discesa.md). Manca la terna mesh, idle e walk sullo stesso scheletro | Consegnare i tre file autorizzati con identità dello scheletro e ricetta. Provare le transizioni in un mondo dedicato prima di proporre collegamenti |
| Strisciante · 11 anatomia, 14 rig, 18 esportazione | `ContentSource/FirstDescentRig/SK_CrawlerStrike.glb` in Game. Attacco da fermo di 1,80 s | 11 e 14 verificano la risposta del torace e delle sei catene al carico. Servono poi cammino e svolta. Nessuna modifica alle finestre del combattimento |
| Spada da recluta · 13 forma e presa, 14 mano, 18 esportazione | Variante separata di `equipment/stage_recruit_sword.py` in Tools. Geometria e materiali controllati | 13 e 14 confrontano il riferimento dell'impugnatura col socket e le dita della mano reale, poi l'arco durante la svolta |
| 00 · evidenze, 20 · riscontro indipendente | Solo Docs `qa/00-kael-prima-discesa` da `805e74a`. Nessun file Game o Tools modificato | Registrare separatamente dati Blender e UE. Il responsabile Win64 conserva l'esclusiva su avvio, packaging e collaudo Windows. Nessun invio effettuato |

## Ripresa comune approvata dalla direzione

Una ripresa continua di circa **15 secondi** a velocità reale, dalla camera e dalla distanza di gioco. Questa scansione temporale e la svolta a 90° sono proposte per rendere il confronto ripetibile. Non occorre imporre nuove animazioni dedicate se le transizioni funzionano con le clip esistenti.

| Tempo | Azione | Cosa esaminare fotogramma per fotogramma |
|---|---|---|
| 0–3 s | Riposo | Pianta dei piedi, equilibrio del bacino e respirazione. Tessuto assestato, impugnatura stabile. Nessun salto alla chiusura del ciclo |
| 3–5 s | Primo passo | Il peso passa al piede di sostegno prima dello stacco dell'altro. Niente traslazione di entrambi gli appoggi, scatto del bacino o ginocchio invertito |
| 5–9 s | Camminata regolare | Almeno due cicli leggibili. Controllare tallone, avampiede e cadenza rispetto alla velocità effettiva. Attraversare una zona di luce diversa se già presente |
| 9–12 s | Svolta a passo continuo | Annotare angolo e lato. Osservare il piede di perno, la successione tra bacino, busto e spalle, la risposta di stoffa e accessori. Escludere torsioni improvvise o compenetrazioni persistenti |
| 12–15 s | Arresto e ritorno al riposo | Il passo frena, il baricentro rientra sopra gli appoggi, abito e accessori si assestano. Nessuno scatto al primo frame del riposo o deriva dopo lo stop |

**Impostazione.** Annotare mappa, punto di partenza, direzione, percorso, velocità effettiva, camera, distanza reale, FOV, luce, risoluzione e frequenza della cattura. Nel sorgente del candidato il braccio nominale è 350 cm con offset (0, 45, 60) cm. La collisione del braccio può ridurre la distanza. `Combat/EidolonCrawlerReview.h:15–18` prevede una spalla di 45 cm in assenza di variante. Escludere riprese fisse Veyr, ritagli e zoom dalla prova principale. Ripetere sulla stessa traiettoria prima e dopo, con impostazioni identiche, senza modificare scene, controlli o camera. Se manca un cambio luce, registrarlo come prova rimasta aperta. Rattoppo Cinema guida la resa di luce, superfici e leggibilità in movimento. Anatomia e budget geometrico seguono gli asset del progetto.

**Misure.** Per ciascun appoggio segnare i fotogrammi di contatto, il punto effettivamente piantato e l'istante di distacco. Misurare il massimo spostamento tangenziale del punto rispetto alla superficie e le quote minime e massime in cm. Distinguere il passaggio tallone → punta e il perno intenzionale dallo scivolamento. Se manca telemetria, registrare solo il difetto visibile con tempo e fotogramma. Non dedurre centimetri dal video. Esaminare in parallelo compressione delle articolazioni, perdita di volume, penetrazione del tessuto, ritardo e assestamento. Confrontare lo stesso materiale nelle due luci per riflessi, rilievi, cuciture, variazioni di rugosità e sfarfallio. Un elemento coperto dalla camera resta non valutato.

**Riuso.** Per una creatura conservare le cinque fasi secondo la sua andatura, annotando per ogni zampa quali altre la sostengono. Verificare che tronco, zampe e mandibole rispondano all'inerzia. Una posa d'attacco da sola non copre il ciclo. Per una spada seguire mano, guardia e punta per tutta la presa e misurare lo scarto relativo alla mano. Per un oggetto articolato usare quiete, avvio, corsa, inversione e arresto, con origine sul supporto e controllo del perno e dei finecorsa. Per parti rigide senza tessuto registrare “non applicabile”. Nessuna approvazione automatica passa da un asset all'altro.

**Criterio di consegna.** Registrare per ogni asset ID, proprietario, diritti, SHA di sorgente ed export, versione degli strumenti, ricetta, immagini, prova in movimento, misure e difetti con fotogramma. Usare tre esiti distinti per export tecnico, revisione visiva Blender e collaudo UE sulla stessa revisione. Per considerare pronto in gioco un asset mobile occorrono origine verificata, export riproducibile, import e prova alla camera di gioco senza difetti bloccanti di contatto, articolazioni o materiali. Se manca una prova, scrivere “in attesa”. Per eventuali acquisizioni UE usare solo la finestra del gioco in ambiente dedicato.

## Controlli Blender eseguiti da 00

Game `c04ceac`, Tools `72bf774`. Origine interna dichiarata in `ContentSource/FirstDescentRig/rig.json` e `previews/first-descent/sword-staging/README.md`. Nessun download di modelli o animazioni. Blender 4.3.2, Cycles su CPU. Le due ricette sono state eseguite su un'estrazione locale dei sorgenti Tools, con output distinti. Gli SHA-256 sono dei file GLB.

| File | Master in Tools | Export rieseguito |
|---|---|---|
| Crawler | `9b670d65475e087e5bbc87b87c915f0e68248196b945d9095fed758ff8ee8094` | `2e2797dae94128322983dc80d521dd7b7c753be0776cc9fa2ddc1b5513e0a64f` |
| Spada | `30bb84e7ba8c8fd640952e9d39c19cbc33a4c5479478943721146588945e4e4e` | `c1267649e07434af1fe9c56170647399fcfd7eddb2f2736541cd22288cda5518` |

### Crawler · [luce calda](https://github.com/eidolon-game/eidolon-docs/blob/f50d3c6eb36a62bce2cdfff30683c0fea123927b/production/evidence-kael/crawler-calda.png) · [luce fredda](https://github.com/eidolon-game/eidolon-docs/blob/f50d3c6eb36a62bce2cdfff30683c0fea123927b/production/evidence-kael/crawler-fredda.png) · misure di appoggio (registro non verificato)

- Export e `rig.json` identici ai file Game. 22 ossa, 11 primitive con mappe verificate, 109 campioni a 60 Hz. Scarto massimo delle articolazioni dopo la reimportazione 0,001819 mm. Il fotogramma editoriale 34 corrisponde al campione 33, a 0,55 s.
- Controllo ulteriore sulla superficie deformata in Blender. Reimportare il GLB a 60 Hz, valutare la mesh dopo i modificatori ai frame 0–108. Selezionare per ogni gruppo i vertici con peso superiore a 0,5. Applicare la matrice mondo, convertire da metri a mm e misurare a ogni frame la distanza XY e 3D dallo stesso vertice al frame zero. Registrare il minimo Z per gruppo e lo scarto fra primo e ultimo fotogramma.
- I sei gruppi `foot_*` hanno 621 vertici ciascuno, 3.726 totali. Massimo spostamento XY riportato 0 mm e minimi di quota compresi fra −0,00008 e +0,00017 mm. Anche i 7.514 vertici del gruppo root restano fermi. Le mandibole si spostano fino a 180,40 mm in 3D. La superficie torna alla posa di partenza. Questa clip non dimostra trasferimento di peso del tronco, aderenza durante una svolta o contatto con un bersaglio.
- In preparazione la gola è più esposta. Al contatto i denti la coprono in parte. Con luce fredda il fianco in ombra e gli arti sono più grigi, la gola resta rossa in questa vista di studio. La zampa destra in primo piano è tagliata dal bordo. Per valutare tutti gli appoggi serve anche una vista intera. La leggibilità dalla camera di gioco resta aperta.
- Confronto delle pose neutra, preparazione e contatto con `previews/first-descent/strike` tramite `compare -metric AE` di ImageMagick. Rispettivamente 1, 0 e 0 pixel diversi. Nel primo caso variazione massima 1/255. I file PNG hanno metadati differenti.

### Spada · [luce calda](https://github.com/eidolon-game/eidolon-docs/blob/f50d3c6eb36a62bce2cdfff30683c0fea123927b/production/evidence-kael/spada-calda.png) · [luce fredda](https://github.com/eidolon-game/eidolon-docs/blob/f50d3c6eb36a62bce2cdfff30683c0fea123927b/production/evidence-kael/spada-fredda.png)

Due esportazioni uguali byte per byte. `stage.json` coincide con il rapporto Tools. 23 mesh, 10.410 triangoli, 24,571 × 4,6 × 102,2 cm, quattro materiali. Dopo il cambio luce il cuoio rimane distinguibile dal metallo della guardia e dai rivetti. Il dettaglio non mostra l'intera punta. Le due viste statiche non coprono sfarfallio, presa e movimento.

Nel GLB l'origine di `Grip core` è a +15 mm lungo Y, quelle di `Lower ferrule` e `Upper ferrule` sono a −63 e +87 mm. Il punto medio delle ghiere è a +12 mm. I 3 mm di differenza richiedono una scelta esplicita sul riferimento per la mano. Verificare conversione degli assi e posa delle dita sul rig prima di stabilire il socket. Nessuna trasformazione è stata applicata in Game.

### Riproduzione

Dalla radice di una copia isolata Tools con Game a fianco. Bash, Blender 4.3.2. I due comandi di esportazione possono essere eseguiti in parallelo su directory nuove.

```bash
set -eu
work="$(mktemp -d)"
blender -b -t 3 --factory-startup --python-exit-code 1 --python scripts/creatures/rig_first_crawler.py -- "$work/rig"
diff -qr "$work/rig" ../eidolon-game/ContentSource/FirstDescentRig
blender -b -t 3 --factory-startup --python-exit-code 1 --python equipment/stage_recruit_sword.py -- "$work/spada" --render
cmp "$work/spada/stage.json" previews/first-descent/sword-staging/stage.json
sha256sum "$work/rig/SK_CrawlerStrike.glb" "$work/spada/valdris_recruit_sword.glb"
```

Per le coppie di immagini mantenere posa, camera, esposizione, potenze e luci secondarie delle ricette. Variare solo il colore RGB lineare della luce principale fra (1, 0.52, 0.25) e (0.35, 0.68, 1). In `scripts/creatures/review_first_crawler.py` usare la luce da 58 W, frame 33, 1120 × 630 e 36 campioni. Per la spada mantenere la camera di dettaglio di `pins.png` dopo la reimportazione, luce `Key` da 88 W, 540 × 740 e 24 campioni. Gli adattamenti di luce sono rimasti nella copia di lavoro. Verificare i file consegnati con `sha256sum -c SHA256SUMS` da `production/evidence-kael`.

**Limiti.** Blender ha segnalato libreria Draco assente e possibile condivisione del sampler di texture. Gli export senza compressione Draco si sono conclusi e sono stati riletti. Il comportamento dei materiali importati resta da controllare. Nessuna prova UE, nessun packaging, nessun fotogramma di gameplay.
