# Eidolon · Mappa della campagna

**Checkpoint 01 · 10 atti · 26 capitoli · 4 finali · 29 quest**

Regia con anticipazioni integrali. Base [`b11d418`](https://github.com/eidolon-game/eidolon-main/commit/b11d418b85cd27a3121c578bbd58a20e4ada7b25) della [PR #111](https://github.com/eidolon-game/eidolon-main/pull/111). Unica differenza rispetto a `main` a `adb3f4b` nel documento dei cinque minuti. Lo stato in fondo fotografa la prima consegna. Per l’avanzamento vedere il [registro di produzione](../Eidolon-Produzione/Stato.md). [#91](https://github.com/eidolon-game/eidolon-main/issues/91) e [#109](https://github.com/eidolon-game/eidolon-main/issues/109) restano separati.

## Come attraversare la campagna

**Trama** · Valdris 01–03 → Abisso 04 → territorio dei Giganti 05–07 → Aetheryon 08–10 → osservatorio e archivi 11–13 → Cuore 14–16 → fazioni 17–19 → Oblio 20–22 → Scala ed Empyrea 23–25 → Origine 26. Il capitolo 06 è collocato dove lo racconta la storia. Il suo obbligo è in discussione.

**Deviazioni** · Panca, martello, gioco, annotazioni e colloqui facoltativi non chiudono da soli una missione. Le tre piste per IV sono separabili dalla via ordinaria. **Esiti** · Dopo 26, I oppure II oppure III. IV appare solo se idoneo. Una scelta salvata conduce esclusivamente al rispettivo epilogo.

**Lettura** · Ogni scheda indica scena d’ingresso, personaggi con Kael, azione, intenzione, possibile deviazione, punto da salvare ed effetto. L’uscita della precedente è l’ingresso della seguente salvo i bivi indicati. Gli ID in fondo provengono dal [registro quest in bozza](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json). La sequenza è di regia. I checkpoint proposti non attestano funzioni già implementate. Il [canone di Eidolon](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md) prevale, i copioni sono in lavorazione. La [distinzione fra eventi e conoscenza](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/lore/discrepancy-timeline.json) protegge le rivelazioni.

## Segmenti con consegna precedente

- **Dal varco a C7** · [#111, passaggi A–M](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md#storyboard), 300 s stimati. Due Striscianti e C3 in campagna. Il minuto S1 isolato termina dopo uno e non scrive progresso. [Riscontro Windows](https://github.com/eidolon-game/eidolon-main/issues/109#issuecomment-7954163294) documentale e modello di ripresa, nessuna partita attestata. Il rapporto e le tre ispezioni restano proposte.
- **Da C7 alla sosta** · [Scheda già consegnata](../Eidolon-C7-Riven.md), 190 s stimati. Un solo incontro cooperativo, due risposte, una conferma. Lettura e prove statiche della base. Copertura di Riven e ripresa per battuta da integrare. **Prima scheda nuova** subito dopo `ch_03_sc_006`, con `chapter_3_riven_spoken` salvato.
- I [19 storyboard di scena del primo atto](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/art/animation/first_descent_shots.json) offrono tempi elastici. Per i capitoli successivi le inquadrature saranno proposte di regia. [Percorso tecnico 04–26](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L185-L293) e [prove storiche fuori motore](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/handoff/08-campaign-route.md#L23-L41) sono riferimenti distinti dalla messa in scena.

## Atto I – Il bambino che non esisteva

### 01 · La città senza orizzonte

**Valdris · fucina, tavola e piazza. Darius, Elara, Lyra e amici.** Sentirsi a casa e capire perché l’orizzonte è invisibile. Dall’alba seguire i martelli, osservare i quattro posti, salutare i tre familiari e raggiungere il banco.

**Ripresa e conseguenze** · Martello facoltativo. Fissare famiglia e saluti distinti prima dell’iscrizione. Nessun oggetto di Noah. → 02

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L75-L104) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-01.md) · [mq_01](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L5) · `meet_family`

### 02 · La prima discesa

**Gilda, Abisso 1, dormitorio e casa Veyr. Addetto, reclute, famiglia.** Passare dalla fiducia al dubbio. Iscriversi, scendere da soli, battere i due Striscianti, osservare l’anomalia, risalire, fare rapporto, dormire e riconoscere tre prove discordanti davanti a Noah.

**Ripresa e conseguenze** · C3 dopo l’incontro, C4 anomalia, C5 ritorno, C6 notte, C7 conferma. Due risposte convergono. Inserto e riprese domestiche proposti in #111. → 03

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L105-L138) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-02.md) · [mq_02](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L56) · `guild_register` → `abyss_floor_1` → `tutorial_monster_defeated` → `first_anomaly` → `surface_return` → `dormitory_night` → `noah_reveal`

