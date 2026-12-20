# Custodia — prove di accettazione

Base letta con `git show d662e9d:percorso`. Fonti in `docs/gola/Docs/Lore/`, TRAMA.md 249–256, 311–318, 415–420, 424, 552–559, 597 e INDIZI_PER_PIANO.md 278–288.
Le prove Python usano stati sintetici. Le osservazioni sul progetto derivano dal codice e dal file delle storie. Restano da provare nel gioco l'integrazione, i dialoghi, i salvataggi e il percorso fisico.

```powershell
python -B tests/oracolo_custodia.py -v
git show d662e9d:Content_Raw/Dati/storie.txt | python -B tests/oracolo_custodia.py --storie
```

Il secondo comando elenca le righe dei dialoghi condivisi. Eseguirlo dalla radice di un repository che contiene la revisione. Il primo funziona anche senza Git.

## Tabella delle verifiche

| Prova | Ingresso e ripresa | Risultato atteso | Caso negativo o controllo in gioco |
|---|---|---|---|
| Accesso | Prima e dopo il traguardo del 60, con e senza quaderno, indizi o confidenze. Rinviare e tornare | Aldo conduce in sacrestia, poi nella sala. `cust_accesso` persiste | Nessuna apertura anticipata con `aldo_dubbio`, `quaderno_aldo`, `dorn_bianca`, `posta_dorn` o `disertore_torna`. Non consumare la visita familiare dovuta |
| Aldo | Karma −1, 0 e +1. Riprendere dopo l'aiuto e dopo il rogo | Nel ramo negativo, solo se ha aiutato, Aldo finisce al rogo successivo, ancora vivo e non grigio. Con accesso ottenuto si può rientrare senza di lui | Nessun rogo per il solo rinvio, nessun secondo rogo o nuova guida dopo la morte. Distinguere il rogo di Dorn |
| Grigi | Tre grigi sintetici, quattro nuove visite a Soglia e rientri nello stesso edificio | 2, 1, 0, 0. La ripresa da sola non riduce il conteggio | Verificare nelle case. Non usare il contatore di un'altra missione |
| Scoperta | Interagire con fila numerata, braciere, macine, stampi dei ceri e Registro. Ripetere la lettura | Occhi che si muovono, dita ancora mobili, sacchi per il vicolo, candele negli stampi. Nel Registro la nonna e Bianca, figlia di Dorn morta il primo inverno. `cust_registro` una sola volta | Rifiutare una tappa o un nome mancante. Vietati combattimento forzato e ricompensa di lettura. Il registro di Orwen e quello dei disertori restano distinti |
| Uscita | Uscire dalla sacrestia, all'arrivo in sala e dopo ogni esame. Riprendere all'interno o al punto sicuro | Porta utilizzabile senza leggere, rubare o spegnere. Ritorno su terreno praticabile, comandi attivi e possibilità di rientro | Nessuna interazione residua nel mondo esterno. Controllare collisioni, posizione, vista e accesso ripetuto. Il modello non misura geometria |
| Mostrare il Registro | Parlare a Dorn prima e dopo la lettura. Riprendere dopo l'esito e provocare un nuovo crimine testimoniato | Va da solo al Tempio, muore, `cust_dorn_morto`. Le guardie smettono di cercare il giocatore per sempre | Niente ricatto, quota, ritorno di Dorn come avventore o nuove ricerche. Controllare anche guardie già presenti |
| Ricatto | `cust_dorn_patto` al giorno 12. Controllare 12, 18, 19, 19, 25, 27, 40, ricaricando prima di ogni verifica | Quote cumulative 0, 0, 1, 1, 1, 2, 4. Tolleranza delle guardie. Nessun pagamento duplicato, nessuna morte di Dorn | Controllare mezzanotte, letto, prigione e passaggio di più giorni. La vecchia mazzetta non vale come patto |
| Spegnere | Interagire al braciere e riprendere | `cust_spenta`, karma in aumento, nessuna moneta o merce | Ripetere dopo il rientro non aumenta ancora il karma |
| Rubare e vendere | Rubare, uscire, riprendere con il carico, vendere alla bisca di Garin e riprendere di nuovo | `cust_furto` precede `cust_vendita`. Il ricavo arriva una volta alla vendita. Conservare lettere, sale e altri beni | Niente vendita prima del furto, al bancone ordinario o due volte. Niente secondo carico. Controllare anche con salute bassa e altre storie attive |
| Dati incoerenti | Registro senza accesso, vendita senza furto, entrambi gli esiti di Dorn, esito senza Registro, calendario assente o futuro | Il modello segnala l'incoerenza prima di assegnare premi o cambiare lo stato | Non inventare una settimana arretrata o dedurre una scelta da un vecchio flag. Nessuno slot reale esaminato |

