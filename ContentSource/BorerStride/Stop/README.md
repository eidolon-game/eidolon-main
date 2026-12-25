# Perforatore e Kael · impatto e rientro al piano 21

[Camera di studio](proof/game.mp4) · [Profilo e appoggi](proof/close.mp4) · [Sorgente](studio.blend) · [Controlli](proof/checks.json) · [Carica di riferimento](../README.md) · [Ticket #223](https://github.com/eidolon-game/eidolon-main/issues/223)

![Il muso tocca il ginocchio, il busto assorbe la spinta, le piastre si aprono e le zampe riprendono il carico](proof/contact.jpg)

## Cosa cambia

La carica di 770 cm di #224 è la base del confronto. In A si ferma il personaggio a 488,89 cm e si lascia finire l'azione precedente. Gli appoggi ancora in spinta slittano e il muso torna contro Kael dopo il blocco. In B il Perforatore finisce la spinta con una falcata in meno, frena sugli anteriori e arretra col busto prima di alzare la testa. Le piastre si aprono mentre Kael riporta avanti il peso. Il primo diagonale si alleggerisce prima di Ready per poter rientrare senza attesa al primo movimento del corpo.

Il modello di Kael R02, la risposta articolata di [#220](https://github.com/eidolon-game/eidolon-main/issues/219#issuecomment-7991186593), il suo percorso e l'istante del blocco sono identici fra i due lati. Le azioni locali usano 17 ossa per ciascun soggetto. Le traiettorie sono sui genitori esterni, in metri. La scatola di collisione ha semilunghezza 238 cm e semilarghezza 205 cm. Con la capsula di Kael di raggio 42 cm si ipotizza l'arresto a 280 cm fra i centri. Solo la presentazione del mostro compensa la distanza fra scatola e superfici.

I video mostrano il caso Passo da F78,659 a F376,659 a 60 fps. Lo scarto costante di 0,659 rispetto alle etichette intere include il campione dell'urto. Prima velocità normale, poi un terzo. La camera dietro al giocatore segue Kael a 3,50 m, spostata di 45 cm e alta 1,56 m. La vista laterale parte sul muso e si allarga per mostrare anche le zampe. Il confronto usa le matrici riaperte di Blender, i triangoli originali, luce e materiali semplificati. La posa finale di A è mantenuta durante il rientro di B. Il preavviso completo è già nei filmati di #224. Nessuna ripresa UE.

## Varianti e limiti

| Azione | Ingresso | Arresto del centro | Impatto | Inizio del rientro | Ritorno |
|---|---|---:|---:|---:|---:|
| Vicino | Kael fermo a −9° | 207,78 cm | F94,659 | F223,659 | F277,862 |
| Passo | Kael lungo l'asse, in movimento | 488,89 cm | F117,659 | F246,659 | F374,195 |
| Obliquo | Kael fermo a +9° | 488,89 cm | F117,659 | F246,659 | F374,195 |
| Parete | Q laterale e muro basso | 207,78 cm | F94,659 | F223,659 | F277,862 |
| Q_Lato | Q laterale e corsia libera | 770 cm | F140,659 | F269,659 | F470,529 |

Gli angoli ruotano Kael, la carica conserva l'asse. Passo copre 11 cm in due appoggi e avanza a 49,42 cm/s all'urto. Nel caso obliquo il posteriore destro inizia il recupero 0,8 fotogrammi prima per non tendere eccessivamente la piega bassa mentre il muso raggiunge il ginocchio ruotato. Nelle due uscite Kael parte a 690 cm longitudinali, già spostato di 56 cm verso il lato di fuga. Q scatta a F84. La parete di prova è alta 80 cm e larga 440 cm. Si misura l'intero piano anteriore a 445,78 cm anche sopra il muro, condizione più restrittiva. L'apice del muso incontra il piano sotto il bordo alto.

Le due distanze di blocco tolgono una o due falcate da 23 fotogrammi. La posa conosce in anticipo l'esito, con un adattamento del busto negli ultimi sei fotogrammi. Queste prove misurano il risultato possibile a quelle distanze. Un arresto imprevisto a metà spinta richiede di ricalcolare i punti di presa sul movimento effettivo. Il ritorno a 230 cm/s presuppone il percorso libero. Il nuovo attacco resta subordinato al rientro previsto dal [codice](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonMineBorer.cpp).

## Misure e criteri

- Contatti. Il volume di ciascuna mesh seleziona le coppie possibili. Il controllo BVH scarta i triangoli esterni su uno stesso semispazio e confronta le superfici rimanenti. Un incrocio è una coppia campione e mesh di Kael. Controllo a 60 Hz per l'intera azione, più 600 Hz da due fotogrammi prima a quindici dopo l'arresto e 6.000 Hz nei ±0,08 fotogrammi centrali. La distanza al colpo è il minimo campionato vertice–faccia nei due versi. Richiesti zero incroci e 0,1–0,5 mm di luce per non confondere l'errore numerico con il contatto né lasciare vuoto visibile in dettaglio. Nel controllo A si contano 901 incroci fra F134 e F280 su 468 campioni totali. Le cinque varianti B ne danno zero su 2.727 campioni complessivi. Le tre misure sul panno in ordine di tabella sono 0,232, 0,249 e 0,255 mm. Il piano della parete dista 0,250 mm. Con Q in corsia libera restano almeno 477 mm fra i volumi visivi lungo un asse e 533 mm fra le proiezioni orizzontali della capsula e della scatola. Le soglie di 300 e 400 mm mantengono un margine confrontabile con il raggio della capsula.
- Zampe. Su 103 vertici nelle quattro fasce inferiori, errore 3D massimo dello stesso punto a 720 Hz più estremi di ciascun appoggio. A arriva a 1.222,22 mm sul tragitto accorciato. B resta sotto 0,035 mm in Passo. Per quota, appoggi e percorso esterno vale il limite di 0,5 mm già usato per riconoscere una presa di #224. Al ritorno si confrontano le matrici con l'inizio entro 5 × 10⁻⁶ per la precisione singola. Soglia di allarme di 15 mm per il singolo spostamento del centro del busto a 720 Hz, contro 10,19 mm per la sola carica uniforme.
- Kael. Su 194 vertici delle suole a 600 Hz, da 40 fotogrammi prima a 82 dopo l'evento, si misura ogni contatto continuo entro 2 mm. Soglie di deriva 0,25 mm al colpo e 0,55 mm in Q, in linea con gli stessi appoggi in #220. Quota minima ammessa −0,5 mm. Soglia locale sul polso di 10 mm per campione per evidenziare tagli nella risposta. Rimane il difetto fra orlo e stivale di R02 già documentato. Non è stato rifatto il vestiario.
- Deformazioni. Triangoli degli arti a 60 Hz e ai tre istanti frazionari di impatto, partenza del ritorno e arrivo. Si richiedono zero ribaltamenti di normale, nessuna nuova coppia di parti intersecate o scomparsa rispetto all'insieme di #224 e aree fra 0,30 e 2,25 volte il riposo. È un allarme locale a circa il 10% dagli estremi precedenti di 0,334 e 2,044. Rimane la sovrapposizione intermittente fra zampa e piastra posteriore destra. Da valutare con Qualità anche la piega posteriore in Obliquo. Nessuna misura della profondità dentro una singola parte.
- Regole. Nove esecuzioni C++ indipendenti, tre distanze a 30, 60 e 120 Hz, con arresto iniettato al limite. Controllano anche visibilità all'ingresso, fascia dei detriti e soglia posteriore. L'impatto dura 0,25 s e la vulnerabilità in Recovery 1,90 s per prodotto scalare inferiore a −0,40. Apertura e chiusura visive in otto fotogrammi ciascuna, apertura piena per 98 fotogrammi. Il movimento delle piastre non governa il moltiplicatore.

**Da decidere con Sviluppo.** Un solo controllo per testa e piastre, comunicazione dei due bordi della vulnerabilità, correzione del passo su blocco imprevisto durante avvicinamento, carica o rientro. Misurare il contatto sul primo sweep anche in presenza di copertura, danno 25 al giocatore senza secondo danno da detriti, oppure 12 dai detriti sul primo ostacolo diverso dal giocatore se il bersaglio è visibile e in fascia. Verificare anche la sconfitta. A Brendon e Sviluppo spettano il profilo di importazione della creatura e le prove separate su UE 5.9.0, inclusi compressione, movimento esterno, marker e partita a 30 e 60 fps. Export, import e gameplay **non eseguiti**.

## Riproduzione

studio.blend contiene il Perforatore, le due armature, le azioni locali e i genitori esterni. Per la copia con il modello di Kael rigenerare Perforatore_Kael.blend. Nella console della scena di studio usare la cartella Stop come percorso di ricerca e richiamare una variante alla volta. I marker di timeline sono quelli del caso centrale.

~~~python
import sys,bpy
sys.path.insert(0,bpy.path.abspath("//"))
import build
build.activate(bpy.context.scene,build.A)
build.activate(bpy.context.scene,"Vicino")
build.activate(bpy.context.scene,"Obliquo")
build.activate(bpy.context.scene,build.WALL)
build.activate(bpy.context.scene,build.Q)
build.activate(bpy.context.scene,build.B)
~~~

Da una copia del ramo di #224 con le revisioni sotto e i lettori originali in Studio/Tools/scripts/review_visual. W indica una directory di lavoro esterna assoluta. Collocare [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore di W. Linux con Blender 4.3.2, NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. Verificare le impronte prima della rigenerazione, che può cambiare la serializzazione di Blender.

```bash
sha256sum -c SHA256SUMS
git show 12bc76ff008d7780d00986b2465d9ef3c4ba90db:ContentSource/ReviewBorerHead/Head.glb > "$W/Head.glb"
git show 74d8ba1b3f3d33ad310aec3f37e5dc6c2237e8a0:ContentSource/RamBeam/Player/studio.blend > "$W/Ram.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for caso in B_Borer_Stride Passo Vicino Obliquo Parete Q_Lato
do
  for modo in paired legs
  do
    blender -b -t 1 --factory-startup --python-exit-code 1 -P verify.py -- --"$modo" "$caso" "$W" || exit 1
  done
done
for modo in player cache assemble
do
  blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- --"$modo" "$W" || exit 1
done
python -B review.py "$W"
```
