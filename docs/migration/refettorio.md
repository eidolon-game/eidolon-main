# Il refettorio dei monaci

La mensa ha sette scodelle. Una è capovolta, il pane è ormai duro e un punto d'ottone tiene insieme la pietra crepata. Il sole a sette raggi sul telo della mensa ricompare sulla chiave di volta del camino. La pentola resta sospesa sopra i legni freddi. Il fuoco utilizzabile è quello della Gilda.

## Preparare i due modelli

Dalla radice del progetto scegliere una directory di lavoro nuova su D. Il generatore usa Python e i moduli esistenti della Custodia. Funziona senza aprire Blender.

```powershell
python -B Tools/Blender/refettorio_dei_monaci.py $env:GOLA_REFETTORIO
python -B tests/test_refettorio.py -v
```

I file finiscono sotto `OggettiDungeon/Cenere`. Il programma riusa soltanto copie identiche. Il confronto con i GLB è attivo quando è definita `GOLA_REFETTORIO`. Per verificare anche le piante impostare `GOLA_DATI` sulla cartella privata che contiene le tre raccolte delle Cripte e `GOLA_TEST_CAMPO` sulla cartella di `test_campo20.py` e `test_fuoco20.py` del ramo di integrazione.

| Modello | Triangoli | Materiali | Ingombro fisico in pianta |
| --- | ---: | ---: | ---: |
| RefettorioMensa | 5.868 | 7 | 486 × 150 cm |
| RefettorioCamino | 6.744 | 8 | 354 × 78 cm |

Un solo attore per mensa, panche comprese. Una sola collisione per pezzo. Ogni attore ha il suo limite in `GetComponentsBoundingBox(true)`. Nessuna luce aggiunta. Il camino è rivolto verso −Y nella geometria locale.

## Inserimento

Usare l'import mirato degli oggetti di Cenere. Le mesh attese sono `/Game/Eidolon/Oggetti/RefettorioMensa/SM_RefettorioMensa` e `/Game/Eidolon/Oggetti/RefettorioCamino/SM_RefettorioCamino`. La raccolta dei segni `=` in `GolaSezioniPunti` richiede la modifica alle sezioni di #82. Serve anche il raccordo dell'accampamento. Dichiarare la funzione prima della chiamata.

```cpp
extern void GolaRefettorio(AGolaGameMode*, int32, FIntPoint, FIntPoint, const FVector*);
```

Dopo l'inserimento della cassa e prima della scelta delle risorse raccoglibili, conservare l'intervallo appena aggiunto a `FloorActors`.

```cpp
const int32 PrimaMensa = FloorActors.Num();
GolaRefettorio(this, F, MzPostoCassa, CasellaFuoco, bMzMontata ? &MzCentroTenda : nullptr);
const int32 DopoMensa = FloorActors.Num();
```

Nel calcolo delle posizioni di erbe, vene e ossa scartare gli ingombri di `[PrimaMensa, DopoMensa)` con spazio sufficiente per la raccolta. I due tag sono `GolaMensa` e `GolaCaminoSpento`. La distruzione segue quella degli altri attori del piano.

## Controlli

- Solo zona iniziale di 20 × 20 caselle dei piani 1–10. La firma completa di 48 segni distingue le tavole dai ponti. Sono ammesse le rotazioni e le riflessioni della pianta.
- Il centro della sala mantiene liberi due corridoi perpendicolari larghi almeno 15,94 e 8,90 metri. Il codice tutela inoltre traiettoria d'arrivo, salita, nicchia d'uscita e accesso, percorso, cassa, focolare della Gilda, tenda e interazioni già presenti.
- Ogni appoggio richiede spazio, altezza libera e dislivello massimo di 6 cm. In caso di dati mancanti o di ostacolo si omette la parte non posabile.
- Il controllo sulle piante confronta le caselle raggiungibili prima e dopo l'arredo per 64 configurazioni dell'accampamento. In gioco verificare il riepilogo `[REFETTORIO]`, la raccolta ai due capi delle panche, il passaggio a piedi verso la scala e la rimozione dell'arredo al cambio di piano. Un test numerico da solo non certifica la visuale o la navigazione Unreal.
