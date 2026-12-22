# Ariete midollare · Due raschiate prima della carica

[**Filmato A/B**](proof/motion.mp4) · [GLB animato](MarrowRam.glb) · [139 pose](proof/samples.csv) · [Verifiche](proof/checks.json) · [Come ripetere la prova](acceptance.md) · [Provenienza](manifest.json) · [Indice](checkpoint.md) · [#148](https://github.com/eidolon-game/eidolon-main/issues/148)

Nel [Portico spezzato, piano 5](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Content/Eidolon/Data/Dungeons/abyss_005_authored.json#L211-L245), si può sbloccare il fermo inducendo l’Ariete a colpire la traversa. Le [due raschiate](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/art/creatures/first-descent-bestiary.md#L28) devono avvertire della carica anche a suono spento. Questo studio si ferma alla posa di lancio.

**Guardare il filmato dalla prima alzata al muso abbassato.** A sinistra, il controllo statico ricostruito dalle ricette originali. A destra, il GLB B riaperto con la clip `Ram19_TwoScrapes_115`. Camera ferma, due passaggi a velocità reale e uno rallentato a un quarto. Il segnale dura **1,15 s**, con cambio di zampa a 0,60 s.

## In corsia · 4 metri in pianta

Camera di studio dalla cella d’incontro verso il punto di comparsa. Lo zoccolo sinistro della creatura appare a destra nell’immagine frontale. Per ogni coppia restano uguali camera, focale, scala, luce ed esposizione. Aprire i PNG per vederli a piena risoluzione.

| A · Catalogo statico | B · Posa iniziale |
|---|---|
| [![A nella corsia](proof/lane_A.png)](proof/lane_A.png) | [![B a riposo](proof/lane_B0.png)](proof/lane_B0.png) |

| B · Sinistra a 0,183 s | B · Destra a 0,767 s |
|---|---|
| [![Primo sollevamento](proof/lane_B1.png)](proof/lane_B1.png) | [![Secondo sollevamento](proof/lane_B2.png)](proof/lane_B2.png) |

## Tre cambiamenti da controllare

1. **Appoggio.** Gli otto mezzi zoccoli di A sono tondeggianti e si fermano 5 mm sopra il pavimento. B riutilizza gli stessi vertici, allarga la zona di appoggio e separa le punte. Le fibre sporgenti sul ginocchio seguono la rotula durante la flessione.
2. **Alternanza.** In A le zampe rimangono dritte. In B il peso passa sul lato opposto, lo zoccolo sale, avanza e raschia all’indietro. Durante il contatto misurato il sinistro arretra di 19,79 cm e il destro di 19,45 cm. La deriva massima delle altre tre zampe è 0,22 mm arrotondando per eccesso.
3. **Attesa e partenza.** Il cuneo frontale di A mantiene la stessa quota. In B sale al primo segnale, si inclina al secondo e termina 37,26 cm sotto la posizione iniziale. La radice resta ferma. Il movimento della testa è visibile anche senza variazioni di luce o colore.

| A · Tre quarti e profilo | B · Stessa posa di partenza |
|---|---|
| [![A da vicino](proof/close_A.png)](proof/close_A.png) | [![B da vicino](proof/close_B0.png)](proof/close_B0.png) |
| [![A di profilo](proof/profile_A.png)](proof/profile_A.png) | [![B di profilo](proof/profile_B0.png)](proof/profile_B0.png) |

| B · Prima alzata, fotogramma 11 | B · Seconda alzata, fotogramma 46 |
|---|---|
| [![Prima alzata da vicino](proof/close_B1.png)](proof/close_B1.png) | [![Seconda alzata da vicino](proof/close_B2.png)](proof/close_B2.png) |
| [![Prima alzata di profilo](proof/profile_B1.png)](proof/profile_B1.png) | [![Seconda alzata di profilo](proof/profile_B2.png)](proof/profile_B2.png) |

Il profilo mostra bene la flessione sotto il peso. Al secondo segnale la zampa sul lato lontano è parzialmente coperta. La vista frontale permette di distinguere entrambe le alzate.

## Peso e stato

| GLB | Triangoli | Vertici esportati | Primitive | Ossa | Byte |
|---|---:|---:|---:|---:|---:|
| A | 93.548 | 59.978 | 86 | 0 | 9.834.596 |
| B | 93.548 | 60.045 | 7 | 15 | 11.236.020 |

**+1.401.424 byte** per il passaggio al modello animato con indici, pesi e chiavi. Invariati sette materiali, sei immagini e numero di triangoli. Le primitive nel GLB non misurano le chiamate di disegno o il tempo GPU. Il carico geometrico di partenza rimane elevato. LOD e costo richiedono una prova con gli altri attori.

**Studio Blender in attesa di QA.** L’impronta di A differisce dalla [voce storica esclusa](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/migration/file.tsv#L1785). [Procedura e confronto delle impronte](acceptance.md). Il controllo di contatto in B misura uno scarto massimo di 0,26 mm dal pavimento durante le raschiate. La forma più semplice degli occhi e le piastre dorsali del prototipo restano. La camera e la corsia sono di studio. Import UE 5.9.0, partita, carica, urto, frenata e profilazione restano da provare.
