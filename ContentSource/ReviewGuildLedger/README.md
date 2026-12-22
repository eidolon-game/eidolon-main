# Il registro aperto sul banco della Gilda

[Ticket #140](https://github.com/eidolon-game/eidolon-main/issues/140) · [GLB della revisione](GuildLedger.glb) · [Censimento e indice](checkpoint.md) · [Provenienza](manifest.json) · [Ripetere la prova](acceptance.md)

**Studio Blender in attesa di revisione.** Fra 01:40 e 02:30 la [regia proposta](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md#storyboard) torna al banco per il rapporto. La [ricetta di Eidolon](../../Studio/Tools/environment/build_first_descent_props.py#L1454-L1474) vi colloca questo modello. Il set verifica tale relazione fra i due oggetti. Presenza nella partita, ripresa effettiva e interazione rimangono aperte.

## Cosa cambia

| S05 ricostruito dai sorgenti | Revisione 15 |
| --- | --- |
| ![Prima, piano del banco](proof/reader_before.png) | ![Dopo, piano del banco](proof/reader_after.png) |
| ![Prima, avvicinamento](proof/approach_before.png) | ![Dopo, avvicinamento](proof/approach_after.png) |
| ![Prima, taglio dei fogli](proof/edge_before.png) | ![Dopo, taglio dei fogli](proof/edge_after.png) |
| ![Prima, segni sulla pagina](proof/folio_before.png) | ![Dopo, segni sulla pagina](proof/folio_after.png) |

1. **Lettura d’insieme.** Le rigature sottili si perdono quando le pagine si vedono di scorcio. Le fasce rosso bruno e le colonne incorniciano le due metà. A 2,23 m l’effetto è contenuto. A 1,01 m si distingue meglio lo spazio libero sulla destra.
2. **Spessore.** Nel taglio a 0,48 m si ripetevano strati quasi paralleli. Due blocchi chiusi, con rientri e sporgenze a quote irregolari, sostituiscono i sedici volumi sovrapposti della carta. L’angolo destro si alza di circa 1,36 cm in più al punto massimo. Restano il cuoio, gli angolari, il nastro e l’impronta sul piano di S05. I fascicoli sono una semplificazione statica.
3. **Segni della mano.** Nel dettaglio a 0,61 m le file avevano quasi lo stesso passo. Larghezza, pressione, ritorni e gruppi di tacche ora variano. Il disegno si distribuisce secondo la larghezza dei fogli, evitando di comprimere la prima colonna vicino alla cucitura. I segni restano astratti, senza testo, nomi o emblemi narrativi.

Ogni coppia è calcolata sui due GLB riletti con lo stesso banco [#139](https://github.com/eidolon-game/eidolon-main/pull/139), posa, scala, camera e illuminazione. Solo la terza coppia ha luce radente. Nessun filtro, ritocco o compositing. Il rig è temporaneo e il banco è una dipendenza in sola lettura. Le distanze indicano camera–bersaglio nel set, senza riprodurre il campo visivo del gioco.

## Bilancio per un registro

| Misura | S05 ricostruito | Revisione | Limite di #140 |
| --- | ---: | ---: | ---: |
| Triangoli | 15.680 | 9.416 | 12.000 |
| Vertici esportati | 11.623 | 8.917 | |
| Primitive / materiali | 1 / 1 | 1 / 1 | 1 materiale |
| Mappe RGB | 3 PNG da 2048² | 3 JPEG da 2048² | 3 da 2048² |
| GLB | 18.328.296 B | 3.874.664 B | 4.194.304 B |
| Ingombro in cm | 49,80 × 36,619 × 3,5095 | 49,80 × 36,619 × 4,8691 | |

**Compromessi.** Il 39,95% di triangoli in meno riguarda il modello da vicino. Resta sopra l’indicazione storica di 5.000 per i piccoli oggetti. Il LOD1 storico da 1.960 triangoli ha forma e atlante diversi. Nessun aggancio automatico o prova di transizione. Il risparmio su disco deriva in buona parte dal JPEG 4:4:4 con perdita. La risoluzione e il numero di mappe rimangono invariati. Una volta decodificate in RGB8 senza mipmap occupano in entrambi i casi 36 MiB teorici. Memoria effettiva e tempo GPU da misurare in UE.

**Limite del riferimento.** Il controllo è la ricostruzione del modello dettagliato [S05](../../Studio/Tools/recovery/guild-ledger/README.md), già più rifinito della prima ricetta del banco. Dimensioni, triangoli, vertici e impronte delle tre PNG coincidono con [i dati storici](../../Studio/Tools/recovery/guild-ledger/proof/binary.json). L’impronta del GLB differisce. Non è accertata la ragione della differenza. Le [misure](proof/checks.json) riportano entrambe le impronte. Nessun pacchetto storico è richiesto.

[Controlli, appoggi e passaggio a Brendon](acceptance.md) · [Sorgente geometria](ledger.py) · [Sorgente materiali](atlas.py) · [Camere](render.py) · [Impronte](SHA256SUMS)
