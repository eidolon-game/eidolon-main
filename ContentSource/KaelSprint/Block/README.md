# Kael armato · dalla corsa alla guardia

[Camera di combattimento simulata](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Scena](studio.blend) · [Controlli](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** su quattro percorsi rettilinei senza nemico. Qui Kael continua a premere avanti. La decisione del danno in guardia è trattata a parte in [#236](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7988842630).

![Cambio di appoggio, pressione breve e rilascio](proof/contact.jpg)

## Cosa cambia

La [corsa di #230](../README.md) dà il ritmo a entrambi i lati. Kael accelera da F72 e raggiunge 650 cm/s a F105. La mano destra di R02 conserva la presa articolata su Valdris #115. Il braccio armato riduce l'oscillazione della spada e il sinistro passa più esterno vicino alla coscia.

A applica la posa di guardia ferma a tutto il corpo mentre il centro continua ad avanzare. Questo confronto costruito fa scivolare i piedi. B conserva i passi e porta l'arma in guardia attraverso dorso, braccio, avambraccio e polso. Il primo movimento del busto parte al comando. L'effetto della pressione e quello del rilascio hanno due curve separate. Una pressione di otto fotogrammi fa già tornare la mano prima di raggiungere la posa di tenuta. Nessun ritardo della guardia logica.

| Caso | Inizio del rallentamento | Guardia e uscita | Polso destro A → B in mm | Punta A → B in mm |
|---|---|---|---:|---:|
| Destro | F120, F sull'appoggio destro | F120–155 | 425,36 → 40,61 | 1.309,19 → 46,78 |
| Breve | F135, F sul sinistro | F135–143 | 304,09 → 38,85 | 1.286,37 → 48,08 |
| Rilascio | F155, Shift a passo iniziato | F172–198 | 309,92 → 38,85 | 1.271,79 → 39,69 |
| Sinistro | F165, F sul sinistro | F165–199 | 271,82 → 38,85 | 1.289,87 → 39,12 |

Le distanze sono picchi tra campioni a 240 Hz in spazio mondo, con punta a 91 cm lungo l'asse della spada. Nei primi due casi il tratto a regime finisce in anticipo. Nel terzo il comando avviene cinque fotogrammi dopo l'appoggio destro. Si mantiene il tempo del rotolamento già iniziato fino a F157,5. Il rallentamento del centro parte comunque a F155. A F172 la velocità di passaggio è circa 519 cm/s. Nell'ultimo caso il passo è quello della seconda revisione di #230 per l'intera sequenza. La rampa da 33 fotogrammi rimane un'ipotesi visiva. Il limite di velocità del codice cambia subito.

## Prove

- Riapertura della scena di studio e confronto di bacino, cosce, tibie e piedi con Sprint.blend a 240 Hz. F54 fino al primo comando di rallentamento incluso, fino a F226 per Sinistro. Scarto massimo 0,00000062 per coefficiente. Rientro alla corsa armata comune entro 18 fotogrammi dal rilascio di F. Limiti di 0,000005 sulle matrici e 0,000002 m per la traiettoria esterna, a copertura dell'arrotondamento in singola precisione.
- A 960 Hz su 194 punti delle suole entro 2 mm dal piano, deriva XY massima in B 0,544 mm nell'intera sequenza. Quota minima −0,235 mm. Limiti 0,55 e −0,25 mm per evitare regressioni della curva sorgente. In A la deriva del singolo periodo in guardia supera 82 cm anche sul tocco breve. Le misure di A escludono gli intervalli fuori guardia.
- A 240 Hz il centro percorre fino a 27,1 mm fra due campioni. I limiti di 45 mm al polso e 55 mm alla punta ammettono la traslazione più il gesto del braccio. Richiesto anche un picco della punta sotto il 5% del cambio diretto e un incremento angolare sotto 6,5° per i giunti, compreso lo stacco rapido della tibia della corsa originale. Presa entro 0,01 mm fra campioni, con la spada solidale a Hand.R.
- BVH a 120 Hz tra arma e personaggio e fra mani e indumenti selezionati. F54–226 per Destro. Per gli altri ingressi da 16 fotogrammi prima del rallentamento fino a F226. Il problema preesistente di vestibilità fra orlo e stivale di R02 resta fuori da queste coppie. Nessun cambio al corpo.
- Nel C++ isolato 48 casi a 30, 60 e 120 Hz su StartSprint, StopSprint, StartBlock ed EndBlock. Ingresso diretto in F, rilascio concomitante, pressione di Shift prima dell'uscita e sconfitta. Dopo il rilascio di F il limite rimane a 400 cm/s fino a un nuovo avvio dello sprint. Controllo testuale dei collegamenti Started, Completed e Canceled. Mondo, periferiche e velocità effettiva non sono collaudati.
- Riprese a 30 fps, 1× e ⅓× per ripetizione. Si mostra una volta la partenza comune e poi gli intervalli diversi. Destro F54–208, Breve F121–173, Rilascio F141–225, Sinistro F147–225. Camera #246 simulata, 90° orizzontali, arretramento 235 cm, scarto laterale 160 cm, quota 156 cm e inclinazione −10°. Il dettaglio segue la postura, poi la presa nel tocco breve e le suole durante il rilascio a metà passo.

**Sviluppo e Brendon** devono confrontare la rampa con la velocità effettiva, decidere la maschera delle braccia e confermare la compatibilità della presa con lo scheletro di destinazione. Su copia UE 5.9.0 provare a 30 e 60 fps anche con stick, Shift mantenuto, F rilasciato prima della posa, colpo durante la salita e cambio di input. Nessun export.

## Ripetere

In studio.blend scegliere una riga e assegnare alla coppia Kael e Centro rispettivamente B_Destro e Corsa_Destro, o i suffissi corrispondenti. Per A cambiare solo l'azione di Kael. La scena Sprint_F_R02.blend con pelle viene ricostruita in W.

Eseguire in una copia di #230 con W assoluta ed esterna, il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
base=e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon
git show "$base/EidolonCharacter.cpp" > "$W/Character.cpp"
git show "$base/EidolonCharacter.h" > "$W/Character.h"
path=3d7f705c9d3d2cfd87dd54d02805b5ccd5c76f56:ContentSource/KaelContinuity
mkdir -p "$W/k/UpperBody" "$W/k/Armed" "$W/k/Heavy"
for file in motion.py UpperBody/motion.py UpperBody/verify.py Armed/glb.py Armed/build.py Armed/verify.py Armed/studio.blend Heavy/studio.blend Heavy/build.py Heavy/review.py Heavy/verify.py
do
    git show "$path/$file" > "$W/k/$file"
done
git show "$path/review.py" > "$W/stage.py"
git show dfa47d449965f08076987fc55a63a5a9bb637571:ContentSource/KaelHit/Guard/studio.blend > "$W/Guard.blend"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/ValdrisRecruitSword.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --skin --gait --assemble
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
~~~
