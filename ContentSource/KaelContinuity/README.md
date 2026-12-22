# Kael · corsa, arresto, schivata e recupero

[Video ravvicinato](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Blender](Kael.blend) · [Misure](proof/checks.json) · [Coda](queue.md) · [Ticket #207](https://github.com/eidolon-game/eidolon-main/issues/207)

![Appoggi e quote del bacino in sei pose di Kael R02](proof/contact.jpg)

**Studio fuori motore.** A e B usano lo stesso R02, la stessa traiettoria, illuminazione, proiezione e tempo. Ogni video mostra la sequenza a 1× e poi a un terzo. Il cerchio turchese rimane sul terreno dove si è appoggiato il piede sinistro, quello ambra indica il destro. Ogni anello è centrato sulla suola al primo fotogramma intero del contatto rilevato. Le misure usano i vertici in 3D. La linea sotto B segue la quota del bacino, indicatore del trasferimento del peso. Non è una misura delle forze o del centro di massa fisico.

- **A** applica su R02 la regola di [UpdateKaelBody](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L210-L221). Da 5 cm/s usa Walk con frequenza limitata a 0,35–2×, altrimenti Idle. Riparte dalla prima chiave quando cambia stato. È una ricostruzione campionata a 240 Hz, senza acquisizioni da R03Fit o da Unreal.
- **B** è una sola azione locale con due cicli consecutivi di 36 fotogrammi, a 400 cm/s. Distanza per ciclo 2,40 m. Le gambe usano IK analitica con basculamento fra tallone e punta per evitare scivolamento. Bacino e spalle controruotano. A f120 l'arco delle braccia si allarga per liberare i pantaloni. Le dita sono solidali alla mano, limite visibile del rig. Nessun osso nuovo, cambio di scala o vincolo persistente.

| Fotogramma da zero, 60 fps | Osservazione su B | Comandi e limiti |
|---|---|---|
| 0–72 | Sinistro a f0 e f36, destro a f18 e f54. Il bacino assorbe da 83,4 a 78,2 cm, risale a 88,1 cm. | Velocità ordinaria del personaggio. Sprint escluso. |
| 72–100 | Il sinistro frena sulla stessa impronta. Bacino a 70,1 cm a f81. Destro a terra da f85, carico spostato a destra. | Arresto simulato in 0,20 s. Il caricamento finale è parte di questa fermata preparata. Non deve introdurre attesa dopo Q. |
| 102 · 1,70 s | Il destro spinge. Schivata in avanti, senza input direzionale. | Q valido e impulso allo stesso istante. Nessun blocco generale aggiunto. Traslazione esterna 850 cm/s e componente iniziale verticale 100 cm/s. |
| 114,245–122 | Primo contatto sul sinistro a circa 1,904 s, bacino a 62,8 cm a f118. | Volo ideale su piano, gravità 9,8 m/s². Contatto reale da rilevare. |
| 120 · 2,00 s | Il busto è ancora basso. Il destro arriva a f125. | A +300 ms può tornare disponibile **una nuova Q** se a terra, vivo, fuori parata e con almeno 25 stamina. Il codice non attende la fine della posa per il movimento ordinario. La latenza e il primo tick utile richiedono UE. |
| 142–168 | Sinistro a f142, destro a f155. Da f162 posa iniziale di Idle. | Arresto dopo il volo con velocità quadratica fino a zero in 0,25 s. Uscita anticipata e cambio direzione da provare. |

## Cosa passa in studio

[Verifica](verify.py) riapre il sorgente, importa R02 da zero, confronta le 17 matrici di riposo e riassegna l'azione. Controlla la posa ogni mezzo fotogramma e valuta 97 vertici bassi per stivale ogni quarto. Root invariata. Scarto massimo delle matrici al ricaricamento 0, fra i due cicli inferiore a 0,000001. Raccordo con la prima posa Idle entro 0,001 mm sulle origini delle ossa.

| Metrica misurata sul piano libero | A | B |
|---|---:|---:|
| Massima deriva XY dello stesso vertice mentre resta sotto 2 mm, intera sequenza | 579,177 mm | 1,911 mm |
| Stessa misura durante i primi due cicli | 579,177 mm | 0,692 mm |
| Quota minima della suola | −0,543 mm | −0,473 mm |

Per ogni intervallo di appoggio programmato, il test distinto in `plants` confronta il punto più basso con la posizione dello stesso vertice a pianta distesa. Massimo 0,243 mm arrotondato per eccesso. La misura entro 2 mm include anche i bordi dello stacco e del rientro. Il leggero affondamento fra chiavi resta visibile nei dati.

BVH sulle superfici deformate. Nessuna intersezione rilevata tra i due stivali e tra polsini e centro della camicia a 60 Hz, né tra mani e zone selezionate di pantaloni, cuoio, cintura e spalline di B a 120 Hz. Le selezioni sono definite in posa di riposo nel verificatore. Restano da controllare gli altri strati, le dita, gli ostacoli e i raccordi dinamici.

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
