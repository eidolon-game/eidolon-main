# Mantide d’architrave · Il segnale prima della picchiata

[Filmato A/B](proof/motion.mp4) · [GLB animato](LintelMantis.glb) · [Verifiche](proof/checks.json) · [115 pose](proof/samples.csv) · [Ripetere la prova](acceptance.md) · [Indice della campagna](checkpoint.md) · [#146](https://github.com/eidolon-game/eidolon-main/issues/146)

Dopo il completamento dell’Ossario, la [Galleria degli Architravi](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Content/Eidolon/Data/Dungeons/abyss_003_authored.json#L129-L209) introduce una singola Mantide sulla mensola est. Il giocatore deve riconoscere la minaccia anche senza il colore. Il [bestiario](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/art/creatures/first-descent-bestiary.md#L24) descrive due lame che si abbassano prima della picchiata. Questo studio copre i [0,95 secondi del preavviso](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonLintelMantisRules.h#L8-L15) e si ferma sulla posa raccolta.

## Cosa guardare nel [filmato](proof/motion.mp4)

**A**, a sinistra, è il modello statico ricostruito dal catalogo PBR. Si mantiene il suo unico fotogramma per tutto il confronto. **B** parte dalla stessa posa del corpo, con la nuova forma delle lame già visibile. Le spalle si aprono, le articolazioni guidano il movimento in avanti, poi le lame ruotano verso il basso e si assestano. La camera resta ferma. Due passaggi a velocità reale e un terzo a un quarto della velocità, con pause agli estremi.

1. **Dal percorso.** Nella fonte statica le lame rimangono sopra il capo. Nel candidato scendono sotto il torace superiore e liberano la sagoma delle antenne. A 4,95 m in pianta il margine superiore proiettato si abbassa di 31,82 px su 720 fra A e B al fotogramma 46.
2. **Davanti alla mensola.** Le lame originali sono prismi con tratti spezzati. Una sezione curva a spessore variabile e un filo chiaro continuo conservano il profilo a falce durante la rotazione. Il polso si chiude in una coppa di chitina.
3. **Da vicino.** Gli otto denti conici di A intersecano già la lama, ma hanno tutti lo stesso taglio. In B si assottigliano con lunghezze diverse e seguono la curvatura. Le estremità dei sei piedi, sospese di 8,62 mm in A, arrivano al piano di appoggio in B. Stinchi e pivot restano in posizione.

## GLB reimportati · fotogramma 46 di 0–57, circa 0,767 s

| A · Catalogo statico | B · Studio 18 |
|---|---|
| [![Percorso, prima](proof/distance_before.png)](proof/distance_before.png) | [![Percorso, dopo](proof/distance_after.png)](proof/distance_after.png) |
| [![Mensola, prima](proof/perch_before.png)](proof/perch_before.png) | [![Mensola, dopo](proof/perch_after.png)](proof/perch_after.png) |
| [![Dettaglio, prima](proof/close_before.png)](proof/close_before.png) | [![Dettaglio, dopo](proof/close_after.png)](proof/close_after.png) |

Camere, luci, scala e origine identiche per coppia. Le prime due viste ricostruiscono le misure della [mensola](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/scripts/create_lintel_floor.py#L68-L82), con materiali e luci di studio. Il primo piano e il filmato usano un piano libero. Il set resta esterno al GLB.

## Quanto costa

| Misura | A | B |
|---|---:|---:|
| Triangoli | 56.136 | 56.488 |
| Vertici glTF | 39.102 | 36.638 |
| Primitive glTF | 84 | 7 |
| Materiali / immagini incorporate | 7 / 14 | 7 / 14 |
| Ossa / clip | 0 / 0 | 7 / 1 |
| Byte | 16.107.132 | 16.721.104 |

**+352 triangoli e +613.972 byte.** Le mappe sono le stesse. I segmenti della corazza sono raggruppati per materiale e assegnati rigidamente alle ossa. Il conteggio delle primitive descrive il file. I costi di skinning, rendering e memoria richiedono una misura in Unreal. Le quattordici immagini pesano già sul controllo, non è stato preparato un LOD.

**Provenienza e limiti.** [Cinque sorgenti originali verificati](manifest.json). L’ordine dei vertici delle sfere risultava variabile nel generatore Blender. La [ricostruzione](build.py) lo stabilizza prima della finitura. Il blob Git di A è diverso dalla [voce storica](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/migration/file.tsv#L1779). Il confronto usa il controllo rigenerato. Il torace cilindrico, gli occhi e le ali del prototipo restano riconoscibili. La clip riguarda solo le due braccia. Picchiata, ombra sul bersaglio, audio, atterraggio e recupero restano fuori prova.

**In attesa di QA di Simba. Import UE 5.9.0 e prova in gioco NON ESEGUITI.** Verificare con Brendon la scala dell’attore, il momento in cui viene fissata la direzione, le occlusioni e le collisioni prima di considerare l’integrazione.
