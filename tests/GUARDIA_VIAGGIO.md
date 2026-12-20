# Guardia degli archivi durante il viaggio

Base letta con `git show 5087fcc:percorso`. Analisi indipendente della revisione e di quattro registri storici QA. Nessun accesso a file di salvataggio. I log non identificano la DLL come compilata da questa revisione.

## Prove ripetibili

```powershell
python -B tests/test_guardia_viaggio.py -v
python -B tests/test_guardia_viaggio.py --registri partita_1.log partita_2.log
python -B tests/test_guardia_viaggio.py --registri partita_1.log partita_2.log --richiedi-morte
```

Il lettore accetta i due log in ordine di scrittura e lettura nel formato di `Tools/prova_ripresa.ps1`. I codici sono 0 per ripresa QA coerente, 2 per errore o dati ambigui e 3 per copertura della morte richiesta ma assente. I blocchi vengono riportati separatamente. Una ripresa coerente non certifica l'integrità dello slot personale.

## Evidenza sui registri QA

| Prova | Righe osservate | Esito |
|---|---|---|
| QA_486911435, partita_1.log | 1721 memoria PASS, 1722 scrittura di 50.290 byte, 1772 ingresso al piano, 1896 scrittura di 51.178 byte, 1897 richiesta finale, 1898 fine | L'automatico e la conferma finale sono distinti |
| Stesso ID, partita_2.log | 1672 memoria PASS, 1678 letto e verificato, **1679 altra scrittura sullo stesso slot**, 1725 rientro nel piano, 1969 fine | Coincidono 4 monete, livello 1, profondità 1 e checkpoint 1. La seconda esecuzione riscrive l'archivio prima del rientro. Stesso numero di byte non garantisce contenuto identico |
| Coppia precedente | Entrambe con `-partitadio`, morti 0. I due SHA-256 dei log coincidono con `ripresa17.json` | Codice 0 per la ripresa, 3 con `--richiedi-morte`. Nessun ritorno dalla morte o via Pietra osservato |
| QA_1113520593, partita_1.log | 1676 memoria KO, 1916 richiesta di scrittura, 1917 fine | Prima sessione respinta. Una richiesta può esserci anche se manca una scrittura confermata |
| QA_1204591343, partita_1.log | 1841 KO fase stato, 1842 memoria KO, 1843 e 2021 scrittura bloccata, 2022 richiesta di scrittura | Prima sessione respinta. L'ultima richiesta segue il blocco |
| Mutazione in memoria della prima sessione riuscita | Omettere solo la riga 1896, lasciando 1722 e 1897 | Il lettore rifiuta la prova. Il vecchio controllo della presenza di una scrittura nella sessione trova ancora quella iniziale |

## Rischi e casi negativi per il PM

Righe relative a `Source/LaGola/` salvo indicazione diversa. L'ordine delle chiamate è verificato staticamente. Gli esempi numerici sono simulazioni.

| Priorità | Riproduzione isolata | Evidenza e criterio di accettazione |
|---|---|---|
| Alta | Rito con 120 HP massimi, penalità al piano 1. Scendere, usare la Pietra, poi ricaricare in una nuova sessione QA senza altro salvataggio | GolaRiti.cpp 38–43 e 59 limita la penalità a un piano. GolaGameMode.cpp 1496–1497 dimezza a 60, 2295 salva prima di EnterCity, 2989 copia il massimo attuale, 704 ripristina 120 solo in memoria, 3075 ricarica 60. GolaSave.h non conserva RitoVitaSalvata o RitoPianoPenale. Atteso 120 a Soglia anche dopo il riavvio. Ripetere con uscita dal menu sul piano penalizzato |
| Alta | Terminare la prima partita con una scrittura iniziale riuscita e un errore al salvataggio finale | GolaTest.cpp 2253–2261 stampa la richiesta dopo SaveGame anche se la funzione è uscita prima. Tools/prova_ripresa.ps1 47–49 cerca una conferma qualsiasi. Richiedere una conferma riferita al salvataggio finale e confrontare i quattro valori tra esecuzioni. Il lettore attuale esige la conferma nella riga precedente secondo il formato osservato |
| Alta | Ricaricare da uno slot QA valido e interrompere prima che il piano sia caricato | GolaTest.cpp 2233–2244 carica e verifica, poi EnterFloor richiama SaveGame da Soglia a GolaGameMode.cpp 1487, prima dell'aggiornamento della profondità a 1497. Il registro conferma una riscrittura. Per confronti ripetibili distinguere la verifica in lettura dall'automatico successivo |
| Alta | Morire sul piano 1 con 9 monete, 7 materiali, 120 HP massimi, senza seconda vita e senza invulnerabilità. Controllare prima della nuova discesa | GolaCharacter.cpp 1299–1305 chiama OnPlayerDied prima di ripristinare gli HP. GolaGameMode.cpp 1739–1746 dimezza i beni e rientra in città senza salvataggio esplicito. Attesi 5 monete, 3 materiali, 72 HP e incremento della lacerazione di 5 entro il limite. Un salvataggio anticipato con HP a zero fallirebbe GolaRipresaSicura.inl 98. GolaTest.cpp 2269–2270 ridiscende subito e può nascondere la perdita di progressi prima del nuovo automatico |
| Media | Confrontare ritorno via Pietra, corda al primo piano e avamposto, con una variazione nota dopo la discesa | GolaGameMode.cpp 2177 e 2295 salva prima del rientro, 2294 risale dal piano 1 direttamente. La discesa automatica registra lo stato precedente all'avanzamento. Verificare quale stato sopravvive alla chiusura prima del salvataggio seguente. La politica desiderata per la corda resta da confermare |
| Media | Simulare solo `-chiudidiscesa` nel selettore, senza lanciare il gioco | GolaProvaDiscesa.cpp 135–154 richiede `-provadiscesa`, `-salta` e lo slot di collaudo. Entrambi i comandi principali isolano il profilo. Il solo modificatore di chiusura manca dall'elenco e dai prefissi di GolaRipresaSicura.inl 22–84 e ricade sul personale. Da solo non attiva la prova. Non c'è evidenza di una scrittura personale nei log esaminati |

## Protezioni e limiti

- GolaRipresaSicura.inl 401–435 verifica il precedente personale e blocca la sovrascrittura dopo errore. La copia di sicurezza viene creata al primo rimpiazzo di uno slot personale esistente. La stessa protezione non è prevista per gli slot QA. GolaGameMode.cpp 3000–3028 valida in memoria prima di scrivere. GolaHUD.cpp 1106–1107 lascia comunque la partita dopo la chiamata anche se il salvataggio è fallito.
- Provare in ambiente QA isolato anche seconda vita, invulnerabilità, dati illeggibili, mancata copia e scrittura fallita. Per la protezione del ramo personale occorre un ambiente di prova con profilo fittizio. Non usare dati personali. I log non attestano un confronto prima e dopo dello slot principale. Tools/prova_ripresa.ps1 52–53 effettua tale confronto solo se arriva in fondo senza eccezioni.
- Il ciclo sintetico richiede una nuova segnalazione della città dopo l'ingresso, la nota MORTO e una nuova discesa in ordine. Richiede quindi le misure di memoria attive. Il contatore di morti da solo non basta. I log attuali non espongono HP, lacerazione, materiali, stato del Patto o causa della singola scrittura. Servono osservazioni UE dedicate per confermare questi dati e il ritorno fisico.
