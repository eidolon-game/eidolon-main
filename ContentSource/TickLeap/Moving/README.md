# Zecca ossaria e Kael · il piede è ancora in volo

[Camera](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Arresto precedente](../Player/README.md) · [#215](https://github.com/eidolon-game/eidolon-main/issues/215)

![Mandibola, richiamo del piede e passaggio oltre la linea di mira](proof/contact.jpg)

**Piano 2, verificato in Blender 4.3.2.** Il vecchio studio risolveva l’urto dopo il passo e la Q laterale. Qui Kael comincia il passo 18,2–18,9 fotogrammi più tardi. Quando la mandibola raggiunge la tomaia, si muovono sia il centro del giocatore sia lo stivale sinistro. A e B usano lo stesso giocatore. La differenza comincia dopo lo stop della Zecca.

| Caso | Balzo | Angolo | Stop | Minimo B | Distanza | Centro / caviglia | Incroci A → B |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centrale | 274,4 cm | 0° | F55,8 | F58,08 | 0,313 mm | 14,24 / 128,60 cm/s | 89 → 0 |
| Obliquo | 254,8 cm | −7° | F54,6 | F57,17 | 0,144 mm | 20,87 / 133,52 cm/s | 74 → 0 |
| Uscita | 294 cm | +7° | F57 | F59,20 | 0,170 mm | 6,20 / 122,05 cm/s | 114 → 0 |
| Passaggio | 313,6 cm | 90° | F58,2 | mancato | ≥157,35 mm | cammino a 87,2 cm/s | 0 → 0 |

## Movimento

- La mira si fissa a F0. In B lo scudo assorbe altri 14 mm in 1,1 fotogrammi al blocco. Le zampe seguono la nuova traiettoria del torace. La compensazione di fine corsa libera si applica al solo mancato. La rotazione più rapida tra campioni a 600 Hz passa da 5,76° a 2,98°. Il recupero termina ancora 39 fotogrammi dopo Land.
- Il piede destro regge il trasferimento. Nei dodici fotogrammi dal blocco due catene IK raccordano lo spostamento laterale alla reazione precedente. Il sinistro guadagna 4 mm nel richiamo, poi torna in appoggio. A fine sequenza lo stivale è separato dalla Zecca di oltre 87 mm nella misura vertice-superficie.
- In Passaggio si usa C_Appoggi di #226. Kael attraversa la mira senza schivata né reazione. La Zecca percorre tutta la traiettoria e si riprende in 81 fotogrammi. A e B identici sono il controllo di regressione.
- I confronti a 30 fps ripetono il montaggio a 1× e ⅓×. Centrale e Passaggio coprono F0–144, gli altri F32–102. Il tempo della scena è a 60 fps. Il numero sul bordo inferiore conta i fotogrammi del montaggio, quello sotto ogni modello indica il tempo della scena. Per gli urti si riproducono gli scarti della camera #246 rispetto a Kael, 235 cm dietro, 160 a destra, altezza 156, inclinazione −10°, 90° orizzontali su 16:9. Nel mancato la camera resta sull’asse della corsia alla posizione iniziale per leggere l’uscita laterale. Il corpo può nascondere la Zecca. Il secondo filmato osserva dall’altro lato e mostra anche il rilascio. Materiali e luci di studio.

## Come leggere i controlli

Il file delle misure identifica le due scene per impronta. Le verifiche si interrompono se si mescolano risultati di sorgenti diverse.

1. Matrici a 600 Hz per 29 ossa della Zecca e 17 di Kael. Confronto tra copia alleggerita e vestita per B, identità di Kael tra A e B e del balzo fino allo stop. Limite 5e−6 sui coefficienti, 2e−6 su moto e ritorno alla posa pronta per gli arrotondamenti. Limiti di regressione per campione di 3,1° per la Zecca e 1,3° sulla variazione dell’ampiezza del passo angolare, sopra i massimi 2,98° e 1,16° e sotto lo scatto del riferimento. Per Kael 1° e 6 mm per intercettare salti nel raccordo rispetto a 0,85° e 5,10 mm.
2. Soglie di #216 conservate. Uncini a meno di 0,5 mm dal piano, deriva <0,2 mm e affondo <0,1 mm. Su ciascuna suola 97 vertici sotto 2 mm, deriva <0,25 mm e affondo <0,5 mm. Risultati peggiori 0,151 mm di deriva alle zampe e 0,234 mm alle suole, 0,111 mm nei tre colpi. Sullo scudo dopo i primi cinque fotogrammi del recupero resta il limite di 2,5 mm, circa due volte il passo del recupero libero.
3. Incroci contati per istante tra i triangoli deformati della Zecca e quelli di Kael con almeno un vertice sotto 72 cm a riposo. Campioni a 60 Hz ovunque, 600 Hz da F39 a F68 e 6.000 Hz fra +1 e +3,2 fotogrammi dallo stop dei tre colpi. Il minimo visivo usa il vertice della mandibola più vicino alla superficie, entro 0,5 mm, quota locale 4–16 cm e X oltre 5 cm. Distacco finale richiesto >30 mm come in Player. Nel mancato si usa il margine tra scatole su almeno un asse, >150 mm per escludere uno sfioramento. Nessuna garanzia fra campioni.
4. Si controllano anche le 45 coppie tra zampe e mandibole a 60 Hz e 300 Hz negli otto fotogrammi dal blocco. Per Kael otto coppie a 60 Hz. Restano gli incroci tra orlo e stivale già presenti in R02 per tutti i 145 fotogrammi interi, separati dalle altre sei coppie. Esclusi gli innesti del torace.
5. Il programma C++ esegue 30 casi sulla regola originale a 30, 60 e 120 Hz. Rifiuto senza vista e fuori raggio, attacco, arresto su giocatore o ostacolo, corsa libera, tentativi duplicati e primo riarmo. Lo stop è imposto sulla distanza scelta. Si ammette l’arrotondamento di ciascuna fase al tick successivo.

**Limite per Sviluppo e Brendon.** Le distanze tra le origini sono calibrate separatamente per posa. Allo stop della simulazione la preview darebbe 15 danni nominali nel tick del blocco. Il minimo visivo lo segue di 36,7–42,8 ms, sotto i 50 ms usati come allarme in Player. Verificare in UE 5.9.0 a 30 e 60 fps lo sweep effettivo, l’offset del corpo e la lettura del singolo danno mentre lo stivale si muove. Controllare anche l’uscita senza danno e il primo riarmo. Né il tempo di danno né l’input vengono spostati da questo studio. Nessun export o collaudo UE.

## Riproduzione

studio.blend contiene la Zecca e lo scheletro del giocatore. Incrocio_R02.blend ricostruisce anche la pelle del [pilota R02](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot). Per ogni nome della tabella scegliere A_ o B_ sul rig TickRig, Kael_ su Kael, Balzo_ su Traiettoria e Passo_ su Corsa, seguiti dallo stesso nome. In alternativa nella console Blender dalla copia di studio, con W predisposta e il percorso assoluto di Moving.

```python
import sys, bpy
sys.path.insert(0,"/percorso/Moving")
sys.argv.append("/percorso/W")
import build
build.activate(bpy.context.scene,"Obliquo","B")
```

Usare Linux, Blender 4.3.2 con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. In una copia di #216 con Player, Land e gli oggetti Git dei rami citati, porre Kael.glb nella directory superiore della cartella temporanea assoluta W. Controllare le impronte prima di rigenerare. La serializzazione di Blender può variare.

```bash
sha256sum -c SHA256SUMS
git show 72bbd265ca1846de17e7e11df2902ff4f304c766:ContentSource/KaelArc/WalkClock/studio.blend > "$W/Walk.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 327d9a5a400ebf68b244e2d5b73ca2a13af395a4:ContentSource/ReviewOssuaryTick/OssuaryTick.glb > "$W/Tick.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonOssuaryTickRules.h > "$W/rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --gait --body --contact --assemble; do
    blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W" || exit 1
done
python -B review.py "$W"
```
