# Sequenza delle revisioni 3D · 02

[Registro di produzione](../../docs/studio/production/asset-register.md) · [Inventario dei modelli](../../docs/migration/asset.tsv) · [Stato del minuto](https://github.com/eidolon-game/eidolon-main/issues/91) · [Inventario di #113](https://github.com/eidolon-game/eidolon-main/blob/86ce85a4c02ac785e16d1876e33fc754188a8fd6/docs/studio/production/abisso-lotto-01.md)

| Posizione | Stato e prova |
| --- | --- |
| 01 · MortarLeech | Già consegnato in [#110](https://github.com/eidolon-game/eidolon-main/issues/110) e [bozza #112](https://github.com/eidolon-game/eidolon-main/pull/112). Ramo `codex/asset-quality-rattoppo-01`, [checkpoint a `b8f17657defaa3d8dd79486719dd4ef9c1c064a3`](https://github.com/eidolon-game/eidolon-main/blob/b8f17657defaa3d8dd79486719dd4ef9c1c064a3/ContentSource/ReviewMortarLeech/checkpoint.md). Verificati documenti, impronte, quattro PNG e fotogrammi delle due clip. Nessun file ripubblicato. Riscontro UE separato. |
| 02 · Spada da recluta | Studio completato in Blender. [Ticket #114 con riserva, revisione finale e collegamento alla bozza](https://github.com/eidolon-game/eidolon-main/issues/114). Simone autore esclusivo dei nuovi file e referente dell’eventuale integrazione. Import e movimento UE 5.9.0 **NON ESEGUITI**. Pendente riscontro separato di Brendon. |
| In attesa · Kael, Strisciante, sala, varco e lotto ambientale | Rispettare [#91](https://github.com/eidolon-game/eidolon-main/issues/91), #92–95, #100–109, [#108](https://github.com/eidolon-game/eidolon-main/issues/108) e relative bozze. Il registro comune è riservato da #108. Nessuna interferenza con demo o playtest. |
| Prossima candidatura · giocattolo | Solo proposta per la prossimità alla camera durante l’ispezione. [Manifest](../FirstDescent/manifest.json), `ContentSource/FirstDescent/SM_Descent_Toy.glb`, SHA-256 dichiarato `12716ccce9ec088abbdf3fde4059bba214f0359315e0fa031be9c58006aca459`. Prima di scegliere riconfermare versione in scena, diritti, priorità, #95, #96, #109 e nuove riserve. Nessuna diagnosi o modifica avviata. |

## Punto di ripresa

- Repository `eidolon-game/eidolon-main`, ramo `codex/asset-quality-valdris-02`, base `main` a `adb3f4ba07edd885ff24a4c2e19faa42d2294117`. [Commit dei sorgenti, del GLB e delle prove](https://github.com/eidolon-game/eidolon-main/commit/f33479c4936d6baec2716891c2897d325420e38c) `f33479c4936d6baec2716891c2897d325420e38c`. La revisione di consegna con la documentazione è registrata nel ticket.
- Master `valdris_recruit_sword` [Tools](https://github.com/eidolon-game/eidolon-tools/blob/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/art-fidelity/valdris/valdris_recruit_sword.glb) SHA-256 `30bb84e7ba8c8fd640952e9d39c19cbc33a4c5479478943721146588945e4e4e`. [Variante](ValdrisRecruitSword.glb) SHA-256 `0a13146b06a84069ce42aa4d5371b2740f8ae306d8cd7c79fe63809997804dff`. [Manifest](manifest.json) e [impronte](SHA256SUMS).
- [Diagnosi e confronti](README.md), [misure](proof/checks.json), [istruzioni di accettazione](acceptance.md). Valutare il costo maggiore e la presa reale prima di proporre l’uso in scena. Restano separati l’ID di catalogo e il modello effettivamente equipaggiato.
- Una sola revisione alla volta. Nessuna riserva successiva. Dopo la consegna attendere la decisione sulla sequenza e verificare di nuovo le dipendenze su GitHub.
