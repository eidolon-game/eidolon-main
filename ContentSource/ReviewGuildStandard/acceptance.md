# Stendardo della Gilda · verifica da svolgere con Brendon

**Import UE 5.9.0, partita, profilo GPU e packaging Win64 NON ESEGUITI.** Prima viene la revisione visiva di Simba. Coordinare l’eventuale prova con [#91](https://github.com/eidolon-game/eidolon-main/issues/91), [#92](https://github.com/eidolon-game/eidolon-main/issues/92) e il playtest. Simone è il solo responsabile dell’eventuale integrazione.

## Identità della prova

Su [#122](https://github.com/eidolon-game/eidolon-main/issues/122) collegare il commento **CONSEGNATO** e confermare **PRESO IN CARICO** sullo stesso commit, file e SHA-256. Verificare [manifest](manifest.json) e [impronte](SHA256SUMS).

| GLB | Byte | SHA-256 |
| --- | ---: | --- |
| `ContentSource/FirstDescent/SM_Descent_Hall.glb` | 5 626 248 | `4766511fa39e8170a96b3adb41e2033f678b9cf0ce060c98964d3f556cfa25e4` |
| `ContentSource/ReviewGuildStandard/Hall.glb` | 6 125 736 | `9175b21237a67540925ab87e8cb2d6449f5aec8d2ffd74bcee1c12eca1a9b571` |

Il nodo interno e i nomi dei materiali coincidono. Importare in due cartelle di prova separate anche per materiali e texture, in una copia isolata autorizzata. Evitare il riuso per nome del vecchio materiale cremisi. Conservare pacchetto, mappa e [manifest di produzione](../FirstDescent/manifest.json#L103-L121) intatti. La [verifica di produzione](../../scripts/first_descent_art.py#L22-L52) controlla SHA e numero di triangoli del master.

## Verifiche da registrare separatamente

1. **Import.** Indicare versione, build, piattaforma, impostazioni Interchange e avvisi. Confrontare pivot, orientamento e limiti locali del nodo `SM_Descent_Hall` in cm da (−618, −581, 0) a (40, 581, 592,5). Attesi 22 624 triangoli e dieci primitive nel GLB di studio. Verificare sezioni e indici effettivi nell’editor. Il [riferimento di posa](../../scripts/create_valdris_prologue.py#L107-L112) è `valdris_hall` in (105, 475, 0) con yaw −90°. Lasciare fermi volumi, collisioni, bersagli e interazioni.
2. **Materiale.** Controllare sul solo `Hall wood crimson` il fattore bianco della base sRGB `GuildStandard-base` 512², la normale tangente lineare `GuildStandard-normal` 256² con scala 0,78 e orientamento del verde dopo conversione, G rugosità e B metallo lineari nella `GuildStandard-rough-metal` 256². Controllare UV0 e tangenti, riflessi di taglio, bordi in ottone e passaggi tra mipmap. Cercare sbavature sulle fasce più strette e sfarfallio di filetti e perni in movimento.
3. **Percorso.** Ripetere dalla piazza fino alla porta con stessi attori, distanza, luci ed esposizione per entrambe le versioni, poi con la camera e l’esposizione del gioco. Confrontare con i [quattro riferimenti](README.md). Controllare che il segno resti leggibile, senza rubare attenzione agli attori o sembrare un indicatore interattivo. Osservare le staffe di profilo e dall’alto. Verificare accesso, passaggio e interazione alla Gilda.
4. **Costo.** Confrontare a cache calda, stessa macchina, qualità, risoluzione e percorso. Registrare GPU, tempi CPU/GPU, chiamate di disegno, memoria delle texture, mipmap residenti e streaming. Separare il costo in gioco dai [dati glTF](proof/checks.json).

Brendon registra **ESITO** sul ticket collegando la presa in carico e indicando prove, ambiente, risultati, limiti e difetti. Usare **NON ESEGUITO** per i controlli saltati. **RICEVUTO** spetta a Simone dopo il riscontro. Nessun merge richiesto.
