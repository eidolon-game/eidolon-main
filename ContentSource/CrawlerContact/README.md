# Strisciante · il morso visto sullo stivale di Kael

[Ravvicinata](proof/close.mp4) · [Dalla spalla](proof/game.mp4) · [Blender](Contact.blend) · [Riscontri numerici](proof/checks.json) · [Riserva #227](https://github.com/eidolon-game/eidolon-main/issues/227)

![A e B sullo stesso Kael R02 durante carico, morso e rientro](proof/contact.jpg)

**Guarda F96–98.** A F97 il dente di B sfiora il cuoio. Il distacco misurato è circa 0,02 mm. Il modello del giocatore copre la bocca nella vista da dietro. Per questo la ripresa dalla spalla conserva l'occlusione e include un dettaglio laterale sincronizzato. Il momento previsto per il morso è a 1,617 s, ripetuto al secondo 7,733 del filmato. Ogni video mostra un passaggio a velocità reale e uno a un terzo.

**Uso limitato a Kael R02 fermo in Idle, di fronte allo Strisciante a 140 cm fra i centri.** Il test mantiene lo stesso bersaglio, la stessa traiettoria dell'attore e la stessa luce in A e B. La posa del giocatore non reagisce al colpo. I tempi derivano da [EidolonCrawlerReview](../../Source/Eidolon/Combat/EidolonCrawlerReview.h). Nessun intervento su danno, inseguimento, capsule o collisioni.

- **A** riproduce l'affondo di [#210](https://github.com/eidolon-game/eidolon-main/pull/210). Il bordo osseo raggiunge la capsula teorica a F97. Rimangono 265,52 mm fra lo smalto e la superficie di Kael.
- **B** riutilizza lo stesso scheletro e le rotazioni locali delle mandibole. Per raggiungere il cuoio abbassa la testa di altri 15° a F97 e porta il torace avanti di 66,22 cm rispetto al riposo. Conserva la rotazione del corpo attorno al torace e risolve le sei catene su impronte indipendenti. Nessun osso aggiunto, scala, nomi e assi invariati.

## Sequenza e risposta al carico

| Frame a 60 Hz | Movimento in B |
|---|---|
| 0–64 | Avvicinamento di [S2](https://github.com/eidolon-game/eidolon-main/pull/104). Partenza di 24 cm, due cicli da 48 cm a 180 cm/s e arresto in 24 cm. L'attore si ferma dopo 1,44 m. |
| 64–73 | Il torace arretra di 5,6 cm e si abbassa da 38 a 30,8 cm. Inizia il preavviso. |
| 73–97 | Ogni terna compie tre passi da 17,8 cm con alzata di 6,1 cm. Una terna sostiene il corpo mentre l'altra avanza. Gli anelli indicano l'origine degli appoggi, con un colore per terna. |
| 92,5 | Primo campione con un vertice della mandibola dentro la capsula teorica. Mancano 75 ms al morso. A F93 il dente dista ancora 228,63 mm dallo stivale. |
| 96–98 | Il distacco fra smalto e stivale passa da 10,55 mm a 0,019 mm e risale a 4,14 mm. Il minimo cade a F97, 550 ms dopo F64. Il torace è a 30,8 cm. |
| 98–172 | Rinculo e ripresa dei passi inversi da F106. Le sei zampe rientrano sulle impronte originali a F142. A F172 il torace si assesta sulla posa iniziale dopo 1,25 s di recupero. |

## Che cosa misura il contatto

Il segno accanto a **mandibola / capsula** è la distanza radiale minima dei vertici delle mandibole dalla superficie di una capsula matematica di raggio 42 cm e semialtezza 96 cm su piano libero. Un valore negativo indica ingresso nel volume. A F97 vale −0,094 mm in A e −54,678 mm in B. Questo ingresso visivo precede il contatto apparente con il cuoio. Non attesta un evento di danno.

La voce **dente / stivale** copre F92–102 a 480 Hz. Il test misura la minima distanza dei 1.056 vertici dello smalto dai 26.208 triangoli selezionati degli strati inferiori di R02 dopo deformazione. A F97 il vertice 14393 raggiunge quota 6,48 cm vicino al materiale Cuoio. A 140 cm i triangoli dei due modelli non si intersecano nei campioni controllati. Spostando la creatura di altri 0,1 mm a F97, il primo strato intersecato è Cuoio. La verifica esclude gli strati superiori e l'intervallo continuo tra campioni. Fuori dalla finestra ravvicinata il controllo a 240 Hz usa il piano a 25 cm davanti a Kael, oltre l'estensione massima misurata di 21,62 cm per gli strati selezionati.

| Distanza imposta a F97 | Esito della variante B |
|---|---|
| 130 cm | Compenetrazione. 655 coppie di triangoli si intersecano. |
| 140 cm | Nessuna intersezione rilevata. Smalto a circa 0,02 mm. |
| 150 cm | Morso corto di 93,03 mm sullo smalto. |

**Visibilità.** A F97 il raggio dalla camera posteriore al vertice dello smalto incontra prima la pelle dello stivale, 284,72 mm davanti al punto cercato. Di lato il primo triangolo è della creatura, 4,48 mm davanti al vertice. Si può osservare la chiusura del vuoto di profilo. La distanza submillimetrica proviene dai dati 3D. Il controllo non sposta la camera in gioco.

**Limite di campionamento.** Riducendo la sequenza a 30 Hz sui frame pari, il minimo osservato è 4,14 mm a F98. Sui frame dispari resta 0,019 mm a F97. È un confronto fra due fasi di campionamento della sequenza Blender. Il primo campione negativo della capsula, la posa di impatto e il segnale di combat sono tre eventi distinti. Sviluppo deve confermare il riferimento visivo, i limiti dell'affondo, la reazione a movimento e ostacoli, la perdita di portata e l'interruzione su sconfitta. Lasciare la traslazione all'attore. Il movimento locale del torace rimane su root. Nessuna estrazione aggiuntiva.

## Verifiche Blender

Riapertura di Contact.blend e riassegnazione di A e B dopo import pulito della copia S2. Le 22 matrici di riposo coincidono. Errore matriciale massimo a 240 Hz di 0,00000364 arrotondato per eccesso. Scarto fra i due cicli inferiore a 0,0000004 e alla chiusura del recupero inferiore a 0,0000001. I 194 punti delle suole di Kael si muovono al massimo di 0,00021 mm nel piano a 60 Hz. La scena locale con entrambi i modelli è stata riaperta e confrontata con le matrici delle pose e la distanza sul cuoio a F97.

Nella prima prova due passi più lunghi per terna hanno causato incroci fra le zampe e uno scarto di 89,8 mm oltre il poligono di sostegno. Dopo la correzione nessuna delle 15 coppie di zampe presenta intersezioni BVH sulle superfici selezionate a 120 Hz. Almeno tre appoggi, 24 vertici per zampa, quota sotto 0,5 mm e deriva XY massima 0,12446 mm a 240 Hz. Quota minima −0,055 mm arrotondata. Il punto toracico di riferimento proiettato sul piano conserva 19,79 mm di margine minimo nel poligono dei centri di appoggio a F77,25. È una misura cinematica. La distribuzione fisica della massa resta sconosciuta.

## Riproduzione

Sorgenti interne Eidolon. [Diritti del progetto](../../COPYRIGHT.md) e [licenze del pilota pubblico](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Contact.blend conserva il modello della creatura e le azioni locali. La copia di lavoro Contact_R02.blend include entrambi i corpi e la traslazione esterna di studio applicata al solo oggetto CrawlerRig lungo −Y. Non sommarla al movimento dell'attore. Per rivedere B in movimento nella scena locale partire da F0. Per il confronto A/B usare i video.

In una copia di lavoro di questa directory, impostare WORK a una cartella assoluta vuota esterna alla copia, con [Kael.glb](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella directory superiore. Occorrono gli oggetti Git indicati nel [manifest](manifest.json). Saltare motion.py per verificare il sorgente ricevuto. Una nuova serializzazione di Blender può avere un'impronta diversa a parità di pose.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git -C ../.. archive da77948f4fa35bef9ebcc1fe20c9bd2035e03a39 Studio/Tools/scripts/creatures/first_descent_motion.py ContentSource/FirstDescentRig/SK_CrawlerStrike.glb ContentSource/FirstDescentMotion | tar -x -C "$WORK"
python -B "$WORK/Studio/Tools/scripts/creatures/first_descent_motion.py" --with-mesh > "$WORK/input.glb"
git show 5959c8176d0c864ab95a1fdd9f2c2baf9fb4808f:ContentSource/CrawlerContinuity/Crawler.blend > "$WORK/Crawler.blend"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$WORK"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy 2.3.5, ModernGL 5.13 EGL, Pillow 13, FFmpeg/libx264 e Open Sans. Matrici Blender applicate ai triangoli originali in una scena di studio con illuminazione e materiali semplificati. Video 1600 × 960 a 60 fps, 173 pose a 1× seguite da tre ripetizioni di ciascuna posa a ⅓×. Camera longitudinale a 350 cm dietro Kael, scarto 45 cm, quota 156 cm e campo verticale 58,72° con ritaglio laterale. La vista vicina segue l'avvicinamento e si ferma prima del preavviso, campo verticale 41,81°.

**Qualità** · Confrontare velocità delle zampe, contatto e visibilità da dietro. Filmato di Rattoppo non accessibile per un confronto diretto. **Brendon** · Dopo il collaudo corrente, concordare formato e compressione prima dell'export. Verificare poi separatamente import, orientamento, root, aggancio, camera, tempo del danno e appoggi su bersaglio in movimento a 30 e 60 Hz in UE 5.9.0. Export di gioco, import e partita in attesa.
