# Due viste del refettorio

La prova richiede la sala e i suoi due modelli, il raccordo dell'accampamento e la raccolta dei segni `=` nelle sezioni. Serve una copia di prova con profilo isolato e un'esecuzione di Unreal per volta.

## Integrazione

Includere il file `GolaFotoRefettorio.h` in GolaSezioni.cpp e in GolaTest.cpp. In GolaSezioniPiano, prima di `Posti.Add(Q, Best)`, dopo la selezione ordinaria delle sezioni, inserire questo controllo.

```cpp
#if !UE_BUILD_SHIPPING
if (Q == Start && GolaFotoRefettorioScegli(F, *Tutte, Acc, Best.S, Best.Rot, Best.bSpec))
    Best.Porte = GszPorte((*Tutte)[Best.S], Best.Rot, Best.bSpec);
#endif
```

All'inizio di PhotoTick, dopo la definizione di Shot, FreeCam e Mine e prima delle altre modalità, aggiungere la chiamata.

```cpp
#if !UE_BUILD_SHIPPING
if (GolaFotoRefettorio(this, GM, PC, Shot)) return;
#endif
```

## Verifica in gioco

Opzioni da usare insieme nel normale giro di prova in secondo piano `-foto -fotorefettorio -fotopiano=5 -fotodiag`. La scelta riguarda solo la stanza di partenza. Le porte vengono ricalcolate dopo l'orientamento. Le altre stanze seguono le regole ordinarie. Lasciare disattivata la modalità piani d'autore e mantenere il generatore a sezioni. In assenza dei due parametri foto il gioco conserva anche la scelta iniziale.

1. Cercare `[REFETTORIO]` con mense, camino e i due modelli disponibili. Il punto di osservazione corrisponde a una capsula con raggio di 38 cm appoggiata su suolo percorribile e occhi a 170 cm. Il gioco scarta le viste con ostacoli sui cinque raggi.
2. Ogni ripresa aspetta almeno cinque secondi. Servono almeno 30 fotogrammi e 1,5 s consecutivi senza richieste, dissolvenze o compilazioni in sospeso. Dopo 120 secondi di attesa la vista viene respinta. I margini si misurano sulla proiezione effettiva dei vertici del volume di ingombro.
3. In `Saved/Foto` controllare `refettorio_<ID>_01_Mensa.png` e `refettorio_<ID>_02_Camino.png` dello stesso avvio. Il registro `[FOTO_MENSA]` con `esito=DUE_FILE` conferma solo la consegna di due file. Controllare a vista il contatto delle panche con il suolo, il tessuto sul bordo, la pietra dietro la cappa, le ombre, i materiali e gli eventuali oggetti bianchi o sospesi. La percorrenza fra le tavole va provata giocando.

Con `GOLA_DATI` e `GOLA_TEST_CAMPO` impostate come nella [scheda della sala](refettorio.md), `python -B tests/test_foto_refettorio.py -v` verifica la scelta della pianta, le proiezioni in 16:9 e gli spazi disponibili nelle configurazioni dell'accampamento.
