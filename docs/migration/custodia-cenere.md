# La Sala della Custodia

La scena racconta la seconda rivelazione sotto il Tempio dopo il piano 60.
Fra i sei grigi in fila e le macine si vede la grata con il sole bianco.
La mano si muove solo finché la fornace è accesa. I segnalibri nel registro
anticipano le due righe che si possono leggere nel dialogo.

## Preparazione

Questo intervento usa l'officina geometrica di Varn. Non occorre lanciare
l'editor per preparare i modelli.

```console
python -B Tools/Blender/custodia_cenere.py <cartella-nuova>
python -B tests/test_custodia_arredo.py -v
```

Per confrontare la consegna con i contenuti rigenerati, impostare
`GOLA_CUSTODIA` sulla sottocartella `OggettiDungeon/Cenere` di destinazione.
Il generatore non sovrascrive i modelli se il contenuto è diverso.

Il gruppo di importazione Oggetti deve mantenere l'origine dei dieci GLB.
Per ogni nome il percorso previsto è `/Game/Eidolon/Oggetti/<nome>/SM_<nome>`.
I modelli hanno una sola mesh, coordinate in metri nel file, colori PBR
e trame incorporate. La geometria finale occupa 47.990 triangoli distinti.
Le ripetizioni delle arcate e delle corone usano istanze con materiali
compatibili, altrimenti componenti ordinari.

| Modello | Uso |
| --- | --- |
| CustodiaFila | Sei persone di pietra con numeri 226–231 e abiti scolpiti |
| CustodiaRegistro | Banco, pagine aperte, sigillo, penna e candele |
| CustodiaFornace | Arcata, grata e figura incappucciata con polso e palmo |
| CustodiaBraci | Carboni e fiamma, separati dal cancello |
| CustodiaDita | Quattro dita con perno all'attacco del palmo |
| CustodiaMacine | Trave, mole, tramoggia e canale della polvere |
| CustodiaSacchi | Sacchi di cenere e dodici dosi legate |
| CustodiaCeri | Quattordici stampi e rastrelliera di raffreddamento |
| CustodiaArcata | Campata con il sole del Tempio |
| CustodiaVeglia | Lampadario a sette ceri sopra la quota di passaggio |

## Collegamento alla partita

La stanza appartiene al GameMode. Larghezza 2.600 cm, profondità 1.800 cm,
altezza 550 cm. L'origine è al centro del pavimento. L'ingresso è a sud,
a Y −645, e l'uscita a Y −845. Il corridoio centrale resta libero.

Dopo aver impostato `InteriorKind` a `custodia` e costruito il guscio,
chiamare `GolaCustodiaArredo(AGolaGameMode* GM, const FVector& O)`.
Chiamare `GolaCustodiaAggiorna(AGolaGameMode* GM)` dopo le scelte nella sala.
La scena legge i due segni `cust_furto` e `cust_spenta`. Il furto elimina
la collisione dei sacchi e nasconde il bersaglio. Spegnere la fornace ferma il
gesto, le fiamme e il bagliore lasciando visibili la grata e la figura.
La disposizione non scrive salvataggi e non prende decisioni narrative.

| Interazione | Centro XY | Punto di verifica XY |
| --- | --- | --- |
| cust_fila | −610, −80 | −420, −80 |
| cust_registro | 410, −300 | 280, −480 |
| cust_fornace | 0, 660 | 0, 440 |
| cust_macine | 835, 426 | 580, 440 |
| cust_sacchi | 800, 65 | 640, −80 |
| cust_ceri | −730, 546 | −560, 420 |

## Verifica in gioco

1. Entrare dal Tempio. Cercare `[CUSTODIA_ARTE] modelli=10/10 punti=6/6`.
   Se manca un modello controllare i limiti in centimetri e l'origine.
   Il ripiego permette le interazioni ma non supera la verifica artistica.
2. Avvicinarsi camminando a ciascun punto, controllare il testo, guardare la
   mano e la posizione delle tavolette. Esaminare il registro.
3. In due prove separate spegnere il fuoco e prendere i sacchi. Controllare
   le modifiche a vista, uscire dalla porta, tornare, verificare la persistenza
   e l'assenza di doppie azioni.
4. Verificare che non restino bagliori o scritte della stanza a Soglia.

La prova numerica copre le geometrie, le quote e i percorsi con più raggi
della capsula. La conferma di resa, interazioni e persistenza richiede Unreal.
