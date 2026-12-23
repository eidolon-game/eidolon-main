# Ingresso della sala con Kael in campo

[Difetto #241](https://github.com/eidolon-game/eidolon-main/issues/241) · [Scena #244](https://github.com/eidolon-game/eidolon-main/issues/244) · [Procedura di prova](README.md)

**Variante C da collaudare.** Il muro posteriore accorcia il braccio della camera all'ingresso. In A e B la distanza lungo lo sguardo scende a 75,5 cm. A 16:9 con 90° orizzontali il campo verticale sul piano di Kael è di soli 84,94 cm. C sfrutta la seconda fila di celle a destra per mostrare sia il personaggio sia il percorso verso il checkpoint. Le prove qui sotto riguardano il calcolo geometrico. La proposta rimane separata dai sorgenti consegnati per il gioco in [#246](https://github.com/eidolon-game/eidolon-main/pull/246).

## Confronto in Editor per Brendon

Preparare una **copia separata** di questa bozza con la [stessa procedura](README.md), UE 5.9.0, LaGolaEditor Development. Lasciare intatta la copia di #246 a `85f59d4f70c459d58480673b0439415c10b3e83c`. Usare lo SHA della consegna su #241 e ricompilare il modulo su questa copia. Controllare le tre camere sulla **stessa nuova build**. Eseguire un solo comando per volta da radice. Ogni avvio crea un profilo distinto.

~~~powershell
$sha = '<SHA della bozza camera indicato in #241>'
$editor = "$ue\Binaries\Win64\UnrealEditor.exe"
.\Tools\FirstDescentScene\Editor.ps1 -Revision $sha -Editor $editor -Measure -CameraA
.\Tools\FirstDescentScene\Editor.ps1 -Revision $sha -Editor $editor -Measure
.\Tools\FirstDescentScene\Editor.ps1 -Revision $sha -Editor $editor -Measure -CameraC
~~~

1. Controllare `event=begin` con `camera_A`, `camera_B`, `camera_C`. Tenere disattivato l'aiuto che nasconde Kael. Nessuna modifica a corpo, arma, ingresso, collisioni, ottica o luce tra i tre tentativi. Confrontare prima a 960 × 540 come in #241 se disponibile, poi alla risoluzione di prova 1280 × 720 del lanciatore. Confrontare solo immagini di uguale risoluzione.
2. Fissare frame di simulazione, posa, controllo dello sguardo e posizione del giocatore. Confrontare B/C cambiando solo la trasformazione della camera. Controllare il primo frame, la posa a terra a (100, 500), poi l'avanzamento verso +X e i piccoli movimenti di stick. Annotare distanza, trasformazione e FOV reali da `event=camera`, visibilità di testa, piedi, mano e lama, e se la strada rimane riconoscibile. Per #242 tenere poi ferma anche la camera e confrontare profondità e contrasto separatamente. La vista laterale è solo diagnostica.
3. Provare partenza lenta, sprint, salto e schivata a 30 e 60 fps. C inizia con uno scarto di −51° in orizzontale e −12° in verticale rispetto allo sguardo lungo +X. W segue ancora la direzione del controllo. Segnalare se la direzione percepita induce una correzione, se la rotazione è scomoda o se il muro entra nel campo. Ripetere avanzando vicino a ciascuna parete e tornando indietro. La correzione dipende dalla posizione e si riattiva se si rientra nella zona.
4. Da X 460 in poi la posizione e gli angoli proposti tornano a B. Sul morso ripetere il confronto A/B di #241, asse e lati, in particolare a −5°. Il margine di B vicino al nemico resta da verificare. Nessuna variazione al morso, al danno o al controllo della spada. Per il percorso completo servono ancora ripresa continua con audio e le [azioni compatibili di Animazione](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7992050218).
5. Riportare su #241 SHA, build, impostazioni, frame e primo scarto per camera. Tenere privati filmati e registri. La prova del punto di partenza è possibile anche prima di avere tutte le azioni. Nessuna sostituzione del candidato in collaudo.

## Misure ripetibili in Cloud

~~~sh
set -eu
d=$(mktemp -d)
g++ -std=c++17 -Wall -Wextra -Werror -pedantic -ISource/Eidolon tests/first_descent_scene/camera.cpp -o "$d/camera"
"$d/camera"
sha256sum -c docs/game/first-descent-scene/SHA256SUMS
~~~

[Prova C++](../../../tests/first_descent_scene/camera.cpp) · [Regola](../../../Source/Eidolon/FirstDescentScene/SceneRules.h) · [Montaggio](../../../Source/Eidolon/Private/FirstDescentScene/FirstDescentSceneComponent.cpp)

Proiezione rettilinea a 16:9, campo orizzontale ipotizzato 90°, centro capsula a (100, 500, 96) cm. Braccio lungo 350 cm, offset (0, 45, 60), muro spesso 25 cm, raggio della sonda 12 cm. La distanza iniziale di A calcolata è 77,214 cm, coerente con i 77,21 cm del frame 21 di #241. In C lo sguardo parte da (28, 740, 141) cm. Coordinate immagine normalizzate da −1 a +1 su ogni asse, con +V verso l'alto.

| Camera | Testa U, V | Piedi U, V | Punto (500, 500, 0) U, V |
|---|---|---|---|
| A | −0,129 / +1,645 | −0,129 / −2,565 | −0,020 / −0,407 |
| B | −0,954 / +1,645 | −0,954 / −2,565 | −0,151 / −0,407 |
| C | −0,434 / +0,692 | −0,371 / −0,623 | +0,430 / −0,132 |

- **Copertura** · 9.747 posizioni della camera, X da 100 a 460 a passi di 1 cm, Y 470/500/530, rotazione orizzontale e verticale −5°/0°/+5°. Per la sagoma in piedi uso gli otto angoli di un volume convenzionale di 28 × 44 cm alto 178,82 cm come il [corpo misurato in #94](https://github.com/eidolon-game/eidolon-main/issues/94#issuecomment-7989505785). Massimo assoluto 0,9684 per il volume e 0,7458 per il checkpoint. Nessuna deduzione su mesh animata, lama o FOV diversi.
- **Rotazione** · Prova a 30/60/120/240 Hz di avanzamento centrale uniforme. A 30 Hz lo spostamento angolare orizzontale massimo per fotogramma è 2,84° a 400 cm/s, 4,61° a 650 e 6,02° a 850. La velocità di schivata è applicata qui su tutto il tratto per esaminare il caso limite. Il comfort richiede la prova manuale.
- **Pareti** · La verifica usa i piani della griglia di partenza. In gioco resta attiva la sonda sferica contro gli ostacoli. Se si ferma prima della posizione desiderata, la rotazione aggiunta viene ridotta in proporzione. Il modello non riproduce le differenze di import, il primo assestamento della capsula né tutte le collisioni UE.

Nessuna variazione di esposizione o materiale. Nessun PASS in Unreal, nessun confronto visivo con Rattoppo.
