# Dal morso alla schivata e alla rincorsa

[Camera di combattimento simulata](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Scena](studio.blend) · [Controlli](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** nei quattro casi qui sotto. Il primo è un morso a vuoto. Negli altri tre Kael riceve il colpo e comanda Q a tre fasi diverse della ferita. In tutti i casi lo Strisciante torna a 140 cm. Il nuovo attacco resta fuori dal filmato.

![Schivata e rincorsa](proof/contact.jpg)

## Cosa guardare

A interrompe la posa e applica la schivata di [#208](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7989965160) col braccio armato, poi trasla lo Strisciante durante il rientro del morso. È un confronto costruito. In B la spinta parte allo stesso comando. Il piede si alleggerisce prima di seguire il bacino. Dorso, braccio e mano raggiungono la posa di uscita in tempi successivi. La presa resta quella a 47 ossa di R02 con Valdris #115. Il busto dello Strisciante continua a ritrarsi mentre il centro avanza. Due gruppi alternati di tre zampe si portano verso i prossimi appoggi e rallentano insieme all'arrivo. La rotazione del piano delle ginocchia anteriori libera il passaggio della testa anche nell'ultima falcata.

| Ingresso | Centri iniziali | Q e rotazione | Passi di rincorsa, primo e ultimo F | Deriva peggiore zampa A → B in mm | Picco punta A → B in mm a 240 Hz |
|---|---:|---|---|---:|---:|
| Mancato | 130 cm | F86, +180° | 98–176 | 1.173 → 0,00036 | 627 → 133 |
| Carico | 140 cm | F100, −180° | 101–182 | 1.363 → 0,00027 | 626 → 120 |
| Sollevato | 130 cm | F112, +180° | 113–191 | 1.623 → 0,00031 | 1.363 → 118 |
| Ritorno | 125 cm | F123, −180° | 125–201 | 1.933 → 0,00037 | 1.053 → 109 |

Le misure sono in spazio mondo. Nel primo caso il picco del polso sale da 78,62 a 81,45 mm durante il giro, mentre sul piede sollevato scende da 354,08 a 85,64 mm. La punta è il punto a 91 cm sul prolungamento dell'asse dell'arma. Le soglie di 95 mm per il polso, 140 mm per la punta e 24% della variante A per il rapporto dei picchi ammettono la traslazione di 35,42 mm più la rotazione durante il singolo campione. Prima del comando e da 12 fotogrammi dopo, tutte le matrici corporee coincidono con A a 240 Hz.

## Prove e limiti

- Kael al suolo, ultimo input all'indietro, Q da 850 cm/s e 100 cm/s verticali, frenata e rotazione esterne riprese da Rear. Inseguimento rettilineo senza ostacoli a 180 cm/s. Distanza percorsa dallo Strisciante fra 229,30 e 244,30 cm. Il ritorno dell'ultimo gruppo di zampe usa l'arrivo previsto. Nessuna prova del cambio di destinazione in corsa.
- A F97 separazione lungo il corridoio di almeno 1.295 mm nel mancato. Negli altri tre ingressi il dente arriva a circa 0,019 mm dallo stivale, entro la fascia di 0,31 mm di [#236](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7996975032). Per il mancato si usa il morso di massima estensione. Alla fine oltre 634 mm di separazione tra le parti inferiori e il mostro, con Kael rivolto in direzione opposta. Lo scarto su Y dei volumi non è la distanza sulle superfici.
- BVH sugli strati inferiori di Kael selezionati a F97 sotto 55 cm, 60 Hz di base, 240 Hz fra F88 e F118, 480 Hz fra F88 e F102. Denti misurati sui 1.056 vertici dello smalto. Controllo di testa e mandibole contro tutte e sei le zampe a 240 Hz e a 480 Hz fino a F102. Arma contro mostro a 240 Hz, contro corpo e dita a 120 Hz dal fotogramma precedente Q, insieme alle coppie mano e indumenti. Nessun incrocio campionato in B su queste coppie. Restano esclusi l'orlo e le altre coppie interne del pilota.
- Sotto 2 mm dal piano, deriva XY delle 194 posizioni delle suole di Kael a 960 Hz entro 0,431 mm e quota minima −0,083 mm. Limiti di 0,5 e −0,09 mm per mantenere l'errore di atterraggio della curva Rear entro un quarto della fascia e lo schiacciamento sotto un decimo di millimetro. Per il mostro 24 vertici per piede, appoggi entro mezzo millimetro dal piano misurati a 240 Hz. Almeno tre in ogni istante campionato. Matrici tra scena snella e completa entro 0,000005 per coefficiente, presa entro 0,005 mm, compatibili con calcolo in singola precisione.
- Dodici prove C++ isolate. Si esercitano Dodge, Tick del nemico, TakeDamage e portata con mondo e traiettoria del giocatore simulati a 30, 60 e 120 Hz. Avvio della schivata arrotondato al tick più vicino rispetto alla risoluzione. Il nuovo preavviso inizia uno o due tick dopo l'ultimo passo sopra 0,000001 cm. La durata del primo preavviso è 17, 33 o 67 tick. A 60 Hz corrispondono i quattro intervalli di rincorsa riportati in tabella.
- Video 30 fps da F81, un fotogramma ogni due, 1× e ⅓× per ripetizione. Simulazione della camera #246 lungo l'asse del corridoio, campo orizzontale 90°, inclinazione −10°, quota 156 cm, arretramento 235 cm e spostamento laterale 160 cm. Il secondo video passa dal contatto al giocatore e poi alle zampe.

**Sviluppo e Brendon** devono verificare in UE 5.9.0 su copia separata a 30 e 60 fps l'ordine tra danno, lancio, spostamento, riarmo e ripartenza del preavviso, anche contro muro e con nuova sterzata. Da confermare il raccordo fra orientamento della camera e due versi di rotazione. Nessun export, nessuna modifica al danno o al timer.

## Ripetere

In studio.blend scegliere una riga della tabella, per esempio Sollevato. Assegnare B_Sollevato a Kael, Morso_B_Sollevato a CrawlerRig, Lancio_Sollevato a Q e Insegui_Sollevato a Bersaglio. Cambiare B in A solo sulle due armature per il riferimento. Impostare da F80 all'ultimo passo della riga. Il generatore ricostruisce anche Fuga_R02.blend con la pelle del pilota.

Eseguire in una copia di #240 con W assoluta ed esterna, il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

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
git show 5721e8f575d30f31d43c9a28ee9ee582822eab06:ContentSource/KaelContinuity/Rear/studio.blend > "$W/Rear.blend"
git show 20a3ab57f6436fcb465a6163de771e41c935cd49:ContentSource/KaelHit/Exit/studio.blend > "$W/Exit.blend"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --exchange --skin --gait --assemble
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
~~~
