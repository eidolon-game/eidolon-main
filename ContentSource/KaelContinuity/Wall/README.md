# Kael e parete · prima anomalia

[Camera di studio](proof/game.mp4) · [Mano sinistra](proof/close.mp4) · [Pose](studio.blend) · [Misure](proof/checks.json) · [Registro #207](https://github.com/eidolon-game/eidolon-main/issues/207)

![Gesto libero e appoggio sulla pietra](proof/contact.jpg)

Studio Blender del gesto di ch_02_sc_002 secondo #111 e #113. A trattiene gli angoli del braccio rispetto al torace. È una prova di controllo costruita per questo gesto. B assorbe la discesa su entrambe le gambe, anticipa col gomito, distribuisce la rotazione sull'avambraccio e mantiene il palmo sulla pietra mentre le spalle si muovono. Il pollice resta aperto. Il peso torna sui piedi prima del distacco. Nessuna variazione al pilota o alle azioni di corsa.

A 30 fps, dolore F0–119, spazio per la voce F120–209 e recupero F210–330. Appoggio F53–243. I due filmati mostrano la stessa esecuzione a 1× e ⅓× da 3,50 m, 35°, e in dettaglio. Inquadratura ricostruita, illuminazione di studio, lastricato di riferimento. Il numero in sovrimpressione è la distanza firmata dal piano nominale. Il controllo dei triangoli usa la pietra effettiva.

## Risultati e limiti

Su 661 campioni a 60 Hz per azione, 416 con intersezione mano–parete in A, zero in B. Deriva massima della regione palmare da 143,62 a 0,001 mm. Distanza minima mano–pietra durante la tenuta campionata a 30 Hz tra 0,252 e 0,254 mm su tutte le B. Deriva delle 194 posizioni delle suole sotto 0,001 mm. Rientro alla posa iniziale di studio con separazione finale oltre 57 cm.

- A_Spalla e B_Appoggio sono a 80 cm, 0°. B_Vicino richiede 77 cm e −5°, B_Lato 78 cm e +5°. Le ultime due azioni sono in spazio locale. Per confrontarle alla stessa pietra applicare ai vertici di Kael la rotazione opposta e la traslazione Y pari alla distanza meno 80 cm, come in verify.py. Il set salvato mostra la posa centrale.
- B_Uscita simula la richiesta anticipata a F120. Prima interpola il peso e il torace, poi risolve articolazioni e appoggi. Ultimo fotogramma vincolato F137. I marker in scena descrivono il percorso intero.
- Si richiedono zero intersezioni fra i triangoli selezionati, meno di 0,5 mm di luce per evitare una separazione visibile nel dettaglio, meno di 0,1 mm di deriva per distinguere una perdita di presa dal rumore e stare sotto la soglia d'appoggio di 2 mm. Errore massimo ammesso per riapertura e rientro di 5e-6 sulle matrici, compatibile con le trasformazioni in singola precisione.
- Nessun incrocio sulle 103 coppie selezionate in UpperBody per la B centrale a 30 Hz. Restano fuori l'orlo contro lo stivale già segnalato, le altre coppie, gli intervalli fra campioni e le distanze non provate. La pelle è quella del pilota R02.

L'ancoraggio proposto da #113 nel riquadro di 12 cm sulla parete e la posa di partenza di Kael richiedono conferma di Regia e Sviluppo. Il raggio di attivazione da solo non garantisce la portata del braccio. Restano da definire il passaggio dalla locomozione alla posa, la gestione dei comandi, la conferma, il mancato aggancio e il divieto di ripetizione dopo C4. Nessuna voce, modifica alla progressione o esportazione. Import, collisioni reali, camera e recupero del controllo a 30 e 60 fps in UE da verificare con Brendon.

## Riproduzione

Controllare le impronte prima di rigenerare in una copia della bozza #208. Servono anche le revisioni Git #113 e #214 specificate sotto. Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente. Mettere nella cartella superiore [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) rispettando le licenze del pilota.

```bash
sha256sum -c SHA256SUMS
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Parete.glb > "$W/Wall.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
cp ../review.py "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```

studio.blend contiene la parete e le cinque azioni sul rig a 47 ossa. Il file Parete_R02.blend generato in W include la pelle e i materiali. Rendere visibile Kael per modificare le azioni. La serializzazione può variare, confrontare le matrici riaperte.
