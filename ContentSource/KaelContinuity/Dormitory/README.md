# Il posto di Kael · dal lume al cuscino

[Scena Blender](studio.blend) · [Camera a spalla](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Risultati](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** per la ricerca del letto, le pose di ascolto e l'uscita senza riposo. Il montante può coprire il centro del cuscino alla camera di riferimento. Prima di fissare la ripresa verificare l'angolo vicino alla testata.

![Confronto delle pose alla cuccetta](proof/contact.jpg)

## Che cosa cambia

[Regia F–G](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/docs/game/prima-discesa-regia-cinque-minuti.md), C5. Due copie del letto di [#137](https://github.com/eidolon-game/eidolon-main/pull/137), X ±270, Y 190 cm, rotazione 90°. Il [lume](https://github.com/eidolon-game/eidolon-main/issues/152) è sul montante a (187, 310, 104) cm. Come nello studio di illuminazione la mira passa al cuscino inferiore di destra. Rimane da confermare l'adozione del letto su due livelli. Nessun movimento della scaletta, delle coperte o della lampada.

Kael R02, 17 giunti. In A si ferma nella posa del passo di #212. B mantiene gli stessi passi, orienta per primo il volto e porta il peso verso il letto prima di rispondere. Il movimento si sviluppa al richiamo del sorvegliante, alla vista del lume e alla battuta della recluta sugli stivali. Segue un cenno verso il basso. Lo sguardo torna al cuscino al pensiero di Lyra. A F180 si rinuncia al riposo e la posa si distende. A F192 riparte la svolta del passo. In Rinuncia il rilascio parte a F90, prima di completare l'esame. Si può riselezionare Centro per un secondo ingresso. Il tragitto tra le due prove rimane libero.

| Percorso | Arresto X, Y, yaw | Scarto verso lume A → B a F76 | Scarto verso cuscino A → B a F93 |
|---|---|---|---|
| Centro | 105, 150 cm, 134° | 17,11° → 0,06° | 34,18° → 0,61° |
| Sinistra | −28, 116 cm, 127° | 9,04° → 0,07° | 25,83° → 0,22° |
| Testata | 132, 201 cm, 123° | 30,97° → 0,41° | 41,40° → 1,06° |
| Rinuncia | 105, 150 cm, 134° | 17,11° → 0,06° | uscita anticipata |

Nel file usare sul rig A o B e su Percorso Mondo con il medesimo suffisso. Video 1× e ⅓× per Centro, 30 fps. Camera simulata su braccio di 350 cm con scarto laterale di 45 cm, altezza 156 cm, mira a 106 cm e 90° orizzontali su 16:9. Seconda camera sul rapporto fra testa, lume e giaciglio. Pareti, montanti, tavole e luce calda sono supporti grafici ricostruiti in review.py dal [set di studio](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/ContentSource/FirstDescentDormLamp/room.py). Le stanze definitive, gli altri attori e le casse restano fuori dal confronto. Nel solo render si riusano immagini con camera identica e differenze inferiori a 0,000001 sulle matrici. I controlli usano i campioni originali.

### Che cosa vede Kael

L'asse della testa parte dal punto medio fra le cornee. Nel test geometrico, due raggi distinti da ciascuna posa di mira raggiungono il lume e poi il lino sotto i 70 cm. Si controllano il primo oggetto, il materiale, la posizione e la quota per escludere un falso positivo sul letto superiore. Dalla corsia sinistra uno dei due raggi passa per l'ottone davanti al diffusore. L'altro raggiunge la mica. Su ogni percorso almeno un raggio raggiunge la mica. Le direzioni verso gli interlocutori sono coordinate di prova.

Scarto massimo sui riferimenti 2,78° dal centro, 3,48° per singolo occhio. Soglie 3° e 4° per limitare il disallineamento a circa 5 e 7 cm a un metro, considerando la separazione fra le cornee. I raggi verificano la linea libera verso i riferimenti. Il rig non dispone di inseguimento oculare.

### Che cosa vede la camera

Prova del primo impatto dei raggi dalla camera a spalla sulla scena con pelle, nove punti per soggetto, su sette scarti laterali fra 5 e 65 cm. Ogni punto deve restare nel fotogramma. Il lume ha una griglia da 5 × 5,4 cm e il cuscino da 21,4 × 17 cm. I 1.008 raggi sono campioni, senza stima percentuale della superficie visibile.

Con 45 cm laterali il lume è visibile in tutti i campioni. Sul cuscino restano visibili 9 punti dalla corsia sinistra e 6 da Centro e Testata. A Testata il legno copre anche il punto centrale. Se si riduce il solo scarto a 15 cm tutti i 9 punti tornano visibili in ogni posa provata. **Proposta per Regia** da confrontare in UE con la camera libera, il braccio retratto e le sagome degli altri personaggi. Il video conserva la camera di riferimento a 45 cm. Nessuna modifica al gioco.

### Appoggi e confini

Le verifiche comuni sono quelle della [Gilda](../Guild/README.md). A 240 Hz, 97 vertici per suola, tolleranza 0,1 mm nella fascia di 2 mm sul piano e 0,5 mm di affondo per l'interpolazione delle chiavi a 120 Hz. Deriva massima sotto 0,036 mm e affondo sotto 0,139 mm. Allarmi rispetto al passo a 6 mm per i polsi, 12 mm per le caviglie e 1,5° per l'asse della testa in un campione. Picchi inferiori a 4,17 mm, 8,90 mm e 0,95°. Nessun incrocio a 60 Hz nelle 82 coppie selezionate fra mani, abiti, gambe e viso. Restano esclusi orlo e stivale dello stesso lato. Le 17 mesh deformate mantengono nei campioni almeno 373 mm dai tre oggetti, oltre i 35 mm richiesti per coprire due passi temporali del test a 87,2 cm/s.

Le pose segnano punti di risposta. Al dialogo interattivo di ch_02_sc_003 e ch_02_sc_006 lasciare la durata delle voci. Brocca, appoggio dell'equipaggiamento e reazioni di sorvegliante e recluta attendono i rispettivi oggetti, agganci e rig. Nessuna posa distesa. La regola Advance isolata riconosce una volta la proposta di passaggio da C5 a C6. Brendon e Sviluppo, verificare conferma dopo il rapporto, annullamento, ripresa, salvataggio fallito e doppio input. Solo dopo il salvataggio della notte si può passare alla dissolvenza e al mattino. Nessun cambio di stato della campagna o prova UE.

### Ripetere

Copia della bozza #208, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. W è una cartella esterna assoluta esistente. Collocare il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Verificare le impronte prima di rigenerare. La serializzazione Blender può variare. Cuccetta_R02.blend ricostruisce anche la pelle.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show 36ff34aa7a9d71231da6467c493475c724c127dc:ContentSource/ReviewGuildBunk/GuildBunk.glb > "$W/Right.glb"
cp "$W/Right.glb" "$W/Left.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:ContentSource/FirstDescentDormLamp/SM_Dorm_Lume.glb > "$W/Lamp.glb"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/Pivot.blend > "$W/Pivot.blend"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/motion.py > "$W/legs.py"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Quest/EidolonFirstDescentRules.h > "$W/Rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--study" "--hit Centro" "--hit Sinistra" "--hit Testata" "--hit Rinuncia" "--space" "--sight" "--camera" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
