# Kael · Q durante la frenata

[Camera di studio](proof/game.mp4) · [Profilo](proof/close.mp4) · [Rig e azioni](studio.blend) · [Misure](proof/checks.json) · [Contratto di Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7987173296)

![Prima del comando, interruzione, volo e ricezione](proof/contact.jpg)

Alla pressione valida di Q il personaggio parte con l'ultimo vettore di input. Qui il vettore è in avanti. Il corpo continua il gesto di frenata per la frazione di movimento già iniziata. Il sinistro lascia il punto di frenata, le ginocchia si raccolgono e le braccia seguono il busto. La ricezione riusa quella di [UpperBody](../UpperBody/README.md).

Per il confronto l'asse del tempo pone il comando a F102 in ogni azione. Ogni ingresso recupera i dodici fotogrammi che precedono il momento scelto nella corsa originale. Nessuna attesa fino a F102 del vecchio movimento. I tempi sono a 60 Hz.

| Azione | Q nella frenata originale | Velocità al comando |
|---|---:|---:|
| B_Freno_73 | F73 | 366,67 cm/s |
| B_Freno_78 | F78 | 200 cm/s |
| B_Freno_83 | F83 | 33,33 cm/s |

Entrambi i video mostrano F78 a 1× e ⅓×. A_Taglio_78 collega direttamente la frenata alla posa di spinta preparata. È una prova di controllo. B_Freno_78 conserva la posa al comando, smorza il moto entrante e raccorda le diverse articolazioni durante il volo. Il tragitto del genitore esterno è identico nei due casi. Camera ricostruita a 3,50 m, dettaglio di profilo. Il piano geometrico guida gli appoggi, il lastricato è solo scenografia.

## Controlli

- Il verificatore riapre il file, confronta le azioni con il riferimento di #208 e campiona le pose e 194 vertici delle suole a 480 Hz. Le tre B conservano i valori delle chiavi entranti fino al comando e le chiavi da F114 a F168. Errore sulle matrici e sulle suole in ricezione pari a zero. Limiti di 5e-6 sulle matrici e 0,01 mm per il confronto differenziale delle suole, compatibili con la precisione singola.
- Nel confronto centrale la deriva orizzontale massima nei periodi di appoggio passa da 29,44 a 0,19 mm. Limite 0,2 mm per restare al livello di #208. Su tutte le B il piano resta libero durante il volo campionato. Il minimo in ricezione è −0,365 mm arrotondato, entro la tolleranza di 0,5 mm. Soglia di contatto 2 mm. Si misura lo stesso punto del tallone o dell'avampiede rispetto all'impronta piana.
- Passo massimo locale del polso a 480 Hz fra F101,5 e F114 da 168,36 a 11,41 mm. Sull'intera finestra delle B il massimo è 12 mm arrotondato per eccesso. Si mantiene l'allarme di 16 mm definito per [Direction](../Direction/README.md). Nessun incrocio fra le 103 coppie di UpperBody nelle tre transizioni da F90 a F114 a 120 Hz. Non inclusi orlo contro stivale, altri gruppi e istanti fra campioni.
- L'impulso esterno usa 850 cm/s sul piano e +100 cm/s verticali dal comando. La tolleranza sul modulo XY nel volo è 0,01 cm/s per la differenziazione della traslazione in singola precisione. Velocità di ingresso e frenata sono ipotesi di studio. Il risultato non autorizza una curva di gameplay. Dopo #92 verificare con Brendon e Sviluppo l'ordine del comando rispetto al tick, il vettore effettivo, l'uscita su ostacolo, la ripresa e una seconda Q a 30 e 60 fps. Nessun export o collaudo UE.

## Riproduzione

studio.blend include il rig esteso e le quattro azioni. La coppia centrale condivide il genitore esterno. Per cambiare anche la fase in una copia aperta di studio.blend usare la console di Blender. Freno_R02.blend ricostruito in W contiene il corpo del pilota.

```python
import sys, bpy
sys.path.insert(0, bpy.path.abspath("//"))
import build
build.inspect_case(73)
build.inspect_case(83)
build.inspect_case(78)
```

Usare una copia di #208 con UpperBody e Direction, Blender 4.3.2 Linux con NumPy e SciPy, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente. Mettere nella cartella superiore [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nel rispetto delle sue licenze. Verificare le impronte prima di rigenerare, la serializzazione di Blender può variare.

```bash
sha256sum -c SHA256SUMS
cp ../review.py "$W/stage.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
