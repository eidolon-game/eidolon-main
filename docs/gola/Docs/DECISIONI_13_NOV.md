# Decisioni di Brendon — 13 novembre 2026

## Padroni: evoluzione e fasi
- Ogni padrone ha un modo suo (o in comune con altri) per ottenere l'**evoluzione esistenziale**. Esempi: un padrone di Fuoco che resta X secondi nella lava; uno che mangia molti mostri; uno che mangia molti Discensori. "Vedi tu come gestire la cosa."
- L'evoluzione non è una conseguenza delle tue morti (prima `OnPlayerDied` gli dava punti: tolto).
- **L'evoluzione si vede quando lo uccidi**: compare una seconda fase con pattern d'attacco diversi.
- **Se non riesci a sconfiggerlo**, lo trovi **vagante** in uno dei 10 piani del suo blocco: a ogni ingresso nel dungeon il piano viene estratto a caso tra quei 10.
- Il vagante è **già evoluto** (al livello più alto) e ha **sempre 2 fasi**: la vecchia seconda fase diventa la prima, e la vera seconda fase è una **fase totalmente nuova**.

## Dungeon: struttura (le proposte A-E)
- **Piani grossi**, non microscopici (la proposta E "piani piccoli" è scartata).
- **C**: i piani restano procedurali, ma costruiti con un elenco di **stanze fatte a mano da incollare** tra loro. Devono essere così tante da sembrare sempre casuali: il dungeon deve dare l'idea di essere **vivo e di mutare nel tempo**.
- **B**: **forme diverse per bioma** ("suona figo").
- **A**: anche da dentro si deve capire che sei **dentro una gola**: trovare un modo (scelgo io quale).
- **D**: un piano può avere **più livelli**.

## Prove
- **Ogni 3 test, giocare come un umano**: camminare a piedi lungo i percorsi veri (es. Gilda → Gola). La prova `-camminata` scrive `Saved\camminata.txt` e salva le foto `camminata_*` in `Saved\Foto`.
- Il bug "non riesco a uscire dal villaggio interno" era la piazza vecchia chiusa da quattro muri pieni: ora le mura hanno quattro porte.

## Build cotta
- Per ora non serve.

## Stato (13 nov, mattina): scritto ma NON ancora compilato né provato
- Mura della piazza vecchia con 4 porte (`GolaGameMode.cpp`, "mura e torri") e niente sterpaglia nella piazza (`GolaBorgo.cpp`).
- Prova `-camminata` (`GolaTest.cpp`, in `PartitaTick`): tappe Gilda → orlo della Gola → Casa del Peccato → Emporio → porta della città → Castello → falò.
- Padroni (`GolaBossVita.cpp`):
  - `OnPlayerDied` non dà più punti di evoluzione: chiama `BossSconfittaTua`, che rende vagante il padrone che stavi combattendo (già evoluto al massimo).
  - `RimescolaVaganti` a ogni ingresso dal villaggio (`bRimescolaVaganti`, messo da `EnterCity`).
  - `BossFineBarra` restituisce un bool: il vagante passa all'Ascesa (forma 4, 5 attacchi nuovi); con un requisito esistenziale passa alla forma 0 (tutte le evoluzioni pronte insieme); senza evoluzione muore. Niente più fase 3.
  - Salvataggio: bit 128 di `BossStato`.
  - Prova "Padroni: 2 barre e cutscene" aggiornata.
- **Evoluzioni proprie** (`GolaBossRequisitoTick` in `GolaBossVita.cpp`), oltre a quelle in comune (mostri, cristalli, Discensori): a metà della prima barra i padroni dei piani 20/30/40 balzano nel loro elemento (radici dell'albero 9 s, marea 9 s, lava della X 7 s). Se resistono, evolvono; se gli togli il 12% della vita mentre sono immersi, l'immersione si spezza.
- Corretto: un padrone ucciso da un altro mostro senza evoluzione restava a 1 HP per sempre.
- Prove ora in **modalità leggera** (`Tools\prova_leggera.ps1`: priorità bassa, 960x540, qualità minima, guardia RAM a 1,3 GB) → si lavora a oltranza anche di giorno.

## Fatto il 13 nov pomeriggio
- **Stanze fatte a mano** (`Content_Raw\Dati\stanze.txt` + `GolaStanze.cpp`): 47 modelli ASCII per blocco (cappelle, ossari, chiostri, passerelle, forge, crepacci, labirinti, ventre, bocca…), ognuno in 8 varianti (4 rotazioni × specchio), con arredi (forzieri T/B, bracieri L, altari A, statue S, macerie x). Più di metà delle stanze laterali di ogni piano sono incollate da qui. Se ne aggiungono altre scrivendo nel file, senza ricompilare.
- **Rotolata nuova** (Brendon: "penosa"): niente più saltello, movimento a terra con scatto e frenata, il corpo si gira nella direzione, animazione a tempo; da fermi in mischia: passo indietro (camminata all'indietro veloce); di corsa più lunga e riparti di corsa; interrompe l'attacco; la schivata premuta in capriola va in coda (catene di schivate); l'attacco premuto in capriola parte appena finisce (Affondo).
- **Corsa del giocatore**: tieni premuto Ctrl (o tieni Spazio / B dopo la schivata), consuma stamina; a secco "Senza fiato" finché non torna al 30. Attacco in corsa: fendente con slancio. Camminata e corsa hanno animazioni distinte e il passo va a tempo con la velocità.
- **Andature dei mostri**: da lontano caricano di corsa (×1,35), a media distanza trottano, vicino rallentano e prendono le misure (×0,72; i padroni no); chi scappa corre a perdifiato (×1,45). L'animazione Walk/Run e la sua velocità seguono la velocità vera.
