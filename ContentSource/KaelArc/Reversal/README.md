# Kael · cambiare direzione e rilasciare

[Camera di combattimento simulata](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Scena](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** su pavimento libero. Otto percorsi a partire dalla corsa a 400 cm/s di R02 con le braccia di #208, 17 giunti. Il confronto isola la scelta degli appoggi sulla stessa traiettoria preparata. Nessun comando di schivata.

![Freno, rotazione e ripartenza](proof/contact.jpg)

## Dalla corsa al nuovo asse

A mantiene il ciclo diretto sotto la rotazione e al rilascio passa alla posa di riposo. In B il peso scende sul piede che frena e Kael apre il passo con l'altro. Le spalle seguono lo sguardo, il bacino completa il giro sulle impronte successive. Con il comando ancora premuto Kael spinge sulla punta e torna al ciclo di partenza. Al rilascio accorcia l'ultimo passo e torna in appoggio su entrambe le suole. La caviglia libera conserva la velocità in entrata e riprende quella del ciclo in uscita.

| Azioni | Cambio asse F72 | Dopo F89 | Deriva A → B in mm, massima sui due lati |
|---|---|---|---:|
| Sinistra e Destra | ±90° | tenuto | 384,77 → 0,521 |
| Obliquo e ObliquoR | ±135° | tenuto | 386,87 → 0,521 |
| Inverso e InversoR | indietro | tenuto | 394,68 → 0,521 |
| Lascia e LasciaR | indietro | rilasciato | 394,68 → 0,521 |

Valori arrotondati per eccesso. Ingresso comune F36–72. Per il verso opposto è specchiato anche il piede di partenza. Il centro frena in 40 cm fino a F84. Poi riprende velocità in 36 fotogrammi, oppure decelera dal rilascio e si ferma a F97. Nel secondo caso la rotazione prosegue fino a F104. Il ciclo riparte a F123 oppure Kael resta fermo. Nessuna decisione in anticipo sul rilascio. Il verso del mezzo giro, l'accelerazione e la prosecuzione dello yaw dopo il rilascio sono ipotesi per lo studio.

## Cosa si misura

- Suole deformate, 194 punti sotto 2 mm. Deriva XY dal primo punto di ogni intervallo continuo di appoggio. A e B a 960 Hz per includere i tratti fra chiavi. Limiti 0,55 mm e quota −0,25 mm come nello [studio di sprint](https://github.com/eidolon-game/eidolon-main/issues/229#issuecomment-7997920057) per non peggiorare la corsa. In B la quota minima è −0,126 mm. Dal freno alla ripresa c'è una sola fase di volo, F117,375–122,6875. Nessun volo al rilascio.
- Posa e traiettoria a 240 Hz. A e B identiche fino al comando compreso e stesso centro lungo tutto il percorso. Inverso e Lascia identici fino a F89 incluso, anche sul lato opposto. Confronto di tutte le matrici rispetto alla radice tra F123–159 e F36–72 oppure la posa ferma di F123. Tolleranze di 0,000005 per coefficiente e di 0,000002 m sul centro per l'arrotondamento in singola precisione.
- Picchi in B per campione a 240 Hz, polsi 32,38 mm, giunti 43,80 mm, rotazione 6,52°. I tetti di 33 e 45 mm mantengono gli spostamenti entro il passo di corsa iniziale con margine inferiore al 3%. Seconda differenza della posizione in spazio mondo sotto 10 mm, incluso l'appoggio di frenata. Sulla caviglia libera ai due raccordi si richiede meno di 1,5 mm, circa un decimo dello spostamento del centro in corsa per campione. Risultato massimo 1,282 mm.
- Superfici di B a 120 Hz da F72 a F124. Zero incroci sulle 89 coppie selezionate fra i due arti inferiori, mani, maniche e strati del busto o del volto. Restano esclusi l'orlo sul proprio stivale, le altre coppie e gli intervalli fra campioni.
- 144 prove dei metodi MoveForward e MoveRight estratti dal C++ su 30, 60 e 120 Hz, due orientamenti della camera, controllo presente, sconfitta e controllo assente. Si verifica il vettore richiesto. Per indietro il vettore è identico nei due versi. Il centro simulato resta entro 400 cm/s e il picco di yaw entro 507°/s rispetto al limite di 540°/s. Il test esclude la fisica di Unreal.
- Video a 30 fps a 1× e ⅓× per ripetizione. Inverso da F36 a F158, altri casi da F64 a F136 a passi di due fotogrammi. Camera #246 a 235 cm dietro, 160 di lato, quota 156, inclinazione −10°, 90° orizzontali. La seconda ripresa segue ginocchia e stivali.

Sviluppo e Brendon devono misurare su copia UE 5.9.0 a 30 e 60 fps la direzione risultante da tastiera e stick, il verso della rotazione a 180°, la fase dell'appoggio al cambio di asse, il rilascio prima del giro completo e l'arresto contro ostacolo. Nessun export.

## Ripetere

In studio.blend assegnare a Kael l'azione B_Inverso e a Centro Percorso_Inverso, o gli altri suffissi della tabella. Per il confronto cambiare solo il prefisso B di Kael in A. La versione vestita Inversione_R02.blend si ricostruisce in W.

In una copia di #226 usare W assoluta ed esterna. Mettere il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
base=e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon
git show "$base/EidolonCharacter.cpp" > "$W/Character.cpp"
path=3d7f705c9d3d2cfd87dd54d02805b5ccd5c76f56:ContentSource/KaelContinuity
mkdir -p "$W/k/UpperBody"
for file in motion.py UpperBody/motion.py UpperBody/verify.py
do
    git show "$path/$file" > "$W/k/$file"
done
git show "$path/UpperBody/KaelArms.blend" > "$W/Arms.blend"
git show "$path/review.py" > "$W/stage.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --skin --gait --assemble
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
~~~
