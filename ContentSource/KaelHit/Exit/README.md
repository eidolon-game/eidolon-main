# Dal morso alla guardia o al leggero

[Camera di combattimento](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** sui sei ingressi della tabella. Lo Strisciante colpisce a F97. Kael risponde prima che finisca il passo di recupero. Le prove del comando sono isolate dal motore. La fuga in Q e la rincorsa che ne deriva sono trattate in [#239](https://github.com/eidolon-game/eidolon-main/issues/239#issuecomment-7996730293). In questa cartella sono provati il consenso e il rifiuto di Q nel codice isolato.

![Zampa, taglio e due rientri in guardia](proof/contact.jpg)

## Cosa cambia

A passa direttamente dalla ferita alla posa di guardia o al taglio di tutto il corpo, poi torna alla fase corrente della ferita. B conserva la traiettoria del bacino, delle gambe e dei piedi. La risposta parte dal dorso, poi passa al braccio e infine al polso. Il corpo continua a spostarsi, quindi il taglio tiene conto della distanza al momento dell'arrivo. La mano di R02 a 47 ossa conserva l'impugnatura #115. Il busto riprende la risposta al morso quando l'azione si esaurisce.

| Fase del comando | Centri e orientamento di Kael | Leggero, polso A → B in mm | Guardia, polso A → B in mm | Scarto minimo lama–dorso in B |
|---|---|---:|---:|---:|
| F100 · tallone ancora carico | 140 cm, 0° | 103,31 → 37,06 | 442,90 → 16,21 | 0,379 mm a F113,853 |
| F112 · sinistro sollevato | 130 cm, +12° | 346,65 → 39,29 | 439,09 → 12,64 | 0,284 mm a F124,618 |
| F123 · sinistro arretrato | 125 cm, 0° | 150,07 → 36,54 | 480,94 → 11,23 | 0,316 mm a F137,083 |

Le colonne del polso riportano il massimo spostamento fra campioni consecutivi a 240 Hz sull'intera sequenza. La guardia è attiva al comando e rilasciata 25 fotogrammi dopo nello studio di posa. Il leggero risolve subito il danno. La lama passa sul dorso fra 210 e 235 ms dopo il comando. Le tre inclinazioni sono preparate sui tre ingressi. Il supporto in gioco del livello superiore di animazione, della presa articolata e dell'orientamento al bersaglio è da decidere.

### Correzione ravvicinata dello Strisciante

Estendendo [il controllo di portata](../Reach/README.md) al corpo del mostro ho trovato un incrocio fra la testa e la zampa anteriore +X prima del morso. È visibile anche sulle azioni di origine di [#234](https://github.com/eidolon-game/eidolon-main/issues/233#issuecomment-7996556427) quando usano la stessa riduzione di distanza. Le verifiche precedenti del dente sullo stivale restano valide. Il nuovo controllo copre F80–97 a 480 Hz. Sono 137 campioni per posa e per variante.

| Pose di Reach | Incroci prima → dopo |
|---|---:|
| 125 cm | 23 → 0 |
| 130 cm · frontale | 11 → 0 |
| 130 cm · +12° e −12° | 12 → 0 per lato |
| 135 e 140 cm | 0 → 0 |

La correzione K ruota il piano del ginocchio fino a 6,6° attorno all'asse anca–caviglia e compensa sul piede. L'ampiezza varia con l'accorciamento. A 140 cm la posa rimane identica. Sul campione più vicino il ginocchio si sposta al massimo di 27,78 mm. Le matrici degli altri giunti variano meno di 0,0008 anche fra le chiavi per effetto dell'interpolazione del piede. La misura in metri della deriva al suolo resta separata.

### Limiti dei controlli

- Il morso si risolve a F97, nei sei casi a meno di 0,31 mm dallo stivale. BVH sui triangoli inferiori e sui 1.056 vertici dei denti, 60 Hz di base, 240 Hz fra F88 e F118, 480 Hz fra F92 e F102. A F172 restano oltre 44 cm di separazione misurata sull'asse avanti. Tre o più appoggi, deriva sotto 0,001 mm contro 0,5 mm ammessi per la fascia di mezzo millimetro.
- F64–172, controlli delle 12 parti dell'arma contro lo Strisciante a 120 Hz, lama anche a 3.000 Hz durante il passaggio e 60.000 Hz intorno al minimo. Fascia di 0,15–0,70 mm per evitare lo zero numerico sotto la dimensione di un pixel in campo lungo. A 120 Hz nessun incrocio aggiunto con la mano, il corpo o le coppie mano e indumenti nei 43 fotogrammi dopo ogni comando. Non esclude contatti fra i campioni.
- Confronto di sette giunti con B_Hit a 240 Hz, soglia 0,000005 sulle matrici. Su 194 vertici a 480 Hz la differenza di posizione delle suole tra B e B_Hit resta entro 0,00042 mm. In una fascia di 2 mm dal piano la deriva assoluta massima è 0,133 mm, quota minima −0,041 mm. Soglie di regressione 0,16 mm e −0,05 mm per comprendere la versione campionata di B_Hit, 0,005 mm per l'errore aggiunto. Polso sotto 40 mm per campione a 240 Hz e sotto il 40% del riferimento diretto, punta sotto 125 mm. I limiti sulla velocità riflettono il picco del leggero.
- C++17 isolato con mondo e movimento simulati. 81 prove su tre ingressi a 30, 60 e 120 Hz. Dopo il primo morso si verifica la guardia che esclude attacco e Q, l'uscita dalla guardia, il leggero, il pesante, Q, i rifiuti per stamina, tempo residuo, invulnerabilità e assenza di appoggio fisico. Il piede sollevato nella posa non determina lo stato di movimento del codice.
- Video F81–171 a 30 fps. A/B a 1× e ⅓×. Camera simulata di #246 a 90° orizzontali, arretrata 235 cm e spostata a destra 160 cm, quota 156 cm e inclinazione −10°. Il dettaglio cambia lato dopo F97 per mostrare l'arma. Le tre prove del leggero precedono le tre guardie.

**Sviluppo e Brendon** devono confermare la priorità visiva e le maschere di giunti per il cambio di comando nello stesso tick del danno. Provare la copia UE 5.9.0 a 30 e 60 fps, anche con riarmo non scaduto, guardia rilasciata, stamina esaurita e blocco di camera. Verificare che il bersaglio non riceva un secondo danno al passaggio della lama. Nessun export o cambio al riferimento di #244.

### Ripetere

In studio.blend assegnare a Kael A o B con il suffisso Presto, Volo, Piede oppure F100, F112, F123. Assegnare al nemico B per il riferimento e K per la correzione, con distanza e angolo della tabella. Impostare anche Bersaglio. Nella console Python di Blender impostare `d, ang = 130, 12` oppure i valori della riga scelta, poi eseguire le righe seguenti.

~~~python
import math
t = bpy.context.scene.objects["Bersaglio"]
a = math.radians(-ang)
t.location = (math.sin(a)*d/100, -math.cos(a)*d/100, 0)
t.rotation_euler.z = a + math.pi
~~~

Il generatore ricostruisce anche la pelle del pilota in Uscite_R02.blend. Eseguire in una copia di #236 con W assoluta ed esterna, il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
base=e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon
git show "$base/EidolonCharacter.cpp" > "$W/Character.cpp"
git show "$base/EidolonMeleeReach.h" > "$W/Reach.h"
git show "$base/EidolonArenaEnemy.cpp" > "$W/Enemy.cpp"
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
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --knee --contact --exchange --skin --gait --assemble
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
~~~
