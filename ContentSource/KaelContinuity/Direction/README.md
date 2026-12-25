# Kael · Q da fermo

[Camera di studio](proof/game.mp4) · [Tre quarti](proof/close.mp4) · [Rig e azioni](studio.blend) · [Misure](proof/checks.json) · [Vincoli di Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7987173296)

![Confronto fra ingresso diretto e articolato](proof/contact.jpg)

Il problema si presenta quando Q arriva senza il carico della corsa. A aggancia direttamente F102 di [UpperBody](../UpperBody/README.md) dalla posa ferma. B mantiene l'ultima posa fino al comando e inizia subito il tragitto. Flette le gambe durante lo stacco prima di abbassare il bacino. Spalle, avambracci e mani raggiungono in successione le pose in volo. Da F114, prima del primo contatto ideale a F114,245, ritrova esattamente il movimento originale. La ripartenza su W ha una prova separata in [#232](https://github.com/eidolon-game/eidolon-main/issues/231#issuecomment-7987485698).

A è un caso di controllo costruito in studio. I due video seguono lo stesso lancio laterale di +90° da F96 a F168 a 60 fps, prima 1× poi ⅓×. Camera ricostruita a 3,50 m, dettaglio a tre quarti. L'asse positivo va verso +X e Kael guarda inizialmente verso −Y. Il riferimento del gioco resta l'ultimo input normalizzato, in sua assenza la direzione avanti. I segni dello studio non assegnano un tasto fisso a un lato della camera.

## Limiti della traiettoria

Il controllo usa 850 cm/s sul piano e +100 cm/s in verticale al lancio. La quota e la frenata di riferimento sono quelle di #208. Lo spostamento è sul genitore esterno al rig. Per l'orientamento è stata scelta una rampa di 12 fotogrammi a velocità trapezoidale che non supera i 540°/s nominali. I cinque test usano la stessa azione locale a 0°, ±45° e ±90°. Il lancio usa il vettore iniziale fin dal primo istante. Il profilo di yaw effettivo, AirControl, l'ordine degli input, la frenata e il tick di contatto dipendono da Unreal. Una direzione fornita alla prova non garantisce che l'ultimo input sia disponibile da fermo. Restano da provare anche il settore posteriore, i cambi in aria, una parete e Q durante la frenata.

## Controlli

- A 480 Hz, il massimo passo locale del polso passa da 310,26 a 14,88 mm. La soglia di 16 mm per campione equivale a circa un sesto della larghezza della mano del pilota. È un allarme per discontinuità. Il valore esclude la traslazione del personaggio. Nel taglio A l'interpolazione brevissima fra le pose causa anche un passaggio sotto il piano di 59,86 mm.
- B lascia inalterate **40.579 chiavi** su 187 curve da F114. A 480 Hz sulle stesse pose non cambia nessuno dei 194 vertici delle suole rispetto a UpperBody. Le impronte hanno deriva massima 0,190 mm arrotondata per eccesso. Richiesti meno di 0,2 mm per restare al livello della ricezione di #208. Il minimo sotto il piano è −0,365 mm arrotondato, entro 0,5 mm e sotto la soglia d'appoggio di 2 mm. Il piano è geometrico, il lastricato è solo scenografia.
- L'errore sulle matrici alla riapertura deve restare sotto 5e-6 e sul tragitto sotto 2e-6 m per la singola precisione. Margine numerico di 0,01°/s sul picco di yaw. Si controllano anche la separazione in aria e le 103 coppie di autocontatto di UpperBody a 120 Hz fino al raccordo. Nessun incrocio selezionato. Resta il difetto noto di orlo e stivale. La verifica del rientro si basa sulle curve invariate e sulla prova precedente.
- Nessun tempo di blocco imposto alla risposta. A 30 e 60 fps in UE con Sviluppo e Brendon misurare stato al comando, vettore, orientamento, XY/Z, appoggio e primo cambio consentito, anche con nuova Q, deviazione o sconfitta. Nessun export o import.

## Riproduzione

studio.blend include le azioni locali A_Taglio, B_DaFermo e la sorgente B_Kael_Arms_47. Il genitore Spostamento esterno porta la traiettoria a +90°. Nella copia completa Direzione_R02.blend rendere visibile l'armatura per modificare l'azione. Per cambiare la direzione in una copia aperta di studio.blend usare la console Blender.

```python
import sys, bpy
sys.path.insert(0, bpy.path.abspath("//"))
import build
build.stage(bpy.context.scene, -45)
```

Per ripetere le verifiche usare una copia di #208 con la cartella UpperBody. Linux, Blender 4.3.2 con NumPy e SciPy, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente. Mettere nella cartella superiore [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nel rispetto delle licenze del pilota. La serializzazione di Blender può variare, controllare le impronte prima di rigenerare.

```bash
sha256sum -c SHA256SUMS
cp ../review.py "$W/stage.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
