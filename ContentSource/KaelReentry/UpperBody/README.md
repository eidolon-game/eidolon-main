# Ripartenza su W · continuità con le mani di #208

[Camera di studio a 3,50 m](proof/game.mp4) · [Gomito e mano](proof/close.mp4) · [Quattro pose](proof/contact.jpg) · [Misure](proof/checks.json) · [Ticket #231](https://github.com/eidolon-game/eidolon-main/issues/231)

Aprire [studio.blend](studio.blend) sul fotogramma 120. Il file Git conserva il rig con le azioni. La ricostruzione locale aggiunge il pilota completo. In entrambe le versioni W arriva a F120. In A si passa direttamente dalle nuove braccia di #208 alla precedente B di #232 con dita solidali. È un taglio di confronto costruito in studio. A F121 si percepisce l'apertura brusca. B accompagna il passaggio dalle spalle alle mani, conservando l'apertura dopo l'atterraggio. Raccordo quintico lungo 11–16 frame con rotazioni sul ramo breve. Destro a F128, corsa ciclica da F146. Video F96–181 a 60 Hz, poi a un terzo. Luci semplificate, camera ricostruita. Per la parte comune precedente usare #208.

Su 1.745 pose a 480 Hz, 30.555 chiavi inferiori identiche a #232, nessuna variazione aggiuntiva sui 97 vertici per suola. Per la deriva propria di 0,521 mm vedere [misura originale](../proof/checks.json). Tolleranza di riaggancio 0,000005 per coefficiente e 0,001 mm sulle suole, per l'arrotondamento delle matrici float dopo normalizzazione. Sul tratto F118–148 il salto massimo di polso fra campioni passa da 69,20 a 10,57 mm. A 60 Hz la seconda differenza massima passa da 152,44 a 28,04 mm. Il confronto misura variazioni di velocità alla stessa frequenza. Nessuna intersezione nelle 103 coppie selezionate di B a 120 Hz. Non include ogni triangolo. Rimane il difetto orlo/stivale di R02.

B_Ripartenza_47 richiede le dita e i pesi di #208. Ripartenza_17 conserva i canali del pilota senza articolazione delle dita. Comando, distanze e accelerazione sono quelli simulati di #232. Nessun movimento estratto dalla radice. Rilascio, muro, cambio direzione e altra Q richiedono la traccia del movimento effettivo. Stato verificato in Blender limitato alla ripartenza diritta. Prima di esportare attendere conferma di scheletro, assi, formato, marker, frequenza e compressione con Sviluppo e Brendon. Import e gameplay UE 5.9.0 a 30 e 60 fps non eseguiti.

## Riproduzione

Linux, Blender 4.3.2 con SciPy, Python 3.12 con NumPy, SciPy, Pillow e ModernGL EGL, FFmpeg e Open Sans. Usare una copia di lavoro. U indica il percorso assoluto di ContentSource/KaelContinuity/UpperBody a a8f984820c2a9675ed7ae90acf84baf57bdd5d92 (#208), inclusa la cartella superiore. P indica [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot), W una cartella vuota esterna. Si può saltare build.py per controllare i byte pubblicati. Blender può serializzare diversamente le stesse pose.

~~~bash
sha256sum -c SHA256SUMS
cp "$U/../motion.py" "$W/reference.py"
cp "$U/../Kael.blend" "$W/Kael.blend"
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- "$P" "$U" "$W"
blender -b -t 4 --factory-startup --python-exit-code 1 -P verify.py -- "$P" "$U" "$W"
python -B review.py "$P" "$U" "$W"
~~~

Aprire Kael_W_R02.blend in W per la copia con materiali. [Diritti](../../../COPYRIGHT.md) e licenze del pilota #88.
