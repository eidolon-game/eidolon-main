# Prima Discesa · Una fiamma in movimento

[Studio 11 · #132](https://github.com/eidolon-game/eidolon-main/issues/132) · **[Filmato A/B a camera fissa](proof/motion.mp4)** · [Effetto animato in GLB](Torch.glb) · [Misure](proof/checks.json) · [Indice](checkpoint.md) · [Verifiche per Brendon](acceptance.md)

La fiamma e le sei scintille provengono dalla [funzione `torch()`](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/web/first-descent/src/art.js#L121-L140) del **prototipo web di Prima Discesa**. L’effetto originale è disegnato in Canvas 2D. Questo studio ne adatta il movimento a un GLB tridimensionale. Nessuna torcia è stata inserita nel gioco.

## Movimento di partenza

[Origine del codice](../../Studio/Tools/web/first-descent/README.md#L52-L54) · [Registro VFX](../../docs/studio/production/asset-register.md#L33) · [Traccia di migrazione](../../docs/migration/file.tsv#L2795) · [Diagnosi](https://github.com/eidolon-game/eidolon-main/issues/132#issuecomment-7937518519)

![Cinque istanti del profilo originale di torch](proof/source.png)

Queste cinque pose mostrano i comandi grafici originali convertiti in tracciati vettoriali, su fondo neutro e con la torcia centrata. I due aloni radiali sono inclusi. [trace.mjs](trace.mjs) controlla lo SHA-256 di `art.js` e la presenza del testo nel bundle. Campiona soltanto la funzione grafica e il suo generatore deterministico, sull’[istanza X 5,5](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/web/first-descent/src/art.js#L220). Gioco, pagina web e input restano inattivi.

## Confronto dei due GLB reimportati

**A** riporta in piano i tre triangoli, il nucleo ovale e le sei scintille del sorgente. Le posizioni e i raggi coincidono ai 76 istanti campionati. Per distinguere le superfici sovrapposte ci sono 4,3 mm di separazione in profondità sulla fiamma. Il GLB A viene generato in una cartella temporanea. La sua impronta è nel [rapporto](proof/checks.json).

**B** usa l’oscillazione della punta centrale e le fasi iniziali delle scintille. I fianchi si piegano in ritardo rispetto alla base. La parte calda più chiara resta bassa e le punte arancioni si assottigliano durante la salita. Le sei scintille si riducono prima di tornare al punto di partenza.

| A · Profilo del sorgente in piano | B · Revisione tridimensionale |
| --- | --- |
| [![A dalla corsia](proof/passage_before.png)](proof/passage_before.png) | [![B dalla corsia](proof/passage_after.png)](proof/passage_after.png) |
| [![A da vicino](proof/detail_before.png)](proof/detail_before.png) | [![B da vicino](proof/detail_after.png)](proof/detail_after.png) |
| [![A di scorcio](proof/side_before.png)](proof/side_before.png) | [![B di scorcio](proof/side_after.png)](proof/side_after.png) |

**Cosa confrontare.** Le tre coppie sono alla chiave 14, circa 0,583 s, con pose, ottiche, esposizione e luci uguali fra A e B. Distanze in pianta dall’asse del supporto di 3,58 m, 1,65 m e 2,06 m. Lo scorcio a circa 70° mette in evidenza la profondità. La scala convenzionale è un metro per unità prima del fattore 0,86 dell’istanza. La quota del bordo è circa 1,17 m. I metri valgono per il laboratorio.

Il [set di prova](render.py) ricostruisce un supporto dalle proporzioni del disegno e usa uno sfondo in pietra comune. Supporto, parete, carboni e luci sono esclusi dal candidato. Gli aloni di Canvas sono sostituiti in entrambe le viste GLB dal medesimo bagliore di Blender. Luce riflessa simulata da una sorgente costante, senza ombre dell’effetto. La clip riutilizza per ogni metà un passaggio statico del set e ne conserva le occlusioni. Ogni fotogramma della fiamma è renderizzato dalla geometria importata. Nessuna carrellata.

## Che cosa cambia nel tempo

| Misura di studio | A | B |
| --- | ---: | ---: |
| Escursione orizzontale della punta centrale | 0 | 156,1 mm |
| Correlazione fra le altezze della punta centrale e della destra | 1,00 | 0,18 |
| Profondità minima della fiamma | 4,30 mm | 202,84 mm |
| Raggio massimo della scintilla al riciclo | 17,2 mm | 0,00215 mm |

La prova dura **3,125 s**. A segue il tempo originale. Per far chiudere B alla chiave 75, [motion.py](motion.py) campiona le due oscillazioni principali su π secondi e le distribuisce sull’intervallo della prova. Il ritmo aumenta di circa lo 0,53%. Le scintille compiono 0,64 cicli/s invece di 0,65. La componente laterale chiude un giro nello stesso intervallo. I tempi intermedi delle due metà possono quindi differire leggermente.

Il filmato a 24 fps mostra le chiavi 0–74 una volta. La 75 è inclusa nel GLB per controllare il raccordo di B senza duplicare il primo fotogramma. I [controlli sulle curve](verify.py) leggono anche i mezzi fotogrammi in Blender. La chiusura di B riguarda le posizioni e le scale, senza promessa di continuità delle derivate. La traccia A conserva i ricicli e il moto del segmento sorgente.

## Budget di un effetto

| Dato | A · Trasposizione piana | B · Candidato |
| --- | ---: | ---: |
| Byte GLB | 12.748 | 117.808 |
| Triangoli memorizzati / con le sei scintille | 35 / 85 | 832 / 872 |
| Vertici memorizzati / con le sei scintille | 45 / 105 | 426 / 456 |
| Mesh / nodi con mesh | 2 / 7 | 2 / 7 |
| Materiali / immagini RGBA 128² | 1 / 1 | 1 / 1 |
| Forme di deformazione / canali animati | 1 / 7 | 12 / 13 |

Il confronto misura le due trasposizioni GLB. Il codice Canvas non ha un costo in triangoli direttamente confrontabile. Il limite scelto per B è di 1.000 triangoli per effetto con tutte le istanze e 128 KiB sul disco. I dodici morph target della fiamma occupano 60.480 byte di variazioni di posizione. L’unica texture, `Torch11-heat`, alimenta emissione e trasparenza. Il materiale a doppia faccia richiede controlli di ordinamento e costo delle sovrapposizioni. L’assenza di uno scheletro rende importante verificare l’import delle deformazioni. Nessun costo UE misurato.

## Riproduzione

[Manifesto](manifest.json) · [Impronte](SHA256SUMS) · [Inventario delle animazioni e delle dieci bozze](proof/imports.json)

Dalla radice del checkout, con Bash, Node 24.22.3, Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0, Blender 4.3.2 Cycles CPU, Inkscape 1.4, FFmpeg e ffprobe 7.1.5 e DejaVu Sans Bold. Le immagini usano 36 campioni. Nel filmato il set statico usa 48 campioni e l’effetto 10. Gestione del colore Khronos PBR Neutral.

```bash
set -e
d=ContentSource/ReviewTorchMotion
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
node "$d/trace.mjs" "$out/reference.svg" > "$out/trace.json"
inkscape "$out/reference.svg" --export-filename="$out/source.png"
python -B "$d/build.py" "$out/profile.glb" "$out/Torch.glb"
cmp "$out/Torch.glb" "$d/Torch.glb"
python -B "$d/verify.py" "$out/Torch.glb" "$out/checks.json" "$d/proof"
cmp "$d/proof/checks.json" "$out/checks.json"
render_torch_study() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
render_torch_study "$out/profile.glb" "$out/proof" before still
render_torch_study "$out/Torch.glb" "$out/proof" after still
render_torch_study "$out/profile.glb" "$out/frames" before film
render_torch_study "$out/Torch.glb" "$out/frames" after film
render_torch_study encode "$out/frames" "$out/proof/motion.mp4"
cp "$out/source.png" "$out/proof/"
python -B "$d/verify.py" "$out/Torch.glb" "$out/rebuilt.json" "$out/proof"
```

Le riprese rigenerate possono variare fra ambienti. Per ripetere il censimento con le dieci revisioni di [imports.py](imports.py) presenti nella copia Git, eseguire `python -B "$d/imports.py" "$out/imports.json"`. Lo script legge solo i blob locali.

**Import UE e partita NON ESEGUITI.** Studio in attesa della revisione di Simba.
