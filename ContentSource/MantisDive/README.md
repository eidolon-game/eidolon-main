# Mantide d’architrave · picchiata a vuoto

[Vista a distanza di gioco](proof/game.mp4) · [Tre quarti ravvicinato](proof/close.mp4) · [Fotogrammi](proof/contact.jpg) · [Misure](proof/checks.json) · [Manifest](manifest.json)

**Studio fuori motore #217.** A e B usano lo stesso modello C di #146 e #147, con lo stesso percorso simulato, luce, camera e tempo. A trattiene la posa conclusiva del preavviso durante il volo e torna alla posa di riposo al contatto. È una base costruita per il confronto. La preview usa ancora un segnaposto. B riprende le lame originali, aggiunge il carico sulle zampe e mostra il recupero a vuoto. Ogni video passa da 1× a ⅓× a 3,55 secondi. Sequenza singola senza loop, fotogrammi da zero a 60 Hz.

![Carico, volo e assorbimento](proof/contact.jpg)

## Cosa seguire in B

| Fotogramma | Osservazione |
|---|---|
| 0–46 | Le lame si abbassano come nello studio originale. Gli anelli indicano la prima impronta di ogni appoggio. Turchese sulle anteriori, ambra sulle altre. |
| 52–57 | Il torace arretra di 6,5 cm e passa da 67 a 54,3 cm di quota a F52. Le coppie lasciano il piano a F53, F55 e F57. |
| 57–82,2 | Dopo 950 ms di preavviso l’attore percorre 480 cm in 420 ms. Le zampe si raccolgono sotto il corpo. La discesa inizia a F65,6625 quando l’attore ha percorso 165 cm. |
| 82,2–89 | Le anteriori toccano a F82,2, le mediane a F83,8 e le posteriori a F86. Il torace avanza di 15,64 cm rispetto all’attore e scende da 65,8 a 42,8 cm. |
| 89–208,2 | Il dorso resta esposto. Dopo un ritorno parziale a 51,7 cm, il corpo cede ancora fino a 49,5 cm. Le lame si riarmano da F154. Riposo a F206, termine nominale della vulnerabilità a F208,2. |

La curva riporta la quota locale di Thorax, riferimento del carico visivo. Non misura la massa. La visualizzazione a distanza di gioco usa una camera a 350 cm dietro il punto preso di mira, 45 cm di scarto laterale, 156 cm di quota e angolo verticale equivalente a 90° orizzontali su 16:9. Distanza longitudinale 7,50 → 2,70 m. La vista ravvicinata segue l’attore. Si vedono i triangoli, i colori e le texture del modello con le matrici valutate da Blender. Luce e materiali semplificati, solo piano e piattaforma di studio. Nessuna cattura UE o sagoma del giocatore.

## Migrazione e verifica

Il rig di partenza abbassa le lame e lascia le sei zampe solidali al corpo. Il derivato conserva i sette nomi, legami e matrici di riposo, scala unitaria, metri, avanti −Y e alto +Z in Blender. Aggiunge Thorax sotto Root e le catene Femur, Shin e Toe per ciascuna zampa. Solo i pesi di Root sono ridistribuiti. Le spalle seguono il corpo con traslazioni locali senza cambio di genitore. Il calcolo a due segmenti si traduce in chiavi di rotazione. La direzione delle ginocchia anteriori è corretta in compressione per evitare l’incrocio con le zampe mediane.

Per riprodurre la vecchia azione in Blender passare prima a F0 e azzerare le trasformazioni di posa, in particolare le traslazioni delle spalle e i nuovi canali. Selezionare Mantis18_Lower_095_Mantid. B_Mantis_DiveMiss richiede la copia a 26 ossa. Il master resta invariato. Non sovrascrivere uno scheletro a sette ossa in Unreal.

