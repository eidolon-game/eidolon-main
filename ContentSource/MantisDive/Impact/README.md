# Mantide d'architrave e Kael · interruzione della picchiata

[Camera di studio](proof/game.mp4) · [Lama e spalla](proof/close.mp4) · [Rig accoppiati](studio.blend) · [Misure](proof/checks.json) · [Picchiata libera di #218](../README.md)

![Avvicinamento, uscita della lama, compressione e riarmo](proof/contact.jpg)

**Il contatto sul giocatore è uno studio condizionato.** Il codice [SweepDive](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonLintelMantis.cpp#L115-L126) interrompe il moto al primo blocco. Nella prova centrale, dopo 320 cm di corsa, il punto più basso del modello è ancora a 118 cm da terra. Se si blocca l'intero moto in quel punto, il rig in riposo rimane sospeso di circa 91 cm. Il gioco non fornisce la discesa successiva usata nei due filmati. Prima di scegliere la soluzione, serve la misura dell'arresto sul volume reale.

### Cosa viene confrontato

In entrambi i lati si ferma XY e si lascia **solo in studio** che la quota del genitore esterno segua il tratto verticale della picchiata originale fino al piano. La distanza orizzontale residua di 80 cm da Kael è una condizione di prova. Il calcolo tiene separati il tempo del primo blocco, l'arrivo visivo della lama e la ricezione delle sei zampe. Nessuna traslazione della root, gravità aggiunta, variazione della scala o attivazione di danno nella clip.

A riutilizza la coda della picchiata a vuoto su questo tragitto interrotto. B limita l'avanzamento del torace, trattiene la lama opposta e orienta la destra della Mantide sulla spalla destra del pilota. Kael cede sulle gambe, sposta il bacino e ruota la spalla. La testa segue in ritardo. Durante la risalita le falci si allargano per liberare i polsini. Le sei catene compensano il nuovo assetto del torace. Il ritorno breve inizia a contare dall'interruzione XY. La risposta di Kael è la stessa nei due lati.

| Caso | Distanza iniziale | Angolo di Kael | Stop XY | Fotogramma di stop | Termine breve |
|---|---:|---:|---:|---:|---:|
| B_Vicino | 368 cm | −8° | 288 cm | F73,2 | F124,2 |
| B_Centro | 400 cm | 0° | 320 cm | F73,8 | F124,8 |
| B_Lontano | 436,92 cm | +8° | 356,92 cm | F74,4 | F125,4 |
| Q_Lato | 400 cm | uscita laterale | 480 cm totali | F82,2 | recupero lungo fino a F208,2 |

La direzione si fissa all'inizio, in accordo con Begin. I tre colpi sono frontali contro un bersaglio fermo fino alla risposta. Gli angoli cambiano la posa del bersaglio. Nel quarto caso Q parte a F57. Il mancato usa la durata di 2,10 s e l'attacco a percorso intero di #218. La schivata riutilizza la versione a 17 ossa di #208, ritagliata prima di Q. Il gesto non assegna immunità. Manca una prova sul giocatore ancora in moto al contatto e con ingresso obliquo rispetto alla nicchia.

I filmati mostrano B_Centro da F39 a F212 a 60 fps, 1× e ⅓×. La prima vista è dietro al giocatore, a 3,50 m con scarto di 45 cm, la seconda inquadra dall'alto il passaggio fra lama e spallina. Le pose vengono da Blender. Materiali semplificati, colori dei vertici mediati per primitiva e lastre di studio. Il suolo di prova è piano con piattaforma a 1,80 m. I due video del [lancio a vuoto](../README.md) mostrano il preavviso completo.

### Risultato sui due corpi

| Variante | Prima distanza minima campionata | Scarto dopo lo stop | Quota residua del genitore allo stop | Separazione finale campionata |
|---|---:|---:|---:|---:|
| Vicino | 0,119 mm a F75,736 | 42,3 ms | 101,77 cm | 161,67 mm |
| Centro | 0,207 mm a F75,183 | 23,1 ms | 91,43 cm | 171,99 mm |
| Lontano | 0,120 mm a F74,875 | 7,9 ms | 81,84 cm | 161,67 mm |

Nel confronto centrale si passa da 66 riscontri di incrocio a zero, contando una volta ogni combinazione di istante e superficie colpita. Anche le altre due traiettorie B e la Q non hanno incroci tra i partecipanti ai campioni controllati. Per la Q la separazione fra le scatole da F69 non scende sotto 643 mm. Con gli appoggi la deriva peggiore è di 0,172 mm per la Mantide, 0,012 mm per Kael colpito e 0,457 mm in Q. L'orlo torna a intersecare la parte alta dello stivale nei 62 fotogrammi controllati, su entrambi i gruppi già noti. Nessun altro incrocio nelle coppie selezionate.

Il momento di riferimento per il cedimento del giocatore è lo stop imposto. Il bacino comincia a cedere 1,5 fotogrammi dopo. Rispetto all'avvicinamento minimo della lama la reazione parte circa un fotogramma prima nel caso vicino e un fotogramma dopo in quello lontano. Non si può prendere la lama come orologio del danno. Il ritardo va misurato e giudicato alla camera effettiva.

### Lettura delle prove

- Pose dei due rig verificate dopo la riapertura di B_Centro. Le posizioni dei vertici rigidi del derivato sono associate al GLB originale con il controllo di #218. Le tessiture e il corpo di Kael restano nelle copie locali. Per gli scarti delle matrici si usa 5e-6, per le traslazioni esterne 2e-6 m e per la posa a Ready 2e-6, per tenere conto della precisione singola.
- A 600 Hz si misurano il piano e la deriva delle punte sotto 0,5 mm di altezza. Alla posa compressa è concesso meno di 0,2 mm di scorrimento e meno di 0,1 mm sotto il piano, tenendo conto dei 0,109 e 0,061 mm della variante più lenta. Per Kael si confrontano 97 vertici per suola in ogni tratto sotto 2 mm. La soglia è 0,25 mm con le suole piantate, 0,53 mm per la Q di #208 già controllata a 960 Hz. Il minimo deve restare sopra −0,5 mm.
- Test BVH fra i triangoli dei due partecipanti da F69 a 60 Hz. In prossimità dell'urto si sale a 600 Hz fra mezzo fotogramma prima e nove dopo. Nelle B con colpo, a posa stabile dopo F128 viene controllato di nuovo il distacco a F212. Per il contatto si misura il vertice della lama destra più vicino ai triangoli davanti a Kael, con limite di 0,5 mm sulla spallina. Per il rilascio si usa la distanza campionata dai vertici di Kael alla superficie della Mantide, considerando i vertici entro 30 cm dalla quota longitudinale più vicina e un margine minimo di 30 mm per distinguere il rilascio da uno sfioramento. Nella Q si richiedono almeno 10 cm di aria tra le scatole, per distinguere l’uscita laterale da un passaggio radente. Un margine negativo fra scatole allineate agli assi non equivale a un incrocio fra superfici.
- Si ricontrollano le coppie di zampe, falci e torace previste da #218 a 60 Hz. Su Kael si controllano stivali opposti, mani, abiti, spalle e polsini da F66 a F127. L'orlo contro lo stesso stivale resta un difetto noto di R02 e viene contato a parte. Restano esclusi le giunzioni del rig, le superfici non selezionate e gli istanti fra campioni.
- Con lo stesso test C++ di #218 a 30, 60 e 120 Hz, a 60 Hz la simulazione a 320 cm passa a HitRecovery al tick 74 e torna a Ready al 125, con moltiplicatore 1. Sull'ostacolo torna al 200 con 1,6. Nel mancato completo torna al 209 con 1,6. Non sono tick registrati in Unreal.

- Vicino al minimo di ciascuna B si ripete il controllo fra lama e corpo a 6.000 Hz per ±0,14 fotogrammi e a 60.000 Hz per ±0,013 intorno al nuovo minimo. Il primo passaggio ha permesso di scoprire un incrocio fra due campioni a 600 Hz nel caso vicino. La punta deve arrivare entro tre fotogrammi dal blocco, sulla spalla destra fra 1,28 e 1,55 m, per evitare una risposta lontana più di 50 ms dal riferimento. I limiti sono criteri di studio.
- A 240 Hz fra F66 e F128, passi massimi locali di 13,06 mm al polso in risposta, 23,98 in Q e 24,80 al torace della Mantide. I limiti di 14, 25 e 26 mm lasciano circa 1 mm di margine sulla curva controllata per rilevare scatti introdotti da successive revisioni. Misurano la posa al netto delle traslazioni esterne.
- Altri 54 casi sulle sole regole C++ incrociano 30, 60 e 120 Hz, le tre distanze, gli angoli della traiettoria rispetto alla nicchia di 0°, 25° e 60° e i due esiti del primo blocco. Controlli anche su mancata visibilità, soglie, secondo avvio e doppio impatto. A 368 cm e 60° la quota residua calcolata è ancora di 180 cm. Non si può estendere la correzione assiale a questa direzione senza conoscere il volume della mensola e il punto di arresto effettivo. Gli angoli di ingresso non sono gli angoli di Kael della tabella.

### Riproduzione

studio.blend contiene la Mantide C derivata con 26 ossa, l'armatura R02 di Kael a 17 ossa e due genitori di traslazione. Mantide_Kael.blend in W aggiunge la superficie del pilota. Per cambiare caso nella copia di studio usare la console Blender con i riferimenti sotto predisposti.

```python
import sys,bpy
sys.path.insert(0,bpy.path.abspath("//"))
sys.argv.append("/percorso/assoluto/W")
import build
build.activate(bpy.context.scene,build.A)
build.activate(bpy.context.scene,"B_Vicino")
build.activate(bpy.context.scene,"B_Lontano")
build.activate(bpy.context.scene,build.MISS)
build.activate(bpy.context.scene,build.B)
```

Da una copia di #218 con gli oggetti Git citati e [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore di W, directory temporanea assoluta esistente. Usare Linux, Blender 4.3.2 con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. Controllare le impronte prima di rigenerare, la serializzazione di Blender può variare.

```bash
sha256sum -c SHA256SUMS
git show 96d0979999cc6cc05f08b9b316420f11e2586f2b:ContentSource/ReviewLintelMantis/LintelMantis.glb > "$W/Mantis.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonLintelMantisRules.h > "$W/rules.h"
git show 28d3706785a8804af66744230894e4f8f6a8044f:ContentSource/KaelHit/Hit.blend > "$W/Hit.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/UpperBody/KaelArms.blend > "$W/KaelArms.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
