# Soglia · Caricamenti e scatti

LG-PIAZZA-PROVA-ott · Ottimizzazione → PM · LaGola

## Registro reale

`lg09_camminata_20261220_022231.log`, chiuso. UE 5.9, DX12 fuori schermo, modalità leggera, 960 × 540, due core richiesti, limite 30 FPS. Il giro raggiunge le 6 tappe senza blocchi (riga 2883). Nessun ProfileGPU o DumpAve durante la prova. Il registro non certifica lo stato iniziale della cache.

- Inizializzazione motore 310,07 s (1810), inclusi 64,242 s di LoadMap (1409–1797). Di questi, 38,407 s fra avvio e città (1434–1755). Dopo la mappa passano 16,098 s fino al termine dell'inizializzazione. Restano circa 229,73 s prima di LoadMap per differenza. Le righe 954–956 distano 12,615 e 16,064 s fra loro durante il caricamento dei moduli. Non misurano il costo dei singoli moduli. I 12,468 s tra fine inizializzazione e prima riga del fotogramma 1 sono esterni ai 310,07 s.
- Il lettore conta una sola volta le 77 righe OSS_SCATTO. Le finestre dell'osservatore confermano 77. Sono 31 oltre 100 ms, 14 oltre 250 e 8 oltre 400. La somma delle durate dei fotogrammi lenti è 11.152,65 ms, incluso il normale tempo di rendering.
- Fra partenza e arrivo si leggono 46 righe FlushAsyncLoading. Per 19 scatti su 77 ne compare almeno una entro ±1 s. La soglia è descrittiva e include anche messaggi successivi. Non rappresenta il numero di scatti provocati dai caricamenti.

| Fotogramma | Durata | Prova |
|---|---:|---|
| 1281 | 413,13 ms | Riga 2043, prima di entrambi i messaggi |
| 1282 | 474,19 ms | A 01.28.56,602 la riga 2045 indica gioco 474,3 ms, disegno 15,1 ms e GPU 12,9 ms. Il messaggio 1004 appare 3 ms dopo. |
| 1283 | Nessuna riga sopra soglia | Messaggio 1005 alla riga 2049, senza nome né durata |
| 1284 | 319,23 ms | Riga 2050, 321 ms dopo il messaggio 1005. È il candidato più vicino per una verifica del chiamante. |
| 1285 e 1286 | 503,14 e 376,44 ms | Righe 2052 e 2054. Il massimo viene registrato 825 ms dopo 1005. |
| 8254 e 8351 | 490,30 e 486,73 ms | Righe 2628 e 2649, ritorno in piazza. Fra 1037 e 1038 passano 18,072 s senza altri messaggi di flush. |

La prima sequenza contiene cinque fotogrammi lenti per 2.086,13 ms. Nel ritorno in piazza il ricambio alla riga 2631 è marcato fuori quadro e atteso. Il dato non individua la causa dello scatto. La riga 2648 misura 45,0 ms di disegno sul fotogramma precedente, insufficienti per spiegare da soli i 486,73 ms.

## Interpretazione

`GolaTest.cpp` righe 73–78 legge FApp::GetDeltaTime e GFrameCounter. In `LaunchEngineLoop.cpp` il motore aggiorna il tempo alla riga 5855 e incrementa il contatore a fine ciclo alla 6285. Per uno scatto N esaminare anzitutto il lavoro in N−1. L'indice breve tra parentesi quadre si ripete ogni 1.000 fotogrammi. Il lettore unisce i dati della sonda solo tramite l'intero contatore.

In `CoreUObject/Private/Serialization/AsyncPackageLoader.cpp` righe 291–308, il messaggio precede FlushLoading. I numeri 1004 e 1005 sono identificativi di richiesta. In `UObjectGlobals.cpp` righe 1739–1771, OnSyncLoadPackage segnala il nome del pacchetto sul thread di gioco prima della richiesta. In `AsyncLoading2.cpp` righe 12993–12999, OnAsyncLoadingFlush segnala separatamente i flush esterni a quel percorso sincrono. Questi eventi non misurano la durata del blocco. Nessun identificativo del registro storico viene associato automaticamente a un pacchetto di una prova futura.

