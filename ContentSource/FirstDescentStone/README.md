# Prima Discesa · pietra delle Catacombe

[Inventario e responsabilità](../../docs/studio/production/abisso-lotto-01.md) · [Manifest delle misure](manifest.json) · [Impronte SHA-256](SHA256SUMS) · [Ticket #108](https://github.com/eidolon-game/eidolon-main/issues/108)

![Studio dei quattro moduli, vista dall’interno della camera verso il passaggio](proof/insieme.jpg)

Studio di montaggio in Blender, 1920 × 1080. I quattro moduli sono istanziati per valutare la linea di vista, la ripetizione del lastricato e il passaggio tra luce calda e fredda. Lunghezza della galleria, luci e ripetizioni sono di studio. La mappa del minuto rimane intatta. **Import UE 5.9.0, partita e packaging NON ESEGUITI. Approvazione in gioco in attesa.**

## Galleria dai GLB riaperti

Le misure sono larghezza × profondità × altezza in cm. La camera a distanza di gioco è a 156 cm di quota. Le distanze orizzontali sono dal centro del modulo. I dettagli mantengono le stesse quattro luci e la stessa esposizione della vista intera. Le immagini aprono gli originali a 1440 × 1080.

| Modulo e file | Distanza di gioco simulata | Dettaglio |
|---|---|---|
| **Arco** · 377,6 × 83,76 × 300<br>13.732 triangoli · 4 parti<br>4,63 m · 31 mm<br>[Blender](SM_A01_Arco.blend) · [GLB](SM_A01_Arco.glb) · [5 volumi](UCX_SM_A01_Arco.glb) | [![Arco e luce libera](proof/Arco_gioco.jpg)](proof/Arco_gioco.jpg) | [![Imposta, conci, ossidazione e nervature](proof/Arco_vicino.jpg)](proof/Arco_vicino.jpg) |
| **Parete** · 400 × 50 × 300<br>13.164 triangoli · 5 parti<br>4,83 m · 31 mm<br>[Blender](SM_A01_Parete.blend) · [GLB](SM_A01_Parete.glb) · [1 volume](UCX_SM_A01_Parete.glb) | [![Parete e piano di appoggio centrale](proof/Parete_gioco.jpg)](proof/Parete_gioco.jpg) | [![Giunti sfalsati, nicchia e grappa](proof/Parete_vicino.jpg)](proof/Parete_vicino.jpg) |
| **Pilastro** · 80 × 80 × 300<br>8.552 triangoli · 3 parti<br>3,86 m · 27 mm<br>[Blender](SM_A01_Pilastro.blend) · [GLB](SM_A01_Pilastro.glb) · [1 volume](UCX_SM_A01_Pilastro.glb) | [![Pilastro perimetrale](proof/Pilastro_gioco.jpg)](proof/Pilastro_gioco.jpg) | [![Palmetta e capitello profilato](proof/Pilastro_vicino.jpg)](proof/Pilastro_vicino.jpg) |
| **Lastricato** · 200 × 200 × 18<br>5.064 triangoli · 2 parti<br>2,92 m · 38 mm<br>[Blender](SM_A01_Lastricato.blend) · [GLB](SM_A01_Lastricato.glb) · [1 volume](UCX_SM_A01_Lastricato.glb) | [![Inserto modulare a filo](proof/Lastricato_gioco.jpg)](proof/Lastricato_gioco.jpg) | [![Taglio radiale e tarsie consumate](proof/Lastricato_vicino.jpg)](proof/Lastricato_vicino.jpg) |

## Raccordo con la regia

[Due priorità di #109](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7931064862) · [Bozza di regia #111](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md). Viste di studio dai GLB riaperti, 1600 × 900, 16 campioni, ottica 18 mm su 36 mm, campo orizzontale 90° ipotizzato. I pannelli di chiusura e le luci servono al confronto. Nessuna scena salvata nel progetto.

| Dal limite del minuto | Dal centro della camera |
|---|---|
| [![Asse X 2055](proof/asse_2055.jpg)](proof/asse_2055.jpg) | [![Asse X 2500](proof/asse_2500.jpg)](proof/asse_2500.jpg) |
| Occhio (2055, 500, 156) cm lungo +X. L’arco si distingue oltre la strozzatura d’ingresso. | Occhio (2500, 500, 156) lungo +X. Il corridoio e la chiave restano in campo a 3 m dall’arco. |

[![Proiezione della camera a spalla verso parete e varco](proof/spalla_parete.jpg)](proof/spalla_parete.jpg)

Proposta di appoggio su (2500, 330, 96) cm. Braccio camera nominale 350 cm, spalla +45 e quota +60 come nel [personaggio](../../Source/Eidolon/EidolonCharacter.cpp). Sguardo orizzontale ruotato di 35° da −Y verso +X per includere l’arco a destra. Sul GLB della parete 49 raggi coprono 12 × 12 cm di pietra piana, a intervalli di 2 cm. La zona è centrata a (2500, 250, 136) con pivot a (2490, 232, 0), fronte verso +Y. Verificare in UE portata del palmo, occultamento da corpo e spada, retrazione camera e visibilità durante lo slittamento dei giunti. Questi render escludono personaggio, animazione ed effetto.

## Forma, scala e materiali

L’arco è il campione iniziale. Diciassette settori disegnano l’intradosso ribassato. La chiave, le imposte e le nervature distinguono il varco dalla grata mobile. La parete riprende i conci attorno a due nicchie cieche e lascia libera la fascia centrale. Il pilastro ripete la palmetta in rilievo su quattro facce. Le tarsie al suolo seguono il taglio delle lastre. Gli inserti di bronzo sono decorativi, privi di emissione e senza funzione narrativa. Rattoppo Cinema guida la revisione di luce, materia e leggibilità. Il confronto in movimento resta aperto.

- Blender in metri, Z in alto, fronte verso −Y, scala applicata 1. GLB 2.0 in metri con conversione standard Y in alto. Origine al centro della base per tutti e quattro. Posare il lastricato a Z −18 cm per avere il calpestio a zero, come negli [studi del kit](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json). Le parti sono mesh editabili per gruppo, con elementi separabili per isola. I volumi UCX sono nascosti nel file di lavoro e riattivabili dall’Outliner.
- Pietra stratificata, smussi, intagli e fasce metalliche riprendono il [riferimento cromatico dell’Abisso](../../docs/studio/art/environment/art-bible.md) `#53595B`. [Stone](textures/Stone_BaseColor.png) a 1024² per metro e [Metal](textures/Metal_BaseColor.png) a 512² per mezzo metro. BaseColor sRGB, normal map tangente +Y e ORM lineari. R bianco neutro, G rugosità, B metallicità. Nessuna occlusione precalcolata. Conservare i fattori di tinta dei materiali glTF.
- UV0 a proiezione planare per faccia con ripetizione, circa 784–1.024 px/m misurati per area. Sovrapposizioni volontarie per texture ripetibili. Nessuna UV lightmap univoca. Un solo LOD per modulo. Profilare costi, LOD e ombre in UE prima di aumentare le istanze.
- I convessi semplificano le decorazioni. Sulla parete il piano centrale è arretrato di 7 cm rispetto al volume esterno. Verificare a parte la distanza mano-pietra. Il pilastro usa l’ingombro della base su tutta l’altezza. Il lastricato usa un piano continuo sopra fughe e smussi.

## Verifica per Brendon · UE 5.9.0

1. Confermare in [#108](https://github.com/eidolon-game/eidolon-main/issues/108) commit e SHA-256 dei file ricevuti. Usare un progetto o livello di prova isolato. Importare i quattro `SM_A01_*.glb` come Static Mesh, senza collisione automatica. Confrontare assi, dimensioni in cm e pivot con il [manifest](manifest.json) prima di applicare correzioni di scala.
2. Controllare materiali, tinte, normali e riflessi sul bronzo. Se si ricostruiscono i materiali a mano usare le [sei mappe](textures), sRGB solo sul colore e conversione del verde da OpenGL a DirectX una sola volta. Per luce statica preparare UV1 dedicate.
3. I GLB `UCX_` sono riferimenti separati. Non presupporre associazione automatica. Riprodurre i box in collisione semplice usando min/max locali di `convex_boxes_cm`, trasformati con gli stessi assi del visivo. Per ogni box centro = (min + max) / 2, dimensioni = max − min. Sull’arco mantenere cinque box distinti, evitando un convesso sull’intero vano.
4. Provare luce 200 × 240, capsula R42/H192, camera in entrambi i sensi, schivata, cuciture, navmesh e appoggio. Controllare separatamente il [vincolo dell’interazione a 180 cm](../../docs/studio/production/abisso-lotto-01.md). Riportare impostazioni, pacchetti, presa in carico, esito di import e prova giocata distinti, con ripresa e difetti. Conservare l’ordine di accettazione di #91.

## Verifica ripetibile fuori motore

Dalla cartella di questo file, su una copia pulita, Linux e Blender 4.3.2 con importatore glTF incluso. Senza `--baseline` la verifica legge solo il lotto. Con l’opzione aggiuntiva confronta il layout di Source/Eidolon con quello in Content, verifica il kit e controlla i GLB pubblici della base.

```sh
sha256sum -c SHA256SUMS
blender -b --factory-startup --python-exit-code 1 -P verify.py -- --baseline
```

- **PASS** su quattro .blend riaperti, quattro visivi e quattro file UCX. [verify.py](verify.py) controlla bordi chiusi e coerenti nei sorgenti, area e volume, immagini incorporate, flussi delle tangenti, triangoli, UV, posizioni, origine e ingombri dopo import. Taglia i triangoli contro l’interno del rettangolo di passaggio, compresi quelli dei proxy. Tolleranza sul bordo 0,01 mm. È una prova geometrica statica. I solidi di finitura si innestano nel corpo del modulo.
- **PASS** su otto GLB con Khronos glTF Validator 2.0.0-dev.3.10, zero errori e zero avvisi. Blender segnala la condivisione del campionatore tra nodi immagine. Ogni GLB visivo ha un solo sampler, sei immagini identiche ai PNG su disco e le tre mappe collegate per materiale. Export senza Draco.
- **PASS** in seconda cartella sui sei PNG e sugli otto GLB rigenerati, identici byte per byte. L’impronta del .blend identifica il file consegnato, senza requisito di determinismo della sessione Blender. Le prove Cycles CPU usano `bpy` 4.3.0 con OpenImageDenoise, AgX e 28 campioni sulle coppie e sull’insieme, 16 per il raccordo. La build locale Blender 4.3.2 non include il denoiser.
- **Limiti visivi.** La ripetizione del disegno a terra è evidente nella galleria. Alternare con pietra neutra in fase di composizione. Verificare in movimento sfarfallio delle fasce sottili, lettura dell’uscita, contatto e risposta alla luce del livello. Nessun confronto diretto con materiale riservato.

### Ricostruzione facoltativa

Solo su una copia di lavoro separata, i comandi riscrivono i derivati. [surfaces.py](surfaces.py) usa Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 e Pillow 13.0.0. [build.py](build.py) e [verify.py](verify.py) usano Blender 4.3.2. Per [render.py](render.py) usare Python 3.11 con `bpy==4.3.0` e NumPy 1.26.4 in ambiente separato. In alternativa con Blender senza denoiser aggiungere `-- --raw` al comando di render Blender. La cartella proof deve esistere.

```sh
python surfaces.py
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P verify.py -- --write
python3.11 render.py
```

Originali del team Simone per Eidolon. Geometria, mappe procedurali e luci costruite per questo lotto senza immagini, modelli o dati privati di terzi. [Diritti riservati ai titolari del progetto](../../COPYRIGHT.md).
