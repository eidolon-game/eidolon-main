# Zecca d’ossario · Il preavviso del balzo

[Filmato affiancato, 6,77 s](proof/motion.mp4) · [GLB a due clip](OssuaryTick.glb) · [Misure](proof/checks.json) · [Appoggi per istante](proof/contacts.csv) · [Prova ripetibile](acceptance.md) · [Percorso e dipendenze](checkpoint.md) · [#144](https://github.com/eidolon-game/eidolon-main/issues/144)

Nella [nicchia del piano 2](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Content/Eidolon/Data/Dungeons/abyss_002_authored.json#L125-L200) il giocatore deve poter riconoscere il caricamento anche senza affidarsi al colore. La [camminata S06](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/production/recupero-s06/HANDOFF.md#L19-L33) ha già un corpo articolato e otto appoggi. Mancava una posa che annunciasse il balzo durante i [650 ms previsti](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Dungeons/EidolonOssuaryTickRules.h#L7-L15).

**A** mostra i primi 650 ms di `S06_Approach_15s`, quando la creatura respira sul posto. **B** usa `Tick17_Windup_065`, una seconda clip sullo stesso scheletro. Inizio identico. Entrambe le versioni provengono dai GLB riaperti in Blender. Il filmato ripete la prova due volte a velocità reale e una a un quarto della velocità, con brevi pause agli estremi. Le camere restano ferme. Nessun audio, salto, impatto o simulazione del combattimento.

## La posa a 0,55 s

| A · S06 rigenerata | B · Studio 17 |
|---|---|
| [![Vista del percorso A](proof/distance_before.png)](proof/distance_before.png) | [![Vista del percorso B](proof/distance_after.png)](proof/distance_after.png) |
| [![Nicchia A](proof/niche_before.png)](proof/niche_before.png) | [![Nicchia B](proof/niche_after.png)](proof/niche_after.png) |
| [![Profilo A](proof/profile_before.png)](proof/profile_before.png) | [![Profilo B](proof/profile_after.png)](proof/profile_after.png) |

1. **A distanza, 3,86 m in pianta.** Nel riposo la linea delle placche resta alta. Dopo il breve scatto iniziale il dorso scende dietro le articolazioni. A 1280 × 720 il margine superiore proiettato della mesh passa da 295,47 a 314,48 px. Il cambio di profilo resta visibile anche quando si distinguono poco le mandibole.
2. **Dalla nicchia, 2,49 m.** Il muso di partenza è raccolto e i due uncini della bocca quasi si toccano. La testa ora si orienta sulla linea del balzo e si apre la pinza. La distanza tra i due vertici anteriori tracciati passa da 61,8 a 183,5 mm.
3. **Di lato, 1,69 m.** In A le zampe sostengono il ventre alto. In B il corpo arretra e si raccoglie sulle coppie posteriori, le anteriori si distendono e le punte restano a terra. Si vede una breve tenuta prima del distacco previsto. Il movimento termina sulla posa caricata.

Le due viste in contesto ricostruiscono in studio la sola nicchia da [misure di progetto](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/scripts/create_ossuary_floor.py#L63-L81). Pareti, set di luci e camere servono al confronto. La mappa rimane `authored_graybox_unintegrated`. Il protagonista, le occlusioni della camera e le luci di gioco sono fuori prova. In primo piano resta la striatura molto marcata della cheratina S06.

## Costo e integrità

| Voce | A | B |
|---|---:|---:|
| Triangoli / vertici glTF | 38.888 / 25.265 | 38.888 / 25.265 |
| Ossa / materiali / PNG 2048² | 29 / 1 / 3 | 29 / 1 / 3 |
| Clip | 1 | 2 |
| GLB in byte | 16.785.772 | 16.811.032 |

Incremento di **25.260 byte** sul limite concordato di 131.072. [Sorgente del movimento](windup.py) e [assemblaggio](build.py) conservano la camminata, i triangoli, i pesi attivi e i pixel. La clip aggiunge 40 chiavi per canale a 60 Hz, senza animare la radice o la scala. Su 79 pose per GLB lo scudo scende al massimo di 75,76 mm e arretra di 75,30 mm in B. Lo spostamento massimo dei vertici di appoggio è 0,0462 mm arrotondato per eccesso. Zero intersezioni rilevate fra zampe distinte nel campionamento. Nessuna misura del tempo GPU o della memoria in Unreal.

**Provenienza.** Il [modello procedurale originale](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/recovery/secondary/tick/build.py) e le mappe provengono dalle quattro ricette Eidolon fissate nel [manifesto](manifest.json). Il controllo A è una ricostruzione ripetibile. La sua impronta differisce dal [riferimento storico S06](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/production/recupero-s06/FONTI.md#L27) pur coincidendo dimensione del file, conteggi e tre impronte PNG. [Impronte e limiti](acceptance.md). Solo B è incluso nella bozza. Nessuna modifica a sorgenti storici, mappe, collisioni o logica.

**In attesa di QA.** Import UE 5.9.0 e prova in gioco **NON ESEGUITI**. Prima di qualsiasi impiego rimangono da verificare in particolare l’altezza del marker, la scala del volume, il raccordo al salto e il costo.
