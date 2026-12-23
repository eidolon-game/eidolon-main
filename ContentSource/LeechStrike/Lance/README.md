# Sanguisuga della malta e Kael · limite della lancia

[Camera di studio](proof/game.mp4) · [Profilo e contatto](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Due cicli di #222](../README.md) · [Ticket #221](https://github.com/eidolon-game/eidolon-main/issues/221)

![Estensione, punta sul panno, distacco e recupero](proof/contact.jpg)

**Proposta visiva fuori motore.** Il codice colloca l’origine dell’attore a 45 cm dal pavimento. La punta del modello di studio si ferma a 155,64 cm di proiezione, a quota 117,97 cm. A F51 si può ricevere un colpo anche oltre tre metri più avanti. Il corpo resta quello di #222, con le otto prese a terra e il rig a 12 ossa. Il raccordo proposto aggiunge un segno allungato fra il filamento e la superficie colpita. Non occorre stirare il corpo fino alla fine della corsia.

### Cosa si vede

**A** ricostruisce l’ingombro di Lance. Il parallelepipedo è largo 60 cm e alto 3 cm nel preavviso, poi 12 cm durante Strike. La lunghezza è determinata dalla copertura e può arrivare a 480 cm. Si tratta di un indicatore senza collisione. Il suo attraversamento del giocatore è atteso. Colorazione e illuminazione sono di studio.

**B** conserva i margini della stessa fascia a quota 45 cm, con bordi traslucidi nei filmati. Fra F46 e F51 il raccordo si estende dalla punta del filamento. Al segnale arriva sul panno della gamba e si ritira, seguendo il filamento fino a F61,8. Al rientro spariscono sia la punta aggiunta sia la fascia. L’indicatore segnala tutta la corsia anche quando il contatto avviene a metà strada. Può sovrapporsi ai personaggi, come nel preavviso della Q. Il contatto fisico si misura sulla punta separata.

Il confronto mostra Passo da F16 a F134, a 60 fps, prima a 1× e poi a ⅓×. La prima vista segue il giocatore a 3,50 m, con offset laterale di 45 cm. Il profilo mostra entrambi i corpi, l’innesto e l’estremità della lancia. Stesse matrici dei due attori in A e B. Materiali semplificati con media del colore per primitiva, pavimentazione di prova e illuminazione di studio. Il confronto non riproduce la luce puntuale di Unreal.

### Riscontri sui due corpi

| Variante | Posizione all’avvio | Condizione a F51 | Distanza minima dalla superficie |
|---|---:|---|---:|
| Vicino | 235 cm | Kael fermo a −8° | 0,223 mm dal panno |
| Passo | 320 cm | Kael a 314,17 cm e 49,42 cm/s verso l’origine | 0,275 mm dal panno |
| Limite | 480 cm | Kael fermo a +9° | 0,250 mm dal panno |
| Q_Lato | 320 cm | schivata a F39, uscita laterale di 170 cm | oltre 930 mm fra il corpo e il bordo della fascia |
| Copertura | 320 cm | corsia ridotta da 480 a 240 cm | 0,250 mm dalla copertura, nessun rinculo di Kael |

Gli angoli ruotano Kael, l’asse della corsia rimane quello dell’aggancio. Nel caso centrale l’estensione misura 150,40 cm in diagonale. Nel mancato completo raggiunge la proiezione di 480 cm, senza inseguire la schivata. Il punto finale dei tre colpi è ricavato da un raggio di studio verso la gamba con offset laterale di 9,6 cm dentro la fascia. Non si aggiunge una regola di mira. Le destinazioni sono preparate sul campione del colpo. Anche il piano di copertura a 240 cm è una condizione di prova nota al generatore. Resta da risolvere come visualizzare un ostacolo imprevisto al tick di Strike.

### Verifiche ripetibili

- Il vertice 71438 del filamento alimenta il centro della base del raccordo. Scarto massimo 0,00061 mm, entro 0,01 mm per la precisione delle trasformazioni. A 600 Hz si osserva il solo innesto sulla parte denominata Filament point. Nessun altro gruppo della Sanguisuga attraversa il raccordo. Deriva delle otto prese pari a zero nei campioni. Resta l’incasso di 17 mm del fondo già rilevato in #222.
- Controlli fra triangoli deformati a 600 Hz durante l’estensione e il rientro e a 6.000 Hz fra F50,9 e F51,1. Per i tre colpi, nessun incrocio della punta col giocatore e minimo a F51 sul panno entro 0,5 mm. Controllo di quota fra 38 e 62 cm per distinguere il ginocchio da un contatto sul tronco o al piede. Da F53 le scatole delle superfici sono separate di almeno 56 mm, oltre la soglia di 30 mm per distinguere il rilascio da uno sfioramento. Il distacco del giocatore dal corpo principale viene controllato al segnale. Per la copertura si misura la distanza dal piano frontale.
- La fascia e il suo spessore devono rispettare la dimensione prevista entro 2e−6 m. In Q si richiedono 10 cm liberi oltre il bordo al colpo. Le sole sovrapposizioni delle guide vengono registrate separatamente ai fotogrammi interi selezionati. Le misure non escludono contatti fra i campioni.
- Confronto delle pose alla riapertura di tutte le varianti e con le rispettive azioni di origine, ai fotogrammi interi. Scarto massimo 1,2e−7, sotto il limite di 5e−6 per la precisione singola. Sulle 194 posizioni delle suole di R02 a 600 Hz, nei tratti sotto 2 mm, deriva inferiore a 0,001 mm al passo e 0,457 mm in Q. Si mantengono le soglie di #220 pari a 0,25 mm al passo, 0,53 in Q e 0,5 sotto il suolo. Restano le verifiche di #220 su abiti e polsini, compreso il difetto orlo/stivale di R02. Per gli scatti si controllano gli incrementi massimi a 600 Hz. Limite 10 mm per il polso, osservati 9,60 mm in Q. Il limite di 120 mm per la punta nel tratto rapido lascia circa il 7% sul picco di 112,29 mm nella corsia libera.
- I 36 casi di C++ isolato usano l’intestazione della preview. Oltre ai cinque casi della tabella si provano i bordi inclusivi ±30 e ±80 cm, uscita laterale, portata superata, visuale chiusa, giocatore indisponibile e rimozione della copertura. Posizione campionata al tick, copertura e visibilità sono dati di prova. Per attacco si ha una sola risoluzione. Strike, Recovery e Ready cadono ai tick 26, 32 e 68 a 30 Hz, 51, 62 e 134 a 60 Hz, 102, 124 e 268 a 120 Hz. Non è un collaudo UE.

### Dipendenze

Riferimenti in lettura alla [generazione dei punti a quota zero](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/scripts/create_pillar_hall_floor.py#L133), allo [spawn a +45 cm](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonPillarHallGameMode.cpp) e alla [risoluzione della lancia](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonMortarLeech.cpp). La differenza iniziale di quota fra i due attori è assunta pari a 51 cm, usando la semialtezza di 96 cm della capsula su terreno piano.

Sviluppo deve decidere la rappresentazione della fascia separata e la risposta al controllo finale della copertura, compreso il caso di ostacolo entro la lunghezza del filamento. Verificare anche la scelta facoltativa del modello #112 e l’offset del corpo a terra. Brendon, dopo #92 confrontare in UE 5.9.0 segnale, direzione, visibilità, 18 danni prima dei modificatori, immunità, recupero e nuovo avvio. Ripetere a 30 e 60 fps con bersaglio mobile e con copertura che si frappone. Nessun export di gioco o import UE.

### Riproduzione

studio.blend conserva la Sanguisuga, le due armature, il trasporto esterno, la lancia e lo schermo di prova. Il corpo completo del pilota si ricostruisce nella copia locale Lancia_Kael.blend. In Blender, con i riferimenti predisposti, scegliere il caso dalla console. Includere il percorso della cartella Lance al posto del riferimento relativo se si apre la copia locale.

```python
import sys,bpy
sys.path.insert(0,bpy.path.abspath("//"))
sys.argv.append("/percorso/assoluto/W")
import build
build.activate(bpy.context.scene,build.A)
build.activate(bpy.context.scene,"Vicino")
build.activate(bpy.context.scene,"Limite")
build.activate(bpy.context.scene,build.Q)
build.activate(bpy.context.scene,build.WALL)
build.activate(bpy.context.scene,build.B)
```

Da una copia del ramo di #222 con le revisioni sotto e i lettori originali in Studio/Tools/scripts/review_visual. W indica una directory di lavoro esterna assoluta. Collocare [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore di W. Linux con Blender 4.3.2, NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. Verificare le impronte prima della rigenerazione, che può cambiare la serializzazione di Blender.

```bash
sha256sum -c SHA256SUMS
git show b8f17657defaa3d8dd79486719dd4ef9c1c064a3:ContentSource/ReviewMortarLeech/MortarLeech.glb > "$W/Leech.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonMortarLeechRules.h > "$W/rules.h"
git show 74d8ba1b3f3d33ad310aec3f37e5dc6c2237e8a0:ContentSource/RamBeam/Player/studio.blend > "$W/Ram.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
