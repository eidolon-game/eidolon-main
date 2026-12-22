# Casa Veyr · «Adesso non cade più!»

Nella [scena 003](../../docs/studio/narrative/screenplay/act-01/chapter-03.md#L22-L29) Noah mostra due pezzi di legno. Nella [008](../../docs/studio/narrative/screenplay/act-01/chapter-03.md#L67-L75) Kael può aiutarlo a legarli. **A è il primo montaggio prodotto qui** con due listelli grezzi e la stessa essenza, [conservato per il confronto](proof/fit.glb). Nessun precedente export della scena individuato. B mostra l’esito di quella scelta. Nessuna modifica al canone o alla gestione della scelta.

**Domanda a Qualità.** A livello dello sguardo di Noah, si capisce che lo spago tiene la crociera? Cercare la differenza tra la fibra orizzontale del pezzo corto e quella verticale della lama, i tre passaggi per diagonale e il profilo smussato in punta. Al centro la seconda fascia scavalca la prima. Il nodo è spostato sul lato destro per liberare la presa. Campo [a 50 mm](../../docs/studio/art/animation/first_descent_shots.json#L636-L644), 1,51 m dal centro. Nel dettaglio 60 mm a 28 cm dall’incrocio.

[Ticket #172](https://github.com/eidolon-game/eidolon-main/issues/172) · [Sorgente](SM_NoahWoodenSword.blend) · [Export](SM_NoahWoodenSword.glb) · [Collisione separata](UCX_SM_NoahWoodenSword.glb) · [Manifest](manifest.json) · [SHA-256](SHA256SUMS)

ID `prop_noah_wooden_sword`. Team Simone / Eidolon, [diritti riservati](../../COPYRIGHT.md). Modello e superfici originali. Le funzioni di costruzione, generazione dei campi e verifica sono adattate dagli [strumenti interni di #113](https://github.com/eidolon-game/eidolon-main/tree/084083948a30fbfc6e3acc910560b31b86f2fe99/ContentSource/FirstDescentDormLamp).

| Luce e distanza | A · prima | B · dopo |
|---|---|---|
| Campo · diffusa | ![A Campo · diffusa](proof/game_soft_A.png) | ![B Campo · diffusa](proof/game_soft_B.png) |
| Campo · radente | ![A Campo · radente](proof/game_rim_A.png) | ![B Campo · radente](proof/game_rim_B.png) |
| Dettaglio · diffusa | ![A Dettaglio · diffusa](proof/close_soft_A.png) | ![B Dettaglio · diffusa](proof/close_soft_B.png) |
| Dettaglio · radente | ![A Dettaglio · radente](proof/close_rim_A.png) | ![B Dettaglio · radente](proof/close_rim_B.png) |

**Rotazione di controllo di B** · [retro in diffusa](proof/back_soft_B.png) e [retro in radente](proof/back_rim_B.png).

Coppie ricavate dagli export riaperti in Cycles CPU con 12 campioni, AgX Medium High Contrast ed esposizione 0. Stessa trasformazione, sfondo, luci e focale per A e B. Campo 1600 × 900 e dettaglio 1280 × 960. Il banco isola l’oggetto dal resto della scena.

Metri, Blender +Z alto e fronte −Y, glTF +Y alto. Una UV con ripetizione per i materiali. Ogni famiglia ha colore sRGB, ORM lineare (occlusione neutra, rugosità, metallo) e normale tangente +Y. Nessuna emissione. Controllo Blender 4.3.2 Linux su parti chiuse, volumi, orientamento, aree UV, tangenti, trasformazioni, PNG incorporati, convessità dei volumi di selezione e confronto esatto di coordinate e numero di triangoli dopo reimport. Un solo livello di dettaglio. Le prestazioni in scena sono da misurare.

## Misure e limiti

- Volume 15,30 × 3,76 × 39,00 cm. La scala è una proposta per la mano di Noah. Pivot al centro del palmo, 5,2 cm sopra il fondo. 18 parti editabili, 28.640 triangoli, due volumi convessi di selezione. Frassino 1024², canapa 512². Lo spago è suddiviso in giri chiusi, legature ed estremità. I trefoli compressi si sovrappongono nei contatti.
- [Controllo dei contatti](proof/contact.json) in posa rigida. Su nove punti l’errore all’interfaccia fra i listelli è inferiore a 0,001 mm. Per tutti e sei i giri la minima distanza campionata da ciascun pezzo è inferiore a 0,025 mm. Tutte le parti sono connesse all’insieme. Entro 15 mm dall’asse i primi vertici estranei all’impugnatura iniziano a 42,1 mm sopra il pivot. L’estremità pendente più bassa scende lateralmente a 29,4 mm. Verificare che non tagli le dita.
- Oggetto statico. La prova non simula la tenuta sotto carico o le fasi della legatura. Controllare ancora la mano di Noah, la posa di Kael in ginocchio e la dimensione nel campo reale. Khronos glTF Validator 2.0.0-dev.3.10 su A, B e volumi, zero errori e zero avvisi.

## Ripetere su copia

```bash
sha256sum -c SHA256SUMS
blender -b --factory-startup --python-exit-code 1 -P build.py -- --check
blender -b --factory-startup --python-exit-code 1 -P contact.py
python views.py A
python views.py B
```

Per ricostruire gli export usare `python surfaces.py` con NumPy, Pillow e SciPy, poi la prima riga Blender senza `-- --check`. Per le immagini usare Python con bpy 4.3.0 e denoise. Un nuovo salvataggio del sorgente cambia le impronte.

**Brendon · import UE 5.9.0 e partita NON ESEGUITI.** Dopo #92 in una copia, controllare 39 cm e pivot nella mano a posa ferma. Provare il profilo a 50 mm. Verificare il nodo ai mip di gioco, le dita sui due lati e i volumi di selezione separati senza bloccare il movimento. Allegare SHA, macchina, preset, costo e viste a #172.
