# Varco della sala · Kael armato

[Camera](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Pose](proof/contact.jpg) · [Misure](proof/checks.json) · [Studio](studio.blend) · [Decisione di Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/213#issuecomment-7992337352)

**Verificato in Blender** per le traiettorie indicate. La spada equipaggiata riduce il margine prima che il volume di sicurezza nasconda il battente. In A si applica al polso la posa di sprint libero di #230. In B il gomito torna vicino al fianco durante la spinta, la mano sale e la lama passa quasi verticale. Braccio, avambraccio e polso destri hanno tre fasi distinte. Le altre 14 matrici e la corsa a 650 cm/s coincidono. Nessun cambiamento a tempi, perno, collisione, input o presa di #247.

La prima corsa parte a 350 cm nel momento dello sgancio. La seconda riparte a 170 cm dopo un taglio di montaggio a F61. Guardare il fregio a F68 e la scomparsa a F73. Camera libera di #246 con peso di combattimento zero, 3,50 m dietro, 72 cm a destra, quota 1,56 m, campo orizzontale 90°, ritaglio 16:9. Rendering esterno senza correzione di camera per ostacoli. Entrambe le viste a 60 fps, prima 1× poi ⅓×. La scena riapribile conserva la corsa centrale, con la B attiva e la A selezionabile sul rig di Kael. Il percorso è su un oggetto esterno. Il generatore locale riapplica la skin autorizzata. La regola di scomparsa è simulata nel controllo e nella seconda ripresa.

## Cosa passa e cosa rimane aperto

- Sul centro a 350 cm, 241 campioni a 240 Hz con le superfici deformate del corpo contro battente e arma. Nessun incrocio salvo il difetto noto del pollice fisso nel cuoio a tutti i campioni, presente anche in A. La chiusura della mano resta da risolvere sul destinatario. Polso e punta si spostano al massimo di 8,51 e 8,45 mm per campione nel riferimento del corridore, prima 28,05 e 69,63 mm. Si richiede almeno il dimezzamento sul polso e un quarto sulla punta per contenere l’amplificazione del movimento in fondo alla lama.
- Per ogni vertice dei 97 per suola, deriva XY massima 0,323 mm negli intervalli entro 2 mm dal piano. Limite 0,5 mm come margine submillimetrico per lo sprint di partenza. Fondo suola sopra −0,01 mm per tollerare il solo arrotondamento. Riapertura identica tra sorgente e scena completa, tolleranza 0,000002 sui coefficienti. La ripetizione dopo 30 frame, tolti 3,25 m, resta sotto 0,00002 per assorbire l'accumulo delle trasformazioni a precisione singola.
- Volumi e triangoli dell’arma contro sala e battente visibile a 240 Hz su 90 ingressi e 9 ritorni. Distanze 100, 170, 215, 240, 255, 270, 300, 310, 320, 350 cm. Y 467, 484, 489, 490, 500, 510, 516, 526, 533 cm. Ritorno da 350 cm con battente assestato e inizialmente visibile. **41 percorsi con incroci in A, zero in B**, 312 istanti in A. Nessun incrocio della spada con la pietra. Sono controlli discreti. Gli indici di hide, bar e room sono tick da zero, −1 indica che il battente resta visibile. A 170 cm al centro l'incrocio in A comincia al tick 26 e il ripiego avviene al 45. La verifica del corpo intero vale solo sul percorso centrale lungo.
- **69 ripieghi visivi su 99**, identici in A e B. La scomparsa resta un difetto anche quando si può uscire. Nessun blocco aggiuntivo. In C++ le funzioni Gate e Overlaps della sala con trasformazioni simulate riproducono anche i due controlli di Sviluppo. Attesa 2 s a X 1900, andata e ritorno di 1 s ciascuno, 400 e 650 cm/s a 30, 60, 120 e 240 Hz. Sia a Y costante sia cambiando corsia oltre il varco si contano 184 scomparse su 536, fra Y 467 e 489 inclusi. A 490 dopo l'assestamento rimane visibile. In ingresso prima della battuta può scomparire anche a 490.
- Brendon e Sviluppo, sulla copia della scena confrontare anche 170 e 350 cm al centro, il rientro 489/490 e l'inversione anticipata, registrando arma, camera, segnale, eventuale gate_fallback e ripristino C3 già aperto senza ripetere l'evento. Misurare l’effettiva velocità, le deviazioni e la fase diversa di ingresso. Le corse partono alla stessa fase del passo. Nessuna prova UE, audio o salvataggio. Nessun export.

## Riproduzione

Dalla cartella della consegna. Blender 4.3.2 Linux, NumPy, Python 3.12, g++ con C++17, ModernGL EGL, Pillow, Open Sans e FFmpeg. W è una cartella temporanea assoluta esterna. Nella cartella superiore serve [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb). Le impronte verificano l'originale prima di rigenerare in una copia, poiché la serializzazione di Blender può variare.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show a60d0f991c8039e4d8a960cde1314e60955c62fc:ContentSource/KaelContinuity/Armed/studio.blend > "$W/Armed.blend"
git show 6032bc5afb3110bbb481b1d32c3c51f688285a91:ContentSource/KaelSprint/Sprint.blend > "$W/Sprint.blend"
git show 85f59d4f70c459d58480673b0439415c10b3e83c:Source/Eidolon/FirstDescentScene/SceneRules.h > "$W/SceneRules.h"
cp ../../FirstDescent/SM_Descent_Grate.glb "$W/Grate.glb"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/ValdrisRecruitSword.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
cp ../Crossing/review.py "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--cache" "--body A" "--body B" "--sweep" "--assemble"
do
    blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
