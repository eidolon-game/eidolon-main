# Mantide d’architrave · Rifinitura del preavviso

[Confronto animato B/C](proof/motion.mp4) · [GLB C](LintelMantis.glb) · [Misure](proof/checks.json) · [Campioni](proof/samples.csv) · [Ripetere la prova](acceptance.md) · [Indice](checkpoint.md) · [#146](https://github.com/eidolon-game/eidolon-main/issues/146) · [Bozza #147](https://github.com/eidolon-game/eidolon-main/pull/147)

**C in attesa della revisione di Simba.** A riproduce il catalogo statico partendo dai [cinque sorgenti Eidolon](manifest.json). La sua impronta differisce da quella del [GLB storico escluso nella migrazione](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/migration/file.tsv#L1779). B è il [GLB già consegnato a ceb3420](https://github.com/eidolon-game/eidolon-main/blob/ceb34200e0cda4c3415decf9a81ba2b44096ee37/ContentSource/ReviewLintelMantis/LintelMantis.glb). C mantiene il preavviso di B. Tutte le viste provengono da file GLB riaperti in Blender 4.3.2.

## Posa di partenza · primo piano e percorso

Stessa scala, camera, luce ed esposizione per riga. A dispone della sola posa statica. B e C sono al fotogramma 0, con le lame alzate. Aprire ogni immagine per vedere i 1280 × 720 pixel originali.

| A · Ricostruzione storica | B · Prima bozza | C · Rifinitura |
|---|---|---|
| [![A, ritratto](proof/portrait_A.png)](proof/portrait_A.png) | [![B, ritratto](proof/portrait_B.png)](proof/portrait_B.png) | [![C, ritratto](proof/portrait_C.png)](proof/portrait_C.png) |
| [![A, percorso](proof/distance_before.png)](proof/distance_before.png) | [![B, percorso](proof/distance_B0.png)](proof/distance_B0.png) | [![C, percorso](proof/distance_C0.png)](proof/distance_C0.png) |

- **Torace.** In B il cilindro chiaro separava due file di dischi. Quattro placche ventrali seguono il volume esistente e si restringono verso l’addome. Dal percorso, a 4,95 m in pianta, rimangono distinguibili la cresta e i bordi sovrapposti.
- **Spalle e pieghe.** I bracci diritti finivano in sfere. Le spalle ora si allargano sotto il capo e si assottigliano verso il gomito. Gli scudi dei gomiti e i polsi avvolgono i perni. La variazione di pigmento segue le creste della chitina.
- **Occhi.** In B l’arancione uniforme prevaleva sulla forma. In C il bordo ambrato circonda una superficie obliqua più scura. La curvatura, un rilievo fine e la rugosità modulano il riflesso delle luci reali del set. Il materiale rimane lucido. Nessun riflesso dipinto e nessuna postproduzione. A distanza si legge il contrasto fra centro e bordo, mentre il rilievo fine si distingue solo da vicino.

## Preavviso · fotogramma 46 su 0–57, circa 0,767 s

| B · Prima bozza | C · Rifinitura |
|---|---|
| [![B, percorso](proof/distance_after.png)](proof/distance_after.png) | [![C, percorso](proof/distance_C.png)](proof/distance_C.png) |
| [![B, mensola](proof/perch_after.png)](proof/perch_after.png) | [![C, mensola](proof/perch_C.png)](proof/perch_C.png) |
| [![B, tre quarti](proof/close_after.png)](proof/close_after.png) | [![C, tre quarti](proof/close_C.png)](proof/close_C.png) |

Dopo il completamento dell’Ossario, la [Galleria degli Architravi](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Content/Eidolon/Data/Dungeons/abyss_003_authored.json#L129-L209) introduce una singola Mantide sulla mensola est. Il giocatore deve riconoscere la minaccia anche senza il colore. Il [bestiario](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/art/creatures/first-descent-bestiary.md#L24) descrive due lame che si abbassano prima della picchiata. Questo studio copre i [0,95 secondi del preavviso](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonLintelMantisRules.h#L8-L15) e si ferma sulla posa raccolta.

Il [filmato B/C](proof/motion.mp4) sincronizza le due esportazioni con camera fissa. Due passaggi a velocità reale e uno a un quarto, con pause agli estremi. Le punte scendono di 107,50 cm fino al fotogramma 46. La sagoma delle antenne si libera nello stesso momento. Le coordinate dei triangoli delle lame coincidono in 115 pose confrontate. La [mensola con A](proof/perch_before.png) e il [dettaglio statico](proof/close_before.png) restano disponibili con il [filmato originale A/B](https://github.com/eidolon-game/eidolon-main/blob/ceb34200e0cda4c3415decf9a81ba2b44096ee37/ContentSource/ReviewLintelMantis/proof/motion.mp4).

## Peso dell’esportazione

| Versione | Triangoli | Vertici GLB | Primitive | Ossa | Byte |
|---|---:|---:|---:|---:|---:|
| A | 56.136 | 39.102 | 84 | 0 | 16.107.132 |
| B | 56.488 | 36.638 | 7 | 7 | 16.721.104 |
| C | 53.928 | 33.249 | 7 | 7 | 16.576.388 |

**C risparmia 2.560 triangoli, 3.389 vertici e 144.716 byte su B.** Rispetto ad A mantiene il costo del rig e aggiunge pigmento `COLOR_0` su tre primitive. Gli 8 bit per componente bastano per le variazioni locali. Si riusano le 14 immagini e i sette materiali. Nessuna nuova mappa o estensione glTF.

**Limiti.** Studio Blender su mensola ricostruita. Import UE 5.9.0, gioco e profilazione da eseguire con Brendon. Verificare soprattutto `COLOR_0`, riflessi, camera effettiva, orientamento, contatti, collisioni, memoria, mipmap e LOD. Il movimento riguarda le due braccia. Ombra sul bersaglio, suono, picchiata, atterraggio e recupero rimangono fuori prova.
