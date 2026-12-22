# Strisciante · Rincorsa dopo il morso a vuoto

[Distanza di gioco](proof/game.mp4) · [Appoggi dall’alto](proof/close.mp4) · [Misure](proof/checks.json) · [Manifest](manifest.json) · [Riserva #239](https://github.com/eidolon-game/eidolon-main/issues/239)

Guardare a 1× quando lo Strisciante riparte verso Kael. Poi seguire a ⅓× la zampa centrale tra F33 e F48. **A** porta in avanti il recupero di [#238](https://github.com/eidolon-game/eidolon-main/pull/238) sul nuovo percorso. La zampa scorre sul pavimento. **B** sposta il peso sulle altre tre zampe prima di alzarla. La linea rossa collega la zampa all’impronta. «Deriva ora» misura l’errore maggiore fra gli appoggi attivi, «Deriva massima» conserva il picco dall’inizio. Il diagramma a destra segue B.

![Quattro momenti dopo la schivata](proof/contact.jpg)

## Perché riparte prima della fine del recupero

Nella preview e99cb82 il [movimento del nemico](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonArenaEnemy.cpp#L35-L69) può riprendere già al primo aggiornamento dopo il morso. Il recupero di 1,25 s impedisce un nuovo attacco. Fuori portata il nemico può avanzare. Il [rig di prova](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L666-L679) intanto punta il giocatore e segue il [tempo del colpo](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Combat/EidolonCrawlerReview.h).

La ripresa ipotizza un piano libero, 60 aggiornamenti al secondo, Kael aggiornato per primo. Traslazione e rotazione esterne sono uguali in A e B. Ad ogni passo il modello avanza di 3 cm al massimo, limitati alla distanza orizzontale residua oltre 140 cm. La posizione è interpolata linearmente fra gli aggiornamenti e l’orientamento segue Kael. Nessuna simulazione di ostacoli, collisioni o danno. La prova riguarda una sola fuga verso +X. Una traiettoria diversa o un arresto anticipato invalidano la compensazione preparata.

| F a 60 Hz | Cosa osservare |
|---|---|
| 0–18 | Il preavviso inizia a 140 cm. Kael R02 parte da F84 di [#208](https://github.com/eidolon-game/eidolon-main/pull/208) e guarda già nella direzione della schivata. |
| 18–33 | Q a F18 con impulso esterno di 850 cm/s orizzontali e 100 verticali. Appoggio sinistro attorno a F30,25. A F33 il morso va a vuoto dopo 550 ms, con i centri distanti 248,88 cm. A e B coincidono fino al morso incluso. |
| 34–44 | Parte l’inseguimento a 180 cm/s. Il torace assorbe il rientro del capo. La prima terna si solleva a F36,5 e torna giù a F43,5. |
| 36 | Nuova Q nominalmente disponibile dopo 300 ms se lo stato e la stamina lo consentono. A 30 Hz la [prova del temporizzatore](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7964404758) sposta la soglia a F38. Nessun secondo comando applicato. |
| 44–70 | Le terne alternano il carico. La seconda si posa a F54. I successivi cambi avvengono a F62 e F70. |
| 70–86 | Il torace inizia a frenare. Una terna arriva a F78. Dopo 47 passi esterni di 3 cm e l’ultimo di 0,585 cm, l’attore si ferma a F81. Restano 450 ms prima della fine nominale del recupero. Tutte le zampe tornano a terra a F86. |
| 96–108 | Le pose A e B coincidono di nuovo. A F108 finisce il movimento. Nessun secondo attacco. |

## Misure in Blender

Il sorgente contiene due azioni locali sullo stesso Strisciante S2 a 22 ossa. Nomi, gerarchia, matrici di riposo, assi e scala invariati. Il movimento locale di root governa il torace. Nessuna estrazione del moto e nessuna chiave sull’oggetto. Il modello completo di studio usa anche Kael a 17 ossa e applica gli spostamenti esterni una sola volta. La scena con entrambi resta fuori da Git.

A riprende esattamente B_Crawler_Turn. B conserva l’orientamento di torace, capo e mandibole entro 1,2 × 10⁻⁷ sulle componenti delle matrici. Tra F33 e F96 corregge la traslazione del torace, risolve le zampe a due segmenti e orienta i piedi sulle impronte. Le chiavi sono a 240 Hz. Controllo a 480 Hz dopo riapertura e riassegnazione delle azioni su un nuovo import S2. Scarto massimo nullo sulle matrici di deformazione confrontate. La posa di Kael coincide con la sorgente traslata nel tempo e resta ferma dopo la fine del gesto.

| Controllo a 480 Hz | A | B |
|---|---:|---:|
| Deriva XY massima sull’intero gesto | 454,766 mm | 0,253 mm |
| Deriva massima F33–96 | 454,766 mm | 0,040 mm |
| Scarto dalle impronte ancora attive da F81 | 249,595 mm | 0,0035 mm |
| Minimo di zampe a terra | 3 | 3 |
| Margine minimo del torace F33–96 | 22,95 mm | 26,23 mm |
| Velocità massima del centro di una zampa | 8,31 m/s | 6,83 m/s |
| Minimo dei vertici rispetto al piano | −0,1785 mm | −0,1785 mm |
| Incroci rilevati tra zampe o con capo e mandibole | 0 | 0 |

- **Contatto** · Una zampa resta a terra finché il più basso fra 24 vertici della suola è sotto 0,5 mm. Si segue ogni vertice sul piano dall’inizio del singolo appoggio. La zampa foot_-1_1 di A scorre da F29 fino a F48,125. Il massimo di B è su foot_-1_0 a F29,125, prima della rincorsa. Un secondo controllo di B a 960 Hz riproduce entrambi i picchi di B.
- **Peso** · Il punto bianco è la proiezione di un riferimento solidale al torace, in posizione locale (0, 0,03, 0,38) m. Il margine misura la distanza dal bordo del poligono degli appoggi. È un indicatore geometrico, senza calcolo dinamico delle masse.
- **Superfici** · Test sui triangoli delle 15 coppie di zampe e di ogni zampa con capo e mandibole, esclusi gli innesti sul corpo. Proiettando tutti i vertici dei due personaggi lungo la mira, rimangono almeno 22,69 cm di separazione a F20 e 92,93 cm al morso. Per Kael, 97 punti per suola con soglia di 2 mm mostrano 0,452 mm di deriva a sinistra e 0,247 a destra. Resta il difetto orlo/stivale noto di R02.

## Sensibilità alla frequenza e all’ordine degli aggiornamenti

**Non approvare l’aggancio sulla sola base del filmato.** La tabella campiona B ai soli istanti di aggiornamento. Ripete il decremento dei tempi in virgola mobile a 32 bit, la posa richiesta e il movimento libero. La traiettoria continua di Kael resta invariata. La seconda colonna di deriva usa il bersaglio del tick precedente sia per il moto sia per la mira. A fine recupero la prova richiede la posa iniziale come nel codice. Il confronto isola il tempo di lettura della posizione, senza simulare il comportamento completo di CharacterMovement o l’ordine reale di Unreal.

| Hz | Tick del morso | Deriva con Kael aggiornato | Deriva con un tick di ritardo |
|---:|---:|---:|---:|
| 30 | 17 | 18,25 mm | 132,51 mm |
| 60 | 33 | < 0,001 mm | 67,00 mm |
| 120 | 67 | 9,64 mm | 33,60 mm |

A 60 Hz il campionamento ai soli tick salta il picco intermedio a F29,125. In caso di ritardo il massimo si presenta già nella rotazione a F19. Dopo il morso la deriva arriva ancora a 43,30 mm. I valori completi sono in `sensitivity_B`.

## Prima di esportare

- **Sviluppo** · Confermare moto esterno o root motion, ordine e tempo di lettura del bersaglio, velocità, portata, marcatori, transizioni, interruzioni per ostacolo o cambio bersaglio e soglie dei comandi. Verificare se gli appoggi possono seguire lo spostamento effettivo. Nessuna modifica a capsule, combat, collisioni o movimento di gioco.
- **Qualità** · Confrontare a 1× l’anticipo del morso e il passaggio alla corsa. A ⅓× verificare impronte, cambio di carico a F43,5 e arresto a F81–86. Rattoppo nella chat «Create animated zombie assets» non è accessibile. Nessun confronto con quel riferimento.
- **Brendon** · Dopo il collaudo corrente concordare formato, frequenza e compressione, poi verificare in UE 5.9.0 import, aggancio, camera di gioco, contatti, comando, morso mancato e ostacoli a 30 e 60 Hz. Export e test Unreal ancora da eseguire.

## Riproduzione

[Diritti del progetto](../../COPYRIGHT.md) e [licenze del pilota R02](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Pursuit.blend contiene il modello della creatura e due azioni locali. Pursuit_R02.blend resta locale con i due modelli, B e il moto esterno sugli oggetti. Per sostituire B con A occorre riportare anche la traslazione e la rotazione esterne. Per il confronto sincronizzato usare i video.

In una copia della directory, impostare WORK su una cartella assoluta vuota esterna al repository. Mettere [Kael.glb](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Occorrono gli oggetti Git elencati nel [manifest](manifest.json). Saltare motion.py per verificare il sorgente consegnato. Una nuova serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git -C ../.. archive da77948f4fa35bef9ebcc1fe20c9bd2035e03a39 Studio/Tools/scripts/creatures/first_descent_motion.py ContentSource/FirstDescentRig/SK_CrawlerStrike.glb ContentSource/FirstDescentMotion | tar -x -C "$WORK"
python -B "$WORK/Studio/Tools/scripts/creatures/first_descent_motion.py" --with-mesh > "$WORK/input.glb"
git show a33c080090d5eeea793807d50ba2bfbccf8884c8:ContentSource/CrawlerTurn/Turn.blend > "$WORK/Turn.blend"
git show a33c080090d5eeea793807d50ba2bfbccf8884c8:ContentSource/CrawlerTurn/motion.py > "$WORK/turn.py"
git show a33c080090d5eeea793807d50ba2bfbccf8884c8:ContentSource/CrawlerTurn/review.py > "$WORK/camera_turn.py"
git show 3a5be88daa39874aa0e137aac2926f11a76a337c:ContentSource/KaelContinuity/Kael.blend > "$WORK/Kael.blend"
git show 3a5be88daa39874aa0e137aac2926f11a76a337c:ContentSource/KaelContinuity/motion.py > "$WORK/runner.py"
git show 3a5be88daa39874aa0e137aac2926f11a76a337c:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -b -t 4 --factory-startup --python-exit-code 1 -P motion.py -- "$WORK"
blender -b -t 4 --factory-startup --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy 2.3.5, ModernGL 5.13 EGL, Pillow 13, FFmpeg/libx264 e Open Sans. Triangoli originali deformati dalle matrici Blender con illuminazione e materiali di studio. Camera di insieme a distanza nominale di 350 cm con scarto di 45 cm, asse ruotato di 30° e centro di ripresa che segue il 52% dello spostamento di Kael per tenere in campo entrambi i soggetti. Dettaglio fisso dall'alto. H.264 a 1600 × 960, 60 fps, 109 pose seguite dalle stesse ripetute tre volte. Gesto singolo senza loop.
