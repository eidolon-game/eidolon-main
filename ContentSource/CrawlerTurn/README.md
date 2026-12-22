# Strisciante · Rotazione sul bersaglio in fuga

[Vista dall'alto](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Quattro pose](proof/contact.jpg) · [Misure](proof/checks.json) · [Manifest](manifest.json) · [Ticket #237](https://github.com/eidolon-game/eidolon-main/issues/237)

Guardare prima a 1× la schivata di Kael. Poi seguire dall'alto a ⅓× la zampa anteriore vicina al bordo inferiore fra F21 e F25. In A il piede abbandona il cerchio durante la rotazione. In B la gamba si piega, il piede resta fermo e il passo successivo avviene in aria. Il rosso unisce il centro dell'impronta iniziale al centro corrente sopra 7 mm di scarto, a piena intensità da 20 mm. La misura numerica usa i vertici della zampa.

![Contatti nel mondo durante la schivata](proof/contact.jpg)

## Revisione 2

[Riserva prima della scrittura](https://github.com/eidolon-game/eidolon-main/issues/237#issuecomment-7968991572) · [Versione precedente](https://github.com/eidolon-game/eidolon-main/tree/6f4550f0e7dbe1df2193bab75d69afc363b2078b/ContentSource/CrawlerTurn)

Il confronto nei video resta fra la posa di #234 ruotata (A) e il nuovo passo (B). La revisione precedente di B è disponibile nel collegamento sopra. Nella nuova B la distanza sul piano fra le impronte passa da 44,63 a 32,62 cm per l’anteriore foot_-1_0 fra F21 e F25 e da 45,50 a 32,45 cm per la centrale foot_-1_1 fra F25 e F29. La terna che si alza a F29 completa lo spostamento con un solo arco fino a F36. In rientro la componente orizzontale del passo comincia dopo il distacco e termina prima della presa di carico.

Il picco di velocità scende da 9,52 a 6,83 m/s. Il margine minimo durante la rotazione F18–54 sale da 8,63 a 27,04 mm. La deriva massima complessiva scende da 1,263 a 0,253 mm. Le misure sono a 480 Hz. Kael usa la seconda revisione di #208.

## Caso di studio

Un solo attacco a vuoto da inizio preavviso a fine recupero. Nella [preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L666-L679) il rig dello Strisciante punta ogni tick verso il giocatore. Lo studio riproduce geometricamente quell'orientamento con le due azioni proposte e una traiettoria libera. La preview usa ancora A_CrawlerStrike. I due video sono fuori motore e condividono camera, posa del bersaglio, rotazione esterna, luce e tempi fra A e B.

- **Kael R02** usa B_Kael_Continuity di [#208](https://github.com/eidolon-game/eidolon-main/pull/208), da F84, dopo la frenata. Già rivolto verso +X, esce trasversalmente rispetto allo Strisciante. L'azione è traslata nel tempo in una copia locale. La posa di riposo resta in tenuta dopo F84 di questa ripresa. Nessuna modifica alla schivata, al corpo o alla direzione di lancio.
- **A** usa la posa di [#234](https://github.com/eidolon-game/eidolon-main/pull/234) da F64 a F172, sotto la rotazione esterna verso il bersaglio. Le rotazioni delle due varianti sono normalizzate prima della scrittura. Il confronto sulle chiavi a 240 Hz con #234 ha scarto massimo di matrice inferiore a 0,00000033. A 480 Hz, fra le chiavi, la differenza massima fra le origini articolari di A e #234 è 0,565 mm sulla mandibola jaw_-1 a F59,125. La stessa normalizzazione si applica a B.
- **B** mantiene identiche le matrici di torace, capo e mandibole di A. Le zampe in appoggio compensano la rotazione del rig. Quelle sollevate cercano l'impronta successiva. Il ginocchio anteriore vicino alla zampa centrale devia di 15° intorno all'asse fra attacco e piede. Un passo aggiuntivo della seconda terna fra F29 e F36 evita l'estensione completa della gamba. Il calcolo a due segmenti mantiene le lunghezze originali e produce chiavi locali sullo stesso rig. Nessun osso nuovo.

| Fotogramma a 60 Hz | Movimento osservato |
|---|---|
| F0–18 | Distanza 140 cm. Preavviso e primo avanzamento. Le due versioni coincidono fino a Q incluso. |
| F18 | Q di #208 a F102, 250 ms prima del morso. Impulso ipotizzato di 850 cm/s orizzontali e 100 cm/s verticali. Nessun ritardo aggiunto. |
| F21–25 | La rotazione passa da 16,9° a 35,3°. Sulla zampa foot_1_0, 257,31 mm di deriva in A e 0,045 mm in B durante questo appoggio. |
| F29–36 | Passo in B. Kael ritocca terra sul sinistro verso F30,25. Il torace dello Strisciante scende da 38 a 30,8 cm a F33. |
| F33 | A +550 ms i centri distano 248,88 cm sul piano, oltre i 140 cm della prova. Il morso manca Kael. Almeno 92,9 cm separano le superfici lungo la direzione di puntamento. |
| F36 | Soglia nominale di una nuova Q a +300 ms. Restano i requisiti di terreno, stato e stamina. A 30 Hz il [test isolato dei decrementi](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7964404758) porta la soglia a F38. Nessun comando ulteriore è applicato. |
| F42–78 | Il puntamento arriva a 60,18°. A e B coincidono a F54, F60, F66 e F72. Tra queste pose B corregge ancora gli appoggi in rientro. |
| F78–108 | Le due pose coincidono fino al termine dell’assestamento. Recupero complessivo di 1,25 s dal morso. |

## Verifica

Blender 4.3.2, riapertura del sorgente e riassegnazione su import S2 indipendente. Restano invariati nomi, gerarchia, 22 matrici di riposo, scala e assi. Nessuna chiave dell'oggetto nei due gesti locali. Lo studio simula la rotazione esterna una volta sola. Un secondo controllo sulla scena completa riaperta ha ritrovato le matrici dei due corpi a 60 Hz entro 0,00000027.

| Controllo | A | B |
|---|---:|---:|
| Deriva XY massima fra tutti gli appoggi a 480 Hz | 257,308 mm | 0,253 mm |
| Minimo numero di zampe a terra | 3 | 3 |
| Margine minimo del riferimento toracico | 16,18 mm | 16,18 mm |
| Margine minimo nella rotazione F18–54 | 18,18 mm | 27,04 mm |
| Quota minima fra i vertici del modello | −0,071 mm | −0,179 mm |
| Velocità massima del centro di una zampa | 6,93 m/s | 6,83 m/s |
| Incroci rilevati fra zampe o fra zampe e capo con mandibole | 0 | 0 |

- **Appoggi** · A 480 Hz seguiamo 24 vertici per zampa trasformati nel mondo. La zampa è a terra finché il vertice più basso rimane sotto 0,5 mm. Il picco è la massima distanza XY dello stesso vertice dalla posizione all'inizio di quell'appoggio. Il video riporta i massimi cumulati di deriva dei vertici e di velocità del centro della zampa. Il massimo di deriva di B è su foot_-1_0 a F29,125. Dalla fine della rotazione a F54 il massimo è 0,0098 mm.
- **Peso** · Il punto bianco nel diagramma di B indica la proiezione del riferimento toracico locale (0, 0,03, 0,38) m. Il poligono unisce i centri degli appoggi esterni. I cerchi vuoti indicano le zampe in aria, i due colori distinguono le terne. Gli assi restano fissi e il diagramma segue il torace. Il margine misura la distanza del punto dal bordo più vicino. È un indicatore geometrico. La massa effettiva e le reazioni del terreno sono sconosciute. Nel passaggio a tre appoggi a F28,875 il margine in B è 27,04 mm. Il minimo complessivo di 16,18 mm a F13,125 precede la schivata.
- **Superfici** · A 480 Hz confronto su triangoli delle 15 coppie di zampe e di ciascuna con capo e mandibole, usando le regioni assegnate alle rispettive ossa. Esclusi gli innesti del corpo. A 480 Hz tutte le superfici di Kael e dello Strisciante sono separabili lungo l'asse di puntamento, con limite inferiore minimo 22,69 cm. Questo controllo geometrico lascia aperta la prova con le collisioni del gioco.

### Frequenza delle chiavi

Prova supplementare in Blender, su copie in memoria di B. A 960 campioni al secondo il minimo del margine complessivo è 14,38 mm e la deriva rimane 0,253 mm. Conservando solo una chiave su quattro (60 Hz) e interpolando linearmente, la deriva sale a 2,09 mm e la zampa scende fino a 2,82 mm sotto il piano. Con una chiave su otto (30 Hz) si scende sotto tre appoggi in 152 campioni su 1 729, fino a perderli tutti. Il sorgente conserva la densità di 240 Hz. Queste frequenze descrivono la spaziatura delle chiavi. L’esito della compressione e il ritmo di aggiornamento in Unreal richiedono prove separate.

## Decisioni ancora aperte

**Sviluppo** · Confermare la rotazione esterna, la disponibilità della direzione effettiva a ogni tick, la portata e la transizione dal preavviso al colpo mancato. Una curva di compensazione preparata per questa fuga non va riusata su un bersaglio fermo, su un'altra direzione o velocità. Per il caso generale serve scegliere come adeguare gli appoggi alla rotazione effettiva. Concordare il moto locale del torace, l'eventuale montage di Kael e la priorità degli input prima dell'export. Il [lancio](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L571-L579) non va sommato a una seconda traslazione. Nessuna modifica a capsule, collisioni o combat.

**Qualità** · Confrontare la velocità del passo, il sostegno a tre zampe e la leggibilità della fuga a 1×, poi F21, F25 e F33 dall'alto. Rattoppo nella chat «Create animated zombie assets» non era accessibile per un confronto diretto.

**Brendon** · In differita dopo il collaudo corrente, concordare formato, frequenza e compressione. Dopo l'export verificare import in UE 5.9.0, aggancio, orientamento, appoggi, posa mostrata, perdita di portata, esito del danno e risposta ai comandi dalla camera di gioco a 30 e 60 Hz. La ripresa a passo fisso non esegue i tick di Unreal. Nessun export di gioco, import UE o prova in partita.

## Riproduzione

[Diritti del progetto](../../COPYRIGHT.md) e [licenze del pilota R02](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Turn.blend contiene modello della creatura e due azioni locali. Turn_R02.blend resta locale con i due modelli, B e la rotazione del rig sull'oggetto. In quella scena non sostituire B con A senza applicare anche la rotazione esterna. Per il confronto sincronizzato usare i video.

In una copia della directory, impostare WORK su una cartella assoluta vuota esterna al repository. Mettere [Kael.glb](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Occorrono gli oggetti Git elencati nel [manifest](manifest.json). Saltare motion.py per verificare il sorgente consegnato. Una nuova serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git -C ../.. archive da77948f4fa35bef9ebcc1fe20c9bd2035e03a39 Studio/Tools/scripts/creatures/first_descent_motion.py ContentSource/FirstDescentRig/SK_CrawlerStrike.glb ContentSource/FirstDescentMotion | tar -x -C "$WORK"
python -B "$WORK/Studio/Tools/scripts/creatures/first_descent_motion.py" --with-mesh > "$WORK/input.glb"
git show 0f18b00005c75f173fc768fc65f87b2b61fba87d:ContentSource/CrawlerWarning/Warning.blend > "$WORK/Warning.blend"
git show 3a5be88daa39874aa0e137aac2926f11a76a337c:ContentSource/KaelContinuity/Kael.blend > "$WORK/Kael.blend"
git show 3a5be88daa39874aa0e137aac2926f11a76a337c:ContentSource/KaelContinuity/motion.py > "$WORK/runner.py"
git show 3a5be88daa39874aa0e137aac2926f11a76a337c:ContentSource/KaelContinuity/review.py > "$WORK/stage.py"
blender -b -t 4 --factory-startup --python-exit-code 1 -P motion.py -- "$WORK"
blender -b -t 4 --factory-startup --python-exit-code 1 -P verify.py -- "$WORK"
python -B review.py "$WORK"
~~~

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy 2.3.5, ModernGL 5.13 EGL, Pillow 13, FFmpeg/libx264 e Open Sans. Triangoli originali deformati dalle matrici Blender con illuminazione e materiali di studio. Camera di insieme a distanza nominale di 350 cm con scarto di 45 cm, asse ruotato di 30° e centro di ripresa che segue il 52% dello spostamento di Kael per tenere in campo entrambi i soggetti. Dettaglio fisso dall'alto. H.264 a 1600 × 960, 60 fps, 109 pose seguite dalle stesse ripetute tre volte. Gesto singolo senza loop.
