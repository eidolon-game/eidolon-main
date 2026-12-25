# Zecca d'ossario e Kael · impatto e uscita

[Camera di studio](proof/game.mp4) · [Profilo](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Balzo libero](../README.md) · [Pietra](../Land/README.md)

![Arresto, primo piano della mandibola, reazione e rilascio](proof/contact.jpg)

Piano 2. A e B usano lo stesso tratto libero della Zecca a 980 cm/s, lo stesso arresto esterno e la stessa risposta non letale di Kael. In A si lascia finire il balzo a vuoto. In B il torace frena, arretra di 28 mm rispetto alla curva rimappata e ridistribuisce il peso sulle otto zampe. La posa iniziale ritorna entro 39 fotogrammi dall'arresto. Kael sta ancora recuperando. Il segnale che lo rende controllabile resta esterno alla clip.

I video mostrano il caso centrale a 60 fps da F0 a F140, prima a 1× poi a ⅓×. La camera dietro al giocatore è ricostruita a 3,50 m, spostata di lato. Il corpo può nascondere la mandibola. Nel profilo si vede quale piede viene raggiunto. Il lastricato di #113 è scenografico. Le misure usano un piano a quota zero.

### Due azioni nello stesso spazio

Kael è sull'asse di mira a F0. Dopo il blocco della direzione sposta il peso, muove il destro e richiama il sinistro. Il genitore esterno percorre 15 cm sul lato fra F13 e F42. Due catene a lunghezza costante compensano il moto sotto i piedi in presa. Lo spostamento è una traiettoria di prova per un bersaglio che si ferma prima del contatto. La reazione di #236 inizia al Land ipotizzato. L'attacco tocca visivamente il sinistro, il peso passa sul destro, il sinistro arretra e ritrova il piano. I tempi di danno e comando non vengono riscritti.

| Azione | Tragitto Zecca | Angolo Kael | Land ipotizzato | Contatto più vicino | Distacco in posa finale |
|---|---:|---:|---:|---:|---:|
| B_Anticipo | 254,8 cm | −7° | F54,6 | F57,4 | 58,7 mm |
| B_Centro | 274,4 cm | 0° | F55,8 | F58,5 | 60,9 mm |
| B_Tardi | 294 cm | +7° | F57 | F59,6 | 64,7 mm |

Le distanze residue lungo l'asse fra le origini sono calibrate separatamente sulle superfici, in build.py. La calibrazione manuale è ripetibile con verify.py passando --probe prima di W. Un quarto caso tiene Kael in posa prima di Q a F40 e lo fa uscire perpendicolarmente alla linea d'attacco. Qui il balzo percorre tutti i 313,6 cm e il recupero è di 81 fotogrammi. La posa da fermo di questo controllo viene dal tratto precedente a Q di #208. Serve a misurare il mancato.

Nel caso centrale 59 campioni di intersezione in A, zero in B. Anche nei due casi obliqui B non attraversa la superficie. La mandibola destra arriva a 0,078–0,155 mm dallo stivale sinistro. Sul mancato restano almeno 729 mm fra i volumi campionati. Deriva massima degli uncini 0,151 mm, sulle suole nella risposta 0,133 mm e nella schivata 0,457 mm, arrotondate per eccesso. Le due verifiche dell’orlo registrano intersezioni in 145 fotogrammi su 145 in tutti i casi B e nel mancato. Nessun altro incrocio nelle coppie selezionate.

### Controlli ripetibili

