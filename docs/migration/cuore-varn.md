# La camera del cuore

Il giocatore entra nel torace di Varn. La volta ha sedici costole di sale, i canali arrivano fino alla gabbia del cuore e una vena ancora attiva si riconosce dalla traccia luminosa sul basalto. Dopo ogni taglio scompare anche la sua traccia. Il battito rallenta. Brucia lascia una brace fra gli spuntoni della gabbia, Bevi la lascia vuota. Nessuna luce aggiuntiva in gioco.

## Integrazione

La scena dipende dagli strumenti di Varn e da cinque modelli in un unico stile. Generarli con `python -B Tools/Blender/varn_camera.py <cartella>` e importarli nel gruppo Oggetti con `Tools/importa_arte.ps1 -Arte <cartella> -Gruppi Oggetti`. Conservare la scala dei GLB e i punti di origine. Non occorre preparare materiali a parte.

Il gestore del finale conserva il piano portante a quota zero, la luce centrale, il progresso, le scelte e il ritorno. In `FinaleDentro`, impostare `FinSquarci` e la decisione già salvata prima di chiamare `bool GolaVarnCamera(AGolaGameMode* GM, FVector Base, bool bDeciso)`.

- Con esito positivo il gestore ha già registrato pareti, vene, canali e cuore in `InteriorActors` e le azioni sui bersagli in `Interactables`. Un taglio già acquisito lascia al giocatore le due vene frontali. Se ha scelto, il giocatore ritrova direttamente il risultato.
- Con esito negativo conservare l'allestimento originario, verificando il risultato di ogni creazione. Il comando `-nocameravarn` permette di verificare questo percorso. Gli elementi parziali vengono distrutti prima di restituire il controllo.
- All'apertura di una vena disabilitare la collisione sul suo attore prima di nasconderlo. Nel ramo di fase quattro invocare `void GolaVarnBattito(AGolaGameMode* GM)` a ogni aggiornamento. Il movimento si ferma dopo la scelta.
- Arrivare a `(0,-690,120)` rispetto al centro, rivolti verso Y positiva. Con il braccio di 470 centimetri e lo scostamento laterale di 115, il punto precedente a Y meno 1200 lasciava una vena fra visuale e personaggio.

## Verifiche

`tests/test_varn_camera.py` controlla i GLB, gli assi, i passaggi, la linea di vista, le permutazioni di taglio e i due esiti. La variabile facoltativa `GOLA_CAMERA_ARTE` punta alla cartella di produzione. `Tools/Blender/varn_camera_prova.py` offre cinque inquadrature di officina usando gli stessi file.

In partita controllare `[CUORE]`, la visuale iniziale, il contatto delle tre vene, la rimozione della collisione, i due esiti distinti e la ripresa. Dopo una morte, un ritorno o la chiusura del finale non devono restare bersagli nella sala. Confrontare anche il percorso senza modelli. La verifica geometrica da sola non certifica questi passaggi.
