# Eidolon · Prima Discesa | Dal varco alla casa dei Veyr

**01:00–06:00 · 300 secondi stimati di campagna · capitolo 2, `mq_02`**

[Regia #109](https://github.com/eidolon-game/eidolon-main/issues/109) · [Minuto #91](https://github.com/eidolon-game/eidolon-main/issues/91) · [Mappa](#mappa) · [Storyboard](#storyboard) · [Checkpoint](#checkpoint) · [Asset](#asset) · [Collaudo Unreal](#collaudo-unreal)

Kael sa come tornare a casa. Per tre secondi le pietre non combaciano più. Alla Gilda riesce a raccontare solo il mal di testa. Al mattino la porta e la panca sono quelle che ricorda. In casa tutti ricordano i primi tre anni di Noah. Kael ricorda una famiglia di quattro persone.

Bozza di regia su [main a `adb3f4b`](https://github.com/eidolon-game/eidolon-main/commit/adb3f4ba07edd885ff24a4c2e19faa42d2294117). L’implementazione segue l’accettazione del minuto. Fanno fede la [storia di Eidolon, capitolo 2](../studio/narrative/story.md#capitolo-2--la-prima-discesa) e l’[accordo sul canone](../migration/mappa.md#canone-narrativo-e-stato-tecnico). Per la messa in scena uso il [copione con storyboard](../studio/narrative/screenplay/act-01/chapter-02.md), il [contratto delle scene](../studio/narrative/screenplay/first-descent-contract.json) e le [inquadrature a 30 fps](../studio/art/animation/first_descent_shots.json). Gli inserti del ciclo 02 sono proposte in revisione. Seguire l’ordine del contratto, con il rapporto 005 prima della notte 003/006.

## Raccordo con il minuto

**Fine della prova isolata.** Nel candidato della [PR #103](https://github.com/eidolon-game/eidolon-main/pull/103), Development con `-EidolonQA=Minuto` e profilo nuovo, la [procedura S1](https://github.com/eidolon-game/eidolon-main/blob/6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3/docs/game/first-descent-minute.md) prevede 15 s di confronto da (1100,500), poi interazione a punto libero e **un solo** Strisciante a (1500,500). La sconfitta dello stesso attore apre la grata. [ObservePassage](https://github.com/eidolon-game/eidolon-main/blob/6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3/Source/Eidolon/Quest/EidolonMinuteRules.h) richiede che il centro della capsula parta da X < 2000, attraversi il piano X = 2000 e raggiunga **X ≥ 2055 cm** in un passaggio continuo entro 33 cm da Y = 500. Solo allora `EIDOLON_MINUTE event=exit`, una volta. I 60 s riguardano il filmato di prova. Qui finiscono le misure di S1. Nessuna anomalia, missione accreditata, scrittura o risalita. R/Y ricomincia la sala.

**Inizio dei cinque minuti.** Riprendere la stessa vista verso +X nella campagna partita da Valdris, in `AbyssFloor001`. 01:00 indica il taglio, a prescindere dalla durata effettiva del combattimento. Prima del cronometro servono `guild_register`, `abyss_floor_1`, i **due** Striscianti consecutivi di `abyss_001_tutorial` e la scrittura riuscita di `tutorial_monster_defeated` (cursore 2 → 3). La grata è aperta. Al primo attraversamento completo usare X ≥ 2055 come riferimento video, senza cercare l’evento QA in campagna. Nessun trasferimento di slot o nemico, nessuna seconda battaglia dopo la grata.

**Dopo il playtest di Brendon** confrontare SHA, ultimo fotogramma, evento, XY, direzione, visibilità dell’arco e coda audio con [#92](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7930106357). Se cambia il taglio, riallineare il punto zero della mappa, la prima inquadratura di A e la misura del tempo. Se la prova include già parte di B, togliere la sovrapposizione nella ripresa e verificare separatamente il cursore reale. Conservare una sola anomalia in campagna. Ricalibrare le stime sul filmato senza ripetere azioni.

## Mappa

Pianta schematica in cm, XY locali per mappa. Le lettere rimandano allo storyboard. Le parentesi quadre indicano punti documentati, le parentesi tonde una messa in scena proposta. Le deviazioni segnate con ↔ sono facoltative. Si può anche esplorare il lato +Y della stanza e tornare al centro.

```text
AbyssFloor001 · prima del cronometro
    [ingresso 100,500]
        ↓
    [checkpoint 500,500]
        ↓
    [incontro 1500,500 → 1700,700] ↔ [alcova 1300,1300]
        ↓
    [grata 2000,500 aperta]
        ↓
01:00 · A [ingresso del tratto 2055,500] · avanzare verso +X

                       (lato +Y, rientro 2500,700)
                                  ↕
    A ───────────────→ B [anomalia 2500,500] ──→ (arco X 2800)
                                  ↕                   ↓
                        (appoggio lato −Y)     C [uscita 3100,500]
                                                      ↓
ValdrisPrologue · arrivo dopo cambio di mappa
    D [imbocco 1330,−500] → piazza ↔ (sguardo alla panca vuota)
                              ↓
    E [banco −150,390] ←──────┘
    ↓
    F [dormitorio 450,390] → G (cuccetta e riposo) ↔ (brocca)
                                  ↓ mattino
    H [porta −1120,−350] ←────────┘
    ↓
    I (incontro con Noah) → (casa, camera libera)
                                  ├── J disegni accanto a Lyra
                                  ├── K abiti accanto a Elara
                                  └── L registro accanto a Darius
                                  ↓ tutti e tre, ordine libero
06:00 · M (risposta e conferma) → [capitolo 3, uscita dal tratto]
```

Il [piano](../studio/world/dungeons/abyss-001-production.md) e la [griglia usata dal generatore](../../Content/Eidolon/Data/Dungeons/abyss_001_authored.json) danno una camera di 6 × 6 m fra X 2200 e 2800, con due passaggi sull’asse Y 500. `secret_alcove` è **prima** della grata, senza chiave né premio richiesto. I 360 s nel [contratto di piano](../../Source/Eidolon/Dungeons/Data/abyss_001_contract.json) riguardano tutto il piano. Dal taglio all’uscita restano appena 10,45 m in asse. Il tempo di gioco viene soprattutto dagli scambi e dalla ricerca in casa.

**Rientro in città.** `valdris_abyss` è la destinazione logica. La [ricetta di Valdris](../../scripts/create_valdris_prologue.py) colloca `abyss_entrance` a (1330,−500) e l’unico `PlayerStart` a (−1300,−280), già a circa 193 cm dalla porta Veyr. D propone l’arrivo libero davanti all’imbocco, rivolto verso il banco, fuori dal volume d’interazione. Verificare lo spawn effettivo. La ricetta fissa i punti esterni. Restano da allestire gli interni e da verificare la posizione di rientro.

## Storyboard

Prima partita a ritmo di lettura naturale. Il giocatore tiene la camera salvo le brevi inquadrature indicate. **Interagisci** = E / X / Quadrato. **Riprendi** = R / Y. Ogni conferma richiede una nuova pressione. I tempi includono osservazione e dialoghi, escludono caricamenti, pause, ripetizioni e deviazioni facoltative. Nessuna attesa obbligatoria. C3–C7 indicano il valore salvato di `FirstDescentCursor`. Se si muore o si interrompe la partita, vale il recupero dell’ultima colonna. Dopo la grata non sono previsti altri pericoli letali.

### A–C · Il rumore dei passi si spegne · 40 s

`ch_02_sc_002` · `ch_02_sb_002` · [attori e luci del piano](../../scripts/create_first_descent_floor.py)

| Passo e tempo | Punto, obiettivo e azione | Segnale e riuscita | Se si perde o si interrompe |
|---|---|---|---|
| A · 01:00–01:10 · 10 s | Dal varco seguire le fughe delle pietre verso `first_anomaly` (2500,500). Guardare la parete e interagire una volta. | Il rumore dei passi si smorza. La luce fredda taglia i giunti. In portata compare l’invito a esaminare, poi `bAnomalyObserved` diventa vero. | Dalla nicchia riportare l’arco al centro. Dall’uscita anticipata tornare verso la luce radente. A C3 si riparte con grata aperta. |
| B · 01:10–01:28 · 18 s | Restare presso l’ancora, osservare il dolore di Kael e confermare con la seconda interazione dopo il recupero. | 4 s per l’appoggio, 3 s di disallineamento e voce indistinta, 4 s per recuperare, circa 7 s per leggere e rispondere. L’uscita diventa la meta solo con `first_anomaly` salvata, C4. | Se fuori portata, riavvicinarsi. A scrittura fallita ripetere la conferma. Dopo ricarica da C3 ripetere l’osservazione, da C4 proseguire senza effetto. |
| C · 01:28–01:40 · 12 s | Riprendere il controllo, attraversare il profilo dell’arco e interagire a `surface_exit` (3100,500). | Tornano passo e riverbero. L’arco inquadra l’imbocco. Parte la richiesta di viaggio. Solo l’arrivo convalidato in `ValdrisPrologue` registra `surface_return`, C5. | Rientrare sull’asse Y 500. Se il viaggio fallisce ritentare a C4. Se la scrittura fallisce all’arrivo usare l’imbocco con richiesta ancora attiva. |

**Appoggio da provare.** Il centro della stanza dista 3 m dal muro. Portare Kael con un breve passo visibile verso (2500,330), suolo libero, mano sul paramento verso −Y. A Z 96 il centro resta a circa 170 cm dal bersaglio a Z 100. Provare la superficie della parete a Y 250 e verificare la portata del braccio. Niente traslazione istantanea o collisioni aggiunte lungo l’asse. Conservare l’arco in campo. Far slittare per un istante solo il disegno dei giunti. Camera ferma e sottotitolo «[Voce indistinta]» anche senza audio, niente lampi o parole decifrabili. Riprendere le battute 001–002 di Kael e restituire la visuale verso +X. L’anomalia è un’osservazione, senza ricompensa o spiegazione.

### D–G · Il rapporto e la prima notte · 105 s

`ch_02_sc_005` / `ch_02_sb_001` → `ch_02_sc_003` e `ch_02_sc_006` / `ch_02_sb_003`. Il percorso passa dallo stesso banco visto all’iscrizione. Al funzionario Kael riferisce il dolore e tace la voce che ha sentito.

| Passo e tempo | Punto, obiettivo e azione | Segnale e riuscita | Se si perde o si interrompe |
|---|---|---|---|
| D · 01:40–02:00 · 20 s | A C5 ritrovare la Gilda dalla piazza. Superare il portico fino a `guild_registration` (−150,390), ora banco del rapporto. | Le campate alte e la voce del funzionario attirano lo sguardo. In portata appare l’azione di rapporto. | Alla casa la panca è vuota. Girarsi verso le finestre alte e seguire l’indicazione al banco. Ripresa C5. |
| E · 02:00–02:30 · 30 s | Interagire con il funzionario, riferire il mal di testa e chiedere di casa. Avanzare le cinque battute di `sc_005`. | Il funzionario indica il corridoio. All’ultima battuta l’obiettivo passa al dormitorio. Nessuna nuova registrazione, premio o avanzamento del cursore. | Se si lascia il banco prima dell’ultima battuta, riagganciare il dialogo. A ricarica C5 tornare al banco. |
| F · 02:30–02:55 · 25 s | Raggiungere `guild_dormitory` (450,390). Ascoltare il sorvegliante, posare l’equipaggiamento e individuare la cuccetta assegnata. | La pioggia copre i rumori della piazza. La luce bassa della lampada distingue il letto dal banco. Compare l’invito a esaminarlo. | Se si torna in piazza seguire il gesto del funzionario e il corridoio. A C5 riprendere da E. |
| G · 02:55–03:25 · 30 s | Esaminare il letto, ascoltare la recluta che nota gli stivali, rispondere. Si può guardare la brocca. Confermare il riposo alla cuccetta. | Le cinque battute di `sc_006` finiscono su Lyra. Dissolvenza e luce del mattino solo a `dormitory_night` salvata, C6. | Annullare restituisce il controllo di notte. Se la scrittura fallisce riprovare al letto. Ricaricando da C5 ripartire dal rapporto, da C6 uscire verso casa. |

### H–M · Una casa che tutti riconoscono · 155 s

`ch_02_sc_004` / `ch_02_sb_004` → `ch_02_sc_007` / `ch_02_sb_005`. Le posizioni interne sono proposte relative. I tre oggetti non hanno coordinate o tag di interazione nel generatore. J–L sono l’ordine della ripresa di riferimento. Si possono esaminare in qualsiasi ordine nella stessa stanza.

| Passo e tempo | Punto, obiettivo e azione | Segnale e riuscita | Se si perde o si interrompe |
|---|---|---|---|
| H · 03:25–03:45 · 20 s | Attraversare la piazza verso `veyr_reveal_door` (−1120,−350). Riconoscere la facciata, avvicinarsi e interagire. | Riprendere porta, cerniere e panca dal lato del commiato. Solo a C6 il battente si apre sulla casa pronta. | Dal vecchio punto dei saluti seguire la maniglia, senza ripetere il commiato. Se la casa non è pronta restare a C6 e riprovare. |
| I · 03:45–04:30 · 45 s | Incontro con Noah, 3 anni. Seguire la corsa, l’abbraccio, lo sguardo di Kael verso Elara, le risposte di Lyra e Darius. Avanzare fino alla battuta 009 di `sc_004`. | Camera all’altezza del bambino, attacchi esclusi. «Fratellone!» e tema solo quando è visibile. 18 s di apertura, 22 s di reazioni, circa 5 s di lettura. Kael si inginocchia, poi la camera torna libera. | Se la scena è interrotta riprendere l’ultimo passaggio confermato a C6. A dialogo concluso tornare direttamente alle prove mancanti. |
| J · 04:30–04:52 · 22 s | Sul tavolo vicino a Lyra cercare i disegni e ispezionare il foglio con la spada. | Lyra riconosce Kael nella figura. Battute 001–002 di `sc_007`. Registrare i disegni una volta. | Seguire lo sguardo di Lyra al foglio. A C6 conservare le ispezioni confermate. |
| K · 04:52–05:14 · 22 s | Vicino a Elara esaminare gli abiti piccoli piegati sulla sedia. | Il confronto con le maniche di Kael guida l’occhio. Elara riconosce capi che erano suoi, battute 003–004. Registrare gli abiti una volta. | Tornare alla sedia dal tavolo. Se manca la conferma, riesaminare solo gli abiti a C6. |
| L · 05:14–05:36 · 22 s | Dalla parte di Darius aprire il registro di nascita e leggere la voce di Noah. | Darius risponde al dato dei tre anni, battute 005–006. Registrare il documento una volta. | Ritrovare il registro aperto accanto a Darius. A C6 una rilettura non sostituisce un reperto mancante. |
| M · 05:36–06:00 · 24 s | Dopo tre riscontri distinti, tornare a Noah e rispondere. Nella ripresa usare la battuta gentile 009. Confermare dopo la risposta di Elara, 011. | «Sei arrabbiato?» rompe il silenzio. Anche la risposta quieta 010 converge senza penalità. Una sola `noah_reveal` salvata, C7. Controllo libero, prossimo obiettivo `meet_riven`. Fine. | Se manca un riscontro, indicare il relativo oggetto. A scrittura fallita restare nella stanza con le tre prove e ritentare la conferma. A C7 nessuna replica dell’abbraccio. |

Totale **40 + 105 + 155 = 300 s**. All’uscita dal tratto Kael ricorda ancora la colazione in quattro del [capitolo 1](../studio/narrative/screenplay/act-01/chapter-01.md). Noah è un bambino normale. Niente presagi nel dormitorio, effetti su di lui, spiegazioni della Gilda o anticipi dell’incontro con [Riven](../studio/narrative/screenplay/act-01/chapter-03.md).

## Checkpoint

I [sette eventi](../../Source/Eidolon/Quest/EidolonFirstDescentRules.h) mantengono ordine, produttori e bersagli. I [vincoli di mappa](../../Source/Eidolon/Quest/EidolonDescentScene.h) e il [sottosistema di campagna](../../Source/Eidolon/EidolonCampaignSubsystem.cpp) decidono il progresso. Pubblicare lo stato solo se la scrittura riesce. Un fotogramma, una battuta saltata o la fine di un suono non danno credito.

| Stato confermato | Comportamento su main | Regia da implementare o conservare |
|---|---|---|
| C2 → C3 · incontro | Il [GameMode del piano](../../Source/Eidolon/EidolonAbyssFloorGameMode.cpp) usa `abyss_001_crawler_01` e `abyss_001_crawler_02`. A C2 una morte fra i due azzera l’incontro incompleto. La grata `abyss_001_combat_gate` si apre solo dopo la scrittura. | Conservare `checkpoint_abyss_001` (500,500), anche al ricaricamento del piano a C3/C4. A C3 nessun nemico da rifare. Il punto 2055 è un riferimento di ripresa video. |
| C3 → C4 · anomalia | Due interazioni in portata, osservazione volatile con didascalia, poi conferma. | Mettere in scena B fra le due pressioni. Salvare una sola volta prima di abilitare l’uscita. |
| C4 → C5 · ritorno | Richiesta transitoria da `surface_exit`, conferma a Valdris. A nuovo processo con C3/C4 da Valdris, usare `abyss_entrance` per rientrare al piano. | Conservare questo recupero. Senza richiesta pendente, a C4 rifare solo l’uscita. Provare il punto di arrivo D. |
| C5 → C6 · Gilda | Il [GameMode di Valdris](../../Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp) punta già al dormitorio a C5. Un’interazione salva la notte. Il banco oggi serve all’iscrizione. | Usare il passaggio E come dialogo di ritorno nella scena di C5. Guidare prima al banco e abilitare il letto alla fine del rapporto. Conservare il consenso al riposo come unica transizione. Il dialogo si può ripetere senza effetti. |
| C6 → C7 · casa | Oggi la porta scrive subito `noah_reveal`, memoria, presenza, revisione e capitolo 3. Mostra il cavallino, ispezionabile dopo, e avvia il tema familiare. La base non distingue le tre prove. | Applicare la [regia di scena](../studio/art/animation/m2_runtime_contract.md) e la [continuità](../studio/narrative/lore/discrepancy-timeline.json) come sotto. Separare la casa caricata dalla conferma del giocatore. |

**Ripresa proposta per H–M, da concordare con chi cura i salvataggi.** Prima di mostrare Noah, a porta attivata, registrare a C6 la variante domestica pronta e preservare la memoria originale. Se fallisce, niente bambino o musica. Conservare l’avvenuto incontro e ciascuna ispezione distinta completata a C6. Riprendere dai soli elementi mancanti, anche dopo un’interruzione a due prove su tre. Lo stesso oggetto ripetuto conta una volta. Con tre prove e conferma M, pubblicare insieme `noah_reveal`, `family_before_noah`, `noah_present`, `chapter_2_resolved`, revisione 1 e capitolo 3 / cursore 7. Un solo incremento di revisione. A C7 il cavallino resta visibile e facoltativo.

Questi punti di ripresa interni richiedono lavoro futuro. Il [lettore attuale](../../Studio/Tools/scripts/check_campaign_resume.py) e la [PR Windows #96](https://github.com/eidolon-game/eidolon-main/pull/96) verificano otto scritture precise dal commiato a Noah. Tenere immutata quella prova per la build attuale. Concordare separatamente il tracciato delle scritture interne prima di collaudare la regia estesa. Non alterare la sequenza di `mq_02`.

## Asset

Le fonti sono il [registro del lotto 1](../studio/production/asset-register.md), il [manifesto FirstDescent](../../ContentSource/FirstDescent/manifest.json) e le [specifiche visive](../studio/art/first-descent-targets.md). Le disponibilità indicate riguardano sorgenti o studi. Import, collegamento e resa in UE richiedono verifica. Per misurare il percorso bastano volumi sostitutivi, sagome, sottotitoli e punti di interazione nel futuro prototipo.

| Uso | Riusare | Indispensabile da produrre o completare per la scena | Rimandabile |
|---|---|---|---|
| Prima di A | Kael e spada del minuto, modello statico `SM_Descent_Crawler.glb` e [rig di attacco](../../ContentSource/FirstDescentRig/rig.json). [#104](https://github.com/eidolon-game/eidolon-main/pull/104) propone cinque clip, [#105](https://github.com/eidolon-game/eidolon-main/pull/105) undici effetti. | Verificare continuità di posa e coda audio con il minuto. Usare il passo su pietra solo se collegato. | Altre creature, nuove armi e varianti di attacco. |
| A–C | `SM_Descent_Catacombs.glb`, `SM_Descent_Grate.glb`, `sfx_amb_abyss_floor_01.wav`. Collisione nativa separata. | Arco e parete del [lotto #108](https://github.com/eidolon-game/eidolon-main/issues/108#issuecomment-7930914787), posa di appoggio e recupero, effetto breve sui giunti, voce indecifrabile con didascalia. | Pilastro e lastricato di finitura. Evitare una seconda grata o una scala fisica. |
| D–G | `SM_Descent_Court.glb`, `SM_Descent_Descent.glb`, `SM_Descent_Hall.glb`. [Studi Gilda e dormitorio](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json). | Banco, funzionario, sorvegliante, recluta, letto `env_asset_dorm_bunk`, brocca, continuità notte/alba. [Kit](../../Content/Eidolon/Environment/FirstDescent/kit-manifest.json) e [catalogo](../studio/art/environment/location-catalog.json) danno le specifiche. | Camerate complete, folla e botteghe fuori campo. |
| H–M | `SM_Descent_Veyr.glb`, panca, `SM_Descent_Toy.glb` e [varianti domestiche](Design/EnvironmentArt/reality-variants.json). | Stanza leggibile, tavolo, sedia, foglio, abiti e registro distinti. [Famiglia](../studio/art/characters/first_descent_profiles.json), rig infantile dedicato, corsa, abbraccio, sguardi, inginocchiamento. | Resto della casa, arredi secondari e varianti dei costumi. |
| B–M · sonoro e testo | [Ricetta M2](../../Studio/Tools/audio/m2/render_m2.py) e [misure dei prototipi](../../Studio/Tools/audio/m2/evidence.json) per `music_abyss_catacombs`, `sfx_discrepancy_pulse`, `sfx_weather_rain`, `music_noah`. | Preparare i suoni, collegare gli eventi, controllare livelli, testi e glifi IT/EN. Distinguere il tema del copione dal prototipo `music_valdris_family.wav`. Una sola entrata musicale sulla rivelazione. | Doppiaggio integrale e orchestrazione definitiva. |

**[Due priorità consegnate ad Asset 3D tramite #91](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7931064862)**. Restano nei percorsi di #108. Gli altri fabbisogni della tabella servono alla pianificazione futura.

1. **Arco · `env_asset_door_frame`**. Variante statica a X 2800 con apertura libera ≥ 200 × 240 cm. Mantenere visibile l’uscita da A e B anche a effetto attivo. Distinguere il suo profilo dalla grata mobile a X 2000, luce 150 × 240 cm.
2. **Parete · `env_asset_wall_stone`**. Modulo 400 × 50 × 300 cm con appoggio piano e giunti sfalsati. Permette di leggere il contatto della mano e la lieve deformazione a camera ferma. Verificare l’ingombro e l’appoggio in movimento.

## Collaudo Unreal

**NON ESEGUITO** · Windows x64, UE 5.9.0. Scheda per Brendon quando esisterà una build del tratto. Segnare separatamente base, candidato del minuto e futura regia. Se un passaggio manca nella build, indicarlo come assente. Lasciare distinte compilazione, import, avvio, partita umana, prova assistita, ripresa e packaging.

### Ingresso e orientamento

- [ ] Annotare SHA, build, mappa, versione UE, lingua, input, audio, frequenza, profilo di prova e operatore. Usare [la procedura di isolamento](first-descent-staging.md#qa-1920--isolated-development-sessions) in Development. Conservare solo prove condivisibili, senza slot o log privati.
- [ ] Nella copia S1 registrare almeno 60 s continui di gioco umano dalla camera di Kael. Controllare `ready → spawn → defeat → exit`, stesso ID fra comparsa e sconfitta. Ripassare il varco. Un solo `exit`, zero viaggi, crediti e scritture. Verificare separatamente il [driver #99](https://github.com/eidolon-game/eidolon-main/pull/99).
- [ ] Per la campagna partire da `/Game/Eidolon/Maps/ValdrisPrologue` con `-EidolonAuthoredCampaign -EidolonSmokeLog -EidolonSmokeProfile=<GUID nuovo di 32 cifre esadecimali>`, senza `-EidolonQA=Minuto`. Giocare commiato, iscrizione, discesa e incontro ordinario. Nessuna assegnazione manuale del cursore.
- [ ] Prima visione con tre nuovi giocatori per tipo di input, senza mostrare questa mappa né dare suggerimenti. Osservare prima direzione, dubbi e ritorni a vuoto a grata, arco, banco, letto e porta. Annotare dove si fermano e cosa interpretano come obiettivo. Ripetere IT/EN, tastiera e controller, anche in muto e a camera stabile.

### Interazioni e scorciatoie

- [ ] A grata chiusa tentare corsa, salto e schivata su entrambi gli stipiti, contro gli angoli e dall’alcova. Una sola uccisione, comparsa fallita o salvataggio fallito devono lasciare grata e collisione chiuse. Liberare lo spawn e ritentare. Dopo i due abbattimenti e C3, passaggio libero in entrambi i sensi, senza incastri o camera oltre la parete.
- [ ] Provare le [interazioni](../../Source/Eidolon/Quest/EidolonFirstDescentInteraction.cpp) a bersaglio visibile, oltre distanza, dietro ostacolo e con obiettivo errato. Distanza 3D massima 180 cm nel piano e 220 cm in città. Il puntatore HUD mostra distanza orizzontale. Provare pressione tenuta, doppio input, pausa, annullamento e salto di scena. Nessun credito doppio o salto di requisito.
- [ ] A–C. Raggiungere subito l’uscita, poi riprovare dopo la sola osservazione. Nessun viaggio fino a C4. Verificare appoggio senza scivolamento, voce indecifrabile, didascalia, profilo dell’arco, recupero di camera e comandi. Seconda interazione distinta, uscita e C5 solo a Valdris.
- [ ] D–H. Registrare luogo e direzione del rientro. Provare porta prima della notte e letto prima del rapporto. Con la regia estesa entrambi restano inattivi. Ripetere il rapporto senza premio, annullare il riposo, controllare che sia ancora notte, poi confermare. Nessuna voce, ombra, musica o oggetto di Noah prima della scena alla porta.
- [ ] I–M. Confrontare porta e panca col commiato. Attacco disabilitato durante l’abbraccio. Tema solo dopo la comparsa visibile. Provare tre letture dello stesso oggetto, l’accesso anticipato al cavallino (ancora nascosto a due prove su tre) e tutti e sei gli ordini dei reperti. Solo tre distinte e conferma chiudono il capitolo. Controllare testi leggibili, risposte convergenti e ritorno del controllo.

### Ripresa e misura

- [ ] Su copie di prova, provocare sconfitta tra i due Striscianti e ricaricare dopo ciascun checkpoint, inclusa l’interruzione tra le due interazioni di B e durante il viaggio. Indurre un fallimento di scrittura controllato. Confrontare ultimo stato valido, nemici, grata, casa e obiettivo. Ritentare senza duplicare eventi. Ripetere durante le ispezioni solo sulla regia estesa.
- [ ] Chiudere il processo, riaprire lo stesso profilo in un processo nuovo e confrontare `EIDOLON_CHECKPOINT` con `operation=written` e `operation=loaded`, capitolo, cursore e revisione prima di inviare input. A C7 attendere `meet_riven`, nessuna nuova scrittura, abbraccio o ripartenza del tema. Confrontare con [#95](https://github.com/eidolon-game/eidolon-main/issues/95). Registrare separatamente la ripresa alla Gilda e quella dopo Noah.
- [ ] Cronometrare sul video della prima partita senza aiuti. Da A (primo fotogramma a X ≥ 2055 dopo il passaggio regolare) a M (conferma salvata e controllo restituito). Segnare gli intermedi a C5 e C6. Riportare tempo lordo e netto, separando caricamenti, pause, deviazioni e tentativi ripetuti. Tenere dialoghi e letture nel netto. Confrontare mediana e intervallo per input con 300 s. In caso di scarto intervenire su orientamento e ritmo dei dialoghi, senza bloccare il giocatore o troncare le battute.

| Prova / build / input | A–C fino a C5 | D–G fino a C6 | H–M fino a C7 | Lordo / esclusioni / netto | Esito, punto critico e prova |
|---|---|---|---|---|---|
| Stima di regia | 40 s | 105 s | 155 s | — / — / 300 s | Da misurare |
| Partita umana | — | — | — | — | NON ESEGUITA |