### 03 · Il peso dei ricordi

**Valdris e Abisso. Noah, Riven, Aiden, Selene, Nyra, Theron, Iris e veterani.** Da C7 salutare Noah, combattere con Riven e confidarsi. Dopo la sosta rientrare, conoscere il gruppo nelle discese, tornare da Noah e cercare consiglio. Scoprire che parlare col Maestro può essere rischioso.

**Ripresa e conseguenze** · Salvare il colloquio una volta. Conservare incontri distinti, promessa e avvertimento. Gioco con la spada rinviabile. Formazione e passaggio al giorno successivo da allineare. → 04

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L139-L168) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-03.md) · [mq_03](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L139) · `riven_conversation` → `companion_formation`

## Atto II – I cento livelli dell'Abisso

### 04 · Il centesimo livello

**Abisso 1–100 e ufficio a Valdris. Selene, Riven, Custode, Aldren.** Riconoscere il controllo della Gilda. Dal primo piano già superato attraversare dieci biomi, confrontare marchi, statua al 70 e voce al 90. Vincere al 100, ispezionare la porta e interrogare Aldren.

**Ripresa e conseguenze** · Ripresa per piano e decine. Annotazione facoltativa, scoperta necessaria. Dopo cardini e udienza ottenere il Sigillo dell’Egida. Si apre la prima cinta. → 05

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L169-L243) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-02/chapter-04.md) · [mq_04](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L197) · `abyss_floor_100` → `guardian_defeated` → `aegis_sigil_received`

## Atto III – Oltre la prima cinta

### 05 · Il territorio dei Giganti

**Porta e pianura. Aiden, Theron e catturatori.** Vedere per la prima volta l’orizzonte. Mostrare il Sigillo, seguire tracce, battere un Gigante e assistere alla cattura dei mostri emersi.

**Ripresa e conseguenze** · Conservare il primo abbattimento e la cattura separatamente. Una sola uccisione su cento. → 06

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L244-L277) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-03/chapter-05.md) · [mq_05](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L260) · `giant_defeated` → `monster_capture_witnessed`

### 06 · La famiglia dimenticata

**Campo oltre le mura. Edran, Kael.** Riconoscere un’esperienza simile alla propria. Dal campo ascoltare la vicenda della famiglia, chiedere il nome del fenomeno, esaminare le cancellature e decidere come rispondere.

**Ripresa e conseguenze** · I due toni permettono il diario. Salvare colloquio e consegna distinti. Vincolo per 07 e legame con le memorie da decidere. → 07

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L278-L305) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-03/chapter-06.md) · [mq_06](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L318) · `edran_conversation` → `edran_diary_received`

### 07 · La seconda cinta muraria

**Territorio dei Giganti e bastione esterno. Aiden, Lucien.** Capire quanto è piccola Valdris. Portare il totale a cento, orientarsi sul bastione e ascoltare Lucien.

**Ripresa e conseguenze** · Salvare ogni abbattimento valido, poi il Sigillo dell’Orizzonte. Accesso continentale, senza anticipare il cielo. → 08

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L306-L325) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-03/chapter-07.md) · [mq_07](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L375) · `hundred_giants_verified` → `horizon_sigil_received`

