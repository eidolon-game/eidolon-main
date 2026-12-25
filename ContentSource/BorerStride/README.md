# Perforatore · gli appoggi alla Soglia di cava

[Distanza di gioco](proof/game.mp4) · [Profilo ravvicinato](proof/close.mp4) · [Blender](Borer.blend) · [Misure](proof/checks.json) · [Manifest](manifest.json) · [Ticket #223](https://github.com/eidolon-game/eidolon-main/issues/223)

**Seguire gli anelli turchesi sotto le zampe anteriori.** La sinistra atterra a F88,5, F111,5 e F134,5. Alla terza presa rimane in posizione fino a F150. Il tronco prosegue oltre il limite della corsia e si abbassa prima di risalire. Le posteriori si fermano a F145 e F146,8. Il video mostra la corsia libera e termina nella posa da cui l’attore può iniziare a tornare alla base.

![Spinta, fase di carica e arresto](proof/contact.jpg)

## Cosa cambia

Il difetto di locomozione è segnalato in [#124](https://github.com/eidolon-game/eidolon-main/issues/124). A e B usano gli stessi quattro GLB, inclusa la testa di [#125](https://github.com/eidolon-game/eidolon-main/pull/125). Scala, traiettoria esterna, camera, esposizione e durata sono comuni. Si tratta di una prova fuori motore su un piano, a 60 fps, prima a 1× e poi a ⅓× da 4,683 s. F0 corrisponde all’avvio dell’avvicinamento. Non è stato possibile vedere il filmato originale di Rattoppo.

**A** ricostruisce le transizioni dei quattro componenti rigidi di [UpdatePose](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Dungeons/EidolonMineBorer.cpp). Gli anelli restano sulla proiezione iniziale. Con la quota attore di 148 cm le superfici più basse delle zampe sono tra 8,01 e 23,92 mm sopra il piano. Si spostano di tutti i 770 cm della corsia. Il modello di studio della testa rimane identico anche in B.

**B** usa un’armatura locale, con trasferimento del carico sul tronco, flessione e controllo degli appoggi. La griglia scorre con la traslazione esterna. Gli anelli si bloccano al primo fotogramma intero in cui la distanza dell’estremità dal piano è entro 0,5 mm. Le misure seguono gli stessi vertici 3D durante ciascun appoggio, anche tra i fotogrammi. La curva indica la quota del perno del tronco, una misura visiva del carico. Non sono misurate forze fisiche.

| F a 60 Hz | Movimento e controllo |
|---|---|
| 0–30 | Due diagonali a 155 cm/s. Prima avanzano anteriore sinistra e posteriore destra. A F13,5 si posano, la diagonale opposta avanza da F14 a F28. L’attore percorre 77,5 cm. |
| 30–75 | Preavviso di 0,90 s. La testa ruota di 16° rispetto al tronco in sette fotogrammi, con un piccolo assestamento. A F41 le quattro prese sono ferme. A F75 il tronco è arretrato di 16,1 cm e si trova a 134,5 cm da terra. |
| 76–92 | Le anteriori si sollevano. Spinta a F84, le posteriori lasciano a F84,6 e F86,2. Dopo la breve sospensione le anteriori si posano a F88,5 e F90,3. Il tronco scende da 150,5 cm a F84 a 139,5 cm a F92. |
| 99,5–134,5 | Due falcate consecutive da 23 fotogrammi. Le posteriori riprendono il sostegno prima della spinta successiva. Fra due prese anteriori dello stesso lato ci sono 281,11 cm. |
| 134,5–146,8 | Gli arti anteriori frenano sfalsati di 1,8 fotogrammi. Il centro arriva al limite a F140,659. Il tronco passa da 142,6 a 129,7 cm a F145, avanzando ancora di 13,82 cm rispetto all’attore. A F146,8 tornano a terra tutte le zampe. |
| 150–173 | L’anteriore sinistra recupera fra F150 e F161, la destra tra F162 e F173. Le altre tre prese restano ferme. Le piastre si aprono sul dorso. |
| 173–280 | Il tronco risale e le piastre si richiudono. Ready nominale a F269,659. Gli ultimi fotogrammi mantengono la posa per controllare il raccordo. |

## Compatibilità e verifiche

I quattro GLB non hanno uno scheletro. Per isolare il difetto, solo nella copia Blender si ricostruiscono i perni del [manifest originale](../MineBorer/manifest.json) e i nomi degli arti del [generatore](../../Studio/Tools/scripts/creatures/make_mine_borer.py). Nuova armatura BorerMotion con Root fermo, corpo, testa, due piastre e tre controlli per zampa. Ogni dito resta rigido con il piede. Tendini e muscoli condividono la distribuzione dei pesi. La mandibola resta solidale alla testa del GLB. Unità in metri, avanti −Y, alto +Z. Assi e scala delle quattro mesh conservati. Nessun file destinato al gioco sostituito.

La nuova azione B_Borer_Stride è sul posto. Le posizioni degli arti si ottengono dalla soluzione a due segmenti e dalla posizione imposta del piede. Chiavi ogni decimo di fotogramma fino a F174 e ogni mezzo fotogramma nel recupero, con chiavi aggiuntive ai cambi di fase frazionari. La compressione delle curve per un eventuale export richiederà nuove misure.

Per integrare B servirebbe un corpo visivo articolato e un solo proprietario delle rotazioni di testa e piastre. I tre componenti possono seguire i perni conservati nel rig, previa conferma di Sviluppo. Sommare le rotazioni di UpdatePose a quelle dell’azione le applicherebbe due volte. La variante statica resta indipendente.

### Misure sulla copia riaperta

- Blender 4.3.2. Riaperto il sorgente, importati da zero i quattro GLB, ricostruiti gli stessi perni e pesi e riassegnata la sola azione. Matrici di riposo identiche. Differenza massima fra matrici ricaricate pari a 0. Su 67.117 vertici la differenza fra deformazione calcolata dai pesi e superficie valutata da Blender è inferiore a 0,0006 mm per componente a 60 Hz. Scarto massimo dei perni 0,00025 mm arrotondato per eccesso. Alla posa di riposo la superficie torna entro 0,00027 mm dalla posizione iniziale, escluso il moto esterno.
- A 720 Hz e alle estremità degli intervalli, 22 finestre di sostegno. Campionati 34 e 18 vertici anteriori, 9 e 42 posteriori, entro 5 mm dal punto più basso a riposo. Massimo spostamento XY dello stesso vertice in appoggio **0,01885 mm**. Quota minima −0,02873 mm. Almeno due appoggi fino a F76 e tre da F146,8. Gli intervalli sono in [support](proof/checks.json).
- A 60 Hz, confronto BVH fra corpo, testa, piastre, quattro muscoli, dieci dita e dieci tendini. I raccordi delle quattro zampe al tronco e delle dita e dei tendini ai rispettivi arti rimangono in presa. Le stesse 36 coppie di parti si intersecano in A e B. Resta un contatto fra zampa destra posteriore e piastra destra per 173 fotogrammi in B contro 167 in A. Verificare il bordo della piastra. Il test non misura la profondità o le autointersezioni dentro una singola parte.
- Nessun ribaltamento di normale fra campioni successivi sugli arti. Il 98% centrale delle aree relative dei triangoli a ogni campione rimane fra 0,58 e 1,40 volte il valore a riposo. Gli estremi locali sono 0,334 e 2,044. Controllare la piega posteriore a F112 e F136 anche con i materiali reali.

## Cosa verificare in gioco

La [sala del piano 21](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Content/Eidolon/Data/Dungeons/abyss_021_authored.json) ha partenza a X 2.270 cm e limite a X 1.500 cm. Restano 692,5 cm di carica dopo l’avvicinamento. A 733,33 cm/s sono 944,32 ms. La fine della corsia interrompe la carica 105,68 ms prima del massimo di 1,05 s. La traccia gialla segna il limite del centro dell’attore, senza bersaglio o barriera fisica. Le due linee laterali sono a 225 cm dall’asse.

[verify.py](verify.py) compila le [regole](../../Source/Eidolon/Dungeons/EidolonMineBorerRules.h) a delta float costante. Il bersaglio iniziale è a 890 cm. La seconda distanza simula un blocco anticipato iniettando Stop, senza eseguire lo sweep UE. Verificati anche limiti dei detriti e soglia del moltiplicatore posteriore. La tabella riporta i tick dal Begin.

| Hz | Inizio preavviso | Partenza | Impatto → recupero → Ready a 770 cm | Stesse fasi a 435 cm |
|---|---:|---:|---|---|
| 30 | 15 | 42 | 71 → 79 → 136 | 57 → 65 → 122 |
| 60 | 30 | 84 | 141 → 156 → 270 | 114 → 129 → 243 |
| 120 | 60 | 168 | 282 → 312 → 540 | 227 → 257 → 485 |

**Contatto.** A F84 la testa sporge di 278,24 cm in B rispetto al centro. Il volume di collisione arriva a 238 cm. La differenza assiale di 40,24 cm non indica un contatto effettivo con il personaggio. Verificare l’orientamento, la quota e l’ingombro contro giocatore e parete, l’interruzione su ostacolo, i detriti e il ritorno a 230 cm/s. La traiettoria con interruzione anticipata e il ritorno non sono animati in questa prova.

**Esposizione.** La vulnerabilità posteriore ×1,65 dura 1,90 s da F155,659 quando il prodotto scalare è inferiore a −0,40. A apre e chiude di scatto. B inizia l’apertura al segnale e termina la chiusura a Ready. Ciascun movimento impiega 133 ms. La piena apertura dura quindi 1,63 s. Sviluppo deve confermare come comunicare i bordi della finestra senza ritardare il comando. Nessuna modifica a timer, danno o collisione.

**Consegna differita.** A Qualità il confronto in entrambe le viste, con attenzione a tarso, tendini, silhouette della testa e apertura posteriore. A Sviluppo accordo sulla migrazione, il movimento esterno, gli eventi e le uscite. A Brendon, a collaudo corrente concluso, formato, verifica separata di import UE 5.9.0, aggancio e resa in partita dalla camera reale. Export di gioco, import UE e prova in partita **NON ESEGUITI**.

## Riproduzione

Linux Cloud con Blender 4.3.2, SciPy, NumPy, g++ C++17, Python 3.12, ModernGL EGL, Pillow, Open Sans e FFmpeg/libx264. Operare dalla directory della prova in una copia del ramo con gli oggetti Git indicati e WORK impostato su una cartella esterna vuota. Controllare prima le impronte. La rigenerazione sovrascrive i risultati e può produrre binari diversi a parità di pose.

~~~sh
sha256sum -c SHA256SUMS
git show 12bc76ff008d7780d00986b2465d9ef3c4ba90db:ContentSource/ReviewBorerHead/Head.glb > "$WORK/Head.glb"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -t 4 -b --python-exit-code 1 -P motion.py -- "$WORK"
blender -t 4 -b --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Le matrici valutate da Blender deformano i triangoli dei GLB originali con normali, coordinate UV e texture di base. Luce e materiali semplificati. La camera a distanza di gioco è in posizione fissa a 5,72 m dall’asse, 11,25 m davanti alla partenza e 1,56 m sopra il piano. Segue la carica con lo sguardo. Campo verticale equivalente a 90° orizzontali a 16:9. Il profilo ravvicinato si muove con il soggetto, a 8,22 m dall’asse, avanzato di 1,32 m e alto 1,89 m. Campo verticale 39,60°. La proiezione di tutti i vertici rientra nei due fotogrammi A/B alle due distanze per l’intera ripresa. Nessuna mappa o ripresa Unreal.
