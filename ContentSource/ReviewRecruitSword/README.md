# Valdris · Spada da recluta

[Ticket #114](https://github.com/eidolon-game/eidolon-main/issues/114) · [GLB di studio](ValdrisRecruitSword.glb) · [Controlli](proof/checks.json) · [Prova UE proposta](acceptance.md) · [Coda](checkpoint.md) · [Provenienza](manifest.json)

**Revisione 02 in Blender.** La guardia ora segue un arco continuo. La presa si raccorda a entrambe le ghiere. Nella rotazione a 3,50 m il centro della lama si distingue meglio dai bordi in 46 fotogrammi su 48, secondo la misura sotto. **Import UE 5.9.0 e prova con Kael NON ESEGUITI.** La bozza lascia invariata la demo.

| Confronto di studio | Master rifinito | Revisione 02 |
| --- | --- | --- |
| [Presa in movimento](proof/near.mp4) · 68 mm | [![Presa, master](proof/near_before.png)](proof/near_before.png) | [![Presa, variante](proof/near_after.png)](proof/near_after.png) |
| Figura intera · 53 mm | [![Figura intera, master](proof/full_before.png)](proof/full_before.png) | [![Figura intera, variante](proof/full_after.png)](proof/full_after.png) |
| [Rotazione a 3,50 m](proof/game.mp4) · 18 mm | [![Distanza nominale, master](proof/game_before.png)](proof/game_before.png) | [![Distanza nominale, variante](proof/game_after.png)](proof/game_after.png) |

Nei filmati il master è a sinistra. Per la distanza nominale aprire i PNG a dimensione reale. Il filmato affianca i due ritagli centrali di 600 × 540 pixel senza ingrandimento.

## Cosa cambia

[Diagnosi precedente alla modifica](https://github.com/eidolon-game/eidolon-main/issues/114#issuecomment-7932021870). Il [sorgente modificabile](build.py) importa il master verificato, lavora sulle mesh della copia e genera le [superfici](surfaces.py). Tutte le riprese sono successive alla riapertura dei GLB.

1. **Guardia e pomo.** I bracci del master intersecano il blocco centrale lasciando scalini visibili. Una superficie unica collega i terminali rialzati. Due labbri più chiari seguono il bronzo scavato, il pomo riprende la stessa finitura in una ruota smussata. Restano i sei ribattini. Il piccolo punzone è un motivo originale proposto per lo studio, senza attribuzione narrativa.
2. **Presa.** Le nove costole separate rientravano nel blocco di pelle sui fianchi. Il gruppo del pomo era staccato. Sul master la minima distanza campionata dai vertici della ghiera inferiore alla presa era 1,83 mm, da quelli della superiore alla guardia 1 mm. La nuova superficie segue nove giri, si stringe alle estremità e si inserisce nelle sedi delle ghiere. Il rilievo si legge durante la rotazione. La grana resta regolare in alcuni tratti.
3. **Lama.** A distanza il riflesso tendeva a unificare le facce. Da vicino la trama si stirava sui bordi. Proiezioni UV alla stessa scala fisica, centro satinato e bordi più chiari separano i materiali. Le posizioni della lama, le scheggiature e i triangoli assegnati a ciascuna finitura rimangono identici. Le UV sono ripetute per materiale. Non sono un secondo canale per le luci precalcolate.

## Risultati ripetibili

| Misura | Master | Revisione 02 |
| --- | ---: | ---: |
| Gruppi separati secondo le intersezioni fra parti | 2 | 1 |
| Triangoli della lama con stiramento UV oltre 8 | 310 / 670 | 0 / 670 |
| Stiramento massimo della lama | 226,85 | 1,16 |
| Rapporto P95/P05 della densità UV sul modello | 23,63 | 1,18 |
| Differenza di luminosità nel PNG a 3,50 m, lineare | 0,069 | 0,492 |
| Differenza mediana nel filmato, valori RGB codificati | 0,166 | 0,415 |
| Differenza minima nel filmato | 0,030 | 0,263 |
| Mesh / primitive con tangenti | 23 / 24 | 12 / 13 |
| Triangoli / dimensione GLB in byte | 10.410 / 1.566.812 | 32.490 / 5.241.008 |
| Materiali / immagini incorporate | 4 / 12 | 4 / 12 |

**Lettura.** [render.py](render.py) usa Blender 4.3.2 Linux, Cycles CPU, AgX Medium High Contrast, esposizione 0, stesse quattro sorgenti e fondale. Posizioni fisse, sensore 36 mm. Distanze dal punto di mira 0,74 m, 1,84 m e 3,50 m. Il campo di 90° orizzontali è una scelta di studio. Il [braccio nominale](../../Source/Eidolon/EidolonCharacter.cpp) fornisce solo la distanza indicativa. PNG fino a 96 campioni, clip fino a 12, senza riduzione del rumore. È visibile grana nei riflessi laterali. Il dettaglio taglia la lama. Nei due secondi a 24 fps il modello rigido ruota attorno al punto medio delle ghiere, senza mano o animazione incorporata.

**Misura fotografica.** [verify.py](verify.py) proietta raggi al centro del pixel sulla lama tra le quote proiettate di 165 e 780 mm. Le facce delle due finiture sono le stesse nei GLB. Almeno 817 pixel centrali e 557 di bordo per posa. Differenza assoluta tra le mediane di 0,2126 R + 0,7152 G + 0,0722 B su scala 0–1. I PNG sono letti in lineare in Blender, il filmato in RGB codificato dopo decodifica FFmpeg. Confrontare solo valori della stessa riga. I fotogrammi 12 e 20, contando da zero, favoriscono il master. La misura descrive questo movimento sotto queste luci e non quantifica il distacco dallo sfondo.

**Geometria.** Il rapporto fra i valori singolari della trasformazione locale dal triangolo alle UV misura lo stiramento. La media geometrica misura la densità relativa in unità UV per metro, percentili per triangolo. Le soglie esplorative 8 e 4 provengono da [R07](../../Studio/Tools/docs/handoff/review-import.md). Nessuna UV collassata in entrambi i modelli. Nessuna correzione del vecchio derivato PBR. Il test BVH esclude per le auto-intersezioni i triangoli con angoli coincidenti. Nella variante trova solo le 11 coppie previste di superfici inserite una nell’altra. Le distanze puntuali nel rapporto non misurano il vuoto fra due superfici che si intersecano. Restano da verificare profondità delle sedi, usura dei bordi alle giunzioni UV, mipmap, LOD e prestazioni.

## Provenienza e riproduzione

[Master originale](https://github.com/eidolon-game/eidolon-tools/blob/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/art-fidelity/valdris/valdris_recruit_sword.glb) e [inventario](../../docs/migration/asset.tsv). Il [confronto di Prima Discesa](../../docs/studio/production/handoff/00-prova-movimento.md) distingue il master dall’[export di servizio](https://github.com/eidolon-game/eidolon-tools/blob/f20732006cd6fb995eeeb11d5f44759c53e3b570/previews/first-descent/sword-staging/valdris_recruit_sword.glb). Verificati gli SHA di entrambi e gli insiemi delle posizioni in coordinate mondo delle 23 parti omonime dopo reimportazione, coincidenti. Solo il master alimenta la revisione. Risorse originali di Eidolon, [diritti riservati](../../COPYRIGHT.md). Nessun materiale privato o del benchmark.

Da un checkout della bozza su Linux, Blender 4.3.2 con NumPy 2.2.4, FFmpeg 7.1.5 con libx264 e DejaVu Sans Bold. Mettere il master autorizzato fuori dal checkout e indicarne il percorso assoluto in `EIDOLON_SWORD`. Per ripetere solo i controlli bastano le prime cinque righe. Eseguire i comandi successivi per rigenerare anche sorgente Blender, export, immagini, montaggio e misure.

```bash
set -eu
d=ContentSource/ReviewRecruitSword
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/verify.py" -- "$EIDOLON_SWORD" "$d/ValdrisRecruitSword.glb" "$d/proof" "$out/checks.json"
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P "$d/build.py" -- "$EIDOLON_SWORD" "$out/after.glb" "$out/Valdris02.blend"
cmp "$out/after.glb" "$d/ValdrisRecruitSword.glb"
for label in before after; do
    src="$EIDOLON_SWORD"
    if [ "$label" = after ]; then src="$out/after.glb"; fi
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$src" "$out/proof" "$label" still
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$src" "$out/frames" "$label" film near game
done
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$d/render.py" -- encode "$out/frames" "$out/proof"
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/verify.py" -- "$EIDOLON_SWORD" "$out/after.glb" "$out/proof" "$out/replay.json"
```

L’export a un thread ha prodotto quattro file identici. A quattro thread alcune componenti delle tangenti della presa differivano di circa 0,0001. Il log segnala Draco assente e possibile condivisione dei campionatori. Export senza Draco, texture ripetute, canali verificati sul GLB. Khronos glTF Validator 2.0.0-dev.3.10 su entrambi i file, zero errori, avvisi o note. Il file Blender è una copia di lavoro locale. Per giudicare i colori vertice usare il GLB riaperto. Su altre piattaforme possono cambiare byte, decodifica video e misure.
