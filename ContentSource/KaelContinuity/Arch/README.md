# Scena C · dal muro all'arco delle Catacombe

[Camera](proof/game.mp4) · [Appoggi](proof/close.mp4) · [Pose](proof/contact.jpg) · [Misure](proof/checks.json) · [Blender](studio.blend) · [Regia del passaggio](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/docs/game/prima-discesa-regia-cinque-minuti.md)

La prova comincia all'ultima posa di [B_Appoggio](../Wall/README.md) dopo la conferma C4. Kael lascia il muro a X 2500, Y 330 cm. A tiene le caviglie solidali alla rotazione iniziale e applica il passo rettilineo di #212 in curva. B sposta prima il peso sul sinistro e libera il destro. La testa anticipa il bacino. Il secondo appoggio più aperto separa i due stivali. Il braccio sinistro si allontana dalla gamba mentre il busto gira. La traiettoria esterna è uguale nelle due metà. A e B sono controlli di studio su 17 ossa del pilota pubblico, con mano rigida e senza spada.

### Passaggio centrale

- F0–38 a 30 Hz, rotazione di 134° in tre appoggi. L'orientamento iniziale verso la parete è lo stesso della scena B. La camera, a 350 cm con 45 cm laterali e quota 156, è già tornata verso +X. Campo orizzontale 90°, ritaglio 16:9. La ripresa non simula retrazioni del braccio camera. Nel dettaglio la camera segue i piedi.
- F39–159, ingresso in curva e arresto davanti al riferimento di uscita. F113,25 sull'asse dell'arco a X 2800. Y 500 cm. A fine percorso rimangono circa 88 cm dal bersaglio X 3100. F159–180 in attesa di input. I due video mostrano la stessa traiettoria a velocità reale e a un terzo.
- La parete, la cornice e il lastricato di riferimento restano fermi. La posizione dei moduli è quella di studio di #113. Nel file l'origine è ai piedi del personaggio a F0, X Blender verso −X di mappa e Y verso +Y, unità in metri. Il pavimento decorativo entra nel video. La misura è sul piano di calpestio a Z zero.

| Azione B | Y all'arco in cm | Velocità massima in cm/s | Fine XY in cm | Deriva suola A → B in mm |
|---|---:|---:|---|---:|
| Centro | 500 | 152,3 | 3012,0 e 500 | 489,82 → 0,029 |
| Interno | 481 | 143,3 | 3022,8 e 481 | 484,29 → 0,024 |
| Esterno | 519 | 157,2 | 3000,5 e 519 | 494,47 → 0,033 |
| Arresto | prima dell'arco | 152,3 | 2690,1 e 480,4 | 489,82 → 0,018 |

Nel file usare sul rig A o B e su Percorso l'azione Mondo con il medesimo suffisso. La funzione play del generatore assegna la coppia. La B centrale è attiva. Le traiettorie sono preparate. Il giro iniziale non costituisce un'attesa obbligatoria o una limitazione del comando di movimento. Verificare anche la scelta di partire in un'altra direzione.

### Verifiche e limiti

I 17 giunti comuni alla parete a F330 coincidono entro 0,000002 sui coefficienti. Tolleranza di riapertura 0,000005 per la precisione singola. Sui 97 vertici per suola a 240 Hz si misura lo scarto dal primo campione di ogni intervallo continuo entro 2 mm dal piano. Durante un perno nessuna rotazione è ammessa sul piede carico in questa proposta. Richiesti meno di 0,1 mm di deriva e 0,5 mm di affondo per l'interpolazione fra chiavi a 120 Hz. Il minimo in B resta sopra −0,082 mm. Per il passo si controllano soglie di 12 mm per campione sui polsi e 20 sulle caviglie, appena sopra la fase più veloce di richiamo osservata, come allarme di regressione.

A 60 Hz nessun incrocio nelle 82 coppie selezionate fra mani, polsini, indumenti, volto e gambe opposte. Esclusi gli strati fra orlo e stivale dello stesso lato. Per la pietra si confrontano gli intervalli dei triangoli di ogni modulo con l'involucro esterno di tutte le 17 mesh deformate. Un limite inferiore positivo esclude il contatto in quel campione. Scarto minimo garantito sui campioni di B oltre 235 mm alla parete e 406 mm all'arco. Soglia 50 mm per lasciare più del percorso del corpo fra due campioni a 157 cm/s. Nessuna prova continua tra campioni, con la capsula di gioco o con gli ingombri di altri equipaggiamenti.

La funzione Advance della [regola di capitolo](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/Quest/EidolonFirstDescentRules.h) è compilata separatamente. Sei casi con eventi costruiti. Il passaggio geometrico e una destinazione errata non avanzano il cursore. Solo la proposta valida surface_return da LevelTravel verso valdris_abyss a C4 propone C5. Una ripetizione a C5 non passa. Nessuna conferma reale, salvataggio o viaggio viene eseguito. Regia, Sviluppo e Brendon, provare nella stanza la partenza in movimento dopo l'appoggio, il passaggio senza comando, la conferma fuori e dentro portata, il viaggio fallito, il nuovo tentativo e il rientro di camera a 30 e 60 fps. Stato limitato a Blender. Nessun export o prova UE.

### Ripetere

Copia della bozza #208, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. W è una cartella esterna assoluta esistente. Collocare il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Verificare le impronte prima di rigenerare. La serializzazione Blender può variare. Arco_R02.blend ricostruisce anche la pelle.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Arco.glb > "$W/Arch.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Parete.glb > "$W/Wall.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/Pivot.blend > "$W/Pivot.blend"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/motion.py > "$W/legs.py"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Quest/EidolonFirstDescentRules.h > "$W/Rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--study" "--hit Centro" "--hit Interno" "--hit Esterno" "--hit Arresto" "--space" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
