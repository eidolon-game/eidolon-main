# Lo Strisciante ritira le zampe dopo il morso

[Camera di combattimento simulata](proof/game.mp4) · [Punte e appoggi](proof/close.mp4) · [Scena](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS)

![Confronto fra i gruppi di tre zampe](proof/contact.jpg)

**Verificato in Blender** nei quattro distacchi di [Breakaway](../Breakaway/README.md). Il riferimento A è la precedente B con schivata armata e rincorsa. Tra due appoggi successivi le unghie della zampa posteriore oltrepassavano il tallone della centrale. Accadeva anche fra la centrale e l’anteriore. Il test precedente confrontava la testa con le zampe e misurava la deriva solo sulle chiavi.

In B le terne alternano l’appoggio ogni 4,85 fotogrammi circa, con un primo passo più breve quando la testa sta ancora rientrando. Le impronte esterne avanzano o arretrano di 5 cm nella parte centrale. L’ultima falcata riporta le sei estremità a riposo. Al distacco da terra la punta prende quota prima di avanzare. Ho normalizzato i quaternioni della radice e delle zampe per mantenere l’interpolazione fra chiavi anche con i valori iniziali di modulo molto piccolo. Nessuna modifica alle curve di spostamento dei due attori, al rig o alla velocità di rincorsa.

| Variante | Distanza iniziale | Schivata | Ultimo F | Istanti di incrocio A → B | Deriva A → B a 960 Hz, mm |
|---|---:|---|---:|---:|---:|
| Mancato | 130 cm | F86 +180° | 176 | 125 → 0 | 1,414 → 0,081 |
| Carico | 140 cm | F100 −180° | 182 | 154 → 0 | 2,073 → 0,081 |
| Sollevato | 130 cm | F112 +180° | 191 | 118 → 0 | 1,922 → 0,109 |
| Ritorno | 125 cm | F123 −180° | 201 | 165 → 0 | 2,141 → 0,125 |

## Controlli

- Da F80 fino all’arresto a 140 cm, 3.444 istanti a 480 Hz. BVH sui triangoli di ogni coppia fra le sei zampe e sulle sei coppie testa con mandibole contro zampa. Conteggio di istanti, anche in caso di più sovrapposizioni simultanee. Il dettaglio mostra invece il numero di coppie di triangoli all’istante visibile. Esclusi gli innesti nel corpo e le sezioni della stessa catena.
- A 960 Hz 24 vertici per piede e soglia di appoggio a 0,5 mm. Richiesti almeno tre appoggi, deriva sotto 0,15 mm e quota sopra −0,09 mm per lasciare margine rispetto alla fascia di appoggio. In Ritorno il minimo passa da due a tre. Quota peggiore globale da −1,401 a −0,071 mm. Passo angolare massimo da 1,742 a 1,511° per campione. Il limite di 1,6° mantiene il picco del rientro entro il 6% di quello iniziale comune ai quattro casi.
- A 240 Hz le matrici mondiali delle 47 ossa del pilota e di Valdris coincidono con A. Sulla creatura da 22 ossa scarto sotto 0,000005 per coefficiente fino a F97 e all’arrivo, e sull’intera sequenza per testa, mandibole e radice. Stessa tolleranza per la riapertura, per gli arrotondamenti delle trasformazioni in singola precisione.
- Verificati nuovamente lama contro Strisciante a 240 Hz, strati inferiori di Kael contro creatura a 60 Hz con raffittimento a 240 e 480 Hz nella finestra del morso come in Breakaway. Nessun incrocio rilevato. A F97 dente a 0,0191 mm dallo stivale nei tre colpi, oltre 1.295 mm di luce lungo il corridoio nel mancato. Alla fine oltre 634 mm di separazione longitudinale. Presa relativa entro 0,005 mm. Restano i limiti di R02 su orlo e stivale.
- Per passare da Mancato a [Corner](../Corner/README.md) cambiare azione dello Strisciante e del suo genitore a **F143,25**, poi di Kael e del suo genitore a **F146**. Anticipare il secondo cambio troncherebbe la coda della schivata. Verificati i quattro raccordi sulle matrici entro 0,000005, picco angolare di 5,24° a 240 Hz sotto gli 8° ottenuti riportando a 240 Hz il limite di 2° a 960 Hz della curva. Il test compone le pose in memoria. I filmati seguono il rettilineo.
- Si riusano i dodici casi C++ isolati della stessa traiettoria, con impronta controllata. Le impronte finali presuppongono una destinazione nota. Sviluppo e Brendon devono misurare sul movimento reale in UE 5.9.0 a 30 e 60 fps la continuità fra i due rami, i contatti dopo compressione e il riarmo a 140 cm segnalato in [#239](https://github.com/eidolon-game/eidolon-main/issues/239#issuecomment-8000638865). Nessun export o aggiornamento del codice di gioco.

## Ripetere

In studio.blend scegliere una riga, per esempio Sollevato. Assegnare B_Sollevato a Kael, Lancio_Sollevato a Q, Insegui_Sollevato a Bersaglio e Morso_B_Sollevato a CrawlerRig. Per il riferimento cambiare solo quest’ultima azione in Morso_A_Sollevato. Il generatore salva anche Passi_R02.blend con Kael completo. I due video a 30 fps alternano i casi nell’ordine della tabella, da F84, F98, F142 e F142, 1× e ⅓×. La prima vista simula la camera #246 nel corridoio, 90° orizzontali e inclinazione −10°. Il secondo video segue le punte di lato.

Eseguire in una copia di #240 con W assoluta ed esterna, il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore, Blender 4.3.2 Linux con NumPy e SciPy, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
path=3d7f705c9d3d2cfd87dd54d02805b5ccd5c76f56:ContentSource/KaelContinuity
mkdir -p "$W/k/UpperBody" "$W/k/Armed" "$W/k/Heavy"
for file in motion.py UpperBody/motion.py UpperBody/verify.py Armed/glb.py Armed/build.py Armed/verify.py Armed/studio.blend Heavy/studio.blend Heavy/build.py Heavy/review.py Heavy/verify.py
do
    git show "$path/$file" > "$W/k/$file"
done
git show "$path/review.py" > "$W/stage.py"
git show 28d3706785a8804af66744230894e4f8f6a8044f:ContentSource/KaelHit/Reach/studio.blend > "$W/Reach.blend"
git show 85f59d4f70c459d58480673b0439415c10b3e83c:ContentSource/FirstDescentRig/SK_CrawlerStrike.glb > "$W/Crawler.glb"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/ValdrisRecruitSword.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
mkdir -p "$W/prior"
for file in build.py verify.py
do
    git show d00147a54f52bc85f66838d048b7ebc14744c804:ContentSource/CrawlerWarning/Counter/"$file" > "$W/prior/$file"
done
git show 20a3ab57f6436fcb465a6163de771e41c935cd49:ContentSource/KaelHit/Exit/studio.blend > "$W/Exit.blend"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--poses" "--exchange Mancato Carico Sollevato Ritorno" "--legs Mancato Carico Sollevato Ritorno" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
