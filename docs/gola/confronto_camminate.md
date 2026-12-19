# Confronto prima e dopo a Soglia



## Cosa manca e cosa misurare

`Tools/prova_fluidita.ps1` controlla una singola esecuzione, i campioni RAM,
lo slot, il molo e alcuni errori. `tests/test_contatori_camminata.py` verifica
la contabilità delle tappe. `tests/test_ritorni_camminata.py` verifica i ritorni
sullo stesso ostacolo. Nessuno dei tre stabilisce che due misure descrivano lo
stesso tragitto. Il confronto aggiunge questo controllo ai campioni disponibili.
Per i cambi in vista usare anche Tools/verifica_osservatore.py.

## Raccolta per Gola Logica

1. Prima della modifica archiviare il log UE integrale della prova, il relativo
   `.log.ram.csv`, l'esito dello script e l'identificativo del codice eseguito.
   Fare lo stesso dopo la modifica sullo stesso PC con lo stesso profilo e carico
   comparabile. Annotare se si tratta del primo avvio. Tenere separati i giri
   utilizzati per riscaldare le cache. Un solo processo Unreal alla volta.
2. Per le prestazioni usare in entrambi i casi `Tools/prova_fluidita.ps1` con
   lo stesso `-Secondi` (45–1000, predefinito 120). Il profilo di questa base
   usa `-camminata -dx12 -GolaLeggera -RenderOffscreen -novideo -senzafoto`,
   960×540 e limite di 30 fps. Il log è `Saved/Logs/fluidita_*.log`.
   Se lo script segnala un errore, scartare la prova anche se i log coincidono.
   Il lettore non controlla il CSV, la DLL effettivamente caricata o lo slot.
3. Per la revisione visiva usare una coppia distinta di camminate con immagini.
   Conservare le foto e la registrazione di ogni sessione prima della successiva.
   `Saved/camminata.txt` viene riscritto e manca dei parametri di avvio.
   Usare il log UE integrale anche per il profilo percorso.
4. Abbinare solo le esecuzioni stabilite in anticipo. Registrare anche quelle
   respinte, in particolare blocchi, cadute e tappe mancate. Un percorso diventato
   percorribile è un risultato di gioco anche quando invalida il confronto fps.

## Uso offline

Dalla radice che contiene Tools. I percorsi di esempio indicano i due log archiviati.

```powershell
$py = 'python'
& $py -B Tools/test_confronta_camminate.py -v
& $py -B Tools/confronta_camminate.py prima.log dopo.log
& $py -B Tools/confronta_camminate.py prima.log dopo.log --tratto
& $py -B Tools/confronta_camminate.py visivo_prima.log visivo_dopo.log --profilo percorso
```

Il JSON indica gli errori con il numero della prima riga pertinente. Un valore
nullo segnala un dato mancante. Codice 0 per una coppia confrontabile nel
profilo richiesto, 1 per una coppia respinta, 2 per errore di lettura o uso.
La differenza è dopo meno prima. Per `oltre50_pct` si confrontano le quote di
fotogrammi sopra 50 ms in punti percentuali, evitando il confronto fra conteggi
grezzi di registrazioni di diversa durata.

- Il profilo predefinito richiede il giro completo. `--tratto` accetta solo due
  interruzioni dichiarate per limite di tempo, con almeno un arrivo e campioni
  della stessa meta ancora in corso. L'ultima posizione è quella campionata,
  non la posizione esatta allo scadere. Non estrapolare il risultato al resto
  della città. Il tempo reale di GOLA_MISURA può differire dal tempo di gioco.
- Il profilo prestazioni richiede i due interruttori di esclusione foto e video,
  assenza di tracce di scatto e una sola misura coerente. Con `-novideo` da solo
  rimangono le foto degli arrivi, degli ostacoli e della vista della Gola.
  `--profilo percorso` ammette immagini e non calcola differenze di prestazioni.
- Servono file UE UTF-8 completi, GUID di sessione distinti, stessa versione del
  motore e stessa riga di comando, tranne il nome del log. Anche l'ordine degli
  argomenti conta. Si confrontano le righe disponibili di sistema e driver.
  Per le prestazioni serve anche il nome della scheda indicato da LogRHI.
  L'ordine cronologico e la versione del gioco da assegnare a prima e dopo
  restano responsabilità di chi raccoglie la coppia.
- Si richiedono il controllo del molo con due lati e centro libero, arrivi in
  ordine e riepilogo coerente. Blocco, ritorno ciclico, anomalia, errore fatale,
  tappa saltata o mancanza di campioni su una tappa invalidano il confronto.
  Un ostacolo aggirato o una segnalazione di navigazione parziale restano avvisi.
- Il profilo scelto copre l'itinerario a sei tappe, oppure sette se è presente
  la porta della Gilda all'inizio. Seguono orlo della Gola, piacere, emporio,
  porta_0, castello e ritorno al falò. Il codice costruisce la lista in modo
  dinamico. Percorsi con porte mancanti richiedono una verifica separata.
