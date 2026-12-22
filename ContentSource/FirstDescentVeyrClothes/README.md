# K · Gli abiti piegati accanto a Elara

[Ticket #157](https://github.com/eidolon-game/eidolon-main/issues/157) · [Regia e requisiti P0](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md#richieste-3d) · [Inventario](../../docs/studio/production/prima-discesa-catalogo-3d.md) · [Riscontro sulle fonti](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7954086730)

**`env_asset_veyr_folded_clothes`** · `ch_02_sc_007_shot_002` · [Sorgente Blender](SM_Veyr_Abiti.blend) · [GLB](SM_Veyr_Abiti.glb) · [Collisione proposta](UCX_SM_Veyr_Abiti.glb) · [Misure](manifest.json) · [Impronte](SHA256SUMS)

La camiciola avorio è ripiegata sopra un secondo strato di lino e un capo color robbia. Il collo, le asole, i bottoni di filo e le due maniche corte danno la scala. I polsini verdi con impunture chiare devono separarsi dal fondo e rimanere leggibili prima della [risposta di Elara](../../docs/studio/narrative/screenplay/act-01/chapter-02.md#L56-L57). La tinta è una scelta visiva per la prova. Il [gilet blu indossato di #143](https://github.com/eidolon-game/eidolon-main/pull/143) resta separato. La [specifica generica](../../Content/Eidolon/Equipment/registry.json#L1163-L1177) `equipment_prop_clothing_prototype` misura 55 × 32 × 80 cm e non contiene il capo piegato.

![Camera di ispezione simulata · K](proof/gioco.png)

![Dettaglio del GLB reimportato · K](proof/vicino.png)

## Posa e lettura

Sedia di Elara, centro a (0, −85, 45) cm, rotazione Z 0°. Quota del sedile proposta. La sagoma sul piano da 45 × 45 cm lascia almeno 6,3 cm ai bordi e la base tocca il sedile a Z locale zero. Camera d’ispezione (120, −76, 156) cm a 1,60 m dal centro. Dal primo punto (120, −120, 156) il montante copriva un polsino. Dettaglio a 74,6 cm. Provare di nuovo con spalla di Kael e sedia definitiva.

Luce di focolare e riempimento freddo invariati nelle due viste. Sono render Cycles CPU da GLB reimportato in bpy 4.3.0, 12 campioni con denoising e AgX Medium High Contrast. Lente da 50 mm per l’[ispezione prevista](../../docs/studio/art/animation/first_descent_shots.json#L446-L465), sensore orizzontale 36 mm. Scena di prova `env_study_home_present` con [posizioni relative](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json#L240-L272) e [ingombri del kit](../../Content/Eidolon/Environment/FirstDescent/kit-manifest.json#L42-L60). Arredi, attori assenti e inquadrature non stabiliscono coordinate di missione. Il set non è esportato.

## Dati per l’import

- Unità in metri e Z alto. Ingombro locale XYZ **31,816 × 28,843 × 11,418 cm**. Pivot sul piano della seduta al centro della pila, collo verso +Y. 57 parti visive editabili. L’export unito ha 17416 triangoli. Asset statico per l’ispezione. Nessun rig o clip richiesto per la posa rappresentata.
- Lino, robbia e bordura con intreccio, variazione del filato e pieghe modellate. Mappe 512². 9 PNG originali sia nel blend sia nel GLB. BaseColor sRGB, ORM lineare con R neutro, G rugosità e B metallicità, normali tangenti +Y. UV0 con riuso intenzionale. UV1 da generare solo se si precalcola la luce.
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

**Qualità / Simba** · Verificare il profilo della manica e la scala infantile dalla camera laterale, compreso lo stacco dalla seduta. Riportare il riscontro con ID e SHA sul ticket.

**Brendon · UE 5.9.0** · Import **NON ESEGUITO**. Riproduzione in gioco **NON ESEGUITA**. Dopo la presa in carico provare la Static Mesh isolata a scala 1, controllare centimetri, pivot, verde della normale, mipmap e visibilità con Kael. Verificare che l’ispezione selezioni un solo reperto. Annotare separatamente import e prova giocata. Nessuna approvazione presunta.
