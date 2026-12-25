# Ariete midollare · urto sulla traversa

[Vista a distanza di gioco](proof/game.mp4) · [Profilo ravvicinato](proof/close.mp4) · [Sorgente](Ram.blend) · [Manifest](manifest.json) · [Misure](proof/checks.json) · [Ticket #219](https://github.com/eidolon-game/eidolon-main/issues/219)

**Prova fuori motore.** Il muso arriva alla traversa a F99,8. Gli anteriori frenano a F100,5 e F101,3. Per valutare il raccordo guardare prima il passaggio a 1× e poi, da 3,717 s, lo stesso a ⅓×. I fotogrammi partono da zero, a 60 Hz. Il video mostra il modello B di [#149](https://github.com/eidolon-game/eidolon-main/pull/149) a dimensioni originali. Nel confronto A e B indicano le due animazioni.

![Due falcate, arresto e contraccolpo](proof/contact.jpg)

- **A** riproduce le raschiate di Asset 3D, trattiene la posa di lancio durante la traslazione e ritorna al riposo all’arresto. È una base costruita per il confronto. Lo scorrimento durante la carica deriva da questa ipotesi.
- **B** riproduce la stessa azione fino a F67, poi libera le zampe anteriori e carica le posteriori. Due falcate con appoggi sfalsati, arrivo sulla traversa, rinculo e recupero. Anelli turchesi sulle anteriori, ambra sulle posteriori. Il primo fotogramma intero di contatto fissa l’anello a terra. La distanza in basso misura il vuoto fra muso e traversa lungo la corsia.

## Dove si sposta il carico

| Fotogramma | Riscontro in B |
|---|---|
| 0–67 | Lo zoccolo sinistro raschia 19,79 cm fra F21 e F33. Il destro raschia 19,45 cm tra F56 e F67. Le altre zampe sostengono il corpo. |
| 69–79,2 | Dopo 1,15 s parte la carica. Le posteriori spingono fino a F69,4 e F70,2. A F73 il tronco è a 86,3 cm. Il primo anteriore torna a terra a F75. Il tronco scende a 70,4 cm a F76,9. |
| 81,6–94,6 | Le posteriori riprendono il carico. La seconda coppia di appoggi anteriori inizia a F90,4 e F91,7, 3,08 m dopo la prima. |
| 97,1–100,4 | Le posteriori spingono contro il pavimento. A F99,8 il primo punto del muso tocca il piano verticale a 41,37 cm dal suolo. Resta entro 0,01 mm dal piano fino a F100,4. |
| 100,5–108 | Gli anteriori si puntano. Il tronco passa da 73,6 cm al contatto a 66,2 cm a F102. A F108 il tronco è arretrato di 22,25 cm rispetto a F100,4 e il muso è a 14,91 cm dalla traversa. |
| 109–222 | Piccoli passi di assestamento e scossa della testa. Posa di partenza a F217. A F219,8 termina il recupero nominale di 2 s e può iniziare il ritorno verso la base a 210 cm/s. Il ritorno non è incluso. |

La curva segue il centro dell’osso Barrel, indicatore visivo del trasferimento del peso. Forze fisiche e massa non sono state misurate.

## Riapertura e appoggi

Blender 4.3.2. Riaperto Ram.blend, importato separatamente il GLB, verificati vertici, pesi rigidi e matrici di riposo e riassegnata B_Ram_ChargeBeam. Restano i quindici nomi e la gerarchia di #149, Root immobile, metri, scala unitaria, avanti −Y e alto +Z. La vecchia azione è conservata. Nessun osso nuovo. Le due catene anteriori si aprono leggermente in volo per evitare che la parte inferiore della zampa attraversi il tronco.

- Verifica a 600 Hz. Scarto massimo delle matrici al ricaricamento 0. Rispetto al preavviso originale fino a F67 inferiore a 0,000001. Ritorno alla posa iniziale entro 0,000001.
- Da 1.032 a 1.070 vertici di suola per zoccolo. Sulle 18 finestre di sostegno da F67 deriva massima XY 0,0354 mm. Quota minima −0,0505 mm da F67. Sull’intera sequenza −0,2593 mm durante la seconda raschiata. Nel recupero a quattro appoggi la proiezione di Barrel rimane nel poligono di sostegno con almeno 67,31 cm di margine.
- BVH a 60 Hz su tutti i gruppi rigidi. Nessun distacco fra parti consecutive. **Zona da rivedere** nel raccordo fra Head e Upper_Fore. Le due superfici si sovrappongono già a riposo e in #149. Il numero di coppie di triangoli che si incrociano arriva a 151 a sinistra a F144 e 125 a destra a F90, contro massimi 93 e 78 nel preavviso. Sono conteggi di triangoli, non profondità. Nessun’altra sovrapposizione fra gruppi non adiacenti ai campioni verificati. Non sono controllate le intersezioni interne a un singolo gruppo.

## Contatto in gioco da verificare

Il [piano 5](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Content/Eidolon/Data/Dungeons/abyss_005_authored.json) separa il centro della traversa dalla partenza di quattro celle da 200 cm. La traversa misura 70 × 240 × 190 cm. La faccia vicina si trova a 765 cm. In questa prova la traslazione esterna si ferma dopo 616 cm, quando il muso sporge di 149 cm. A ha la stessa traslazione, luce e tempi di B. Il terreno è piano, il bersaglio si è spostato dalla corsia. È una traiettoria assiale di studio.

**Scarto da misurare prima dell’export.** Il [segnaposto](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Dungeons/EidolonMarrowRam.cpp) usa una sfera con scala 1,46 / 1,14 / 0,88 e parti visive senza collisione. L’attore parte a quota 58 cm. Il modello di studio ha i piedi a quota 0 e non eredita la scala del segnaposto. Con un ingombro frontale ipotetico di 73 cm il centro si fermerebbe a 692 cm. Rispetto al contatto visivo sono 76 cm in più, circa 63 ms a 1.200 cm/s. L’ingombro effettivo e il momento dello sweep bloccante sono da misurare in UE.

Il test C++ di [verify.py](verify.py) include le [regole a e99cb82](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Dungeons/EidolonMarrowRamRules.h), con Begin a tempo zero, bersaglio iniziale a 400 cm e delta float costante. Stop è iniettato alla distanza indicata per simulare il risultato dello sweep. Nessun calcolo di collisioni UE. Ciascuna coppia indica il tick dell’arresto e il tick di ritorno a Ready.

| Frequenza | Traversa a 616 cm | Ipotesi a 692 cm | Giocatore a 400 cm | Frenata libera a 900 cm |
|---|---|---|---|---|
| 30 Hz | 51 → 111 | 53 → 113 | 45 → 80 | 58 → 84 |
| 60 Hz | 100 → 220 | 104 → 224 | 89 → 158 | 114 → 165 |
| 120 Hz | 200 → 440 | 208 → 448 | 178 → 316 | 228 → 330 |

Sviluppo, confermare offset, orientamento, traslazione esterna, interruzione su Stop, finestra di vulnerabilità ×1,5 su ostacolo e passaggio al ritorno. L’animazione non attiva danno o fermo. Il colpo sul giocatore, la frenata libera e le direzioni oblique richiedono raccordi distinti. Qualità, confrontare le due viste e controllare spalle, appoggi e rinculo. Brendon, a collaudo corrente concluso, concordare formato, importare in UE 5.9.0, verificare aggancio, camera e tick dell’urto rispetto al segnale della traversa. Export di gioco, import e partita **NON ESEGUITI**. Filmato di Rattoppo non accessibile per confronto.

## Riproduzione

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, g++ 14.2 C++17, Python 3.12 con NumPy 2.3.5, ModernGL EGL, Pillow 13, Open Sans e FFmpeg/libx264. Da una copia di prova di questa directory, con gli oggetti Git dei tre riferimenti disponibili e WORK impostato a una cartella esterna vuota. Verificare le impronte prima di rigenerare. Blender può produrre file diversi con le stesse pose.

~~~sh
sha256sum -c SHA256SUMS
git show 72d8d25401bcd35828e8228cb55ff80a1d0710fd:ContentSource/ReviewMarrowRam/MarrowRam.glb > "$WORK/Ram.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonMarrowRamRules.h > "$WORK/rules.h"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -t 4 -b --python-exit-code 1 -P motion.py -- "$WORK"
blender -t 4 -b --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Lo studio usa le matrici valutate da Blender con triangoli, pesi e texture originali. Luce e materiali semplificati. Vista di gioco da un punto laterale fisso a 3,80 m dall’asse, a 5,70 m dalla partenza lungo la corsia e 1,56 m dal suolo. La camera segue con lo sguardo la carica. Angolo verticale equivalente a 90° orizzontali su 16:9. La seconda camera segue l’Ariete di profilo. Set ricostruito con piano e traversa, senza mappa o giocatore.