- Si confrontano partenza e campioni periodici XY nell'ordine, senza eliminare
  campioni in eccesso. La tolleranza scelta è 280 cm, pari al raggio di arrivo.
  Le distanze residue intere ammettono anche l'arrotondamento al metro.
  Per orlo (0,4150) e falò (0,-750) si verifica la distanza dalla meta nota.
  I campioni arrivano circa ogni 10 secondi. Una tappa molto breve può restare
  senza campioni. Il criterio prudente può respingere due percorsi simili.
  Fra i campioni restano ignoti deviazioni, quota, angolo e soggetti inquadrati.

## Copertura di gioco e lacune

| Prova | Percorso e criterio |
| --- | --- |
| Rotazioni | In `-camminata` la prima pausa parte dopo circa 6 s. Le successive hanno un intervallo casuale di 7–11 s di movimento. La visuale oscilla fino a ±80° in 2,6 s. Confrontare lo stesso soggetto entrando, invertendo la rotazione e tornando al centro. Per intervalli fissi usare -ossgiri in entrambe le sessioni. Per un giro completo scegliere -oss360 in entrambe. |
| Folla | Verificare in movimento all'orlo, lungo il tragitto per l'emporio e al ritorno al falò. Seguire volto, abiti, piedi e posizione di cittadini identificabili quando la camera si gira. `-foto -fotofolla` crea copie ferme di massimo sei tipi e serve per i materiali. Non verifica la continuità in strada. Conservare gli identificativi delle due sessioni e i tratti confrontabili. |
| Rampe | Dal falò (0,-750) all'orlo (0,4150) si attraversa il dislivello delle terrazze. Per il raccordo del molo osservare il passaggio centrale a Y=4555 e la salita e discesa in entrambe le direzioni verso la gabbia (0,7360). Verificare piedi sospesi, affondamenti e scatti. `-foto -fotozona=0,4555,1000` dà tre viste statiche. I tre raggi di GOLA_MOLO non provano il passaggio del personaggio. Le otto rampe sotto il molo non sono tappe del giro. Mancano prove di percorribilità e quote nel campionamento XY. |
| Combattimento | Prova distinta con `-partita -partitainizio=1 -partitapiani=1 -partitasec=120 -osserva`, senza `-partitadio`. Confrontare avvicinamento, attacco, schivata e ritorno della camera sullo stesso tipo di avversario. La generazione e gli incontri possono cambiare. `-foto -clipcombat -clipcombatpiano=1` è una ripresa preparata con riposizionamento. Nessuno dei due casi è una camminata valida per questo strumento. |

## Eventi e immagini

- In camminata l’osservatore è attivo. `-ossgiri` imposta nove secondi di movimento fra le pause dopo la prima. `-oss360` usa lo stesso intervallo e compie un giro completo durante ciascuna pausa. `[OSS_GIRO]` registra fotogramma, tappa e posizione. La simulazione della folla può comunque divergere.
- Per la misura usare `-novideo -senzafoto`. Per le immagini usare una sessione separata con `-novideo -ossfoto=30` senza `-senzafoto`. Sostituire 30 con il tempo di gioco desiderato in secondi. Il limite è di 40 richieste in dieci secondi. Il percorso è `Saved/Foto/Osservatore` con una sottocartella per sessione.
- `[OSS_FOTO]` identifica una richiesta. Verificare che il PNG esista e si apra. Controllare le immagini precedenti e successive a ogni cambio. Gli scatti distano almeno 250 ms e possono perdere eventi più brevi. Un’immagine prodotta dal motore può arrivare dopo il fotogramma della richiesta.
- `[OSS_SCATTO]` conserva durata e fotogramma degli intervalli oltre 50 ms dopo il riscaldamento. Non sommare questi record ai campioni di `[OSSERVA]`. `[GOLA_MISURA]` usa il tempo effettivo fra campioni della camminata.
- `[OSS_VIS]` riporta attore, indici degli abitanti prima e dopo, modelli, posizioni, camera, angolo, piano e motivo. L’indice ha senso nella popolazione corrente. L’osservatore riparte a ogni `[OSS_BASE]`. Corpi dei nemici e attori scheletrici vengono seguiti separatamente dagli accessori.
- `vista0` e `vista1` verificano le posizioni iniziale e finale con la camera corrente. 1 indica il centro del corpo in quadro con raggio libero, 0 fuori quadro o corpo non attivo, -1 raggio bloccato e -2 dati insufficienti. Una morte nota spiega la sparizione. Il cambio di identità resta verificabile anche se il primo abitante era morto. Un ostacolo, un cambio brusco di camera o una vista non determinabile richiedono controllo. La vegetazione senza collisione può coprire il personaggio.
- `python -B Tools/verifica_osservatore.py sessione.log` riepiloga gli eventi. Le categorie sono indizi da verificare. Un registro privo di segnalazioni non certifica stabilità.
