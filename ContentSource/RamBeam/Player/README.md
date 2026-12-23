# Ariete midollare e Kael · dal primo blocco al ritorno

[Camera di studio](proof/game.mp4) · [Muso e appoggi](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Traversa](../README.md) · [Ticket #219](https://github.com/eidolon-game/eidolon-main/issues/219)

![Contatto, abbassamento, separazione e passi all’indietro](proof/contact.jpg)

**Prova Blender sul piano 5, con stop imposto.** L’Ariete interrompe la carica, punta gli anteriori, assorbe il peso e libera la gamba di Kael. Il giocatore, ancora in movimento al contatto centrale, cede sulle gambe e rialza la testa dopo il tronco. L’Ariete prepara il primo diagonale durante la ripresa e arretra alla base. Al termine ritrova la posa di partenza senza chiedere tempo aggiuntivo prima di un altro attacco.

### Come leggere il confronto

A applica l’azione della traversa di #220 a un arresto anticipato sul giocatore. La clip originale funziona sul proprio percorso da 616 cm. Interrotta la traslazione a 308 cm, le zampe continuano la seconda falcata sul posto. B mantiene identiche le due raschiate fino a F67, porta il carico sulle posteriori, termina la prima falcata all’urto e accorcia il recupero a 69 fotogrammi. La testa ruota verso lo spazio libero mentre l’anteriore destro si punta. In A manca il rientro, il corpo resta sulla linea di arresto. Le azioni e le traiettorie di Kael sono identiche tra i due lati.

Fra F84,4 e F85,8 il posteriore sinistro resta al suolo su entrambi i lati. La deriva orizzontale passa da **280,00 mm a 0,0003 mm** in questa finestra. Al blocco, il vertice del giocatore più vicino all’Ariete in A dista 142,23 mm. In B il minimo bidirezionale campionato misura 0,207 mm, sul panno presso il ginocchio a 48,2 cm da terra. In nessun caso B si osserva un incrocio fra i due corpi nei controlli.

I filmati presentano il caso centrale da F47,4 a F250,4 a 60 fps, a velocità reale e poi a un terzo. Per mostrare l’istante del contatto si è mantenuto uno scarto di +0,4 fotogrammi su ogni campione rispetto alla numerazione intera. La camera dietro al giocatore segue il suo passo a 3,50 m, con uno scarto di 45 cm. Il dettaglio laterale segue il muso e poi si allarga per leggere gli zoccoli. I filmati della traversa mostrano già il preavviso completo. Le superfici provengono dai modelli di riferimento. Luci di studio, materiali semplificati e lastre ripetute, nessuna ripresa UE.

### Casi ricostruibili

| Azione | Aggancio iniziale | Angolo di Kael | Tragitto | Stop | Fine recupero | Rientro alla base |
|---|---:|---:|---:|---:|---:|---:|
| B_Vicino | 458,388 cm | −9° | 292 cm | F83,6 | F152,6 | F234,9 |
| B_Passo | 489,805 cm | 0° | 308 cm | F84,4 | F153,4 | F240,3 |
| B_Lontano | 494,211 cm | +9° | 328 cm | F85,4 | F154,4 | F247 |
| Q_Lato | 489,805 cm | uscita a sinistra | 900 cm | F114 | F165 | F421 |

Gli angoli ruotano il giocatore, la direzione della carica rimane quella fissata all’inizio. Il primo e il terzo caso usano appoggi fermi. Le distanze al contatto sono rispettivamente 0,245 e 0,211 mm. Nel secondo Kael avanza di 11 cm in due appoggi sfalsati. Il genitore esterno passa a 49,41 cm/s al blocco. La distanza iniziale è tarata sulle superfici a ogni posa. L’esito non certifica l’aggancio automatico ad altre distanze.

In Q_Lato il giocatore esce all’inizio della carica, a F69. Il margine minimo delle scatole lungo almeno un asse è di 473 mm a F83. Il mancato consente tre falcate e la frenata libera con recupero di 0,85 s. Serve una corsia senza ostacoli per 900 cm. Nella corsia della traversa si applica il blocco precedente di #220. La prova non cambia la sala. Il rientro in tutti e quattro i casi avviene a 210 cm/s, con traslazione esterna e appoggi diagonali fino a meno di 6 cm dal punto di partenza. Il primo diagonale inizia a sollevarsi prima di Ready. Il secondo chiude l’ultimo passo al termine della traslazione.

### Misure e soglie

- **Continuità.** Dopo la riapertura, matrici degli arti dei due modelli confrontate con quelle usate dai filmati. Limite 5e−6 per l’errore numerico, 2e−6 sul riposo e sulle due raschiate. Radice immobile. Il ritorno ha un controllo sulla posa esatta al termine del movimento, oltre alla posa dieci fotogrammi dopo. Il centro del tronco dell’Ariete rimane ad almeno 78 cm nella marcia indietro. Una prima versione scendeva a 63 cm verso l’ultimo appoggio. Soglia 75 cm per escludere un nuovo cedimento da carica in questa fase.
- **Zoccoli.** Tutti i vertici entro 0,1 mm dalla base di ogni zoccolo a riposo, per ogni finestra di appoggio da F67 a 600 Hz. Limite 0,01 mm in XY alle chiavi, con massimo 0,0011 mm. Agli estremi esatti e fra le chiavi si ricontrollano i vertici dell’inviluppo convesso a intervalli di 0,075 fotogrammi, usando 0,3 mm in XY e 0,5 mm di quota per l’interpolazione. Risultato peggiore 0,248 e 0,386 mm. Il minimo sotto il piano deve restare entro 0,1 mm dopo la partenza e 0,3 mm nelle raschiate già misurate a −0,259 mm.
- **Suole e mani.** Per Kael si confrontano i 194 vertici di base a 600 Hz da F50 a F143, separando i tratti sotto 2 mm. Ammessi 0,25 mm di deriva al passo e 0,53 in schivata. Le derive osservate restano sotto 0,001 mm al passo e 0,457 mm in Q. Si riprende la tolleranza della Q di #208, compreso il limite di 0,5 mm sotto il piano. I polsi devono muoversi meno di 10 mm per campione locale, tenendo conto dei 9,60 mm in Q. Il limite è 13 mm al tronco dell’Ariete e 4 mm al ritorno, rispetto agli 11,52 e 1,38 mm osservati. Sono soglie di regressione sulle curve del sorgente.
- **Contatto.** Test fra triangoli a 60 Hz da circa sei fotogrammi prima dello stop a diciassette dopo la fine del recupero, a 600 Hz fra −1,1 e +3,7 e a 6.000 Hz fra −0,06 e +0,08. Ricerca della distanza nelle due direzioni tra vertice e superficie sulla parte frontale. Sul contatto si richiedono meno di 0,5 mm e uno scarto temporale inferiore a 0,05 fotogrammi dal blocco. Il distacco deve superare 25 mm anche lungo la corsia dopo la reazione. Per la Q si confrontano prima le scatole fra F68 e F425, con almeno 10 cm di aria per distinguere il mancato da uno sfioramento. Restano esclusi gli istanti fra campioni.
- **Articolazioni.** A 60 Hz, tutte le coppie di parti rigide dell’Ariete fra F67 e la posa finale. Nessuna disgiunzione dei gruppi consecutivi o nuovo incrocio fra gruppi separati. Testa e spalle si sovrappongono già a riposo nel derivato di #149. Massimi di 120 e 131 coppie di triangoli rispetto a 151 e 125 sulla traversa. Il massimo destro è superiore di 6. Si conserva come limite complessivo il picco di 151 di #220. Il conteggio non misura la profondità. Su Kael si verificano mani, spalle, polsini, stivali e abiti da F64 a F136. L’orlo contro lo stesso stivale resta un difetto del pilota R02.

### Cosa resta da collaudare

Le [regole a e99cb82](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonMarrowRamRules.h) sono eseguite in C++ a intervalli uniformi con arresto iniettato. Si controllano anche visibilità, soglie, secondo avvio, doppio blocco e moltiplicatore. La marcia indietro simula separatamente la parte senza ostacoli di [Tick](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Dungeons/EidolonMarrowRam.cpp#L53-L119). Per il caso centrale i tick di stop, Ready e primo controllo entro 6 cm sono 43, 78, 123 a 30 Hz, 85, 154, 242 a 60 Hz e 169, 307, 481 a 120 Hz. Non ci sono dati di collisione del motore in queste misure.

Il modello di studio non eredita la scala del segnaposto. Non applicare una falcata scelta in anticipo allo stop imprevedibile dello sweep. Sviluppo deve confermare la distanza fra il volume e il muso, la fase delle zampe all’interruzione e cosa fare se il rientro viene bloccato. Dopo #92 servono da Brendon il tick effettivo del primo blocco, il danno singolo da 25 prima dei modificatori, l’assenza di danno in sovrapposizione iniziale, in schivata riuscita e nel ritorno, il primo input valido e l’eventuale nuovo attacco. Ripetere con carica obliqua, giocatore in moto, muro e ritorno interrotto a 30 e 60 fps. Nessuna variazione al gioco, export, import o prova in partita.

### Riproduzione

studio.blend contiene il derivato B di #149 con 15 ossa, l'armatura R02 di Kael a 17 ossa e due genitori di traslazione. Ariete_Kael.blend in W aggiunge la superficie del pilota. Per cambiare caso nella copia di studio usare la console Blender con i riferimenti sotto predisposti.

```python
import sys,bpy
sys.path.insert(0,bpy.path.abspath("//"))
sys.argv.append("/percorso/assoluto/W")
import build
build.activate(bpy.context.scene,build.A)
build.activate(bpy.context.scene,"B_Vicino")
build.activate(bpy.context.scene,"B_Lontano")
build.activate(bpy.context.scene,build.MISS)
build.activate(bpy.context.scene,build.B)
```

Da una copia di #220 con gli oggetti Git citati e [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore di W, directory temporanea assoluta esistente. Usare Linux, Blender 4.3.2 con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. Controllare le impronte prima di rigenerare, la serializzazione di Blender può variare.

```bash
sha256sum -c SHA256SUMS
git show 72d8d25401bcd35828e8228cb55ff80a1d0710fd:ContentSource/ReviewMarrowRam/MarrowRam.glb > "$W/Ram.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonMarrowRamRules.h > "$W/rules.h"
git show 28d3706785a8804af66744230894e4f8f6a8044f:ContentSource/KaelHit/Hit.blend > "$W/Hit.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/UpperBody/KaelArms.blend > "$W/KaelArms.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
