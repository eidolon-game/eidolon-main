# Kael R02 · dalla corsa allo sprint e ritorno

[Vista ravvicinata](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Sei pose](proof/contact.jpg) · [Misure](proof/checks.json) · [Manifest](manifest.json) · [Ticket #229](https://github.com/eidolon-game/eidolon-main/issues/229)

Guardare la punta sinistra tra F105 e F113, poi il destro a F120. L'anello a terra rimane dove si trovava il centro della suola al primo fotogramma intero di contatto. Il colore indica il lato. Il grafico segue il bacino di B e le barre indicano quando una suola scende sotto i 2 mm dal piano. Le due metà di ogni ripresa condividono modello, camera, orologio e traiettoria. Da 0 a 4,5 s si vede il gesto a velocità normale. Da 4,5 a 18 s si rivede lo stesso gesto a un terzo della velocità.

![Carico, spinta e stacco in B](proof/contact.jpg)

## Revisione 2

[Riserva](https://github.com/eidolon-game/eidolon-main/issues/229#issuecomment-7969387498) · [Prima versione](https://github.com/eidolon-game/eidolon-main/tree/fb29a62a77e339b7d7ddef56f26a78636e98e965/ContentSource/KaelSprint) · [Corsa di riferimento](https://github.com/eidolon-game/eidolon-main/tree/3a5be88daa39874aa0e137aac2926f11a76a337c/ContentSource/KaelContinuity)

La corsa ordinaria prima e dopo lo sprint ora coincide con quella della seconda revisione di #208. Anche il passaggio dal recupero con W di #232 a Shift usa lo stesso ciclo. Nel tratto condiviso, il confronto in locale a 960 Hz sullo stesso R02 segue 1 153 pose in due cicli, compresa la chiusura. Si confrontano F0–72 di #208, F146–218 di #232, F0–72 e F198–270 di questa azione. Lo scarto massimo fra le suole a fase uguale passa da 7,224 mm a zero. La differenza precedente era sul destro in volo a F11,25. Lungo la frenata da 650 a 400 cm/s la deriva massima del sinistro durante l’appoggio passa da 1,173 a 0,544 mm, sempre a 960 Hz. Lo scarto tra due pose e la deriva durante un contatto sono due misure distinte.

In entrambe le riprese «Deriva max» mostra la misura a 240 Hz per tutto il tratto evidenziato, compresi gli istanti successivi a quello in campo. Serve a confrontare le cinque fasi a pari campionamento. Nel controllo a 960 Hz emergono anche i piccoli spostamenti tra due chiavi.

## Leggere il movimento

A riproduce su R02 il criterio della [preview integrata](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L210-L223). La velocità divisa per 87,2 cm/s è limitata a 2×, quindi la stessa Walk scorre al massimo per tutto il percorso. B parte dalla corsa di [#208](https://github.com/eidolon-game/eidolon-main/pull/208). All'aumentare della velocità il busto si inclina, si alza il tallone in recupero, il braccio opposto accompagna il ginocchio e il piede passa dall'ingresso di tallone a quello di avampiede.

| F a 60 Hz | Evento e peso | Distanza cumulata a fine tratto |
|---|---|---:|
| 0–72 | Due cicli a 400 cm/s. Un passo ogni 18 fotogrammi, 11 di appoggio | 4,800 m |
| 72–105 | Shift sul sinistro. Il destro prende il carico a F89,25. La testa rimane orientata avanti | 7,6875 m |
| 105–165 | Due cicli a 650 cm/s. Un passo ogni 15 fotogrammi, 7,5 di appoggio | 14,1875 m |
| 165–198 | Rilascio sul sinistro, il torace si rialza. Il destro riprende il peso a F180,75 | 17,075 m |
| 198–270 | Due cicli ordinari. F270 chiude il raccordo, escluso dai video | 21,875 m |

A F105 il sinistro si pianta. A F108 il bacino si trova 2,47 cm verso sinistra rispetto al centro del rig. Scende fino a 78,605 cm a F108,25. La spinta termina a F112,5, poi il bacino sale fino a 88,535 cm a F115,5 e passa verso destra. Il destro tocca a F120. Sono indicatori cinematici del trasferimento di peso. Il rig non misura forze né distribuzione della massa. Le dita mantengono la forma del pilota.

## Comandi e condizioni prima dell'export

La [configurazione](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.h#L40-L43) distingue 400 e 650 cm/s. [Shift sinistro o pressione dello stick sinistro](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L290-L291) comandano lo sprint. [Started](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L399-L423) alza il limite se Kael è vivo e fuori parata. Completed e Canceled ripristinano quello ordinario. [La parata interrompe lo sprint](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L580).

Le rampe di 33 fotogrammi sono un'ipotesi visiva. Per ciascuna rampa la frazione di velocità segue 3u² − 2u³. Lo spostamento è il suo integrale analitico. Nessuna finestra che trattenga il comando fino al prossimo passo. Qui Shift coincide con il sinistro per leggere la transizione. Manca la prova a fasi arbitrarie. Una differenza di velocità di 40 cm/s durante i 125 ms dell'appoggio produce già 5 cm di errore senza compensazione.

- Sviluppo deve confermare la traslazione esterna proposta per `anim.sprint`, le curve effettive, la fase delle transizioni, i marker di contatto e stacco, il rilascio a metà passo e le interruzioni per parata e altri stati.
- Qualità può confrontare a 1× il ritmo e il busto e rivedere a ⅓× l'impronta e il cambio di appoggio. Verificare anche che il gesto sia leggibile nella vista posteriore.
- Dopo il collaudo corrente, Brendon concorda formato, frequenza e compressione prima dell'export. Poi servono import, aggancio, confronto dalla camera di gioco e registrazione degli eventi effettivi in UE 5.9.0. Nessuna modifica a input, capsule, collisioni o combat. Nessun export di gioco o test Unreal eseguito.

## Controlli su R02

`Sprint.blend` contiene una sola azione `B_Kael_Sprint`, 67 curve locali, 17 ossa con nomi e matrici di riposo invariati. Nessuna chiave su Root o sulla scala. L'IK analitica delle due gambe mantiene le lunghezze e risolve il perno sul tallone o in punta. Il moto sul piano inizia 0,65 fotogrammi dopo lo stacco e finisce 0,55 fotogrammi prima della posa successiva. L’altezza e la rotazione della suola seguono il tempo originale. Quando l’ingresso avviene sul tallone, il perno si sposta dalla punta al tallone in volo. I quaternioni sono normalizzati con segno continuo. Le etichette dei marker conservano i tempi frazionari. La loro posizione sulla timeline di Blender è arrotondata al fotogramma intero.

`verify.py` riapre la sorgente, importa di nuovo R02 e riassegna l'azione. Misura a 240 Hz su 97 vertici per suola già deformati. Le matrici di posa differiscono di meno di 0,00000084 dopo la riassegnazione. Scarto inferiore a 0,00000072 nel confronto a 240 Hz dei tratti ordinari con la corsa iniziale di #208. I cicli ripetuti a regime e la giunzione tra F270 e F0 rimangono sotto 0,000001. La riapertura della scena completa con i 17 oggetti deformati ha ritrovato i vertici delle suole entro 0,0003 mm sulle 271 pose a 60 Hz. Il test riguarda la sorgente Blender.

| Massimo spostamento orizzontale di un punto della suola sotto 2 mm dal piano | A | B |
|---|---:|---:|
| Corsa iniziale e ritorno | 579,177 mm | 0,390 mm |
| Accelerazione | 1 089,215 mm | 0,382 mm |
| Sprint a regime | 1 214,593 mm | 0,322 mm |
| Rallentamento | 1 110,251 mm | 0,358 mm |

La misura riparte quando lo stesso vertice esce dalla fascia o cambia il tratto. Include il rotolamento in ingresso e uscita. La seconda misura confronta il punto più basso con la sua posizione a suola piana durante ogni appoggio programmato. In B lo scarto massimo è 0,0012 mm. Nessun incrocio rilevato tra stivali o tra polsini e centro della camicia a 60 Hz. Nessun incrocio in B tra le mani e le zone selezionate di panno, cuoio, pelle ingrassata e spalle a 120 Hz. Restano fuori dal controllo le altre coppie e gli istanti fra campioni.

### Orlo e stivale

Prova distinta, sulla stessa azione. Si selezionano i triangoli con centro fra 28 e 45 cm dal suolo in riposo su Panno, Cuoio e Pelle ingrassata. Per le due parti dello stivale si escludono le facce con componente verticale della normale unitaria di valore assoluto pari o superiore a 0,75. Su R02, il pilota nei video, l’orlo interseca lo stivale in 271 fotogrammi su 271. Nel controllo locale su R03Fit nessun incrocio rilevato fra le stesse zone in queste pose. I 2 161 campioni a 480 Hz coincidono per matrici e punti delle suole fra i due modelli. La verifica di vestibilità e la scelta del corpo rimangono ad Asset 3D e Brendon. Nessuna modifica alle mesh.

## Rischio di ricampionamento

Una copia temporanea dell'azione conserva soltanto una chiave ogni 2, 4 o 8 campioni. Blender interpola linearmente le componenti delle curve locali. La verifica ricampiona la mesh a 240 Hz e segue il vertice più basso scelto nella sorgente, anche se il piede ridotto perde il contatto. La colonna XY misura lo scostamento dalla sorgente allo stesso istante. Le altezze sono quelle del punto più basso della suola ridotta durante gli appoggi originari. Ogni campione perso corrisponde a un istante per un piede, non a un intero passo.

| Chiavi | Errore XY massimo | Altezza minima | Altezza massima | Campioni persi |
|---|---:|---:|---:|---:|
| 120 Hz | 0,494 mm | −0,901 mm | 4,253 mm | 3 |
| 60 Hz | 2,761 mm | −3,288 mm | 5,859 mm | 12 |
| 30 Hz | 23,867 mm | −10,747 mm | 13,523 mm | 33 |
| 60 Hz con protezione degli appoggi | 0,000 mm | −0,001 mm | 1,566 mm | 0 |

In quest'ultima prova soltanto il bacino e la catena coscia–tibia–piede del lato in appoggio conservano le chiavi a 240 Hz durante il contatto rilevato e per un campione ai due estremi. Restano 27 809 chiavi scalari su 72 427, senza appoggi persi o aggiunti nei campioni controllati. Si tratta di una prova in memoria, il sorgente conserva tutte le chiavi. Prima di adottarla occorre verificare anche i movimenti in volo e la capacità del formato di mantenere tempi non uniformi.

Il peggior scarto orizzontale a 30 Hz cade a F172,75 sul sinistro, appena dopo lo stacco programmato. A 60 Hz cade a F190,25 sul destro in uscita. Queste prove descrivono il diradamento delle chiavi in Blender. Vanno ripetute dopo l'import e la compressione con il formato scelto da Brendon. Non sono misure del frame rate del gioco.

## Ricostruzione

Usare una copia di lavoro dedicata. Il generatore riscrive la sorgente locale e le prove. Servono Blender 4.3.2 con NumPy e SciPy, Python con NumPy, Pillow e ModernGL, EGL, font Open Sans in `/usr/share/fonts/truetype/open-sans` e FFmpeg con libx264. Rendere disponibile il commit di #208 nel clone. Copiare il solo [pilota autorizzato R02](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) in una cartella esterna al repository come `Kael.glb`. Da `ContentSource/KaelSprint`, con `PILOT_DIR` impostata al percorso assoluto di quella cartella, eseguire

```sh
sha256sum -c SHA256SUMS
WORK="$(mktemp -d "${PILOT_DIR}/sprint.XXXXXXXX")"
BASE=3a5be88daa39874aa0e137aac2926f11a76a337c
git show "$BASE:ContentSource/KaelContinuity/Kael.blend" > "$WORK/Kael.blend"
git show "$BASE:ContentSource/KaelContinuity/review.py" > "$WORK/stage.py"
blender -t 4 -b --python-exit-code 1 -P motion.py -- "$PILOT_DIR/Kael.glb" "$WORK"
blender -t 4 -b --python-exit-code 1 -P verify.py -- "$PILOT_DIR/Kael.glb" "$WORK"
python -B review.py "$WORK"
```

La scena completa `Sprint_R02.blend` rimane in WORK per ispezione interna. Le impronte iniziali identificano questa consegna. Una nuova serializzazione Blender o codifica video può produrre byte differenti. Il file di controllo verifica le trasformazioni e i contatti. L'opzione `--compose` prima di WORK riusa i fotogrammi già prodotti.

Le riprese usano i triangoli e le texture originali del pilota, le matrici valutate da Blender e il disegno OpenGL di #208. La camera posteriore è a 3,50 m orizzontali, la seconda vede il profilo da tre quarti. Materiali e illuminazione sono di studio. Il filmato di Rattoppo nella chat “Create animated zombie assets” non era accessibile per un confronto diretto.
