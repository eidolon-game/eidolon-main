# Kael · Q verso il settore posteriore

[Camera di studio](proof/game.mp4) · [Piedi a camera fissa sulla ricezione](proof/close.mp4) · [Sorgente](studio.blend) · [Controlli](proof/checks.json) · [Partenza da fermo](../Direction/README.md)

![L'appoggio orientato e il giro intorno al piede](proof/contact.jpg)

Il problema si vede fra F115 e F122. Il personaggio viaggia già lungo il vettore scelto mentre il busto sta ancora girando. In A si applica B_DaFermo di Direction su questa traiettoria posteriore. In B il bacino precede l'orientamento dell'attore e il piede di ricezione ha una direzione propria che mantiene al suolo. La gamba libera si raccoglie prima del secondo appoggio. Nel giro positivo a 180° il braccio sinistro si apre di altri 9° al passaggio del ginocchio. Le dita conservano le curve locali di Direction.

Le due riprese mostrano il mezzo giro positivo a 60 fps, da F96 a F168, a 1× e ⅓×. Camera ricostruita a 3,50 m, spostata di 45 cm sul lato. Il profilo ravvicinato si ferma sul lastricato all'arrivo. La cifra in sovrimpressione è l'orientamento del genitore esterno. Guardare il cuoio rispetto alle incisioni nella pietra. La superficie di misura è piana.

### Quattro prove di orientamento

| Azione | Angolo finale | Primo contatto | Secondo contatto | Fine rotazione |
|---|---:|---|---|---|
| B_135 | +135° | sinistro | destro | F119 |
| B_135_opposto | −135° | destro | sinistro | F119 |
| B_180 | +180° | sinistro | destro | F124 |
| B_180_opposto | −180° | destro | sinistro | F124 |

I due mezzi giri hanno lo stesso vettore di lancio. La direzione della rotazione è una condizione di prova. L'azione parte a F102 a 850 cm/s sul piano e +100 cm/s in verticale. La velocità angolare esterna sale in due fotogrammi, si mantiene a 540°/s e cala negli ultimi due. Nel mezzo giro al primo contatto teorico F114,245 rimangono circa 79° da percorrere. Il movimento relativo delle gambe compensa il giro e la frenata. Il perno passa da tacco a pianta poi a punta. Il peso passa sull'altro piede a F125. La posa da F162 è di nuovo quella della sorgente.

### Verifiche

- Si riaprono il rig a 47 ossa e la ricostruzione completa di R02. Scarto ammesso 5e-6 fra le matrici della prova centrale, fra le pose al comando e al rientro e quelle di Direction. Per il moto esterno l'errore ammesso è 2e-6 m o radianti. Sulle differenze a 960 Hz sono ammessi 0,02°/s e 0,00025 m/s di errore numerico, pari a circa 0,26 micrometri di posizione per intervallo.
- A 960 Hz, 97 vertici per suola. Per ogni vertice sotto 2 mm si confronta XY con l'inizio di ciascuna finestra continua. Nel video lo scarto massimo passa da 556,27 mm in A a 0,423 mm in B, arrotondato per eccesso. Si mantiene il limite di 0,53 mm dedotto dal controllo a 960 Hz di #208. Un secondo test segue il vertice più basso rispetto all'impronta piana sui tratti previsti. Si richiede meno di 0,1 mm di deriva sul perno, metà della tolleranza di Direction, con campioni più fitti nella rotazione. Richiesti meno di 0,5 mm sotto il piano e distacco delle due suole in volo.
- A 480 Hz sulle origini in spazio locale, limite di 16 mm per il polso come in Direction e di 20 mm per ginocchio e caviglia, poco sopra i 17,99 mm del controllo. Questi allarmi cercano discontinuità. A 120 Hz si controllano le 103 coppie di UpperBody e quattro accoppiamenti fra gambe opposte sotto il bacino. Restano esclusi orlo contro lo stesso stivale, interno delle articolazioni e istanti fra campioni.
- I parametri sono ripresi da [Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7987173296). La presenza dell'ultimo input da fermo, il verso effettivo del mezzo giro, l'andamento dello yaw, lo sterzo in aria e la frenata richiedono dati UE. Con Brendon a 30 e 60 fps rilevare vettore al comando, rotazione ai due appoggi, primo comando accettato, interruzione e contatti dopo compressione. Nessun export o collaudo di gameplay.

Nelle quattro B la deriva massima continua resta sotto 0,431 mm e quella del perno sotto 0,053 mm. Peggiore quota −0,083 mm, passo locale massimo di 14,89 mm sul polso e 18,05 mm sulle gambe, limiti arrotondati per eccesso. Nessun incrocio nelle coppie selezionate.

### Riproduzione

studio.blend contiene le azioni locali e le quattro traiettorie esterne. Retro_R02.blend ricostruisce anche il pilota in locale. Per alternare le azioni nella console di Blender da una copia di studio usare la stessa traiettoria nei due casi.

```python
import sys,bpy
sys.path.insert(0,bpy.path.abspath("//"))
import build
build.activate(bpy.context.scene,build.B,control=True)
build.activate(bpy.context.scene,build.B)
build.activate(bpy.context.scene,"B_135_opposto")
```

Per ripetere le verifiche usare una copia di #208 con le cartelle UpperBody e Direction. Linux, Blender 4.3.2 con NumPy e SciPy, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente. Mettere nella cartella superiore [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nel rispetto delle licenze del pilota. La serializzazione di Blender può variare, controllare le impronte prima di rigenerare.

```bash
sha256sum -c SHA256SUMS
cp ../review.py "$W/stage.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
