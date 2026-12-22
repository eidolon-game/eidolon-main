# Prima Discesa · la grata del primo incontro

Studio 04 · [Diagnosi sul master](https://github.com/eidolon-game/eidolon-main/issues/118#issuecomment-7934392520) · [GLB](Grate.glb) · [Avvicinamento affiancato, 2 s](proof/approach.mp4) · [Rapporto](proof/checks.json) · [Accettazione UE](acceptance.md) · [Checkpoint](checkpoint.md)

Nella vista dell’incontro il rinforzo centrale in bronzo si stacca dalle nove sbarre di ferro. Avvicinandosi si vedono le sedi dei fissaggi e la scanalatura che segue la curva del rinforzo. La grata identifica l’uscita a X 2000, Y 500 cm. L’arco di pietra a X 2800 è un elemento separato del [lotto #113](https://github.com/eidolon-game/eidolon-main/pull/113).

**Variante per la revisione visiva di Simba.** Il gioco continua a usare il master. Import UE 5.9.0, prestazioni, collisioni e partita **NON ESEGUITI**.

| Master di Prima Discesa | Variante reimportata |
| --- | --- |
| ![Vista dell’incontro a circa 8 m, prima](proof/game_before.png) | ![Vista dell’incontro a circa 8 m, dopo](proof/game_after.png) |
| ![Tre quarti dalla sala, prima](proof/near_before.png) | ![Tre quarti dalla sala, dopo](proof/near_after.png) |
| ![Diagonali e attacchi, prima](proof/detail_before.png) | ![Diagonali e attacchi, dopo](proof/detail_after.png) |

Aprire i PNG a piena risoluzione. [render.py](render.py) rilegge ogni GLB in una scena vuota. In ogni coppia rimangono identici involucro, posa, scala, camera, quattro luci, seme e trasformazione AgX. La [vista dell’incontro](../../Studio/Tools/environment/review_first_descent.py#L100-L120) a 27 mm è a circa 8 m dal centro della grata. Tre quarti a 24 mm e circa 3,8 m, dettaglio a 35 mm e circa 1,3 m. Cycles CPU, 56 campioni massimi per vista. Gli attori sono esclusi per isolare la grata. La loro occlusione reale è da verificare in partita.

## Intervento sul modello

1. **Ferro e bronzo.** Nel master gli smussi in bronzo sulle sbarre generano riflessi simili a quelli del rinforzo. La variante assegna al ferro anche gli smussi e attenua il rilievo del metallo. Il bronzo ha bordi più chiari e patina nei solchi. [surfaces.py](surfaces.py) genera le sei immagini con semi fissi.
2. **Raccordo centrale.** Le due diagonali dritte si sovrapponevano in punta. Seguono ora un profilo curvo con una nervatura, due sedi sulla traversa e un attacco alla sbarra centrale. I tre punti conservano la disposizione del rinforzo originale. Nessun nuovo indicatore o comando.
3. **Giunti.** Le tre traverse piatte e i fissaggi a losanga si confondevano dalla sala. Il bordo rialzato lascia in ombra il centro della fascia, le teste hanno volume e i collari raccordano le traverse esterne alle sbarre. Dopo il primo controllo ho ridotto la geometria dei collari e delle teste minori e riportato i collari entro il limite posteriore del master.

[build.py](build.py) verifica l’impronta SHA-256 del [GLB sorgente](../FirstDescent/SM_Descent_Grate.glb), ricava quote e punti di fissaggio dalle 41 parti e conserva i **540 triangoli originali delle nove sbarre**. L’impronta delle coordinate dei triangoli coincide dopo il reimport. Il nodo statico `SM_Descent_Grate` conserva pivot e ingombro di 149 × 17,9 × 239,7 cm. Due materiali con mappe incorporate. La variante richiede la moltiplicazione del colore base per `COLOR_0`. [Origine del pacchetto](../FirstDescent/manifest.json) · [Ricetta della grata](../../Studio/Tools/environment/build_first_descent.py#L230-L238) · [Diritti riservati](../../COPYRIGHT.md).

## Lettura e costo

| Misura | Master | Variante | Differenza |
| --- | ---: | ---: | ---: |
| Triangoli | 2 460 | 4 716 | +2 256 |
| Vertici glTF, incluse cuciture | 4 003 | 5 556 | +1 553 |
| Primitive e materiali | 2 | 2 | 0 |
| Texel nelle sei immagini | 1 572 864 | 983 040 | −589 824 |
| Byte del GLB | 2 397 884 | 1 610 232 | −787 652 |
| Tangenti di lunghezza zero nel GLB | 126 | 0 | −126 |
| Triangoli di area nulla al reimport | 460 | 0 | −460 |
| Triangoli con area UV trascurabile | 516 | 0 | −516 |

I tre canali del ferro restano a 512², quelli del bronzo scendono a 256². Il GLB pesa il 32,8% in meno. Il maggior numero di vertici e triangoli va valutato su hardware di gioco insieme alla memoria texture e alla resa delle mipmap.

[verify.py](verify.py) lancia raggi ai centri dei pixel per individuare il rinforzo e le sbarre visibili nella fascia centrale tra Z 1,35 e 1,79 m, entro 55 cm dall’asse. Sui PNG calcola le mediane dei tre canali sRGB per ciascuna regione e la differenza cromatica CIE76 tra i due colori mediani, illuminante D65. Nella vista a 8 m la separazione passa da **10,9 a 51,7 ΔE** e di tre quarti da **20,7 a 52,1 ΔE**. Il dato descrive queste inquadrature e questa esposizione. L’illuminazione e la camera del gioco possono dare un risultato diverso.

Khronos glTF Validator 2.0.0-dev.3.10 rileva nel master 126 errori `ACCESSOR_VECTOR3_NON_UNIT` nelle tangenti della primitiva 0. **Variante con zero errori e zero avvisi.** La verifica geometrica indipendente conta aree nulle in Blender e determinanti UV inferiori a 10⁻¹² in valore assoluto. I conteggi possono sovrapporsi. Export standard senza Draco. Blender segnala la libreria opzionale assente e il riuso dei campionatori. Il GLB usa un campionatore lineare con mipmap e ripetizione.

## Stato aperto

![Vano libero, stessa camera della vista di tre quarti](proof/open.png)

Nella [clip](proof/approach.mp4) la camera avanza a 30 mm. I primi 40 fotogrammi mostrano la grata, negli ultimi otto la mesh è nascosta come nella [regola di visibilità](../../Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L217-L226). Il punto di taglio serve al confronto visivo. Il video è muto, a 24 fps e 10 campioni massimi, con rumore fine più visibile rispetto alle immagini.

- L’immagine a varco aperto coincide pixel per pixel tra i due reimport. Prima della codifica H.264 anche le ultime otto coppie di fotogrammi coincidono.
- Con la grata nascosta i 1 519 raggi della ricetta attraversano l’involucro senza ostacoli. Griglia di 31 × 49 raggi da Y −0,70 a +0,70 m. Le collisioni native e la capsula di Kael richiedono il [collaudo separato](acceptance.md).
- Gli unici contatti con l’involucro riguardano i piedi delle sbarre già presenti. La parte piana delle lastre è 1,5 mm sopra la base. La sbarra centrale scavalca una fuga. I punti di controllo sono a 18 mm di lato e 20 mm verso la sala rispetto a ciascun asse. Nella variante tutte le 63 parti sono collegate e il controllo BVH interno a ciascuna parte non rileva incroci tra triangoli senza vertici comuni.

## Riprodurre lo studio

Dalla radice del checkout su Linux, con Bash, Blender 4.3.2, NumPy 2.2.4, FFmpeg e ffprobe 7.1.5 e DejaVu Sans Bold. La ricostruzione binaria è stata verificata su questa macchina. Su versioni diverse possono cambiare byte e pixel.

```bash
set -e
d=ContentSource/ReviewGrate
src=ContentSource/FirstDescent/SM_Descent_Grate.glb
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
grate_blender() {
    blender -b --factory-startup --disable-autoexec -t "$1" --python-exit-code 1 -P "$d/$2.py" -- "${@:3}"
}
grate_blender 1 build "$out/Grate.glb"
cmp "$out/Grate.glb" "$d/Grate.glb"
grate_blender 4 render "$src" "$out/master" before open
grate_blender 4 verify "$d/Grate.glb" "$d/proof" "$out/master/open.png" "$out/checks.json"
cmp "$out/checks.json" "$d/proof/checks.json"
grate_blender 4 render "$src" "$out" before still
grate_blender 4 render "$out/Grate.glb" "$out" after still
grate_blender 4 render "$out/Grate.glb" "$out" after open
grate_blender 4 render "$src" "$out/frames" before film
grate_blender 4 render "$out/Grate.glb" "$out/frames" after film
grate_blender 4 render encode "$out/frames" "$out"
grate_blender 4 verify "$out/Grate.glb" "$out" "$out/master/open.png" "$out/replay.json"
```

Controllo indipendente con il pacchetto Node `gltf-validator` 2.0.0-dev.3.10 già disponibile.

```bash
node - "$src" "$d/Grate.glb" <<'JS'
const fs = require('fs'), gltf = require('gltf-validator')
for (const [index, file] of process.argv.slice(2).entries()) {
  gltf.validateBytes(fs.readFileSync(file), {maxIssues: 2000}).then(({issues}) => {
    console.log(gltf.version(), file, issues.numErrors, issues.numWarnings, issues.messages[0])
    if (index === 1 && (issues.numErrors || issues.numWarnings)) process.exitCode = 1
  })
}
JS
```
