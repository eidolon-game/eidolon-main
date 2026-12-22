# Strisciante · dalla marcia al morso

[Confronto ravvicinato](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Blender](Crawler.blend) · [Misure](proof/checks.json) · [Riserva #209](https://github.com/eidolon-game/eidolon-main/issues/209)

![Tre fasi del morso sullo stesso rig](proof/contact.jpg)

**Bozza per un bersaglio fermo a 140 cm.** Le due viste mostrano il master originale a 22 ossa, la stessa luce di studio e lo stesso tempo, prima a velocità reale e poi a un terzo. Gli anelli marcano le impronte delle due terne. Il profilo chiaro nella vista ravvicinata è una sezione della sagoma di riferimento a X = −7 cm. È una prova geometrica su piano libero. Non certifica un colpo in gioco.

A e B condividono la partenza, due cicli e la frenata di [S2 #104](https://github.com/eidolon-game/eidolon-main/pull/104), con avanzamento esterno secondo la [ricetta di studio](https://github.com/eidolon-game/eidolon-main/blob/da77948f4fa35bef9ebcc1fe20c9bd2035e03a39/ContentSource/FirstDescentMotion/README.md). La sequenza ricostruisce un raccordo tra sorgenti. Il [personaggio in preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L665-L681) seleziona il tempo della clip di attacco. La prova non attesta che riproduca S2.

| F a 60 fps | A · Animation del master | B · B_Crawler_Load |
|---|---|---|
| 0–64 | Partenza 24 cm, due cicli da 48 cm a 180 cm/s, arresto in altri 24 cm | Stessa marcia. Scarto massimo delle matrici ai fotogrammi interi 0,00000024. |
| 64–77 | Si alza la testa. Il torace rimane a 38 cm. | Il torace arretra 5,6 cm e si abbassa. La mandibola mantiene i tempi del master. |
| 77–97 | Le sei zampe restano ferme. | Ogni terna compie due passi da 17,8 cm. Il carico passa sul triangolo opposto prima del successivo stacco. |
| 97 · +0,55 s | Bordo della mandibola ancora a 43,25 cm dalla sagoma. | Il torace avanza di 41,84 cm rispetto al riposo. Il bordo osseo incontra la sagoma. Lo smalto resta a 20,72 mm. |
| 97–172 | Recupero di 1,25 s. | Arretramento, passi inversi da f106 e assestamento sulla posa iniziale. |

## Riscontri e difetto aperto

Il test usa l'intervallo e la distanza nominale di [EidolonCrawlerReview](../../Source/Eidolon/Combat/EidolonCrawlerReview.h), raggio di 42 cm e semialtezza di 96 cm di [Kael](../../Source/Eidolon/EidolonCharacter.cpp). Centri allineati, terreno comune e scala sorgente. Nessun componente UE è stato modificato. La sagoma è matematica. A f97, sulla superficie deformata, il punto più vicino alla sfera inferiore è nel materiale Pale weathered bone. Scarto −0,094 mm. Sul vertice più vicino della mandibola a f96,75 lo spazio è 2,456 mm e a f97,25 risale a 0,860 mm. Il contatto geometrico è molto breve. Campionamento, compressione, tempi dei tick e percezione a 30/60 fps restano da verificare.

| Distanza tra centri | Distanza firmata del vertice della mandibola più vicino a f97 |
|---:|---:|
| 130 cm | −91,113 mm, penetrazione |
| 140 cm | −0,094 mm |
| 150 cm | +94,272 mm, spazio visibile |
| 190 cm | +483,803 mm, variante di prova fuori campo di validità |

**Blocco per uso generale.** Una traiettoria fissa può compenetrare un bersaglio che si avvicina. Se arretra, il morso può andare a vuoto. Il test geometrico non predice l'esito di combat. Prima dell'export servono decisioni di Sviluppo sulla distanza effettiva, la rotazione in inseguimento, il limite dell'affondo visivo e le interruzioni. Verificare anche la differenza tra rampa S2 e arresto improvviso documentata in [#101](https://github.com/eidolon-game/eidolon-main/issues/101#issuecomment-7954299522). Senza accordo non estrarre il movimento locale di root né sommarlo alla collisione. La traslazione torna a zero. Il codice resta responsabile di portata, linea libera, danno e recupero.

**Controlli Blender 4.3.2** · Riapertura del .blend, verifica delle matrici di riposo e riassegnazione su import pulito. Scarto massimo matriciale a 120 Hz 0,00000364. Test di contatto a 240 Hz su 24 vertici bassi per zampa, soglia 0,5 mm. Almeno tre zampe in appoggio. Deriva massima XY 0,125 mm, quota minima −0,123 mm. La proiezione del punto toracico di riferimento (0, 3, 38 cm) conserva 27,05 mm di margine minimo nel poligono formato dai centri di appoggio. È un indicatore cinematico. La massa dei segmenti non è nota. Fra le 15 coppie di zampe su 345 pose, nessuna intersezione BVH sulle superfici selezionate. Restano fuori tessuti interni, pareti e bersaglio reale.

Allineamento fra le pose di confine di Start, Walk e Stop senza scarto rilevato. Fra Stop e l'attacco originale la mandibola presenta uno scarto massimo di 0,297 mm sulla mesh. Resta registrato in `seams`. Nessuna modifica alle cinque azioni S2, alle rotazioni locali di testa e mandibole, ai materiali di #161 o ai master.

## Come ripetere

Dalla cartella della consegna, con WORK impostato su una cartella di studio vuota esterna al checkout e gli oggetti Git di #104 e #208 disponibili. Controllare le impronte prima di rigenerare. L'input completo è la copia di revisione già pubblicata come ricetta in #104. Non è un export della variante B.

~~~sh
sha256sum -c SHA256SUMS
git -C ../.. archive da77948f4fa35bef9ebcc1fe20c9bd2035e03a39 Studio/Tools/scripts/creatures/first_descent_motion.py ContentSource/FirstDescentRig/SK_CrawlerStrike.glb ContentSource/FirstDescentMotion | tar -x -C "$WORK"
python -B "$WORK/Studio/Tools/scripts/creatures/first_descent_motion.py" --with-mesh > "$WORK/input.glb"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$WORK/input.glb"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$WORK/input.glb"
python -B review.py "$WORK"
~~~

Blender con NumPy e SciPy, Python 3.12.14, NumPy 2.3.5, ModernGL 5.13 EGL, Pillow 13, FFmpeg e Open Sans. I video applicano le matrici valutate da Blender a triangoli e colori originali, luce e materiali semplificati. Vista posteriore rispetto al giocatore, 350 cm dietro il bersaglio, offset 45 cm, quota 156 cm, campo verticale equivalente a 90° orizzontali su 16:9 e ritaglio laterale. Kael assente per isolare il morso. Distanza finale longitudinale 490 cm dal nemico. Vista vicina da tre quarti. Nessun confronto diretto con il filmato di Rattoppo, non disponibile.

A Qualità, esaminare velocità delle zampe e visibilità del contatto a 1×. A Brendon, dopo il collaudo corrente, formato e singola azione, assi, orientamento, offset, valutazione della root sull'attore e distanza effettiva al danno. Import, aggancio e partita UE 5.9.0 non eseguiti.
