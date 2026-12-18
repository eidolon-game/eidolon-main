# Dungeon a sezioni (progetto, 21 nov)

Richiesta di Brendon: tante sezioni diverse disegnate prima e incollate tra loro, così il dungeon sembra un rogue-like che cambia sempre, ma ogni pezzo è curato. Le sezioni sono compatibili tra loro, oppure unite da intermezzi standard che sembrino naturali. I luoghi fissi restano sempre uguali, come Soglia.

Si fa dopo il lavoro in corso su Soglia, un bioma alla volta.

## Com'è oggi
- **Generatore**: `BuildFloorGeometry` in `GolaGameMode.cpp`.
  - Il piano è un grande cerchio a caselle, con 10-14 aree naturali in stile Monster Hunter collegate da passaggi: albero minimo più qualche anello.
  - Ci sono affacci sul vuoto, la tana del padrone fatta a mano e l'uscita scavata nella parete.
- **Stanze fatte a mano**: `GolaStanze.cpp` con `Content_Raw\Dati\stanze.txt`.
  - 47 stanze in caratteri ASCII, ciascuna in 8 varianti (4 rotazioni e specchio).
  - Incollate al posto di un'area nel 55% dei casi.
  - Sono piccole e ognuna si appoggia da sola dentro un piano procedurale.
- **Già fissi**: avamposti 20,5 · 40,5 · 60,5 · 80,5 (`GolaOutpost.cpp`), base della setta al piano 50 e covo sotto il cimitero (`GolaCult.cpp`), le tane dei padroni.

## Come diventa

### 1. La sezione
Un pezzo di piano disegnato a mano, grande da 16x16 a 32x32 caselle. Ognuna ha:
- **Pianta**: muri, pavimento, dislivelli (2-3 quote), acqua o lava, affacci sul vuoto.
- **Porte sui bordi**: punti di collegamento in posizioni standard: al centro di ogni lato, e a un quarto e tre quarti sui lati lunghi. Ogni porta ha:
  - un **tipo**: strettoia di roccia (2 caselle), passaggio largo (4), ponte, scala o rampa di dislivello;
  - una **quota**.
- **Ruolo**: accampamento, area di caccia, affaccio sul baratro, nido, uscita, passaggio.
- **Biomi** in cui può comparire.
- **Arredo e luci** già messi a mano (casse, altari, statue, alberi del bioma, punti di raccolta, posti dei mostri).

Varietà: 8 varianti per sezione (rotazione e specchio). In più cambiano a ogni piano l'arredo minore, i mostri, il meteo e la luce.

### 2. L'incastro
Il piano diventa una griglia di posti per sezione dentro il cerchio della Gola (circa 5x5). Il generatore:
1. sceglie il **percorso**: accampamento → aree → uscita, con 1-2 anelli, come oggi;
2. per ogni posto prende una sezione del ruolo giusto le cui porte combaciano con le vicine per tipo e quota;
3. dove due sezioni non combaciano, mette un **intermezzo**.

Una sezione non si ripete nello stesso piano, ed è sconsigliata se già vista nei 2 piani precedenti.

### 3. Gli intermezzi (perché due sezioni sembrino un solo luogo)
Pezzi standard e brevi (4-8 caselle) che cambiano tipo di passaggio o quota, sempre in forme naturali:
- strettoia tra due pareti di roccia;
- frana da scavalcare;
- galleria bassa;
- rampa di detriti per salire o scendere di quota;
- ponte naturale o tronco caduto sopra un crepaccio;
- cengia lungo la parete della Gola.

Regole perché la giuntura non si veda:
- ogni sezione ha una **fascia di bordo** (2 caselle) con roccia e suolo "neutri" del bioma, e la parte caratteristica sta dentro;
- lungo la giuntura, materiali del suolo sfumati e massi, radici o detriti a cavallo del bordo;
- la luce cambia dolcemente, senza un faro per sezione;
- i dislivelli si raccordano sempre con rampe o scale, mai con gradini netti.

### 4. Formato
- **Subito**: un file di testo come `stanze.txt` (`Content_Raw\Dati\sezioni_<bioma>.txt`).
  - Simboli nuovi: porte con tipo e quota (cifre sui bordi), dislivelli, punti mostro, punti di raccolta.
  - Si aggiungono sezioni senza ricompilare.
- **Dopo, con una GPU migliore**: la stessa sezione può avere una mappa vera fatta a mano (Level Instance in `/Game/LaGola/Sezioni/<bioma>/<nome>`), caricata sopra la pianta.
  - Il formato di testo resta la base per l'incastro, quindi il lavoro di oggi non va buttato.

### 5. Quante sezioni servono
Per bioma, minimo:
- 2 accampamenti, 8 aree, 2 affacci, 2 uscite: 14 sezioni (112 varianti);
- 6 intermezzi comuni a tutti.

In tutto circa 140 sezioni più gli intermezzi. Le 47 stanze di oggi diventano arredo dentro le sezioni, oppure piccole aree.

### 6. Sempre uguali (non a sezioni)
Soglia, avamposti 20,5 · 40,5 · 60,5 · 80,5, base della setta (piano 50) e covo della Terza Campana, tane dei padroni, piano del Velluto (69), finale (101).

### 7. Ordine di lavoro (un bioma alla volta, finito bene)
1. **Cripte di Sale (1-10)**: standard delle porte, assemblatore, 14 sezioni e 6 intermezzi. Prove con foto e camminata come un giocatore; giunture invisibili, niente vicoli ciechi, fps come prima.
2. Poi gli altri biomi, uno alla volta, con sezioni nuove disegnate per ognuno.
