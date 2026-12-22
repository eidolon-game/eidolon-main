# Prima Discesa · dal cancello alla risalita

[Registro](asset-register.md) · [Galleria e sorgenti](../../../ContentSource/FirstDescentStone/README.md) · [Riserva #108](https://github.com/eidolon-game/eidolon-main/issues/108#issuecomment-7930914787) · [Coordinamento #91](https://github.com/eidolon-game/eidolon-main/issues/91)

**Decisione di produzione.** Quattro moduli per la camera dell’anomalia e la lettura dell’uscita. Quattro GLB visivi controllati, quattro export di collisione a parte, nessun import o giudizio in gioco sul lotto. La scena successiva resta in attesa dell’accettazione del minuto. Lavoro fuori motore su `codex/assets-abisso-lotto-01` da [main adb3f4b](https://github.com/eidolon-game/eidolon-main/tree/adb3f4ba07edd885ff24a4c2e19faa42d2294117). Riferimento tecnico **UE 5.9.0**. I [kit storici](staging-manifest.json) descrivono sorgenti di altre revisioni.

## Confine narrativo e spaziale

Nel [profilo minuto di #103](https://github.com/eidolon-game/eidolon-main/blob/6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3/docs/game/first-descent-minute.md) l’evento `exit` segue il cancello a X 2000 e richiede X ≥ 2055 cm. La prova isolata finisce lì, senza dare credito alla campagna. Il [percorso ordinario](../world/dungeons/abyss-001-production.md) ha due Striscianti in sequenza. Dopo `tutorial_monster_defeated` si passa a `first_anomaly`, poi a `surface_return`. Le coordinate seguenti sono locali, in cm sul piano Z 0. I marker di anomalia e uscita del [generatore](../../../scripts/create_first_descent_floor.py) sono a Z 100.

| Punto | Azione e bisogno visivo | Confine |
|---|---|---|
| X 2000, Y 500 | Cancello mobile, luce 150 × 240 | Già coperto dal minuto. Lasciare intatti anta, chiusura, collisione e progressione |
| X 2500, Y 500 | Appoggio, suono attenuato e geometria disallineata. La pietra deve avere giunti leggibili e una zona libera per la mano | Voce indistinta, alternativa a camera ferma. Il lotto fornisce la pietra nello stato normale |
| X 2800, Y 500 | Proposta per la cornice statica fra camera e corridoio. La silhouette inquadra la via al recupero del controllo | Cellule x 14–15 larghe 200. Evitare restringimenti, simboli di missione o una seconda porta |
| X 3100, Y 500 | `surface_exit` abilita la transizione verificata verso `valdris_abyss` | Niente scala fisica inventata. Seguono Gilda, dormitorio e solo dopo la rivelazione di Noah alla casa Veyr |

Fonti incrociate · [capitolo 2](../narrative/screenplay/act-01/chapter-02.md), [ordine e precondizioni](../narrative/screenplay/first-descent-contract.json), [inquadrature](../art/animation/first_descent_shots.json), [contratto del piano](../../../Source/Eidolon/Dungeons/Data/abyss_001_contract.json), [griglia effettiva](../../../Source/Eidolon/Dungeons/Data/abyss_001_authored.json). Valgono Eidolon, Valdris e Noah. Il progetto La Gola rimane separato.

**Attenzione per la posa.** Il bordo laterale Y 200 o 800 è a 300 cm dal centro della camera. Anche un centro capsula a 42 cm da quel bordo resta a 258 cm dal marker. Il [GameMode](../../../Source/Eidolon/EidolonAbyssFloorGameMode.cpp) usa 180 cm e la [verifica di interazione](../../../Source/Eidolon/Quest/EidolonFirstDescentInteraction.cpp) controlla distanza 3D e visibilità. La [PR #111](https://github.com/eidolon-game/eidolon-main/pull/111) propone di avanzare la parete. Con pivot (2490,232,0), fronte verso +Y, la zona piana è a Y 250, l’ingombro di collisione arriva a Y 257. Dalla posa ipotetica (2500,330,96) restano 31 cm fra capsula e box, 80 cm orizzontali fra centro e pietra e circa 170,05 cm dal marker. [49/49 campioni e tre inquadrature](../../../ContentSource/FirstDescentStone/README.md#raccordo-con-la-regia) supportano la verifica statica. L’animazione del braccio, la linea di vista e la seconda interazione dopo il recupero richiedono prova separata. Nessuna modifica a marker, mappa o raggio.

## Inventario operativo

Tutte le righe riguardano il piano `abyss_001`, scena `ch_02_sc_002`, storyboard `ch_02_sb_002`, salvo i raccordi indicati. Gli ultimi tre numeri degli shot sono i suffissi di `ch_02_sc_002_shot_`. Gli ID del contratto identificano famiglie. La variante o il nome del file distingue le revisioni. Un ID tecnico privo di voce di catalogo identifica solo il file, il marker o lo shot esistente.

- **Autori e diritti.** E indica il team Eidolon, opera originale con [diritti riservati](../../../COPYRIGHT.md). S indica una nuova realizzazione originale del team Simone con lo stesso regime. K include i dati anatomici MakeHuman CC0 e il lavoro originale del pilota secondo [licenze](../../../Studio/Tools/pilot/LICENZE.md). Per le sole specifiche E copre il testo. Qualsiasi registrazione, interpretazione o materiale futuro richiede provenienza propria.
- **Responsabile.** Simone segue le sorgenti e l’eventuale integrazione. Brendon segue import, mappe e riscontro in UE per tutte le righe pertinenti. La colonna indica il referente della sorgente o della prova ancora da produrre.
- **Stato.** Prev. = previsto nel tratto o dipendenza al confine. Esp. = export reale. B = verificato in Blender. UE = importato. Gioco = approvato in gioco. Sì vale per la variante indicata. Stor. rinvia alla sola prova storica, PR a un candidato fuori da main, ? a prova assente, — a fase non applicabile. NE = **NON ESEGUITO** nel lotto. No in Gioco indica assenza di approvazione attestata. Il registro conta soltanto i quattro visivi nuovi.

### Moduli nuovi, in ordine di priorità

| ID · variante | Shot e funzione | Autore · responsabile | Dipendenze e prova | Prev. | Esp. | B | UE | Gioco |
|---|---|---|---|---|---|---|---|---|
| `env_asset_door_frame` · [Arco](../../../ContentSource/FirstDescentStone/SM_A01_Arco.glb) | P0 · 003, uscita | S · Simone | Campione di scala e finitura. Luce 200 × 240, 5 volumi · [dettaglio](../../../ContentSource/FirstDescentStone/proof/Arco_vicino.jpg) | Sì | Sì | Sì | NE | No |
| `env_asset_wall_stone` · [Parete](../../../ContentSource/FirstDescentStone/SM_A01_Parete.glb) | P0 · 001–002, appoggio | S · Simone | Profilo dell’arco, corsi da 4 m e raccordo posa · [dettaglio](../../../ContentSource/FirstDescentStone/proof/Parete_vicino.jpg) | Sì | Sì | Sì | NE | No |
| `env_asset_catacomb_pier` · [Pilastro](../../../ContentSource/FirstDescentStone/SM_A01_Pilastro.glb) | P1 · 002–003, ritmo laterale | S · Simone | Facoltativo, fuori corsia e navmesh da provare · [dettaglio](../../../ContentSource/FirstDescentStone/proof/Pilastro_vicino.jpg) | Sì | Sì | Sì | NE | No |
| `env_asset_floor_stone` · [Lastricato](../../../ContentSource/FirstDescentStone/SM_A01_Lastricato.glb) | P1 · 001–003, inserto | S · Simone | Cella da 2 m, Z 0. Usare con parsimonia per evitare falsi segnali d’interazione · [dettaglio](../../../ContentSource/FirstDescentStone/proof/Lastricato_vicino.jpg) | Sì | Sì | Sì | NE | No |

[Manifest, misure e SHA-256](../../../ContentSource/FirstDescentStone/manifest.json) · [tutti i file e le impronte](../../../ContentSource/FirstDescentStone/SHA256SUMS). Il lotto non richiede i binari preesistenti. Usa le due famiglie PBR interne Stone e Metal. La luce dell’arco è una variante per il corridoio d’uscita. Il vecchio telaio da 150 × 25 × 240 esterni lasciava 120 × 220 nello studio [R9](handoff/review-visual.md). Le dimensioni del cancello operativo rimangono invariate.

### Dipendenze e raccordi già censiti

[FD](../../../ContentSource/FirstDescent/manifest.json) raccoglie otto GLB e due WAV. [Verifica ripetibile](../../../ContentSource/FirstDescentStone/verify.py) con `--baseline` controlla impronte, pianta, rig e reimporta sei mesh statiche per confrontare triangoli e presenza UV. I numeri sotto si riferiscono a questi byte, senza inferire lo stato dei pacchetti locali.

| ID e nome | Scena o punto | Autore · responsabile | Fonte, dipendenza e prova | Prev. | Esp. | B | UE | Gioco |
|---|---|---|---|---|---|---|---|---|
| `abyss_001_shell` · Catacombe | 001–003 | E · Simone | FD `SM_Descent_Catacombs`, 89.340 tri, layout 6ed1c194. Involucro unico con pavimento e pilastri, collisione generata a parte | Sì | Sì | Sì | ? | No |
| `abyss_001_grate` · grata | confine d’ingresso | E · Simone | FD `SM_Descent_Grate`, 2.460 tri. Dipende da `abyss_001_combat_gate` e stato quest | Sì | Sì | Sì | ? | No |
| `char.kael` · Kael R02 | 001–003 | K · Simone | [#88](https://github.com/eidolon-game/eidolon-main/issues/88), source 4b893e2, Idle/Walk. Servono posa alla parete e presa | Sì | Sì | [Stor.](../../migration/prove.md) | ? | No |
| `char.kael` · variante Fit | 001–003, alternativa tecnica | K · Simone | [Import e ricarica isolati](../../migration/prove.md#importazione-e-ricaricamento-dei-personaggi-in-unreal) su c9c0f41, otto clip. Materiali e collegamento al pawn da verificare in #94. File privati esclusi | Sì | Stor. | Stor. | Stor. | No |
| `valdris_recruit_sword` · spada | 001–003 | E · Simone | [Prova di studio](handoff/00-prova-movimento.md), export c1267649, [ricetta](../../../Studio/Tools/equipment/stage_recruit_sword.py). Socket, dita e contatto da provare | Sì | Stor. | Stor. | ? | No |
| `abyss_catacomb_crawler` · statico | combattimento precedente | E · Simone | FD `SM_Descent_Crawler`, 30.032 tri, dipende dal master 9b670d65 | Sì | Sì | Sì | ? | No |
| `abyss_catacomb_crawler` · Strike | combattimento precedente | E · Simone | [Rig](../../../ContentSource/FirstDescentRig/rig.json), 22 ossa, [prova](handoff/00-prova-movimento.md). Una clip, SHA 2e2797da | Sì | Sì | Stor. | ? | No |
| `abyss_catacomb_crawler` · Motion | minuto isolato | E · Simone S2 | [#104](https://github.com/eidolon-game/eidolon-main/pull/104) da77948, cinque clip su Strike, [riscontro](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7930466430). Attende scheletro UE | Sì | PR | PR | NE | No |
| `valdris_abyss` · accesso | surface_return | E · Simone | FD `SM_Descent_Descent`, 6.240 tri. Transizione da `surface_exit` dopo anomalia | Sì | Sì | Sì | ? | No |
| `env_valdris` · corte | surface_return | E · Simone | FD `SM_Descent_Court`, 60.960 tri. Raccordo esterno verso la Gilda | Sì | Sì | Sì | ? | No |
| `env_guild` · Gilda | ch_02_sc_005 | E · Simone | FD `SM_Descent_Hall`, 21.240 tri. Richiede rientro e rapporto | Sì | Sì | Sì | ? | No |

### Regia, effetti e suono

[Shot e cue](../art/animation/first_descent_shots.json) conservano `asset_ref: null`. [M2](../../../Studio/Tools/audio/m2/evidence.json) documenta WAV generati e impronte fuori Git. [S3](https://github.com/eidolon-game/eidolon-main/blob/643abaf041ee120336fbdf90a75607d6006f8965/ContentSource/FirstDescentAudio/manifest.json) è il candidato di #105 per il minuto. Non attribuire il suo evento di uscita alla risalita della campagna.

| ID e nome | Punto | Autore · responsabile | Fonte, dipendenza e prova | Prev. | Esp. | B | UE | Gioco |
|---|---|---|---|---|---|---|---|---|
| `ch_02_sc_002_shot_001` · appoggio | 001 | E · Simone | Specifica 0–119 a 30 fps. Mancano clip, contatto e passaggio locomozione | Sì | No | ? | NE | No |
| `ch_02_sc_002_shot_002` · anomalia | 002 | E · Simone | Specifica 120–209. Disallineamento temporaneo e alternativa stabile. Mancano effetto e prova senza lampeggi | Sì | No | — | NE | No |
| `ch_02_sc_002_shot_003` · recupero | 003 | E · Simone | Specifica 210–329. Restituire camera e controllo, verificare uscita unica dopo il commit | Sì | No | ? | NE | No |
| `sfx_amb_abyss_floor_01` · ambiente | 001–003 | E · Simone | FD 12 s stereo 48 kHz, 51d8eb83. Verificare loop e attenuazione | Sì | Sì | — | ? | No |
| `music_abyss_catacombs` · tema | 001–003 | E · Simone | M2 12 s, 6ff1e9b2, manca mix di scena | Sì | Stor. | — | ? | No |
| `sfx_discrepancy_pulse` · impulso | 002 | E · Simone | M2 1,2 s, 3f506c10, sincronismo aperto | Sì | Stor. | — | ? | No |
| `sfx_dialogue_voice` · voce indistinta | 002 | E specifica · Simone | [ID generico](../art/audio/event-id-map.json). Manca take dedicata con diritti verificati. Non pubblicare. Prevedere sottotitolo IT/EN | Sì | No | — | NE | No |
| `sfx_footstep_stone` · passi | raccordo 003 | E · Simone S3 | S3 f56ba45e, candidato su pietra. Verificare appoggi, nessun collegamento implicito | Sì | PR | — | NE | No |
| `sfx_gate_open` · apertura | minuto | E · Simone S3 | S3 9f8179da, dipende dalla grata | Sì | PR | — | NE | No |
| `sfx_room_exit` · uscita sala | minuto | E · Simone S3 | S3 33d30639, dipende dall’evento isolato | Sì | PR | — | NE | No |

## Riconciliazione e riserve

- [Personaggi](../art/characters/catalog.json) contiene 27 ID unici, 22 nomi e cinque posti dei fondatori. Tutti i campi mesh sono nulli. La [mappa di identità](../art/characters/identity-map.json) propone alias. Il pilota dimostra che un file può esistere fuori da quel catalogo. Noah, tre anni, entra al rientro a casa. Riven ha un marker sul piano per una fase successiva.
- [Bestiario](../art/creatures/bestiary.json) contiene 46 ID distinti di categorie diverse. Il solo abbinamento Abisso piano 1 è lo Strisciante, con alias `abyss.catacomb.crawler`. Le [altre sette proposte](../art/creatures/first-descent-bestiary.md) iniziano dal piano 2. Due spawn, tre varianti tecniche e un master non aumentano le specie né il target di 325.
- [Ambienti](../art/environment/location-catalog.json) contiene 21 luoghi e la [migrazione](../art/environment/id-migration.json) 28 alias incluse varianti. `env.abyss` corrisponde a `env_abyss`. Il [kit](../../../Content/Eidolon/Environment/FirstDescent/kit-manifest.json) contiene 11 specifiche, tutte con pivot alla base. Gli [studi](../../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json) posano le lastre a −18 cm e provano quattro pilastri in `env_study_abyss_trial`. Il digest c72f7590 rinvia al [manifesto dei cutaway](../../../Studio/Tools/environment_art/cycle02-evidence.md). Gli [11 prototipi Cycle 02](../art/environment/cycle02-visual-review.md) hanno [export storici esterni](handoff/12.md). Le prove R8 sulle tangenti del pilastro riguardano una variante diversa. Non si sommano modelli pronti a partire da schede, cutaway, collisioni o patch.
- Prima della riserva sono stati confrontati i percorsi delle 73 PR aperte (773 voci di file). Nessuna scrittura concorrente sui due documenti o in `ContentSource/FirstDescentStone/`. #100–102 e #106 riservano gameplay, movimento, audio e verifiche portabili (PR #103, #104, #105 e #107). #92–95 e #96–99 coprono Windows, camera, sala, import e ripresa. Le vecchie prenotazioni di reparto appartengono alla cronologia. Nessun recupero di file privati. Il [protocollo](../../coordinamento/guida.md) richiede riscontro separato di Brendon prima di aggiornare gli stati UE.
- Dopo la riserva, [regia #109](https://github.com/eidolon-game/eidolon-main/issues/109) e [PR #111](https://github.com/eidolon-game/eidolon-main/pull/111) hanno confermato i due P0. I tre render aggiuntivi sono [riservati in #108](https://github.com/eidolon-game/eidolon-main/issues/108#issuecomment-7931328525). La revisione #110 del MortarLeech è distinta e non aggiunge una creatura al piano 1.
