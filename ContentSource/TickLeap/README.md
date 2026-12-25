# Zecca d'ossario · balzo a vuoto

[Vista ravvicinata](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Blender](Tick.blend) · [Misure](proof/checks.json) · [Riserva #215](https://github.com/eidolon-game/eidolon-main/issues/215)

![Spinta, raccolta e assorbimento sulle otto zampe](proof/contact.jpg)

**Caso coperto** · Piano 2, avversario schivato, corridoio libero e terreno piano. La Zecca percorre 313,6 cm nella direzione iniziale. Il moto orizzontale è esterno all'azione. Lo scudo, la testa, le mandibole e gli arti descrivono il volo sulla stessa armatura di [#145](https://github.com/eidolon-game/eidolon-main/pull/145). Il file di prova è quello dello studio 17. La differenza fra controllo rigenerato e S06 storico resta documentata in [#144](https://github.com/eidolon-game/eidolon-main/issues/144).

**A** è un controllo costruito per isolare il raccordo. Dopo il preavviso trattiene la posa finale di Tick17_Windup_065 per il tragitto completo, poi riporta il modello alla posa d'ingresso. Il trascinamento degli otto arti di A deriva da questa ipotesi. La prova non misura un difetto in Unreal. **B** conserva le pose di #145 fino a f35. La spinta comincia negli ultimi quattro fotogrammi del preavviso, la traslazione parte a f39. I cerchi rimangono sulla prima impronta rilevata a fotogramma intero. Turchese sulle due coppie davanti e ambra sulle due dietro.

## Dove guardare

| F da zero a 60 Hz | Cosa succede nella prova B |
|---|---|
| 0–35 | Lo scudo arretra di 7,53 cm e scende a 15,62 cm a f33. Le mandibole si aprono. |
| 35–39 | Si sollevano le prime tre coppie. La quarta spinge sulla stessa impronta fino a f39. |
| 39–58,2 | Balzo orizzontale a 980 cm/s per 320 ms. L'arco verticale visivo aggiunge 12,544 cm allo scudo. A f49 il suo centro è a 36,92 cm dal piano. |
| 58,2–62 | Le anteriori ricevono il carico. Le altre coppie raggiungono il suolo in successione. La prima posa intera con otto appoggi è f62. |
| 63 | Il corpo assorbe la caduta. Lo scudo scende a 14,1 cm e sopravanza il punto di arresto di 7,2 cm. |
| 74–139,2 | La testa risale prima del dorso. Una seconda flessione più piccola accompagna il rientro. Recupero nominale a vuoto di 1,35 s. La timeline contiene una coda ferma fino a f144. |

Le otto catene a due segmenti seguono le lunghezze e gli assi del [rig esistente](../../Studio/Tools/recovery/secondary/tick/build.py). IK calcolata in fase di generazione e salvata in curve di rotazione. Nessun osso nuovo. Solo Shield ha traslazione locale. Un breve compenso visivo ne raccorda la velocità all'inizio e alla fine del movimento dell'attore. L'arco rappresenta la raccolta del corpo, senza spostare la collisione. La quota e la proiezione di Shield sono indicatori cinematici, le masse dei segmenti non sono note.

## Misure sul modello

Riapertura del .blend, import GLB indipendente, controllo delle 29 matrici di riposo e riassegnazione della sola azione B_Tick_LeapMiss. A 600 Hz su 1.441 pose per variante, scarto matriciale massimo 0 dopo il reimport. Root invariata. Differenza massima rispetto al preavviso fino a f35 inferiore a 0,0000004, rientro sulla prima posa entro 0,0000003. Il verificatore misura la geometria deformata e applica il tragitto esterno prima di calcolare gli appoggi.

- Entro 0,5 mm dal piano, deriva XY massima 0,1504 mm nelle sedici finestre. Quota minima −0,077 mm a f58,3. Massima luce sotto la mesh 180,21 mm.
- Margine minimo della proiezione di Shield nel poligono di appoggio 188,69 mm nei campioni stabili prima di f35 e dopo f62. Esclusi stacco e arrivo.
- A 60 Hz nessun incrocio BVH sui gruppi selezionati delle otto zampe e delle due mandibole. Il controllo esclude l'interno del corpo e gli attacchi misti tra gruppi. Nei triangoli con pesi multipli il rapporto tra area deformata e di riposo varia fra 0,509 e 1,439. Ricontrollare le pieghe a f63.

## Quando interrompere la clip

Il test C++ in [verify.py](verify.py) include direttamente le [regole della preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonOssuaryTickRules.h). Imposta Begin a tempo zero, poi esegue un passo float costante seguendo l'[ordine di avanzamento](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonOssuaryTick.cpp#L57-L76). Simula anche due interruzioni chiamando Land a metà tragitto. Nessuna scena o collisione UE nel test.

| Frequenza del test | Stacco a vuoto | Arrivo a vuoto | Nuovo stato Ready a vuoto |
|---|---:|---:|---:|
| 30 Hz | tick 20 | 1,000 s | 2,367 s |
| 60 Hz | tick 39 | 0,983 s | 2,333 s |
| 120 Hz | tick 78 | 0,975 s | 2,325 s |

**Blocco per la variante a segno o interrotta.** A 156,8 cm, dopo 160 ms di volo ideale, il punto più basso della mesh è ancora a 17,91 cm. Se la traiettoria si arresta qui occorre uscire dal volo senza usare la coda della corsa libera. Nel test a 60 Hz la regola passa al recupero al tick 49. Torna disponibile al tick 88 su giocatore e al 130 su parete. Sono rispettivamente 650 e 1.350 ms di recupero. Usare l'evento reale per l'interruzione. L'azione non comanda il danno. Il video mostra i tempi nominali continui.

**Prima dell'export** · Sviluppo, confermare percorso orizzontale esterno, orientamento, dimensioni e rapporto con il cambio di scala del marker, uscita su Land, appoggi e recupero. A Qualità confronto dei due video a 1× e 1/3×, con attenzione alla lettura del preavviso da lontano e alle pieghe dello scudo. A Brendon, a collaudo corrente concluso, formato, scala e aggancio, poi verifica di import, passaggio dalla nicchia, camera e tempi in UE 5.9.0. Export di gioco, import e partita **NON ESEGUITI**. Il filmato di Rattoppo non è accessibile per confronto.

## Riproduzione

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, g++ 14.2 C++17, Python 3.12, NumPy 2.3.5, ModernGL EGL, Pillow 13, Open Sans e FFmpeg/libx264. Da una copia di prova di questa directory, con gli oggetti Git dei tre riferimenti disponibili e WORK impostato a una cartella esterna vuota. Controllare le impronte prima di rigenerare. Blender può produrre file diversi con le stesse pose.

~~~sh
sha256sum -c SHA256SUMS
git show 327d9a5a400ebf68b244e2d5b73ca2a13af395a4:ContentSource/ReviewOssuaryTick/OssuaryTick.glb > "$WORK/Tick.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonOssuaryTickRules.h > "$WORK/rules.h"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -t 4 -b --python-exit-code 1 -P motion.py -- "$WORK"
blender -t 4 -b --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Lo studio usa le matrici valutate da Blender con triangoli, pesi e texture di base originali. Materiale e illuminazione semplificati. Vista posteriore rispetto al giocatore, 350 cm dietro il punto di riferimento, offset 45 cm, quota 156 cm, angolo verticale equivalente a 90° orizzontali su 16:9 e ritaglio laterale. Distanza longitudinale dalla Zecca da 7,50 m a 4,364 m. Nella seconda vista la camera segue la creatura a tre quarti. Nessun attore di Kael, ostacolo o mappa nella prova.
