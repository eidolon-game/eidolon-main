# Kael · Risposta al morso

[Profilo A/B](proof/close.mp4) · [Distanza di gioco A/B](proof/game.mp4) · [Quattro pose](proof/contact.jpg) · [Misure](proof/checks.json) · [Manifest](manifest.json) · [Ticket #235](https://github.com/eidolon-game/eidolon-main/issues/235)

Prova fuori motore sul corpo R02 a 60 Hz. Guardare il destro di Kael da dietro a 1×, poi il dente e il tallone sinistro di profilo a ⅓×. La vista da dietro nasconde il punto del morso. Le due metà usano la stessa camera, illuminazione, traiettoria e azione dello Strisciante di [#234](https://github.com/eidolon-game/eidolon-main/pull/234). In A il giocatore continua a respirare. B reagisce a un ipotetico morso non letale, senza parata, a centri fermi e distanti 140 cm.

![Quattro momenti della risposta](proof/contact.jpg)

## Movimento

| Fotogramma | Cosa osservare nella metà B |
|---|---|
| 0–64 | Lo Strisciante accelera, percorre due cicli a 180 cm/s e frena. Kael respira sul posto. |
| 64–97 | Il nemico carica per 550 ms. La risposta di Kael coincide con A fino a F97 incluso. Il dente sfiora il cuoio. |
| 98–105 | Il bacino trasla di 7,4 cm verso il destro mentre il tallone sinistro si solleva. Il capo segue il torace con ritardo. |
| 109–112 | Il centro stimato si sposta di circa 9,1 cm a destra a F109. A F112 il bacino è a 79,1 cm dal suolo contro 91,8 al contatto. La suola sinistra libera 11,8 cm. |
| 119–124 | Il tallone arriva 21 cm più indietro e 4,5 cm più all'esterno. Il ginocchio si piega e il centro passa 1,4 cm a sinistra dell'asse iniziale. |
| 134–154 | Il destro regge il passo di rientro. A F149 il tallone sinistro ritrova la posizione di partenza e le ginocchia assorbono il carico. |
| 165–172 | Ritorno alla stessa fase di Idle_Kael. La fine del gesto a +1,133 s lascia aperto il momento di un'eventuale interruzione. |

Il catalogo della [preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Content/AnimationContracts/catalog.json) prevede anim.hit_react sul posto. Nessuna estrazione della root di Kael, nessun moto dell'attore giocatore. Due catene analitiche coscia, gamba e piede mantengono le lunghezze e i perni in punta e sul tallone. Il raccordo fra perni avviene in aria. Le chiavi risultanti sono rotazioni locali e traslazione del bacino sulle 17 ossa esistenti. Nessuna articolazione o dipendenza da controlli aggiuntivi.

## Appoggi e intersezioni

Due azioni di 689 campioni a 240 Hz riaperte in Blender 4.3.2 e assegnate a una nuova importazione di Kael.glb. Nomi, gerarchia, matrici di riposo, scala e root invariati. Scarto massimo di matrice al reimport pari a zero. Fra A e Idle originale inferiore a 0,00000018. Fra A e B zero fino a F97 e inferiore a 0,00000012 da F165. Anche la scena completa riaperta segue le 173 pose renderizzate con scarto massimo di matrice inferiore a 0,00000009 sui due rig, inclusi i rispettivi oggetti.

Gli anelli indicano il centro dell'impronta di appoggio, rilevata su 97 vertici per suola. Per ogni vertice sotto 2 mm dal piano si confronta la sua posizione XY con l'inizio di quel tratto continuo. Durante la rotazione fra tacco e punta un vertice che si è alzato esce dalla misura.

| Lato | Intervallo rilevato in B | Deriva massima |
|---|---|---|
| Destro, ambra | F0–172 | 0,0006 mm |
| Sinistro, verde | F0–105,5 | 0,1078 mm |
| Sinistro, verde | F118,75–134,5 | 0,0974 mm |
| Sinistro, verde | F148,5–172 | 0,0421 mm |

La quota minima è superiore a −0,001 mm. Il dato sul peso è lo scarto laterale del centro di massa stimato da posizioni articolari e frazioni indicative dei segmenti adulti. Il tronco è approssimato fra bacino e testa, con estremità stimate lungo gli assi delle ossa. Sono esclusi massa dell'equipaggiamento, forze e slancio. Margine minimo di 3,99 mm rispetto al contorno convesso dei vertici bassi a F118,5. È un controllo geometrico della posa. Il campo pelvis_xyz_cm_estimated_center_x_cm_left_clearance_mm_margin_mm riporta coordinate locali del bacino e centro laterale in cm, altezza minima della suola sinistra e margine in mm. X positiva verso sinistra, Y positiva indietro, Z verso l'alto.

- **Contatto** · A 480 Hz fra F92 e F102, distanza di 1 056 vertici dello smalto dai 26 208 triangoli degli strati inferiori selezionati a F97. Minimo di 0,01876 mm sul Cuoio, vertice 14393. Avanzando di 0,1 mm si interseca il cuoio. Nessun incrocio osservato nella prova a 140 cm. Fuori da questa finestra si verifica a 240 Hz la separazione lungo Y. In B le proiezioni si sovrappongono fino a 13 mm, quindi il controllo prosegue sui triangoli quando le proiezioni coincidono. Il dato negativo in minimum_y_separation_elsewhere_mm si riferisce al solo asse Y.
- **Deformazione** · A 60 Hz nessun incrocio rilevato fra stivali, fra polsi della camicia e torace o fra mani e zone selezionate di pantaloni, cuoio, pelle e spalle. L'orlo R02 attraversa lo stivale in 173 pose su 173 in entrambe le versioni. Lo stesso test su Fit, locale e in sola lettura, restituisce zero su 173 per entrambe. Si controllano le facce dell'orlo e le pareti dello stivale fra 28 e 45 cm in posa di riposo. I controlli riguardano i gruppi indicati e gli istanti campionati. Nessuna sostituzione del corpo.
- **Limiti** · A 30 Hz sui soli frame pari il minimo visibile è 4,14 mm a F98. Nello studio [#228](https://github.com/eidolon-game/eidolon-main/pull/228) a 130 cm c'è compenetrazione e a 150 cm il morso è corto. La capsula teorica è raggiunta 75 ms prima del cuoio. Il caso di bersaglio mobile richiede prove separate.

## Contratto da concordare

**Sviluppo** · Il [nemico](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonArenaEnemy.cpp#L35-L69) controlla portata e linea libera. [TakeDamage](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L535-L543) può applicare danno anche in parata. Per questo caso particolare servono danno effettivo positivo, Kael ancora vivo e assenza di parata. F97 è un riferimento visivo da sincronizzare con un esito confermato. Nessuna attivazione anticipata sul semplice ingresso nella capsula. Confermare prima dell'export segnale, velocità zero, marker, raccordo alla fase corrente del respiro, precedenza di movimento, attacco, guardia e schivata e uscita su altri colpi. Nessuna finestra di blocco o invulnerabilità aggiunta. F165 segna il rientro visivo. La risposta effettiva ai comandi resta da misurare in partita.

**Qualità** · Confrontare a velocità normale leggibilità e peso senza perdere di vista lo Strisciante. Verificare al rallentatore le due impronte del sinistro e l'assestamento delle spalle. Il riferimento di Rattoppo nella chat «Create animated zombie assets» non era accessibile per un confronto diretto.

**Brendon** · Dopo il collaudo corrente concordare formato, frequenza e compressione sullo stesso SHA prima dell'export. Poi verificare import, asse, unità, aggancio, eventuale scorrimento, camera e risposta a un comando durante il ritiro e il rientro in UE 5.9.0 a 30 e 60 Hz. Export di gioco e collaudo UE in attesa. Nessuna modifica a capsule, collisioni o combat.

## Riproduzione

[Diritti del progetto](../../COPYRIGHT.md) e [licenze del pilota](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Hit.blend conserva solo il rig e le azioni. La copia di studio Hit_R02.blend include entrambi i modelli. L'avanzamento esterno è sull'oggetto CrawlerRig. Nella scena partire da F0 e selezionare A_Kael_Breath o B_Kael_Recoil sull'armatura di Kael per il confronto.

In una copia di questa directory impostare WORK su una cartella di lavoro assoluta vuota esterna al repository. Mettere [Kael.glb](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Recuperare gli oggetti Git del manifest dai rispettivi rami. Per verificare il sorgente ricevuto saltare la riga motion.py che ricostruisce entrambi i file Blender. La serializzazione può cambiare l'impronta del sorgente.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show 0f18b00005c75f173fc768fc65f87b2b61fba87d:ContentSource/CrawlerWarning/Warning.blend > "$WORK/Warning.blend"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -b -t 4 --factory-startup --python-exit-code 1 -P motion.py -- "$WORK"
blender -b -t 4 --factory-startup --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Per il controllo facoltativo sull'impronta Fit indicata nel manifest, solo se già disponibile localmente, mettere Kael_Guild15_Fit.glb in WORK e ripetere verify.py passando --fit prima del percorso dopo il separatore. Il risultato fit.json resta in WORK. Le riprese usano sempre R02.

Linux Cloud con Blender 4.3.2, NumPy e SciPy, Python 3.12, NumPy 2.3.5, ModernGL 5.13 EGL, Pillow 13, FFmpeg/libx264 e Open Sans. Le matrici Blender deformano i triangoli originali su un set di studio con materiali e luci semplificati. Le due viste a 1600 × 960 e 60 fps mostrano 173 pose e poi le stesse pose ripetute tre volte ciascuna. Camera longitudinale 350 cm dietro Kael, scarto 45 cm e quota 156 cm. La camera vicina segue l'avvicinamento e resta ferma durante il morso.
