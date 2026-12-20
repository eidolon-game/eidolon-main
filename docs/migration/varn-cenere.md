# Varn, la città sulle spalle

Nel finale in cui si sveglia, la montagna solleva la cinta di torri che porta addosso.
La gola dietro i denti, la sesta coppia di costole e il bronzo corroso dei polsi
richiamano i piani della discesa. I sette gesti leggono il tempo e il numero di
azioni riuscite del gioco. Non determinano mai danni, dialoghi o esiti.

## Consegna

La generazione è ripetibile con Python standard. I file binari restano nella
cartella privata dell'arte, fuori dal repository. Usare una cartella nuova
per una scultura diversa. L'esportatore si ferma se trova un omonimo diverso.

```powershell
python -B Tools/Blender/varn_cenere.py D:\ArtePrivata\Varn
$env:GOLA_VARN_ARTE = 'D:\ArtePrivata\Varn'
python -B tests/test_varn_cenere.py -v
```

I quattordici perni in `OggettiDungeon/Cenere` seguono la tabella di
`Source/LaGola/GolaVarn.cpp`. Ogni GLB contiene una sola mesh, con materiali
e mappe incorporati. La posa è in metri, il convertitore di Unreal applica
lo scambio Y/Z e la scala in centimetri. Non ricentrare gli oggetti.

## Prova di geometria e movimento

In una shell per gli strumenti C++ con cartella di lavoro privata sul disco D,
compilare `tests/varn_cenere.cpp` in C++17. Il programma prova quattro quote
di terreno, cinque tempi di risposta e quattro frequenze di aggiornamento.
Passando come unico argomento il nome di un nuovo file di testo, salva anche dieci
pose di riferimento. Blender può controllare l'esatta trasformazione calcolata in C++.

```powershell
blender --background --factory-startup --threads 1 --disable-autoexec --python-exit-code 1 --python Tools/Blender/varn_prova.py -- D:\ArtePrivata\Varn D:\Prova\pose.txt D:\Prova\Viste
```

Il bordo circolare delle viste è un riferimento geometrico. La piazza, le case,
le ombre e la leggibilità dei comandi vanno controllate dentro il gioco.

## Collegamento alla partita

1. Importare con `Tools/importa_arte.ps1 -Arte D:\ArtePrivata\Varn -Gruppi Oggetti`.
2. Chiamare `GolaVarnCrea` una volta dove il villaggio passa alla fase del gigante,
   subito dopo aver svuotato gli elenchi del modello. Se il caricamento fallisce,
   mantenere l'intero gigante di prova. Non mescolare i due scheletri.
3. Chiamare `GolaVarnPosa` dal ramo che già calcola la quota. Eseguire il precedente
   spostamento rigido solo se la funzione restituisce falso.
4. Chiamare `GolaVarnFine` prima di cancellare i pezzi, anche in caso di rientro,
   morte e passaggio di mappa. La funzione può essere richiamata senza effetto.
   Il controllo torna alla visuale precedente se la regia è ancora attiva.
5. Con `-noregiavarn` si può ispezionare il movimento dalla visuale del giocatore.

## Riscontro in Unreal

Controllare la riga `[VARN] Pronto pezzi=14`, poi gli otto cambi di stato
da 0 a 7 e il ritorno della visuale. Guardare l'appoggio sulla piazza e sul bordo,
la bocca, il lancio, la presa, la caduta della costola, la salita sul braccio e l'occhio.
Riprovare un tasto sbagliato e un'attesa scaduta. Le lame partite e la costola
staccata non devono più riapparire sulla spalla o sul torace.
Il ramo della ninna nanna deve saltare l'intera sequenza.
