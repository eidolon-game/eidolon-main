# Prima Discesa • architettura e contratti implementati

Dal modulo runtime Eidolon, UE 5.6, `-EidolonAuthoredCampaign` seleziona lo slot dedicato. Il launcher specifica anche la mappa. Il GameMode della mappa governa gli attori, il sottosistema della GameInstance detiene lo stato tra cambi di livello. La modalità Arena resta un percorso diverso con il vecchio obiettivo numerico. La nuova interfaccia legge obiettivo e distanza dai due GameMode attraverso `FirstDescentDestination`. La direzione dipende dalla camera e la distanza è orizzontale in metri. Non calcola un percorso né autorizza l'interazione.

## Sequenza verificabile

La famiglia apre il capitolo 1. Tre battute in ordine (Darius, Elara, Lyra), una sola ancora `veyr_farewell`. La conferma salva l'ingresso nel capitolo 2. Il payload corrisponde esattamente a `Source/Eidolon/Quest/EidolonFirstDescentRules.h`. Campi chapter 2, quest mq_02, cursore atteso, nome, produttore e target. `EidolonDescentScene.h` aggiunge il controllo della mappa al contratto. Tutte le mappe sotto /Game/Eidolon/Maps. I nomi visibili non sono chiavi.

| Cursore prima | Evento • produttore | Target logico | Mappa e prova locale |
|---:|---|---|---|
| 0 | guild_register • GuildRegistration | valdris_guild | ValdrisPrologue, guild_registration in portata |
| 1 | abyss_floor_1 • LevelTravel | abyss_001 | AbyssFloor001, arrivo presso abyss_001_entry |
| 2 | tutorial_monster_defeated • Encounter | tutorial_arena | AbyssFloor001, morte dei due attori attivi in ordine, callback prima della distruzione |
| 3 | first_anomaly • StorySequence | anomaly | AbyssFloor001, osservazione e conferma presso first_anomaly |
| 4 | surface_return • LevelTravel | valdris_abyss | ValdrisPrologue dopo richiesta dal surface_exit, con tentativo ripetibile |
| 5 | dormitory_night • StorySequence | guild_dormitory | ValdrisPrologue, interazione al dormitorio |
| 6 | noah_reveal • StorySequence | veyr_house | ValdrisPrologue, porta veyr_reveal_door |

Portata 220 cm in città e 180 cm nel dungeon. Confermare attore, mondo, controllo del giocatore e linea di vista. Il produttore resta responsabile della validità fisica. A ogni passo il sottosistema duplica lo stato e pubblica il risultato solo dopo WriteCheckpoint riuscito. Il cursore è la ricevuta per i sette eventi lineari. Alla rivelazione il medesimo snapshot contiene il cursore 7, chapter_2_resolved, il capitolo 3, la memoria family_before_noah, il flag noah_present e la revisione incrementata. Un fallimento mantiene il vecchio stato in memoria. Questa strategia non dimostra atomicità del file su arresto improvviso. Lo schema 1 resta invariato. La richiesta di ritorno, le battute in corso e la prima uccisione sono transitorie. Una chiusura prima della conferma può richiedere di ripetere il tratto.

La grata è decorativa, la collisione resta nativa. Si apre a cursore 3 o 4 nel capitolo 2 e a cursore 7 nel 3. Il giocattolo dipende da cursore 7, capitoli 3–21 e memoria e presenza confermate. L'ispezione del giocattolo nel capitolo 3 ripete solo testo. Il caso successivo alla scomparsa del capitolo 22 richiederà regole dedicate. Non anticipare l'origine delle alterazioni. Le battute aggiunte sono una proposta prototipale e non riscrivono story.md. Il ritorno successivo con Riven porta alla Gilda e al capitolo 4. Il ramo non offre un percorso giocabile completo oltre i piani prodotti.

## Contratto di produzione

1. **18 → 16/17.** Il generatore tools `environment/build_first_descent.py` produce i cinque GLB locali e copia due WAV verificati nel lotto game `ContentSource/FirstDescent`. Provenienza interna. Il manifest schema 1 lega il JSON del piano e il master del Crawler alle SHA-256, dimensioni, triangoli, UV/tangenti e cue. Metri in Blender, centimetri UE. X UE = −Y Blender, Y UE = −X Blender, Z invariata. Il posizionamento applica poi yaw 90° a casa e 180° al piano. Origini casa (−1370, −630, 0), cancello (2000, 500, 0). Le mappe usano gli stessi volumi testati offline. Non duplicare il master né i collider.
2. **17 → 01/02/06.** Il commandlet carica le risorse con `scripts/first_descent_art.py`. Verifica il lotto, rifiuta import ambigui e materiali predefiniti e allinea ogni gruppo con la stessa permutazione degli assi. Un attore nascosto fornisce la mesh del nemico, distinta dalla sfera di collisione. Il segnale della preparazione usa il tempo dell'attacco già esistente. Dati mancanti, sfera visibile o una grata disallineata sono difetti di M2.
3. **15 → 01/05.** Ambienza stereo 48 kHz PCM16 di 12 s in loop al piano 1. Tema originale di 21 s all'evento di rivelazione confermato. Nessuna riproduzione del tema causata dal solo caricamento. Didascalia dell'anomalia senza parole comprensibili. Missaggio e uscita dalla mappa da verificare.
4. **19 → 20.** La procedura di cook richiede l'elenco ordinato completo a partire da Valdris, piani contigui da 001 ed esistenza dei package non vuoti. Dopo il cook il wrapper verifica anche launcher, eseguibile, PAK e archivio. Il controllo file non dimostra la presenza effettiva di ogni asset nel processo in esecuzione. Per il rilascio conservare i log del gioco installato.

[Avvio e consegna](../production/first-descent.md) · [Criteri di qualità](../art/first-descent-targets.md) · [Contratti proposti dagli altri reparti](../production/dependencies.md)
