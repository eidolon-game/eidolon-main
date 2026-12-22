# Campagna · prove visive per scena

[Catalogo A–M a 0840839](https://github.com/eidolon-game/eidolon-main/blob/084083948a30fbfc6e3acc910560b31b86f2fe99/docs/studio/production/prima-discesa-catalogo-3d.md) · [#91](https://github.com/eidolon-game/eidolon-main/issues/91) · [regia #111](https://github.com/eidolon-game/eidolon-main/pull/111) · [consegna #108](https://github.com/eidolon-game/eidolon-main/issues/108) · [criteri Cinema](review/visual/criteri-cinema.md)

## Perimetro e ordine

Base `main` a [adb3f4b](https://github.com/eidolon-game/eidolon-main/commit/adb3f4ba07edd885ff24a4c2e19faa42d2294117). In questa serie la prova inizia al piano 1, con il morso di fronte a Kael, e prosegue sui due gesti dei capitoli 3 e 4. In ciascuna scena cambia un solo elemento. Gli asset non entrano nella build. La prima unità è una variante di materiale, la seconda un oggetto da legare e la terza un lasciapassare da ricevere. Verificare sempre una nuova riserva prima della scrittura.

| Capitolo · scena | ID di produzione | Riferimento e gesto | Stato |
|---|---|---|---|
| 02 · `abyss_001` | `mat_abyss_crawler_throat` | Slot `Exposed throat` su `abyss_catacomb_crawler`. Distinguere il tessuto tra le mandibole prima del contatto | [Esportato · Blender ✓](../../../ContentSource/CampaignThroat/README.md) · [QA aperta #161](https://github.com/eidolon-game/eidolon-main/issues/161) |
| 03 · `ch_03_sc_003` e `008` | `prop_noah_wooden_sword` | [Due pezzi di legno e spago](../narrative/screenplay/act-01/chapter-03.md#L22-L29). Capire cosa tiene insieme la crociera quando Kael aiuta Noah | [Esportato · Blender ✓](../../../ContentSource/CampaignNoahSword/README.md) · [QA aperta #172](https://github.com/eidolon-game/eidolon-main/issues/172) |
| 04 · `ch_04_sc_003` | `equipment_prop_sigil_aegis` | [Aldren consegna il Sigillo dell’Egida](../narrative/screenplay/act-02/chapter-04.md#L18-L25). `prop.sigil.aegis` nel [registro](../../../Content/Eidolon/Equipment/registry.json#L1301-L1318), `aegis_seal` nella [storia](../narrative/lore/dossiers.json#L71-L75) | Libero · prototipo storico alla fonte |
| 06 · `ch_06_sc_002` | `equipment_prop_journal_prototype` | [Diario mostrato da Edran, nomi cancellati](../narrative/screenplay/act-03/chapter-06.md#L13-L19). Collegamento proposto del prototipo `prop.journal.prototype` a `text.edran_fragment` da confermare | Libero · sorgente generica, nessuna prenotazione |
| 07 · `ch_07_sc_002` | `equipment_prop_sigil_horizon` | [Consegna di Lucien](../narrative/screenplay/act-03/chapter-07.md#L10-L14). Distinguere `prop.sigil.horizon` / `horizon_seal` dal primo sigillo | Libero · nessuna prenotazione |

Le due ultime righe mantengono gli ID del [registro di equipaggiamento](../../../Content/Eidolon/Equipment/registry.json#L1248-L1339). Gli OBJ indicati dal registro sono [conservati alla fonte](../../migration/file.tsv#L828-L830). Una specifica o una forma di ingombro non dimostra l’esistenza di una versione finita. Per il capitolo 5 la prima cinta è già oggetto di [#129](https://github.com/eidolon-game/eidolon-main/pull/129). Confermare la relazione fra la cinta e l’apertura prima di ipotizzare un nuovo cancello. I passaggi di storia seguono Valdris e Noah.

## Criterio di confronto

La [domanda di Qualità](../docs/revisione-visiva-indipendente.md#L83-L100) riguarda la lettura del bersaglio prima del morso. [Criterio inviato a Qualità / Simba](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7955851099). Si applicano la [scheda di movimento](handoff/00-prova-movimento.md) e il metodo di [#112](https://github.com/eidolon-game/eidolon-main/pull/112). Rattoppo Cinema guida la valutazione di materiali, attacchi, contatto e peso. Nessuna sua geometria o immagine è inclusa. L’equivalenza qualitativa richiede un giudizio visivo separato.

1. Definire il dettaglio fisico e l’azione da riconoscere prima della modifica. Inquadrare prima il segnale dalla distanza di gioco e poi il dettaglio.
2. Confrontare due GLB reimportati, a parità di trasformazione, luce, posa, obiettivo, esposizione e colore. Ripetere con luce diffusa e radente. Distinguere un cambio di superficie da un cambio di sagoma o di occlusione. Se manca un modello di partenza, identificare esplicitamente lo studio preliminare nel confronto.
3. Controllare le parti in contatto. Per il morso riaprire l’intero ciclo, verificare gli appoggi e isolare il fotogramma d’impatto. Per gli oggetti verificare scala, pivot e lettura dei punti di presa. Verificare la mano effettiva nella successiva prova con attore.
4. Annotare diritti, SHA, impostazioni, problemi e prossimo responsabile. Le prove Blender non autorizzano da sole l’integrazione.

## Confini di produzione

- [#92](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7955403076) conserva grata e involucro in confronto Windows. [#101](https://github.com/eidolon-game/eidolon-main/issues/101) e [#104](https://github.com/eidolon-game/eidolon-main/pull/104) coprono le cinque clip di movimento. [#94](https://github.com/eidolon-game/eidolon-main/issues/94) segue import e camera. [#115](https://github.com/eidolon-game/eidolon-main/pull/115) tratta l’arma da recluta, distinta dal giocattolo. Le risorse di queste consegne restano intatte.
- Per la lampada [#152](https://github.com/eidolon-game/eidolon-main/issues/152), il disegno [#155](https://github.com/eidolon-game/eidolon-main/issues/155), gli abiti [#157](https://github.com/eidolon-game/eidolon-main/issues/157) e il registro [#158](https://github.com/eidolon-game/eidolon-main/issues/158) non risultavano correzioni di Qualità alla ricognizione. Nessuna rielaborazione. Restano separati anche i quattro moduli di #108.
- Simone segue sorgenti e integrazione dopo le approvazioni. Qualità / Simba valuta le immagini e le criticità nei singoli ticket. A Brendon spettano l’import, le prestazioni UE 5.9.0 e la prova giocata dopo il riferimento del minuto. **Import e partita NON ESEGUITI per questa serie. Nessun merge.**

## Riscontri sui GLB riaperti

Proprietà Eidolon, Team Simone. I manifest dentro le singole cartelle indicano autore, diritti, SHA-256 e controlli. Ogni confronto proviene dai file riaperti. Import e approvazione in gioco restano rispettivamente **NON ESEGUITO** e **NON APPROVATO** per tutte le righe consegnate.

- [`mat_abyss_crawler_throat`](../../../ContentSource/CampaignThroat/manifest.json) · A −56 cm a f21 aumenta la separazione del rosso nelle due luci. La distanza RGB complessiva diminuisce. In asse Kael copre 153 campioni su 153. La continuità del segnale rimane aperta. Nessuna variazione al moto delle 109 pose. [Prove](../../../ContentSource/CampaignThroat/README.md) · [impronte](../../../ContentSource/CampaignThroat/SHA256SUMS).

- [`prop_noah_wooden_sword`](../../../ContentSource/CampaignNoahSword/manifest.json) · Due listelli e sei passaggi di canapa. Nel campo a 50 mm B mostra l’esito dell’aiuto a Noah. A è il primo montaggio prodotto per il confronto. Lunghezza proposta 39 cm, 18 parti connesse e due volumi di selezione. [Prove](../../../ContentSource/CampaignNoahSword/README.md) · [impronte](../../../ContentSource/CampaignNoahSword/SHA256SUMS).
