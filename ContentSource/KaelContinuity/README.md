# Kael · corsa, arresto, schivata e recupero

[Video ravvicinato](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Blender](Kael.blend) · [Misure](proof/checks.json) · [Coda](queue.md) · [Ticket #207](https://github.com/eidolon-game/eidolon-main/issues/207)

![Appoggi e quote del bacino in sei pose di Kael R02](proof/contact.jpg)

**Revisione 2 · studio fuori motore.** A e B usano lo stesso R02, la stessa traiettoria, illuminazione, proiezione e tempo. Ogni video mostra la sequenza a 1× e poi a un terzo. Il cerchio turchese rimane sul terreno dove si è appoggiato il piede sinistro, quello ambra indica il destro. Ogni anello è centrato sulla suola al primo fotogramma intero del contatto rilevato. In basso a destra un cerchio pieno indica che il minimo della suola B è sotto 2 mm. «Deriva max» riporta per ciascuna versione il massimo spostamento orizzontale raggiunto fino a quel momento durante un appoggio. Le misure usano i vertici in 3D. La linea sotto B segue la quota del bacino, indicatore del trasferimento del peso. Non è una misura delle forze o del centro di massa fisico.

- **A** applica su R02 la regola di [UpdateKaelBody](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L210-L221). Da 5 cm/s usa Walk con frequenza limitata a 0,35–2×, altrimenti Idle. Riparte dalla prima chiave quando cambia stato. La scelta e la frequenza di A si aggiornano a 240 Hz come nella prima prova. Entrambe le versioni sono misurate a 480 Hz. Le immagini sono ricostruzioni su R02.
- **B** è una sola azione locale con due cicli consecutivi di 36 fotogrammi, a 400 cm/s. Distanza per ciclo 2,40 m. Le gambe usano IK analitica con basculamento fra tallone e punta per evitare scivolamento. Bacino e spalle controruotano. A f120 l'arco delle braccia si allarga per liberare i pantaloni. Le dita sono solidali alla mano, limite visibile del rig. Nessun osso nuovo, cambio di scala o vincolo persistente.

| Fotogramma da zero, 60 fps | Osservazione su B | Comandi e limiti |
|---|---|---|
| 0–72 | Sinistro a f0 e f36, destro a f18 e f54. Il bacino assorbe da 83,4 a 78,2 cm, risale a 88,1 cm. | Velocità ordinaria del personaggio. Sprint escluso. |
| 72–100 | Il sinistro frena sulla stessa impronta. Bacino a 70,1 cm a f81. Destro a terra da f85, carico spostato a destra. | Arresto simulato in 0,20 s. Il caricamento finale è parte di questa fermata preparata. Non deve introdurre attesa dopo Q. |
| 102 · 1,70 s | Il destro spinge. Schivata in avanti, senza input direzionale. | Q valido e impulso allo stesso istante. Nessun blocco generale aggiunto. Traslazione esterna 850 cm/s e componente iniziale verticale 100 cm/s. |
| 114,245–122 | Primo contatto sul sinistro a circa 1,904 s, bacino a 62,8 cm a f118. | Volo ideale su piano, gravità 9,8 m/s². Contatto reale da rilevare. |
| 120 · 2,00 s | Il busto è ancora basso. Il destro arriva a f125. | A +300 ms può tornare disponibile **una nuova Q** se a terra, vivo, fuori parata e con almeno 25 stamina. Il codice non attende la fine della posa per il movimento ordinario. Nel [test isolato del conto alla rovescia](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7964404758) la soglia cade a f120 a 60 Hz e a f122 a 30 Hz costanti. La latenza e il primo tick utile richiedono UE. |
| 142–168 | Sinistro a f142, destro a f155. Da f162 posa iniziale di Idle. | Arresto dopo il volo con velocità quadratica fino a zero in 0,25 s. Uscita anticipata e cambio direzione da provare. |

## Cosa passa in studio

[Verifica](verify.py) riapre il sorgente, importa R02 da zero, confronta le 17 matrici di riposo e riassegna l'azione. Su 1 345 istanti distanti 1/480 s controlla le pose e 97 vertici bassi per stivale. Root invariata. Scarto massimo delle matrici al ricaricamento e fra i due cicli pari a zero. Raccordo con la prima posa Idle entro 0,001 mm sulle origini delle ossa.

La revisione conserva l'altezza dell'arco del piede e ferma l'avanzamento orizzontale prima che il tallone scenda. Alla ripartenza la punta si solleva prima dello spostamento dell'impronta. Il passaggio dal perno di punta al tallone è progressivo in volo. Le rotazioni locali usano quaternioni unitari a segno continuo. L'azione mantiene 240 chiavi al secondo per canale. Nei 169 fotogrammi mostrati la traiettoria esterna, la quota del bacino di B e le matrici di A coincidono con la prima versione.

| Misura in millimetri a 480 Hz | A · Walk / Idle | [B precedente](https://github.com/eidolon-game/eidolon-main/tree/0c373f7dd3cca067172fe3ba43138d38cf60edf8/ContentSource/KaelContinuity) | B rivista |
|---|---:|---:|---:|
| Deriva XY massima dell'intera sequenza | 586,869 | 3,077 | 0,503 |
| Due cicli di corsa | 586,869 | 0,693 | 0,503 |
| Sinistro in frenata, da f72 | — | 2,059 | 0,364 |
| Destro prima di Q, da circa f85 | — | 2,852 | 0,247 |
| Sinistro in ricezione, da circa f114 | — | 2,277 | 0,452 |
| Ultimo appoggio destro, da f154,375 | — | 3,077 | 0,005 |
| Quota minima della suola | −0,565 | −0,473 | −0,364 |

Per ogni vertice il confronto parte dalla prima posizione di ciascun tratto continuo sotto 2 mm di quota. A e B non hanno gli stessi intervalli di appoggio. I valori iniziali a 240 Hz erano 579,177 mm per A e 1,911 mm per B. [Ripetere l'analisi a 480 Hz](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7968257328) include l'inizio di appoggi fra chiavi. Sulla revisione 2 una controprova a 960 Hz dà 0,520 mm di deriva massima. Il minimo della suola sinistra passa da +0,940 mm a f114,125 a −0,364 mm a f114,375. L'anello è visibile dal primo fotogramma intero f115.

Il test distinto in `plants` usa gli intervalli programmati. Confronta il punto più basso con la posizione dello stesso vertice a pianta distesa. Scarto massimo 0,1891 mm, sul sinistro all'arrivo. Nel tratto di frenata f72–100 è 0,0475 mm.

Nelle coppie BVH di [verify.py](verify.py) nessuna intersezione tra i due stivali o tra polsini e centro della camicia a 60 Hz. Nessuna tra mani e zone selezionate di pantaloni, cuoio, cintura e spalline di B a 120 Hz. Restano da controllare gli altri strati, le dita, gli ostacoli e i raccordi dinamici.

**Orlo e stivale** · Verifica separata locale con la stessa azione. Si selezionano i triangoli con centro tra 28 e 45 cm in riposo su Panno, Cuoio e Pelle ingrassata. Per gli ultimi due si mantengono le pareti con componente verticale della normale unitaria inferiore a 0,75 in valore assoluto. L'orlo interseca le pareti in 169 fotogrammi su 169 su R02 e in 0 su 169 su Fit. Le matrici delle ossa e i punti delle suole coincidono fra i modelli nei 1 345 campioni. Asset 3D conserva la gestione delle mesh. Fit rimane fuori dal repository.

**Prima di ridurre le chiavi** · Prova locale in Blender su copie temporanee con interpolazione lineare, conservando una chiave ogni quattro o otto. A 60 Hz la suola tocca −5,908 mm a f114,5. A 30 Hz raggiunge −17,235 mm a f115. A 60 Hz, mantenendo tutte le chiavi del bacino e della catena di ciascuna gamba durante il suo appoggio con mezzo fotogramma di margine per lato, il minimo è −0,364 mm e gli intervalli di contatto misurati a 480 Hz coincidono. Nessuna riduzione applicata al sorgente.

Le altre prove, comprese [#230](https://github.com/eidolon-game/eidolon-main/pull/230), [#232](https://github.com/eidolon-game/eidolon-main/pull/232) e [#238](https://github.com/eidolon-game/eidolon-main/pull/238), restano legate ai riferimenti originali. Per riprodurle usare gli SHA nei rispettivi manifest.

## Da concordare prima dell'export

Il [catalogo](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Content/AnimationContracts/catalog.json) prevede `authorized_montage` per la schivata. [Dodge](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L571-L579) applica già LaunchCharacter. Proposta a Sviluppo — mantenere la traiettoria della capsula, sincronizzare la frenata alla distanza reale, accettare Q da qualunque fase valida, interrompere il recupero su input e sconfitta. FootLeft, FootRight, contatto a terra e Recover sono segnali visivi. Nessun danno o tempo di invulnerabilità pilotato dalle chiavi. Se la traiettoria misurata cambia, rifare gli appoggi prima di usare la clip.

A Qualità il confronto ravvicinato e dalla spalla. Non ho accesso al filmato originale di Rattoppo. Ho seguito la [scheda di movimento](../../docs/studio/production/handoff/00-prova-movimento.md) per i criteri. Questa sequenza breve non copre il protocollo completo di 15 s. A Brendon, dopo il test in corso, formato, assi, bind R03Fit, reimport, assegnazione al personaggio e prova UE 5.9.0. Export di gioco, import e partita **non eseguiti**.

## Riproduzione

Usare il [pilota pubblico](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) e rispettare [le licenze](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Rig e azione nel sorgente Git. Il generatore salva anche una copia locale con il modello completo. In una copia di prova, da questa cartella, impostare PILOT al percorso assoluto di Kael.glb e WORK a una cartella di lavoro esterna già esistente. Per controllare la consegna intatta eseguire il primo comando prima di rigenerare. Blender può produrre file binari diversi a parità di pose.

~~~sh
sha256sum -c SHA256SUMS
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$PILOT" "$WORK"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$PILOT" "$WORK"
python -B review.py "$PILOT" "$WORK"
~~~

Blender 4.3.2 con NumPy e SciPy, Linux. Per i video Python 3.12, NumPy 2.3.5, ModernGL 5.13 con EGL, Pillow 13, Open Sans e FFmpeg/libx264. Il visualizzatore applica le matrici di Blender ai triangoli pesati di R02 con colori e texture di base originali. Luce di studio, ombre e materiali semplificati. Vista posteriore a 3,50 m, offset laterale 45 cm, quota 1,56 m, campo verticale ricavato da 90° orizzontali a 16:9, taglio laterale identico per A/B. Seconda vista laterale a tre quarti. I video sono prove fuori motore.