- Riaperto il sorgente, riletto il GLB originale, ricostruito il derivato, riassegnata B. Pose identiche a 600 Hz, Root immobile, ritorno alla matrice iniziale. Il preavviso originale a 7 e 26 ossa coincide su tutti i 33.249 vertici per 58 fotogrammi. I 53.928 triangoli hanno pesi rigidi.
- A 600 Hz, soglia 0,5 mm e due vertici di punta per zampa, deriva massima di B 0,109 mm sulle dodici finestre. Quota minima −0,061 mm a F82,3. L’appoggio trattenuto in A scorre fino a 1.600 mm prima di uscire dalla piattaforma. Margine minimo della proiezione di Thorax nel poligono di appoggio di B 354 mm nei tratti stabili.
- Distanze minime dai limiti assunti per il vano lungo l’asse della sala, 117 mm di lato, 68 mm dietro e 506 mm sopra. Prova sui vertici, senza sweep UE. A 60 Hz test BVH tra zampe distinte, tra falci (Fold e Blade), fra falci e zampe o busto, fra busto e segmenti distali delle zampe. Nessun incrocio nelle coppie esaminate. Esclusi gli innesti e le intersezioni interne a ciascun gruppo.

## Decisioni prima dell’export

**Sviluppo.** La [descrizione della sala](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Content/Eidolon/Data/Dungeons/abyss_003_authored.json) colloca l’aggancio dopo il gesto. Il [codice](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Dungeons/EidolonLintelMantis.cpp) fissa la direzione a Begin. Qui si segue il codice, con un punto iniziale a 400 cm e 80 cm oltre il punto. Confermare aggancio, traiettoria esterna, marker, interruzione, danno e uscita. Il modello non eredita la scala del segnaposto (1,15 / 0,93 / 0,74). L’origine visiva passa da −60 a −45 cm sotto l’attore durante la discesa, così a un dislivello dell’attore di 195 cm corrispondono i 180 cm della piattaforma.

Il test C++ di verify.py include le [regole a e99cb82](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/Dungeons/EidolonLintelMantisRules.h). A 30, 60 e 120 Hz con delta float costante e Begin a tempo zero l’arrivo libero cade ai tick 42, 83 e 165. Ready torna ai tick 105, 209 e 417. Il moltiplicatore del danno subito in MissRecovery è 1,6. I tempi nelle immagini sono continui.

**Limite.** A 320 cm di corsa (F73,8) il vertice più basso è ancora a 117,95 cm sul piano della sala. Nel test a 60 Hz un ostacolo simulato qui attiva Land al tick 74. Su giocatore il recupero termina al tick 125, su parete al 200. La coda di B vale solo per un mancato colpo a percorso intero. Servono un’uscita su evento reale e una verifica dedicata agli angoli obliqui e alle distanze inferiori alla luce del bordo. Nessuna modifica a collisioni, capsule o combat.

Qualità, confrontare le due viste al naturale e al rallentatore, soprattutto leggibilità del preavviso, ginocchia e schiena durante il recupero. Brendon, a collaudo corrente concluso, concordare formato e scheletro, poi verificare import UE 5.9.0, aggancio, bordo e camera di gioco. Export di gioco, import e partita **NON ESEGUITI**. Il filmato di Rattoppo non è accessibile per confronto.

## Riproduzione

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, g++ 14.2 C++17, Python 3.12 con NumPy 2.3.5, ModernGL EGL, Pillow 13, Open Sans e FFmpeg/libx264. Da una copia di prova di questa directory, con gli oggetti Git dei tre riferimenti disponibili e WORK impostato a una cartella esterna vuota. Verificare le impronte prima di rigenerare. Blender può produrre file diversi con le stesse pose.

~~~sh
sha256sum -c SHA256SUMS
git show 96d0979999cc6cc05f08b9b316420f11e2586f2b:ContentSource/ReviewLintelMantis/LintelMantis.glb > "$WORK/Mantis.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonLintelMantisRules.h > "$WORK/rules.h"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -t 4 -b --python-exit-code 1 -P motion.py -- "$WORK"
blender -t 4 -b --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~
