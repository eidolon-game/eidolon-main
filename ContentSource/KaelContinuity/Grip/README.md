# Kael e spada da recluta · presa reversibile

[Camera di studio](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Sorgente](studio.blend) · [Controlli](proof/checks.json) · [Modello #115](https://github.com/eidolon-game/eidolon-main/pull/115)

![Avvicinamento, presa della mano destra, sollevamento e rilascio](proof/contact.jpg)

La mano di Kael R02 raggiunge l'impugnatura di Valdris 02, chiude le dita dal mignolo verso l'indice, oppone il pollice, solleva la lama e la riporta alla stessa posizione prima del distacco. La posizione di consegna è un sostegno virtuale fisso di studio. Non rappresenta una meccanica di raccolta, un fodero o un attacco. La spada è in scala originale, asse lungo +Z in Blender. Modello e pivot restano invariati.

A mantiene le dita della posa di rientro di #208 F162. B aggiorna le 15 articolazioni di destra mentre il gomito e il polso seguono lo stesso percorso di A. La chiusura è calibrata sulla geometria del cuoio e sulla ghiera inferiore. Le gambe sono ferme. F0–16 arrivo, F16–30 chiusura, F30–80 presa sotto carico con massimo sollevamento intorno a F54, F80–92 riapertura, F92–108 separazione. Entrambi i video mostrano la coppia centrale a 30 fps, 1× e ⅓×. Camera a spalla ricostruita a 3,50 m, dettaglio mobile sul cuoio. Luce e materiali semplificati, colori vertice del bronzo esclusi nel confronto.

## Verifiche

- 217 campioni a 60 Hz per azione. Sullo stesso percorso, 187 campioni con intersezione fra mano e cuoio in A, zero in B. Per ogni B, zero intersezioni BVH dei dodici pezzi con i gruppi selezionati di mani, polsino destro, volto, tronco e abiti. Nelle 103 coppie di autocontatto di UpperBody nessun incrocio sulla B principale a 30 Hz. Restano esclusi orlo contro stivale, parti non selezionate e intervalli fra campioni.
- Tre prese complete. B_Presa centrale, B_Vicino sposta di +24 mm in Y e −5° in yaw, B_Lontano di −24 mm e +5°. Le distanze minime dai vertici di ciascun dito alla superficie della presa a F30, F54 e F80 sono fra 0,43 e 0,58 mm. Limiti di 1 mm per le dita e 2 mm per la regione palmare, per una presa visiva ravvicinata senza compenetrazione né simulazione dei tessuti molli. La tenuta segue il polso entro 0,0011 mm. Richiesti meno di 0,1 mm di deriva dell'origine relativa e 1e-5 sulle rotazioni per rilevare perdite del vincolo.
- B_Interrotto rilascia da F22 senza sollevare la spada. B_Mancato si arresta 77 mm prima del centro richiesto e mantiene più di 20 mm di distanza dai vertici della mano ai cinque campioni della presa. In entrambi i casi drift_mm registra lo **spostamento libero** nella finestra nominale, senza presa. Punta ferma e rientro alla posa iniziale. Il test richiede oltre 40 mm di separazione dalla presa ai due estremi.
- La riapertura delle matrici B coincide con la copia completa, limite 5e-6 per la precisione singola. Ogni mezzo fotogramma il polso si sposta al massimo di 8,48 mm e la punta di 16,41 mm nelle B. Le soglie 12 e 65 mm sono allarmi per salti di posizione, rispettivamente circa un terzo del diametro della presa e 4° sulla lunghezza della lama. Non garantiscono da sole la naturalezza.

## Riapertura e ripetizione

studio.blend contiene la spada e il rig a 47 ossa. Selezionare sull'armatura e sull'oggetto Valdris la stessa variante, per esempio B_Interrotto e Spada_B_Interrotto. Nella copia completa Presa_R02.blend rendere visibile l'armatura per modificare le curve. Il file completo si ricrea fuori dalla PR con il [pilota autorizzato di #88](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nel rispetto delle sue licenze.

Usare una copia di #208 con UpperBody e Wall, Blender 4.3.2 Linux con NumPy e SciPy, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente con Kael.glb nella cartella superiore. Verificare le impronte prima di rigenerare. La serializzazione di Blender può cambiare.

```bash
sha256sum -c SHA256SUMS
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/../Sword.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
cp ../review.py "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```

Con Sviluppo e Brendon rimangono le decisioni in #114 e #91 su identità, socket, orientamento, rig, formato e compressione, poi prova UE a 30 e 60 fps. Nessuna assegnazione implicita a equipment_sword_t1. Non è stato eseguito alcun export di gioco o collaudo di combattimento.