## Atto IV – Il mondo dei Titani

### 08 · Aetheryon

**Crocevia di Aetheryon. Convoglio, messaggeri, Theron, Selene e Iris.** Scegliere una direzione oltre la cinta. Consultare insegne, distinguere le sei mete oltre Valdris, confermare una rotta e viaggiare.

**Ripresa e conseguenze** · Conservare mete distinte e viaggio scelto. Ordine libero. Quante visite richiedere prima della convocazione è aperto. → 09

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L326-L375) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-08.md) · [mq_08](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L433) · `aetheryon_discovered`

### 09 · Il ciclo dei mostri

**Regione minacciata e campo. Comandante, Theron, Aiden.** Sentire il peso della difesa. Rispondere alla convocazione, affrontare il Titano, poi i Giganti e riconoscere il lavoro dei catturatori.

**Ripresa e conseguenze** · Separare vittoria, frammenti, danni e soccorsi. Ricostruzione locale possibile. Esito negativo e requisito di vittoria da conciliare. → 10

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L376-L397) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-09.md) · [mq_09](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L485) · `titan_defeated` → `emerging_giants_resolved`

### 10 · La prima città caduta

**Vareth, campo e pianura. Bambina e guardia.** Dubitare della mappa. Arrivare tardi, trovare e scortare la bambina, promettere aiuto, verificare il registro e tornare allo stesso punto.

**Ripresa e conseguenze** · Salvare soccorso prima del mattino. Conservare la promessa, cancellare la città corrente una sola volta e scrivere il diario. → 11

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L398-L427) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-10.md) · [mq_10](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L543) · `vareth_survivor_rescued` → `vareth_erasure_witnessed`

## Atto V – Gli dei sopra le nuvole

### 11 · La caduta dal cielo

**Osservatorio sopra le nuvole, rientro ad Aureth. Ricercatori e comandante.** Alzare lo sguardo. Accettare la convocazione riservata, salire, seguire la misura, osservare il Titano e le figure alate. Confrontare il rapporto con ciò che si è visto.

**Ripresa e conseguenze** · Conservare osservazione e rientro. Contestare la versione ufficiale è facoltativo. Nessuna spiegazione del Cuore. → 12

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L428-L465) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-11.md) · [mq_11](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L601) · `celestial_fracture_witnessed`

### 12 · Il Concilio Celeste

**Elyndor, archivio e cronache. Iris e Selene.** Capire cosa manca. Dopo il rapporto leggere le sette invocazioni e confrontare i testi anteriori alle mura con le copie moderne.

**Ripresa e conseguenze** · Salvare nomi distinti, Empyrea e confronto completato. Rimane il sospetto di una cancellazione. → 13

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L466-L495) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-12.md) · [mq_12](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L654) · `seven_gods_researched`

### 13 · I sette traditori

**Aureth, archivi riservati. Selene e Iris.** Passare dal sospetto alla prova. Seguendo le compagne entrare, datare il documento, riconoscere Aldren e Lucien dalle firme ed estrarre le prove.

**Ripresa e conseguenze** · Riprendere all’accesso o dal documento acquisito. Uscita in sicurezza con prova conservata. Nessun dettaglio sul funzionamento del Cuore. → 14

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L496-L519) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-13.md) · [mq_13](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L707) · `founders_archive_read`

## Atto VI – La guerra della memoria

### 14 · La vera origine della Gilda

**Aureth, testimonianza dei fondatori. Aldren.** Capire perché l’umanità si difese. Presentare il documento e seguire il racconto fino al furto del Cuore, alle mura e alla risposta divina.

**Ripresa e conseguenze** · Registrare la testimonianza come racconto di Aldren. Ritornare alla domanda sul costo della protezione. → 15

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L520-L551) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-06/chapter-14.md) · [mq_14](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L760) · `heart_theft_discovered`

