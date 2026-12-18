# Recupero selettivo · S05

18 dicembre 2026 · Recupero selettivo · checkpoint S05. I materiali di revisione e le descrizioni del catalogo sono esclusi. I percorsi contenenti nominativi sono oscurati. [Matrice](MATRICE.md) · [Dettaglio CSV](matrice.csv) · [Fonti, evidenze e lacune](FONTI.md) · [Riferimenti Git](revisioni.csv).

## Decisione

**Registro aperto della Gilda · pronto per verifica in Unreal** sul piano tecnico. L’import rimane sospeso fino al confronto visivo diretto con Rattoppo Cinema. Non è un’approvazione artistica. Il registro è il solo elemento ricostruito. Lascia intatti banco, letto, logica e attori originali. All’inizio della campagna permette una prova ravvicinata senza introdurre un personaggio o assegnare nuovi contenuti alla Gilda. Il letto richiede anche una prova di posa e tessuto. Il banco originale serve come riferimento di scala.

Il riuso dalla Gola riguarda l’allestimento e il metodo fotografico per distinguerlo dai trigger. La mesh A è già di Eidolon. Non portare i due banchi ridimensionati, il cubo nascosto, il nome dell’addetto o coordinate assolute. Per B si suggerisce di provare sul banco Eidolon in scala 1 la posizione locale (−33, −6, 105,1332) cm e yaw +7° in assi Blender, ricalibrando dopo conversione. La quota originaria della scrivania non basta per determinare l’appoggio. In una ricostruzione di L il libro è circa 24,65 cm sopra il piano mediano. Al solo abbassamento interferisce con il sigillo. Il terzo caso della tavola Appoggio elimina quel contatto. Nessuna osservazione di tale difetto nella scena originale.

## Risultati ripetibili

- **Docs** · 212 righe in 66 gruppi. `python3 -B controlla.py` verifica la coerenza. Il controllo integrale eseguito separatamente comprendeva anche catalogo completo, revisioni dei file, 1.008 griglie, 67 corrispondenze Game e hash di 61 GLB. Nessuna esecuzione dei materiali di terzi.
- **Tools** · sei file TP della Gilda corrispondenti a verification.json. Ricostruzione originale S05, graduazione da 15.680 a 1.960 triangoli, un materiale, tre PNG 2K. Riletti GLB e FBX con Blender 4.3.2, dati binari, UV, TBN, scala, pivot, appoggio, 10 controprove e 21 render. La rigenerazione mantiene identici geometria, UV e mappe, differenza massima sui componenti tangenti pari a 1,79 × 10⁻⁷. Nessuna collisione aggiunta all’arredo decorativo.
- **Game** · struttura e campagna, cinque ancore di Valdris, 12 prove di distanza, 7 passaggi ordinati e 50 eventi rifiutati. File proof/campaign.txt. Distanza dal marker nel banco a capsula semplificata 67,34 cm contro 220 cm ammessi. Il margine davanti alla facciata richiede rilievo. La verifica del raggio di visibilità dagli occhi dipende dalla scena.
- **Non eseguiti** · import e ispezione nel motore, compile, cook, package, partita, controller e profiling, test di collisione e cambio dinamico LOD. UE 5.6 e Windows non disponibili. Pixel e modello Cinema non esaminati direttamente. Nessuna spesa, modifica del canone, salvataggi o contratti.

**Passo successivo** · dopo riscontro visivo positivo, 12 e 18 con 00 possono valutare un import in copia di prova UE 5.6 indipendente da #30. Per 20, passare dall’avvio campagna a Casa Veyr, saluto e registrazione usando E e pulsante frontale sinistro, poi ricarica e ritorno al dormitorio. Controllare il tracciamento verso l’ancora, la ripetizione dell’evento, il contatto su banco, la transizione del LOD e il costo. Se la prova visiva fallisce, mantenere B fuori da Game.
