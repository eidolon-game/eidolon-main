# Controllo del banco · studio 14

[Confronto](README.md) · [Misure](proof/checks.json) · [Inventario](checkpoint.md) · [Ticket e riserva](https://github.com/eidolon-game/eidolon-main/issues/138)

## Sorgente

[`build_registration_desk`](../../Studio/Tools/environment/build_first_descent_props.py#L704-L789) di Eidolon alla [base di lavoro](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/environment/build_first_descent_props.py), impronta `1fb9e466693f0894a959daa74c2ea63e3a24a227f6c613ac3b1c9106c71b7d28`. La [mappa di migrazione](../../docs/migration/file.tsv) riporta il blob `66b1644aec6617741c3c6f5d55e1218b8a8b953e` identico. Il file dichiara geometria e materiali procedurali originali. Nessun pacchetto storico richiesto.

[build.py](build.py) verifica l’impronta, seleziona solo il banco fra le otto ricette e usa il seme per nome e il ramo GLB dell’esportatore originale. A proviene da questa rigenerazione. B applica [desk.py](desk.py) in memoria agli oggetti prodotti dalla stessa funzione. La ricetta comune a #137, il letto canonico, il registro della Gilda e gli altri asset rimangono invariati. Il set di [render.py](render.py) riusa l’allestimento di [#137](https://github.com/eidolon-game/eidolon-main/blob/36ff34aa7a9d71231da6467c493475c724c127dc/ContentSource/ReviewGuildBunk/render.py) con camere e luci dedicate al banco. Nessun elemento del set è incluso nel GLB.

## Ripetere in una cartella temporanea

Da Bash nella radice del checkout della bozza. Ambiente Cloud Linux, Blender 4.3.2 e relativo Python 3.13.5, NumPy 2.2.4, Pillow 11.1.0. Un thread all’export, quattro per misure e viste. Cycles CPU, 30 campioni, 1280 × 720 RGB, AgX Medium High Contrast senza denoising né compositing.

```bash
set -eu
d=ContentSource/ReviewGuildDesk
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
study() {
    local threads=$1 script=$2
    shift 2
    blender -b --factory-startup --disable-autoexec -t "$threads" \
        --python-exit-code 1 -P "$d/$script.py" -- "$@"
}
study 1 build "$out"
cmp "$out/GuildDesk.glb" "$d/GuildDesk.glb"
study 4 verify "$out/Reference.glb" "$d/GuildDesk.glb" "$out/checks.json"
cmp "$out/checks.json" "$d/proof/checks.json"
study 4 render "$out/Reference.glb" "$out" before all
study 4 render "$d/GuildDesk.glb" "$out" after all
```

A · `00bd6ccca975963a52802c130f149d57f40661fbe9c0a9f9f6a5a12676995ce5`

B · `43ef6736b2fa5e946c194ff4b76a9c13c72effefa65f875709fac8b99f0c8c46`

Per una vista usare `approach`, `counter`, `rake` oppure `writing` al posto di `all` in entrambe le righe. Per confrontare ignorando l’ora nei metadati, con FFmpeg disponibile

```bash
for file in "$out/counter_after.png" "$d/proof/counter_after.png"
do
    ffmpeg -v error -i "$file" -pix_fmt rgb24 -f rawvideo - | sha256sum
done
```

Su altre versioni del software possono variare pixel o arrotondamenti. Verificare sempre la versione insieme al risultato.

## Interpretare le misure

[verify.py](verify.py) legge le primitive, decodifica i JPEG e reimporta entrambi i GLB in scene vuote. Verifica vertici e posizioni uniche con cambio di assi, indici, aree, nomi, corrispondenza dei canali e pivot. Usa i triangoli **reimportati** per le misure seguenti.

- Le coordinate estreme coincidono entro 0,001 cm. Fronte verso −Y, origine centrale sulla base. Le coordinate camera e i limiti in pixel prima del ritaglio sono nel rapporto. Il banco intero entra nelle due inquadrature più lontane.
- A x = ±74 cm, 331 raggi frontali per lato fra z = 20,4 e 86,4 cm misurano l’escursione della prima superficie in legno. Il valore passa da 15 a 25 mm su entrambi i lati.
- La targa è campionata sul campo centrale in una griglia 144 × 66. Con le UV interpolate misuro nel colore base JPEG il numero di punti in cui il verde supera il rosso. Da 2.984 su 9.504 a zero. È un indicatore della dominante, senza misurare né l’ossidazione fisica né i riflessi del motore.
- La quota inferiore di ciascun accessorio meno quella della tavola al centro dell’appoggio passa da −0,959 mm per il calamaio, +0,372 mm per il sigillo e −0,802 mm per la cera a 0 mm nei tre campioni. Nessuna intersezione fra penna e ceramica in entrambe le versioni. La verifica non copre ogni punto di contatto. Incastri e sovrapposizioni rigide di falegnameria e ferramenta sono ammessi nello studio.
- Le facce con area UV nulla della penna passano da otto a zero. Per B nessun bordo aperto o condiviso da oltre due triangoli dopo ricongiungimento delle posizioni identiche per materiale. Le mappe di quercia contengono due tonalità con margine UV. Controllare la contaminazione alle mipmap più piccole.

Khronos glTF Validator `2.0.0-dev.3.10` ha restituito zero errori e zero avvisi su entrambi i GLB. Per ripetere con il pacchetto `gltf-validator` disponibile nel proprio ambiente Node, dopo i comandi del README, usare

```bash
node - "$out/Reference.glb" "$d/GuildDesk.glb" <<'JS'
const validator = require("gltf-validator")
const fs = require("node:fs")
for (const file of process.argv.slice(2)) {
  validator.validateBytes(fs.readFileSync(file)).then(({issues}) => {
    console.log(file, validator.version(), issues.numErrors, issues.numWarnings)
    if (issues.numErrors || issues.numWarnings) process.exitCode = 1
  })
}
JS
```

Blender segnala la libreria facoltativa Draco assente e più ingressi per una texture. L’export è senza compressione Draco. Ogni materiale esportato associa l’occlusione e metallico/rugosità allo stesso indice ORM, con un campionatore lineare e mipmap trilineari. Il rapporto registra l’impronta di ciascuna immagine. Controllare dopo l’import la normale, l’orientamento del verde, il colore sRGB e i canali lineari R occlusione, G rugosità, B metallico.


## Dipendenze e prova futura

[imports.py](imports.py) legge solo oggetti Git già disponibili nel checkout. Occorrono la base, i tredici commit e il kit #113 elencati in [imports.json](proof/imports.json). Con quegli oggetti disponibili, `python3 -B "$d/imports.py" "$out/imports.json"` e `cmp "$out/imports.json" "$d/proof/imports.json"` ripetono il confronto. I conteggi riguardano la selezione motivata nel [checkpoint](checkpoint.md).

**Import Unreal 5.9.0 NON ESEGUITO. Partita NON ESEGUITA.** Nessuna build, modifica della scena o prova del runtime. Dopo la revisione di Simba e le autorizzazioni previste, senza interferire con #91 e il playtest, Brendon potrà verificare in una copia isolata la scala, il pivot, le collisioni esistenti, l’inquadratura col funzionario, l’accessibilità dal lato giocatore e la leggibilità dell’invito. Da controllare anche riflessi, normali, mipmap, stabilità di penna e profili, memoria, costo GPU e necessità di LOD. Nessun esito sulla progressione o sul dialogo.

Simone è l’unico responsabile dell’eventuale integrazione. [Procedura](../../docs/coordinamento/guida.md) nello stesso ticket, con **PRESO IN CARICO** ed **ESITO** di Brendon, poi **RICEVUTO** di Simone, tutti riferiti allo stesso commit e alla stessa impronta.