### 15 · Il prezzo della sopravvivenza

**Camera di contenimento e colloquio riservato. Selene e Aldren.** Collegare la prima anomalia al Cuore danneggiato. Confrontare marchi, registri e riscritture. Chiedere perché alcuni ricordano ancora.

**Ripresa e conseguenze** · Conservare le prove e la scoperta della resistenza degli Eidolon. L’origine personale di Noah resta da chiarire. → 16

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L552-L585) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-06/chapter-15.md) · [mq_15](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L813) · `eidolon_truth_discovered`

### 16 · Il fratello impossibile

**Mercato, archivio e casa di Valdris. Noah e Selene.** Proteggere il fratello. Condividere un frutto, confrontare le date, ricostruire il ripristino di Valdris e raccontare una storia a Noah.

**Ripresa e conseguenze** · Salvare scoperta e serata, mantenendo la famiglia attuale. Nessuna nuova mutazione quando Kael ne scopre la causa. → 17

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L586-L623) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-06/chapter-16.md) · [mq_16](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L865) · `noah_origin_discovered`

## Atto VII – La frattura dell'umanità

### 17 · La Gilda si divide

**Aureth e campo. Aldren e i sei compagni.** Capire perché gli amici possono dividersi. Ascoltare le tre posizioni, rispondere, parlare con i presenti e valutare a chi chiedere sostegno.

**Ripresa e conseguenze** · Conservare posizioni ascoltate e sostegno effettivo. Conversazioni private condizionali. Nessun finale bloccato dall’opinione espressa. → 18

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L624-L657) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-07/chapter-17.md) · [mq_17](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L918) · `faction_division_witnessed`

### 18 · Il primo dio

**Frattura e visione. Nhalor.** Incontrare un dio disposto a parlare. Tenere le distanze o abbassare l’arma. Seguire il ciclo di energia fra Titani, Giganti, mostri e difese.

**Ripresa e conseguenze** · Salvare rivelazione e conclusione della visione. Comprendere perché le città attirano altri Titani. → 19

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L658-L691) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-07/chapter-18.md) · [mq_18](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L971) · `nhalor_revelation`

### 19 · Il ritorno dei dimenticati

**Regione alterata e rovine riemerse. Selene e bambina di Vareth.** Riconoscere la bambina prima che parli. Confrontare la strada con la mappa, raccogliere testimonianze, ritrovare chi si credeva perduto.

**Ripresa e conseguenze** · Salvare riconoscimento e nome dell’Oblio. Vareth resta assente. Si apre la pista delle memorie. → 20

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L692-L721) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-07/chapter-19.md) · [mq_19](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1024) · `vareth_survivor_reunited`

## Atto VIII – Il terzo mondo

### 20 · L'Oblio

**Frattura e Oblio. Selene e abitanti.** Entrare con un punto di ritorno. Esplorare città alternative e ascoltare vite separate dalla storia attuale.

**Ripresa e conseguenze** · Fissare lato della frattura e testimonianza. L’aiuto agli Eidolon segue un percorso separato. → 21

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L722-L759) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-08/chapter-20.md) · [mq_20](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1077) · `oblivion_entered`

### 21 · La famiglia che avrebbe dovuto avere

**Casa alternativa dei Veyr. Elara e tracce della famiglia.** Capire che tornare indietro avrebbe un costo. Accettare l’abbraccio della madre che ha perso Kael, restare, poi tornare alla soglia.

**Ripresa e conseguenze** · Salvare l’incontro nel suo mondo. Non sostituire la famiglia di provenienza. → 22

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L760-L785) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-08/chapter-21.md) · [mq_21](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1129) · `alternate_family_met`

### 22 · La scomparsa di Noah

**Valdris corrente e deserta nell’Oblio. Elara, Lyra e Noah.** Credere alla propria memoria. Verificare il ripostiglio, parlare alla famiglia, riattraversare la frattura, cercare Noah e fermarsi con lui.

