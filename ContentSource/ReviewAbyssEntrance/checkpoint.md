# Sequenza di revisione 3D · 10

**Ferma alla revisione di Simba.** Unico studio attivo in [#130](https://github.com/eidolon-game/eidolon-main/issues/130), la facciata dell’imbocco dell’Abisso a Valdris. L'ordine seguente è una proposta per Brendon. Nessun import UE, merge, intervento su mappa o modifica del primo minuto.

## Confronto preventivo delle nove bozze

Ho confrontato le teste delle nove PR aperte in bozza, la lista dei file, i manifest e i GLB versionati. Tutte partono da `adb3f4ba07edd885ff24a4c2e19faa42d2294117`. Le 36 coppie hanno percorsi e candidati distinti. Le aree di gioco e i nomi delle texture richiedono comunque un coordinamento. [Rapporto sulle impronte e sulle dipendenze](proof/imports.json) · [Controllo sui commit](imports.py).

| PR | Sorgente → studio | Contesto e possibile sovrapposizione |
| --- | --- | --- |
| #112 | MortarLeech_R28D → MortarLeech | Studio isolato, senza destinazione concordata nella demo. Tenerlo fuori dalla sala dello Strisciante. |
| #115 | valdris_recruit_sword → ValdrisRecruitSword | La copia di allestimento è solo un riferimento. Dipende da Kael per mano, socket e animazioni. |
| #117 | SM_Descent_Toy → NoahToy | Il set usa il Veyr originale di cui #127 modifica il battente. La panca è nella mesh Veyr. |
| #119 | SM_Descent_Grate → Grate | Il set usa la sala originale interessata da #121. |
| #121 | SM_Descent_Catacombs → Catacombs | Il set usa la grata originale di #119. Anche #113 propone inserti in questo settore dopo il varco. |
| #123 | SM_Descent_Hall → Hall | Insegne sulla Gilda. Court e Descent sono contesto. Nuovo controllo visivo della linea del tetto con la cinta di #129 (ticket #128). |
| #125 | SM_MineBorer_Head → Head | Corpo e zampe preesistenti al piano 21. Percorso fuori da questo lotto. |
| #127 | SM_Descent_Veyr → Veyr | Facciata intera, inclusa panca originale. Non sovrapporre una seconda facciata per #117. |
| [#129](https://github.com/eidolon-game/eidolon-main/pull/129) · ticket #128 | SM_Descent_Court → Court | Cinta del perimetro. Un solo Court per la piazza e il pavimento. In prova usare Hall, Veyr e Descent come contesto indipendente. |

**Rischio sui nomi** · Le tre immagini `stone-0.8-0-*` di #121 hanno nomi uguali ma byte diversi rispetto a #123, #127 e al Court originale. La Gilda e la casa condividono anche i nomi e i byte delle tre immagini di legno. Il bronzo coincide tra #121 e #123. Usare cartelle di prova separate per candidatura, confrontare impronte e associazioni negli slot. Evitare la sostituzione automatica per nome. I nomi uguali da soli non provano una collisione nell’importatore.

**Imbocco #130** · Lo stesso rischio di omonimia con #121 riguarda anche le tre immagini di pietra del Descent originale. La copia di studio assegna a tutte le immagini e texture il prefisso `Entrance10-`. Nessuno di questi nove nomi compare nelle nove bozze precedenti. Il nome del nodo e i sei nomi di materiale restano quelli del master. Controllare le associazioni prima di confrontare le due copie. [Riserva e registrazione del rischio](https://github.com/eidolon-game/eidolon-main/issues/130).

## Sequenza proposta di import e prove

[Passi e riferimento di #129](https://github.com/eidolon-game/eidolon-main/blob/12829d0ff18d2b71a8f66a9fad9079ea2296cc58/ContentSource/ReviewValdrisWall/checkpoint.md) invariati. Nel quarto passaggio il ticket Court #128 corrisponde alla PR #129.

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
| 09 · Cinta di Valdris | [Approvazione di Simba per il solo studio Blender, #128](https://github.com/eidolon-game/eidolon-main/issues/128#issuecomment-7937104521) · [bozza #129](https://github.com/eidolon-game/eidolon-main/pull/129) · [12829d0ff18d2b71a8f66a9fad9079ea2296cc58](https://github.com/eidolon-game/eidolon-main/commit/12829d0ff18d2b71a8f66a9fad9079ea2296cc58). Archi ciechi, contrafforti e corsi leggibili. Fotorealismo finale ancora da valutare. Prima di integrare, verificare lo scarto fra cinta e collisione fino a circa **17 cm**, i materiali e il costo con Brendon. |
| 10 · Imbocco dell’Abisso | [Riserva #130](https://github.com/eidolon-game/eidolon-main/issues/130) · [galleria](README.md) · [controlli](proof/checks.json) · [passaggio a Brendon](acceptance.md). Solo Blender, in attesa di Simba. |

## Ripresa dello studio 10

- `eidolon-game/eidolon-main`, ramo `codex/asset-quality-abyss-entrance-10`, base `main` a `adb3f4ba07edd885ff24a4c2e19faa42d2294117`. SHA completo e numero di PR nel commento **CONSEGNATO** di [#130](https://github.com/eidolon-game/eidolon-main/issues/130). Nel checkout della consegna usare `git log -1 --format=%H -- ContentSource/ReviewAbyssEntrance`.
- [Master](../FirstDescent/SM_Descent_Descent.glb) SHA-256 `04306eeb6d2077abff0615a2707078353b106590d52f6e258d2fb95213eb810f`. [Candidato](Descent.glb) SHA-256 `89bdf73517332dad8b27da0a3fee9af4c5f7768430ae8066910a64c028b19651`. [Provenienza](manifest.json) · [Impronte](SHA256SUMS) · [Diagnosi](https://github.com/eidolon-game/eidolon-main/issues/130#issuecomment-7937195014) · [Avvicinamento](proof/approach.mp4).
- Prima della scrittura ho controllato [registro](../../docs/studio/production/asset-register.md#L29), 22 ticket, 122 commenti, 990 percorsi su 84 PR aperte e 107 rami remoti. Nessuna riserva concorrente rilevata per Descent. #119 e #108/#113 riguardano le Catacombe. Nessun intervento sullo Strisciante, su Kael, sulla regia #109/#111 o su La Gola.
- Solo se autorizzato, verificare #130 separatamente con Court, Hall e Veyr originali. Evitare di sostituire il Descent usato come riferimento nelle prove #123 e #129. Le aste restano arretrate di 34,2 cm rispetto al fronte nominale di `abyss_facade` già nel master. Verificare punto di interazione, lettura della soglia, materiali e costo.
- Nessun altro candidato avviato. Tutte le bozze restano separate. Simone è l’unico responsabile dell’eventuale integrazione.