## Interferenze riscontrate nella base

Il censimento di `Content_Raw/Dati/storie.txt` individua 15 storie con dialoghi diretti. Le sette chiavi `cust_*` dell'incarico non risultano in questo file, nel modulo LaGola o nei test della revisione.

| Personaggio | Storie e righe di dialogo | Controllo di regressione |
|---|---|---|
| `padre_aldo` | predicatore 210, cane 549, nozze 744, orologiaio 972, conf_aldo 1412, seme 1555, medico_biglietto 1727 | `aldo_dubbio` abilita una scelta di nozze a 746. `quaderno_aldo` a 1422 è un indizio. Dopo il rogo controllare che le storie pendenti abbiano un esito raggiungibile |
| `dorn` | conf_dorn 844, posta 897, tam_muri 1323, posta_4 1655 | Bianca è già nominata a 845, `dorn_bianca` a 853. A 1652–1662 posta_4 richiede una lettera e un dialogo con Dorn. Verificare avvio e consegna prima e dopo la morte senza consumare la lettera della missione o riattivare un morto |
| `oste` | varro 35, arena 635, campana 682, conf_garin 859 | Separare cenere, premi dell'arena, confidenza su Lena, servizio della locanda e vendita alla bisca |

Riferimenti relativi a `Source/LaGola/`. Questi punti indicano rischi per l'integrazione sulla base precedente.

| Punto | Evidenza statica e verifica richiesta |
|---|---|
| Accesso e ritorno | GolaGameMode.cpp 1853–1860 e 2299 mostrano Aldo ma l'altare apre `concilio`. A 1782–1784 entrare in un interno chiude quello precedente e riscrive `InteriorReturn`. A 2115–2119 l'uscita distrugge gli attori e usa quel punto. Provare la discesa dalla sacrestia senza conservare come destinazione una porta già distrutta |
| Scelta del dialogo | GolaStorie.cpp 451–462 e 512–518 scelgono il primo dialogo valido. GolaGameMode.cpp 2755–2762 applica prima `WillTalk`, poi inserisce la voce storia. GolaNPC.cpp 156–163 può bloccare un ricercato, un assente o un morto. Verificare che un dialogo prioritario non nasconda il bivio e che le missioni precedenti restino disponibili |
| Dorn e guardie | GolaGameMode.cpp 1926, 2218 e 2317 citano Dorn anche fuori dal suo menu. A 2389 la mazzetta può azzerare tutti i materiali. GolaWorld.cpp 51–52 azzera la taglia corrente. GolaGameMode.cpp 2717–2719 e 2736 possono ricreare la ricerca dopo nuovi crimini. Tenere separati i due esiti permanenti dalla mazzetta |
| Garin e tempo | GolaGameMode.cpp 2297–2298 può scalare 8 monete se la salute è sotto il 90% e il giocatore può pagare. A 2213, 2687 e 2689 il giorno avanza in modi diversi, anche di tre giorni. Altri avanzamenti in GolaVelluto.cpp 96 e 244 |
| Salvataggio e incarichi | GolaGameMode.cpp 2914–2919 e 2995 conserva monete, mondo, NPC, materiali e flag. Per il patto occorre poter ricostruire la data già liquidata. GolaDubbio.inl 233 e 261 usa il 60 per l'indagine familiare. GolaQuests.cpp 26–33 e 42–45 assegna altri incarichi ad Aldo, Dorn e Garin |

## Come interpretare gli esiti

- I 18 itinerari confrontano esecuzione continua e copia JSON prima di ogni evento. Incrociano tre valori di karma, tre azioni e due esiti di Dorn per isolare gli effetti. Non stabiliscono quali opzioni il menu debba offrire a ciascun karma. Non si presume che spegnimento e furto siano cumulabili o esclusivi.
- Il traguardo del 60 è un ingresso logico. Il modello campiona il karma all'aiuto di Aldo e sintetizza la partenza e la morte di Dorn in un solo esito. La verifica del rogo del giorno successivo e del momento esatto dello sblocco spetta alla partita.
- Gli importi sono esempi configurabili. Il conteggio parte dal giorno del patto e recupera le settimane intere trascorse. La storia specifica la periodicità, senza fissare importi o gestione degli arretrati. Il modello rappresenta i sacchi come un unico carico e non definisce un formato di salvataggio.
- `verifica_scoperta`, `verifica_guardie` e `verifica_ritorno` accettano osservazioni esterne. In questa consegna ricevono esclusivamente esempi sintetici, anche volutamente errati.
