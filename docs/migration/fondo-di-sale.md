# Il Fondo sotto Soglia

Al piano 101 ritornano gli oggetti descritti in [Indizi per piano](../gola/Docs/Lore/INDIZI_PER_PIANO.md). Sotto una campana di ossidiana senza batacchio c'è il letto vuoto. Sette fogli ripetono lo stesso disegno. La copertina del registro rimanda al covo della setta al piano cinquanta. La sola pagina rimasta contiene nove lune e il primo nome è stato raschiato. L'arco allentato appartiene a Mira.

## Preparazione

Eseguire in una cartella di lavoro esterna al deposito con Python 3 e la sua libreria standard.

```powershell
python -B Tools/Blender/fondo_di_sale.py $destinazione
$env:GOLA_FONDO = $destinazione
python -B tests/test_fondo_sale.py -v
```

La sottocartella `OggettiDungeon/Cenere` riceve cinque GLB con texture interne. Il generatore conserva gli originali ed esige una destinazione diversa se cambiano i dati. Usare l'importazione mirata degli oggetti con trasformazione e origine originali. Il percorso finale di ciascuna forma è `/Game/Eidolon/Oggetti/<nome>/SM_<nome>`.

| Nome | Triangoli | Collocazione |
| --- | ---: | --- |
| FondoSale | 8 224 | Cento segni e dieci inserti, altezza massima 2,7 cm sopra il suolo |
| FondoVolta | 56 622 | Ventotto campate, sette aperture alte, oculo a 27 m |
| FondoCampana | 18 358 | Labbro a 615,3 cm e tre tiranti alla calotta |
| FondoMemorie | 7 948 | Registro e disegni fuori dalla base della culla, sopra gli intarsi |
| FondoArco | 1 306 | Ai piedi di Mira soltanto se la sua figura è presente |

Il carico massimo è di 92 458 triangoli e 34 sezioni nei cinque modelli, culla già presente esclusa. Le cinque luci sono componenti senza ombre, eliminate insieme al pavimento. Nel finale cantato conservano il rapporto di luminosità previsto dalla scena originale.

## Raccordo

In `EnterFinale` lasciare al loro posto il cilindro portante, le ventotto pareti, la collisione della culla e la figura di Mira. Spostare la precedente luce di riserva subito dopo la creazione di Mira e prima di `MzIngresso`.

```cpp
extern bool GolaFondoSale(AGolaGameMode* GM, const FVector& Centro);
if (!GolaFondoSale(this, GOF))
{
    // Creare qui la luce di riserva del finale esistente.
}
```

Il gruppo usa `InteriorActors`. Un secondo richiamo al medesimo centro non crea copie. Se un modello necessario è assente, ha materiali mancanti o un'origine diversa, l'intera stanza originale rimane disponibile. In caso di errore durante la posa il gruppo parziale viene distrutto prima della restituzione. La funzione lascia intatte le collisioni, le scelte, i tempi e il salvataggio.

## Riscontro in partita

1. Entrare con Mira dopo l'importazione. Cercare `[FONDO_SALE] riserva=0 parti=5/5 arco=1`. Senza Mira aspettarsi `parti=4/4 arco=0`. La culla resta a 6 metri dal centro verso nord.
2. Acquisire la vista di ingresso, un primo piano dei fogli e il pavimento dal lato opposto. Controllare sulle immagini a freddo e a caldo che il sale non copra le pagine, che lo sfondo non presenti scacchi e che si distinguano i due corpi.
3. Scendere con il canto e verificare `canto=1`. Nel percorso normale confrontare tempi dei fotogrammi e traiettorie durante il duello a vita piena.
4. Uscire e rientrare da un salvataggio di prova. Confermare che la stanza non si duplichi, che le sue luci non seguano il giocatore a Soglia e che la salita resti libera.

Le prove geometriche usano i punti della ripresa reale all'ingresso. La resa, le animazioni dei corpi e il costo delle luci richiedono un passaggio nel motore.
