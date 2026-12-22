# Prima Discesa · la pietra delle Catacombe

[Studio 05 · #120](https://github.com/eidolon-game/eidolon-main/issues/120) · [Diagnosi sul master](https://github.com/eidolon-game/eidolon-main/issues/120#issuecomment-7935135930) · [GLB autonomo](Catacombs.glb) · [Movimento affiancato](proof/approach.mp4) · [Misure](proof/checks.json) · [Verifiche per Brendon](acceptance.md) · [Checkpoint](checkpoint.md)

**Studio Blender in attesa della revisione di Simba.** La superficie `stone-0.8-0` è già presente nell’involucro `abyss_001_shell` di Prima Discesa. La nuova versione riduce l’effetto a scacchiera del pavimento e interrompe il disegno che attraversava le fughe sulla parete. Dietro lo Strisciante si distingue ancora il varco in controluce. Il pacchetto in uso resta invariato. Import UE 5.9.0, profilo GPU e partita **NON ESEGUITI**.

## Confronto dei GLB reimportati

Le immagini più utili per giudicare la differenza sono il pavimento tra lo Strisciante e il varco e la parete alla sinistra della grata. Aprire i PNG per il dettaglio a piena risoluzione.

| Master | Variante |
| --- | --- |
| ![Incontro, prima](proof/encounter_before.png) | ![Incontro, dopo](proof/encounter_after.png) |
| ![Lastre, prima](proof/floor_before.png) | ![Lastre, dopo](proof/floor_after.png) |
| ![Muro, prima](proof/wall_before.png) | ![Muro, dopo](proof/wall_after.png) |
| ![Taglio della pietra, prima](proof/detail_before.png) | ![Taglio della pietra, dopo](proof/detail_after.png) |

[render.py](render.py) apre ogni GLB in una scena Blender vuota. La grata e lo Strisciante statico sono quelli del pacchetto [FirstDescent](../FirstDescent/manifest.json) a `adb3f4ba07edd885ff24a4c2e19faa42d2294117`. La grata di [#119](https://github.com/eidolon-game/eidolon-main/pull/119) resta separata. La camera dell’incontro a 27 mm e le quattro luci provengono dalla [ricetta di studio](../../Studio/Tools/environment/review_first_descent.py#L100-L120). Il centro della grata è a circa 8 m, lo Strisciante a circa 3 m sul piano. Seguono il pavimento a circa 2,9 m, la parete a circa 3,6 m e il dettaglio a circa 1,2 m. Stessa posa, scala, camera, esposizione, luci, seme e gestione colore AgX in ciascuna coppia. Cycles CPU, fino a 48 campioni, senza riduzione del rumore.

[Clip di 2 s](proof/approach.mp4) · Avvicinamento dal pavimento alla parete, due camere sincronizzate a 28 mm, 48 fotogrammi a 24 fps. Soltanto la camera si muove. A 8 campioni per fotogramma rimane rumore nelle ombre. Per i pori e i giunti usare le immagini fisse.

## Intervento su un solo materiale condiviso

- **Disegno.** La trama cellulare era visibile sulla parete, sullo stipite e persino a terra. [stone.py](stone.py) genera tre mappe periodiche coordinate. Fratture interrotte seguono la stratificazione, con spigoli più chiari, piccole cavità e variazioni locali di rugosità. Il rilievo è nella normale. La pietra rimane non metallica.
- **Ripetizione.** La [proiezione originale](../../Studio/Tools/environment/build_first_descent.py#L105-L115) avanza di 0,75 unità UV al metro. A quattro metri la fase torna identica. [build.py](build.py) riconosce i gruppi di triangoli collegati attraverso le posizioni degli spigoli e varia traslazione e scala UV in modo deterministico. Ogni gruppo conserva orientamento e scala uniforme sulle due direzioni. Le facce e gli smussi condividono la stessa trasformazione anche tra tinte diverse. I gruppi sono 1 438, di cui uno comprende l’intero soffitto connesso. Restano periodicità locali sulle superfici estese.
- **Tono.** Ho ravvicinato le tinte dei blocchi per attenuare l’alternanza tra lastre molto scure e chiare. Il riflesso freddo ai piedi della grata è più evidente. L’allineamento regolare dei corsi e le fughe sono geometrici e rimangono visibili.

La [ricetta storica](../../Studio/Tools/scripts/assets/refine_catalog_surfaces.py#L118-L143) riusa una sola terna `stone-0.8-0` per `Catacombs ashlar`, `basalt`, `limestone` e `shale`. Ho aggiornato le tre immagini comuni e i parametri di quelle quattro tinte. Il GLB autosufficiente permette di leggere il risultato sul modello reale. Il [master](../FirstDescent/SM_Descent_Catacombs.glb), le scene e gli inserti del [lotto #113](https://github.com/eidolon-game/eidolon-main/pull/113) rimangono separati. [Provenienza](manifest.json) · [Diritti riservati](../../COPYRIGHT.md).

## Controllo della ripetizione

[verify.py](verify.py) rilegge i due GLB con Blender, estrae UV0 e assegnazioni dei materiali dalle facce e confronta il colore di base lineare, prima dell’illuminazione. Per ciascuna coppia a 4 m confronta la luminanza in una griglia di 96 × 96 punti corrispondenti, con filtro bilineare e ripetizione. Il campione centrale è di 84 × 84 cm su ognuna delle 208 lastre e 24 × 24 cm su ciascuno dei 100 blocchi frontali ai lati della grata. Si contano una volta le coppie sugli assi del pavimento e sullo stesso corso della parete.

| Coppie con correlazione di Pearson superiore a 0,99 | Master | Mappe e tinte nuove sulle UV originali | Variante completa |
| --- | ---: | ---: | ---: |
| Pavimento | 236 / 236 | 236 / 236 | 0 / 236 |
| Parete | 40 / 40 | 40 / 40 | 0 / 40 |

La colonna centrale è un controllo numerico. Cambiare solo le immagini e i fattori di tinta lascia intatta la ripetizione. Nella variante il 95º percentile della correlazione scende a 0,139 sul pavimento e 0,217 sulla parete. La misura riguarda quel passo spaziale e quelle superfici. La valutazione visiva resta affidata alle immagini.

Nel primo piano di prova una scalfittura si ripeteva su due corsi consecutivi. La versione finale separa le fasce verticali della trama sui 1 040 blocchi di parete in base al corso e alla posizione lungo il muro. Sulla parete del varco, tra le 140 coppie sovrapposte di facce frontali, nessuna ricampiona lo stesso intervallo verticale della mappa. Il margine minimo è di 0,053 unità UV, circa 27 texel prima delle mipmap. Questo controllo locale è distinto dal test a 4 m.

Il contrasto mediano di Michelson tra le luminanze medie di 364 coppie di lastre adiacenti passa da 0,299 a 0,083. La luminanza lineare media delle lastre passa da 0,119 a 0,120. Questi valori descrivono il materiale nelle aree campionate. Il risultato illuminato dipende da esposizione, normali, rugosità e motore.

## Costo e integrità

| Dato | Master | Variante |
| --- | ---: | ---: |
| Byte del GLB | 11 166 556 | 11 144 780 |
| Byte delle tre immagini di pietra | 917 784 | 896 176 |
| Triangoli | 89 340 | 89 340 |
| Vertici glTF | 170 147 | 170 147 |
| Primitive e slot | 5 | 5 |
| Immagini incorporate | 6 × 512² | 6 × 512² |
| Texel totali prima delle mipmap | 1 572 864 | 1 572 864 |
| Errori e avvisi Khronos | 0 e 0 | 0 e 0 |

La variante risparmia 21 776 byte sul file. Il costo GPU resta da misurare. Il dettaglio più fitto può cambiare la selezione delle mipmap. Nessun nuovo attributo, shader o passaggio di rendering richiesto nel GLB.

[Rapporto](proof/checks.json) · L’ispezione del binario verifica le sole sette sezioni dati modificate, quattro per UV0 e tre per le immagini. Identici i byte di posizioni, normali, tangenti, indici e primitiva in bronzo. Nessun cambio di orientamento UV. Dopo il reimport coincidono nodo, trasformazione, geometria, assegnazioni, ingombro, numero di vertici e di triangoli, nomi degli slot e dimensioni delle immagini. Il file è stato generato direttamente dal GLB originale, senza riesportare i triangoli tramite Blender.

È stato controllato anche il raccordo delle tre immagini quando si ripetono. Il rapporto tra il salto medio assoluto al bordo e quello fra texel adiacenti interni varia da 0,87 a 0,98 nella variante. Nel master il bordo orizzontale del colore di base raggiunge 2,25. Si tratta di una misura sulle immagini decodificate al livello di massima risoluzione. Sulle normali della variante lo scostamento massimo dalla lunghezza unitaria è inferiore a 0,007 e il canale metallico della pietra resta a zero.

## Ripetere il controllo

Dalla radice del checkout su Linux. Ambiente dello studio con Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2, FFmpeg e ffprobe 7.1.5, DejaVu Sans Bold. L’identità dei byte è verificata su questa macchina. Versioni diverse dei codec e delle librerie numeriche possono variare i byte.

```bash
set -e
d=ContentSource/ReviewCatacombStone
src=ContentSource/FirstDescent/SM_Descent_Catacombs.glb
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python -B "$d/build.py" "$out/Catacombs.glb"
cmp "$out/Catacombs.glb" "$d/Catacombs.glb"
python -B "$d/verify.py" "$d/Catacombs.glb" "$out/checks.json" "$d/proof"
cmp "$out/checks.json" "$d/proof/checks.json"
```

Per rigenerare anche le prove, nella stessa shell e con una destinazione nuova.

```bash
stone_render() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
stone_render "$src" "$out/proof" before still
stone_render "$out/Catacombs.glb" "$out/proof" after still
stone_render "$src" "$out/frames" before film
stone_render "$out/Catacombs.glb" "$out/frames" after film
stone_render encode "$out/frames" "$out/proof"
python -B "$d/verify.py" "$out/Catacombs.glb" "$out/replay.json" "$out/proof"
```

Controllo indipendente con il pacchetto Node `gltf-validator` 2.0.0-dev.3.10 disponibile nel percorso di ricerca di Node.

```bash
node - "$src" "$d/Catacombs.glb" <<'JS'
const fs = require('fs'), validator = require('gltf-validator')
for (const file of process.argv.slice(2)) {
  validator.validateBytes(fs.readFileSync(file)).then(({issues}) => {
    console.log(validator.version(), file, issues.numErrors, issues.numWarnings)
    if (issues.numErrors || issues.numWarnings) process.exitCode = 1
  })
}
JS
```
