# L · Il registro di nascita accanto a Darius

[Ticket #158](https://github.com/eidolon-game/eidolon-main/issues/158) · [Regia e requisiti P0](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md#richieste-3d) · [Inventario](../../docs/studio/production/prima-discesa-catalogo-3d.md) · [Riscontro sulle fonti](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7954086730)

**`env_asset_veyr_birth_record`** · `ch_02_sc_007_shot_003` · [Sorgente Blender](SM_Veyr_Nascite.blend) · [GLB](SM_Veyr_Nascite.glb) · [Collisione proposta](UCX_SM_Veyr_Nascite.glb) · [Misure](manifest.json) · [Impronte](SHA256SUMS)

L’oggetto per le [battute 005–006](../../docs/studio/narrative/screenplay/act-01/chapter-02.md#L58-L59) è già aperto sulla voce da leggere. La pagina sinistra è rigata. Una linguetta rossa indica il campo libero a destra. Sul tavolo lo distinguono dal foglio di Noah il dorso, i due piatti in cuoio con angolari, i fascicoli e il segnalibro di stoffa. Il [registro della Gilda #141](https://github.com/eidolon-game/eidolon-main/pull/141) rimane dedicato al rapporto. Nessuna sua mesh è inclusa.

**Localizzazione.** Sul materiale `M_Dorm_Folio` usare il rettangolo interno di UV0, U 0,19–0,80 e V 0,43–0,57. Sono circa 12,7 × 4,1 cm al centro della pagina destra. Mostrare nella lingua di gioco la voce relativa ai tre anni secondo la regia. Nessun nome, data, numero o carattere fittizio sono stampati. La versione è aperta come richiesto nello studio 3D. Un’eventuale transizione di apertura e il testo dinamico restano a regia e sviluppo.

![Camera di ispezione simulata · L](proof/gioco.png)

![Dettaglio del GLB reimportato · L](proof/vicino.png)

## Posa e lettura

Centro del dorso sul tavolo presso Darius (40, −8, 80) cm, rotazione Z +8°. Camera d’ispezione (91, −103, 156) cm a 1,31 m. Dettaglio a 86,5 cm.

### Confronto delle tre consegne di casa Veyr

![Inquadratura d’insieme con il disegno a sinistra, il registro a destra e gli abiti sulla sedia](proof/insieme.png)

Vista supplementare a 31 mm da (193, −162, 188) cm. J e K sono letti rispettivamente da [9b73b5b](https://github.com/eidolon-game/eidolon-main/commit/9b73b5b151d8e4e9617758f2fea5daa72b6521b7) e [2fa51ea](https://github.com/eidolon-game/eidolon-main/commit/2fa51ea76011c099fe934593db1f88f5d0778bcd), senza incorporarli nel GLB. [Controllo sulle posizioni](placement.py) con `python placement.py` dalla cartella della consegna. Lungo X restano **39,08 cm** tra disegno e registro. La pila conserva **6,30 cm** dal bordo più vicino della sedia. Le tre basi sono entro 0,1 mm dai supporti nominali. [Impronte e risultati](proof/pose.json). Verificare in gioco gli ingombri reali degli attori e il ritorno del controllo in tutti i sei ordini d’ispezione.

Luce di focolare e riempimento freddo invariati nelle due viste. Sono render Cycles CPU da GLB reimportato in bpy 4.3.0, 12 campioni con denoising e AgX Medium High Contrast. Lente da 50 mm per l’[ispezione prevista](../../docs/studio/art/animation/first_descent_shots.json#L446-L465), sensore orizzontale 36 mm. Scena di prova `env_study_home_present` con [posizioni relative](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json#L240-L272) e [ingombri del kit](../../Content/Eidolon/Environment/FirstDescent/kit-manifest.json#L42-L60). Arredi, attori assenti e inquadrature non stabiliscono coordinate di missione. Il set non è esportato.

## Dati per l’import

- Unità in metri e Z alto. Ingombro locale XYZ **46,26 × 38,171 × 3,497 cm**. Pivot sul piano del tavolo sotto il centro del dorso, testa verso +Y. 49 parti visive editabili. L’export unito ha 16494 triangoli. Asset statico per l’ispezione. Nessun rig o clip richiesto per la posa rappresentata.
- Cuoio, ottone, segnalibro tessuto, taglio della carta e due pagine differenti. Mappe 1024² per i due fogli superiori e 512² per gli altri materiali. 18 PNG originali sia nel blend sia nel GLB. BaseColor sRGB, ORM lineare con R neutro, G rugosità e B metallicità, normali tangenti +Y. UV0 con riuso intenzionale. UV1 da generare solo se si precalcola la luce.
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

**Qualità / Simba** · Verificare il margine per la voce localizzata sui tre anni, la distinzione dal registro di Gilda e la leggibilità dei tre reperti insieme. Riportare il riscontro con ID e SHA sul ticket.

**Brendon · UE 5.9.0** · Import **NON ESEGUITO**. Riproduzione in gioco **NON ESEGUITA**. Dopo la presa in carico provare la Static Mesh isolata a scala 1, controllare centimetri, pivot, verde della normale, mipmap e visibilità con Kael. Verificare che l’ispezione selezioni un solo reperto. Annotare separatamente import e prova giocata. Nessuna approvazione presunta.