## Innesto proposto, spento normalmente

La patch modifica solo l'avvio e la chiusura del modulo in `Source/LaGola/LaGola.cpp` e aggiunge `GolaCarichi.cpp`. Se il PM integra a mano, chiamare GolaCarichi::Avvia dopo StartupModule della base e GolaCarichi::Ferma prima di ShutdownModule della base, solo in Windows con editor e fuori da Shipping. La sonda si sgancia anche su OnEnginePreExit. Nessun cambio a osservatore, folla, materiali o shader.

Senza `-GolaCarichi` non registra callback e non riserva il buffer. Con l'opzione attiva raccoglie al massimo 2.048 eventi sul thread di gioco e 40 indirizzi per evento. Il costo in microsecondi riguarda solo la raccolta della pila e dei dati. La risoluzione dei simboli resta esterna al gioco. All'uscita normale scrive un massimo di 10 indirizzi relativi alla DLL LaGola per evento, tolta la parte iniziale della sonda. Un valore mancante indica che la pila non identifica un chiamante del modulo. I caricamenti asincroni autonomi, il codice precedente all'avvio del modulo e le attività su altri thread non sono coperti. Una chiusura forzata può perdere il buffer.

Per la prima prova dopo l'integrazione mantenere gli argomenti e il percorso di LG09 e aggiungere soltanto `-GolaCarichi`. Per limitare una replica si possono aggiungere `-GolaCarichiDa=1100 -GolaCarichiA=1450` oppure `-GolaCarichiDa=8000 -GolaCarichiA=8600`. I fotogrammi possono spostarsi, verificare sempre tappa e coordinate. Per il solo avvio del modulo usare `-GolaCarichi -GolaCarichiDa=0 -GolaCarichiA=0`.

## Comandi di lettura

Da PowerShell, nella radice del progetto dopo integrazione. Il lettore usa il file avvio.cjs già presente.

```powershell
$registro = '.\Saved\Logs\lg09_camminata_20261220_022231.log'
node .\Tools\Ottimizzazione\test_carichi.cjs $registro
node .\Tools\Ottimizzazione\carichi.cjs $registro --sintesi
```

Per una nuova prova indicare il registro con la sonda e la DLL effettivamente usata, affiancata dal suo PDB. Eseguire i comandi dopo l'uscita. Il programma simboli_crash.ps1 è quello del progetto.

```powershell
$lettore = '.\Tools\Ottimizzazione\carichi.cjs'
$rva = node $lettore $registro --rva
if ($rva) {
    $dll = (Resolve-Path '.\Binaries\Win64\UnrealEditor-LaGola.dll').Path
    .\Tools\simboli_crash.ps1 -Dll $dll -Offsets $rva | node $lettore $registro --simboli
} else {
    node $lettore $registro
}
```

Nel JSON, `richiestePrecedente` e `richiesteCorrente` contengono numeri di riga delle voci in `sonda.richieste`. Queste riportano nome, indirizzi e simboli disponibili. Le righe sono stampate all'uscita, conta il campo frame interno. Verificare che registrati coincida con le righe lette, scartati sia zero e la DLL sia della stessa compilazione. La sintesi limita il dettaglio ai dodici picchi maggiori. Senza argomenti aggiuntivi il lettore elenca anche le richieste prive di scatto vicino.

Per accettare una correzione, individuare prima un chiamante ripetuto e misurarne la durata direttamente. Confrontare poi prove senza sonda a pari percorso, configurazione e stato della cache. Separare le prime esecuzioni dalle repliche a cache calda. Conservare i sei arrivi e confrontare scatti sopra 50 e 250 ms e massimo per tappa. Nessun miglioramento è già dimostrato.

## Verifiche svolte

Lettore provato sui dati reali LG09 e sui dati simulati di test_carichi.cjs. Nel secondo caso nomi, offset e simboli sono fittizi. La parte C++ è stata confrontata con gli header e i sorgenti locali del motore. Compilazione, cattura su UE e risoluzione con i simboli della nuova DLL restano da verificare.
