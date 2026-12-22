# Prova di accettazione · superficie delle Catacombe

**UE 5.9.0, profilo GPU, partita e packaging Win64 NON ESEGUITI.** Il confronto riguarda l’involucro visivo nel primo incontro. Brendon è il referente dell’import e del collaudo in Unreal. Coordinare la finestra con [#91](https://github.com/eidolon-game/eidolon-main/issues/91), [#92](https://github.com/eidolon-game/eidolon-main/issues/92) e il playtest. Simone rimane l’unico referente dell’eventuale integrazione. La richiesta corrente termina alla revisione di Simba.

## Corrispondenza

Sul [ticket #120](https://github.com/eidolon-game/eidolon-main/issues/120) collegare il commento **CONSEGNATO** e confermare **PRESO IN CARICO** sullo stesso commit e file. Verificare [impronte](SHA256SUMS) e [manifest](manifest.json) nel checkout della consegna.

| File | Byte | SHA-256 |
| --- | ---: | --- |
| `ContentSource/FirstDescent/SM_Descent_Catacombs.glb` | 11 166 556 | `98d523780eac91eb0f8a7c00cafde4f4da5f81f4d092c18b8580a59fe9376b43` |
| `ContentSource/ReviewCatacombStone/Catacombs.glb` | 11 144 780 | `5047e48db1884460c6e3e1a69be1234049ddf6743e22537a26ec44cbff4a2d78` |

Il nodo interno, i nomi degli slot e i nomi delle immagini sono volutamente gli stessi. Preparare due destinazioni distinte in una copia isolata autorizzata, con cartelle separate anche per materiali e texture. Controllare che la cache dell’importatore non colleghi per nome le immagini dell’altra versione. Non sovrascrivere file né cambiare il manifest ufficiale. La [verifica di produzione](../../scripts/first_descent_art.py#L25-L54) confronta l’impronta del master.

## Prove da registrare

1. **Import.** Indicare versione, build, opzioni Interchange, impostazioni di compressione, piattaforma e avvisi. Confrontare il nodo `SM_Descent_Catacombs`, 89 340 triangoli, cinque sezioni, pivot e dimensioni. Seguire la conversione assi del progetto. Limiti del manifest in cm da (−1214,2, −914,2, −12,8) a (2014,2, 514,2, 318). Nessun cambio previsto ai volumi o al posizionamento di `abyss_001_shell`.
2. **Materiale.** UV0 ripetute anche sotto zero e oltre uno. Controllare spazio sRGB della base, normale tangente, orientamento del verde secondo la conversione glTF, rugosità G e metallo B lineari. Le quattro tinte di pietra devono condividere le sole tre immagini `stone-0.8-0` da 512². Verificare i fattori di tinta in [build.py](build.py) e il fattore della normale 0,87. Il bronzo mantiene le tre immagini e i parametri originali. Verificare che non compaiano sezioni o texture duplicate e che il motore non ricalcoli una diversa UV0.
3. **Resa.** A parità di inquadratura, luci, esposizione e attori, confrontare i piedi dello Strisciante, la zona di passaggio tra Kael e la grata e i corsi a sinistra del varco. Usare la grata del pacchetto base per entrambe le letture. Ripetere con l’esposizione del gioco. Controllare se il riflesso freddo a terra distrae dai segnali di attacco o sembra un indicatore. Esaminare anche le pareti lontane, gli smussi, il soffitto connesso e la transizione tra mipmap durante l’avanzamento e la schivata. L’intervento riguarda tutto l’involucro, inclusa la parte oltre la grata.
4. **Costo e partita.** Rilevare hardware, risoluzione, qualità, memoria texture e streaming, sezioni, chiamate di disegno e tempi GPU su passaggi ripetuti a cache calda. Le mappe hanno dimensioni invariate, la scala UV più fitta può cambiare le mipmap residenti. In ambiente di prova autorizzato verificare lettura e appoggi con i personaggi reali, percorso e varco. L’involucro decorativo e le [collisioni della sala](../../scripts/create_first_descent_floor.py#L156-L198) sono distinti.

Registrare sul medesimo ticket **ESITO** con revisione, prove, valori e limiti separando import, resa, costo e partita. Usare **NON ESEGUITO** per le prove omesse. Il passaggio **RICEVUTO** spetta a Simone dopo il riscontro di Brendon. Nessun merge richiesto.
