# Lo Strisciante cambia direzione dopo una seconda schivata

[Camera di gioco simulata](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Scena](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS) · [Primo distacco](../Breakaway/README.md)

![Rincorsa in curva e arresto davanti all’ostacolo](proof/contact.jpg)

**Prima Discesa, verificato in Blender.** La ripresa parte a F144 del mancato di Breakaway. Kael ha schivato all’indietro a F86 e lo Strisciante ha ripreso a correre dopo F97. Ora Kael può spendere altri 25 punti per Q. Si prova il cambio della direzione a centro già fermo, con il mostro ancora in movimento. Il secondo morso non è incluso. C’è un possibile blocco del preavviso da verificare in UE.

## Appoggi e direzione

A ruota in blocco una falcata rettilinea lunga quanto il percorso effettivo. B distribuisce la rotazione sulle sei zampe. Ogni terna in presa mantiene posizione e orientamento nel mondo mentre l’altra raggiunge impronte scelte lungo l’arco. In curva si accelera l’alternanza. La distanza in avanti fra piede centrale e piedi esterni aumenta di 62 mm durante la spinta. Senza questa apertura si sovrapponevano le punte di piedi adiacenti. Gli ultimi appoggi tornano al riposo entro 2,25 fotogrammi dopo lo stop. Le impronte usano il percorso futuro, da sostituire con previsioni sul movimento effettivo.

| Caso | Seconda Q | Rotazione finale del mostro | Arresto | Distanza tra centri | Deriva A, 240 Hz | Deriva B, 960 Hz |
|---|---|---:|---|---:|---:|---:|
| Destra | F148, −90° | −51,07° | F213 | 140 cm | 150,05 mm | 0,023 mm |
| Sinistra | F155, +90° | +54,12° | F216 | 140 cm | 169,00 mm | 0,027 mm |
| Diagonale | F150, −45° | −25,14° | F246 | 140 cm | 81,28 mm | 0,017 mm |
| Pietra | F148, −90° | −51,07° | F187 | 217,15 cm | 150,05 mm | 0,023 mm |

Segni di Q rispetto all’asse di uscita di Kael. Il centro dello Strisciante avanza di massimo 3 cm a ogni fotogramma a 60 Hz. A/B condividono la posizione e la rotazione del genitore. Il Tick orienta il passo verso Kael. L’orientamento visivo del rig resta una proposta per seguire tale passo. Non è stato aggiunto un percorso che aggiri gli ostacoli.

**Pietra.** Si impone il blocco del centro a 50 cm dalla faccia anteriore di una lastra di 68 × 18 × 76 cm. Durante gli ultimi nove fotogrammi il corpo arretra localmente di 89,4 mm. In B la mandibola resta a 0,301 mm dalla superficie a F187. Il punto proiettato è interno al rettangolo. La geometria di misura è il parallelepipedo solido nella scena. Il lastricato ruotato è la sua rappresentazione nel video. La posa resta in attesa, senza danno né rilascio temporizzato.

## Riscontro da portare in Unreal