**Ripresa e conseguenze** · Scomparsa, passaggio, ritrovamento e sicurezza separati. Noah resta nell’Oblio. Raccordo protetto verso Aureth da confermare. → 23

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L786-L823) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-08/chapter-22.md) · [mq_22](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1182) · `noah_erasure_witnessed` → `noah_found_in_oblivion`

## Atto IX – L'ascesa al cielo

### 23 · L'ultimo dungeon

**Aureth e Scala dell’Eternità. Fondatori, Riven se previsto.** Rovesciare il viaggio iniziale. Affrontare i custodi delle chiavi, aprire la torre e salire cento piani di prove sulle sette leggi.

**Ripresa e conseguenze** · Conservare chiavi ottenute, apertura, piano e parti concluse. Possibile opposizione di Riven. In cima accesso a Empyrea. → 24

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L824-L859) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-23.md) · [mq_23](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1240) · `founder_keys_obtained` → `stair_floor_100`

### 24 · La verità sulla creazione

**Empyrea e via all’Origine. Elyria, Aurelion.** Distinguere custodia e dominio. Esaminare la testimonianza di Elyria, seguire il passaggio fino all’opposizione di Aurelion.

**Ripresa e conseguenze** · Registrare la rivelazione. Tenere distinta la verifica segreta. Accesso ancora conteso. → 25

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L860-L887) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-24.md) · [mq_24](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1297) · `origin_truth_discovered`

### 25 · La guerra degli dei

**Empyrea e città sotto attacco. Aurelion, divinità e alleati disponibili.** Vedere il costo delle alleanze. Ricevere rapporti, coordinare l’aiuto e aprirsi la strada con negoziazione, privazione dei poteri o lotta secondo l’incontro.

**Ripresa e conseguenze** · Conservare esiti di città, compagni e divinità senza ricalcolarli. Strada libera verso l’Origine. → 26

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L888-L911) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-25.md) · [mq_25](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1350) · `divine_war_resolved`

## Atto X – Il diritto di esistere

### 26 · Aurelion, il Dio dell'Ordine

**Soglia dell’Origine e cinque realtà. Aurelion e Kael.** Rifiutare l’offerta, combattere attraverso cinque luoghi, vincere e raggiungere l’Origine. Scegliere chi avrà il potere di decidere.

**Ripresa e conseguenze** · Checkpoint dopo il boss prima della scelta. Annullamento libero, poi un solo esito confermato. → I, II, III o IV se idoneo

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L912-L965) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-10/chapter-26.md) · [mq_26](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1402) · `aurelion_defeated` → `origin_reached`

## Esiti esclusivi · dopo la conferma all’Origine

### I · Il nuovo custode

**Origine, Valdris, secoli dopo e casa sconosciuta. Kael, Noah, supplice e giovane avventuriero.** Assorbire il Cuore. Passare dalla gioia del ritorno di Noah al peso di decidere fra due città e riconoscere la scena della porta.

**Ripresa e conseguenze** · Città ripristinate, potere a Kael, ciclo riaperto. Riprendere il solo epilogo I fino ai titoli.

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L966-L983) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/endings/ending-01.md) · [custodian](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1567) · `mq_26`

### II · Il ritorno all'origine

**Origine e tavola Veyr. Kael, Darius, Elara e Lyra.** Restituire il Cuore. Avvicinarsi alla sedia vuota, sedersi e percepire il prezzo del ripristino.

**Ripresa e conseguenze** · Titani fermati. Noah e le altre vite dovute alle alterazioni scompaiono. Riprendere il solo epilogo II fino ai titoli.

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L984-L1002) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/endings/ending-02.md) · [origin](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1573) · `mq_26`

### III · L'eternità della Gilda

**Aureth e Valdris. Kael, cittadina, Noah ed Eidolon.** Restituire il Cuore alla Gilda. Assumere il comando, rendere pubblici i rischi, tornare da Noah e aprire il registro.

