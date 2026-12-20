# Gli indizi del Lanternaio

La lanterna sopra la bacheca ha il vetro scuro e il manico fasciato solo
a metà. Il giocatore ritrova quel dettaglio fra le ossa di Elia al piano 70.
Sul bronzo della placca sono incisi il nome, il grado S e le due mezzelune.
Nella tana la luna resta visibile anche quando si abbassano le luci.

## Preparare la scena

Il generatore usa gli utensili della Sala della Custodia e di Varn.

```console
python -B Tools/Blender/lanterna_mezzacorda.py <cartella-nuova>
python -B tests/test_lanterna_elia.py -v
```

Per confrontare i tre file con quelli rigenerati si può impostare
`GOLA_ELIA` sulla cartella `OggettiDungeon/Cenere` prodotta dal primo
comando. L'importazione mantiene i perni originali e una mesh per GLB.
Il caricamento cerca `/Game/Eidolon/Oggetti/<nome>/SM_<nome>`.

| Nome | Punto del mondo in cm | Funzione |
| --- | --- | --- |
| EliaLanterna | Centro Gilda + (−1050, 120, 370) | `GolaLanternaGilda` |
| EliaResti | Terra sotto le ossa di Elia | `GolaRestiElia` |
| EliaLuna | Centro tana + (0, 670, 590) | `GolaLunaBakunawa` |

Le prime due funzioni restituiscono un booleano. La terza restituisce
l'attore mobile a cui la scena di Bakunawa collega il tag e la luce.
Tutte ricevono il GameMode e il punto indicato. Se il modello è assente
o fuori scala, il chiamante mantiene il ripiego. La lanterna è in
`InteriorActors`, gli altri due indizi in `FloorActors`.

## Verifiche in gioco

- Entrare in Gilda. Controllare altezza e attacco al muro sopra la bacheca.
  La lanterna è spenta e l'interazione della bacheca resta libera.
- Entrare nella tana di Bakunawa. Il centro della luna è alto 590 cm.
  Il corpo misura 380 cm e non deve bloccare movimento o telecamera.
- Dopo la vittoria controllare la salita verso il punto (0, 0, 850)
  e il passaggio della luce verso le ossa.
- Avvicinarsi alla placca e al manico. Verificare che il foglio resti
  leggibile, che si veda la corda spezzata e che l'iscrizione non sia
  coperta. Controllare i tre nomi nei messaggi `[ELIA]`.

Le prove fuori motore verificano anche la chiusura della superficie lunare,
la posizione della placca e l'altezza del manico. Non misurano il risultato
della luce nella tana.
