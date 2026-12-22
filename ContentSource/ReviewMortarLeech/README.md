# MortarLeech · la fascia del filamento

[Ticket #110](https://github.com/eidolon-game/eidolon-main/issues/110) · [Manifest](manifest.json) · [Controlli](proof/checks.json) · [Scheda e prova UE](acceptance.md) · [Checkpoint di Simba](checkpoint.md)

**Variante di studio separata dalla demo.** La nuova curva unisce fusto e punta degli uncini. Nelle 231 viste di R28, la fascia sul filamento resta visibile per almeno 370 pixel contro 189 della versione D. Con la stessa camera il movimento conserva gli otto appoggi. Import e movimento UE 5.9.0 **NON ESEGUITI**. La destinazione in scena resta aperta.

| Vista di studio, posa 65 | R28 D | Revisione 01 |
| --- | --- | --- |
| [Primo piano in movimento](proof/near.mp4) · 65 mm | [![R28 D, dettaglio](proof/near_before.png)](proof/near_before.png) | [![Revisione, dettaglio](proof/near_after.png)](proof/near_after.png) |
| [Figura intera in movimento](proof/game.mp4) · 18 mm | [![R28 D, figura intera](proof/game_before.png)](proof/game_before.png) | [![Revisione, figura intera](proof/game_after.png)](proof/game_after.png) |

Nei filmati R28 D è a sinistra e la revisione a destra. La barra verde indica solo le pose 60–70. Il dettaglio segue un’inquadratura fissa e taglia parte delle estremità durante il rientro. Usare la figura intera per giudicare peso e radicamento. Scaricare i due MP4 se il visualizzatore di GitHub mostra il solo collegamento.

## Diagnosi e intervento

[Diagnosi registrata prima delle modifiche](https://github.com/eidolon-game/eidolon-main/issues/110#issuecomment-7931292358). Le immagini provengono dai due GLB reimportati separatamente. La variante è il risultato di [build.py](build.py), sorgente parametrico modificabile con forma, coordinate, tinte, normali e rugosità. Il file [MortarLeech.glb](MortarLeech.glb) contiene tutto il movimento.

1. **Uncini.** Il profilo si interrompeva in corrispondenza dei coni e mostrava piccoli tagli neri. Una superficie continua per uncino segue una curva cubica dalla cerniera originale, con sezione rastremata e strie longitudinali. La tinta più chiara verso l’apice rende leggibile la curvatura. Le tre cerniere restano rigide, l’inserimento nel collare è ancora visibile.
2. **Fascia e collare.** Il piccolo anello uniforme ripeteva il rosso del collare e la trama del mantello. Una deformazione locale crea un orlo irregolare sul filamento. Le pieghe scure e le tendenze di colore e rugosità distinguono tessuto vascolare, fusto e cheratina. Nessuna emissione. Gli apici chiari possono ancora sovrapporsi in proiezione e le pieghe radiali restano ripetitive.
3. **Appoggio.** I nodi chiari alla base e le coste sembravano pezzi applicati. La pigmentazione sfuma dal materiale minerale alle inserzioni, segue la flessione via `COLOR_0` e attenua le coste verso il piede. Restano separati i volumi degli otto nodi. La quota e la deformazione di questi elementi sono invariate.

## Misure

| Prova | R28 D | Revisione 01 |
| --- | ---: | ---: |
| Triangoli / vertici glTF | 122.180 / 67.964 | 129.608 / 71.501 |
| Materiali / immagini incorporate | 6 / 9 | 6 / 15 |
| Fascia frontale alle pose 60, 65, 70 a 1080p | 439 / 628 / 344 px | 592 / 739 / 449 px |
| Minimo sull’arco / minima copertura della fascia isolata | 189 px / 32,47% | 370 px / 53,31% |
| Occlusioni complete nelle 231 viste | 0 | 0 |
| Differenza locale di luminosità al 65, scala 0–1 | 0,271 | 0,421 |
| Estremo in avanti lungo −Y Blender, ciclo | 1.083,91 mm | 1.080,08 mm |
| Deriva massima dei 6.461 vertici alla base | 0 mm | 0 mm |
| Corsa della punta / scarto a chiusura | 891,039 mm / 0 mm | 891,039 mm / 0 mm |

**Metodo.** [render.py](render.py) riusa lo studio R28 in Blender 4.3.2, Cycles CPU, AgX Medium High Contrast, esposizione 0, medesime quattro luci e potenze fisse. Sensore 36 mm. Fronte a 2,97 m, altezza 1,56 m. Le due viste usano coordinate fisse senza ricentrare la variante. PNG 1920 × 1080 a 16 campioni, clip sincronizzate 46–85 a 24 fps con due viste 960 × 540 a 2 campioni ciascuna. La riduzione rumore può ammorbidire dettagli fini. Il montaggio aggiunge intestazioni e indicatore temporale fuori dal soggetto. Nessuna correzione locale dei render.

[verify.py](verify.py) riapre ciascun GLB in una scena vuota. Confronta gerarchia, matrici di riposo e chiavi, inclusi tempi e rotazioni, poi misura la mesh deformata alle 145 pose comprese le due estremità. Scarto massimo rispetto allo skinning calcolato 0,001035 mm. Nessuna inversione rilevata tra pose consecutive sulla colonna. Nessuna coppia di parti aggiunta a pari posa nei test BVH degli uncini e della fascia contro gli altri gruppi. Nessun contatto distale rilevato. Le intersezioni prossimali con cerniere e tessuti già presenti in D restano. Verifica delle autocollisioni sulle quattro parti rigide riviste in posa iniziale, escludendo triangoli con vertici in comune. Le misure discrete non escludono contatti fra i campioni o penetrazioni più profonde nella stessa coppia. La base arriva a −17 mm, i nodi a +1 mm sul riferimento di studio.

Il test [R28](../../Studio/Tools/docs/handoff/review-leech-band.md) usa raggi al centro del pixel da −30° a +30° ogni 3°, pose 60–70 comprese, 18 mm a 1920 × 1080. Soglie locali di confronto di 100 pixel e 25%. La misura fotografica aggiuntiva al 65 usa la stessa maschera geometrica e confronta le mediane di 0,2126 R + 0,7152 G + 0,0722 B lette in Blender sul PNG, dentro la fascia e nella corona esterna oltre 2 e fino a 8 pixel. È un confronto su una sola posa e una luce. Fuori finestra l’uncino può nascondere la fascia. Nessuna promessa di riconoscibilità in tutte le viste.

Il [contratto di combattimento](../../Source/Eidolon/Dungeons/EidolonMortarLeechRules.h) resta indipendente. I tempi di preavviso, colpo e recupero di 0,85 / 0,18 / 1,20 s non vengono pilotati dallo studio. Scala, pivot, scheletro, collisione e logica non sono cambiati. Restano da misurare il costo di 7.428 triangoli e sei immagini in più, LOD, ombre, compressione e risposta in gioco.

## Origine

Eidolon, diritti riservati secondo [COPYRIGHT.md](../../COPYRIGHT.md). [Galleria degli originali](https://github.com/eidolon-game/eidolon-tools/blob/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/art-fidelity/catacombs/README.md), [kit pubblico R28](https://github.com/eidolon-game/eidolon-tools/tree/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/previews/review_visual/R28) e [registro di migrazione](../../docs/migration/asset.tsv). Verificate le impronte del modello statico e di D. Le nuove superfici sono generate localmente. Nessuna geometria o texture esterna, nessun materiale privato. La licenza di distribuzione del gioco resta separata.

## Riproduzione

Dalla radice del checkout completo, in PowerShell, con Blender 4.3.2, Python 3.11, NumPy 1.24.3, Pillow 11.3.0 e FFmpeg con H.264. Impostare `EIDOLON_R28` sul [GLB pubblico D](https://github.com/eidolon-game/eidolon-tools/blob/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/previews/review_visual/R28/MortarLeech_R28D.glb) scaricato fuori dal repository. Usare una cartella temporanea nuova. I comandi per i filmati ricostruiscono i due pannelli senza la fascia di testo.

```powershell
$d = 'ContentSource/ReviewMortarLeech'
$a = (Resolve-Path $env:EIDOLON_R28).Path
$out = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $out | Out-Null
$b = Join-Path $out 'MortarLeech.glb'
python -B "$d/build.py" $a $b
Get-FileHash $b -Algorithm SHA256
blender -b --factory-startup --python-exit-code 1 -P "$d/verify.py" -- $a $b "$out/checks.json" "$d/proof"
blender -b --factory-startup --python-exit-code 1 -P "$d/render.py" -- $b $out blend editable
foreach ($label in 'before','after') {
    $src = if ($label -eq 'before') { $a } else { $b }
    blender -b --factory-startup --python-exit-code 1 -P "$d/render.py" -- $src $out still $label
    foreach ($shot in 'game','near') {
        blender -b --factory-startup --python-exit-code 1 -P "$d/render.py" -- $src "$out/$label" $shot $label
    }
}
foreach ($shot in 'game','near') {
    ffmpeg -n -framerate 24 -start_number 46 -i "$out/before/${shot}_%03d.png" -framerate 24 -start_number 46 -i "$out/after/${shot}_%03d.png" -filter_complex hstack -frames:v 40 -c:v libx264 -crf 15 -pix_fmt yuv420p "$out/$shot.mp4"
}
```

Le nuove riprese possono differire nei byte per CPU, denoiser o versione dei codec. Per misurare i nuovi PNG ripetere la verifica con un nome JSON nuovo e `$out` come ultimo argomento. Validatore Khronos glTF 2.0.0-dev.3.10 sul candidato, 0 errori, 0 avvisi, 0 note. Il [file delle impronte](SHA256SUMS) copre i contenuti della revisione tranne se stesso.
