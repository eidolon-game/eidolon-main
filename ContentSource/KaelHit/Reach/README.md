# Accorciare il morso vicino a Kael

[Da dietro](proof/game.mp4) · [Dente e stivale](proof/close.mp4) · [Sequenza](proof/contact.jpg) · [Dati](proof/checks.json) · [Decisione di prova](https://github.com/eidolon-game/eidolon-main/issues/209#issuecomment-7987199707) · [Ticket #235](https://github.com/eidolon-game/eidolon-main/issues/235)

A 130 cm il morso attraversava lo stivale. Il video mostra F64–172 a 60 Hz e a un terzo, con la stessa risposta non letale di #236 in entrambe le metà. In A si usa l'affondo #234. In B il torace riduce l'avanzamento da F82 a F94 e torna sulla curva originale fra F102 e F117. La correzione è locale, con raccordi quintici e compensazione delle sei zampe tramite cinematica inversa. Appoggi e orientamento delle estremità rimangono quelli della preparazione. Nessuna estensione oltre la portata. Kael riceve il colpo a F97, arretra il tallone, si separa e ritorna in appoggio. Dalla camera posteriore di studio a 3,50 m Kael copre il morso. Guardare il dettaglio per valutare la presa.

| Centri | Rotazione di Kael | Campioni con incrocio in A, F92–102 | In B | Minimo dente in B |
|---|---|---:|---:|---:|
| 125 cm | 0° | 58 | 0 | 0,019 mm |
| 130 cm | 0° | 49 | 0 | 0,019 mm |
| 135 cm | 0° | 36 | 0 | 0,019 mm |
| 140 cm | 0° | 0 | 0 | 0,019 mm |
| 130 cm | +12° | 51 | 0 | 0,284 mm |
| 130 cm | −12° | 55 | 0 | 0,284 mm |

Il minimo cade a F97. Verifica BVH su triangoli delle zone inferiori selezionate e distanza di 1.056 vertici dei denti, 480 Hz F92–102, 240 Hz durante il resto della correzione, 60 Hz altrove. La distanza viene campionata a 480 Hz F95–99 e ai frame interi adiacenti. Nessuna intersezione ammessa. Soglia 0,5 mm per il contatto, inferiore al millimetro e al dettaglio distinguibile da dietro. Matrici dei piedi a meno di 0,0001 per coefficiente dall'azione originale, ossia 0,1 mm sulle componenti in metri, sotto la soglia d'appoggio di 2 mm. Misura differenziale, non assoluta. Per ±12° la bisezione in build.py --calibrate stima 104,83 mm a F97. Si usano 105,2 mm per lasciare margine attorno al minimo. Nessuna interpolazione avallata per orientamenti intermedi o maggiori. Cambiando lato può cambiare anche lo stivale più vicino. La risposta di #236 è quella sul sinistro, da rivalutare prima di usare una ferita direzionale.

Con Q di #208 a F82 e Kael rivolto in uscita, distanza 140 cm al comando e 345,77 cm a F97. Le superfici inferiori restano separate di almeno 472 mm lungo Y a 240 Hz anche con affondo intero. Il test si ferma sullo Strisciante fermo, per la ripartenza vedere #240. I casi di interruzione, guardia, invulnerabilità, copertura e rientro verificano solo la selezione della risposta su esiti forniti. Nessun test del combat UE. La clip interrotta non va lasciata in riproduzione dopo Destroy. Rimangono difetto orlo/stivale R02, eventuali auto-intersezioni fuori campione, variazioni di yaw durante il contatto e comportamento visibile al tick a 30 Hz. Stato verificato in Blender limitato alle pose sopra. Servono riscontro Sviluppo sull'ampiezza e accordo con Brendon prima di esportare.

## Riproduzione

[studio.blend](studio.blend) conserva Strisciante e armatura Kael, con B_130_+0 assegnata. Mostrare le armature nell'Outliner. La ricostruzione Morso_R02.blend in W aggiunge il corpo del pilota. Le altre azioni B sono indicate in cm e gradi. Impostare anche posizione Y e yaw di Kael come nel test, ad esempio −1,30 m e 192° per B_130_+12. Avvio della prova a F64. Usare Blender 4.3.2 con NumPy e SciPy, Python 3.12 con NumPy, ModernGL EGL, Pillow, FFmpeg e Open Sans. Usare una copia di lavoro, W assoluto vuoto, [Kael.glb #88](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore di W e gli oggetti Git delle due PR. Rispettare le licenze del pilota. Per controllare i byte pubblicati saltare build.py.

~~~bash
sha256sum -c SHA256SUMS
git show 0f18b00005c75f173fc768fc65f87b2b61fba87d:ContentSource/CrawlerWarning/Warning.blend > "$W/Warning.blend"
U=a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity
git show "$U/review.py" > "$W/stage.py"
git show "$U/motion.py" > "$W/continuity.py"
git show "$U/UpperBody/KaelArms.blend" > "$W/KaelArms.blend"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
~~~
