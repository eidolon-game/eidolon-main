# Kael e Strisciante · difesa durante il passo

[Camera di combattimento simulata](proof/game.mp4) · [Contatto e impugnatura](proof/close.mp4) · [Scena](studio.blend) · [Controlli](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** su quattro percorsi preparati. R02 con 47 giunti e presa su Valdris #115, Strisciante a 22 giunti. Il passo di [Moving](../Moving/README.md) prosegue dopo il danno. L'azione di F resta indipendente dall'istante in cui la spada raggiunge la posa alta. Le mandibole cercano lo stivale anche con la guardia attiva. Nessuna parata fisica con la lama.

![Ingresso, contatto, rilascio e mancato](proof/contact.jpg)

## Quattro ingressi

A combina le gambe originali, il passaggio diretto alla postura delle braccia di [Guard](../Guard/README.md) e il mostro di Moving. B sfalsa dorso, gomiti e polsi e somma la risposta del busto al movimento esistente. Per entrambi la presa resta chiusa. La posizione del centro e la base delle gambe sono identiche.

| Azione | Centri a F97 | Velocità di Kael | Pressione di F | Danno con 12 stamina | Minimo denti a F97 | Incroci testa e zampe A → B |
|---|---|---:|---|---:|---:|---:|
| Passo | 117 cm, +12° | 49,21 cm/s | F66–127 | 3 | 0,187 mm | 38 → 0 |
| Tarda | 110 cm, +7° | 42,18 cm/s | F95–127 | 3 | 0,157 mm | 127 → 0 |
| Lascia | 123 cm, −16° | 56,24 cm/s | F66–80 | 12 | 0,240 mm | 15 → 0 |
| Fuori | 153,89 cm, quasi frontale | 6,60 cm/s | F66–127 | 0 | 105,646 mm | 0 → 0 |

Il disimpegno del giocatore non richiede una nuova azione di schivata. In Fuori i centri passano da 138,01 cm a oltre il limite di 140. Dopo la risoluzione a vuoto lo Strisciante avanza di circa 14 cm durante il recupero, fino a rientrare in portata. In A si muove la sola origine esterna. In B il torace assorbe la partenza e al primo gruppo di tre zampe segue il secondo, riusando il sollevamento già previsto. Deriva massima su un singolo appoggio da 140,064 a meno di 0,001 mm. Il rientro è in corsia libera.

### Mantenere lo spazio tra testa e zampe

Per i tre colpi il ginocchio anteriore ruota intorno alla linea fra attacco dell'arto e caviglia con compensazione sul piede. A 110 cm il solo cambio di piano lascia ancora la parte alta della zampa contro la testa. B anticipa l'avanzamento del torace fino a 52 mm fra F86 e F97, risolvendo di nuovo le sei catene rispetto alle impronte. L'anticipo si annulla al morso. Con questo raccordo il minimo campionato è 0,126 mm a F96,796875, 3,39 ms prima della decisione visiva di F97. Nessuna modifica al tempo di attacco del codice. Il bersaglio si muove ancora a F97 e la difesa tardiva sta ancora salendo.

## Misure e limiti

- Posa a 240 Hz fra F64 e F172. Confronto di radice, bacino, cosce, tibie e piedi con la scena Moving riaperta, dopo la rotazione comune di 180° e lo spostamento dell'origine. Scarto massimo 0,00000055 per coefficiente, sotto 0,000005 a copertura della precisione singola. Verifica delle 70 matrici fra scena completa e scena di studio. Prima della pressione e sugli ultimi 25 campioni le pose del giocatore coincidono fra A e B.
- Suole a 480 Hz su 194 punti nella banda dei 2 mm. Deriva sotto 0,01 mm e quota minima oltre −0,03 mm come in [Defeat](../Defeat/README.md). Per le sei zampe 24 vertici ciascuna a 240 Hz, fascia di 0,5 mm e uguale limite alla deriva. Almeno tre zampe portanti. Picchi per campione a 240 Hz sugli otto passaggi A/B, polsi 557,29 → 16,74 mm e punta teorica a 91 cm 1.273,31 → 42,50 mm. Tetti di 45 mm e 3,1° per il gesto, circa 49 mm di arco sul raggio della spada. Meno di 7° per la raccolta rapida del mostro come in Defeat.
- BVH di testa e mandibole contro ciascuna delle sei zampe. Base 240 Hz, 480 Hz da F80 a F102 e 3.840 Hz fra F96,5 e F97,5. Si contano gli istanti con incroci senza sommare le zampe colpite insieme. Stesso campionamento per il corpo del mostro contro gli strati inferiori di Kael selezionati a F97 sotto i 55 cm, ridotto a 60 Hz prima di F80 e dopo F132. A F97 controllo separato di 1.056 vertici dei denti contro gli oggetti interi selezionati. Limite di 0,31 mm come in Defeat. Per il mancato si conservano almeno 100 mm come in Moving.
- Arma contro mostro a 240 Hz. Arma contro giocatore, dita e coppie selezionate fra mani e indumenti a 120 Hz. Trasformazione mano–presa entro 0,005 mm per l'errore numerico, orientamento e attacco rispetto all'osso entro 0,000005 per coefficiente. Nessun incrocio campionato in B su queste coppie. Restano esclusi l'orlo iniziale del pilota, le altre coppie interne e gli intervalli fra campioni.
- 48 casi C++ isolati con i centri di Kael ricampionati dalla scena. Quattro percorsi e quattro condizioni al tick del danno, stamina 12, 11,99, copertura e immunità. La copertura impedisce la chiamata al danno, l'immunità la riceve e la scarta. Dopo l'avvio del preavviso la risoluzione cade al tick 17, 33 e 67 rispettivamente a 30, 60 e 120 Hz. In Fuori il centro nemico avanza per 3, 5 e 10 aggiornamenti. A 60 Hz la destinazione differisce da Blender per meno di 0,002 mm. Le superfici seguono il tempo della scena a 60 Hz. Il test C++ simula gli attori e le interrogazioni del mondo.
- Riprese F65–171 a 30 fps, 1× e ⅓× per ripetizione. Simulazione della camera #246 con arretramento 235 cm, scarto laterale 160, quota 156, inclinazione −10° e campo orizzontale 90°. Dettaglio su testa e zampe, contatto, mano e breve rincorsa.

Sviluppo e Brendon devono provare a 30 e 60 fps su copia UE 5.9.0 la distanza al tick, l'ordine fra F e danno, la presa al cambio di maschera, la pressione tardiva, il rilascio, l'uscita a vuoto e il primo passo con ostacolo. Le correzioni di distanza sono preparate. Nessun export.

## Ripetere

In studio.blend scegliere lo stesso suffisso per le azioni di Kael, CrawlerRig, Bersaglio e Passo. Per esempio B_Passo, Morso_Passo, Mira_Passo e Centro_Passo. Per A cambiare i primi due in A_Passo e Prima_Passo. Il generatore crea anche Passo_F_R02.blend con la pelle del pilota.
Eseguire in una copia di #236 con W assoluta ed esterna, il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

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
for run in --cache --exchange --skin --gait --assemble
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
~~~