**Ripresa e conseguenze** · Restano mura, dungeon e Discrepanze. La verità è pubblica. Riprendere il solo epilogo III fino ai titoli.

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L1003-L1020) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/endings/ending-03.md) · [guild](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1579) · `mq_26`

### IV · Il mondo senza padroni

**Origine e Valdris anni dopo. Kael mortale e famiglia.** Dopo tutte le verifiche rendere permanenti le vite escluse, aprire passaggi stabili, rinunciare al dominio e rispondere a Noah cresciuto.

**Ripresa e conseguenze** · Le vite coesistono senza sostituzione. Porte aperte, nessun lasciapassare, cielo pacificato. Riprendere il solo epilogo IV fino ai titoli.

[Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L1021-L1064) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/endings/ending-04.md) · [freedom](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1585) · `mq_26` + `mem_lost` + `sq_eidolon_aid` + `sec_origin`

## Tre piste per il finale IV

- **[mem_lost](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1460)** · Dopo `mq_19` secondo il registro. Ritrovare e verificare memorie perdute. Il diario di Edran può orientare la ricerca. Equipararlo al completamento rimane una scelta aperta. Ripresa alla prima prova mancante. `lost_memories_recovered` → `lost_memories`.
- **[sq_eidolon_aid](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1495)** · Dopo `mq_20` secondo il registro. Accogliere una richiesta nell’Oblio, raggiungere il riferimento e confermare l’aiuto effettivo. Il solo ingresso non basta. Ripresa alla prima prova mancante. `eidolon_aid_verified` → `eidolon_aid`.
- **[sec_origin](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1530)** · Dopo `mq_24` secondo il registro. Riconsiderare le prove di Elyria e distinguere funzione del Cuore e autorità dell’Origine. Prova e criteri esatti restano da approvare. Ripresa alla prima prova mancante. `origin_truth_verified` → `origin_truth`.

Conservare ciascuna prova una volta sola. Prima della conferma finale si può tornare sulle piste incomplete dalle mappe di capitolo. Nella Scala il percorso tecnico le sospende. Nessun recupero dopo la decisione irrevocabile.

## Decisioni aperte · nessuna modifica al canone

