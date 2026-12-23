# Kael · Q interrotta da una parete

[Camera di studio](proof/game.mp4) · [Profilo e appoggi](proof/close.mp4) · [A e B su R02](studio.blend) · [Misure](proof/checks.json) · [Direzione libera](../Direction/README.md)

![Arresto della capsula, fine del volo, compressione e secondo appoggio](proof/contact.jpg)

Nel controllo A l'attore si arresta sul muro e Kael continua la posa di volo e recupero di Direction. Il piede davanti scorre indietro e la mano attraversa la pietra. B raccoglie la falcata già al comando, lascia indietro i gomiti e anticipa il piegamento delle gambe. Al termine del tragitto orizzontale il bacino arretra, la testa segue con un piccolo ritardo. Il tallone sinistro riceve il peso al tempo originale. Il destro appoggia più vicino e prima della corsa libera. Seguono due passi di rientro e la posa di riposo.

**Condizione necessaria** · La parete deve essere nota a F102 per scegliere la posa raccolta. Questo studio non dispone di tale segnale in Unreal. Seguire la corsa libera fino al primo urto e cambiare posa a quel punto può produrre una penetrazione precedente all'urto. Non è stato aggiunto un test preventivo di gameplay. La risposta di B non richiede un nuovo gesto di spinta, una penalità, un blocco degli input o un cambio alla root.

### Asset e traiettorie

R02 a 47 ossa e parete statica di #113. Come riferimento per la capsula si usano i 42 cm di raggio e i 96 cm di semialtezza di [EidolonCharacter.cpp](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L55). Prima del comando e da F162 le matrici di posa coincidono con il controllo. Dal comando si conservano 850 cm/s orizzontali fino allo stop, la velocità verticale iniziale di 100 cm/s e la quota di #208. Il piano di calpestio è geometrico, il lastricato è solo scenografia.

| Azione | Angolo | Tragitto XY | Arresto | Primo appoggio intero |
|---|---:|---:|---:|---:|
| B_Vicino | −5° | 42,5 cm | F105 | F115 |
| B_Centro | 0° | 85 cm | F108 | F115 |
| B_Lontano | +5° | 127,5 cm | F111 | F115 |

I due video confrontano il caso centrale da F96 a F168 a 60 fps, 1× e ⅓×. La camera dietro al giocatore è a 3,50 m, ruotata di 30° per mostrare l'ostacolo. Il profilo mostra entrambi gli stivali. La misura in sovrimpressione è la distanza orientata dal piano più sporgente del muro, compreso lo zoccolo. Il BVH verifica separatamente l'intersezione con la superficie effettiva.

### Controlli e risultati

- Sulla parete si usa la parte centrale e si campiona la linea fra i centri delle calotte della capsula, a passi di 1 mm in calibrazione e di 2 mm in verifica. La posa in altezza durante il volo lascia circa 6 mm fra capsula e geometria al fotogramma di arresto prescritto. A terra restano circa 0,096 mm. Richiesti meno di 10 mm in volo per distinguere il fermo vicino dall'arresto lontano, meno di 0,5 mm al minimo per controllare la calibrazione. Non si ricava il tick d'urto da questa approssimazione.
- A 120 Hz, **73 campioni di attraversamento in A e zero nelle tre B** sui triangoli deformati. Nel caso a +5° il ginocchio passa oltre il piano limite di 12,85 mm alla quota in cui la parete rientra. Non tocca la pietra. A riposo il margine dal piano supera 13 cm. Richiesti almeno 10 cm per distinguere il rientro dalla fase di assorbimento. Sulle 103 coppie di braccia, busto, dita e mani di UpperBody nessun incrocio nelle B. Rimane escluso il difetto noto di orlo e stivale del pilota.
- A 480 Hz su 97 vertici per suola, tratti continui sotto 2 mm. Al centro la deriva massima XY scende da 559,55 a 0,122 mm arrotondata per eccesso. Peggiore delle tre B sotto 0,123 mm. Sulle finestre programmate la deriva del perno resta sotto 0,020 mm. Valgono i limiti di Direction, 0,2 mm sugli appoggi e 0,5 mm nel pavimento. Le misure iniziano a F96. Il primo appoggio teorico è a F114,245. Nessun contatto in anticipo sui campioni di volo.
- Massimo passo locale del polso da 14,88 mm in A a meno di 5,74 mm nelle B. Richiesti meno di 8 mm per campione, metà della soglia della traiettoria libera, con braccia più vicine al busto. Scarti massimi ammessi sulle matrici alla riapertura di B_Centro e sulle pose invariate 5e-6, sul moto esterno 2e-6 m per la singola precisione.
- Restano da confrontare con Sviluppo e Brendon lo sweep della capsula, l'eventuale scorrimento lungo parete, la disponibilità dell'ostacolo al lancio, i cambi in aria e il primo comando utile a 30 e 60 fps. Lo stop di entrambi gli assi qui è imposto anche per i due angoli obliqui. Nessun export, import UE o collaudo di gameplay.

### Riproduzione

studio.blend contiene l'armatura, le azioni, il moto esterno e la parete. La copia locale Ostacolo_R02.blend ricostruisce anche il pilota. Nella console di Blender dalla copia di studio si può passare alle altre condizioni.

```python
import sys,bpy
sys.path.insert(0,bpy.path.abspath("//"))
import build
build.activate(bpy.context.scene,"B_Vicino")
build.activate(bpy.context.scene,"B_Lontano")
build.activate(bpy.context.scene,build.B,control=True)
build.activate(bpy.context.scene,build.B)
```

Per ripetere le verifiche usare una copia di #208 con le cartelle UpperBody e Direction. Linux, Blender 4.3.2 con NumPy e SciPy, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente. Mettere nella cartella superiore [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nel rispetto delle licenze del pilota. La serializzazione di Blender può variare, controllare le impronte prima di rigenerare.

```bash
sha256sum -c SHA256SUMS
cp ../review.py "$W/stage.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Parete.glb > "$W/Wall.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
