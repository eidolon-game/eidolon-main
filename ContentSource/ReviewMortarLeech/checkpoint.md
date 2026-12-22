# Sequenza delle revisioni 3D · 01

**MortarLeech · in revisione fuori motore**

[Ticket e riserva esclusiva #110](https://github.com/eidolon-game/eidolon-main/issues/110) · [diagnosi iniziale](https://github.com/eidolon-game/eidolon-main/issues/110#issuecomment-7931292358) · [prove e metodo](README.md) · [scheda riusabile](acceptance.md)

Simone è l’unico autore dei nuovi file in questa cartella e il responsabile dell’eventuale integrazione. Branch `codex/asset-quality-rattoppo-01`, base `adb3f4ba07edd885ff24a4c2e19faa42d2294117`. Il ticket e la PR identificano il commit consegnato. Il registro comune e i file esistenti sono invariati.

- Sorgente [R28 D](https://github.com/eidolon-game/eidolon-tools/blob/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/previews/review_visual/R28/MortarLeech_R28D.glb). Copia elaborata [MortarLeech.glb](MortarLeech.glb), SHA-256 `cc47fef8d02684e68af86ec51f9a49b3202abcfaaf5311b4df63adfa745d2122`. [Provenienza e impronte](manifest.json).
- Posa 65 a [65 mm prima](proof/near_before.png) e [dopo](proof/near_after.png), [18 mm prima](proof/game_before.png) e [dopo](proof/game_after.png). [Movimento da vicino](proof/near.mp4) e [a distanza](proof/game.mp4) in Blender. Le due viste di studio precedono la prova in gioco.
- [Controlli](proof/checks.json) su 145 pose e 231 viste nella finestra. Restano gli innesti prossimali, la verifica tra i campioni e la risposta dei materiali nella scena. Import e movimento UE 5.9.0 **NON ESEGUITI**. Prova separata a Brendon alla prima disponibilità autorizzata, senza subordinare #91 a questo studio.
- **Punto di ripresa** — attesa decisione di Simba. Nessuna riserva sulla voce successiva. Nessun avvio, modifica ulteriore o merge automatico.

## Coda indicativa in ordine di impatto

Ricognizione del primo tratto, senza ispezioni artistiche sugli altri modelli. Fonti in ordine di utilizzo — [registro di produzione](../../docs/studio/production/asset-register.md), [inventario dei modelli](../../docs/migration/asset.tsv), [manifest dei file effettivi](../FirstDescent/manifest.json), [registro equipaggiamento](../../Content/Eidolon/Equipment/registry.json), [stato delle consegne #91](https://github.com/eidolon-game/eidolon-main/issues/91). I conteggi di bestiario e armi del piano non dimostrano l’esistenza dei binari. Le voci sotto sono famiglie prioritarie e non un conteggio esaustivo. Rivalutare al nuovo SHA, dando precedenza a presenza in scena, vicinanza, frequenza e difetto documentato.

| Ordine | Stato e impatto | Evidenza e dipendenza |
| --- | --- | --- |
| 1 | Bloccati per questa revisione. Protagonista e avversario occupano la camera durante il minuto. | Kael R02, [registro pilota](../../docs/migration/risorse-pilota.md), e `ContentSource/FirstDescentRig/SK_CrawlerStrike.glb`. Movimento su [#104](https://github.com/eidolon-game/eidolon-main/pull/104) a `da77948f4fa35bef9ebcc1fe20c9bd2035e03a39`, prove in #94 e #101. Lasciare ai titolari. |
| 2 | Bloccati per il minuto e il lotto ambientale. Sala e varco occupano gran parte del campo. | `FirstDescent/SM_Descent_Catacombs.glb` e `SM_Descent_Grate.glb` da distinguere da arco, parete, pilastro e lastricato su [#108](https://github.com/eidolon-game/eidolon-main/issues/108), ramo `codex/assets-abisso-lotto-01`. Rispettare anche #93, #99 e #109. |
| 3 | Candidata a diagnosi. Spada da recluta, vicina e ricorrente se equipaggiata. | [Variante rifinita](https://github.com/eidolon-game/eidolon-tools/blob/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/art-fidelity/valdris/valdris_recruit_sword.glb), [controllo R07](../../Studio/Tools/docs/handoff/review-import.md). Confrontare prima l’identità della risorsa effettivamente usata. |
| 4 | Da classificare. Oggetto vicino alla camera nel passaggio narrativo, meno frequente. | `ContentSource/FirstDescent/SM_Descent_Toy.glb` è nel manifest con 3.244 triangoli. Presenza in scena, scala percepita e dipendenze di #95 da riconfermare. Nessun difetto dedotto dal solo conteggio. |
| 5 | Solo pianificati o assenti dal manifest esaminato. | Per esempio `equipment_spear_t1` è una specifica nel registro. Cercare una consegna identificabile prima di proporre la revisione. Nessuna nuova produzione da questa coda. |

**Già a standard** — nessuna ulteriore attribuzione su questa base. Per una risorsa conforme registrare la prova e saltare la modifica. **Da correggere** — per questa PR solo MortarLeech, per i tre difetti diagnosticati. Il vecchio derivato PBR della spada con UV collassate è già isolato in R07. Evitare di correggerlo di nuovo.

### Proposta a Simba, senza presa in carico

Prima scelta libera da ricontrollare, spada di Valdris [`previews/art-fidelity/valdris/valdris_recruit_sword.glb`](https://github.com/eidolon-game/eidolon-tools/blob/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/art-fidelity/valdris/valdris_recruit_sword.glb) a SHA-256 `30bb84e7ba8c8fd640952e9d39c19cbc33a4c5479478943721146588945e4e4e`, blob `b4f71312f2a0bf7317e2ca54d14d29ca115fc982`. Riscontro nel registro e nell’albero Tools. La densità UV resta da giudicare durante presa e rotazione. R07 distingue la geometria rifinita dalle otto UV già corrette sull’altra versione. Verificare con i responsabili quale file corrisponde a `equipment_sword_t1`, ricontrollare riserve e diritti, poi valutare la sola copia della spada se Simba lo dispone. Nessuna modifica al personaggio o all’impugnatura in gioco.
