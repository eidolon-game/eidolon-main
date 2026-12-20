# Avvio di Soglia e prima discesa

LG-COMPLETA-03-ott · Ottimizzazione per il PM di LaGola

## Risultato per la storia

Nella prova della spada, `cripte_statua_sale` parte al fotogramma 38. Tra le righe 1891 e 1898 passano 174 ms. Compaiono un `FlushAsyncLoading(1293)`, il ripiego su piazza per il luogo sconosciuto `piano_lontano` e un'attesa per `SK_Umano_03_UomoAnziano`. Queste righe confermano la scelta del luogo di riserva. Non documentano la posizione finale dell'attore né la durata della singola attesa.

Nella base e9a446b, `Source/LaGola/GolaStorie.cpp` righe 151–159, `GsPos` restituisce `PlaceLoc("piazza")` per un nome irrisolto. Al reparto Storia conviene verificare che la comparsa sia raggiungibile nel piano, che il dialogo si attivi e che il registro mostri l'inizio della fase senza ripiego. La prova della spada supera il proprio controllo di arrivo alle Cripte alla riga 1900. Questo controllo non verifica il dialogo.

## Misure da registri reali

Cartella `Saved/Logs`. Tutti e tre i registri sono chiusi. La base integrata è stata consultata in sola lettura per interpretare le righe. Le misure riguardano il gioco che ha prodotto i registri. Nessuna nuova partita.

| Prova | Inizializzazione motore | LoadMap inclusa | Da avvio a città | Righe delle attese scheletriche in LoadMap | Slot sostituiti a Soglia |
|---|---:|---:|---:|---:|---:|
| Camminata | 104,79 s | 35,933 s | 20,142 s | 23 | 67 |
| Spada | 20,56 s | 5,694 s | 5,086 s | 16 | 66 |
| Riscontro | 19,88 s | 5,234 s | 4,578 s | 16 | 66 |

La camminata impiega altri 16,776 s fra la fine di LoadMap e la fine dell'inizializzazione, contro 54 e 74 ms. Le righe di riferimento sono 1718–1731, 1604–1616 e 1594–1606. Il vantaggio delle prove successive può dipendere anche dalla cache, il cui stato è ignoto. La camminata resta a Soglia. Nelle tre finestre complete prima di ProfileGPU registra quattro scatti sopra 50 ms, massimo 277 ms. L'ultima finestra chiusa riporta 222 scatti cumulativi e il massimo tra tutte le finestre è 905 ms. Le finestre successive includono la profilazione.

| Intervallo o conteggio al piano 1 | Spada | Riscontro |
|---|---:|---:|
| Righe dalla prima discesa al riepilogo | 1840–1881 | 1660–1703 |
| Rilascio della città | 33 ms | 38 ms |
| Dal rilascio al marcatore fase=piano | 292 ms | 714 ms |
| Dal marcatore al riepilogo di caselle e mostri | 587 ms | 1.079 ms |
| Totale fino al riepilogo | 912 ms | 1.831 ms |
| Dalla discesa alla prima riga con indice di fotogramma diverso | 1.378 ms | 2.378 ms |
| Attese su modelli animati entro il riepilogo | 4 | 4 |
| Segnalazioni di modelli statici in attesa prima del cambio di indice | 1 | 14 |
| Memoria del processo alla discesa e a fase=piano | 2.996 → 3.000 MiB | 2.771 → 2.783 MiB |
| Slot sostituiti al piano | 143 | 151 |

La differenza di 919 ms si divide in 5, 422 e 492 ms. In entrambi i registri le attese per Berretto Rosso, Goblin, Esploratore Smarrito e Ratto del Sale cadono nell'ultimo intervallo. La stima di memoria per compilare gli asset supera il limite indicato dal motore. Mancano dati per attribuire alle attese una quota precisa o dimostrare uso del file di paging. I marcatori corrispondono a `GolaGameMode.cpp` righe 1460, 1462, 1474 e 1511. Il riepilogo precede altro lavoro sul piano.

Le prove condividono DX12, 960 × 540, rendering fuori schermo, modalità leggera, limite di 30 FPS e due core richiesti. Il riscontro entra dal percorso fotografico nel fotogramma 1, la spada dopo l'atelier. I piani hanno 1.448 e 1.473 caselle e 34 mostri ciascuno. I tempi fra righe indicano lavoro nello stesso indice di fotogramma. Nessuna delle due prove del piano ha finestre OSSERVA per misurare gli scatti del giocatore.

## Materiali e fotografia

- La diagnostica iniziale si ferma a 40 segnalazioni per codice in `GolaCittaMateriali.cpp` righe 131–135. Il totale dei difetti visibili resta ignoto.
- `GpVestiNudi` conta assegnazioni di slot in `GolaPrecarica.cpp` righe 121–130 e 191. Il messaggio arriva 466 ms e 8.142 ms dopo il riepilogo. Nel secondo caso l'indice passa da 1 a 221. Quel ritardo non misura la durata della funzione.
- La ricerca di `M_GolaCielo` fallisce alle righe 1859 e 1679. Non c'è una durata di compilazione collegata. In 219 raggi diagnostici successivi risultano 207 materiali con padre M_Gola e 12 con padre Scisto. Questi raggi campionano solo parti della scena.
- Nel riscontro il primo scatto fotografico impiega 3.097 ms dalla richiesta alla traccia, righe 1821–1864. Seguono 24, 31, 24, 26 e 39 ms. La riga 1865 riporta 3,28 s tra aggiornamenti del controller di automazione. La riga 1739 riporta 4,52 s durante l'avvio e la discesa. I due dati riguardano il controller. Il campione PERF della riga 1914 indica gioco 108,4 ms, disegno 382,6 ms e GPU 7,1 ms. Il registro non identifica una causa unica.

## Riproduzione

Dalla cartella contenente questo documento, con Node.js recente e senza dipendenze aggiuntive, eseguire in PowerShell

```powershell
$registri = '..\..\Saved\Logs'
node .\test_avvio.cjs
node .\test_avvio.cjs $registri
node .\avvio.cjs "$registri\lg04b_camminata_20261220_003821.log" "$registri\lg04b_spada_20261220_004814.log" "$registri\lg04b_riscontro_20261220_005004.log"
```

Il primo comando Node verifica dati simulati. Il secondo aggiunge i controlli sui tre registri reali. Il terzo stampa le misure JSON con i numeri di riga. Accetta anche altre prove con gli stessi marcatori. Il primo file con discesa misurabile è il riferimento degli scarti. Ogni file deve contenere una sessione e pesare al massimo 16 MiB. Il lettore esamina la prima discesa da Soglia e si ferma alla transizione seguente. Un valore nullo indica che la misura manca.

Per verificare una futura modifica, ripetere lo stesso percorso con identico piano, impostazioni e stato della cache documentato. Tenere fotografie e ProfileGPU fuori dalla misura ordinaria. Confrontare la mediana di almeno tre discese per condizione, gli scatti sopra 50 ms e il massimo misurato dall'osservatore. Controllare separatamente il dialogo e la presenza di materiali sostitutivi. Nessun aggancio al gioco richiesto.
