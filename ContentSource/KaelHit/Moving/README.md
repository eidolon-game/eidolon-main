# Strisciante e Kael durante un passo

[Camera di gioco simulata](proof/game.mp4) · [Dente e stivale](proof/close.mp4) · [Azioni](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS) · [Ticket #235](https://github.com/eidolon-game/eidolon-main/issues/235)

![Prima, durante e dopo il contatto](proof/contact.jpg)

**Verificato in Blender** su quattro percorsi preparati. Si parte dal preavviso di [#234](https://github.com/eidolon-game/eidolon-main/tree/0f18b00005c75f173fc768fc65f87b2b61fba87d/ContentSource/CrawlerWarning). Kael R02, 17 giunti, continua il passo con la mano libera. Le caviglie mantengono le impronte mentre il peso passa da un lato all'altro. A F97 si muove ancora il centro dell'attore. Il [componente di #246](https://github.com/eidolon-game/eidolon-main/blob/85f59d4f70c459d58480673b0439415c10b3e83c/Source/Eidolon/Private/FirstDescentScene/FirstDescentSceneComponent.cpp#L193-L199) riserva la reazione Hit al giocatore praticamente fermo, sotto 5 cm/s, a terra e ferito senza parata. Nessuna interruzione automatica del passo in questi casi.

A limita la riduzione del torace a 15 cm, estremo frontale della [prima prova ravvicinata](../Reach/README.md), e lascia ruotare le zampe con il bersaglio. È un confronto costruito. In B lo Strisciante orienta il corpo verso la posizione corrente di Kael e risolve le sei zampe rispetto alle impronte precedenti. Il torace arretra della quantità stimata a F97 per ogni configurazione. Il piccolo raccordo fra chiavi tiene conto della velocità laterale dello stivale rispetto al dente. Il ritorno più lungo, fino a F130, lascia passare il secondo piede. Non si amplia il raggio d'attacco.

| Caso | Distanza a F97 | Yaw relativo | Velocità a F97 | Intervalli campionati con incrocio A → B | Dente a F97 in B |
|---|---|---|---|---|---|
| 0 | 117 cm | +12° | 49,21 cm/s | 148 → 0 | 0,186 mm |
| 1 | 110 cm | +7° | 42,18 cm/s | 211 → 0 | 0,157 mm |
| 2 | 123 cm | −16° | 56,24 cm/s | 86 → 0 | 0,240 mm |
| 3 | 153,89 cm | quasi frontale | 6,60 cm/s | 0 → 0 | 105,646 mm |

I filmati seguono il caso 0 da F64 a F172 a 60 fps. Ogni video mostra 1× e ⅓× per ripetizione. Stesso movimento di Kael nelle due colonne. La vista libera di combattimento di #246 è simulata a 235 cm dietro, 160 cm a destra, quota 156 cm, inclinazione −10°, 16:9 e campo orizzontale 90°. L'asse della camera rimane lungo il corridoio. Passare alla vista laterale per leggere il contatto. Il caso 3 comincia a 138,01 cm. Kael esce dalla portata prima della risoluzione. La prova geometrica tiene il nemico sul posto durante il recupero, la [rincorsa di #240](https://github.com/eidolon-game/eidolon-main/pull/240) è separata.

## Controlli

- Per caso, 407 istanti di posa tra F64 e F172. Frequenza base 60 Hz, 240 Hz fino a F130, 480 Hz F92–103 e 3840 Hz F96,5–97,5. Incroci su triangoli deformati dello Strisciante e degli strati inferiori di Kael selezionati sotto 55 cm. Prima si esclude la separazione su Y, poi si usa il BVH. A controllata fra F82 e F130, B per tutta la sequenza. Sono istanti con intersezione, senza sommare i singoli triangoli. Minimo dei 1.056 vertici dello smalto a F97 nei tre casi validi, sotto 0,5 mm come per Reach. Le misure riguardano il campionamento indicato e non garantiscono assenza di compenetrazione continua. L'orlo iniziale di R02 e le altre coppie interne sono fuori da questo test.
- Scarto massimo della posizione delle sei caviglie rispetto alla posizione originale di #234, ruotando insieme al bersaglio, da 62,02 mm in A a 0,107 mm in B. Soglia 0,15 mm, inferiore a un decimo della fascia di contatto di 2 mm. Per ciascuno dei 194 punti delle suole di Kael sotto 2 mm si confronta la posizione XY dall'inizio del singolo appoggio. Deriva sotto 0,001 mm, soglia 0,01 mm per il confronto in precisione singola. Le 39 matrici nei file riaperti coincidono su 11 pose per caso e lato. Tolleranza 0,000005 per coefficiente.
- Quaranta verifiche C++ isolate a 30 e 60 Hz con IsWithinReach di #246. Stati forniti di linea libera, copertura, distruzione prima dell'impatto, difesa efficace e immunità. Limiti verticali ±180 cm esclusi. La funzione di portata è originale. Timer, danno atteso e interazione col componente sono simulati. Con primo decremento dopo un passo, decisione al 17° aggiornamento a 30 Hz e al 33° a 60 Hz. Il singolo tick e la posa visibile sono da verificare insieme in UE.

**Limiti di integrazione.** Le correzioni preparate dipendono da distanza, lato e velocità. Non applicarle a ingressi arbitrari. Per Sviluppo e Brendon rimane separato il [confronto richiesto a 140 cm frontali](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7993179757). Verificare tracciamento, rotazione al tick, uscita e rientro di portata, muro, arresto improvviso, scomparsa alla sconfitta e appoggio sulle pendenze. Nessuna sostituzione del rig di sala #94. Nessun export o collaudo UE.

## Riproduzione

Usare una copia di #236, Blender 4.3.2 Linux con NumPy e SciPy, C++17, Python 3 con NumPy, Pillow e ModernGL, EGL, FFmpeg e caratteri di #208. W è un percorso assoluto separato. Inserire nella cartella superiore [Kael.glb del pilota](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) rispettando le licenze. Verificare i byte pubblicati prima di rigenerare, poiché l'impronta di Blender può variare con il salvataggio. Occorre la revisione 85f59d4f70c459d58480673b0439415c10b3e83c in Git per le due sorgenti C++.

~~~bash
sha256sum -c SHA256SUMS
mkdir -p "$W"
git show 0f18b00005c75f173fc768fc65f87b2b61fba87d:ContentSource/CrawlerWarning/Warning.blend > "$W/Warning.blend"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- --cache "$W"
for i in 0 1 2 3
do
  blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- --case "$i" "$W"
done
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- --assemble "$W"
python -B review.py "$W"
~~~

studio.blend contiene entrambi i rig, le azioni locali, i percorsi e lo Strisciante. La copia Bersaglio_R02.blend in W aggiunge il giocatore completo. Per cambiare caso nella console di Blender aggiungere la cartella Moving al percorso Python e chiamare la funzione di montaggio.

~~~python
import sys, bpy
sys.path.insert(0, bpy.path.abspath("//"))
import build
build.use(bpy.context.scene, 1, "B")
~~~
