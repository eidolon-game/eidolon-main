# Ariete midollare · quando Kael occupa la corsia di ritorno

[Camera di combattimento](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Attacco e prima ripresa](../Player/README.md) · [#219](https://github.com/eidolon-game/eidolon-main/issues/219)

![Contatto con la groppa, appoggi, spazio alla spalla e ripartenza](proof/contact.jpg)

**Studio del piano 5 in Blender.** La prima prova di #220 arriva alla traversa e Player risolve anche l’arresto anticipato e la carica a vuoto. Qui si riparte dall’ultima parte del recupero libero. F145–165 prepara il passo, seguono rientro a 210 cm/s, blocco, attesa, separazione, ripartenza e arrivo alla base. Kael attraversa camminando a 87,2 cm/s con C_Appoggi di #226. Alla marcia indietro non è associato un secondo danno. Il modello non reagisce come se fosse stato colpito.

| Prova | Tratto già percorso al blocco | Angolo rispetto alla trasversale | Blocco | Ripresa | Minimo fra superfici | Arrivo |
|---|---:|---:|---:|---:|---:|---:|
| Diagonale | 260,75 cm | 0° | F239,5 | F303,5 | 0,354 mm | F485 |
| Sinistra | 165,9 cm | −5° | F212,4 | F298,4 | 0,342 mm | F507 |
| Destra | 390,6 cm | +6° | F276,6 | F340,6 | 0,363 mm | F485 |
| Libera | nessun arresto | 0° | — | — | ≥933 mm fra scatole | F421 |

I tre minimi sono misure vertice-superficie della parte in ottone dell’equipaggiamento contro la groppa. Si osservano fra 3,2 e 5,4 fotogrammi dopo l’arresto impostato in studio mentre Kael attraversa la corsia. Per Libera Kael è già oltre la traiettoria. La lunghezza nominale di carica rimane 900 cm e la posizione finale dista 4 cm dalla base nello studio continuo.

## Dove guardare

- **Appoggi.** A continua il ciclo libero di Player sul posto per tre o quattro passi doppi, poi ritrova la fase corrispondente alla traslazione. B conserva i piedi in presa. Nella Diagonale l’anteriore destro e il posteriore sinistro sono a circa 89 mm dal piano al blocco. Finiscono la discesa in sei fotogrammi. Il peso passa sui quattro zoccoli e il torace si assesta. Alla ripresa la coppia compie un passo più corto. Deriva massima da 409,482 a 0,089 mm. Gli altri due arresti avvengono già su quattro appoggi.
- **Rilascio.** Nel controllo negativo di Sinistra si libera lo spazio dopo 64 fotogrammi lasciando invariato il cammino. Si osservano 65 istanti di incrocio alla ripartenza, a partire da F283,8. Mantenere il blocco in questo esempio per 86 fotogrammi consente la separazione. Né 64 né 86 sono un tempo di attesa da programmare. Nel codice la prova di avanzamento si ripete a ogni tick finché la via si libera.
- **Spalle.** Nell’azione B si provano i due attacchi anteriori spostati di 92 mm ciascuno verso l’esterno, in spazio del tronco, con la soluzione dei due segmenti rifatta sulle stesse impronte. Le quindici ossa, la gerarchia e la geometria di #149 restano invariate. Sulla Diagonale il massimo di coppie di triangoli fra testa e spalla passa da 87 e 119, rispettivamente a sinistra e a destra, a zero. Il collaudo comprende la continuità con il torace. Questa regolazione modifica anche la posa pronta del rientro e richiede una decisione sul rig prima di collegarla a raschiate e carica. Le prove precedenti restano sulle spalle originali.
- **Continuità.** La testa mantiene la coda del recupero fino all’ingresso nell’oscillazione. Si riduce l’escursione della piega posteriore negli ultimi due passi per evitare uno scatto a ginocchio piegato. Il massimo passo angolare scende da 2,48° a 2,04° a 600 Hz, sulla testa da 1,55° a 0,10°. La posa all’arrivo resta invariata negli otto fotogrammi successivi.
- **Filmati.** La Diagonale è intera, le altre tre inquadrature isolano l’interruzione o la sua assenza. A/B a 30 fps, 1× e ⅓× da scena a 60 fps. Per leggere la coppia ho orientato l’asse della camera verso l’Ariete con gli scarti di #246, 235 cm dietro, 160 a destra, quota 156, inclinazione −10°, 90° orizzontali su 16:9. La rotazione della camera è di studio. Il secondo filmato segue contatto, spalle e zoccoli. Il numero sotto i modelli è il tempo della scena, quello in basso a sinistra indica la posizione nel montaggio.

## Controlli e limiti

1. A 600 Hz si controllano la radice ferma, i moti esterni e le posizioni dei vertici di base degli zoccoli. Ogni finestra richiede l’intera base sotto 0,25 mm. Limiti di 0,3 mm orizzontali e 0,1 mm sotto il piano come nelle verifiche interpolate di Player. Almeno due zoccoli in appoggio durante il passo e quattro da sei fotogrammi dopo il blocco. Sulle suole del giocatore si ripete il controllo di un ciclo a 600 Hz, con 194 vertici, 2 mm di fascia, 0,25 mm di deriva e 0,5 mm di affondo. Deriva peggiore 0,238 mm.
2. Lo scarto fra matrici nella copia con pelle e nel sorgente alleggerito deve essere <5e−6 a 60 Hz e a 600 Hz nei raccordi. Per il moto esterno e la stabilità all’arrivo si usano 2e−6 per gli arrotondamenti. Come in Player, centro del tronco sopra 75 cm al rientro. Limiti di regressione per campione di 2 mm sul centro, 2,2° sulle articolazioni, 0,2° sulla testa e 0,55° sulla variazione del passo angolare, sopra i massimi misurati e sotto gli scatti del riferimento. La seconda differenza sulle posizioni locali ammette 3,6 mm perché lo stop della traslazione da 210 cm/s vale 3,5 mm in un campione.
3. Per l’Ariete si controllano tutte le 91 coppie fra i 14 gruppi rigidi a 60 Hz e si aggiungono campioni a 120 Hz per 14 fotogrammi da ciascun blocco e ripresa. Per Kael si osservano otto coppie a 60 Hz su un ciclo di cammino. Restano gli incroci dell’orlo con gli stivali di R02 nei 60 fotogrammi del ciclo. Nessuna correzione al corpo.
4. Si verifica B sulla pelle di entrambi a 60 Hz, con controlli a 600 Hz da −1 a +11 fotogrammi dal blocco e da −1 a +25 dalla ripresa. Si aggiungono campioni a 6.000 Hz attorno al minimo individuato tramite --probe. Fascia di vicinanza inferiore a 0,65 mm, sotto il millimetro e con margine per il campionamento. Minimo entro sei fotogrammi, prima dell’appoggio completo della Diagonale. Richiesti oltre 250 mm fra volumi all’uscita e oltre 100 mm nel mancato. Un valore negativo tra scatole richiede il controllo dei triangoli, da solo non prova una compenetrazione. Non sono esclusi contatti fra i campioni.
5. Il controllo C++ riusa le dodici prove delle fasi di carica. Altri 33 casi esercitano il ramo di ritorno estratto dal Tick della preview con posizione a una dimensione, sweep e visibilità simulati. Frequenze 30, 60 e 120 Hz. Si registrano il primo tentativo bloccato, la durata, il primo spostamento riuscito, la prima ricerca di bersaglio e il riarmo con bersaglio valido a 400 cm o coperto per un tick. Nel blocco persistente nessun riarmo per gli otto secondi osservati. La soglia di casa è 6 cm. In Diagonale a 30 Hz si ritrovano 2,25 cm, a 60 Hz 5,75 cm. I numeri dei tick decorrono dall’ingresso in Ready.

**Per Sviluppo, Asset 3D e Brendon.** Verificare lo spazio delle spalle anche alla carica e al nuovo aggancio, e scegliere se conservare le traslazioni locali in compressione. In UE il Tick usa il volume dell’attore. La prova impone distanze e durata del blocco per osservare la posa, senza predire quel volume. Serve una traccia dello sweep, inclusa la prima ripartenza valida su entrambi i lati con giocatore in movimento, in particolare a −5°. Verificare assenza di danno in ritorno, input del giocatore e successiva carica a 30 e 60 fps. Nessun export o collaudo in partita.

## Riproduzione

studio.blend contiene l’Ariete e il rig a 17 ossa di Kael. La ricostruzione locale Rientro_R02.blend include anche la pelle del [pilota R02](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot). Per cambiare caso in console Blender, impostare i percorsi assoluti di Return e W.

```python
import sys,bpy
sys.path.insert(0,"/percorso/Return")
sys.argv.append("/percorso/W")
import build
build.activate(bpy.context.scene,"Sinistra","B")
```

Usare Linux con Blender 4.3.2, NumPy, SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta con Kael.glb nella directory superiore. Lavorare su copia di #220 con Player e gli oggetti Git citati. La serializzazione di Blender può variare.

```bash
set -eu
sha256sum -c SHA256SUMS
git show 72bbd265ca1846de17e7e11df2902ff4f304c766:ContentSource/KaelArc/WalkClock/studio.blend > "$W/Walk.blend"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonMarrowRam.cpp > "$W/Ram.cpp"
git show 72d8d25401bcd35828e8228cb55ff80a1d0710fd:ContentSource/ReviewMarrowRam/MarrowRam.glb > "$W/Ram.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonMarrowRamRules.h > "$W/rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --gait --rig --before --body --pair --early --cpp --assemble; do
    blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
```