- 1.441 istanti per azione a 600 Hz per moto esterno, zampe e 97 vertici per suola. La tolleranza sulle matrici alla riapertura di B_Centro è 5e-6 e sul moto 2e-6, per la singola precisione. Le pose di disponibilità B e del mancato devono tornare entro 2e-6 a 0,65 s e 1,35 s. Sul controllo A si misura anche lo scarto residuo al tempo nominale.
- Agli uncini sotto 0,5 mm si applicano le soglie del balzo a vuoto, 0,2 mm di deriva e 0,1 mm sotto il piano. Allo scudo dopo i primi cinque fotogrammi di assorbimento si concedono 2,5 mm per campione, circa il doppio del massimo di A, per individuare scatti nel recupero accelerato. Sugli appoggi di Kael sotto 2 mm si richiedono 0,25 mm di deriva per il passo e la ferita, circa il doppio del riferimento di #236. Per Q si conservano 0,53 mm sulla base del controllo a 960 Hz di #208. Minimo ammesso −0,5 mm per entrambi, un quarto della soglia di appoggio.
- Verifica BVH su triangoli deformati della parte bassa di Kael, selezionati in riposo sotto 72 cm, e della Zecca a 60 Hz, con campioni a 600 Hz fra F53 e F66. Conta degli istanti con incrocio, anche consecutivi. La distanza al contatto usa il vertice anteriore della Zecca più vicino ai triangoli di Kael. Devono risultare una mandibola, X locale sinistra oltre 5 cm, altezza 4–16 cm e distanza sotto 0,5 mm. Richiesti più di 30 mm finali per distinguere il rilascio dal contatto. La misura del mancato è un limite inferiore fra volumi allineati agli assi. Nessuna garanzia fra campioni o fuori dalle superfici scelte.
- A 60 Hz si controllano zampe fra loro e con le mandibole, stivali fra loro, polsini e torace, mani contro pantaloni, farsetto, cuoio e spalle. Si registrano a parte gli incroci preesistenti di orlo e stivale di R02. Restano esclusi l'interno del corpo della Zecca e i giunti fra gruppi.

### Limiti per Sviluppo e Brendon

Il contatto visivo arriva da 2,6 a 2,8 fotogrammi dopo Land, circa 43–47 ms. Il test limita il ritardo a tre fotogrammi di studio per segnalare regressioni. Il codice della preview applica il danno nominale di 15 nello stesso tick dell'urto bloccante sul giocatore. La misura richiede confronto con la forma reale di collisione e con l'offset del rig prima di decidere il raccordo. Non spostare il danno per inseguire la mandibola. Lo stesso test C++ di #216 controlla le fasi a 30, 60 e 120 Hz con arresto convenzionale a 156,8 cm. Le tre distanze sopra sono prove geometriche, non risultati dello sweep. Verificare anche giocatore ancora in movimento all'urto, guardia, invulnerabilità, sconfitta e primo comando utile in Unreal 5.9.0 a 30 e 60 fps. Nessun export o prova in partita.

### Riproduzione

studio.blend contiene la Zecca e l'armatura a 17 ossa di Kael. La ricostruzione locale Zecca_Kael.blend aggiunge il corpo del [pilota R02](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot). Per alternare le azioni sincronizzate nella copia di studio usare la console di Blender con W già predisposta.

```python
import sys, bpy
sys.path.insert(0,bpy.path.abspath("//"))
sys.argv.append("/percorso/assoluto/W")
import build
build.activate(bpy.context.scene,build.A)
build.activate(bpy.context.scene,"B_Tardi")
build.activate(bpy.context.scene,build.MISS)
build.activate(bpy.context.scene,build.B)
```

Usare Linux, Blender 4.3.2 con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. In una copia di #216 con Land e gli oggetti Git dei rami citati, porre Kael.glb nella directory superiore della cartella temporanea assoluta W. Controllare le impronte prima di rigenerare. La serializzazione di Blender può variare.

```bash
sha256sum -c SHA256SUMS
git show 28d3706785a8804af66744230894e4f8f6a8044f:ContentSource/KaelHit/Hit.blend > "$W/Hit.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/UpperBody/KaelArms.blend > "$W/KaelArms.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 327d9a5a400ebf68b244e2d5b73ca2a13af395a4:ContentSource/ReviewOssuaryTick/OssuaryTick.glb > "$W/Tick.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonOssuaryTickRules.h > "$W/rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
