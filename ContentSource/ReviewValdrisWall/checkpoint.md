# Sequenza di revisione 3D · 09

**Ferma alla revisione di Simba.** Unico asset in lavorazione per [#128](https://github.com/eidolon-game/eidolon-main/issues/128), la prima cinta di Valdris nel Court. L'ordine seguente è una proposta per Brendon. Nessun import UE, merge, intervento su mappa o modifica del primo minuto.

## Confronto preventivo delle otto bozze

Ho confrontato le teste delle otto PR aperte in bozza, la lista dei file, i manifest e i GLB versionati. Tutte partono da `adb3f4ba07edd885ff24a4c2e19faa42d2294117`. Le 28 coppie hanno percorsi e candidati distinti. Le aree di gioco e i nomi delle texture richiedono comunque un coordinamento. [Rapporto sulle impronte e sulle dipendenze](proof/imports.json) · [Controllo sui commit](imports.py).

| PR | Sorgente → studio | Contesto e possibile sovrapposizione |
| --- | --- | --- |
| #112 | MortarLeech_R28D → MortarLeech | Studio isolato, senza destinazione concordata nella demo. Tenerlo fuori dalla sala dello Strisciante. |
| #115 | valdris_recruit_sword → ValdrisRecruitSword | La copia di allestimento è solo un riferimento. Dipende da Kael per mano, socket e animazioni. |
| #117 | SM_Descent_Toy → NoahToy | Il set usa il Veyr originale di cui #127 modifica il battente. La panca è nella mesh Veyr. |
| #119 | SM_Descent_Grate → Grate | Il set usa la sala originale interessata da #121. |
| #121 | SM_Descent_Catacombs → Catacombs | Il set usa la grata originale di #119. Anche #113 propone inserti in questo settore dopo il varco. |
| #123 | SM_Descent_Hall → Hall | Insegne sulla Gilda. Court e Descent sono contesto. Nuovo controllo visivo della linea del tetto con la cinta di #128. |
| #125 | SM_MineBorer_Head → Head | Corpo e zampe preesistenti al piano 21. Percorso fuori da questo lotto. |
| #127 | SM_Descent_Veyr → Veyr | Facciata intera, inclusa panca originale. Non sovrapporre una seconda facciata per #117. |
| #128 | SM_Descent_Court → Court | Cinta del perimetro. Un solo Court per la piazza e il pavimento. In prova usare Hall, Veyr e Descent come contesto indipendente. |

**Rischio sui nomi** · Le tre immagini `stone-0.8-0-*` di #121 hanno nomi uguali ma byte diversi rispetto a #123, #127 e al Court originale. La Gilda e la casa condividono anche i nomi e i byte delle tre immagini di legno. Il bronzo coincide tra #121 e #123. Usare cartelle di prova separate per candidatura, confrontare impronte e associazioni negli slot. Evitare la sostituzione automatica per nome. I nomi uguali da soli non provano una collisione nell’importatore.

## Sequenza proposta di import e prove

1. **Prima #91 e il collaudo #92–95.** Mantenere una copia di riferimento immutata. Dopo autorizzazione, verificare in isolamento un solo candidato per passo con SHA e impronta della sua consegna, conservando il risultato precedente per confronto. La proposta riguarda controlli, senza decidere l'ordine di merge.
2. **Kael separato** · #115 solo dopo la disponibilità del personaggio autorizzato. Presa, socket, riposo, azione e costo. Evitare di cambiare contemporaneamente l’equipaggiamento e la sala di riferimento.
3. **Catacombe** · Prima #121 con grata originale, poi #119 con sala originale. Solo dopo i due esiti, prova congiunta, leggibilità con attori, `COLOR_0`, apertura, passaggio, collisioni e costo. Tenere #113 separata fino al controllo dei suoi ingombri post-varco.
4. **Valdris** · Prima Court #128 con edifici originali. Verificare orientamento, cinta, bordo del pavimento e distanze dai volumi. Poi #123 con Court originale e confronto congiunto dalla piazza. Controllare priorità visiva della Gilda e materiali. Tenere una sola istanza per edificio.
5. **Casa Veyr** · #127 prima del giocattolo, panca vuota, slot e presa. Provare #117 prima sul Veyr originale, poi sulla facciata candidata soltanto se entrambe superano la prova singola. Verificare appoggi, persiana, comparsa dopo la rivelazione e ripresa. I 7 cm restano un’ipotesi di posa. Controllare infine lo sfondo della cinta senza sostituire altri oggetti.
6. **Separati dal percorso** · #125 alla priorità del piano 21, con verifica della carica. Lo scorrimento delle zampe richiede un ticket animazione separato. #112 solo dopo aver concordato una destinazione. Nessuno dei due è un sostituto dello Strisciante.

## Stato delle consegne

| Studio | Stato e verifica pendente |
| --- | --- |
| 01 · MortarLeech | [#110](https://github.com/eidolon-game/eidolon-main/issues/110) · [bozza #112](https://github.com/eidolon-game/eidolon-main/pull/112) · [b8f17657defaa3d8dd79486719dd4ef9c1c064a3](https://github.com/eidolon-game/eidolon-main/commit/b8f17657defaa3d8dd79486719dd4ef9c1c064a3). Nessuna modifica in questo passaggio. |
| 02 · Spada da recluta di Valdris | [#114](https://github.com/eidolon-game/eidolon-main/issues/114) · [bozza #115](https://github.com/eidolon-game/eidolon-main/pull/115) · [c29429362a13ff53b868429ceea04cbe0a30da2d](https://github.com/eidolon-game/eidolon-main/commit/c29429362a13ff53b868429ceea04cbe0a30da2d). Presa di Kael e costo da verificare con Brendon. |
| 03 · Cavallino di Noah | [Approvazione Blender](https://github.com/eidolon-game/eidolon-main/issues/116#issuecomment-7934155797) · [bozza #117](https://github.com/eidolon-game/eidolon-main/pull/117) · [4252d8415e04f7dfefa44b4ae3a0c30124d8bd4b](https://github.com/eidolon-game/eidolon-main/commit/4252d8415e04f7dfefa44b4ae3a0c30124d8bd4b). Posa a 7 cm solo proposta. Restano import, appoggi, perni, materiali, costo e comparsa narrativa dopo la rivelazione e alla ripresa. |
| 04 · Grata del primo incontro | [Approvazione Blender di Simba](https://github.com/eidolon-game/eidolon-main/issues/118#issuecomment-7935070998) · [bozza #119](https://github.com/eidolon-game/eidolon-main/pull/119) · [004509def49461259b2aa494f93538ef0803b2e6](https://github.com/eidolon-game/eidolon-main/commit/004509def49461259b2aa494f93538ef0803b2e6). Su host di Brendon restano materiali `COLOR_0`, resa con gli attori, apertura e passaggio con collisioni, costo. Nessuna approvazione in gioco. |
| 05 · Pietra delle Catacombe | [Approvazione di Simba solo in Blender](https://github.com/eidolon-game/eidolon-main/issues/120#issuecomment-7935582024) · [bozza #121](https://github.com/eidolon-game/eidolon-main/pull/121) · [0071deac630494475ec3cf1aae143e95efc2c0b1](https://github.com/eidolon-game/eidolon-main/commit/0071deac630494475ec3cf1aae143e95efc2c0b1). Trama a celle attenuata, geometria e fughe originali conservate. Rimane in bozza per import UE, resa con gli attori, mipmap e costo. |
| 06 · Insegna della Gilda | [Approvata da Simba come studio Blender di insegna rigida](https://github.com/eidolon-game/eidolon-main/issues/122#issuecomment-7935977806) · [bozza #123](https://github.com/eidolon-game/eidolon-main/pull/123) · [fb97d0805950ce320ae9d89e30029aa21f6d7930](https://github.com/eidolon-game/eidolon-main/commit/fb97d0805950ce320ae9d89e30029aa21f6d7930). Leggibili i fissaggi, il triangolo e il cremisi. Rimangono aperti import, mipmap, riflessi e costo in UE. |
| 07 · Testa del Perforatore | [Approvazione di Simba](https://github.com/eidolon-game/eidolon-main/issues/124#issuecomment-7936405144) · [bozza #125](https://github.com/eidolon-game/eidolon-main/pull/125) · [12bc76ff008d7780d00986b2465d9ef3c4ba90db](https://github.com/eidolon-game/eidolon-main/commit/12bc76ff008d7780d00986b2465d9ef3c4ba90db). Il cuneo si legge prima della carica. Approvata soltanto la testa in Blender. Il movimento preesistente conserva lo scorrimento delle zampe, da trattare in un ticket animazione separato quando il piano 21 tornerà in priorità. |
| 08 · Porta di casa Veyr | [Approvazione Blender di Simba](https://github.com/eidolon-game/eidolon-main/issues/126#issuecomment-7936777884) · [bozza #127](https://github.com/eidolon-game/eidolon-main/pull/127) · [255a51649372993940a3aa42aed6482cdc95cb89](https://github.com/eidolon-game/eidolon-main/commit/255a51649372993940a3aa42aed6482cdc95cb89). Battente continuo e piastra fissata. Rimangono da provare materiali, interazione, continuità, resa con attori e costo in UE. |
| 09 · Cinta di Valdris | [Riserva #128](https://github.com/eidolon-game/eidolon-main/issues/128) · [galleria](README.md) · [verifiche](proof/checks.json) · [prossimi controlli](acceptance.md). Solo Blender. |


## Ripresa dello studio 09

- `eidolon-game/eidolon-main`, ramo `codex/asset-quality-valdris-wall-09`, base `main` a `adb3f4ba07edd885ff24a4c2e19faa42d2294117`. Commit completo e PR nel commento **CONSEGNATO** di [#128](https://github.com/eidolon-game/eidolon-main/issues/128). Nella copia della revisione usare `git log -1 --format=%H -- ContentSource/ReviewValdrisWall`.
- [Master](../FirstDescent/SM_Descent_Court.glb) SHA-256 `c0995c39a53f472b3c8cde27809234e4ab7dbe1f3aeb2a979d3ba313db92bc68`. [Candidato](Court.glb) SHA-256 `27d38e0226c6006824476842a50e46ede8736ad38922d93d8b0eecd1a1886741`. [Provenienza](manifest.json) · [Impronte](SHA256SUMS) · [Diagnosi](https://github.com/eidolon-game/eidolon-main/issues/128#issuecomment-7936845096) · [Clip](proof/return.mp4).
- Verificati prima della scrittura [registro asset](../../docs/studio/production/asset-register.md#L29), 21 ticket aperti e relative conversazioni, 968 percorsi di 83 PR aperte e 106 rami remoti. Nessuna riserva concorrente individuata sulla cinta. #108/#113 si occupano di inserti nelle Catacombe, #109/#111 della regia. La Gola rimane separata.
- I tre GLB di contesto sono i master di Hall, Veyr e Descent. Le prove non combinano le bozze. [#127](https://github.com/eidolon-game/eidolon-main/pull/127) resta in bozza come le precedenti. Nessun altro candidato avviato. Simone mantiene la responsabilità dell’eventuale integrazione.
