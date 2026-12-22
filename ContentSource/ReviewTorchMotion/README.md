# Prima Discesa · Fiamma delle Catacombe · seconda passata

[Studio 11 · #132](https://github.com/eidolon-game/eidolon-main/issues/132) · [Bozza #133](https://github.com/eidolon-game/eidolon-main/pull/133) · **[Ciclo B/C a tre distanze](proof/motion.mp4)** · [Effetto animato in GLB](Torch.glb) · [Misure](proof/checks.json) · [Indice](checkpoint.md) · [Verifiche per Brendon](acceptance.md)

La fiamma e le sei scintille provengono dalla [funzione `torch()`](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/web/first-descent/src/art.js#L121-L140) del **prototipo web di Prima Discesa**. L’effetto originale è disegnato in Canvas 2D. Questo studio ne adatta il movimento a un GLB tridimensionale. Nessuna torcia è stata inserita nel gioco.

## Movimento di partenza

[Origine del codice](../../Studio/Tools/web/first-descent/README.md#L52-L54) · [Registro VFX](../../docs/studio/production/asset-register.md#L33) · [Traccia di migrazione](../../docs/migration/file.tsv#L2795) · [Diagnosi](https://github.com/eidolon-game/eidolon-main/issues/132#issuecomment-7937518519)

![Cinque istanti del profilo originale di torch](proof/source.png)

Queste cinque pose mostrano i comandi grafici originali convertiti in tracciati vettoriali, su fondo neutro e con la torcia centrata. I due aloni radiali sono inclusi. [trace.mjs](trace.mjs) controlla lo SHA-256 di `art.js` e la presenza del testo nel bundle. Campiona soltanto la funzione grafica e il suo generatore deterministico, sull’[istanza X 5,5](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/web/first-descent/src/art.js#L220). Gioco, pagina web e input restano inattivi.

## Dal primo GLB alla seconda passata

La [prima consegna](https://github.com/eidolon-game/eidolon-main/blob/e3d8e358db1bd331599458f4845b0dbbb5770b8c/ContentSource/ReviewTorchMotion/README.md) conserva il confronto tra il profilo piano A e la prima animazione tridimensionale B. Qui il riferimento è **[quel GLB B](https://github.com/eidolon-game/eidolon-main/blob/e3d8e358db1bd331599458f4845b0dbbb5770b8c/ContentSource/ReviewTorchMotion/Torch.glb)**, commit `e3d8e358db1bd331599458f4845b0dbbb5770b8c`. [Richiesta e perimetro](https://github.com/eidolon-game/eidolon-main/issues/132#issuecomment-7937848183). **[C](Torch.glb)** è la revisione dello stesso effetto e resta un prototipo di riserva per il passaggio in motore.

| B · Prima passata | C · Revisione |
| --- | --- |
| [![B a 1,25 m](proof/detail_before.png)](proof/detail_before.png) | [![C a 1,25 m](proof/detail_after.png)](proof/detail_after.png) |
| [![B a 2,45 m](proof/side_before.png)](proof/side_before.png) | [![C a 2,45 m](proof/side_after.png)](proof/side_after.png) |
| [![B a 4,50 m](proof/passage_before.png)](proof/passage_before.png) | [![C a 4,50 m](proof/passage_after.png)](proof/passage_after.png) |

A **1,25 m** si vede la parete fra i lembi in alto. Le punte solide di B lasciano posto a quattro superfici curve con aperture e bordi sfumati. A **2,45 m** si leggono la base chiara e le fiammate arancio che si staccano dal centro. A **4,50 m** resta leggibile il corpo della fiamma. Alcune scintille si perdono e l’intreccio più sottile si fonde.

Nel [filmato](proof/motion.mp4) B è sopra e C sotto. Entrambi i file sono reimportati, con identico piede, scala 0,86, asse frontale a 1,58 m, focale 30 mm su sensore da 36 mm, distanze orizzontali dall’asse del supporto. Le foto mostrano la chiave 14 a 0,583 s. Il nome storico `side` identifica ora la distanza intermedia. [Set comune](render.py) con luce di rimbalzo costante e contributi indiretti ed ombre dell’effetto disattivati. Nessun bagliore in compositing, sfocatura di moto, riduzione rumore o correzione selettiva. Per il video il fondale fisso è calcolato una volta per riquadro in EXR lineare e le occlusioni del braciere e dei carboni sono mantenute. Supporto, camera e luci restano fuori dal GLB.

### Forma e movimento

- L’[atlante generato in codice](motion.py) combina due campi di emissione dal giallo caldo all’arancio scuro, bordi erosi a più scale e due regioni per le scintille. L’opacità media dei due campi passa da 113,12/255 nelle righe 16–47 a 4,08/255 nelle righe 96–127. Sono valori della texture prima delle sovrapposizioni.
- Oscillazione centrale e sei fasi iniziali vengono da `torch()`. La stessa base periodica di B muove pieghe a velocità diverse lungo l’altezza. Il ciclo dura **3,125 s a 24 fps**, chiavi 0–74 visibili e 75 di chiusura. Come in B, π secondi della componente centrale sono adattati a 3,125 s. Le scintille fanno 0,64 cicli/s rispetto a 0,65 del disegno.
- I rombi di B diventano profili morbidi con scia e centro chiaro. Il nucleo si ritira con un canale di deformazione per scintilla, indipendente dalla scala del nodo. Cambia la superficie luminosa apparente. La forza emissiva del materiale è costante. Le sei traiettorie hanno altezze, pulsazioni e tempi di attenuazione differenti.

| Fascia alta nel filmato | B · Righe con più tratti | C · Righe con più tratti |
| --- | ---: | ---: |
| 1,25 m | 17,85% | 59,59% |
| 2,45 m | 12,35% | 43,60% |
| 4,50 m | 7,85% | 30,33% |

[Calcolo](verify.py) sui 75 fotogrammi decodificati, entro ±30 cm e fra 1,45 e 1,94 m proiettati sul piano dell’asse. Per ogni riga si contano i tratti di almeno due pixel contigui con R > 190, R − B > 54 e G > 65. La percentuale è la quota di righe con almeno due tratti fra quelle con almeno uno. Misura l’interruzione della zona calda in questa ripresa. Risente anche di scintille, curva colore, rumore e compressione. Il giudizio visivo resta affidato al confronto.

### Budget di un effetto

| Dato GLB | B | C |
| --- | ---: | ---: |
| Byte | 117.808 | 94.604 |
| Triangoli con le sei scintille | 872 | 412 |
| Vertici con le sei scintille | 456 | 347 |
| Mesh definite / nodi con mesh | 2 / 7 | 7 / 7 |
| Materiali / immagini RGBA 128² | 1 / 1 | 1 / 1 |
| Forza emissiva | 6 | 4 |
| Canali di animazione | 13 | 19 |
| Byte delle variazioni di posizione distinte | 60.480 | 36.336 |

C resta entro i limiti di studio di 128 KiB e 1.000 triangoli. Le sei mesh delle scintille riusano gli stessi dati nel GLB per avere azioni indipendenti all’importazione. Un importatore può duplicarli. Il risparmio di geometria convive con sei canali in più e con superfici trasparenti più ampie da disegnare. Il costo GPU resta da misurare. [Rischi e passaggio nativo](acceptance.md).

## Riproduzione

[Manifesto](manifest.json) · [Impronte](SHA256SUMS) · [Inventario delle animazioni e delle dieci bozze](proof/imports.json)

Dalla radice del checkout, con Bash, Node 24.22.3, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2 Cycles CPU, Inkscape 1.4, FFmpeg e ffprobe 7.1.5 e DejaVu Sans Bold. Le immagini usano 36 campioni. Nel filmato il set statico usa 40 campioni e l’effetto 14. Gestione del colore Khronos PBR Neutral, esposizione −0,42. Serve la cronologia Git con il commit B.

```bash
set -e
d=ContentSource/ReviewTorchMotion
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
node "$d/trace.mjs" "$out/reference.svg" > "$out/trace.json"
inkscape "$out/reference.svg" --export-filename="$out/source.png"
git show "e3d8e358db1bd331599458f4845b0dbbb5770b8c:$d/Torch.glb" > "$out/B.glb"
python -B "$d/build.py" "$out/Torch.glb"
cmp "$out/Torch.glb" "$d/Torch.glb"
python -B "$d/verify.py" "$out/B.glb" "$out/Torch.glb" "$out/checks.json" "$d/proof"
cmp "$d/proof/checks.json" "$out/checks.json"
render_torch_study() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
render_torch_study "$out/B.glb" "$out/proof" before still
render_torch_study "$out/Torch.glb" "$out/proof" after still
render_torch_study "$out/B.glb" "$out/frames" before film
render_torch_study "$out/Torch.glb" "$out/frames" after film
render_torch_study encode "$out/frames" "$out/proof/motion.mp4"
cp "$out/source.png" "$out/proof/"
python -B "$d/verify.py" "$out/B.glb" "$out/Torch.glb" "$out/rebuilt.json" "$out/proof"
```

Le riprese rigenerate possono variare fra ambienti. Per ripetere il censimento con le dieci revisioni di [imports.py](imports.py) presenti nella copia Git, eseguire `python -B "$d/imports.py" "$out/imports.json"`. Lo script legge solo i blob locali.

**Import UE e partita NON ESEGUITI.** Studio in attesa della revisione di Simba.
