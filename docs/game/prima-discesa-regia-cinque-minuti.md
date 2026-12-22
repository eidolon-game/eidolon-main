# Eidolon · Prima Discesa | Dal varco alla casa dei Veyr

**01:00–06:00 · 300 secondi stimati di campagna · capitolo 2, `mq_02`**

[Regia #109](https://github.com/eidolon-game/eidolon-main/issues/109) · [Minuto #91](https://github.com/eidolon-game/eidolon-main/issues/91) · [Mappa](#mappa) · [Storyboard](#storyboard) · [Checkpoint](#checkpoint) · [Ripresa a casa](#ripresa-a-casa) · [Sviluppo](#sviluppo) · [Asset](#asset) · [Richieste 3D](#richieste-3d) · [Collaudo Unreal](#collaudo-unreal)

Kael sa come tornare a casa. Per tre secondi le pietre non combaciano più. Alla Gilda riesce a raccontare solo il mal di testa. Al mattino la porta e la panca sono quelle che ricorda. In casa tutti ricordano i primi tre anni di Noah. Kael ricorda una famiglia di quattro persone.

Bozza di regia su [main a `adb3f4b`](https://github.com/eidolon-game/eidolon-main/commit/adb3f4ba07edd885ff24a4c2e19faa42d2294117). L’implementazione segue l’accettazione del minuto. Fanno fede la [storia di Eidolon, capitolo 2](../studio/narrative/story.md#capitolo-2--la-prima-discesa) e l’[accordo sul canone](../migration/mappa.md#canone-narrativo-e-stato-tecnico). Per la messa in scena uso il [copione con storyboard](../studio/narrative/screenplay/act-01/chapter-02.md), il [contratto delle scene](../studio/narrative/screenplay/first-descent-contract.json) e le [inquadrature a 30 fps](../studio/art/animation/first_descent_shots.json). Gli inserti del ciclo 02 sono proposte in revisione. Seguire l’ordine del contratto, con il rapporto 005 prima della notte 003/006.

## Raccordo con il minuto

**Fine della prova isolata.** Nel candidato della [PR #103](https://github.com/eidolon-game/eidolon-main/pull/103), Development con `-EidolonQA=Minuto` e profilo nuovo, la [procedura S1](https://github.com/eidolon-game/eidolon-main/blob/6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3/docs/game/first-descent-minute.md) prevede 15 s di confronto da (1100,500), poi interazione a punto libero e **un solo** Strisciante a (1500,500). La sconfitta dello stesso attore apre la grata. [ObservePassage](https://github.com/eidolon-game/eidolon-main/blob/6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3/Source/Eidolon/Quest/EidolonMinuteRules.h) richiede che il centro della capsula parta da X < 2000, attraversi il piano X = 2000 e raggiunga **X ≥ 2055 cm** in un passaggio continuo entro 33 cm da Y = 500. Solo allora `EIDOLON_MINUTE event=exit`, una volta. I 60 s riguardano il filmato di prova. Qui finiscono le misure di S1. Nessuna anomalia, missione accreditata, scrittura o risalita. R/Y ricomincia la sala.

**Inizio dei cinque minuti.** Riprendere la stessa vista verso +X nella campagna partita da Valdris, in `AbyssFloor001`. 01:00 indica il taglio, a prescindere dalla durata effettiva del combattimento. Prima del cronometro servono `guild_register`, `abyss_floor_1`, i **due** Striscianti consecutivi di `abyss_001_tutorial` e la scrittura riuscita di `tutorial_monster_defeated` (cursore 2 → 3). La grata è aperta. Al primo attraversamento completo usare X ≥ 2055 come riferimento video, senza cercare l’evento QA in campagna. Nessun trasferimento di slot o nemico, nessuna seconda battaglia dopo la grata.

### Prove mancanti per il raccordo A

Il [riscontro di Brendon su #109](https://github.com/eidolon-game/eidolon-main/issues/109#issuecomment-7945104113) verifica la prima stesura e le durate sulla carta. [#92 fissa la copia Windows](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7947802254) locale `4bdeba6` con S1 `6a0b466` e [driver #99](https://github.com/eidolon-game/eidolon-main/commit/83ff574b598b6fd72806313807143b019b78b7e0) `83ff574`. [Partita e ripresa ancora da eseguire](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7948169291). Seguire la sequenza di #92. Prima completare il minuto assistito in Editor sullo stesso candidato, poi effettuare la ripresa umana quando è disponibile l’accesso manuale. Per ogni ripresa annotare SHA effettivo, versione UE, mappa, profilo di prova, giocatore o assistenza e audio attivo o escluso.

| Riscontro di Brendon | Evidenza che manca | Decisione di regia |
|---|---|---|
| Minuto isolato invariato | Filmato continuo dalla camera di Kael, almeno 60 s di gioco umano. Associare il primo `exit` al fotogramma, tempo, XY, direzione di sguardo e distanza reale della camera. Nel giro assistito confrontare `PD_GATE` con `exit`. | Simone fissa il taglio sul primo passaggio valido, prima del ripasso. Controllare se uno stipite nasconde la sala. Il lotto post-varco resta fuori da questa prova. |
| Campagna ordinaria da Valdris fino a Noah | Secondo profilo. Due Striscianti abbattuti, scrittura C3, stessa vista oltre la grata, primo invito all’anomalia. Rilevare posizione e direzione effettive al rientro D. Documentare dove la versione giocata diverge da E e H–M. | Brendon verifica la continuità fra A e D. Simone corregge il riferimento video e l’inquadratura iniziale se cambiano. Il credito resta quello della campagna. |
| Audio e campo visivo | Con audio udibile verificare fine del suono della grata, passi e passaggio all’ambiente attenuato. La [prova del mixer](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7947324814) è separata dall’ascolto. Quando sarà disponibile la scena estesa, riprendere la lettura dell’arco da A e B. | Regolare il raccordo audio e la posa senza duplicare apertura, uscita o voce. Se il primo minuto comprende già parte di B, togliere la sovrapposizione dal montaggio, ricontrollare il cursore e rimisurare il tratto. |

Queste misure servono a fissare camera, suono e tempi. Le condizioni di avanzamento e le prove di ripresa sotto restano definibili indipendentemente.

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
    D (1030,−500) → piazza ↔ (sguardo alla panca vuota)
    ┌─────────────────┘
    ↓
    E [banco −150,390]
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

**Rientro in città.** `valdris_abyss` è la destinazione logica. La [ricetta di Valdris](../../scripts/create_valdris_prologue.py) colloca `abyss_entrance` a (1330,−500) e l’unico `PlayerStart` a (−1300,−280), già a circa 193 cm dalla porta Veyr. Per il solo ritorno riuscito a C5 propongo di provare **(1030,−500)**, rivolti al banco (imbardata circa 143°). Dista 300 cm dall’imbocco, fuori dai 220 cm di interazione. Il punto e i campioni in pianta fino al banco risultano liberi nel [modello statico](../../tests/test_first_descent_walk.py) della ricetta. Brendon deve verificare suolo, capsula, orientamento, camera e vista degli attori in UE. Lasciare invariato l’avvio del prologo. Gli interni restano da allestire.

## Storyboard

Prima partita a ritmo di lettura naturale. Il giocatore tiene la camera salvo le brevi inquadrature indicate. **Interagisci** = E / X / Quadrato. **Riprendi** = R / Y. Ogni conferma richiede una nuova pressione. I tempi includono osservazione e dialoghi, escludono caricamenti, pause, ripetizioni e deviazioni facoltative. Nessuna attesa obbligatoria. C3–C7 indicano il valore salvato di `FirstDescentCursor`. Ogni riga descrive il risultato atteso sulla regia estesa. In caso di interruzione o sconfitta ripartire dall’ultima scrittura riuscita. La colonna finale indica anche cosa osservare nel prototipo con elementi provvisori. Dopo la grata non sono previsti altri pericoli letali.

### A–C · Il rumore dei passi si spegne · 40 s

`ch_02_sc_002` · `ch_02_sb_002` · [attori e luci del piano](../../scripts/create_first_descent_floor.py)

| Passo e tempo | Ingresso, azione e segnale | Uscita, checkpoint e recupero | Asset minimo e prova osservabile |
|---|---|---|---|
| A · 01:00–01:10 · 10 s | C3, primo passaggio completo. Seguire le fughe delle pietre nella luce fredda verso `first_anomaly` (2500,500). Interagire una volta. | Si attenuano i passi. `bAnomalyObserved` avvia B, ancora C3. Dalla nicchia riportare l’arco al centro. Alla ripresa grata aperta. | Parete e traccia dei giunti. Uscire dal raggio prima di premere, poi rientrare. Solo la pressione valida avvia l’appoggio. |
| B · 01:10–01:28 · 18 s | Dopo A, seguire dolore e appoggio (4 s), lieve disallineamento e voce (3 s), recupero (4 s). Leggere e confermare con una nuova pressione (circa 7 s). | Solo `first_anomaly` salvata porta a C4. Tornare in portata se necessario. Ritentare la conferma in caso di errore. Da C3 rivedere la scena, da C4 proseguire. | Posa di Kael, giunti, voce e didascalia. Tenere premuto durante il disturbo. L’uscita resta inattiva. Controllare che la mano non scivoli e che la camera torni verso +X. |
| C · 01:28–01:40 · 12 s | C4. Tornano passo e riverbero. Attraversare l’arco su Y 500 e interagire a `surface_exit` (3100,500). | Parte la richiesta di viaggio. Solo l’arrivo convalidato in `ValdrisPrologue` registra `surface_return`, C5. Ritentare al punto di uscita o, se la richiesta è ancora attiva a Valdris, all’imbocco. | Arco statico e corridoio. Attraversare l’arco senza interagire. Nessun viaggio. Se il caricamento fallisce, C4 resta valido senza ripetere B. |

**Appoggio da provare.** Il centro della stanza dista 3 m dal muro. La [prova statica di #113](https://github.com/eidolon-game/eidolon-main/blob/86ce85a4c02ac785e16d1876e33fc754188a8fd6/docs/studio/production/abisso-lotto-01.md) colloca la parete a (2490,232,0), fronte a Y 250. Portare Kael con un breve passo visibile verso (2500,330,96). Restano 31 cm fra capsula e collisione e 170,05 cm fra centro e bersaglio (2500,500,100), entro i 180 cm. Verificare mano, linea di vista e seconda interazione in UE. Niente traslazione istantanea o collisioni aggiunte lungo l’asse. Conservare l’arco in campo. Far slittare per un istante solo il disegno dei giunti. Camera ferma e sottotitolo «[Voce indistinta]» anche senza audio, niente lampi o parole decifrabili. Riprendere le battute 001–002 di Kael e restituire la visuale verso +X. L’anomalia è un’osservazione, senza ricompensa o spiegazione.

### D–G · Il rapporto e la prima notte · 105 s

`ch_02_sc_005` / `ch_02_sb_001` → `ch_02_sc_003` e `ch_02_sc_006` / `ch_02_sb_003`. Il percorso passa dallo stesso banco visto all’iscrizione. Al funzionario Kael riferisce il dolore e tace la voce che ha sentito.

| Passo e tempo | Ingresso, azione e segnale | Uscita, checkpoint e recupero | Asset minimo e prova osservabile |
|---|---|---|---|
| D · 01:40–02:00 · 20 s | A C5 ritrovare la Gilda dalla piazza. Le campate alte e lo stendardo portano a `guild_registration` (−150,390). | In vista e in portata compare l’azione di rapporto. Restare a C5. Se ci si perde alla panca vuota, voltarsi verso le finestre alte. | Piazza, imbocco e facciata della Gilda. Senza aiuto esterno raggiungere il banco, con la porta Veyr ancora inattiva. |
| E · 02:00–02:30 · 30 s | C5, interazione al banco. Riferire il mal di testa e chiedere di casa. Avanzare le cinque battute di `sc_005`. Il funzionario indica il corridoio. | Dopo la battuta 005 guidare al dormitorio. Il rapporto vale nella sessione a C5. Se interrotto tornare al banco. Su ricarica C5 rifare il rapporto. | Banco e funzionario. Tentare il riposo prima della battuta finale, poi tornare al banco. Nessun secondo `guild_register`, premio o cambio di cursore. |
| F · 02:30–02:55 · 25 s | C5 con rapporto concluso. A `guild_dormitory` (450,390) ascoltare il sorvegliante, posare l’equipaggiamento. La pioggia copre i rumori della piazza. | Dopo le due battute di `sc_003` la luce bassa indica il letto assegnato. Seguire il corridoio per ritrovarlo. A ricarica C5 riprendere da E. | Sorvegliante, cuccetta e lampada. In muto identificare il posto assegnato e l’invito a esaminarlo. Nessun salto al mattino. |
| G · 02:55–03:25 · 30 s | C5, letto disponibile. Esaminarlo e rispondere alla recluta che nota gli stivali. Le cinque battute di `sc_006` finiscono su Lyra. Guardare la brocca o confermare il riposo. | Solo `dormitory_night` salvata porta a C6, dissolvenza e mattino. Se la scrittura fallisce, riprovare al letto. Da C6 ripartire verso casa. | Letto, brocca, recluta e cambio di luce. Annullare e muoversi ancora di notte. Confermare due volte, osservare una sola alba. |

### H–M · Una casa che tutti riconoscono · 155 s

`ch_02_sc_004` / `ch_02_sb_004` → `ch_02_sc_007` / `ch_02_sb_005`. Le posizioni interne sono proposte relative. I tre oggetti non hanno coordinate o tag di interazione nel generatore. J–L sono l’ordine della ripresa di riferimento. Si possono esaminare in qualsiasi ordine nella stessa stanza.

| Passo e tempo | Ingresso, azione e segnale | Uscita, checkpoint e recupero | Asset minimo e prova osservabile |
|---|---|---|---|
| H · 03:25–03:45 · 20 s | C6 dopo il riposo. Riconoscere la facciata dal lato del commiato. Interagire con `veyr_reveal_door` (−1120,−350). | Salvare la casa pronta a C6 prima di aprire. Dal punto dei saluti seguire la maniglia. Se la scrittura fallisce, riprovare alla porta. | Battente, cerniere e panca. Verificare che premere alla porta prima del riposo o fallire il salvataggio non riveli il bambino, il tema o il cavallino. |
| I · 03:45–04:30 · 45 s | A casa pronta si apre la porta. Noah corre e abbraccia Kael. «Fratellone!» e tema solo quando è visibile. Kael chiede a Elara chi sia Noah. Lyra lo crede uno scherzo. Darius gli risponde che è suo fratello. | Kael si inginocchia. Dopo la battuta 009 di `sc_004` salvare l’incontro a C6 e restituire la camera libera. Se la scrittura fallisce, riprovare la conferma. Per le interruzioni vedere [ripresa](#ripresa-a-casa). | Noah a 3 anni, famiglia e abbraccio. Camera all’altezza del bambino, attacco escluso. Verificare 18 s indicativi di apertura, 22 s di reazioni e circa 5 s di lettura senza tagli. |
| J · 04:30–04:52 · 22 s | C6, incontro concluso. Seguire lo sguardo di Lyra al disegno sul tavolo e ispezionarlo. Lyra riconosce Kael con la spada. | Confermare la coppia 001–002 di `sc_007`. Registrare i disegni a C6. Riprendere dai soli reperti mancanti. | Foglio e tavolo. Rileggere tre volte, poi riaprire il profilo. Deve restare un solo riscontro, senza invito finale. |
| K · 04:52–05:14 · 22 s | C6, incontro concluso. Vicino a Elara esaminare le piccole maniche piegate sulla sedia. Elara riconosce capi che erano di Kael. | Confermare le battute 003–004 e salvare gli abiti a C6. Se la lettura si interrompe, ritrovare la sedia accanto a Elara. | Abiti piegati e sedia. Chiudere prima della risposta di Elara. Alla ripresa gli abiti sono ancora da confermare e i riscontri precedenti restano validi. |
| L · 05:14–05:36 · 22 s | C6, incontro concluso. Accanto a Darius aprire il registro di nascita e leggere la voce di Noah. Darius risponde al dato dei tre anni. | Confermare le battute 005–006 e salvare il documento a C6. Se manca la scrittura, tornare al registro. Qualunque terzo reperto distinto abilita M. | Documento di nascita e testo localizzato. Leggerlo per primo e controllare che né questo gesto né il registro della Gilda bastino a chiamare Noah. |
| M · 05:36–06:00 · 24 s | C6 con le tre prove salvate. «Sei arrabbiato?» riporta lo sguardo su Noah. Rispondere, scegliere la battuta gentile 009 e confermare dopo Elara, 011. | Un’unica `noah_reveal` salvata porta a C7, controllo libero e `meet_riven`. A scrittura fallita restare nella stanza con le tre prove e ritentare la conferma. | Noah, Kael ed Elara. Provare anche la risposta quieta 010. Stesso esito senza penalità. Riaprire e verificare che abbraccio, tema e incremento della revisione non si ripetano. |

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

### Ripresa a casa

**Proposta per Sviluppo, da approvare prima dell’implementazione.** A C6 salvare nella stessa partita la variante domestica pronta, l’incontro concluso e l’insieme dei reperti confermati. Usare tre identità distinte e stabili, indipendenti dall’ordine, dalla lingua e dai nomi degli attori. Le lettere J, K, L sono riferimenti di regia. Per ogni modifica preparare una copia dello stato, verificarla, scriverla e solo dopo aggiornare scena e obiettivo. Nessun nuovo evento di missione.

| Ultima scrittura riuscita | Cosa deve trovare il giocatore riaprendo lo stesso profilo | Prova di interruzione |
|---|---|---|
| C6 dopo G, prima della porta | Mattina, obiettivo casa Veyr, nessuna anticipazione. Anche per un vecchio C6 privo dei dati di scena. | Negare la scrittura di H. Ritentare alla porta senza rifare la notte. |
| C6 dopo H | La variante con Noah è disponibile prima di mostrare il bambino. La memoria di Kael resta quella della famiglia in quattro. Riprendere I se non confermata. | Interrompere prima della battuta 009. Al rientro una sola istanza di Noah, niente prove o completamento già assegnati. |
| C6 dopo I, 0/3 | Dentro casa, camera libera, tre oggetti disponibili. L’abbraccio è concluso. | Riaprire prima di toccare un oggetto. Nessuna replica di corsa, abbraccio o tema. |
| C6 a 1/3 o 2/3 | Restano da confermare solo gli oggetti assenti dall’insieme. Una rilettura è neutra. | Salvare L, poi J. Chiudere prima di confermare K. Al nuovo avvio rimane solo K, anche cambiando lingua. Una scrittura fallita su K mantiene L e J. |
| C6 a 3/3 | Le tre prove restano acquisite. Noah attende la risposta M. | Uscire prima di confermare M o negare la scrittura finale. Riprovare in sessione o riaprire su M. Nessuna ispezione da ripetere. |
| C7 dopo M | Capitolo 3, `meet_riven`, cavallino visibile e facoltativo. Anche un vecchio C7 rimane concluso. | Riaprire e interagire con porta e cavallino. Nessun nuovo credito, suono di rivelazione o incremento della revisione. |

**Quando conta un reperto.** Interagire con l’oggetto visibile e in portata, leggere e confermare la risposta del familiare. La prima conferma salvata aggiunge quell’identità. Annullamento, salto della presentazione, pressione ripetuta o salvataggio fallito non aggiungono nulla. Se manca un attore, conservare l’ultimo stato valido e indicare il punto da riprovare. Rifiutare stati incoerenti, per esempio prove registrate senza l’incontro, senza sovrascrivere lo slot.

**Chiusura.** M richiede incontro concluso, disegni, abiti, registro e conferma dopo la battuta 011. Pubblicare insieme `noah_reveal`, `family_before_noah`, `noah_present`, `chapter_2_resolved`, capitolo 3, cursore 7 e revisione 1. Fino ad allora restano capitolo 2, cursore 6 e revisione 0. La casa preparata in H serve alla scena. Il [controllo del cavallino](../../Source/Eidolon/Quest/EidolonDescentScene.h) resta riservato al dopo M.

Il [lettore attuale](../../Studio/Tools/scripts/check_campaign_resume.py#L87-L108) e la [PR Windows #96](https://github.com/eidolon-game/eidolon-main/pull/96) verificano **otto scritture** dal commiato a Noah. Preservare questa prova sulla base. Per la sola regia estesa si propongono cinque scritture interne a C6 dopo H, I e le tre prime conferme distinte. Una partita continua senza errori avrebbe quindi **13 scritture**. Il numero da solo non identifica gli oggetti acquisiti. Prima del test concordare una traccia separata che mostri fase, insieme confermato ed esito della scrittura e della lettura.

## Sviluppo

Interventi futuri in ordine di dipendenza. Simone coordina il codice condiviso. Brendon cura mappa, import e riscontri in UE. Le priorità P0 riguardano il percorso completabile con elementi provvisori. P1 riguarda la verifica della resa in movimento. I riferimenti indicano dove leggere il comportamento attuale.

| Priorità e scena | Intervento per Sviluppo | Risultato da dimostrare |
|---|---|---|
| P0 · H–M, dati | Definire la compatibilità dei [salvataggi](../../Source/Eidolon/EidolonCampaignSave.h) e la validazione in [LoadCampaign e WriteCheckpoint](../../Source/Eidolon/EidolonCampaignSubsystem.cpp#L192-L255). Concordare con Windows la traccia a C6 prima di collegare la porta. | Riprodurre la tabella di ripresa su profili isolati, incluse vecchie partite e scritture negate. Nessuna modifica al lettore del minuto. |
| P0 · A–C | Nel [GameMode del piano](../../Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L229-L283) separare osservazione, restituzione del controllo e seconda pressione. Mantenere distanza, visibilità, attore attivo e richiesta di ritorno. | Una pressione tenuta non conferma B. Nessun viaggio prima di C4. Il viaggio fallito è ripetibile. |
| P0 · D–G | In [Valdris](../../Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp) allineare `StartPlay`, `Interact`, `GetPrompt` e `FirstDescentDestination`. Distinguere il rapporto a C5 dall’iscrizione. Aggiungere la conferma del riposo. | La guida punta a banco, letto e casa nello stesso ordine delle interazioni. Il rientro non attiva la porta vicina al punto iniziale. |
| P0 · H–M, scena | Separare l’apertura della [porta](../../Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L269-L304) dalla [conferma finale](../../Source/Eidolon/EidolonCampaignSubsystem.cpp#L703-L737). Collegare gli oggetti con le [verifiche di portata e visibilità](../../Source/Eidolon/Quest/EidolonFirstDescentInteraction.cpp). Riservare il bersaglio di missione `veyr_house` alla conclusione di M. | Le sei permutazioni di J/K/L conducono alla stessa conferma. Nessuna scorciatoia via porta, cavallino o salto di scena. |
| P1 · A–M | Collegare pose, luci, suoni e testi IT/EN. Ripristinare comandi, camera e obiettivo a conclusione, annullamento e ripresa. Confrontare una variante alla volta dalla camera di Kael. | Percorso leggibile senza indicazioni esterne anche in muto, con camera stabile e glifi coerenti. Rilevare tempi reali e punti di esitazione. |

### Decisioni aperte

- **Brendon** documenta il primo attraversamento e il rientro effettivo in #92. **Simone, regia**, fissa il taglio A dopo il confronto dei due profili. **Brendon** verifica il punto D proposto in una futura copia di prova.
- **Simone e Brendon** confermano il perimetro degli inserti del copione. La proposta usa il rapporto a C5 come requisito locale prima del riposo e la conferma M come chiusura del capitolo. Resta separata l’accettazione del minuto in #91.
- **Simone, Sviluppo**, decide come conservare lo stato a C6 con i vecchi slot. **Brendon, Windows**, concorda la prova estesa con riavvio e la distingue da [#95](https://github.com/eidolon-game/eidolon-main/issues/95). Nessuna approvazione implicita del nuovo formato.

## Asset

Le fonti sono il [registro del lotto 1](../studio/production/asset-register.md), il [manifesto FirstDescent](../../ContentSource/FirstDescent/manifest.json) e le [specifiche visive](../studio/art/first-descent-targets.md). Le disponibilità indicate riguardano sorgenti o studi. Import, collegamento e resa in UE richiedono verifica. Per provare la logica del percorso bastano volumi sostitutivi, sagome, sottotitoli e punti di interazione nel futuro prototipo.

| Uso | Riusare | Indispensabile da produrre o completare per la scena | Rimandabile |
|---|---|---|---|
| Prima di A | Kael e spada del minuto, modello statico `SM_Descent_Crawler.glb` e [rig di attacco](../../ContentSource/FirstDescentRig/rig.json). [#104](https://github.com/eidolon-game/eidolon-main/pull/104) propone cinque clip, [#105](https://github.com/eidolon-game/eidolon-main/pull/105) undici effetti. | Verificare continuità di posa e coda audio con il minuto. Usare il passo su pietra solo se collegato. | Altre creature, nuove armi e varianti di attacco. |
| A–C | `SM_Descent_Catacombs.glb`, `SM_Descent_Grate.glb`, `sfx_amb_abyss_floor_01.wav`. Collisione nativa separata. | Provare arco e parete [#113](https://github.com/eidolon-game/eidolon-main/pull/113). Completare posa di appoggio e recupero, effetto breve sui giunti e voce indecifrabile con didascalia. | Pilastro e lastricato di finitura. Evitare una seconda grata o una scala fisica. |
| D–G | `SM_Descent_Court.glb`, `SM_Descent_Descent.glb`, `SM_Descent_Hall.glb`. [Studi Gilda e dormitorio](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json). | Banco, funzionario, sorvegliante, recluta, letto `env_asset_dorm_bunk`, brocca, continuità notte/alba. [Kit](../../Content/Eidolon/Environment/FirstDescent/kit-manifest.json) e [catalogo](../studio/art/environment/location-catalog.json) danno le specifiche. | Camerate complete, folla e botteghe fuori campo. |
| H–M | `SM_Descent_Veyr.glb`, panca, `SM_Descent_Toy.glb` e [varianti domestiche](Design/EnvironmentArt/reality-variants.json). | Stanza leggibile, tavolo, sedia, foglio, abiti e registro distinti. [Famiglia](../studio/art/characters/first_descent_profiles.json), rig infantile dedicato, corsa, abbraccio, sguardi, inginocchiamento. | Resto della casa, arredi secondari e varianti dei costumi. |
| B–M · sonoro e testo | [Ricetta M2](../../Studio/Tools/audio/m2/render_m2.py) e [misure dei prototipi](../../Studio/Tools/audio/m2/evidence.json) per `music_abyss_catacombs`, `sfx_discrepancy_pulse`, `sfx_weather_rain`, `music_noah`. | Preparare i suoni, collegare gli eventi, controllare livelli, testi e glifi IT/EN. Distinguere il tema del copione dal prototipo `music_valdris_family.wav`. Una sola entrata musicale sulla rivelazione. | Doppiaggio integrale e orchestrazione definitiva. |

### Studi già disponibili

I [due P0 del varco](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7931064862) hanno ricevuto [risposta con sorgenti e viste](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7931924399). Nessuna nuova richiesta per quei moduli. Seguire la [separazione dei confronti](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7943386188) dopo il riferimento invariato. Le PR sotto documentano candidati di studio. Il confronto in gioco resta da eseguire.

- **A–C** · In #113 l’arco statico `env_asset_door_frame` a X 2800 lascia almeno 200 × 240 cm. La grata mobile del minuto a X 2000 lascia 150 × 240 cm. Parete `env_asset_wall_stone` 400 × 50 × 300 cm. Provare separatamente le [particelle #135](https://github.com/eidolon-game/eidolon-main/pull/135) solo se la mano e l’uscita restano leggibili.
- **D–G** · Orientamento fra [imbocco #131](https://github.com/eidolon-game/eidolon-main/pull/131), [cinta #129](https://github.com/eidolon-game/eidolon-main/pull/129) e [stendardo #123](https://github.com/eidolon-game/eidolon-main/pull/123). Confrontare il [banco #139](https://github.com/eidolon-game/eidolon-main/pull/139), il [registro della Gilda #141](https://github.com/eidolon-game/eidolon-main/pull/141) e la [cuccetta #137](https://github.com/eidolon-game/eidolon-main/pull/137) con l’azione corrispondente.
- **H–M** · Verificare la [porta #127](https://github.com/eidolon-game/eidolon-main/pull/127) con la panca vuota. Il [cavallino #117](https://github.com/eidolon-game/eidolon-main/pull/117) si vede a C7. Il [gilet #143](https://github.com/eidolon-game/eidolon-main/pull/143) veste Noah in M. Nessuno dei due conta come reperto.

### Richieste 3D

**Unica priorità aperta P0 per la scena `ch_02_sc_007`** · rendere distinguibili i tre oggetti che permettono di rispondere a Noah. Il [censimento di #141](https://github.com/eidolon-game/eidolon-main/blob/35eac87ef53e0a6466f2b3b37e7c10b2f99f2117/ContentSource/ReviewGuildLedger/checkpoint.md) e il [riscontro di #143](https://github.com/eidolon-game/eidolon-main/blob/a7f955a75f527b8dc40d8ca00efbdb210ab494a1/ContentSource/ReviewNoahVest/checkpoint.md) lasciano da confermare gli abbinamenti. Asset 3D verifica prima le sorgenti riutilizzabili e indica percorso, revisione e posa per ciascun elemento. Eventuale nuova produzione solo dopo assegnazione. Nel frattempo usare tre sagome distinte per collaudare la logica.

| Passo e battute | Oggetto richiesto e motivo | Controllo dalla camera di Kael |
|---|---|---|
| J · [001–002](../studio/narrative/screenplay/act-01/chapter-02.md#L54-L55) | Foglio sul tavolo di Lyra con figura e spada. Il giocatore deve capire a chi si riferisce la battuta. | Riconoscere il disegno anche prima della didascalia e distinguerlo dalla pagina di L. |
| K · [003–004](../studio/narrative/screenplay/act-01/chapter-02.md#L56-L57) | Abiti piccoli ripiegati sulla sedia presso Elara. La manica suggerisce la taglia e l’uso in famiglia. | Sagoma leggibile lateralmente, senza sovrapporsi alla seduta o confondersi con il gilet indossato da Noah. |
| L · [005–006](../studio/narrative/screenplay/act-01/chapter-02.md#L58-L59) | Registro di nascita aperto accanto a Darius. La pagina deve sostenere la lettura dei tre anni. | Distinto dal registro sul banco della Gilda. Lasciare lo spazio per il testo IT/EN gestito dal gioco, senza dati anagrafici inventati. |

## Collaudo Unreal

**NON ESEGUITO** · Windows x64, UE 5.9.0. Scheda per Brendon quando esisterà una build del tratto. Segnare separatamente base, candidato del minuto e futura regia. Se un passaggio manca nella build, indicarlo come assente. Lasciare distinte compilazione, import, avvio, partita umana, prova assistita, ripresa e packaging.

### Ingresso e orientamento

- [ ] Annotare SHA, build, mappa, versione UE, lingua, input, audio, frequenza, profilo di prova e operatore. Usare [la procedura di isolamento](first-descent-staging.md#qa-1920--isolated-development-sessions) in Development. Conservare solo prove condivisibili, senza slot o log privati.
- [ ] Nella copia S1, dopo la prova assistita in Editor richiesta da #92, registrare almeno 60 s continui di gioco umano dalla camera di Kael. Controllare `ready → spawn → defeat → exit`, stesso ID fra comparsa e sconfitta. Ripassare il varco. Un solo `exit`, zero viaggi, crediti e scritture. Verificare separatamente il [driver #99](https://github.com/eidolon-game/eidolon-main/pull/99).
- [ ] Per la campagna partire da `/Game/Eidolon/Maps/ValdrisPrologue` con `-EidolonAuthoredCampaign -EidolonSmokeLog -EidolonSmokeProfile=<GUID nuovo di 32 cifre esadecimali>`, senza `-EidolonQA=Minuto`. Giocare commiato, iscrizione, discesa e incontro ordinario. Nessuna assegnazione manuale del cursore.
- [ ] Per la prima visione si propongono tre nuovi giocatori per tipo di input. Tenere nascosta questa mappa ed evitare suggerimenti. Osservare prima direzione, dubbi e ritorni a vuoto a grata, arco, banco, letto e porta. Annotare dove si fermano e cosa interpretano come obiettivo. Ripetere IT/EN, tastiera e controller, anche in muto e a camera stabile.

### Interazioni e scorciatoie

- [ ] A grata chiusa tentare corsa, salto e schivata su entrambi gli stipiti, contro gli angoli e dall’alcova. Una sola uccisione, comparsa fallita o salvataggio fallito devono lasciare grata e collisione chiuse. Liberare lo spawn e ritentare. Dopo i due abbattimenti e C3, passaggio libero in entrambi i sensi, senza incastri o camera oltre la parete.
- [ ] Provare le [interazioni](../../Source/Eidolon/Quest/EidolonFirstDescentInteraction.cpp) a bersaglio visibile, oltre distanza, dietro ostacolo e con obiettivo errato. Distanza 3D massima 180 cm nel piano e 220 cm in città. Il puntatore HUD mostra distanza orizzontale. Provare pressione tenuta, doppio input, pausa, annullamento e salto di scena. Nessun credito doppio o salto di requisito.
- [ ] A–C. Raggiungere subito l’uscita, poi riprovare dopo la sola osservazione. Nessun viaggio fino a C4. Verificare appoggio senza scivolamento, voce indecifrabile, didascalia, profilo dell’arco, recupero di camera e comandi. Seconda interazione distinta, uscita e C5 solo a Valdris.
- [ ] D–H. Registrare luogo e direzione del rientro. Provare porta prima della notte e letto prima del rapporto. Con la regia estesa entrambi restano inattivi. Ripetere il rapporto senza premio, annullare il riposo, controllare che sia ancora notte, poi confermare. Nessuna voce, ombra, musica o oggetto di Noah prima della scena alla porta.
- [ ] I–M. Confrontare porta e panca col commiato. Attacco disabilitato durante l’abbraccio. Tema solo dopo la comparsa visibile. Provare tre letture dello stesso oggetto, l’accesso anticipato al cavallino (ancora nascosto a due prove su tre) e tutti e sei gli ordini dei reperti. Solo tre ispezioni distinte seguite dalla conferma chiudono il capitolo. Controllare testi leggibili, risposte convergenti e ritorno del controllo.

### Ripresa e misura

- [ ] Su copie di prova, provocare sconfitta tra i due Striscianti e ricaricare dopo ciascun checkpoint, inclusa l’interruzione tra le due interazioni di B e durante il viaggio. Indurre un fallimento di scrittura controllato. Confrontare ultimo stato valido, nemici, grata, casa e obiettivo. Ritentare senza duplicare eventi.
- [ ] Solo sulla regia estesa, riaprire lo stesso profilo in un processo nuovo dopo H e I, poi a 1/3, 2/3 e 3/3. Confrontare gli oggetti effettivi con la [tabella di ripresa](#ripresa-a-casa). Salvare L e J, interrompere K prima della conferma, poi negarne la scrittura. In entrambi i casi riprendere dal solo K. Dopo averlo salvato interrompere M. Ritrovare la risposta in sospeso, senza ripetere abbraccio o ispezioni.
- [ ] Chiudere il processo, riaprire lo stesso profilo in un processo nuovo e confrontare `EIDOLON_CHECKPOINT` con `operation=written` e `operation=loaded`, capitolo, cursore e revisione prima di inviare input. A C7 attendere `meet_riven`, nessuna nuova scrittura, abbraccio o ripartenza del tema. Confrontare con [#95](https://github.com/eidolon-game/eidolon-main/issues/95). Registrare separatamente la ripresa alla Gilda e quella dopo Noah.
- [ ] Cronometrare sul video della prima partita senza aiuti. Da A (primo fotogramma a X ≥ 2055 dopo il passaggio regolare) a M (conferma salvata e controllo restituito). Segnare gli intermedi a C5 e C6. Riportare tempo lordo e netto, separando caricamenti, pause, deviazioni e tentativi ripetuti. Tenere dialoghi e letture nel netto. Confrontare mediana e intervallo per input con 300 s. In caso di scarto intervenire su orientamento e ritmo dei dialoghi, senza bloccare il giocatore o troncare le battute.

| Prova / build / input | A–C fino a C5 | D–G fino a C6 | H–M fino a C7 | Lordo / esclusioni / netto | Esito, punto critico e prova |
|---|---|---|---|---|---|
| Stima di regia | 40 s | 105 s | 155 s | — / — / 300 s | Da misurare |
| Partita umana | — | — | — | — | NON ESEGUITA |
