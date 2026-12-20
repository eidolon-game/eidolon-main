# I ceri delle Cripte di Sale

La mensa e il lume hanno tre stoppini ciascuno. Gli stoppini del lume sono
a quote diverse e seguono la sua rotazione. Il piccolo fuoco avvolge gli
ultimi sei millimetri dello stoppino e si muove solo in alto.

Chiamare `prepare()` nel modulo `Content/Python/gola_ceri_cenere.py`
durante il lotto grafico di Unreal. Il materiale viene creato una sola volta,
senza sostituire un bene già esistente. Il caricamento non richiede altri modelli.
Se manca il materiale animato, la geometria conserva una fiamma ferma.

Per il controllo senza editor usare `python -B tests/test_ceri_cenere.py -v`.
La variabile facoltativa `GOLA_CAPPELLA` indica la cartella Arte con i modelli
originali. `GOLA_DXC` indica il compilatore DirectX per le due prove isolate.

## In partita

1. Controllare i due soggetti già usati nella prova della cappella, da vicino
   e da un angolo libero sui tre punti di appoggio.
2. Confrontare `[CAPPELLA]` con `[CERI]`. Il numero di stoppini deve essere
   uguale al numero di ceri posati più tre per ogni lume. Il materiale previsto
   è `vivo`. Ogni fuoco costa settanta triangoli.
3. Ricontrollare dopo il caricamento dei materiali. Le punte devono muoversi
   senza lasciare lo stoppino. Nessun punto deve restare sospeso quando i ceri
   escono dalla scena.
4. Cambiare piano e tornare. Le fiammelle devono seguire i nuovi arredi.
   L'intero piano usa un solo componente per i ceri, senza luci aggiuntive,
   collisioni o modifiche ai percorsi.
