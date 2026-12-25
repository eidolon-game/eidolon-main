# Strisciante · il preavviso visto da dietro Kael

[Dalla spalla](proof/game.mp4) · [Ravvicinata](proof/close.mp4) · [Blender](Warning.blend) · [Visibilità](proof/visibility.json) · [Contatti](proof/checks.json) · [Riserva #233](https://github.com/eidolon-game/eidolon-main/issues/233)

**Guardare prima a 1×, senza riquadro laterale.** Nella metà B il muso compare a destra di Kael prima del morso. A F85 mancano 200 ms al contatto. Il fotogramma è a 1,417 s, ripetuto a 7,133 s nel passaggio a ⅓×. A F90 la gola di B è coperta. A F97 passare alla vista di profilo per controllare lo stivale. Il corpo del giocatore nasconde il punto di contatto dalla spalla in entrambe le varianti.

![Quattro ritagli della stessa vista di gioco. La fila superiore mostra A e la seconda B.](proof/contact.jpg)

## Movimento e sostegno

**A** riprende l'azione B_Crawler_Boot di [#228](https://github.com/eidolon-game/eidolon-main/pull/228). **B** aggiunge B_Crawler_Warning sul medesimo scheletro. Nessun cambiamento a mesh, materiali, nomi, gerarchia, assi o scala. Kael R02 è in Idle, di fronte alla creatura. Il giocatore non reagisce al morso. La scena di studio è piana e senza ostacoli.

| Frame a 60 Hz | Evento e verifica |
|---|---|
| 0–64 | Avvicinamento di 1,44 m, inclusi due cicli da 48 cm a 180 cm/s fra F16 e F48 e frenata negli ultimi 24 cm. In B il capo oscilla fino a 5,5° per liberare la zampa anteriore. La piega della zampa cambia fino a 4° attorno alla linea fra anca e caviglia, con compensazione sul piede. |
| 64–73 | A 140 cm fra i centri il torace arretra di 5,6 cm e si abbassa da 38 a 30,8 cm. La rotazione di B inizia dopo F66. |
| 73–85 | Ogni terna avanza a turno. In B il torace ruota di ulteriori 19° a F80–85. Le sei catene ritrovano le stesse impronte. La direzione di piega delle zampe anteriori cambia fino a 12,5° e il capo si inclina di altri 21° a F84,5. |
| 85–97 | La rotazione aggiuntiva si annulla a F92. A F93 i due movimenti coincidono. Il dente sfiora lo stivale a F97, 550 ms dopo F64. |
| 98–172 | Rinculo e passi inversi da F106. Fra F115 e F127 il capo accompagna il rientro della zampa anteriore. A F142 le sei zampe ritrovano le impronte iniziali. A F172 il torace si assesta sulla posa di F64. |

## Quanto si vede

Il contatore mostra i pixel della superficie Exposed throat visibili con Kael e, dopo la barra, gli stessi pixel visibili rimuovendo il giocatore. Il grafico in entrambe le riprese traccia il primo valore da dietro Kael, in oro per A e in verde per B. Il raster di misura è 960 × 540 con campo orizzontale di 90°, stessa proiezione verticale del video dalla spalla. La maschera usa i triangoli deformati dei due GLB e il test di profondità, un campione per pixel, senza suolo, pareti o dissolvenze. Il ritaglio video e l'illuminazione sono separati dalla misura.

Le altre posizioni della spalla derivano da [EidolonCrawlerReview](../../Source/Eidolon/Combat/EidolonCrawlerReview.h). Solo la riga a 45 cm corrisponde ai video. Nessuna modifica a camera o ClearView. Le somme contano i pixel visibili su 33 fotogrammi, da F64 a F96. La zona del morso comprende capo, mandibole, smalto e tutta la superficie della gola, inclusa la parte legata al torace.

| Spalla | Gola a F85 A → B | Somma gola A → B | Somma zona del morso A → B |
|---|---:|---:|---:|
| Centrata | 61 → 5 | 1 629 → 619 | 4 771 → 8 742 |
| **45 cm** | **17 → 73** | **268 → 1 279** | **10 272 → 15 942** |
| 60 cm | 2 → 84 | 141 → 1 719 | 12 883 → 19 252 |
| 100 cm | 59 → 100 | 2 174 → 2 679 | 21 396 → 28 316 |

A 45 cm B mostra più gola in 20 fotogrammi consecutivi, F69–88, e meno in quattro, F89–92. A F85 la zona del morso occupa 647 pixel in B contro 291 in A. A F97 il raggio verso il dente incontra prima il materiale Pelle ingrassata di Kael. La camera centrata penalizza la gola di B in 25 fotogrammi. Queste misure geometriche lasciano aperto il giudizio di Qualità sulla percezione e sul tempo di reazione.

## Riapertura e contatti

Riapertura del sorgente e riassegnazione delle azioni al GLB S2 reimportato in Blender. Le 22 matrici di riposo coincidono. Sui 689 istanti a 240 Hz lo scarto massimo delle matrici di B dopo riassegnazione è inferiore a 0,00000364. Scarto fra i due cicli inferiore a 0,00000044 e alla chiusura del recupero inferiore a 0,0000001. La scena locale a due corpi riaperta è stata confrontata sulle 173 pose a 60 Hz con scarto massimo inferiore a 0,00000375.

- **Incroci** · Nei triangoli assegnati a capo e mandibole contro le sei zampe si passa da 171 istanti con intersezioni in A a zero in B, inclusi i 74 nel tratto F66–93. Nessun incrocio rilevato nelle 15 coppie di zampe in B. Il test esclude gli innesti interni fra torace e capo e gli intervalli fra campioni.
- **Appoggi** · Gli anelli indicano le impronte iniziali delle due terne. Per ciascuna zampa si controllano 24 vertici finché il più basso rimane sotto 0,5 mm. Almeno tre appoggi, deriva XY massima 0,12448 mm in B, quota minima −0,055 mm arrotondata. La variazione massima rispetto ad A è 0,00037 mm sulle estremità e 0,000027 mm sul riferimento toracico. La proiezione del riferimento resta dentro il poligono dei centri di appoggio con margine minimo di 19,79 mm a F77,25. La distribuzione fisica della massa resta sconosciuta.
- **Morso** · A 140 cm nessuna intersezione rilevata con gli strati inferiori di R02 a 480 Hz da F92 a F102. Si misura la distanza di 1 056 vertici dello smalto dai 26 208 triangoli selezionati. Minimo di 0,019 mm dal Cuoio a F97. Fuori da questo intervallo si controlla a 240 Hz un piano a 25 cm da Kael, oltre la massima estensione misurata di 21,62 cm.
- **Limiti** · A F97, spostando i centri a 130 cm, si intersecano 655 coppie di triangoli. A 150 cm mancano 93,03 mm. A 30 Hz sui frame pari si perde il minimo e il distacco scende solo a 4,14 mm. La mandibola entra nella capsula teorica di raggio 42 cm e semialtezza 96 cm già a F92,5, 75 ms prima del morso. Il valore negativo a video indica ingresso nel volume. L'evento di danno rimane da collaudare.

**Proposta per Sviluppo** · Spostamento esterno da F0 a F64, moto toracico locale su root senza estrazione aggiuntiva. Confermare velocità, marker degli appoggi, inizio del preavviso, contatto a +0,55 s, recupero di 1,25 s, comportamento su perdita di portata, ostacolo e interruzione. Verificare inseguimento e comando di schivata rispetto alla simulazione dei tick. Nessuna modifica a capsule, collisioni o combat.

## Riproduzione

Sorgenti interne Eidolon. [Diritti del progetto](../../COPYRIGHT.md) e [licenze del pilota pubblico](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Warning.blend conserva il modello della creatura e le azioni locali. La copia di lavoro Warning_R02.blend include entrambi i corpi e la traslazione esterna di studio applicata al solo oggetto CrawlerRig lungo −Y. Non sommarla al movimento dell'attore. Per rivedere B in movimento nella scena locale partire da F0. Per il confronto A/B usare i video.

In una copia di lavoro di questa directory, impostare WORK a una cartella assoluta vuota esterna alla copia, con [Kael.glb](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella directory superiore. Occorrono gli oggetti Git indicati nel [manifest](manifest.json). Saltare motion.py per verificare il sorgente ricevuto. Una nuova serializzazione di Blender può avere un'impronta diversa a parità di pose.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git -C ../.. archive da77948f4fa35bef9ebcc1fe20c9bd2035e03a39 Studio/Tools/scripts/creatures/first_descent_motion.py ContentSource/FirstDescentRig/SK_CrawlerStrike.glb ContentSource/FirstDescentMotion | tar -x -C "$WORK"
python -B "$WORK/Studio/Tools/scripts/creatures/first_descent_motion.py" --with-mesh > "$WORK/input.glb"
git show a5cd0e1ea77c77cc64eb5e0bb827cc887fc6ba85:ContentSource/CrawlerContact/Contact.blend > "$WORK/Contact.blend"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$WORK"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$WORK"
python -B visibility.py "$WORK"
python -B review.py "$WORK"
~~~

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy 2.3.5, ModernGL 5.13 EGL, Pillow 13, FFmpeg/libx264 e Open Sans. Matrici Blender applicate ai triangoli originali in una scena di studio con illuminazione e materiali semplificati. Video 1600 × 960 a 60 fps, 173 pose a 1× seguite da tre ripetizioni di ciascuna posa a ⅓×. Camera longitudinale a 350 cm dietro Kael, scarto 45 cm, quota 156 cm e campo verticale 58,72° con ritaglio laterale. La vista vicina segue l'avvicinamento e si ferma prima del preavviso, campo verticale 41,81°.

**Qualità** · Confrontare velocità delle zampe, contatto e visibilità da dietro. Filmato di Rattoppo non accessibile per un confronto diretto. **Brendon** · Dopo il collaudo corrente, concordare formato e compressione prima dell'export. Verificare poi separatamente import, orientamento, root, aggancio, camera, tempo del danno e appoggi su bersaglio in movimento a 30 e 60 Hz in UE 5.9.0. Export di gioco, import e partita in attesa.