- **1,2** · Il compleanno e i saluti sono raccontati nel capitolo 2, anticipati dal copione e da meet_family nel primo. Il registro elenca Darius ed Elara e omette Lyra. Il funzionario non ha nome nel copione, mq_02 cita Aldren. **Decisione** · Regia e Quest confermino una sola mattina, tre saluti e tempi della presentazione degli amici e di Aldren. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L75-L104) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-01.md) · [mq_01](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L5) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L105-L138) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-02.md) · [mq_02](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L56)
- **2,3** · La descrizione e il saluto di mq_03 tornano su Noah. Il capitolo 2 ha già concluso la rivelazione. Il gioco accredita alla porta, #111 dopo le prove. Il prototipo passa da Riven all’avvertimento e al capitolo 4. Il copione include compagni e famiglia. **Decisione** · Regia e Sviluppo chiariscano collocazione delle visite e criterio di companion_formation prima di imporre requisiti aggiuntivi. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L105-L138) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-02.md) · [mq_02](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L56) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L139-L168) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-03.md) · [mq_03](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L139)
- **4** · mq_04_line_1 attribuisce «Ricorda» al Custode. Storia e copione collocano il mostro parlante al 90 e il Custode al 100. L’ispezione dei cardini è nel copione, assente dai tre obiettivi. **Decisione** · Quest e Audio verifichino speaker, innesco e porta prima di associare una voce o un premio. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L169-L243) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-02/chapter-04.md) · [mq_04](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L197)
- **6,7** · Nella storia Edran è una missione secondaria. mq_07 dipende da mq_06, principale. Il prototipo consente di ripassare dal campo senza aver preso il diario. **Decisione** · Direzione e Quest decidano se il diario condiziona la seconda cinta. Provare entrambe le letture. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L278-L305) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-03/chapter-06.md) · [mq_06](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L318) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L306-L325) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-03/chapter-07.md) · [mq_07](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L375)
- **8** · La rotta scelta chiude la scena del crocevia. Il codice enumera sei destinazioni oltre Valdris e il registro chiede una scoperta. **Decisione** · Quest distingua mappa, selezione e visite necessarie. Non imporre sei viaggi per deduzione. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L326-L375) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-08.md) · [mq_08](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L433)
- **9** · Il copione ammette danni e ricostruzione anche dopo fallimento locale. Il registro chiede vittoria e Giganti risolti. Due Giganti sono una quantità del prototipo. **Decisione** · Quest definisca la riprova che conserva i danni e il punto di completamento. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L376-L397) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-09.md) · [mq_09](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L485)
- **10,19** · Il gioco applica la mutazione di Vareth avanzando capitolo. Il copione ne mostra gli effetti già al risveglio del 10. Il ritorno della bambina non ricrea la città. **Decisione** · Sviluppo e Regia fissino la scrittura che rende coerenti registro, carta, paesaggio e memoria. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L398-L427) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-10.md) · [mq_10](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L543) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L692-L721) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-07/chapter-19.md) · [mq_19](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1024)
- **11,12** · La storia attribuisce agli dei l’invio dei Titani. Il copione al capitolo 11 mostra figure e parla di sospetto. Non è indicata una soglia di rango esatta. **Decisione** · Direzione confermi il grado di certezza del diario e il requisito della convocazione. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L428-L465) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-11.md) · [mq_11](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L601) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L466-L495) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-12.md) · [mq_12](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L654)
- **17,25** · Gli orientamenti dei sei amici e la sopravvivenza dipendono dai legami. La prova tecnica sceglie un solo sostegno fra Riven, Iris e Selene e propone un combattimento. **Decisione** · Quest e Regia definiscano disponibilità, eventuali opposizioni ed esiti negoziabili senza dedurre morti da assenze. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L624-L657) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-07/chapter-17.md) · [mq_17](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L918) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L888-L911) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-25.md) · [mq_25](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1350)
- **22,23** · Il ricongiungimento è distinto dal trasferimento. La sicurezza di Noah durante la partenza è da raccordare. Due chiavi e la sequenza tecnica delle prove sono provvisorie. **Decisione** · Regia e Sviluppo concordino l’ellissi sicura, i confronti e le chiavi. Nessun custode di Noah inventato. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L786-L823) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-08/chapter-22.md) · [mq_22](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1182) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L824-L859) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-23.md) · [mq_23](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1240)
- **24,26** · Il testo separa comprensione dell’Origine e requisiti segreti. Il codice usa tre flag e il percorso può legarli a diario, aiuto e avanzamento. Il registro richiede mq_26 e tre quest. Il numero di capitolo non prova la verifica. **Decisione** · Direzione e Quest convalidino azioni e prove di idoneità, distinguendo origin_reached dalla selezione del finale. [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L860-L887) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-24.md) · [mq_24](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1297) · [Storia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L912-L965) · [Copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-10/chapter-26.md) · [mq_26](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1402)

Riscontri incrociati con [riconciliazione narrativa](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/lore/cycle02-reconciliation.md), [dati caricati dal gioco](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/campaign.json), [azioni della campagna](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L185-L293) e [controllo finali](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/EidolonCampaignSubsystem.cpp#L902-L913). Non usare i dialoghi marcati `legacy_unapproved` per sostituire le battute del copione.

## Stato alla pubblicazione dell’indice

Mappa completa. **REGIA PRONTA** per i due riferimenti già consegnati. **DA DEFINIRE** per i nuovi approfondimenti. **DA VERIFICARE IN UNREAL** per la resa in partita dell’intero percorso. Primo lavoro di dettaglio previsto dopo Riven.
