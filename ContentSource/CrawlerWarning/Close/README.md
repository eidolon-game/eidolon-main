# Strisciante · la zampa durante il preavviso ravvicinato

[Camera di combattimento](proof/game.mp4) · [Testa e ginocchio](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS)

![Confronto delle due flessioni](proof/contact.jpg)

**Verificato in Blender, Prima Discesa.** In [Counter](../Counter/README.md) le zampe erano controllate contro la testa durante il contraccolpo. Estendendo la prova fino al morso si vede che la zampa anteriore entra nella testa in due flessioni successive. A è la precedente B di Counter. In B ho ripreso da [Exit](https://github.com/eidolon-game/eidolon-main/tree/20a3ab57f6436fcb465a6163de771e41c935cd49/ContentSource/KaelHit/Exit) la rotazione della prima articolazione con compensazione al piede. Cambiano esclusivamente gli otto canali dei due quaternioni upper_1_0 e foot_1_0 nell’intervallo aperto F80–97. La flessione del ginocchio porta la zampa verso l'esterno senza spostare l'impronta. Nessuna modifica al tempo della risposta o al danno.

| Distanza | Comando a 60 Hz | Incroci testa e zampa A → B, istanti | Minimo della lama | Denti a F97 |
|---|---|---:|---:|---:|
| 125 cm frontale | F68 | 23 → 0 | 0,400 mm | 0,019 mm |
| 130 cm a −12° | F66 | 12 → 0 | 0,484 mm | 0,285 mm |
| 130 cm a +12° | F70 | 12 → 0 | 0,254 mm | 0,285 mm |
| 130 cm frontale | F68, stamina 11,99 | 11 → 0 | nessun attacco | 0,019 mm |

Il danno non letale lascia proseguire il morso. Con stamina insufficiente Kael resta in attesa. Le prove precedenti restano valide per il frontale a 140 cm e per la rimozione al letale. Le finestre del comando e i 30 casi C++ isolati sono gli stessi di Counter e rimangono riferimenti distinti.

## Cosa controllare

- Nel montaggio a 30 fps, 1× e ⅓×, guardare F85 e F93. Il cerchio indica la zona di flessione, il numero conta le coppie di triangoli in incrocio in quel fotogramma. Il primo caso comprende il recupero, gli altri isolano F77–109. La camera simula #246 a regime, 90° orizzontali su 16:9, 235 cm dietro, 160 a destra, quota 156, inclinazione −10°. Il secondo filmato segue il ginocchio.
- Per ogni caso e lato A/B esaminare la geometria deformata di testa e mandibole contro tutte e sei le zampe e ciascuna zampa contro le altre. Si usano i triangoli interni alle regioni di peso prevalente, a 240 Hz fra F64 e F172 e 480 Hz fra F80 e F97, 501 istanti distinti. Nessun incrocio fra zampe. Variazione angolare per campione a 240 Hz e differenza tra passi angolari entro i valori di A più 0,01° per arrotondamento. Picco della rotazione da 3,235° a 3,151°.
- Confrontare le matrici di Kael R02 a 47 ossa, arma #115, corpo e altre zampe del rig a 22 ossa con l’azione precedente ogni quarto di fotogramma. Soglia 0,000005 per arrotondamenti della riapertura e della compensazione. Scarto misurato nullo fuori dalla catena corretta, inferiore a 0,00000032 sul piede. Almeno tre appoggi e deriva entro 0,5 mm come nel riferimento.
- Restano i test di Counter per l’arma contro l’intero Strisciante, gli indumenti bassi e gli stivali contro il mostro, la lama e la mano contro il corpo fino a F97. Dopo F97 la posa è identica al riferimento. Nessun incrocio campionato fra le parti controllate. Presa entro 0,1 mm. Distanza vertice-superficie della lama tra 0,12 e 0,70 mm nel taglio riuscito, mandibole entro 0,31 mm. Sono soglie visive sotto un pixel in campo lungo. Si conserva l'istante di minimo del taglio con distanza invariata entro 0,001 mm, tolleranza più stretta per rilevare una regressione. Dopo il morso separazione superiore a 400 mm. Nessuna garanzia sugli intervalli tra campioni o ad altre distanze.
- Per Sviluppo e Brendon, alla verifica separata a 30 e 60 fps controllare soprattutto che interpolazione e compressione mantengano libero lo spazio tra testa e zampa a 125 cm. Ripetere i due angoli e il rifiuto. Rimangono da concordare trattamento dell'affondo, scheletro, formato e marker. Nessuna esportazione per #244 o modifica ai master.

## Ripetere

Aprire studio.blend con Kael, CrawlerRig, Bersaglio e la spada. Scegliere sul primo l'azione A o B e sugli altri due Morso e Distanza con lo stesso suffisso. Il generatore salva anche Stretto_R02.blend con la pelle del pilota in W. Lavorare su una copia di #234, con W assoluta ed esterna. Mettere il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Blender 4.3.2 Linux con NumPy e SciPy, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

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
git show 20a3ab57f6436fcb465a6163de771e41c935cd49:ContentSource/KaelHit/Exit/studio.blend > "$W/Exit.blend"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--poses" "--test Stretto Sinistra Destra Rifiuto" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
