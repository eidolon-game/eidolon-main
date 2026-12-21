# Il patto di Ardovan

Il primo re tende le due mani vuote. Sulla spalla resta una terza mano con un anello di verderame. Il fregio dei nani riporta due volte lo stesso sovrano, prima con il fagotto e poi a mani vuote. La guglia scheggiata e la pietra verde tornano sull'oggetto recuperato dal giocatore.

## Geometrie

```sh
python Tools/Blender/patto_ardovan.py <cartella-privata>
python tests/test_patto_ardovan.py -v
```

La sottocartella generata è `OggettiDungeon/Cenere`. Per confrontare i modelli con le copie locali, impostare `GOLA_ARDOVAN` sulla cartella privata. Il generatore conserva file coincidenti e si ferma se trova dati diversi. Usa solo la libreria standard e gli strumenti di pietra di Varn e della Custodia. Importare i tre oggetti con le stesse impostazioni degli arredi di Cenere. Il gioco li cerca come `/Game/Eidolon/Oggetti/<nome>/SM_<nome>`.

| Nome | Triangoli | Origine e orientamento |
| --- | ---: | --- |
| ArdovanRe | 21.052 | Piedi a quota zero, sguardo verso −Y. Altezza 353,83 cm. |
| ArdovanRilievo | 3.936 | Centro del retro, fronte verso +X. Larghezza 130 cm, altezza 82 e profondità 12,85. |
| ArdovanCorona | 3.332 | Centro del bordo inferiore. Altezza 24,35 cm, interno aperto. |

## Raccordo

Le tre funzioni restituiscono l'attore registrato in `FloorActors` oppure `nullptr` se la geometria manca, è incompatibile o ha perso i materiali.

```cpp
AActor* GolaStatuaArdovan(AGolaGameMode* GM, const FVector& Piedi);
AActor* GolaIncisionePatto(AGolaGameMode* GM, const FVector& Centro, float Yaw);
AActor* GolaCoronaPatto(AGolaGameMode* GM, const FVector& Suolo);
```

- In Piazza Reale conservare il basamento da 240 × 240 × 120 cm. Usare la quota del terreno al centro più 120 cm. Il tag `GolaNoTerreno` evita un secondo sollevamento. L'originale può essere usato se il modello manca.
- Orientare il retro del pannello sulla parete della Cripta con asse +X verso la zona percorribile. Passare `Yaw` in gradi. Restano a carico del chiamante il sostegno e l'interazione.
- Al ritrovamento della corona lasciare libera la parte anteriore verso −Y. Il castone è decentrato di pochi centimetri rispetto alla fascia.

## Riscontro in partita

Cercare `[ARDOVAN]` con nome, posizione, direzione e `quote=OK`. Dal cartello di Piazza Reale guardare entrambe le mani tese e la spalla a destra dello spettatore. Nella Cripta controllare sagome, visibilità laterale e accesso alla parete. Al ritrovamento verificare la guglia spezzata. Dopo l'uscita e il rientro verificare che sia presente un solo esemplare per sito. Le prove geometriche includono quattro proiezioni dal lato del cartello, senza ombre, interfaccia o altri attori.
