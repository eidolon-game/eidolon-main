# Kael · dal passo allo stacco

[Ravvicinata](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Blender](Pivot.blend) · [Misure](proof/checks.json) · [Ticket #211](https://github.com/eidolon-game/eidolon-main/issues/211)

![Frenata sul sinistro, svolta in due appoggi e assorbimento del salto su R02](proof/contact.jpg)

Le due viste confrontano la stessa traiettoria su Kael R02, prima a velocità normale, poi a un terzo. Ogni cerchio resta dov'era la suola al primo fotogramma intero del contatto rilevato. Turchese a sinistra, ambra a destra. La curva mostra la quota del bacino rispetto al piano, un indicatore del carico. Non abbiamo misurato le forze.

**A** ricostruisce [UpdateKaelBody](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L210-L221) sul pilota pubblico. Walk da 5 cm/s, frequenza limitata a 0,35–2×, Idle sotto soglia. Con la rotazione dell'attore i due piedi descrivono un arco sul pavimento. In volo il corpo mantiene Idle. **B** conserva gambe e braccia sullo stesso rig da 17 ossa. Allinea le gambe di Walk alle impronte con IK analitica e conserva il moto del busto. La testa anticipa il cambio di fronte. La svolta sul posto avviene in due passi. Il salto riusa [#151](https://github.com/eidolon-game/eidolon-main/pull/151). Nessuna nuova clip scritta nel master.

| F a 60 Hz | Cosa osservare in B |
|---|---|
| 0–120 | Due cicli consecutivi a 87,2 cm/s. Distanza complessiva 174,4 cm. |
| 120–150 | Frenata di 21,8 cm in 0,50 s sul sinistro. Il destro arriva a f147 e riceve il peso. |
| 151–200 | Rotazione esterna di 90° verso sinistra. Il destro regge mentre il sinistro si apre a f155–177. Il bacino scende a 85,3 cm e passa sul sinistro prima che il destro si alzi a f180. |
| 210 · 3,50 s | Input di salto valido e inizio del moto verticale coincidono nell'ipotesi di studio. Nessuna attesa per i 15 frame iniziali di carico di #151. Raccordo nei primi 9 frame di volo, con azione letta dal suo stacco. |
| 271,25 · 4,52 s | Primo campione a terra a 240 Hz. La traiettoria ideale incontra il piano a f271,2245. L'arrivo corrisponde a f76 di #151. Assorbimento a 71,64 cm a f277, prima posa di Idle da f302. |

La traiettoria di studio è esterna al .blend, con velocità verticale iniziale 5 m/s, gravità 9,8 m/s², dislivello nullo, quota massima dell'attore 1,276 m. Nella sorgente sul posto la rotazione locale dei piedi compensa quella esterna. Riprodurre il tragitto completo con la funzione path del generatore o guardare i video.

## Verifiche fuori motore

Riapertura del .blend, import indipendente dei due GLB, confronto delle pose di riposo e riassegnazione di B. Nessuna chiave di scala o su Root. Scarto massimo matriciale a 120 Hz di 0,00000072 arrotondato per eccesso. Tra i due cicli di cammino inferiore a 0,0000004. Controllo a 240 Hz su 97 vertici per suola dopo spostamento e rotazione nel mondo. Per ogni vertice si misura lo scarto orizzontale dall'inizio di ogni intervallo continuo entro 2 mm dal piano.

| Riscontro | A | B |
|---|---:|---:|
| Deriva massima XY, sequenza completa | 337,131 mm | 0,236 mm |
| Quota minima delle suole | −0,5652 mm | −0,5335 mm |

Solo negli appoggi previsti per la svolta, considerando ogni vertice della pianta dall'inizio alla fine della finestra, la deriva massima vale 0,047 mm sul sinistro (f120–155), 0,029 sul destro (f147–180), 0,030 sul sinistro (f177–210) e 0,003 sul destro (f200–210), arrotondata per eccesso. Controllo BVH a 60 Hz tra stivali e tra polsini e centro della camicia, più mani rispetto alle zone selezionate di pantaloni e cuoio in B. Nessuna intersezione rilevata nei gruppi provati. Restano da verificare gli altri strati, le dita rigide e il terreno reale.

## Decisioni rimaste aperte

Sviluppo, confermare prima dell'export la velocità effettiva, la rotazione comandata dall'attore e la possibilità di interrompere il passo e la svolta sul primo input valido. Il recupero si deve adattare al comando successivo. Lo stacco e il contatto devono seguire lo stato fisico osservato. La prova copre il salto alla fine della svolta. Restano aperti il salto a metà passo, le svolte interrotte, i dislivelli e la latenza effettiva.

A Qualità, controllare cambio d'appoggio e rapidità del movimento delle braccia all'ingresso del salto a 1×. Il filmato di Rattoppo non è disponibile per un confronto diretto. A Brendon, dopo il collaudo corrente, formato, assi, bind R03Fit, temporizzazione, aggancio e vista in gioco. Export di gioco, import e prova in UE 5.9.0 non eseguiti.

## Riproduzione

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy 2.3.5, ModernGL 5.13 EGL, Pillow 13, Open Sans e FFmpeg/libx264. Il visualizzatore di [#208](https://github.com/eidolon-game/eidolon-main/pull/208) applica le matrici di Blender ai triangoli pesati di R02 con materiali semplificati. Camera posteriore a 3,50 m, offset 45 cm, quota 1,56 m, campo verticale equivalente a 90° orizzontali su 16:9 e ritaglio laterale. Angolo fisso per osservare la rotazione. La camera segue il 61% dello spostamento verticale, l’86% nella vista vicina. Video a 30 fps, lettura dei tempi sulla timeline a 60 Hz.

Da una copia di prova di questa directory, impostare WORK a una cartella esterna vuota, con [Kael.glb](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella directory superiore. Rispettare le [licenze del pilota](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Servono gli oggetti Git delle due PR. Controllare le impronte prima di rigenerare. Blender può scrivere byte diversi a parità di pose. La copia con il corpo completo resta locale.

~~~sh
sha256sum -c SHA256SUMS
git show 2ad887bb0bdf1381e02682185f36e83bc6752758:ContentSource/KaelJump/A_Kael_Jump.glb > "$WORK/jump.glb"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$WORK/../Kael.glb" "$WORK/jump.glb" "$WORK"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$WORK/../Kael.glb" "$WORK/jump.glb" "$WORK"
python -B review.py "$WORK"
~~~
