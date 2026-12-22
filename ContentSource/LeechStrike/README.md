# Sanguisuga della malta · stoccata lungo la corsia

[Distanza di gioco](proof/game.mp4) · [Profilo ravvicinato](proof/close.mp4) · [Sorgente](Leech.blend) · [Manifest](manifest.json) · [Misure](proof/checks.json) · [Ticket #221](https://github.com/eidolon-game/eidolon-main/issues/221)

**F51, 850 ms.** Nella vista di profilo, seguire la punta rispetto alla tacca sul pavimento. In A la punta si trova ancora 25,47 cm dietro la base. In B raggiunge 155,64 cm in avanti, 0,21 cm a lato dell’asse e 117,97 cm di quota. In partita la regola può arrivare a 480 cm. **Restano 324,36 cm da rappresentare** sulla corsia libera. Serve un accordo sulla lancia e sulla quota dell’attore prima dell’export.

![Carico, stoccata e rientro](proof/contact.jpg)

Questa è una prova fuori motore del modello di studio di [#112](https://github.com/eidolon-game/eidolon-main/pull/112). Gli ancoraggi del [piano 7](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Content/Eidolon/Data/Dungeons/abyss_007_authored.json) sono riservati a incontri opzionali. Nessuna selezione per il gioco. Rattoppo non accessibile per confronto.

## Lettura dei due cicli

Ciascun filmato ripete i due cicli a un terzo della velocità da 4,467 s. Le due metà usano lo stesso modello, la stessa ripresa, la stessa luce e la stessa durata. F0 è l’avvio del preavviso. I riferimenti F contano da zero a 60 Hz. La curva rappresenta la proiezione della punta lungo la direzione di attacco. I valori negativi corrispondono a un arretramento dietro l’origine.

- **A** adatta uniformemente i sei secondi dello studio a 2,23 s. La punta arriva a 82,29 cm a F60,2, 153 ms dopo il segnale nominale. L’intero modello arriva al massimo a 107,93 cm. A è una ricostruzione per il confronto.
- **B** conserva la base e sfalsa l’apertura degli uncini di 0, 2 e 4 fotogrammi. La flessione parte dalla base e sale lungo i sei segmenti fino al mantello. La torsione laterale si riduce al colpo. L’oscillazione al rientro cala prima del secondo ciclo.

| F | Riscontro in B |
|---|---|
| 0–34 | La punta arretra da 12,70 cm davanti all’origine a 48,83 cm dietro. Gli otto punti di presa restano fermi. |
| 35–50 | La colonna si flette, la punta scende e si porta a 154,94 cm. |
| 51 | Massima estensione al segnale. La linea a terra mostra la proiezione raggiunta dal modello. |
| 58–61,8 | La punta arretra da 155,04 a 149,47 cm. La regola passa al recupero dopo 180 ms di colpo. |
| 66–81 | Il filamento si ritira, la sommità oscilla lateralmente e torna sopra la base. |
| 133,8–267,6 | Secondo ciclo nominale senza pausa. La seconda estensione a F184,8 coincide con la prima. |

## Riapertura, agganci e deformazioni

Blender 4.3.2. Metri, scala unitaria, avanti −Y, alto +Z. Conservati modello, pesi, gerarchia e 12 ossa dello studio. L’azione originale A_MortarLeech_AnchoredStudy rimane disponibile alla durata originale. B_Leech_DirectedStrike usa 44 curve di rotazione con ripetizione, campionate a 300 Hz. Root fisso. I marker interi di Blender arrotondano in avanti, i tempi frazionari sono nel manifest.

- Dopo la riapertura di Leech.blend, import separato del GLB di partenza e riassegnazione della sola azione B. Matrici di riposo identiche. Differenza massima misurata fra le matrici prima e dopo il nuovo aggancio pari a 0. Su 71.501 vertici, lo scarto massimo fra deformazione calcolata dai pesi e mesh valutata da Blender è inferiore a 0,0005 mm per componente in B a 60 Hz.
- A 300 Hz, nessuno spostamento dei 6.461 vertici della base. Gli otto nodi adesivi restano 1 mm sopra il piano. La parte inferiore della base entra di 17 mm nel terreno sia in A sia in B. Gli anelli nel filmato indicano le posizioni dei nodi. La griglia lascia visibile il bordo della base. Confermare la quota di posa sul pavimento reale.
- Verifica a 60 Hz tra i tre uncini, la fascia del filamento e le altre parti tramite gerarchie di volumi (BVH). In B tutte le cerniere restano in presa. Nessuna intersezione della metà distale degli uncini e nessuna nuova coppia di parti in contatto rispetto ad A. Restano sovrapposizioni di innesto. Il controllo esclude le autointersezioni interne a una parte.
- Area dei triangoli della colonna rispetto al riposo da 74,28% a 125,75%. Nessuna inversione di normale fra campioni successivi. La giunzione dei due periodi ha scarto massimo di posizione pari a 0 mm. Verificare in particolare la compressione sotto il mantello e l’oscillazione al rilascio.

## Separare il segnale dalla portata fisica

Il [codice della preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Dungeons/EidolonMortarLeech.cpp) fissa la direzione all’avvio. La lancia è un componente separato che cambia spessore al colpo. La distanza dipende dalla copertura e può superare la distanza iniziale del giocatore. Al passaggio a Strike il codice ricontrolla copertura, posizione e linea di vista prima di applicare 18 danni. La striscia di 60 cm a terra è una guida grafica. La prova non include il componente Lance, la stanza o un bersaglio.

[verify.py](verify.py) compila le [regole a e99cb82](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Dungeons/EidolonMortarLeechRules.h). Inizio a 300 cm, 480 cm liberi, delta float fisso. Un segnale per attacco. Accettati 155,6, 300 e 480 cm. Respinti 481 cm, scostamento laterale 31 cm e verticale 81 cm e bersaglio a 300 cm con linea utile accorciata a 240 cm. Queste prove usano i predicati C++ senza scena. Il timer scarta le frazioni residue ad ogni cambio di fase.

| Hz | Tick Strike | Tick Recovery | Tick Ready |
|---|---|---|---|
| 30 | 26 | 32 | 68 |
| 60 | 51 | 62 | 134 |
| 120 | 102 | 124 | 268 |

**Prima dell’export.** Sviluppo, confermare attore fermo, direzione, quota, estensione visiva fino alla copertura, interruzioni e aggancio a Strike, Recovery e Ready. I due cicli del video sono nominali. In gioco il nuovo preavviso dipende dalla disponibilità e dal bersaglio. Qualità, confrontare i due filmati. Brendon, a collaudo corrente concluso, concordare formato e verificare import UE 5.9.0, aggancio, camera, segnale e punta rispetto alla lancia e alla copertura. Nessun export destinato al gioco, import UE o collaudo in partita.

## Riproduzione

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg/libx264. Dalla directory di questa prova in una copia del ramo con gli oggetti Git indicati e i lettori originali in Studio/Tools/scripts/review_visual. Impostare WORK su una cartella esterna vuota. La rigenerazione sovrascrive i risultati e può produrre binari diversi a parità di pose.

~~~sh
sha256sum -c SHA256SUMS
git show b8f17657defaa3d8dd79486719dd4ef9c1c064a3:ContentSource/ReviewMortarLeech/MortarLeech.glb > "$WORK/Leech.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonMortarLeechRules.h > "$WORK/rules.h"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -t 4 -b --python-exit-code 1 -P motion.py -- "$WORK"
blender -t 4 -b --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Lo studio usa le matrici valutate da Blender con triangoli, pesi, colori e texture del modello. Materiali e luci semplificati. Vista di gioco simulata a 2,97 m in pianta, 1,56 m dal suolo e angolo verticale equivalente a 90° orizzontali su 16:9. Il profilo ravvicinato usa un campo più stretto.
