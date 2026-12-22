# Due percorsi da cento piani

Usare le colonne in coppia solo per cercare un numero. L’Abisso si discende tra l’inizio e il capitolo 4. La Scala si sale al 23. Non esiste un collegamento laterale fra i due. Le voci tecniche descrivono ciò che controllare sul profilo di prova. Per ritmo, regia, morte e ritorno vedere [B02](B02.md) e [B09](B09.md).

## Come verificare una riga

- **Discesa** · [Primo piano](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/scripts/create_first_descent_floor.py#L17), [regole di avanzamento](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Dungeons/EidolonAbyssProgression.h#L125), [generatore 22–100](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/scripts/create_route_abyss.py#L10) e [avversari provvisori](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonRouteAbyssGameMode.cpp#L32-L64). Il nome nella colonna di studio rimanda alla rispettiva bozza. “Dati” apre la descrizione del piano 1–21 con le coordinate quando disponibili. Fino al 60 i nomi e le soluzioni delle bozze possono divergere dai dati. Oltre il 60 si cita soltanto il bioma. I pacchetti previsti non certificano la presenza della mappa su Windows.
- **Salita** · Per ogni [prova](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L109-L156) i numeri indicano le stazioni del prototipo. Le frecce impongono ordine. Il segno + ammette entrambi gli ordini. Ogni decina sostituisce la legge ordinaria con un boss. Dichiarare `route_trial` solo all’ultimo passaggio con il numero del piano esatto. Le stazioni intermedie restano distinte grazie a `route_mark_<piano>_first` e, dove previsto, `_second`. I ruoli della prova non fissano i nomi di nuovi personaggi.
- **Ripresa** · Per un piano N non concluso verificare N−1 come ultimo completato e ingresso sicuro a N. Al primo usare il profilo dopo la registrazione o l’apertura della Scala. Dopo conferma viaggiare verso N+1, se il viaggio fallisce ritentare soltanto la destinazione. Al 100 le uscite divergono. Dall’Abisso si torna a Valdris per la porta della Gilda. Dalla Scala si conclude il 23 verso Empyrea. Alla prima discesa rispettare il rientro, il rapporto e la sosta con Riven prima di proseguire.
- **Eccezioni da confrontare** · Al 2 la bozza consente di eludere la Zecca e usare la maniglia, i dati richiedono una sconfitta. Al 18 distinguere i due fermi. Al 70 distinguere la leva tecnica dalla scoperta della statua. Al 90 controllare separatamente ultima parola e completamento. Nei tratti di quiete definiti da una bozza dopo il 21 il prototipo può comunque richiedere un avversario. Segnalare le differenze a Qualità senza convertire automaticamente la bozza in requisito.

## 001–010 · Catacombe

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor001` | [Prima prova](B16.md) | Due Striscianti → C3 → [#111](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md#storyboard) · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_001_authored.json) | `StairFloor001` | Tempo · 1 → 4 |
| `AbyssFloor002` | [Nicchie basse](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L9) | Zecca d’ossario sconfitta · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_002_authored.json) | `StairFloor002` | Memoria · 4 → 1 → 4 |
| `AbyssFloor003` | [Galleria degli architravi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L10) | Mantide e leva · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_003_authored.json) | `StairFloor003` | Vita · celeste in 0 |
| `AbyssFloor004` | [Canali di scolo](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L11) | Paratoie · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_004_authored.json) | `StairFloor004` | Morte · Titano in 0 |
| `AbyssFloor005` | [Portico spezzato](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L12) | Fermo del portico · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_005_authored.json) | `StairFloor005` | Materia · 1 + 4 → 3 |
| `AbyssFloor006` | [Ambulacro a doppio anello](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L13) | Contrappeso · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_006_authored.json) | `StairFloor006` | Volontà · 1 oppure 4 |
| `AbyssFloor007` | [Sala dei pilastri](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L14) | Specchi allineati · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_007_authored.json) | `StairFloor007` | Destino · 2 |
| `AbyssFloor008` | [Volta del contrappeso](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L15) | Argano · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_008_authored.json) | `StairFloor008` | Tempo · 2 → 3 |
| `AbyssFloor009` | [Bivio delle urne](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L16) | Fermo del ramo scelto · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_009_authored.json) | `StairFloor009` | Memoria · 3 → 2 → 3 |
| `AbyssFloor010` | [Anticamera delle radici](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md#L17) | Rootclaw sconfitto · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_010_authored.json) | `StairFloor010` | Boss in 0 |

## 011–020 · Foresta Sepolta

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor011` | [Soglia della Foresta Sepolta](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L11) | Forest Stalker sconfitto · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_011_authored.json) | `StairFloor011` | Morte · Titano in 0 |
| `AbyssFloor012` | [Radura obliqua](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L12) | Attraversamento · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_012_authored.json) | `StairFloor012` | Materia · 1 + 4 → 3 |
| `AbyssFloor013` | [Terrazze dei rami](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L13) | Sblocco della scala · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_013_authored.json) | `StairFloor013` | Volontà · 1 oppure 4 |
| `AbyssFloor014` | [Bacino delle felci](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L14) | Deflusso del bacino · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_014_authored.json) | `StairFloor014` | Destino · 3 |
| `AbyssFloor015` | [Piastre nel tronco](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L15) | Perno nel tronco · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_015_authored.json) | `StairFloor015` | Tempo · 3 → 2 |
| `AbyssFloor016` | [Canale delle radichette](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L16) | Contrappeso delle radichette · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_016_authored.json) | `StairFloor016` | Memoria · 2 → 3 → 2 |
| `AbyssFloor017` | [Tronchi sospesi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L17) | Ponte allineato · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_017_authored.json) | `StairFloor017` | Vita · celeste in 0 |
| `AbyssFloor018` | [Doppia radura](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L18) | Doppio fermo · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_018_authored.json) | `StairFloor018` | Morte · Titano in 0 |
| `AbyssFloor019` | [Belvedere della vena](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L19) | Attraversamento · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_019_authored.json) | `StairFloor019` | Materia · 1 + 4 → 3 |
| `AbyssFloor020` | [Radici nella faglia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-buried-forest-plan.md#L20) | Riftroot sconfitto · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_020_authored.json) | `StairFloor020` | Boss in 0 |

## 021–030 · Miniere Perdute

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor021` | [Soglia di cava](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L22) | Fermo della cava · [dati](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_021_authored.json) | `StairFloor021` | Destino · 4 |
| `AbyssFloor022` | [Bivio dei binari](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L23) | Incontro provvisorio | `StairFloor022` | Tempo · 4 → 1 |
| `AbyssFloor023` | [Pozzo di servizio](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L24) | Incontro provvisorio | `StairFloor023` | Memoria · 1 → 4 → 1 |
| `AbyssFloor024` | [Sezione di cernita](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L25) | Incontro provvisorio | `StairFloor024` | Vita · celeste in 0 |
| `AbyssFloor025` | [Galleria dei sostegni](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L26) | Incontro provvisorio | `StairFloor025` | Morte · Titano in 0 |
| `AbyssFloor026` | [Cava a gradoni](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L27) | Incontro provvisorio | `StairFloor026` | Materia · 1 + 4 → 3 |
| `AbyssFloor027` | [Condotto dei detriti](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L28) | Incontro provvisorio | `StairFloor027` | Volontà · 1 oppure 4 |
| `AbyssFloor028` | [Incrocio delle pompe](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L29) | Incontro provvisorio | `StairFloor028` | Destino · 1 |
| `AbyssFloor029` | [Belvedere del livello d'acqua](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L30) | Incontro provvisorio | `StairFloor029` | Tempo · 1 → 4 |
| `AbyssFloor030` | [Sala della vena spezzata](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-lost-mines-plan.md#L31) | Boss provvisorio | `StairFloor030` | Boss in 0 |

## 031–040 · Regno Sommerso

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor031` | [Portico dell'approdo](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L17) | Incontro provvisorio | `StairFloor031` | Vita · celeste in 0 |
| `AbyssFloor032` | [Strada dei balconi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L18) | Incontro provvisorio | `StairFloor032` | Morte · Titano in 0 |
| `AbyssFloor033` | [Corte delle cisterne](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L19) | Incontro provvisorio | `StairFloor033` | Materia · 1 + 4 → 3 |
| `AbyssFloor034` | [Archivio dei lucernari](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L20) | Incontro provvisorio | `StairFloor034` | Volontà · 1 oppure 4 |
| `AbyssFloor035` | [Ponte a gradoni](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L21) | Incontro provvisorio | `StairFloor035` | Destino · 2 |
| `AbyssFloor036` | [Conca delle volte](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L22) | Incontro provvisorio | `StairFloor036` | Tempo · 2 → 3 |
| `AbyssFloor037` | [Piazza delle chiuse](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L23) | Incontro provvisorio | `StairFloor037` | Memoria · 3 → 2 → 3 |
| `AbyssFloor038` | [Sala delle terrazze](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L24) | Incontro provvisorio | `StairFloor038` | Vita · celeste in 0 |
| `AbyssFloor039` | [Scala del riflesso](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L25) | Incontro provvisorio | `StairFloor039` | Morte · Titano in 0 |
| `AbyssFloor040` | [Aula degli archi bassi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-sunken-kingdom-plan.md#L26) | Boss provvisorio | `StairFloor040` | Boss in 0 |

## 041–050 · Terre di Cristallo

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor041` | [Gradini della vena](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L17) | Incontro provvisorio | `StairFloor041` | Volontà · 1 oppure 4 |
| `AbyssFloor042` | [Colonnato scisso](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L18) | Incontro provvisorio | `StairFloor042` | Destino · 3 |
| `AbyssFloor043` | [Pozzo degli echi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L19) | Incontro provvisorio | `StairFloor043` | Tempo · 3 → 2 |
| `AbyssFloor044` | [Sala delle lastre](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L20) | Incontro provvisorio | `StairFloor044` | Memoria · 2 → 3 → 2 |
| `AbyssFloor045` | [Terrazza senza luce](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L21) | Incontro provvisorio | `StairFloor045` | Vita · celeste in 0 |
| `AbyssFloor046` | [Cave del prisma](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L22) | Incontro provvisorio | `StairFloor046` | Morte · Titano in 0 |
| `AbyssFloor047` | [Ponte delle nervature](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L23) | Incontro provvisorio | `StairFloor047` | Materia · 1 + 4 → 3 |
| `AbyssFloor048` | [Camera delle fenditure](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L24) | Incontro provvisorio | `StairFloor048` | Volontà · 1 oppure 4 |
| `AbyssFloor049` | [Soglia delle lastre spente](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L25) | Incontro provvisorio | `StairFloor049` | Destino · 4 |
| `AbyssFloor050` | [Cavità dell'ultima vena](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-crystal-lands-plan.md#L26) | Boss provvisorio | `StairFloor050` | Boss in 0 |

## 051–060 · Necropoli

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor051` | [Vestibolo dei loculi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L15) | Incontro provvisorio | `StairFloor051` | Memoria · 1 → 4 → 1 |
| `AbyssFloor052` | [Corte delle stele](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L16) | Incontro provvisorio | `StairFloor052` | Vita · celeste in 0 |
| `AbyssFloor053` | [Anello dei sarcofagi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L17) | Incontro provvisorio | `StairFloor053` | Morte · Titano in 0 |
| `AbyssFloor054` | [Galleria dei basamenti](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L18) | Incontro provvisorio | `StairFloor054` | Materia · 1 + 4 → 3 |
| `AbyssFloor055` | [Balconata delle volte](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L19) | Incontro provvisorio | `StairFloor055` | Volontà · 1 oppure 4 |
| `AbyssFloor056` | [Cappelle accostate](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L20) | Incontro provvisorio | `StairFloor056` | Destino · 1 |
| `AbyssFloor057` | [Ponte dei pilastri](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L21) | Incontro provvisorio | `StairFloor057` | Tempo · 1 → 4 |
| `AbyssFloor058` | [Camera delle grate](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L22) | Incontro provvisorio | `StairFloor058` | Memoria · 4 → 1 → 4 |
| `AbyssFloor059` | [Soglia dell'aria calda](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L23) | Incontro provvisorio | `StairFloor059` | Vita · celeste in 0 |
| `AbyssFloor060` | [Cortile dell'ultima lastra](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-necropolis-plan.md#L24) | Boss provvisorio | `StairFloor060` | Boss in 0 |

## 061–070 · Fucine Infernali

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor061` | Bioma della fascia | Incontro provvisorio | `StairFloor061` | Materia · 1 + 4 → 3 |
| `AbyssFloor062` | Bioma della fascia | Incontro provvisorio | `StairFloor062` | Volontà · 1 oppure 4 |
| `AbyssFloor063` | Bioma della fascia | Incontro provvisorio | `StairFloor063` | Destino · 2 |
| `AbyssFloor064` | Bioma della fascia | Incontro provvisorio | `StairFloor064` | Tempo · 2 → 3 |
| `AbyssFloor065` | Bioma della fascia | Incontro provvisorio | `StairFloor065` | Memoria · 3 → 2 → 3 |
| `AbyssFloor066` | Bioma della fascia | Incontro provvisorio | `StairFloor066` | Vita · celeste in 0 |
| `AbyssFloor067` | Bioma della fascia | Incontro provvisorio | `StairFloor067` | Morte · Titano in 0 |
| `AbyssFloor068` | Bioma della fascia | Incontro provvisorio | `StairFloor068` | Materia · 1 + 4 → 3 |
| `AbyssFloor069` | Bioma della fascia | Incontro provvisorio | `StairFloor069` | Volontà · 1 oppure 4 |
| `AbyssFloor070` | Bioma della fascia | Boss e leva | `StairFloor070` | Boss in 0 |

## 071–080 · Cittadella Inversa

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor071` | Bioma della fascia | Incontro provvisorio | `StairFloor071` | Tempo · 3 → 2 |
| `AbyssFloor072` | Bioma della fascia | Incontro provvisorio | `StairFloor072` | Memoria · 2 → 3 → 2 |
| `AbyssFloor073` | Bioma della fascia | Incontro provvisorio | `StairFloor073` | Vita · celeste in 0 |
| `AbyssFloor074` | Bioma della fascia | Incontro provvisorio | `StairFloor074` | Morte · Titano in 0 |
| `AbyssFloor075` | Bioma della fascia | Incontro provvisorio | `StairFloor075` | Materia · 1 + 4 → 3 |
| `AbyssFloor076` | Bioma della fascia | Incontro provvisorio | `StairFloor076` | Volontà · 1 oppure 4 |
| `AbyssFloor077` | Bioma della fascia | Incontro provvisorio | `StairFloor077` | Destino · 4 |
| `AbyssFloor078` | Bioma della fascia | Incontro provvisorio | `StairFloor078` | Tempo · 4 → 1 |
| `AbyssFloor079` | Bioma della fascia | Incontro provvisorio | `StairFloor079` | Memoria · 1 → 4 → 1 |
| `AbyssFloor080` | Bioma della fascia | Boss provvisorio | `StairFloor080` | Boss in 0 |

## 081–090 · Santuario del Silenzio

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor081` | Bioma della fascia | Incontro provvisorio | `StairFloor081` | Morte · Titano in 0 |
| `AbyssFloor082` | Bioma della fascia | Incontro provvisorio | `StairFloor082` | Materia · 1 + 4 → 3 |
| `AbyssFloor083` | Bioma della fascia | Incontro provvisorio | `StairFloor083` | Volontà · 1 oppure 4 |
| `AbyssFloor084` | Bioma della fascia | Incontro provvisorio | `StairFloor084` | Destino · 1 |
| `AbyssFloor085` | Bioma della fascia | Incontro provvisorio | `StairFloor085` | Tempo · 1 → 4 |
| `AbyssFloor086` | Bioma della fascia | Incontro provvisorio | `StairFloor086` | Memoria · 4 → 1 → 4 |
| `AbyssFloor087` | Bioma della fascia | Incontro provvisorio | `StairFloor087` | Vita · celeste in 0 |
| `AbyssFloor088` | Bioma della fascia | Incontro provvisorio | `StairFloor088` | Morte · Titano in 0 |
| `AbyssFloor089` | Bioma della fascia | Incontro provvisorio | `StairFloor089` | Materia · 1 + 4 → 3 |
| `AbyssFloor090` | Bioma della fascia | Boss → parola → uscita | `StairFloor090` | Boss in 0 |

## 091–100 · Il Cuore dell’Abisso

| Discesa | Luogo di studio | Azione da controllare | Salita | Prova della Scala |
|---|---|---|---|---|
| `AbyssFloor091` | Bioma della fascia | Incontro provvisorio | `StairFloor091` | Destino · 2 |
| `AbyssFloor092` | Bioma della fascia | Incontro provvisorio | `StairFloor092` | Tempo · 2 → 3 |
| `AbyssFloor093` | Bioma della fascia | Incontro provvisorio | `StairFloor093` | Memoria · 3 → 2 → 3 |
| `AbyssFloor094` | Bioma della fascia | Incontro provvisorio | `StairFloor094` | Vita · celeste in 0 |
| `AbyssFloor095` | Bioma della fascia | Incontro provvisorio | `StairFloor095` | Morte · Titano in 0 |
| `AbyssFloor096` | Bioma della fascia | Incontro provvisorio | `StairFloor096` | Materia · 1 + 4 → 3 |
| `AbyssFloor097` | Bioma della fascia | Incontro provvisorio | `StairFloor097` | Volontà · 1 oppure 4 |
| `AbyssFloor098` | Bioma della fascia | Incontro provvisorio | `StairFloor098` | Destino · 3 |
| `AbyssFloor099` | Bioma della fascia | Incontro provvisorio | `StairFloor099` | Tempo · 3 → 2 |
| `AbyssFloor100` | Bioma della fascia | Custode → ritorno al 04 | `StairFloor100` | Boss in 0 |
