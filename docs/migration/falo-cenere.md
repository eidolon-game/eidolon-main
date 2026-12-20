# Il falò della piazza

Nel progetto migrato il braciere di Soglia è `SM_Abyss001_CheckpointBrazier`. La versione precedente cercava le particelle di un altro modello. Il nuovo componente si lega al treppiede esistente e segue il terreno, anche se la posizione del falò viene corretta dopo la costruzione del borgo.

Nove lingue di fuoco, sedici braci e undici faville condividono una sezione. Il movimento è calcolato dal materiale, senza attori aggiuntivi, collisioni o luci puntiformi. Il punto per riposare e salvare rimane quello del gioco.

## Aggancio

In testa alla funzione locale `GolaFiammeFalo` di GolaGameMode, prima del controllo su `SM_Fire_Pit`, aggiungere queste due righe.

```cpp
extern bool GolaFaloCenere(AActor*);
if (GolaFaloCenere(Fire)) return;
```

Per gli altri modelli il codice esistente continua normalmente. Per ripetere una foto senza l'effetto sul braciere usare `-nofalocenere`.

Nel lotto dei materiali eseguire `prepare()` del file `Content/Python/gola_falo_cenere.py`. Usa il costruttore condiviso con i ceri e salva il proprio materiale `/Game/LaGola/Materiali/M_GolaFaloCenere`. I materiali esistenti non vengono sovrascritti. Non occorre importare altri modelli. Senza il materiale del falò rimangono le nove fiamme se sono disponibili i materiali di riserva della cappella.

## Confronto in partita

Attendere gli shader. Verificare `[FALO] modello=SM_Abyss001_CheckpointBrazier fiamme=9 braci=16 faville=11 triangoli=2352 materiale=bivacco`. Fotografare il piede e la sommità del braciere, girargli attorno e allontanarsi oltre sessanta metri. Riposare, salvare, rientrare dal primo piano e controllare che le fiamme restino singole.

Per la verifica fuori dal motore eseguire `tests/test_falo_cenere.py` e `tests/test_ceri_cenere.py`. La variabile `GOLA_BRACIERE` indica il percorso degli originali FBX e GLB senza estensione, `GOLA_CAPPELLA` la cartella degli arredi e `GOLA_DXC` il compilatore DirectX.
