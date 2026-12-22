# Eidolon · Preview integrata — registro di assemblaggio

**Stato del candidato: sorgenti assemblati in Git.** Nessun asset importato in Unreal da questo assemblaggio e nessuna scena collaudata su uno SHA preview.

- Responsabile integrazione: Simba, team Simone. Import Unreal e collaudo Win64: team Brendon.
- Ramo `codex/eidolon-preview-integrata`; base e ripiego `adb3f4ba07edd885ff24a4c2e19faa42d2294117`.
- [Riserva e riscontro Windows](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7958329727). Nessun merge in `main`, nessuna modifica al riferimento di [#92](https://github.com/eidolon-game/eidolon-main/issues/92).
- Canone: Valdris e Noah. La Gola rimane un progetto distinto e non viene importata in questa prova.

## Primo lotto da assemblare

| Ordine | Ingresso: PR e SHA sorgente | Contenuto e stato |
|---|---|---|
| 1 | [#103](https://github.com/eidolon-game/eidolon-main/pull/103) `6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3` | Logica S1; otto percorsi. Sorgente su Git. Verifiche fuori motore. |
| 2 | [#99](https://github.com/eidolon-game/eidolon-main/pull/99) `83ff574b598b6fd72806313807143b019b78b7e0` | Dodici percorsi Windows di supporto e prove. Dipende dalla logica S1 per la riproduzione assistita. Non prova che l’eseguibile parta. |
| 3 | [#113](https://github.com/eidolon-game/eidolon-main/pull/113) `084083948a30fbfc6e3acc910560b31b86f2fe99`; [#167](https://github.com/eidolon-game/eidolon-main/pull/167) `c2f5deace90b9306838c44e3a729d01d48894eda` | Fonti di catacombe, dormitorio, Veyr e tre studi di campagna. Render Blender disponibili; import, riferimenti di scena e resa in Unreal non verificati. La gola dello Strisciante non è leggibile frontalmente nel test sorgente. |
| 4 | [#193](https://github.com/eidolon-game/eidolon-main/pull/193) `1697b8eaa2c99e5263f8970b95cfb645d87e9804` | Dieci sorgenti audio in `Studio/Tools/audio/campagna/`; 12 test fuori motore riportati. Nessun WAV aggiunto da questa PR, nessun collegamento runtime verificato. Impronta SHA-256 del manifest sorgente `19776cbe8fe2dd524215a6fb3b0a54a537912dcc382e6a659f5f225ff7d84a74`. |
| 5 | [#189](https://github.com/eidolon-game/eidolon-main/pull/189) `413e4497e22a92be6003ed70b769f86485b9c7db`; [#183](https://github.com/eidolon-game/eidolon-main/pull/183) `218491a371157622d8ae86e9aa294c17458427b7` | 43 documenti Regia e registro QA: riferimenti per la revisione, non contenuti già visibili nel gioco. |
| 6 | [#191](https://github.com/eidolon-game/eidolon-main/pull/191) `8f1a548aa99d1c453e2d98cc1af8409459879fa5` | Catalogo e anteprima IT/EN. Test fuori motore; proposte EN da validare e da collegare alle scene, non sostituzioni canoniche. |

Sono presenti anche i lettori Windows #96–#98, le fonti movimento #104, gli audio del minuto #105, la regia iniziale #111 e le fonti separate A/B #119/#121 e salto #151. Le fonti A/B non sono attivate nel riferimento M1. Tutte le altre PR vengono valutate separatamente; non sono implicitamente incluse. Le PR #165/#175 e le relative correzioni rimangono fuori finché i P0 non sono chiusi; #107/#159 seguono il proprio iter. Non includere salvataggi, pacchetti generati, file di avvio locali, asset riservati o materiali senza diritti verificati.

## Consegna a Windows

Prima di consegnare, aggiungere il confronto Git dei percorsi inclusi/esclusi per contributo, le impronte degli input condivisibili, le istruzioni d’import e i percorsi previsti in UE. Nel ticket fissare SHA e tree remoti della consegna. Per ogni asset usare tre colonne distinte: **sorgente presente**, **importato e referenziato in scena**, **osservato in gioco sullo SHA consegnato**. Registrare dipendenze in ordine e identificatori concordati per i beni non pubblicabili; non copiare il materiale sul remoto.

Il riferimento Windows `4bdeba63709d7b52081ec76d3ef17914f84208bc`, tree `9a55162b674132837187d281c33031205952220d`, è locale al team Brendon. Le 72 dipendenze dichiarate per quel collaudo non sono una distinta verificata della preview e il commit locale non è un target di checkout remoto.

Ordine di accettazione: verifica del diff e delle dipendenze; prove portabili su SHA; **dopo M1**, checkout isolato Windows, UE 5.9.0, import e collegamenti; poi compilazione, avvio, prova assistita e prova umana distinte. ZIP autonomo e ripresa del salvataggio sono verifiche separate. Nessun secondo avvio Unreal simultaneo. Stato iniziale di tutte le prove svolte sul ramo preview: **NON ESEGUITO**.

## Inventario effettivo dei percorsi inclusi

<details>
<summary>PR #103 · 6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3 · 8 percorsi</summary>

- `Source/Eidolon/EidolonAbyssFloorGameMode.cpp`
- `Source/Eidolon/EidolonAbyssFloorGameMode.h`
- `Source/Eidolon/EidolonCampaignSubsystem.cpp`
- `Source/Eidolon/Quest/EidolonMinuteRules.h`
- `Source/Eidolon/World/EidolonCampaignProbe.h`
- `docs/game/first-descent-minute.md`
- `tests/first_descent_minute.cpp`
- `tests/test_first_descent_minute.py`

</details>

<details>
<summary>PR #99 · 83ff574b598b6fd72806313807143b019b78b7e0 · 12 percorsi</summary>

- `Source/Eidolon/Private/WindowsQA/PrimaDiscesaQA.cpp`
- `Source/Eidolon/Private/WindowsQA/PrimaDiscesaQA.h`
- `Tools/Win64/Compila.ps1`
- `Tools/Win64/Confeziona.ps1`
- `Tools/Win64/Gesti.py`
- `Tools/Win64/PrimaDiscesa.ps1`
- `Tools/Win64/Sessione.ps1`
- `Tools/Win64/Suono.py`
- `Tools/Win64/VerificaPreview.ps1`
- `tests/test_eidolon_gesti.py`
- `tests/test_eidolon_preview.py`
- `tests/test_eidolon_suono.py`

</details>

<details>
<summary>PR #113 · 084083948a30fbfc6e3acc910560b31b86f2fe99 · 141 percorsi</summary>

- `ContentSource/FirstDescentDormLamp/README.md`
- `ContentSource/FirstDescentDormLamp/SHA256SUMS`
- `ContentSource/FirstDescentDormLamp/SM_Dorm_Lume.blend`
- `ContentSource/FirstDescentDormLamp/SM_Dorm_Lume.glb`
- `ContentSource/FirstDescentDormLamp/UCX_SM_Dorm_Lume.glb`
- `ContentSource/FirstDescentDormLamp/build.py`
- `ContentSource/FirstDescentDormLamp/compare.py`
- `ContentSource/FirstDescentDormLamp/inspect_asset.py`
- `ContentSource/FirstDescentDormLamp/manifest.json`
- `ContentSource/FirstDescentDormLamp/proof/confronto.json`
- `ContentSource/FirstDescentDormLamp/proof/gioco.png`
- `ContentSource/FirstDescentDormLamp/proof/senza.png`
- `ContentSource/FirstDescentDormLamp/proof/vicino.png`
- `ContentSource/FirstDescentDormLamp/render.py`
- `ContentSource/FirstDescentDormLamp/room.py`
- `ContentSource/FirstDescentDormLamp/surfaces.py`
- `ContentSource/FirstDescentDormLamp/textures/Brass_BaseColor.png`
- `ContentSource/FirstDescentDormLamp/textures/Brass_Normal.png`
- `ContentSource/FirstDescentDormLamp/textures/Brass_ORM.png`
- `ContentSource/FirstDescentDormLamp/textures/Iron_BaseColor.png`
- `ContentSource/FirstDescentDormLamp/textures/Iron_Normal.png`
- `ContentSource/FirstDescentDormLamp/textures/Iron_ORM.png`
- `ContentSource/FirstDescentDormLamp/textures/Mica_BaseColor.png`
- `ContentSource/FirstDescentDormLamp/textures/Mica_Normal.png`
- `ContentSource/FirstDescentDormLamp/textures/Mica_ORM.png`
- `ContentSource/FirstDescentDormLamp/verify.py`
- `ContentSource/FirstDescentDormLamp/workshop.py`
- `ContentSource/FirstDescentStone/README.md`
- `ContentSource/FirstDescentStone/SHA256SUMS`
- `ContentSource/FirstDescentStone/SM_A01_Arco.blend`
- `ContentSource/FirstDescentStone/SM_A01_Arco.glb`
- `ContentSource/FirstDescentStone/SM_A01_Lastricato.blend`
- `ContentSource/FirstDescentStone/SM_A01_Lastricato.glb`
- `ContentSource/FirstDescentStone/SM_A01_Parete.blend`
- `ContentSource/FirstDescentStone/SM_A01_Parete.glb`
- `ContentSource/FirstDescentStone/SM_A01_Pilastro.blend`
- `ContentSource/FirstDescentStone/SM_A01_Pilastro.glb`
- `ContentSource/FirstDescentStone/UCX_SM_A01_Arco.glb`
- `ContentSource/FirstDescentStone/UCX_SM_A01_Lastricato.glb`
- `ContentSource/FirstDescentStone/UCX_SM_A01_Parete.glb`
- `ContentSource/FirstDescentStone/UCX_SM_A01_Pilastro.glb`
- `ContentSource/FirstDescentStone/build.py`
- `ContentSource/FirstDescentStone/manifest.json`
- `ContentSource/FirstDescentStone/proof/Arco_gioco.jpg`
- `ContentSource/FirstDescentStone/proof/Arco_vicino.jpg`
- `ContentSource/FirstDescentStone/proof/Lastricato_gioco.jpg`
- `ContentSource/FirstDescentStone/proof/Lastricato_vicino.jpg`
- `ContentSource/FirstDescentStone/proof/Parete_gioco.jpg`
- `ContentSource/FirstDescentStone/proof/Parete_vicino.jpg`
- `ContentSource/FirstDescentStone/proof/Pilastro_gioco.jpg`
- `ContentSource/FirstDescentStone/proof/Pilastro_vicino.jpg`
- `ContentSource/FirstDescentStone/proof/asse_2055.jpg`
- `ContentSource/FirstDescentStone/proof/asse_2500.jpg`
- `ContentSource/FirstDescentStone/proof/insieme.jpg`
- `ContentSource/FirstDescentStone/proof/spalla_parete.jpg`
- `ContentSource/FirstDescentStone/render.py`
- `ContentSource/FirstDescentStone/surfaces.py`
- `ContentSource/FirstDescentStone/textures/Metal_BaseColor.png`
- `ContentSource/FirstDescentStone/textures/Metal_Normal.png`
- `ContentSource/FirstDescentStone/textures/Metal_ORM.png`
- `ContentSource/FirstDescentStone/textures/Stone_BaseColor.png`
- `ContentSource/FirstDescentStone/textures/Stone_Normal.png`
- `ContentSource/FirstDescentStone/textures/Stone_ORM.png`
- `ContentSource/FirstDescentStone/verify.py`
- `ContentSource/FirstDescentVeyrClothes/README.md`
- `ContentSource/FirstDescentVeyrClothes/SHA256SUMS`
- `ContentSource/FirstDescentVeyrClothes/SM_Veyr_Abiti.blend`
- `ContentSource/FirstDescentVeyrClothes/SM_Veyr_Abiti.glb`
- `ContentSource/FirstDescentVeyrClothes/UCX_SM_Veyr_Abiti.glb`
- `ContentSource/FirstDescentVeyrClothes/build.py`
- `ContentSource/FirstDescentVeyrClothes/manifest.json`
- `ContentSource/FirstDescentVeyrClothes/maps.py`
- `ContentSource/FirstDescentVeyrClothes/proof/gioco.png`
- `ContentSource/FirstDescentVeyrClothes/proof/vicino.png`
- `ContentSource/FirstDescentVeyrClothes/render.py`
- `ContentSource/FirstDescentVeyrClothes/textures/Braid_BaseColor.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Braid_Normal.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Braid_ORM.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Linen_BaseColor.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Linen_Normal.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Linen_ORM.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Madder_BaseColor.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Madder_Normal.png`
- `ContentSource/FirstDescentVeyrClothes/textures/Madder_ORM.png`
- `ContentSource/FirstDescentVeyrClothes/verify.py`
- `ContentSource/FirstDescentVeyrDrawing/README.md`
- `ContentSource/FirstDescentVeyrDrawing/SHA256SUMS`
- `ContentSource/FirstDescentVeyrDrawing/SM_Veyr_Disegno.blend`
- `ContentSource/FirstDescentVeyrDrawing/SM_Veyr_Disegno.glb`
- `ContentSource/FirstDescentVeyrDrawing/UCX_SM_Veyr_Disegno.glb`
- `ContentSource/FirstDescentVeyrDrawing/build.py`
- `ContentSource/FirstDescentVeyrDrawing/home.py`
- `ContentSource/FirstDescentVeyrDrawing/manifest.json`
- `ContentSource/FirstDescentVeyrDrawing/maps.py`
- `ContentSource/FirstDescentVeyrDrawing/paper.py`
- `ContentSource/FirstDescentVeyrDrawing/proof/gioco.png`
- `ContentSource/FirstDescentVeyrDrawing/proof/vicino.png`
- `ContentSource/FirstDescentVeyrDrawing/render.py`
- `ContentSource/FirstDescentVeyrDrawing/textures/Drawing_BaseColor.png`
- `ContentSource/FirstDescentVeyrDrawing/textures/Drawing_Normal.png`
- `ContentSource/FirstDescentVeyrDrawing/textures/Drawing_ORM.png`
- `ContentSource/FirstDescentVeyrDrawing/textures/Paper_BaseColor.png`
- `ContentSource/FirstDescentVeyrDrawing/textures/Paper_Normal.png`
- `ContentSource/FirstDescentVeyrDrawing/textures/Paper_ORM.png`
- `ContentSource/FirstDescentVeyrDrawing/verify.py`
- `ContentSource/FirstDescentVeyrRecord/README.md`
- `ContentSource/FirstDescentVeyrRecord/SHA256SUMS`
- `ContentSource/FirstDescentVeyrRecord/SM_Veyr_Nascite.blend`
- `ContentSource/FirstDescentVeyrRecord/SM_Veyr_Nascite.glb`
- `ContentSource/FirstDescentVeyrRecord/UCX_SM_Veyr_Nascite.glb`
- `ContentSource/FirstDescentVeyrRecord/build.py`
- `ContentSource/FirstDescentVeyrRecord/manifest.json`
- `ContentSource/FirstDescentVeyrRecord/maps.py`
- `ContentSource/FirstDescentVeyrRecord/placement.py`
- `ContentSource/FirstDescentVeyrRecord/proof/gioco.png`
- `ContentSource/FirstDescentVeyrRecord/proof/insieme.png`
- `ContentSource/FirstDescentVeyrRecord/proof/pose.json`
- `ContentSource/FirstDescentVeyrRecord/proof/vicino.png`
- `ContentSource/FirstDescentVeyrRecord/render.py`
- `ContentSource/FirstDescentVeyrRecord/textures/Clasp_BaseColor.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Clasp_Normal.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Clasp_ORM.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Edge_BaseColor.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Edge_Normal.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Edge_ORM.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Folio_BaseColor.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Folio_Normal.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Folio_ORM.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Hide_BaseColor.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Hide_Normal.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Hide_ORM.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Ribbon_BaseColor.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Ribbon_Normal.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Ribbon_ORM.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Verso_BaseColor.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Verso_Normal.png`
- `ContentSource/FirstDescentVeyrRecord/textures/Verso_ORM.png`
- `ContentSource/FirstDescentVeyrRecord/verify.py`
- `docs/studio/production/abisso-lotto-01.md`
- `docs/studio/production/asset-register.md`
- `docs/studio/production/prima-discesa-catalogo-3d.md`

</details>

<details>
<summary>PR #167 · c2f5deace90b9306838c44e3a729d01d48894eda · 96 percorsi</summary>

- `ContentSource/CampaignAegis/README.md`
- `ContentSource/CampaignAegis/SHA256SUMS`
- `ContentSource/CampaignAegis/SM_AegisSeal.blend`
- `ContentSource/CampaignAegis/SM_AegisSeal.glb`
- `ContentSource/CampaignAegis/UCX_SM_AegisSeal.glb`
- `ContentSource/CampaignAegis/build.py`
- `ContentSource/CampaignAegis/fit.py`
- `ContentSource/CampaignAegis/manifest.json`
- `ContentSource/CampaignAegis/patina.py`
- `ContentSource/CampaignAegis/portrait.py`
- `ContentSource/CampaignAegis/proof/back_rim_B.png`
- `ContentSource/CampaignAegis/proof/back_soft_B.png`
- `ContentSource/CampaignAegis/proof/blockout.glb`
- `ContentSource/CampaignAegis/proof/close_rim_A.png`
- `ContentSource/CampaignAegis/proof/close_rim_B.png`
- `ContentSource/CampaignAegis/proof/close_soft_A.png`
- `ContentSource/CampaignAegis/proof/close_soft_B.png`
- `ContentSource/CampaignAegis/proof/contact.json`
- `ContentSource/CampaignAegis/proof/game_rim_A.png`
- `ContentSource/CampaignAegis/proof/game_rim_B.png`
- `ContentSource/CampaignAegis/proof/game_soft_A.png`
- `ContentSource/CampaignAegis/proof/game_soft_B.png`
- `ContentSource/CampaignAegis/textures/CastBronze_BaseColor.png`
- `ContentSource/CampaignAegis/textures/CastBronze_Normal.png`
- `ContentSource/CampaignAegis/textures/CastBronze_ORM.png`
- `ContentSource/CampaignAegis/textures/ColdEnamel_BaseColor.png`
- `ContentSource/CampaignAegis/textures/ColdEnamel_Normal.png`
- `ContentSource/CampaignAegis/textures/ColdEnamel_ORM.png`
- `ContentSource/CampaignAegis/textures/Electrum_BaseColor.png`
- `ContentSource/CampaignAegis/textures/Electrum_Normal.png`
- `ContentSource/CampaignAegis/textures/Electrum_ORM.png`
- `ContentSource/CampaignAegis/textures/RaisedBrass_BaseColor.png`
- `ContentSource/CampaignAegis/textures/RaisedBrass_Normal.png`
- `ContentSource/CampaignAegis/textures/RaisedBrass_ORM.png`
- `ContentSource/CampaignNoahSword/README.md`
- `ContentSource/CampaignNoahSword/SHA256SUMS`
- `ContentSource/CampaignNoahSword/SM_NoahWoodenSword.blend`
- `ContentSource/CampaignNoahSword/SM_NoahWoodenSword.glb`
- `ContentSource/CampaignNoahSword/UCX_SM_NoahWoodenSword.glb`
- `ContentSource/CampaignNoahSword/build.py`
- `ContentSource/CampaignNoahSword/contact.py`
- `ContentSource/CampaignNoahSword/inspect_asset.py`
- `ContentSource/CampaignNoahSword/manifest.json`
- `ContentSource/CampaignNoahSword/proof/back_rim_B.png`
- `ContentSource/CampaignNoahSword/proof/back_soft_B.png`
- `ContentSource/CampaignNoahSword/proof/close_rim_A.png`
- `ContentSource/CampaignNoahSword/proof/close_rim_B.png`
- `ContentSource/CampaignNoahSword/proof/close_soft_A.png`
- `ContentSource/CampaignNoahSword/proof/close_soft_B.png`
- `ContentSource/CampaignNoahSword/proof/contact.json`
- `ContentSource/CampaignNoahSword/proof/fit.glb`
- `ContentSource/CampaignNoahSword/proof/game_rim_A.png`
- `ContentSource/CampaignNoahSword/proof/game_rim_B.png`
- `ContentSource/CampaignNoahSword/proof/game_soft_A.png`
- `ContentSource/CampaignNoahSword/proof/game_soft_B.png`
- `ContentSource/CampaignNoahSword/surfaces.py`
- `ContentSource/CampaignNoahSword/textures/Hemp_BaseColor.png`
- `ContentSource/CampaignNoahSword/textures/Hemp_Normal.png`
- `ContentSource/CampaignNoahSword/textures/Hemp_ORM.png`
- `ContentSource/CampaignNoahSword/textures/SplitAsh_BaseColor.png`
- `ContentSource/CampaignNoahSword/textures/SplitAsh_Normal.png`
- `ContentSource/CampaignNoahSword/textures/SplitAsh_ORM.png`
- `ContentSource/CampaignNoahSword/views.py`
- `ContentSource/CampaignNoahSword/workshop.py`
- `ContentSource/CampaignThroat/README.md`
- `ContentSource/CampaignThroat/SHA256SUMS`
- `ContentSource/CampaignThroat/SK_CrawlerThroatStudy.blend`
- `ContentSource/CampaignThroat/SK_CrawlerThroatStudy.glb`
- `ContentSource/CampaignThroat/clip.sh`
- `ContentSource/CampaignThroat/contrast.py`
- `ContentSource/CampaignThroat/coverage.py`
- `ContentSource/CampaignThroat/manifest.json`
- `ContentSource/CampaignThroat/occlusion.py`
- `ContentSource/CampaignThroat/proof/centre_A.png`
- `ContentSource/CampaignThroat/proof/centre_B.png`
- `ContentSource/CampaignThroat/proof/close_rim_A.png`
- `ContentSource/CampaignThroat/proof/close_rim_B.png`
- `ContentSource/CampaignThroat/proof/close_soft_A.png`
- `ContentSource/CampaignThroat/proof/close_soft_B.png`
- `ContentSource/CampaignThroat/proof/compare.mp4`
- `ContentSource/CampaignThroat/proof/contrast.json`
- `ContentSource/CampaignThroat/proof/coverage.json`
- `ContentSource/CampaignThroat/proof/game_rim_A.png`
- `ContentSource/CampaignThroat/proof/game_rim_B.png`
- `ContentSource/CampaignThroat/proof/game_soft_A.png`
- `ContentSource/CampaignThroat/proof/game_soft_B.png`
- `ContentSource/CampaignThroat/proof/mask.json`
- `ContentSource/CampaignThroat/proof/right_A.png`
- `ContentSource/CampaignThroat/proof/right_B.png`
- `ContentSource/CampaignThroat/render.py`
- `ContentSource/CampaignThroat/surface.py`
- `ContentSource/CampaignThroat/textures/Throat_BaseColor.png`
- `ContentSource/CampaignThroat/textures/Throat_Normal.png`
- `ContentSource/CampaignThroat/textures/Throat_ORM.png`
- `ContentSource/CampaignThroat/verify.py`
- `docs/studio/production/campagna-standard-visivo.md`

</details>

<details>
<summary>PR #183 · 218491a371157622d8ae86e9aa294c17458427b7 · 1 percorsi</summary>

- `docs/game/registro-qualita-campagna.md`

</details>

<details>
<summary>PR #189 · 413e4497e22a92be6003ed70b769f86485b9c7db · 43 percorsi</summary>

- `docs/game/regia-campagna/Eidolon-C7-Riven.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B01-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B02-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B03-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B04-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B05-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B06-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B07-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B08-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B09-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B10-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B11-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B12-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B13-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B14-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B15-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/B16-Produzione.md`
- `docs/game/regia-campagna/Eidolon-Produzione/Collaudo.md`
- `docs/game/regia-campagna/Eidolon-Produzione/Incrocio.md`
- `docs/game/regia-campagna/Eidolon-Produzione/Simone.md`
- `docs/game/regia-campagna/Eidolon-Produzione/Stato.md`
- `docs/game/regia-campagna/Eidolon-Regia/01-Indice.md`
- `docs/game/regia-campagna/Eidolon-Regia/B01.md`
- `docs/game/regia-campagna/Eidolon-Regia/B02.md`
- `docs/game/regia-campagna/Eidolon-Regia/B03.md`
- `docs/game/regia-campagna/Eidolon-Regia/B04.md`
- `docs/game/regia-campagna/Eidolon-Regia/B05.md`
- `docs/game/regia-campagna/Eidolon-Regia/B06.md`
- `docs/game/regia-campagna/Eidolon-Regia/B07.md`
- `docs/game/regia-campagna/Eidolon-Regia/B08.md`
- `docs/game/regia-campagna/Eidolon-Regia/B09.md`
- `docs/game/regia-campagna/Eidolon-Regia/B10.md`
- `docs/game/regia-campagna/Eidolon-Regia/B11.md`
- `docs/game/regia-campagna/Eidolon-Regia/B12.md`
- `docs/game/regia-campagna/Eidolon-Regia/B13.md`
- `docs/game/regia-campagna/Eidolon-Regia/B14.md`
- `docs/game/regia-campagna/Eidolon-Regia/B15.md`
- `docs/game/regia-campagna/Eidolon-Regia/B16.md`
- `docs/game/regia-campagna/Eidolon-Regia/Piani.md`
- `docs/game/regia-campagna/Eidolon-Regia/Registro.md`
- `docs/game/regia-campagna/Eidolon-Regia/Riferimenti.md`
- `docs/game/regia-campagna/Eidolon-Regia/Verifiche.md`
- `docs/game/regia-campagna/README.md`

</details>

<details>
<summary>PR #191 · 8f1a548aa99d1c453e2d98cc1af8409459879fa5 · 9 percorsi</summary>

- `docs/game/testi-it-en/README.md`
- `docs/game/testi-it-en/anteprima.html`
- `docs/game/testi-it-en/catalogo.json`
- `docs/game/testi-it-en/esiti.json`
- `docs/game/testi-it-en/manifest.json`
- `docs/game/testi-it-en/mappa.json`
- `docs/game/testi-it-en/prove_lettura.py`
- `docs/game/testi-it-en/regia.json`
- `docs/game/testi-it-en/verifica.py`

</details>

<details>
<summary>PR #193 · 1697b8eaa2c99e5263f8970b95cfb645d87e9804 · 10 percorsi</summary>

- `Studio/Tools/audio/campagna/README.md`
- `Studio/Tools/audio/campagna/dopo_il_varco.py`
- `Studio/Tools/audio/campagna/indice.json`
- `Studio/Tools/audio/campagna/manifest.json`
- `Studio/Tools/audio/campagna/mappa.md`
- `Studio/Tools/audio/campagna/partiture.py`
- `Studio/Tools/audio/campagna/render.py`
- `Studio/Tools/audio/campagna/sintesi.py`
- `Studio/Tools/audio/campagna/test_verifica.py`
- `Studio/Tools/audio/campagna/verifica.py`

</details>

<details>
<summary>PR #96 · cd33e9b7a54fea8e5360d63bb2f3f5629232b5de · 2 percorsi</summary>

- `scripts/qa_win64/ripresa.py`
- `tests/test_qa_win64_ripresa.py`

</details>

<details>
<summary>PR #97 · 44866a6a0bfdcac4792c478b95431da9f2d4849c · 2 percorsi</summary>

- `scripts/qa_win64/sala.py`
- `tests/test_qa_win64_sala.py`

</details>

<details>
<summary>PR #98 · d2eb39fedb69400c43abb081f6c62f4290e46f5b · 4 percorsi</summary>

- `scripts/qa_win64/importa_minuto.py`
- `scripts/qa_win64/risorse.py`
- `tests/test_qa_win64_importa_minuto.py`
- `tests/test_qa_win64_risorse.py`

</details>

<details>
<summary>PR #104 · da77948f4fa35bef9ebcc1fe20c9bd2035e03a39 · 5 percorsi</summary>

- `ContentSource/FirstDescentMotion/README.md`
- `ContentSource/FirstDescentMotion/SK_CrawlerMotion.glb`
- `ContentSource/FirstDescentMotion/manifest.json`
- `Studio/Tools/scripts/creatures/first_descent_motion.py`
- `tests/test_first_descent_motion.py`

</details>

<details>
<summary>PR #105 · 643abaf041ee120336fbdf90a75607d6006f8965 · 15 percorsi</summary>

- `ContentSource/FirstDescentAudio/README.md`
- `ContentSource/FirstDescentAudio/manifest.json`
- `ContentSource/FirstDescentAudio/sfx_combat_hit.wav`
- `ContentSource/FirstDescentAudio/sfx_combat_parry.wav`
- `ContentSource/FirstDescentAudio/sfx_combat_telegraph.wav`
- `ContentSource/FirstDescentAudio/sfx_crawler_bite.wav`
- `ContentSource/FirstDescentAudio/sfx_footstep_stone.wav`
- `ContentSource/FirstDescentAudio/sfx_gate_open.wav`
- `ContentSource/FirstDescentAudio/sfx_kael_dodge.wav`
- `ContentSource/FirstDescentAudio/sfx_kael_jump.wav`
- `ContentSource/FirstDescentAudio/sfx_kael_land.wav`
- `ContentSource/FirstDescentAudio/sfx_room_exit.wav`
- `ContentSource/FirstDescentAudio/sfx_weapon_sword.wav`
- `Studio/Tools/scripts/audio/render_first_descent_minute.py`
- `tests/test_first_descent_audio.py`

</details>

<details>
<summary>PR #111 · b11d418b85cd27a3121c578bbd58a20e4ada7b25 · 1 percorsi</summary>

- `docs/game/prima-discesa-regia-cinque-minuti.md`

</details>

<details>
<summary>PR #151 · 2ad887bb0bdf1381e02682185f36e83bc6752758 · 9 percorsi</summary>

- `ContentSource/KaelJump/A_Kael_Jump.glb`
- `ContentSource/KaelJump/README.md`
- `ContentSource/KaelJump/SHA256SUMS`
- `ContentSource/KaelJump/checkpoint.md`
- `ContentSource/KaelJump/jump.py`
- `ContentSource/KaelJump/proof/checks.json`
- `ContentSource/KaelJump/proof/jump.mp4`
- `ContentSource/KaelJump/proof/poses.png`
- `ContentSource/KaelJump/verify.py`

</details>

<details>
<summary>PR #119 · 004509def49461259b2aa494f93538ef0803b2e6 · 19 percorsi</summary>

- `ContentSource/ReviewGrate/Grate.glb`
- `ContentSource/ReviewGrate/README.md`
- `ContentSource/ReviewGrate/SHA256SUMS`
- `ContentSource/ReviewGrate/acceptance.md`
- `ContentSource/ReviewGrate/build.py`
- `ContentSource/ReviewGrate/checkpoint.md`
- `ContentSource/ReviewGrate/manifest.json`
- `ContentSource/ReviewGrate/proof/approach.mp4`
- `ContentSource/ReviewGrate/proof/checks.json`
- `ContentSource/ReviewGrate/proof/detail_after.png`
- `ContentSource/ReviewGrate/proof/detail_before.png`
- `ContentSource/ReviewGrate/proof/game_after.png`
- `ContentSource/ReviewGrate/proof/game_before.png`
- `ContentSource/ReviewGrate/proof/near_after.png`
- `ContentSource/ReviewGrate/proof/near_before.png`
- `ContentSource/ReviewGrate/proof/open.png`
- `ContentSource/ReviewGrate/render.py`
- `ContentSource/ReviewGrate/surfaces.py`
- `ContentSource/ReviewGrate/verify.py`

</details>

<details>
<summary>PR #121 · 0071deac630494475ec3cf1aae143e95efc2c0b1 · 20 percorsi</summary>

- `ContentSource/ReviewCatacombStone/Catacombs.glb`
- `ContentSource/ReviewCatacombStone/README.md`
- `ContentSource/ReviewCatacombStone/SHA256SUMS`
- `ContentSource/ReviewCatacombStone/acceptance.md`
- `ContentSource/ReviewCatacombStone/build.py`
- `ContentSource/ReviewCatacombStone/checkpoint.md`
- `ContentSource/ReviewCatacombStone/manifest.json`
- `ContentSource/ReviewCatacombStone/proof/approach.mp4`
- `ContentSource/ReviewCatacombStone/proof/checks.json`
- `ContentSource/ReviewCatacombStone/proof/detail_after.png`
- `ContentSource/ReviewCatacombStone/proof/detail_before.png`
- `ContentSource/ReviewCatacombStone/proof/encounter_after.png`
- `ContentSource/ReviewCatacombStone/proof/encounter_before.png`
- `ContentSource/ReviewCatacombStone/proof/floor_after.png`
- `ContentSource/ReviewCatacombStone/proof/floor_before.png`
- `ContentSource/ReviewCatacombStone/proof/wall_after.png`
- `ContentSource/ReviewCatacombStone/proof/wall_before.png`
- `ContentSource/ReviewCatacombStone/render.py`
- `ContentSource/ReviewCatacombStone/stone.py`
- `ContentSource/ReviewCatacombStone/verify.py`

</details>

Verifica strutturale: 397 percorsi da 17 PR riprodotti senza collisioni, più questo registro. I riferimenti Git non sostituiscono le impronte dei pacchetti o delle dipendenze fuori Git.