[Tick e portata della preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonArenaEnemy.cpp#L35-L71). Lo script estrae il Tick, IsWithinReach e Dodge e sostituisce mondo, lancio e sweep con gli ingressi della prova. Dopo il comando ripetuto nello stesso tick, si conserva una sola spesa. Si misura l’arrivo fino a 3 s da F144 a 30, 60 e 120 Hz. Il caso con ostacolo impone il blocco al tick di arresto arrotondato e controlla che i tentativi continuino senza attacco. In corsia libera si ripete ogni ingresso con la stessa traslazione X di entrambi gli attori di 0, ±0,1, ±100, 1.500 e 3.000 cm.

| Frequenza | Arrivi liberi senza nuovo preavviso entro la fine della prova | Prove con blocco imposto |
|---|---:|---:|
| 30 Hz | 6 su 21 | 1 |
| 60 Hz | 13 su 21 | 1 |
| 120 Hz | 2 su 21 | 1 |

A 60 Hz, Destra con origine invariata parte da 233,302721 cm. Ultimo passo misurabile al tick 69. La distanza calcolata come radice torna 140 esatti mentre il quadrato supera 19.600 cm² di circa 3,64 × 10⁻¹² cm². Il test di distanza non richiede più movimento e il test sulla distanza al quadrato non concede ancora l’attacco. In altri casi rimane un passo troppo piccolo per modificare la posizione. La misura riguarda questo eseguibile Linux e le sue approssimazioni. Le frequenze osservate non stimano la probabilità del problema in gioco.

Sviluppo e Brendon, nella prova isolata tracciare posizione, Distance, SizeSquared2D, Step, esito di IsWithinReach e primo tick di preavviso con tutte le cifre, anche dopo aver traslato i due attori. Provare 30 e 60 fps, arrivo sotto e sopra soglia, nuovo movimento di Kael e blocco su pietra. Concordare il criterio di arrivo se il problema si riproduce. Controllare che il primo preavviso possa iniziare mentre termina l’ultimo appoggio. Nessun ritardo della logica per attendere le zampe.

## Tolleranze e ripetizione

- Entrambi i video a 30 fps, 1× e ⅓× da scena a 60 Hz. Camera libera di #246 a 350 cm, offset 72 cm, quota 156, inclinazione −10°, 90° orizzontali 16:9. In studio la rotazione segue la linea tra gli attori con ritardo massimo di quattro fotogrammi e scarto di 36,87° per leggere entrambi. Nel secondo filmato si vedono la piega, la presa e la mandibola.
- Sotto 0,5 mm dal piano, 24 vertici per piede e almeno tre appoggi. A parità di lettura a 240 Hz la deriva B resta sotto 0,001 mm. A 960 Hz si ammettono 0,05 mm di deriva e 0,08 mm sotto il piano, rispettivamente un decimo e meno di un sesto della fascia. La rotazione più veloce della zampa esterna aumenta da 4,51° a 7,62° per campione a 240 Hz in Sinistra. È il costo della maggiore escursione durante il cambio di lato. A 960 Hz si controllano soglie di 2° e 0,65° di variazione tra passi angolari, arrotondate sui picchi di 1,91° e 0,60°. Rivedere questo tratto alla frequenza di gioco e dopo compressione.
- Nessun incrocio campionato fra testa e zampe o tra due zampe in B a 240 Hz, sulle superfici interne alle regioni di peso prevalente. Si proiettano sulla direzione di separazione l'arma a 240 Hz e il corpo intero di Kael a 60 Hz, con margine richiesto di 500 mm, circa un raggio del mostro. Per Pietra entrambi a 240 Hz anche rispetto alla lastra, almeno 200 mm di spazio per Kael. Per il contatto visivo del mostro da 0,1 a 0,5 mm, sopra il rumore numerico ma sotto un pixel in campo lungo.
- Kael R02, 47 ossa e spada #115 identici tra A e B. Dalla posa di uscita si riprende la Q di Direction, con presa mantenuta, polso in ritardo rispetto al torace e correzione di stacco di Breakaway. Controllo dell’arma e delle coppie mano e abito a 120 Hz. Matrici entro 0,000005 e deriva della presa entro 0,005 mm per l’arrotondamento in singola precisione. Le 194 posizioni delle suole sono lette a 960 Hz in contatti continui entro 2 mm. Deriva massima 0,501 mm per un limite di 0,55 mm come nelle altre uscite laterali. Minimo −0,365 mm, entro gli 0,5 mm di Direction. Rimane il difetto orlo e stivale del pilota.

In studio.blend associare a Kael Gesto, a Q Lancio, a Bersaglio Mira, a CrawlerRig A o B e a Ostacolo Blocco, sempre con lo stesso suffisso di caso. Il generatore salva in W anche Curva_R02.blend con l’intera pelle di Kael. Scheletro e formato di destinazione, movimento dell’attore, compressione e marker da confermare prima dell’esportazione.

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
git show 392d47b042ce727f6afa9a6adca7a638baa50e55:ContentSource/KaelContinuity/Direction/studio.blend > "$W/Direction.blend"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --pairs --skin --gait --between --assemble
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
~~~
