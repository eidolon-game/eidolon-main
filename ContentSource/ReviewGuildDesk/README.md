# Il banco della Gilda · Prima Discesa

[Ticket #138](https://github.com/eidolon-game/eidolon-main/issues/138) · [GLB](GuildDesk.glb) · [Inventario e stato delle bozze](checkpoint.md) · [Provenienza](manifest.json) · [Verifiche](proof/checks.json) · [Riproduzione](acceptance.md)

Nella [regia proposta #111, tratti D–E](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md#storyboard), il giocatore lascia la piazza e raggiunge il banco per il rapporto fra 01:40 e 02:30. Qui la domanda è se il mobile si distingue già dalla sala e regge una vista ravvicinata. L’uso del banco, l’attore e la posizione nella mappa restano fuori dalla prova.

## Confronto dei due GLB reimportati

| A · Banco originale | B · Studio di revisione |
| --- | --- |
| ![Ingresso, 5,50 m](proof/approach_before.png) | ![Ingresso rivisto, 5,50 m](proof/approach_after.png) |
| ![Tre quarti, 3,35 m](proof/counter_before.png) | ![Tre quarti rivisto, 3,35 m](proof/counter_after.png) |
| ![Luce radente, 1,82 m](proof/rake_before.png) | ![Luce radente, 1,82 m](proof/rake_after.png) |
| ![Piano, 0,98 m](proof/writing_before.png) | ![Piano rivisto, 0,98 m](proof/writing_after.png) |

Le distanze sono fra camera e punto di mira. Per ciascuna coppia restano uguali posa, scala, set, focale, illuminazione ed esposizione. La terza coppia mette in risalto il rilievo con una luce laterale. Le quattro camere appartengono allo [studio Blender](render.py). Nessuna ripresa di gioco, animazione, filtro o ritocco. Gli elementi di contesto sono temporanei.

## Che cosa cambia

**Fronte.** Nel [sorgente](../../Studio/Tools/environment/build_first_descent_props.py#L704-L789) i tre campi rettangolari hanno vena orizzontale simile alle traverse e si distinguono poco dal telaio. La [revisione](desk.py) conserva il cassone, gli scaffali, il ritmo dei montanti e i tre pannelli. I nuovi profili ad arco ribassato, la venatura verticale e il telaio più scuro separano i campi. Il rilievo misurato lungo l’asse di ciascun pannello laterale passa da 15 a 25 mm.

**Targa e spigoli.** La patina verde occupa quasi un terzo dei campioni sul campo centrale in A. In B resta una superficie in bronzo con usura più discreta, bordo sottile e fissaggi. La targa rimane vuota. I rinforzi in ferro proseguono verso le traverse. Nessun emblema o testo aggiunto.

**Piano di scrittura.** La penna originale ha una sagoma quasi simmetrica e diritta. La curvatura dello stelo, il vessillo asimmetrico con piccole aperture e il cambio di tono verso la punta sono leggibili da vicino. Ho mantenuto calamaio, sigillo e cera alle coordinate della ricetta e corretto il piano delle tavole. Lo scarto rispetto al legno nei tre punti centrali scende sotto 0,01 mm.

## Budget per il singolo banco

| Misura | A | B | Limite dello studio |
| --- | ---: | ---: | ---: |
| Ingombro in cm | 240,80 × 80,85 × 134,28 | 240,80 × 80,85 × 134,28 | Invariato |
| Triangoli | 6.216 | 11.118 | 18.000 |
| Vertici dopo separazioni di UV e normali | 6.558 | 11.185 | |
| Materiali opachi a doppio lato | 6 | 6 | 6 |
| Immagini JPEG da 512² | 18 | 18 | 18 |
| GLB in byte | 1.199.944 | 1.281.068 | 3.145.728 |

La revisione aggiunge **4.902 triangoli (+78,9%)** e **81.124 byte (+6,8%)**. Il rilievo è geometrico. La penna e le rifiniture sottili aggiungono dettaglio visibile soprattutto vicino alla camera. Se il costo in gioco lo richiede, verificare per primi questi elementi a distanza. Una mesh statica, sei primitive e nessun livello di dettaglio aggiuntivo. Nessuna misura GPU.

[Controlli di formato e limiti](acceptance.md) · [Impronte](SHA256SUMS) · SHA-256 di B `43ef6736b2fa5e946c194ff4b76a9c13c72effefa65f875709fac8b99f0c8c46`

**Import UE 5.9.0 e partita NON ESEGUITI.** La bozza è ferma alla revisione di Simba.
