# Risveglio di Varn

La richiesta di caricamento iniziale conserva i modelli in memoria. Sulle riprese precedenti alcuni scatti mostravano ancora il materiale a scacchi anche quando il contatore di compilazione era sceso a zero. La regia controlla quindi i componenti assegnati alla scena e il materiale che il renderer è in grado di usare senza ripiego.

## Innesto

Il PM dichiara `extern bool GolaVarnPronto(AGolaGameMode* GM, float Dt);` in GolaFinale.cpp. In FinaleTick, subito prima dell'incremento di FinT, aggiunge una sola riga.

```cpp
if (FinFase == 3 && FinT == 0.f && FinPasso == 0 && !GolaVarnPronto(this, Dt)) return;
```

Entrambi gli ingressi nella fase dei gesti passano per FinaleGigante, anche il caricamento diretto. La creazione assegna un controllo nuovo alla regia. Se mancano i modelli o il motore non sta disegnando, il passaggio è immediato. La struttura di gioco di riserva non dipende dal controllo.

## Comportamento

1. Durante l'attesa il gigante è ancora sotto il bordo. La camera può scorrere sui tetti. Il resto del gioco continua e i tasti a tempo non sono ancora iniziati.
2. Una volta ogni 120 ms circa il gioco verifica i componenti delle quattordici forme, il terreno e le facciate più vicine alla ripresa. Per ogni materiale distinto controlla la risorsa della piattaforma attuale e la sua mappa di shader.
3. Il renderer riceve i riferimenti dei materiali da verificare. Controlla la mappa effettiva senza ripiego e restituisce il numero di richieste incomplete. Una sola verifica alla volta, senza attesa sincrona. Un'interruzione della scena lascia alla coda soltanto il proprio risultato.
4. Occorrono tre conferme consecutive e almeno 230 ms fra la prima e l'ultima. Se la compilazione ricomincia, il conteggio riparte. Dopo 24 secondi di simulazione si prosegue per evitare di bloccare la partita. In questo caso il riscontro fallisce e il registro riporta il limite raggiunto.

## Prove

Per le prove leggere eseguire `python -B tests/test_varn_attesa.py` e `python -B tests/test_varn_presa.py`. Si possono passare due registri precedenti con la variabile `GOLA_VARN_PRIMA`, separati dal carattere di elenco dei percorsi del sistema. Il test esige che le sequenze con il solo vecchio contatore siano respinte. La prova indipendente in C++17 è in `tests/varn_attesa.cpp`.

Nel motore ripetere il passo fotografico 83 con e senza la mappa e verificare anche la ripresa diretta. Usare un registro per prova e la rispettiva cartella degli scatti.

```powershell
python -B Tools/verifica_risveglio_varn.py $registro --foto $cartella
```

Il lettore richiede una sola regia, un solo identificativo, conferme di gioco e di disegno, dieci viste ordinate dalla 02 alla 11 e cinque raggi liberi a entrambi i gesti. Conservare i controlli dell'intero finale. Guardare tutte le immagini, soprattutto il primo affioramento, la mano e le torri. Un esito tecnico da solo non certifica il colore della pietra né la qualità dell'animazione.
