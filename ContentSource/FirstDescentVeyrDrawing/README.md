# J · Il disegno di Noah sul tavolo di Lyra

[Ticket #155](https://github.com/eidolon-game/eidolon-main/issues/155) · [Regia e requisiti P0](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md#richieste-3d) · [Inventario](../../docs/studio/production/prima-discesa-catalogo-3d.md) · [Riscontro sulle fonti](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7954086730)

**`env_asset_veyr_drawing`** · `ch_02_sc_007_shot_001` · [Sorgente Blender](SM_Veyr_Disegno.blend) · [GLB](SM_Veyr_Disegno.glb) · [Collisione proposta](UCX_SM_Veyr_Disegno.glb) · [Misure](manifest.json) · [Impronte](SHA256SUMS)

Tre fogli sfalsati con bordi irregolari e un angolo sollevato. Sul primo, la figura più grande solleva la spada e tiene per mano la più piccola. La lama scura si stacca dal foglio anche senza testo. Il sole e le due figure riprendono [`text.noah_drawing`](../../docs/studio/narrative/world-bible/collectibles.md#L7-L8), proposta testuale `noah_drawing`. La spada deriva dalla [risposta di Lyra](../../docs/studio/narrative/screenplay/act-01/chapter-02.md#L54-L55). Colori e tratti infantili sono un’interpretazione grafica. Nessuna frase è impressa nella texture.

![Camera di ispezione simulata · J](proof/gioco.png)

![Dettaglio del GLB reimportato · J](proof/vicino.png)

## Posa e lettura

Tavolo di Lyra, centro del foglio a (−40, −8, 80) cm, rotazione Z −8°. Camera d’ispezione (−84, −104, 156) cm a 1,30 m. Dettaglio a 66 cm. Il bordo incurvato eccede il volume ridotto di selezione.

Luce di focolare e riempimento freddo invariati nelle due viste. Sono render Cycles CPU da GLB reimportato in bpy 4.3.0, 12 campioni con denoising e AgX Medium High Contrast. Lente da 50 mm per l’[ispezione prevista](../../docs/studio/art/animation/first_descent_shots.json#L446-L465), sensore orizzontale 36 mm. Scena di prova `env_study_home_present` con [posizioni relative](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json#L240-L272) e [ingombri del kit](../../Content/Eidolon/Environment/FirstDescent/kit-manifest.json#L42-L60). Arredi, attori assenti e inquadrature non stabiliscono coordinate di missione. Il set non è esportato.

## Dati per l’import

- Unità in metri e Z alto. Ingombro locale XYZ **35,201 × 37,866 × 1,822 cm**. Pivot sul piano del tavolo sotto il centro del disegno, alto verso +Y. 3 parti visive editabili. L’export unito ha 9288 triangoli. Asset statico per l’ispezione. Nessun rig o clip richiesto per la posa rappresentata.
- Carta e disegno. Fibre e tratto pigmentato con usura differenziata. Foglio superiore 1024², altri due 512². 6 PNG originali sia nel blend sia nel GLB. BaseColor sRGB, ORM lineare con R neutro, G rugosità e B metallicità, normali tangenti +Y. UV0 con riuso intenzionale. UV1 da generare solo se si precalcola la luce.
- Il GLB UCX separato contiene 1 volume convesso per l’ispezione, 12 triangoli. Lasciare liberi Pawn e Camera. Nessuna collisione automatica. Il supporto ha la propria collisione.

Team Simone per Eidolon, [diritti riservati](../../COPYRIGHT.md). Forme e mappe realizzate da codice originale per il progetto. Niente texture esterne, materiali privati o import da La Gola. L’ID di produzione è proposto per il catalogo 3D e rimane separato dagli ID di salvataggio.

## Ripetibilità e limiti

Dalla cartella della consegna sulla stessa revisione della PR, eseguire prima i due comandi di verifica. Le utility condivise sono in [FirstDescentDormLamp](../FirstDescentDormLamp/workshop.py) e [FirstDescentVeyrDrawing](../FirstDescentVeyrDrawing/home.py). Per ricostruire usare una copia separata con Python 3, NumPy 2.3.5, SciPy 1.17 e Pillow 13 per le mappe, Blender 4.3.2 per le mesh e Python 3.11 con bpy 4.3.0 e NumPy 1.26 per i render.

```sh
sha256sum -c SHA256SUMS
blender -b --factory-startup --python-exit-code 1 -P verify.py

# Rigenerazione facoltativa in copia di lavoro
python maps.py
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P verify.py
python3.11 render.py --
```

[Controlli](../FirstDescentDormLamp/inspect_asset.py) su sorgente e GLB superati. Chiusura e orientamento per componente, aree 3D e UV, tangenti, trasformazioni, posizioni esatte, triangoli, collegamenti PBR, byte delle immagini e convessità. I controlli non escludono ogni intersezione fra parti. Khronos glTF Validator 2.0.0-dev.3.10 su entrambi gli export, zero errori e zero avvisi. Blender segnala il campionatore ORM condiviso, i due canali usano le stesse impostazioni.

**Qualità / Simba** · Controllare se il giocatore riconosce la figura con la spada prima della didascalia e distingue il foglio dal registro. Riportare il riscontro con ID e SHA sul ticket.

**Brendon · UE 5.9.0** · Import **NON ESEGUITO**. Riproduzione in gioco **NON ESEGUITA**. Dopo la presa in carico provare la Static Mesh isolata a scala 1, controllare centimetri, pivot, verde della normale, mipmap e visibilità con Kael. Verificare che l’ispezione selezioni un solo reperto. Annotare separatamente import e prova giocata. Nessuna approvazione presunta.
