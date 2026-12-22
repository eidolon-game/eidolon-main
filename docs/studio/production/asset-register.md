# Registro degli asset di EIDOLON

La [direzione creativa](creative-direction.md) guida la produzione. I roster nominativi e i conteggi dei livelli seguono il [canone](../narrative/story.md). Usare gli ID dei registri di reparto quando già assegnati.

## Prima Discesa · percorso e revisioni

[Catalogo 3D A–M, fonti, SHA e controlli pendenti](prima-discesa-catalogo-3d.md) · [Regia #111](https://github.com/eidolon-game/eidolon-main/pull/111) · [PR #113](https://github.com/eidolon-game/eidolon-main/pull/113)

Quattro nuove consegne del team Simone dopo [#108](https://github.com/eidolon-game/eidolon-main/issues/108). I tre reperti obbligatori seguono la [priorità aggiornata](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7953904258). **4/4 esportati e riaperti in Blender, 4 in attesa di Qualità. Import UE 5.9.0 e partita NON ESEGUITI.** La brocca opzionale di G resta libera. Il catalogo separa le revisioni di Simba dai controlli Windows e dalle verifiche di Brendon in Unreal.

| Regia | ID di produzione e prove | Uso | Triangoli | Ticket |
|---|---|---|---:|---|
| F | [`env_asset_dorm_oil_lamp`](../../../ContentSource/FirstDescentDormLamp/README.md) | Individuare la cuccetta | 9.504 | [#152](https://github.com/eidolon-game/eidolon-main/issues/152#issuecomment-7954057651) |
| J | [`env_asset_veyr_drawing`](../../../ContentSource/FirstDescentVeyrDrawing/README.md) | Riconoscere la figura con la spada | 9.288 | [#155](https://github.com/eidolon-game/eidolon-main/issues/155#issuecomment-7954230718) |
| K | [`env_asset_veyr_folded_clothes`](../../../ContentSource/FirstDescentVeyrClothes/README.md) | Confrontare le maniche sulla sedia | 17.416 | [#157](https://github.com/eidolon-game/eidolon-main/issues/157#issuecomment-7954357851) |
| L | [`env_asset_veyr_birth_record`](../../../ContentSource/FirstDescentVeyrRecord/README.md) | Leggere la pagina dedicata alla voce sui tre anni | 16.494 | [#158](https://github.com/eidolon-game/eidolon-main/issues/158) |

[Camera simulata dei reperti J–L](../../../ContentSource/FirstDescentVeyrRecord/proof/insieme.png) · [Pose e distanze](../../../ContentSource/FirstDescentVeyrRecord/proof/pose.json) · [Confronto della luce in F](../../../ContentSource/FirstDescentDormLamp/README.md#prova-dalla-corsia)

## Prima Discesa · dopo il minuto

[Inventario riconciliato, fonti, priorità e riserve](abisso-lotto-01.md) · [Lotto 01, sorgenti e galleria](../../../ContentSource/FirstDescentStone/README.md) · [Coordinamento #91](https://github.com/eidolon-game/eidolon-main/issues/91) · [Consegna #108](https://github.com/eidolon-game/eidolon-main/issues/108)

In `abyss_001`, tra cancello e risalita, quattro varianti originali hanno sorgente Blender, export GLB, materiali, collisioni separate e verifica Blender. **Import UE 5.9.0 NON ESEGUITO. Approvati in gioco 0/4.** L’arco d’uscita è indipendente dalla grata del minuto. I vecchi studi e l’involucro della sala restano distinti dai singoli moduli. La tabella di partenza più sotto conserva il quadro storico.

| ID di reparto | Variante | Scena e uso | Triangoli | Prova |
|---|---|---|---:|---|
| `env_asset_door_frame` | `SM_A01_Arco` | ch_02_sc_002 · uscita | 13.732 | [Arco](../../../ContentSource/FirstDescentStone/proof/Arco_gioco.jpg) |
| `env_asset_wall_stone` | `SM_A01_Parete` | ch_02_sc_002 · appoggio | 13.164 | [Parete](../../../ContentSource/FirstDescentStone/proof/Parete_gioco.jpg) |
| `env_asset_catacomb_pier` | `SM_A01_Pilastro` | ch_02_sc_002 · perimetro | 8.552 | [Pilastro](../../../ContentSource/FirstDescentStone/proof/Pilastro_gioco.jpg) |
| `env_asset_floor_stone` | `SM_A01_Lastricato` | ch_02_sc_002 · inserto a filo | 5.064 | [Lastricato](../../../ContentSource/FirstDescentStone/proof/Lastricato_gioco.jpg) |

## Quantità approvate

| Categoria | Quantità e unità |
| --- | --- |
| Personaggi canonici | **22 identità già schedate**, compresi i sette dèi. Completare il roster con i cinque fondatori senza nome e gli altri ruoli canonici previsti in scena. |
| Mostri comuni | **225 voci distinte di bestiario.** |
| Giganti | **75 voci distinte di bestiario.** La campagna richiede comunque 100 vittorie per raggiungere la seconda cinta. |
| Titani | **25 voci distinte di bestiario.** |
| Boss | **20 incontri principali nei dungeon**, 10 nell’Abisso e 10 nella Scala dell’Eternità, più gli scontri narrativi fuori dai dungeon. |
| Classi | **6 classi dei compagni.** La progressione di Kael ha una definizione dedicata. |
| Armi | **60**, 10 per classe. |
| Armature | **30 set**, 10 fasce per ciascuna categoria leggera, media e pesante. |
| Reliquie | **7 equipaggiabili**, una per divinità. Il Cuore dell’Eternità è censito tra gli artefatti di trama. |
| Sigilli | **2 canonici**, Egida e Orizzonte. |

Le tre categorie di creature comprendono **325 voci di bestiario**. Ogni voce avrà un’identità, un habitat e un ruolo riconoscibile negli incontri. Rig, materiali e moduli possono servire più creature quando le differenze di forma e di comportamento restano leggibili. I **200 piani** (100 per dungeon) e gli **incontri boss** hanno conteggi propri.

## Lotto 1 — Prima Discesa · quadro storico di partenza

| Famiglia | Asset da produrre per il lotto | Stato di partenza |
| --- | --- | --- |
| Personaggi | Kael, Darius, Elara, Lyra, Noah, Riven, Aiden e Selene; addetto alla registrazione e kit reclute della Gilda. Espressioni, capelli, costumi, rig e animazioni associati. | Concept di Kael, Noah e recluta. Il turnaround deve riportare Kael a 19 anni e Noah a 3 anni, come da canone. |
| Mostri | Catacomb Crawler come candidato per il mostro del piano 1; modello, rig a sei arti, materiali, collisione e segnali di attacco e vulnerabilità. | Concept e prototipo GLB statico. Assegnazione al piano da verificare in gioco. |
| Equipaggiamento e oggetti | Spada da recluta, fodero, indumenti della Gilda, insegna di registrazione, attrezzatura domestica e da fabbro. | Spada in GLB statico. Impugnatura, socket e animazioni da verificare. |
| Valdris | Casa e fucina Veyr, strada e piazza, Gilda con banco di registrazione e dormitorio, ingresso dell’Abisso, prima cinta visibile. Kit modulare per pareti, porte, tetti, scale e arredo. | Tavola della città e specifica del percorso. |
| Abisso | Catacombe del piano 1 con kit pietra, pilastri, passaggi, cancello e meccanismo, arena, punto dell’anomalia, percorso di risalita. | [Pianta e misure](../world/dungeons/abyss-001-production.md). Modellazione e importazione pendenti. |
| Varianti narrative | Due stati della casa Veyr, con disposizione e oggetti corretti prima e dopo la comparsa di Noah. Indizi, oggetti interattivi e segnali audio che rispettano la sequenza canonica. | Transizioni di missione verificate in un test C++ standalone. |
| Animazione e regia | Movimento di Kael, raccolta e impugnatura, attacco, difesa, schivata, ferita e sconfitta; Crawler in riposo, locomozione, attacco, vulnerabilità e morte; registrazione, notte nel dormitorio e rivelazione di Noah. | Prototipi di movimento. Scene, continuità, sottotitoli e ripristino della camera da produrre. |
| Audio e VFX | Temi originali di Valdris, famiglia, Abisso e scontro; loop, passi, porta, ferri, spada, Crawler, cue dell’anomalia, luce e polvere delle catacombe. | Loop procedurale dell’Abisso riprodotto. Temi musicali e mix da produrre. |
| Interfaccia | HUD e prompt, dialoghi e sottotitoli, inventario di base, schermate pausa e salvataggio, icone, glifi tastiera/controller e layout IT/EN. | HUD sperimentale. Presentazione bilingue e leggibilità da verificare. |

[Prototipi 3D e audio disponibili](https://github.com/eidolon-game/eidolon-tools/tree/studio/cloud-foundation/previews/first-descent)

## Campagna completa

| Famiglia | Copertura da produrre |
| --- | --- |
| Personaggi e civili | Kael, famiglia Veyr, tutti e sei i compagni (Riven, Aiden, Selene, Nyra, Theron, Iris), Aldren Vael, Lucien Ashford, Edran e gli altri ruoli canonici, compresi gli abitanti di Vareth e i fondatori che compaiono in scena. Kit modulari per Gilda, civili, guardie, artigiani e avventurieri, con costumi per città e ruolo. |
| Mostri e boss | Famiglie delle Catacombe e degli altri biomi dell’Abisso, creature degli abissi oceanici, creature celesti e frammenti divini della Scala, guardiani e boss del canone. Tenere distinti il mostro del piano 90 («Ricorda») e il Custode del piano 100. Il quadrupede fungino e il rettile scavatore sono candidati delle tavole. Collocazione e comportamento restano da definire. |
| Giganti | Gigante di calcare e campanile come primo concept. Produrre famiglie biomeccaniche distinguibili, punti deboli, stati feriti e caduta, riferimenti di scala e interazione con il terreno. Distribuire gli incontri della prova dei 100 Giganti sulle 75 voci approvate. |
| Titani | Titano di basalto e tempesta come primo concept. Produrre le varianti ambientali necessarie ai capitoli e ai biomi, compresi gli esemplari d’alta quota e quelli in formazione nella Scala. Servono silhouette compatibili con la scala canonica, VFX a distanza, fasi di scontro e transizione alla comparsa dei Giganti. |
| Divinità | Sette design individuali e relativi simboli: Aurelion, Veyra, Morveth, Chronar, Ignivar, Elyria e Nhalor. Prevedere rig, costumi, manifestazioni, animazioni narrative e materiali. Per Aurelion produrre anche le forme e i segnali dello scontro conclusivo. |
| Armi ed equipaggiamento | Spade, scudi, lance, pugnali, catalizzatori arcani e cerimoniali secondo le classi del canone. Progressione per materiali e provenienza. Lancia uncinata e reliquia a falce come candidati originali. Armature, vesti, accessori, icone, mesh impugnata e a terra. Registro di scena separato per Sigillo dell’Egida, Sigillo dell’Orizzonte, diario di Edran, chiavi della Scala e Cuore dell’Eternità. |
| Città e regioni | Sette kit architettonici e relativi punti notevoli: Valdris agricola, fucine di Ignareth, scogliera fortificata di Thalassar, fortificazioni innevate di Nordheim, sorgente e fortezza di Solkar, archivio forestale di Elyndor, Consiglio e archivi di Aureth. Cinte, porte, strade, territori dei Giganti e dei Titani, vegetazione, edifici interni, segnaletica, prop civili e militari. |
| Realtà e luoghi narrativi | Vareth cancellata, l’Oblio, Empyrea e varianti narrative di Valdris e della casa Veyr. Kit condivisi con sostituzioni di geometria, arredi, illuminazione, personaggi e tracce visive secondo le Discrepanze. |
| Dungeon | Abisso, 100 layout giocabili nei 10 biomi canonici, da Catacombe a Cuore dell’Abisso. Scala dell’Eternità, 100 layout giocabili basati sulle prove di tempo, memoria, vita, morte, materia, volontà e destino. Ogni piano ha un layout, uno scopo e degli incontri verificabili. Kit modulari, materiali e prop si riutilizzano tra piani. |
| Regia e animazione | Copertura delle scene necessarie ai 26 capitoli e ai quattro finali. Locomozione, combattimento e azioni per le classi, interazioni ambientali, mimica, sincronizzazione labiale, scene di gruppo, camera e transizioni. |
| Musica, voci, suoni e VFX | Temi originali per personaggi, città, dungeon, boss, divinità, Discrepanze e finali; versioni adattive per esplorazione e combattimento. Suoni di ambiente, creature, combattimento, magie, UI e interazioni. Testi e sottotitoli IT/EN; lingue e copertura del doppiaggio da dimensionare. VFX per abilità, meteo, pericoli, memoria, Oblio e fasi dei boss. |
| UI e accessibilità | Menu, HUD, inventario, mappa, diario, missioni, bestiario, ranghi, registri di memoria, glifi, tutorial e titoli finali. Layout IT/EN, navigazione con tastiera e controller, leggibilità e opzioni di accessibilità. |

## Dalla tavola al gioco

1. **Concept.** Silhouette, scala e riferimenti, turnaround e varianti per gli asset che richiedono modellazione.
2. **Produzione.** ID, proprietario, sorgente e provenienza, modello o file audio, materiali, rig e animazioni dove pertinenti. Per asset 3D definire unità e pivot, collisioni, LOD e budget in base al ruolo.
3. **Integrazione.** Importare in UE 5.9.0, verificare nella scena e nel comportamento previsto, controllare leggibilità, prestazioni e resa IT/EN dove applicabili. Registrare evidenza e stato di approvazione.

Prima priorità: turnaround di Kael e Noah, disegni ortografici del Crawler e della spada, kit modulare Casa–Gilda–Catacombe. Poi asset e scene necessari al percorso, con revisioni in 2D prima di produrre nuovi modelli.
