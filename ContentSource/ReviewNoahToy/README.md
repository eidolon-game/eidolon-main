# Il cavallino di Noah · Veyr, Valdris

Studio 03 di Prima Discesa · [Ticket e diagnosi iniziale](https://github.com/eidolon-game/eidolon-main/issues/116#issuecomment-7932649742) · [GLB](NoahToy.glb) · [Avvicinamento affiancato, 2 s](proof/approach.mp4) · [Misure](proof/checks.json) · [Verifiche per Brendon](acceptance.md) · [Checkpoint](checkpoint.md)

**Proposta per la revisione visiva di Simba.** A quadro intero si distinguono il profilo del muso, la curva della criniera e le ruote dipinte. Da vicino le fibre seguono il passaggio fra collo e guancia. Rimane un problema nella posa di studio sulla panca, descritto sotto. Il modello di gioco è invariato.

| Master di Prima Discesa | Variante reimportata |
| --- | --- |
| ![Sulla panca, master](proof/near_before.png) | ![Sulla panca, variante](proof/near_after.png) |
| ![Porta e panca, master](proof/game_before.png) | ![Porta e panca, variante](proof/game_after.png) |
| ![Particolare del muso, master](proof/detail_before.png) | ![Particolare del muso, variante](proof/detail_after.png) |

Aprire i PNG alla risoluzione originale. In entrambe le colonne l’indizio è già visibile. Le etichette prima e dopo confrontano due versioni della scultura nello stesso momento della storia. La prova della comparsa resta in carico a Brendon.

## Tre interventi

1. **Testa e collo.** I blocchi allineati con la traversa rendevano difficile seguire la fronte fino al muso. Il corpo ora ha sezioni continue fino alla punta del naso. Orecchie rastremate, occhio scuro e narici si innestano sul volume, visibili anche di tre quarti. La criniera ha un contorno ondulato.
2. **Dorso e appoggi.** La sella squadrata nascondeva il dorso e i due sostegni ripetevano il taglio della coda. La sella avvolge i fianchi, i piedi si allargano alla base e la coda curva lascia luce dietro la zampa. L’incavo delle ruote inquadra i perni a losanga.
3. **Legno e smalto.** I quattro materiali condividevano una terna di immagini. Nella variante il legno ha una venatura continua sulla guancia e lo smalto ha una rugosità propria. Le zone più chiare seguono il bordo della sella e il battistrada. Il tono miele e il cremisi restano i due colori principali. Nessuna iscrizione o emissione.

[build.py](build.py) legge il [GLB effettivo](../FirstDescent/SM_Descent_Toy.glb) dopo verifica del [manifest del pacchetto](../FirstDescent/manifest.json). Ricava dai pezzi le quote, i centri e i raggi delle ruote e riusa i triangoli della base e dei quattro perni. La geometria di questi cinque pezzi coincide a 0,001 mm su tutti i 300 triangoli. La sagoma è lavorata sul modello importato. [surfaces.py](surfaces.py) genera le immagini da funzioni periodiche e semi fissi. Fonti di progetto, [diritti riservati](../../COPYRIGHT.md). Vedi [ricetta del cavallino](../../Studio/Tools/environment/build_first_descent.py#L168-L187) e [obiettivi artistici](../../docs/studio/art/first-descent-targets.md).

## Riscontri sul GLB

[render.py](render.py) ricarica i GLB. Casa Veyr, panca, scala unitaria, posa, tre sorgenti, AgX, esposizione e seme sono identici fra le colonne. Cycles CPU, 48 campioni massimi per le immagini. [Camera sulla soglia](../../Studio/Tools/environment/review_first_descent.py#L87-L99) a 38 mm, dettaglio a 51 mm, campo con porta a 26 mm e circa 3,50 m dal centro del cavallino. Il campo largo è una stima della distanza di gioco in studio. Nella clip la sola camera si avvicina da sinistra a destra a 36 mm, 10 campioni massimi, 48 fotogrammi a 24 fps. Il rumore fine è più evidente nella clip.

[verify.py](verify.py) riapre i modelli in scene vuote. Verifica nodo statico unico, trasformazione identità, ingombri, quattro materiali, immagini incorporate, tangenti, aree 3D e UV. I 21 pezzi di ciascun modello sono collegati dagli innesti. Il controllo BVH non trova incroci fra triangoli senza vertici comuni nello stesso pezzo. L’occhio vicino è il primo punto colpito da **66 → 113** raggi ai centri dei pixel nel campo largo a 1920 × 1080 e **503 → 745** sulla soglia a 1440 × 810. Si vede in 48/48 pose per entrambi. Sono conteggi geometrici senza antialiasing, indipendenti da ombre, riflessi e mipmap.

**Limite della posa.** Nella ricetta di studio a `(-1.84, -0.32, 0.522)` m la traversa della persiana attraversa cinque pezzi del master e quattro della variante. Nella variante coinvolge corpo, sella, criniera e narice sul lato posteriore. Le quattro ruote sono a **+0,6257 mm** dalla seduta in entrambi. Una seconda misura sposta virtualmente il solo giocattolo di 70 mm verso il bordo libero (−Y Blender). Nella variante nessun pezzo interseca la casa e gli otto punti più bassi delle ruote restano sopra la seduta piana. Nel master resta coinvolta la sella. La prova virtuale non cambia i render, il GLB o la scena. Verificare la trasformazione reale in Unreal prima di decidere sulla posa.

| Dato del file | Master | Variante | Differenza |
| --- | ---: | ---: | ---: |
| Triangoli | 3 244 | 8 216 | +4 972 |
| Vertici glTF, incluse cuciture | 6 004 | 6 287 | +283 |
| Primitive e materiali | 4 | 4 | 0 |
| Immagini incorporate | 3 × 512² | 3 × 512² e 3 × 256² | +196 608 texel |
| Byte GLB | 813 740 | 1 631 872 | +818 132 |

Khronos glTF Validator 2.0.0-dev.3.10 sui due file, zero errori, avvisi o messaggi informativi. Export standard senza Draco. Blender segnala la libreria opzionale assente e la condivisione dei campionatori. Il GLB risultante usa un solo campionatore lineare con mipmap e ripetizione. Per la tinta è essenziale importare e moltiplicare **COLOR_0** per la base colore. Memoria residente, effettive chiamate di disegno e costo per fotogramma in UE restano da misurare.

## Riproduzione fuori motore

Dalla radice del checkout della consegna su Linux con Bash, Blender 4.3.2, NumPy 2.2.4, FFmpeg e ffprobe 7.1.5, DejaVu Sans Bold. Usare una directory temporanea nuova. I confronti binari del GLB sono stati ripetuti in questo ambiente. Altre versioni possono esportare byte diversi.

```bash
set -e
d=ContentSource/ReviewNoahToy
src=ContentSource/FirstDescent/SM_Descent_Toy.glb
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
studio_blender() {
    blender -b --factory-startup --disable-autoexec -t "$1" --python-exit-code 1 -P "$d/$2.py" -- "${@:3}"
}
studio_blender 1 build "$out/NoahToy.glb"
cmp "$out/NoahToy.glb" "$d/NoahToy.glb"
studio_blender 4 verify "$d/NoahToy.glb" "$d/proof" "$out/checks.json"
cmp "$out/checks.json" "$d/proof/checks.json"
studio_blender 4 render "$src" "$out" before still
studio_blender 4 render "$out/NoahToy.glb" "$out" after still
studio_blender 4 render "$src" "$out/frames" before film
studio_blender 4 render "$out/NoahToy.glb" "$out/frames" after film
studio_blender 4 render encode "$out/frames" "$out"
studio_blender 4 verify "$out/NoahToy.glb" "$out" "$out/replay.json"
cmp "$out/checks.json" "$out/replay.json"
```

Con il pacchetto Node `gltf-validator` già disponibile nella versione indicata, la verifica indipendente si ripete nella stessa shell.

```bash
node - "$src" "$d/NoahToy.glb" <<'JS'
const fs = require('fs'), gltf = require('gltf-validator')
for (const path of process.argv.slice(2)) {
  gltf.validateBytes(fs.readFileSync(path)).then(({issues}) => {
    console.log(gltf.version(), path, issues)
    if (issues.numWarnings || issues.numErrors) process.exitCode = 1
  })
}
JS
```
