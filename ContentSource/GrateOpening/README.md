# Prima Discesa · il varco dopo lo Strisciante

[Vista dell'incontro](proof/game.mp4) · [Ravvicinata](proof/close.mp4) · [Blender](Grate.blend) · [Misure](proof/checks.json) · [Riserva #213](https://github.com/eidolon-game/eidolon-main/issues/213)

![Tre istanti della grata in B](proof/contact.jpg)

**Questa apertura richiede spazio davanti a Kael.** La simulazione della corsa normale al centro del corridoio da 3,50 m passa. Lo sprint dalla stessa posizione attraversa il battente ancora in movimento. La prova non è pronta per un'applicazione incondizionata in gioco.

In A e B compaiono la stessa grata dello [studio #119](https://github.com/eidolon-game/eidolon-main/pull/119) e lo stesso involucro delle Catacombe. Materiali, illuminazione, camere e tempi coincidono. A ricostruisce il comportamento visivo di [SetGateOpen](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L338-L353). Al segnale il volume smette di bloccare il personaggio e il gioco nasconde le sbarre. L'animazione proposta in B muove il solo oggetto rigido. Nessuna modifica ai sorgenti della stanza o al gioco.

## Corsa e battuta del pezzo

Le nove sbarre e il rinforzo si spostano insieme. La rotazione avviene attorno a un asse verticale dentro la sbarra a sinistra della sala, coordinate Blender X −72 cm e Y +1,5 cm. L'origine della mesh resta quella di #119. Le chiavi di posizione compensano l'arco del perno. Il bordo libero accelera e rallenta prima della battuta. Il ritorno è una curva smorzata impostata a mano. Non sono stati aggiunti un rig, una cerniera modellata o una simulazione di massa.

| F a 60 Hz | Evento | Misura su B |
|---|---|---|
| 0–24 | Posa chiusa | La base a 1,5 mm entra di 1,5 mm nella parte piana del pavimento, come nel [controllo di #119](https://github.com/eidolon-game/eidolon-main/blob/004509def49461259b2aa494f93538ef0803b2e6/ContentSource/ReviewGrate/README.md). |
| 24–28 | Sgancio | Alzata di 3,5 mm. Ultimo incrocio con il pavimento a f25,75. La grata ruota con 2 mm di luce rispetto alla lastra. |
| 28–84 | Apertura verso il corridoio | 49,04° a f60. Velocità angolare massima di circa 135°/s sui campioni interi. Arresto a 90° un secondo dopo il segnale. |
| 84–112 | Ritorno e assestamento | A f88 ritorna a 88,75°, poi si assesta a 90°. Posa ferma fino a f132. |

## Riscontri geometrici

Riapertura del sorgente e riassegnazione della sola azione su nuovo import del GLB. Impostare la rotazione Euler XYZ prima della riassociazione. Con il modo quaternion dell'importatore la traccia Z Euler non guida il battente. Geometria e indici identici. Scarto matriciale massimo 0 su 529 campioni, nessuna variazione di scala. Deriva XY del perno inferiore a 0,00008 mm sui campioni a 240 Hz.

Su ogni posa il test BVH usa i 4.716 triangoli del battente e i 2.289 triangoli della sala nel volume spazzato e dintorni. Nessuna intersezione rilevata dopo lo sgancio. La prima ipotesi di perno eccedeva di 0,49 mm il semivano laterale. Portando l'asse dentro la sbarra il margine minimo è diventato 1,313 mm rispetto alla [larghezza nominale di 150 cm](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/scripts/create_first_descent_floor.py#L25-L28). Questo margine è ridotto. Controllare arrotondamenti e trasformazioni all'import. La sommità arriva a 240,2 cm, 2 mm sopra il limite nominale del volume di passaggio. La geometria visiva dell'arco lascia spazio. La grata in scena deve conservare il trattamento di mesh visiva previsto da #118. Nessun cambiamento ai volumi di gioco.

### Kael in movimento

Il riquadro inferiore dei video sovrappone alla pianta del battente una sagoma circolare in prossimità del varco. Il bianco indica il perno. Il rosso segnala un'intersezione già avvenuta in quella prova. La sagoma rappresenta la capsula di riferimento, raggio 42 cm e semialtezza 96 cm. Il centro avanza diritto appena scatta il segnale. La velocità è costante a scopo di confronto. L'intervallo intero dura 2,20 s, di cui 1,80 s dopo il segnale.

| Partenza sull'asse | Velocità | Primo campione con sovrapposizione sulla mesh | Margine minimo rispetto al rettangolo che contiene la grata, se libero |
|---:|---:|---:|---:|
| 0,55 m | 400 cm/s | f24,5 | — |
| 2,50 m | 400 cm/s | f62 | — |
| 3,50 m | 400 cm/s | Nessuno | 12,776 cm |
| 3,50 m | 650 cm/s | f55 | — |
| 4,45 m | 650 cm/s | f67,75 | — |
| 6 m | 650 cm/s | Nessuno | 12,336 cm |

Le [54 prove](proof/checks.json) incrociano 3 scarti laterali, 6 distanze e 3 velocità. Il caso a 850 cm/s è una prova limite a velocità costante, senza simulare la schivata. In 15 casi la capsula resta fuori dal rettangolo. In 39 casi almeno una delle 37 sfere inserite lungo l'asse della capsula raggiunge la superficie triangolata del battente. Questa seconda misura conferma una sovrapposizione visiva. Il primo campione positivo può essere successivo al primo contatto reale. Le prove coprono le traiettorie indicate su piano libero, senza pareti dinamiche, camera, arma o mesh del giocatore.

## Passaggio di consegne

- **Sviluppo** · Concordare prima dell'export la disponibilità dell'evento, il trattamento del pivot e la possibilità di conservare la scomparsa istantanea quando la traiettoria è incerta, in ripristino o se Kael arriva prima della battuta. Il comportamento non deve imporre attese o spostamenti al giocatore. La soluzione per interrompere la rotazione resta da verificare.
- **Qualità** · Confrontare l'apertura a 1× e 1/3× nelle due viste, l'inerzia a f84 e la lettura del varco prima del passaggio. La registrazione di Rattoppo non è disponibile.
- **Brendon** · Dopo il collaudo corrente, concordare formato e trasformazione locale del pezzo. Verificare aggancio, scala, perno, collisione esistente, ombre, ripasso, camera ed evento di uscita nella copia UE 5.9.0. Export di gioco, import e partita **NON ESEGUITI**. Nessun merge richiesto.

## Riproduzione

In una copia di prova, da questa cartella e con WORK impostato a una directory esterna vuota. Controllare le impronte prima di rigenerare. Blender può produrre file diversi a parità di pose. Gli input appartengono alla preview indicata nel manifest. Rispettare i [diritti del progetto](../../COPYRIGHT.md).

~~~sh
sha256sum -c SHA256SUMS
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:ContentSource/ReviewGrate/Grate.glb > "$WORK/Grate.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:ContentSource/FirstDescent/SM_Descent_Catacombs.glb > "$WORK/Shell.glb"
blender -t 4 -b --python-exit-code 1 -P motion.py -- "$WORK"
blender -t 4 -b --python-exit-code 1 -P verify.py -- "$WORK"
blender -t 4 -b --python-exit-code 1 -P review.py -- "$WORK"
python -B review.py "$WORK"
~~~

Linux Cloud, Blender 4.3.2, Cycles CPU, fino a sei campioni per pixel. Python 3.12, NumPy 2.3.5, Pillow 13, oidn 0.2.1 (Open Image Denoise 1.4.3), Open Sans e FFmpeg/libx264. Riduzione del rumore sui singoli render, con possibile attenuazione dei dettagli fini. Il test geometrico precede il filtro. Entrambe le camere sono fisse, distanza longitudinale di 7,95 m per l'incontro e 3,69 m nella vista di tre quarti. Sono viste di studio della sala. Ogni video mostra una posa ogni due frame della timeline a 60 Hz, poi le stesse pose ripetute tre volte ciascuna.
