# Il gilet blu di Noah · studio 16

[Ticket #142](https://github.com/eidolon-game/eidolon-main/issues/142) · [Modello GLB](NoahVest.glb) · [Inventario 05:00–15:00](checkpoint.md) · [Verifiche](proof/checks.json) · [Provenienza](manifest.json)

**Studio statico del solo costume.** Quando Noah rivolge la domanda a Kael, la [proposta di regia M](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md#L100) riporta lo sguardo su di lui. Il [profilo di Prima Discesa](../../docs/studio/art/characters/first_descent_profiles.json#L160-L195) propone un gilet blu sopra la tunica. Del gilet esistono una [ricetta](../../Studio/Tools/character_art/generate_garments.py#L21-L42) e una [scheda di esportazione](../../Studio/Tools/character_art/cycle02-evidence.json#L116-L138) con impronta riproducibile.

## Confronto dei due GLB reimportati

| Prima · prototipo di origine | Dopo · revisione |
| --- | --- |
| ![Sagoma anteriore del prototipo](proof/front_before.png) | ![Scollo, apertura e allacciature da 94 cm](proof/front_after.png) |
| ![Prototipo a 2,06 m](proof/medium_before.png) | ![Vestibilità da provare, sola sagoma a 2,06 m](proof/medium_after.png) |
| ![Vista laterale posteriore del prototipo](proof/back_before.png) | ![Giromanica e spalla dalla vista posteriore](proof/back_after.png) |
| ![Superficie del prototipo da vicino](proof/close_before.png) | ![Dettaglio della trama, cuciture e alamari](proof/close_after.png) |

1. **Sagoma.** Il tubo iniziale ha due estremità aperte e nessun passaggio per le braccia. Ho ricampionato i 48 settori della mesh originale, aperto il davanti e raccordato quattro pannelli sulle spalle. Due giromanica, scollo e orlo irregolare restano identificabili anche nella vista da 2,06 m.
2. **Chiusure.** La superficie uniforme non dà indicazioni su come si chiuda il capo. Propongo tre alamari di legno su rinforzi di tessuto e cordoncini, con un bordo scuro impunturato. Nel dettaglio si vedono gli appoggi. Le chiusure sono fisse.
3. **Materiale.** Il prototipo usa un fattore di colore piatto. Trama in diagonale, variazioni del filo, tintura e riflessi differenziati rendono distinguibili tessuto, bordo, corda e legno. Il blu più profondo e gli alamari sono scelte di studio. La luce resta identica per ogni coppia.

## Costo della proposta

| Per un capo | Prima | Dopo | Limite locale di #142 |
| --- | ---: | ---: | ---: |
| Triangoli | 768 | 4.536 | 5.000 |
| Vertici esportati | 441 | 2.838 | |
| Primitive / materiali | 1 / 1 | 1 / 1 | 1 materiale |
| Mappe | 0 | 3 JPEG da 1024² | 3 fino a 1536² |
| GLB in byte | 19.196 | 1.282.632 | 2.097.152 |
| Larghezza × altezza × profondità in cm | 25 × 26,88 × 15,60 | 25,20 × 27,87 × 17,58 | |

Il guadagno di leggibilità costa **3.768 triangoli aggiuntivi** e tre mappe. L’atlante contiene i quattro materiali visivi in un solo slot. I tre RGB8 decodificati valgono 9 MiB teorici senza mipmap. Uso effettivo in memoria, costo del doppio lato e necessità di LOD restano da misurare. Il confronto è con un prototipo minimo privo di dettaglio.

**Limite.** L’origine è conservata e la posa è vuota, senza manichino o altri asset. Nessuna prova su corpo, rig, camera di gioco, pieghe in movimento, collisioni o Unreal. Gli abiti piegati sulla sedia sono un indizio separato. Nessuna variazione del canone.

[Ripetere il confronto e preparare QA](acceptance.md) · [Geometria](vest.py) · [Tessitura](weave.py) · [Impronte](SHA256SUMS)
