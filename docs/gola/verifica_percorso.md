# Come verificare la discesa della Gola

Lo strumento legge un file UTF-8 alla volta, anche con BOM. Scrive JSON sul terminale.
Non unire registri di sessioni diverse. Il rapporto di partita e il log UE possono
descrivere la stessa sessione. Preferire il log completo per vedere le opzioni di avvio.

```powershell
$py = 'python'
& $py -B tests/test_verifica_percorso.py
& $py -B Tools/verifica_percorso.py Saved/partita.txt
& $py -B Tools/verifica_percorso.py Saved/Logs/partita01.log
```

Con i registri attuali il codice di uscita è 1 per prove insufficienti, 2 per dati
incoerenti o illeggibili. Solo il controllo facoltativo di una traccia esterna
coerente può restituire 0. Nessun log attuale può certificare una vittoria.

## Interpretare i risultati

- `stato` dà precedenza a errori, salti forzati, assistenza, modalità tecniche,
  osservazioni parziali e infine assenza di prove. Consultare anche gli altri campi.
  In `modi`, `aiuti`, `rischi` ed `errori` ogni valore indica la prima riga del segnale.
- `piani_osservati` conserva la successione dei campioni di partita inclusi i
  ritorni a Soglia (0). `prime_note` dà la prima riga per piano. `fine` indica il
  piano nel riepilogo, che può essere inferiore al massimo osservato.
- `salti` raccoglie i comandi espliciti, anche da N a N+1. La riga è scritta prima
  della chiamata a EnterFloor. `discontinuita` registra i buchi fra osservazioni,
  che da soli non dimostrano un salto. `blocchi` conserva tempo, obiettivo e
  coordinate con la riga originale. Un bersaglio abbandonato non è un salto di piano.
- I registri senza ID possono risultare indistinguibili da estratti concatenati.
  Il controllo intercetta più avvii, tempi regressivi, note dopo FINE, riepiloghi
  discordanti e alcuni errori fatali. Non può escludere tagli silenziosi,
  ricaricamenti o uso del menu di prova. I campioni non attestano gli input umani.

## Segnali reali nel modulo Source/LaGola

| Fonte | Cosa si può concludere |
| --- | --- |
| GolaCharacter.cpp, GolaTest.cpp | `-partita` usa il giocatore automatico. Solo il log UE riporta `[PARTITA] durata ... piani ...` e l'eventuale invulnerabilità. Le note temporizzate sono anche in partita.txt. `-partitadio` abilita i salti ogni 75 s sotto il 100. FINE dipende da tempo o piano massimo. |
| GolaTest.cpp | Movimento, attacco, schivata, pozione, acqua e interazione sono comandi iniettati. La chiave è campionata ogni 15 s. Dopo BLOCCATO il codice tenta una correzione di posizione. La riga precede l'esito. |
| GolaSentinella.cpp | `[PERF]` campiona luogo e posizione. `[ANOMALIA]` con posizione sicura disponibile indica il ramo di rientro, salvo la semplice spinta contro un muro. Non conferma che il rientro sia riuscito. anomalie.txt può coprire più partite. |
| GolaGameMode.cpp, GolaPrecarica.cpp | `[PERCORSO_GOLA]` e `[RAGGIUNGIBILE]` riguardano la mappa. `[MEMORIA] fase=piano` e `[Gola] piano ... caselle` attestano la generazione. `[PRECARICA] giro` entra direttamente nei piani. |
| GolaTest.cpp, GolaHUD.cpp | Il caso 83 inizia da EnterFloor(101), concede invulnerabilità e altera salute e danno. Il menu di prova può cambiare piano, dare la chiave e attivare invulnerabilità senza una nota di partita. |
| GolaFinale.cpp | Al 101 inizia il finale. Si torna a Soglia, poi si entra nel gigante. Solo la morte dell'ultimo Abel porta a FinaleFine e al flag finale_fatto. Il messaggio di salvataggio passa da Msg, senza un evento dedicato nel log UE. |

Le prove esistenti in Tools/prova_ricombinazione.ps1 e Tools/prova_ripresa.ps1
coprono rispettivamente la variazione della pianta con percorso calcolato e la
rilettura di uno slot di prova. La seconda usa l'invulnerabilità. Il cammino
in città, le fotografie e i collaudi isolati non attestano la campagna.

## Punti da provare nel gioco

1. Ai piani di tana aprire la porta con la chiave, battere il padrone e
   interagire con l'uscita. Dopo 20, 40, 60 e 80 usare anche la discesa
   dell'avamposto. GolaOutpost.cpp mantiene il numero del piano precedente.
   La partita automatica cerca la tana più vicina e poi l’uscita dell’avamposto.
   Verificare che riesca a raggiungerle senza correzioni di posizione.
2. Al 100 provare il gancio con la chiave prima della tana, durante il duello
   e dopo la vittoria. Solo dopo la vittoria deve condurre al Fondo, anche
   se la chiave è stata consumata. Provare entrambi gli ordini di morte e
   il colpo simultaneo. Controllare anche una seconda visita al Velluto vinto.
3. Provare separatamente il ritorno al Fondo con l’argano. Questo accesso
   non dimostra che la discesa dal piano 100 sia riuscita.

## Traccia esterna proposta, ancora assente dal gioco

`--traccia` controlla solo la coerenza di una sequenza dedicata di eventi.
Il profilo prudenziale scelto è una discesa continua senza riprese. Altri
percorsi leciti restano da valutare. Un file costruito a mano può soddisfare
la sintassi. Prima di considerare la partita verificabile serve controllare
la provenienza dalla stessa esecuzione integrale del gioco.

```text
id=esempio seq=1 ms=0 aiuti=0 evento=inizio nuova_partita
id=esempio seq=2 ms=12000 aiuti=0 evento=ingresso 1
id=esempio seq=3 ms=75000 aiuti=0 evento=chiave 1
id=esempio seq=4 ms=94000 aiuti=0 evento=uscita_giocata 1
```

L'ID resta unico, la sequenza cresce di uno e i millisecondi non regrediscono.
Il contatore cumulativo deve includere invulnerabilità di prova, comandi di
debug, salti, riposizionamenti di soccorso e danni forzati. Gli spostamenti
previsti dalla storia si registrano come transizioni di gioco. Ogni uscita
va rilevata dopo un'interazione riuscita. Non ricostruirla dal numero di piano.

La sequenza esatta è in `percorso_atteso()`. Richiede ingresso, chiave e uscita
per tutti i 100 piani, tana e padroni ogni dieci (entrambi al 100), quattro
avamposti e tutte le fasi del finale fino ad Abel sconfitto e finale_fatto.
Il test positivo usa dati sintetici e verifica solo il lettore.
