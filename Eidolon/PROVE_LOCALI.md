# Prove locali dell’unione

Usare la copia con la mappa Content/LaGola/Maps/Gola.umap e i modelli in Content/Eidolon/Modelli. Gli asset locali non vengono distribuiti con questi script. Il motore atteso è D:\UE_5.9. I comandi vanno eseguiti dalla radice della copia unificata.

- Compilare con `Tools\compila.bat`. Ogni tentativo ha un log separato in Saved. Il controllo finale distingue un modulo nuovo da uno già aggiornato.
- Avviare la partita con `GIOCA.bat`. Le altre varianti GIOCA usano lo stesso progetto.
- Per esaminare le radici del Bosco usare `powershell -NoProfile -ExecutionPolicy Bypass -File Tools\prova_leggera.ps1 -FotoModello 15 -RHI "-dx12"`. Per i sostegni della miniera sostituire 15 con 1.
- Per il collaudo usare `powershell -NoProfile -ExecutionPolicy Bypass -File Tools\prova_leggera.ps1 -Modo "-collaudo" -Timeout 1800 -Log collaudo59.log -Extra "-RenderOffscreen -novideo"`. Leggere Saved/collaudo.txt per il risultato delle singole prove.

La modalità FotoModello lavora fuori schermo. Conserva gli scatti precedenti in Saved/Foto/storico e controlla i tre nuovi zona_1.png, zona_2.png e zona_3.png, la fine del giro e la presenza del modello sotto almeno un raggio della camera. Una vista senza luci serve per controllare le forme e i materiali. Per giudicare l’illuminazione in partita occorre una prova normale.

Gli script storici del guardiano e dei vecchi cicli restano separati. Non usarli per l’unione.

## Preparazione e prima discesa

A editor chiuso, eseguire `Tools\comandi.bat` per ricreare gli asset di input mancanti su una copia nuova e il materiale base. Il comando verifica 21 azioni e 41 mappature, senza sostituire un contesto di input già presente. Controllare le righe `UNIONE_INPUT_OK` e `UNIONE_BASE_OK` in Saved/Logs/base_unione.log.

La Gola ricombina le sezioni del bioma a ogni ingresso, anche ai piani 1–21. Le piante fisse di Eidolon rimangono disponibili a scopo di confronto con `gola.PianiAutore 1`. Riportare il valore a 0 per il gioco normale. Le tane, gli avamposti e i luoghi fissi conservano la propria struttura.

Per verificare la ricombinazione dopo la compilazione, eseguire `powershell -NoProfile -ExecutionPolicy Bypass -File Tools\prova_ricombinazione.ps1 -Piano 1`. La prova avvia due partite fuori schermo, confronta nomi e posizioni delle sezioni e verifica che la griglia calpestabile colleghi ingresso e uscita. I risultati restano in Saved/Logs/ingresso_*. Il controllo sulla griglia non rileva tutti gli ostacoli fisici e il bot entra direttamente nel piano. La visita a casa dopo la Gilda va verificata in una partita normale.

## Import dei modelli di Soglia e della Gola

La sorgente predefinita è `D:\EidolonBuild\Soglia_3D`. Per la prova si usano Cenere e le varianti A, in attesa della scelta artistica. Aprire PowerShell nella cartella dell’unione su D: e chiudere Unreal prima di ogni comando.

```powershell
.\Tools\importa_arte.ps1
.\Tools\prova_arte.ps1
.\Tools\prova_ricombinazione.ps1 -Piano 1 -Secondi 45
```

Per importare solo alcuni gruppi si può usare `.\Tools\importa_arte.ps1 -Gruppi Oggetti,Vivi`. Le risorse rimangono in Content/Eidolon, fuori da Git. Gli esiti sono in Saved/Arte e Saved/Logs. L’import legge i modelli già presenti senza sovrascriverli. Se una sorgente cambia con lo stesso nome, effettuare la prova in una copia pulita prima di sostituirla.

- Oggetti e Vivi contengono i modelli interattivi e il Mimic. Il coperchio di ogni forziere è un pezzo separato. Il morso richiede uno scheletro compatibile e una clip valida.
- Esterni contiene gli edifici singoli con materiali condivisi. Le porte e le interazioni conservano le posizioni della città di gioco.
- Kit e Natura forniscono pareti, pavimenti e luci per bioma. Le colonne delle Cripte si appoggiano agli angoli. Dove il suolo è in rilievo si mantiene la superficie continua. Le luci sono gestite dal gioco.
- Diario contiene le pagine in ordine di raccolta. Interni e Monumenti sono disponibili per l’allestimento. L’import da solo non inserisce nella mappa tutti i modelli del catalogo.

La prova fotografica controlla l’ingresso in città, il percorso sulla griglia, il caricamento dei moduli, la rotazione della cerniera, il caricamento del Mimic e il salvataggio principale. Controllare anche le sei immagini arte_01–06 in Saved/Foto. Il test usa una cassa con trappola disinnescata e un Mimic separato per mostrare il morso. Il combattimento e l’ingombro fisico delle porte richiedono prove distinte.

Per recuperare il giocatore originale, eseguire `.\Tools\importa_giocatore.ps1` dopo l’import degli ambienti e prima della prova. Legge solo gli FBX necessari da `D:\LaGola\Content_Raw` e aggiunge gli asset mancanti nella copia unificata. Il protagonista, i quattro completi e gli attacchi condividono lo scheletro originale. Il cavallo e i nemici hanno i propri scheletri. Lo script abilita inoltre l’uso dei materiali locali sulle geometrie animate o ripetute. Le sorgenti originali e le librerie del motore restano intatte.

## Prova separata dei personaggi

Per la verifica del checkpoint 4b893e2 di eidolon-tools, copiare Kael.glb in Saved/ProvaKael e avviare `Tools\prova_personaggi.ps1`. Lo script controlla l’impronta del GLB, lo scheletro e le due animazioni. Confronta inoltre gli scheletri dei 31 componenti del Portatore e verifica i 20 accessori. Salvare una copia della cartella e partire con un progetto di prova nuovo se cambiano le sorgenti. I dati della prova restano in Saved/ProvaKael, compresi esito.json e import.log. Questa verifica non cambia il personaggio giocabile e non valuta la qualità dei movimenti.
