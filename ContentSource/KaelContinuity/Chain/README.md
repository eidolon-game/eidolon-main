# Due schivate e cambio di input in aria

[Camera simulata](proof/game.mp4) · [Profilo](proof/close.mp4) · [Sorgente](studio.blend) · [Dati e casi](proof/checks.json) · [Regola confermata](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7987173296)

![Dalla prima ricezione al secondo appoggio](proof/contact.jpg)

Kael R02, rig di studio a 47 ossa. Il confronto in Blender copre due Q consecutive, lo spostamento del peso e il ritorno al controllo. Il secondo impulso deve partire mentre il corpo sta ancora assorbendo il primo. La correzione conserva la posa fino al nuovo comando, raccoglie le gambe durante lo stacco e trasferisce il moto dal torace all'avambraccio, al polso e alle dita. L'attore porta l'intero spostamento. Nessuno spostamento aggiunto a Root.

**Lettura del filmato.** Le due camere mostrano il caso a F120 a 60 fps, 1× poi ⅓×. Camera libera di #246 fuori combattimento, distanza 350 cm, offset 72 cm, quota 156 cm sulla base mobile, campo orizzontale 90°, 16:9. In dettaglio la camera segue l'avanzamento da un lato. In A si torna di colpo alla posa di stacco, mantenendo l'asse originale anche dopo il cambio di input. In B la seconda partenza avviene sulla gamba in carico e il corpo segue la tangente della traiettoria. La camera, il percorso esterno e gli istanti dei comandi coincidono. A è un controllo costruito in studio.

| Evento | Tempo di #208 | Tempo nel video |
|---|---|---|
| Prima Q | F102 | F84 |
| Prima ricezione ideale | F114,245 | F96,245 |
| Nuova pressione valida del caso centrale | F120 | F102 |
| Cambio di input laterale | F123 | F105 |
| Secondo appoggio | F132,245 | F114,245 |
| Ritorno a riposo | F180 | F162 |

Il sorgente riallinea sempre il secondo impulso a F102 per confrontare le alternative. I nomi B_Ripresa_120, 122 e 126 indicano il fotogramma del comando **secondo l'orologio originale**. A F126 il destro è appena entrato in carico. In questa sola variante una flessione compensata da un sollevamento del bacino fino a 7 mm consente al piede di superare il piano. I marker del primo recupero dopo il comando non vengono riemessi. Solo riferimenti visivi, nessun evento governa l'immunità o il movimento.

## Limiti e regressioni

- **20 tentativi C++ a 30 e 60 Hz.** Il verificatore estrae da e99cb82b il metodo Dodge e le due istruzioni che aggiornano timer e stamina, bloccando la revisione con SHA-256. Simula il chiamante, il terreno e i vettori. Primo decremento dopo un passo, ultimo prima del comando. A 60 Hz il primo tentativo idoneo è a F120 e a 30 Hz a F122. Il tentativo un passo prima fallisce senza coda. Verificati anche tasto tenuto senza nuovo Started, sconfitta, parata, aria, 24,99 e 25 stamina, diagonale e ritardo a F126. Tolleranza sul vettore di 0,001 cm/s per l'arrotondamento float. L'ordine input e tick in UE può cambiare la soglia.
- **Tre ingressi.** Nell'ordine F120, F122 e F126 il picco di spostamento locale del polso a 480 Hz è 12,45, 13,71 e 15,43 mm. Il taglio A del primo caso raggiunge 260,72 mm. Soglia di allarme 16 mm come in [Direction](../Direction/README.md). Nessun incrocio nelle 103 coppie di [UpperBody](../UpperBody/README.md) a 120 Hz durante i tre raccordi. Esclusi altri strati, incluso il difetto noto all'orlo di R02. Per ogni B restano identici 63.206 valori sulle 187 curve da F72 a F102 e da F114 a F168, valutati con il rispettivo scarto temporale. Matrici locali e punti della suola dopo il raccordo entro 0,000005 e 0,01 mm per il confronto in precisione singola.
- **27 percorsi.** Impulso 850 cm/s più 100 cm/s verticali, poi asse neutro o accelerazione laterale di 256 o 512 cm/s², sui due lati. Sono due ipotesi per provare la sensibilità ad AirControl, non accelerazioni misurate. Da F105 applicare la deviazione fino al ricontatto oppure rilasciare a F109 e conservare la velocità. In aria la componente in avanti resta 850 cm/s. Dall'appoggio la frenata segue la tangente. La deviazione massima è 5,30°, la rotazione massima 34,52°/s, sotto i 540°/s nominali. Il caso centrale usa il genitore riaperto in Blender. Le alternative riutilizzano i 194 vertici deformati delle suole su percorsi calcolati a 480 Hz. La riproduzione interattiva rigenera il genitore.
- **Appoggi.** Confronto dello stesso punto più basso con la posizione a suola distesa negli intervalli di [#208](../README.md). Nella prima ricezione A perde il contatto e l'errore XY raggiunge 175,39 mm. Alla seconda, con il cambio d'asse, arriva a 37,86 mm. In B sotto 0,2 mm su tutti gli appoggi, minimo verticale −0,365 mm arrotondato, almeno 0,94 mm di luce nella seconda fase di volo campionata. Soglie come in [Brake](../Brake/README.md), 2 mm per il contatto, 0,5 mm sotto il piano per gli estremi fra le chiavi. Il lastricato è scenografia.

**Stato limitato a Blender.** A Sviluppo e Brendon la verifica in UE 5.9.0 dell'ordine del tick, delle accelerazioni, della posizione dei piedi su terreno reale, del cambio in volo e della cancellazione dei segnali. Registrare input, stato a terra, timer, costo, asse dell'impulso, clip e rientro a 30 e 60 fps. Nessuna modifica alle azioni di prova di #244.

## Riproduzione

Usare una copia di #208 con [pilota R02](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) Kael.glb nella directory superiore al percorso assoluto W. Rispettare le licenze del pilota. Blender 4.3.2 Linux con NumPy e SciPy, Git, C++17, Python 3 con NumPy, Pillow e ModernGL, EGL, FFmpeg e caratteri di #208. Controllare le impronte prima di rigenerare, il file Blender può cambiare a parità di pose.

~~~bash
sha256sum -c SHA256SUMS
mkdir -p "$W"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
cp ../review.py "$W/stage.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
~~~

Aprire studio.blend nella cartella della consegna. Per il corpo completo usare Doppia_R02.blend generato in W e sostituire il percorso relativo della prima riga di configurazione con la cartella assoluta Chain.

~~~python
import sys, bpy
sys.path.insert(0, bpy.path.abspath("//"))
import build
build.inspect_case(122, -2.56, 109)
~~~
