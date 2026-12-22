# Il cavallino di Noah · seconda passata

[Studio 03 nella bozza #117](https://github.com/eidolon-game/eidolon-main/pull/117) · [Richiesta di revisione](https://github.com/eidolon-game/eidolon-main/issues/116#issuecomment-7933535845) · [GLB](NoahToy.glb) · [Avvicinamento a tre pannelli, 2 s](proof/approach.mp4) · [Misure](proof/checks.json) · [Verifiche UE](acceptance.md) · [Checkpoint](checkpoint.md)

La seconda passata conserva la sagoma della prima passata. Sulla guancia le fibre si interrompono e cambiano spessore. Il rosso della sella e della criniera rimane leggibile accanto alla porta, con un riflesso più diffuso. **Il posizionamento sulla panca resta da decidere in Unreal.**

## Tre versioni con la stessa posa

| Master di Prima Discesa | [Prima passata](https://github.com/eidolon-game/eidolon-main/blob/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c/ContentSource/ReviewNoahToy/README.md) | Seconda passata |
| --- | --- | --- |
| ![Muso, master](proof/detail_before.png) | [![Muso, prima passata](https://github.com/eidolon-game/eidolon-main/blob/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c/ContentSource/ReviewNoahToy/proof/detail_after.png?raw=true)](https://github.com/eidolon-game/eidolon-main/blob/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c/ContentSource/ReviewNoahToy/proof/detail_after.png) | ![Muso, seconda passata](proof/detail_after.png) |
| ![Soglia, master](proof/near_before.png) | [![Soglia, prima passata](https://github.com/eidolon-game/eidolon-main/blob/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c/ContentSource/ReviewNoahToy/proof/near_after.png?raw=true)](https://github.com/eidolon-game/eidolon-main/blob/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c/ContentSource/ReviewNoahToy/proof/near_after.png) | ![Soglia, seconda passata](proof/near_after.png) |
| ![Porta e panca, master](proof/game_before.png) | [![Porta e panca, prima passata](https://github.com/eidolon-game/eidolon-main/blob/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c/ContentSource/ReviewNoahToy/proof/game_after.png?raw=true)](https://github.com/eidolon-game/eidolon-main/blob/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c/ContentSource/ReviewNoahToy/proof/game_after.png) | ![Porta e panca, seconda passata](proof/game_after.png) |

Aprire i PNG a risoluzione piena. Il cavallino è visibile in tutte e tre le colonne. Le immagini della prima passata sono collegate al [commit originale](https://github.com/eidolon-game/eidolon-main/commit/7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c). La [clip](proof/approach.mp4) segue lo stesso ordine. La casa, le luci, l’esposizione, le lenti, la scala unitaria e la posizione sono identiche fra le versioni. È la camera a muoversi, il giocattolo è statico.

## Cosa è cambiato

- **Legno.** La prima versione usava una banda periodica e coordinate che seguivano il profilo del collo. [build.py](build.py) proietta una direzione di taglio unica sul pezzo che unisce corpo, collo e testa. Le zampe seguono la propria inclinazione. Orecchie, coda, base e perni hanno assi indipendenti. [surfaces.py](surfaces.py) varia la lunghezza, la densità e la continuità dei fasci, con pori isolati e venature più sottili.
- **Vernice.** Le pennellate variano localmente e il riflesso sulla sella è più largo e attenuato. La mediana del canale verde della mappa di rugosità dello smalto sale da 0,392 a 0,655. La misura considera i texel della mappa, senza pesatura per area visibile.
- **Uso.** Le piccole perdite di colore seguono la striscia di rotolamento. Le sole altre schiariture da contatto sono due punti sul labbro della sella e due rilievi della criniera. Le linee ocra sono dipinte. Nessuna mappa aggiuntiva. Il controllo delle UV sul GLB reimportato conferma che solo i 48 triangoli di battistrada per ruota campionano la zona con le abrasioni.

## Prova separata della posa · solo Blender

| Posizione della ricetta Veyr | Prova a 7 cm verso il bordo libero |
| --- | --- |
| ![Dall’alto, la traversa entra nel dorso](proof/seat_side_ref.png) | ![Dall’alto, la traversa lascia libero il dorso](proof/seat_side.png) |
| ![Soglia, posa iniziale](proof/near_after.png) | ![Soglia, prova di posa](proof/seat_near.png) |

La seconda passata è identica nelle due colonne. Per ogni riga è bloccata anche la camera. Nella colonna destra [render.py](render.py) cambia soltanto Y da −0,320 a −0,390 m, lasciando X a −1,840 m e Z a 0,522 m. **Lo spostamento esiste solo nei render di questa prova e nel calcolo geometrico.** Il GLB conserva il pivot originale. Nessuna modifica alla mappa, alla ricetta Veyr o alla posa di gioco.

| Controllo sulla seconda passata | Ricetta | Spostamento in studio |
| --- | ---: | ---: |
| Pezzi che intersecano la casa su 21 | 4 | 0 |
| Punti più bassi delle ruote sopra la parte piana | 8 su 8 | 8 su 8 |
| Quota di ciascuna ruota sopra la seduta | +0,6257 mm | +0,6257 mm |
| Margine minimo delle impronte rispetto alla fine del piano | 80,0 mm | 10,0 mm |
| Margine dei perni rispetto al bordo esterno | 59,4 mm | −10,6 mm |

Nella posa iniziale la traversa attraversa corpo, criniera, sella e narice posteriore. Lo spostamento libera questi pezzi. **I perni esterni sporgono di circa 10,6 mm** oltre il bordo della seduta. Il piccolo distacco verticale era già presente nel master. I margini sono stimati con raggi verticali a passo 0,1 mm all’altezza dei due assi. Controllare l’effetto della sporgenza e delle ombre in UE prima di scegliere la posa.

## Riscontri e costo

| Dato | Master | Prima passata | Seconda passata | Variazione sulla prima |
| --- | ---: | ---: | ---: | ---: |
| Triangoli | 3 244 | 8 216 | 8 216 | 0 |
| Vertici glTF, incluse cuciture | 6 004 | 6 287 | 6 282 | −5 |
| Primitive e materiali | 4 | 4 | 4 | 0 |
| Immagini incorporate | 3 × 512² | 3 × 512² e 3 × 256² | 3 × 512² e 3 × 256² | 0 |
| Byte del GLB | 813 740 | 1 631 872 | 1 506 712 | −125 160 |
| Centri di pixel sull’occhio a circa 3,50 m | 66 | 113 | 113 | 0 |
| Pose dell’avvicinamento con occhio visibile | 48 | 48 | 48 | 0 |

[verify.py](verify.py) reimporta i tre file in scene vuote. Nelle due passate coincidono le coordinate di tutti i triangoli, confrontate a 32 bit indipendentemente da indici e cuciture UV. Si conservano i 300 triangoli della base e dei perni del [master](../FirstDescent/SM_Descent_Toy.glb), verificato nel [manifest](../FirstDescent/manifest.json). Il conteggio dei raggi che colpiscono per primi l’occhio vicino misura la copertura geometrica senza antialiasing. La visibilità effettiva si valuta anche nei PNG e nella clip.

[Camera della soglia](../../Studio/Tools/environment/review_first_descent.py#L87-L99) a 38 mm, dettaglio a 51 mm e campo largo a 26 mm. Cycles CPU, AgX, 48 campioni massimi per le immagini. Clip di 48 fotogrammi a 24 fps, lente da 36 mm e 10 campioni massimi. Resta visibile del rumore fine. Il campo largo è una stima esterna della distanza di gioco. **Unreal 5.9.0, partita e costo GPU non verificati.**

Khronos glTF Validator 2.0.0-dev.3.10, zero errori e avvisi sui tre GLB. Export senza Draco. Blender segnala la libreria opzionale assente e il riuso dei campionatori. Il GLB usa un campionatore lineare con mipmap e ripetizione. Per la tinta serve moltiplicare la base colore per **COLOR_0**. [Fonti e diritti](../../COPYRIGHT.md) · [Diagnosi iniziale](https://github.com/eidolon-game/eidolon-main/issues/116#issuecomment-7932649742) · [Ricetta](../../Studio/Tools/environment/build_first_descent.py#L168-L187).

## Riproduzione fuori motore

Dalla radice del checkout della consegna su Linux con Bash, Blender 4.3.2, NumPy 2.2.4, FFmpeg e ffprobe 7.1.5, DejaVu Sans Bold. La cronologia locale deve contenere il commit della prima passata. Usare una directory temporanea nuova. I confronti binari del GLB sono stati ripetuti in questo ambiente. Altre versioni possono esportare byte diversi.

```bash
set -e
d=ContentSource/ReviewNoahToy
src=ContentSource/FirstDescent/SM_Descent_Toy.glb
out=$(mktemp -d)
git show "7470ab3923dfcdfe5ed4f2a15e07e6703c69c23c:$d/NoahToy.glb" > "$out/first.glb"
(cd "$d" && sha256sum -c SHA256SUMS)
studio_blender() {
    blender -b --factory-startup --disable-autoexec -t "$1" --python-exit-code 1 -P "$d/$2.py" -- "${@:3}"
}
studio_blender 1 build "$out/NoahToy.glb"
cmp "$out/NoahToy.glb" "$d/NoahToy.glb"
studio_blender 4 verify "$out/first.glb" "$d/NoahToy.glb" "$d/proof" "$out/checks.json"
cmp "$out/checks.json" "$d/proof/checks.json"
studio_blender 4 render "$src" "$out" before still
studio_blender 4 render "$out/first.glb" "$out" first still
studio_blender 4 render "$out/NoahToy.glb" "$out" after still
studio_blender 4 render "$out/NoahToy.glb" "$out" after seat
studio_blender 4 render "$src" "$out/frames" before film
studio_blender 4 render "$out/first.glb" "$out/frames" first film
studio_blender 4 render "$out/NoahToy.glb" "$out/frames" after film
studio_blender 4 render encode "$out/frames" "$out"
studio_blender 4 verify "$out/first.glb" "$out/NoahToy.glb" "$out" "$out/replay.json"
cmp "$out/checks.json" "$out/replay.json"
```

Con il pacchetto Node `gltf-validator` già disponibile nella versione indicata, la verifica indipendente si ripete nella stessa shell.

```bash
node - "$src" "$out/first.glb" "$d/NoahToy.glb" <<'JS'
const fs = require('fs'), gltf = require('gltf-validator')
for (const path of process.argv.slice(2)) {
  gltf.validateBytes(fs.readFileSync(path)).then(({issues}) => {
    console.log(gltf.version(), path, issues)
    if (issues.numWarnings || issues.numErrors) process.exitCode = 1
  })
}
JS
```
