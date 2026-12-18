# EIDOLON · Revisione indipendente della direzione visiva

**Proposta alla direzione e alla squadra di sviluppo.** Verificare la Prima Discesa attraverso due momenti del capitolo 2. Alla porta dei Veyr si deve capire perché Kael si ferma mentre il resto della famiglia continua a vivere normalmente. Al primo piano dell’Abisso si deve intuire quando spostarsi prima che il Crawler colpisca. Ripetere entrambe le prove alla distanza della camera giocabile per giudicare recitazione, scala e materiali.

**Decisione consigliata.** Tenere il canone, le regole e i livelli di prova. Rinviare la rifinitura dei lotti successivi finché una stanza e un incontro non reggono in movimento nel pacchetto Win64. Consentire intanto scrittura, registri e prototipazione reversibile. La qualità AAA rimane un obiettivo. Nessuna evidenza qui permette di certificare M1, M2 o M4, né di ricondurre le lacune a uno specifico modello generativo.

Questa revisione non modifica i criteri del progetto. Ogni scelta di regia, soglia numerica nuova e stima di lavoro qui sotto è una proposta. Implementazione, approvazioni e integrazione restano alla squadra di sviluppo e al direttore.

## 1 · Che cosa esiste davvero

| Repository | `main` e checkout iniziale `work` | `integration/studio` | `studio/cloud-foundation` | Markdown main / integrazione / Cloud |
|---|---|---|---|---|
| Docs | `857df18` | [de96384](https://github.com/eidolon-game/eidolon-docs/tree/de96384c68a9758321e43a21de5183cd3a79432e) | [bfd1fdc](https://github.com/eidolon-game/eidolon-docs/tree/bfd1fdcd97c18706aa3b871cad7301357aaf8f9a) · +27 commit | 7 / 18 / 40 |
| Game | `a850fa3` | [82dc045](https://github.com/eidolon-game/eidolon-game/tree/82dc0451c7f00ea090249fa4dfb22e7941da0ac7) | [863c0e1](https://github.com/eidolon-game/eidolon-game/tree/863c0e14770bf5b4361c750bc9a2bda28c209f97) · +31 | 5 / 8 / 13 |
| Tools | `13abd66` | [b0b03fc](https://github.com/eidolon-game/eidolon-tools/tree/b0b03fccc9dc76cc0334e08ba75d9e24e3578315) | [fbe3975](https://github.com/eidolon-game/eidolon-tools/tree/fbe3975cad233f2cd7542de212f8f8d72f51c528) · +30 | 4 / 5 / 17 |

La [decisione D001](https://github.com/eidolon-game/eidolon-docs/blob/de96384c68a9758321e43a21de5183cd3a79432e/production/decision-log.md), il [piano](https://github.com/eidolon-game/eidolon-docs/blob/de96384c68a9758321e43a21de5183cd3a79432e/production/integration-plan.md), le consegne di 00 e i tre `AGENTS.md` di Cloud indicano `integration/studio` come base sperimentale. I tre rami Cloud ne discendono. Nessuno è la testa di una PR rilevata. Su `main` i README descrivono il bootstrap. Gli `AGENTS.md` si trovano su Cloud, assenti nelle tre basi di integrazione.

- **Integrato nella base sperimentale.** Game contiene le teste delle PR [#4](https://github.com/eidolon-game/eidolon-game/pull/4) → [#5](https://github.com/eidolon-game/eidolon-game/pull/5) → [#6](https://github.com/eidolon-game/eidolon-game/pull/6), fino a `fc9cf93`. Include Arena, codice della campagna e dati dei 26 capitoli. Non riapplicare la catena. Le teste Game #21, Docs #15 e Tools #12 coincidono con le rispettive basi. Docs contiene canone e coordinamento del progetto. Tools contiene il validatore di struttura.
- **Tracciato separatamente.** Cloud aggiunge il piano creativo, il registro, la revisione artistica, mappe descritte da generatori, codice di gioco, test e studi Blender. Nella fotografia analizzata Game Cloud ha 21 piani dell’Abisso descritti individualmente oltre a Valdris. I piani fino al 60 citati nei documenti includono pianificazione. I 200 grafi dei dungeon non dimostrano 200 livelli giocabili distinti.
- **Proposte.** Confrontati con Git gli SHA delle 53 PR GitHub aperte, tutte draft, 18 Docs, 21 Game e 14 Tools. Sei teste sono già raggiungibili dalla rispettiva base, 47 non lo sono. Questa è una verifica di ascendenza. Alcuni contenuti coincidono anche in assenza del commit. Ad esempio il JSON di `abyss_001` di Game #16, spostato da `Source/Eidolon/Dungeons/Data` a `Content/Eidolon/Data/Dungeons` su Cloud, ha lo stesso SHA-256 `6ed1c19422a6e31b783b2e80725a310bb3737a2a77f71430ed56d671c4fd5eaf`. Confrontare i singoli file prima di integrare.
- **Scostamento da registrare.** Per le 17 PR Docs specialistiche GitHub riporta come base `1050aa9763a353b81709794d9b17b081f66056ec`, otto commit dietro `de96384`. La base comune effettiva di alcune proposte è ancora precedente. Il registro Cloud descrive una fotografia precedente alla pubblicazione dei tre rami Cloud. L’allegato A distingue le basi, inventaria 62 rami e 179 coppie distinte repository/percorso Markdown e conserva gli SHA delle 53 proposte. La lettura approfondita riguarda canone, coordinamento, specifiche, consegne e flussi visivi della Prima Discesa, con confronti mirati sugli altri biomi. Non è una revisione integrale di ogni diff di gameplay.

## 2 · Identità visiva e continuità

Il [canone, righe 19–37 e 73–169](https://github.com/eidolon-game/eidolon-docs/blob/de96384c68a9758321e43a21de5183cd3a79432e/narrative/story.md#L19-L169) ha blob Git `1472f5be51fcfff4c7020d14cc70ab1723ac8104`, identico su tutti i rami che lo contengono. Valdris è prospera e medievale. La prima muraglia copre l’orizzonte. L’ordine della Gilda appare rassicurante. Non anticipare seconda cinta, Giganti, dèi, Cuore o vera funzione dell’Abisso. Conservare i dieci atti, 26 capitoli, due dungeon da 100 piani, quattro finali e rivelazioni successive. La parola *Ricorda* appartiene al mostro senza nome del piano 90.

Kael ha 19 anni. Alla partenza saluta Darius, Elara e Lyra. La Gilda lo registra. Al primo piano si combatte, poi un dolore, una breve deformazione e una voce incomprensibile. Rientro, notte al dormitorio, casa la mattina successiva. Noah, tre anni, apre, corre e abbraccia Kael. Solo Kael non lo riconosce. Niente bagliore, presagio o segno malvagio sul bambino. La vita di casa rende plausibili giocattoli, vestiti, disegni e documenti. Il capitolo 3 prosegue con Riven. In seguito il ripostiglio del capitolo 22 va distinto dal rientro e dal ricongiungimento nell’Oblio. Vareth rimane distinta dalle sette città note.

**Traduzione in immagini.** Una riparazione sul legno della porta e il gesto consueto di Elara offrono riferimenti stabili nelle due visite. Proporrei un bordo di ferro ribattuto dalla parte della fucina e una zona di intonaco a calce levigata all’altezza delle mani. La Gilda ripete l’accuratezza delle giunzioni a scala pubblica. Nelle Catacombe la stessa abilità costruttiva si intuisce nel passaggio e nello scarico dell’acqua, senza svelare la provenienza. La luce segue aperture, focolare e lampade. Le ombre della cinta entrano nella casa. Conservare il colore naturale del lino, del legno e della pelle anche in penombra.

La [direzione creativa Cloud](https://github.com/eidolon-game/eidolon-docs/blob/bfd1fdcd97c18706aa3b871cad7301357aaf8f9a/production/creative-direction.md) chiede solennità e abiti costruiti a strati, armi leggibili, creature distinguibili in movimento, Giganti percepibili attraverso scala e inerzia, Titani definiti dagli elementi. Tradurre i riferimenti in indumenti che tirano dove caricano peso, una spada da recluta riconoscibile dal fianco, un attacco riconoscibile dalla testa. Mantenere originali volti, motivi, simboli e sagome. Il [registro Cloud](https://github.com/eidolon-game/eidolon-docs/blob/bfd1fdcd97c18706aa3b871cad7301357aaf8f9a/production/asset-register.md) distingue quantità e percorso di approvazione. Le 325 voci di bestiario richieste, i 22 personaggi schedati e i 22 GLB iniziali sono tre insiemi diversi.

## 3 · Il confronto fra intenzioni, immagini e gioco

I riferimenti Game e Tools in questa sezione puntano ai rispettivi SHA Cloud, salvo dove è indicata una PR. Ho esaminato la galleria dei 118 PNG in tavole di contatto, poi a dimensione intera il Crawler e la cava. Ho analizzato i 48 GLB come glTF binari ed eseguito reimportazioni e render mirati. Il conteggio dei file comprende versioni dello stesso soggetto.

| Ambito | Riscontro | Decisione proposta |
|---|---|---|
| Casa, Valdris e Gilda | [Generatore Valdris](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/scripts/create_valdris_prologue.py#L11-L23) e righe 62–106. Tre volumi pieni, etichette, cinque punti con luce e un sole. I sette studi di [Tools #5](https://github.com/eidolon-game/eidolon-tools/pull/5) usano il medesimo guscio aperto di 8 × 8 m. `home_before` e `home_erased` sono identici byte per byte. In `home_present` letto e giocattolo sostituiscono la cassa. Due sole sedie, nessun disegno, indumento o documento. | Tenere punti di percorso e stati. Rifare interno accessibile, soglia e vista fino alla tavola a scala del giocatore. Distinguere le tre storie della stanza senza imporre tre mappe. Scartare il guscio generico come ambiente definitivo. Il banco, le cuccette e l’anagrafe richiedono un uso visibile. |
| Recitazione | [Game #13](https://github.com/eidolon-game/eidolon-game/pull/13) contiene il contratto di staging. [Docs #6](https://github.com/eidolon-game/eidolon-docs/pull/6) propone 179/96 cm. [Tools #3](https://github.com/eidolon-game/eidolon-tools/pull/3) genera cinque gusci di abiti. [Tools #8](https://github.com/eidolon-game/eidolon-tools/pull/8) ha sette clip su nove nodi, senza pelle né mesh. [Docs #11](https://github.com/eidolon-game/eidolon-docs/pull/11) specifica 19 scene con `asset_ref` nullo. | Tenere proporzioni da validare e storyboard, sottoporre a revisione i turnaround di Kael e Noah, poi recluta. Costruire topologia infantile, mani, sguardi, palpebre, bocca e rig separati. Testare il contatto fra abiti e mani prima di aggiungere capelli costosi. Scartare il ridimensionamento del corpo adulto e l’uso delle clip di nodi come prova di recitazione. |
| Evento e suono | Nella base Game il manifest mette l’incontro con Noah nel 3. Su Cloud [Valdris](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L168-L193) chiama il commit prima della battuta. Il [sottosistema](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/Source/Eidolon/EidolonCampaignSubsystem.cpp#L634-L666) registra memoria, presenza, fine capitolo e passaggio al 3. L’anomalia ha un testo alle righe 338–344 di `EidolonAbyssFloorGameMode.cpp`. | Tenere ordine e atomicità Cloud. Il testo e i flag non mettono in scena gesti, distorsione e voce. [Docs #19](https://github.com/eidolon-game/eidolon-docs/pull/19) propone tre ispezioni prima della conferma. [Lore #5](https://github.com/eidolon-game/eidolon-docs/pull/5) le distingue dal canone. Proporrei indizi osservabili e facoltativi per la prima prova. Un obbligo richiede decisione 00/07/08/09/06 su interruzione, ripresa e scrittura. Nessun premio da Sequencer. Verificare anche la citazione di Aldren nel manifest del 2 rispetto all’addetto anonimo previsto dalla bozza. |
| Catacombe | [Piano 1](https://github.com/eidolon-game/eidolon-docs/blob/bfd1fdcd97c18706aa3b871cad7301357aaf8f9a/world/dungeons/abyss-001-production.md) e [generatore](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/scripts/create_first_descent_floor.py#L132-L199). 52 celle, cancello mobile, due spawn sequenziali, sei punti luce uguali a intensità 1600 e raggio 700 cm. Muri di prova spessi 25 cm, moduli previsti da 50. Il telaio domestico da 120 × 220 non soddisfa il varco di 150 × 240 nel dungeon. | Tenere grafo, ancore e blocco del varco. Tenere la superficie calpestabile a Z 0. Montare lo spessore extra fuori dalla luce libera, provare stipiti e sweep camera. Sostituire le luci dei punti logici con una lama di luce all’approccio, rimbalzo sul bersaglio e un piano più chiaro oltre il cancello. Evitare una luce per interazione. |
| Crawler e Kael | [Kael](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/Source/Eidolon/EidolonCharacter.cpp#L25-L52) ha corpo cubico. Il [Crawler](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/Source/Eidolon/EidolonAbyssFloorGameMode.h#L63) eredita la [sfera](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/Source/Eidolon/EidolonArenaEnemy.cpp#L12-L31). Il [GLB rivisto](https://github.com/eidolon-game/eidolon-tools/blob/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/art-fidelity/crawler/CatacombCrawler.png) ha una cresta e una gola riconoscibili. Davanti, zampe coniche, giunti a sfera e occhi identici allineati danno ancora l’aspetto di pezzi assemblati. | Tenere sei arti, mandibola bifida e ritmo della cresta. Ridisegnare distribuzione del carico, inserzione delle zampe e membrana della gola. Dare presa agli artigli e discontinuità locale al guscio. Far aprire la mandibola e spostare il peso prima del colpo. Scartare come soluzione finale la sola sovrapposizione di crepe e dettaglio procedurale. |
| Materiali, armi, meccanismi | [Catalogo](https://github.com/eidolon-game/eidolon-tools/tree/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/art-fidelity). La spada misura 102,2 cm, 23 mesh e 10.410 triangoli. Le fibre del Predatore e la rottura delle placche distinguono meglio le sagome. Il ponte raggiunge 312.840 triangoli. In molti oggetti si ripetono bordi uniformi e una patina continua. | Tenere perni, leve e direzione delle fibre. Rifare UV di contatto, usura per funzione, presa e fodero sulla mano reale. Separare metallo vivo, ossido, legno di testa, lino e malta. Rimuovere il rumore che appiattisce la lettura a 3–6 m. Verificare costo di sezioni, ombre e LOD dopo l’importazione. Mesh glTF e chiamate di disegno non coincidono necessariamente. |
| Cava e Perforatore | La [galleria del piano 21](https://github.com/eidolon-game/eidolon-tools/blob/fbe3975cad233f2cd7542de212f8f8d72f51c528/previews/lost-mines/quarry/quarry_threshold.png) è lo studio più utile. I binari portano alla testa a cuneo, ma l’arto a sinistra si perde sul fondo. Luce e legno si leggono meglio della nicchia laterale. Il [generatore del gioco](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/scripts/create_quarry_threshold.py#L93-L123) richiama l’importatore della creatura e crea ancora una struttura a blocchi. | Riutilizzare il metodo di confronto col layout e l’importatore calibrato. Le quattro parti GLB e i tre WAV in Game sono collegati al codice e alla configurazione del cook. `EidolonMineBorer.cpp`, righe 98–125, prevede il ripiego su primitive. Far fallire la verifica artistica se avviene. Parete, armatura in legno, binari, detriti e lampade dello studio non risultano applicati al livello. Tenere la cava come controllo secondario del metodo. |

I disegni di personaggi e città citati nel registro, eventuali archivi consegnati fuori dal repository, volti animati, Level Sequence, build giocabile e catture GPU non sono verificabili nei rami esaminati. I link esterni in `story.md` non dimostrano né la disponibilità dei sorgenti né i diritti d’uso. Non deduco l’inesistenza di lavoro privato.

## 4 · Prova indipendente e limiti

Host effettivo Debian 13, AMD EPYC 9V45, 5 CPU logiche visibili, quota di 4 core e 16 GiB. Assenti dispositivo `/dev/dri` e `nvidia-smi`. Non ho rilevato Unreal Editor, UBT/UAT Win64 o PowerShell. UE_ROOT non impostata. Blender 4.3.2 Cycles CPU, Python 3.12.14, GCC 14.2.0. Il profilo di memoria differisce dalla vecchia consegna di 00. Tempi offline e prestazioni di gioco vanno registrati separatamente.

### Controlli ripetuti

- **Superati** su integrazione e Cloud il controllo Game `python3 -B scripts/validate_source.py` e quello Tools `python3 -B scripts/validate_project.py ../eidolon-game`. Da Cloud `./eidolon-tools/scripts/init-cloud.sh` passa. L’opzione `--require-ue` si ferma su UE_ROOT. Senza `--validate` il generatore richiede il modulo `unreal`. Non ho simulato il motore.
- **Superati su Game Cloud** `python3 -B scripts/create_authored_campaign_maps.py --validate` per Valdris e 21 piani e `python3 -B scripts/import_mine_borer.py --validate` per quattro parti, 97.916 triangoli e tre suoni. Compilate ed eseguite tutte le 21 suite in `tests/*.cpp` con `c++ -std=c++17 -Wall -Wextra -Werror -pedantic`. Fra queste sette transizioni ordinate con 50 eventi non validi o ripetuti respinti e dodici casi di distanza. Restano da verificare i casi [#25](https://github.com/eidolon-game/eidolon-game/issues/25), [#26](https://github.com/eidolon-game/eidolon-game/issues/26), [#27](https://github.com/eidolon-game/eidolon-game/issues/27), [#28](https://github.com/eidolon-game/eidolon-game/issues/28), ancora aperti. Provare spawn fallito, portata, caricamento corrotto, dialogo lontano o coperto anche in presenza delle correzioni candidate.
- **Proposte riprodotte** in copie isolate. Da Tools #3, #5 e #8 ho usato i generatori di abiti, moduli, ambienti, anteprime e clip con NumPy 2.3.5, trimesh 4.11.1, Matplotlib 3.10.8 e Pillow 12.3.0. Corrispondono i cinque hash GLB degli indumenti e i quattro manifest di 11 moduli, 11 collisioni, sette ambienti e 18 anteprime. I 5.425 float delle sette clip coincidono con il file glTF della PR. Il ponte Blender di #5 fallisce sul denoising locale. Disabilitando solo il denoising nelle copie di prova, ho reimportato e renderizzato i sette ambienti e riprodotto la calibrazione di Tools #6. Verifica del GLB di calibrazione e sei test del registro superati. Non è il binario del vecchio archivio CI.
- **Tools Cloud**. Eseguire i comandi sotto dalla radice di Tools, con `OUT` esterna ai repository e Game Cloud accanto a Tools. L’intero manifest di 22 superfici a 1024 px coincide, SHA-256 `b8ad313dcce357c074bcd9cb56354c0a406491a95de886bce88a41b31c78ac8a`. La proiezione UV automatica interessa 55 primitive su 10 file. La verifica controlla integrità e canali, senza valutare l’orientamento della fibra. Per la cava, `verification.json` e tutti e tre i moduli GLB coincidono byte per byte. I tre dettagli sono uguali in RGB. Nel totale a 1210 × 704 differiscono 10 pixel, massimo 5 livelli su 255 per canale. Circa 124 s in questo test CPU concorrente per generazione, reimportazione, totale e dettagli. Non estrapolare FPS.

```bash
python3 -B scripts/assets/refine_catalog_surfaces.py "$OUT/pbr" --size 1024
python3 -B scripts/assets/check_catalog_surfaces.py "$OUT/pbr"
blender -b -t 4 --python-exit-code 1 -P environment/build_quarry_threshold_kit.py -- "$OUT/quarry" --samples 56 --layout ../eidolon-game/Content/Eidolon/Data/Dungeons/abyss_021_authored.json
blender -b --factory-startup --python-exit-code 1 -t 2 -P scripts/creatures/refine_catacomb_crawler.py -- "$OUT/pbr/first-descent/CatacombCrawler.glb" "$OUT/crawler"
```

### Perché congelare la ricetta prima di approvare le superfici

Ho contato `skins` e `animations` nei 48 GLB Cloud di Tools. Zero per entrambi, anche dove sono presenti gruppi mobili. Per ciascuna primitiva con `materials[primitive.material].normalTexture` ho controllato la presenza di `attributes.TANGENT`. Cinque GLB rivisti hanno primitive senza questo attributo. Crawler 93, Predatore 698, Groviglio 91, arco di radici 14 e belvedere della vena 29. Verificare su importazione e triangolazione finale la base tangente e l’orientamento del canale verde. L’assenza del dato esportato non dimostra un artefatto visibile, perché l’importatore può calcolarlo.

| CatacombCrawler.glb | Mesh / triangoli | Immagini | Primitive con normal map / prive di tangente fra queste | Inizio SHA-256 |
|---|---|---|---|---|
| Originale `previews/first-descent` | 105 / 27.420 | 0 | 0 / 0 | riferimento |
| Pubblicato `previews/art-fidelity/crawler` | 141 / 30.032 | 15 | 174 / 93 | `9b670d65` |
| Superfici poi geometria, quarto comando | 141 / 30.032 | 10 | 103 / 0 | `4c066910` |
| Geometria sull’originale poi `upgrade` a 1024 px | 141 / 30.032 | 15 | 174 / 0 | `7381fecb` |

Le due sequenze sono esperimenti. La seconda usa lo stesso script Blender con input `previews/first-descent/CatacombCrawler.glb`, poi la funzione `upgrade(Path(input), Path(output), 1024)` di `scripts/assets/refine_catalog_surfaces.py`. Nessuna ha ricreato l’hash pubblicato `9b670d65475e087e5bbc87b87c915f0e68248196b945d9095fed758ff8ee8094`. Il primo percorso crea quattro materiali nuovi dopo le mappe. Il renderer dello script opera nella scena di authoring dopo l’export, senza riaprire quel GLB. Ho quindi confrontato separatamente originale, pubblicato e seconda variante dopo reimportazione. Stesso piano grigio, due aree da 2 m a (−3,−3,4) e (2,2,3) m, 620/400 W, camera (0.45, −6.50, 1.56) m verso (0,0,1), 35 mm su 36, 960 × 540, AgX EV 0, 12 campioni senza denoising. La superficie riveduta attenua la lucentezza eccessiva ma conserva la rigidità degli appoggi. Congelare ordine, parametri, versioni, hash, texture e confronto del GLB reimportato prima del prossimo lotto. La ricetta generale delle 22 superfici è già riproducibile.

### Il test che cambia la priorità

**Domanda di verifica.** Il giocatore vede la gola nel momento in cui dovrebbe preparare la risposta all’attacco? Ho reimportato il GLB pubblicato con le 15 immagini e ricostruito la geometria di `build_shell` dal JSON di `abyss_001`. Prova DCC statica con un sostituto rettangolare del giocatore. Nell’attuale sorgente UE il nemico è ancora la sfera. È un rischio di composizione prospettico, non una riproduzione di un difetto UE.

1. Usare cm, X avanti, Y destra, Z alto. In Blender convertire in metri come `(Y,X,Z)/100`. Il Crawler guarda −X. Origine del GLB a (1500,500,−1), così il vertice più basso poggia a terra. I vertici reimportati danno un ingombro di circa 291 × 345 × 199 cm in larghezza, profondità e altezza. Il report per scatole riporta circa 304 × 355 × 202. Non usare nessuno dei due come volume di collisione automatico. Il gancio della mandibola si protende per circa 173 cm dalla sua origine.
2. Fissare un cubo di 65 × 65 × 160 cm nel centro della capsula a `P = (1500 − √(r² − d²), 500 + d, 96)`. Camera `P + (−350,45,60)`, parallela a +X, senza ritrazione. Scelgo 90° orizzontali, 960 × 540. `r` vale 260 o 140 cm, le portate orizzontali dei sorgenti Cloud. `d` è lo spostamento laterale del giocatore, tenendo costante la distanza. Non è l’offset del braccio camera.
3. Per pixel (i,j) lanciare dal centro ottico il raggio Blender `((i+0.5−480)/480, 1, (270−j−0.5)/480)`. Con `BVHTree.FromPolygons` sui vertici trasformati in spazio mondo contare il primo triangolo con materiale `Exposed throat`. Ripetere con creatura sola, con cubo e poi con la struttura. Il conteggio esclude effetti di luce e trasparenza. Il render diagnostico usa lampade proxy. Nessuna simulazione della camera UE, del rig o del contatto dinamico.

| r in cm | d in cm | Sola creatura | Con giocatore | Con giocatore e muri |
|---|---|---|---|---|
| 260 | 0 | 820 | 1 | 1 |
| 260 | −60 | 843 | 843 | 843 |
| 260 | −100 | 882 | 882 | 882 |
| 260 | +100 | 894 | 825 | 0 |
| 140 | 0 | 1.419 | 1 | 1 |
| 140 | −60 | 1.484 | 1.484 | 1.484 |
| 140 | −100 | 1.795 | 1.795 | 1.795 |
| 140 | +100 | 1.824 | 1.824 | 1.824 |

Il caso +100 a 260 cm mette la camera fissa dietro il lato del corridoio. In gioco lo spring arm ha il test di collisione attivo. Con giocatore centrato, portare il solo offset camera da 45 a 70 cm a Z 156 ha lasciato visibili appena 6/822 e 13/1.427 pixel. Prima di suggerire spostamenti di camera, provare Kael di profilo, recupero del Crawler con testa ruotata e gola sul fianco, un segnale secondario nella posa delle zampe e l’effettiva ritrazione sui due lati. Nessuna correzione selezionata da questo test da solo.

## 5 · Scena di riferimento proposta · La soglia dei Veyr

**Obiettivo di regia.** Lo spettatore riconosce prima la casa e poi l’anomalia nella reazione di Kael. La famiglia riconosce Noah senza esitazione. A dare la misura del cambiamento bastano il bambino, una traccia d’uso e il ritardo delle mani di Kael. Il giocatore deve poter continuare a osservare gli oggetti dopo il ritorno del controllo.

**Preparazione.** Usare una sola stanza con soglia praticabile e tavola. Ripetere la stessa inquadratura prima del saluto e dopo il dormitorio. Quattro coperti alla partenza secondo la bozza. Al ritorno, piccolo indumento con pieghe sul gancio basso e disegno parzialmente coperto. Giocattolo e documento leggibili da vicino, senza icone anticipatrici. La mattina può cambiare in scena. Per la comparazione tecnica bloccare orario, posa della porta, esposizione, bilanciamento, meteo, semi, LOD, risoluzione e postproduzione. Aggiungere una presa con la luce narrativa.

**Coordinate proposte.** Sistema locale H in cm, origine al centro della soglia sul pavimento. +X verso l’interno, +Y a destra, +Z in alto. Inizialmente usare la proiezione a terra del punto `veyr_reveal_door`, mondo (−1120,−350,0), rotazione yaw −90°. Il volume provvisorio termina a Y −630 e il punto è 280 cm davanti alla facciata. Un giocatore esattamente sul piano della facciata dista dal punto più dei 220 cm ammessi per interagire. È un avviso per il montaggio futuro, non una prova di blocco del percorso attuale. Allineare il set al punto o concordare con 16/08 la trasformazione definitiva prima di girare. Nessuna modifica automatica ai trigger. Bloccare un corridoio libero fino a X 180, tavola a (310,45,78), porta aperta verso la parete. Kael si ferma a (−85,0,0), Noah arriva da (105,0,0) a (−48,0,0). Adattare solo dopo la prova anatomica, registrando la nuova versione.

Usare 16:9, sensore orizzontale 36 mm, roll zero, camera puntata al bersaglio, fuoco sul bersaglio, niente profondità di campo o mosso nella presa diagnostica. Per la bozza `ch_02_sc_004` conservare i tempi a 30 fps di [Docs #11](https://github.com/eidolon-game/eidolon-docs/blob/2ab9a19f3fe86b9ce3223a1b3d6a4702b6851aa1/art/animation/first_descent_shots.json). Gli intervalli indicano l’inizio incluso e la fine esclusa. Congelare i fotogrammi indicati per le revisioni. Le pause di recitazione e localizzazione sono elastiche.

| Presa | Camera → bersaglio, cm | Ottica e tempo | Cosa deve leggersi |
|---|---|---|---|
| H0, controllo A/B | (45,−90,145) → (310,45,90) | 35 mm, dopo 120 fotogrammi di assestamento | A camera ferma allineare tavola, intonaco e pioli. Verificare assenza di tracce infantili alla partenza, integrazione naturale al ritorno. |
| H1, avvicinamento | (−370,70,153) → (15,0,123) | 35 mm, 0–120, fermo 90 | Spalla di Kael e stipite lasciano visibile chi apre. Nessun segnale infantile prima dell’apertura. |
| H2, porta | (−244,−82,88) → (15,0,78) | 50 mm, 120–210, fermo 165 | Noah è una presenza umana ordinaria. Leggere occhi, maniglia, trasferimento del peso. Musica solo alla visibilità effettiva. |
| H3, abbraccio | (−122,−260,92) → (−65,0,85) | 50 mm, 210–330, fermo 285 | Profilo dei corpi, mano del bambino, compressione del tessuto e mani di Kael in ritardo. |
| H4, sguardo | (40,−25,160) → (−85,0,166) | 85 mm, 330–450, fermo 390 | Primo piano senza attraversare lo stipite. Kael cerca Elara, niente posa eroica. |
| H5, risposta | (−212,35,142) → (135,−30,139) | 50 mm, 450–540, fermo 495 | Elara reagisce con familiarità. Proseguire con le battute e la risposta dei familiari, poi lasciare l’ispezione al giocatore. |

**Controprova giocabile nello stesso segmento.** In `AbyssFloor001` usare coordinate mondo. Ripresa larga da (700,500,156) verso (1500,500,100), 28 mm. Poi camera reale a spalla con le otto combinazioni della sezione 4. Bloccare le pose a riposo, preparazione, ultimo scatto, impatto e recupero. Usare infine (2260,500,155) verso (2800,500,140), 50 mm, per confrontare stanza normale, distorsione e recupero, anche con camera stabile. Ripetere senza HUD e con HUD, in italiano e inglese. La ripresa larga non sostituisce la prova a spalla.

### Criteri osservabili proposti

| Reparto | Prova di accettazione e motivo per fermarsi |
|---|---|
| Luce e colore | Acquisire una carta grigia e una sfera opaca in una presa di servizio. Rimuoverle nella finale. Salvare esposizione e bilanciamento reali. Confrontare in SDR immagine finale, luce isolata e albedo. Occhi, mano sulla porta e gola devono separarsi dal fondo anche in scala di grigi. Niente zone bruciate persistenti sui volti o pulsazioni varcando la soglia. Se cambiare esposizione è l’unico modo per leggere un soggetto, correggere fonte, rimbalzo e fondo. |
| Materia | Esaminare a 0,5, 2 e 5 m con illuminazione neutra radente da due lati e luce di scena. Verificare colore sRGB, normal e roughness/metallic lineari, effettiva presenza di AO prima di presumere ORM, cuciture UV, scala reale e mips. Nessuna ombra dipinta nell’albedo. A 2 m distinguere con luce mobile lana, lino, pelle, ferro e quercia. Usura della maniglia localizzata sul contatto. Provare 512/1024 px per metro della bozza [#8](https://github.com/eidolon-game/eidolon-docs/pull/8) come confronto, mai come certificazione. |
| Ambiente | Con capsula raggio 42 e semi-altezza 96 cm e braccio 350 cm percorrere andata, ritorno e rotazione a 180° contro entrambi gli stipiti. Nessun attraversamento della muratura, impuntamento o esclusione della visuale d’interazione. Il cancello chiuso blocca salti, schivate e corsa. Da aperto restano 150 × 240 cm liberi. Niente vista oltre Valdris o segnali di rivelazioni future. |
| Personaggi | Confrontare fronte, profilo, retro, sei espressioni e H2–H5 con fogli approvati. Nessuna deriva di età o identità, occhio vitreo, pelle uniforme come cera, compenetrazione del colletto o salto dei capelli al cambio LOD. In una lettura senza audio verificare che almeno 4 di 5 osservatori individuino chi riconosce chi, senza interpretare Noah come un’apparizione. |
| Movimento e combattimento | Video a velocità reale e fotogramma per fotogramma. Appoggi piantati con deriva proposta ≤2 cm, mani in contatto con errore ≤2 cm, niente penetrazioni persistenti o scatti al cambio camera. Sei appoggi, anticipo, blocco della direzione, esposizione laterale e recupero. Registrare volumi di danno e frame di contatto, tolleranza proposta un fotogramma a 60 Hz. In tre approcci da entrambi i lati almeno 4 osservatori su 5 devono leggere l’anticipo e il lato utile senza suono o colore. Usare il rapporto dei pixel visibili come diagnostica della posa vulnerabile, senza imporre che la gola sia sempre aperta. |
| Stato e accessibilità | Testare saluto, registrazione, due spawn sequenziali e loro fallimento, due sconfitte confermate, cancello, anomalia sottotitolata senza lampi, uscita, dormitorio, ritorno e capitolo 3. Ripetere con sconfitta, scrittura fallita, abbandono, salto scena e ricarica prima e dopo ciascun passaggio. Nessuna traccia anticipata, doppia comparsa, perdita della memoria, ricompensa ripetuta o camera bloccata. Nessun testo tagliato in IT/EN. |

Le portate e i tempi restano da arbitrare fra responsabili. In Game Cloud `EidolonArenaEnemy.h` indica 140 cm, 0,55 s di preparazione e 1,25 s di recupero. [Game #8](https://github.com/eidolon-game/eidolon-game/blob/c759d155964f6f778c68c39f11efd3308bc367ae/Source/Eidolon/Combat/EidolonCombatProfiles.h) propone 190 cm, 0,65 s e 0,85 s. Cloud applica il colpo del giocatore nella funzione `Attack` con portata 260 cm. Evitare di animare contro un contratto diverso o di delegare la decisione sul danno a un evento dell’animazione. Prima dell’approvazione ripetere a raggio −1, esatto e +1 cm con visuale libera, muro e dislivello.

## 6 · Consegna al giocatore e costo della prova

**CI verificata.** [Game #21, run 45861118773](https://github.com/eidolon-game/eidolon-game/actions/runs/45861118773) risulta verde, senza artefatti elencati. Il probe Windows ammette l’assenza di UE. Per Game #24 ho riscontrato [sorgenti verdi](https://github.com/eidolon-game/eidolon-game/actions/runs/45864179858), [standalone verde](https://github.com/eidolon-game/eidolon-game/actions/runs/45864179914) e [packaging fallito](https://github.com/eidolon-game/eidolon-game/actions/runs/45864179886) al passo che richiede UE 5.6. Il [run di calibrazione Tools #6](https://github.com/eidolon-game/eidolon-tools/actions/runs/45861887309) ha completato la generazione e l’upload. Ora l’elenco è vuoto e il download dell’artefatto `15138662581` restituisce 404. Il digest storico resta attestato dal registro, non riverificato sui suoi byte. Non risultano run push, PR o manuali sui due SHA Cloud Game e Tools nel controllo GitHub.

**Blocco riproducibile.** Il [workflow Studio di Cloud](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/.github/workflows/studio-win64.yml#L1-L26) è manuale, richiede `integration/studio` e invoca Arena. Lo stesso file manca nella base di integrazione. Non è prova di consegna della campagna. Il [percorso previsto](https://github.com/eidolon-game/eidolon-game/blob/863c0e14770bf5b4361c750bc9a2bda28c209f97/docs/windows-campaign-package.md) richiede Windows x64 autorizzato, UE 5.6, MSVC, Windows SDK e PowerShell 7. Non ho trovato pacchetto, `.umap` o `.uasset` tracciati da aprire. La generazione delle mappe fa parte del processo previsto. Qui non posso provare compilazione, import UE, automazione di motore, cook, avvio, percorso, collisione, resa o prestazioni.

**Procedura di accettazione per 19 e 20.** Usare lo SHA Game Cloud citato per riprodurre lo stato o uno SHA candidato esplicitamente registrato. Eseguire i due comandi in checkout puliti separati su un host autorizzato. Non far eseguire PR non fidate su runner persistenti.

```powershell
pwsh -NoProfile -File scripts/build/Invoke-StudioWin64.ps1 -EngineRoot "$env:UE_ROOT"
pwsh -NoProfile -File scripts/build/Invoke-StudioWin64.ps1 -EngineRoot "$env:UE_ROOT" -Campaign
```

1. **M1**. Estrarre l’intera distribuzione Arena su un PC di prova senza editor, avviare `Eidolon.exe` e verificare movimento, visuale, parata, schivata, attacchi, sconfitta e riavvio sia con mouse e tastiera sia con controller. Conservare log, versione effettiva e report di `Eidolon.Campaign.Rules`.
2. **M2**. In `Saved/StudioWin64/delivery` verificare SHA-256 dello ZIP campagna, `manifest.json` e `authored-maps.json`. Estrarre tutto ed eseguire `Launch-Campaign-Prototype.bat`. Controllare `Eidolon.exe /Game/Eidolon/Maps/ValdrisPrologue -EidolonAuthoredCampaign`, slot `EidolonAuthoredCampaign01` separato da Arena. Provare `E` e tasto frontale sinistro del controller. Eseguire il percorso della sezione 5, chiudere il processo, riaprire dal launcher e verificare lo stato. Il wrapper registra `playtest = not run`. Servono verbale e video separati.
3. **Prestazioni**. Come banco provvisorio propongo PC Win64, Ryzen 5 5600, RTX 3060 12 GB, 32 GB RAM e NVMe, o un PC esistente annotato a parte. Registrare CPU, GPU, VRAM, RAM, driver, versione UE e RHI. In Development a 1920 × 1080 nativi, preset High, scala 100%, risoluzione dinamica, VSync e generazione di fotogrammi disattivate. Annotare AA, GI, riflessi e ombre effettivi. Una corsa a freddo e tre a caldo di 60 s per zona con stesso input ripetibile, inclusi ingresso, svolta, attacco e rivelazione. Cronometrare i caricamenti separatamente. Acquisire tracce Unreal Insights, tempi Game/Render/GPU, fotogramma, p50/p95/p99, memoria, texture pool, sezioni e scatti. Controllare i cambi LOD, la stabilità temporale dei capelli e del controluce. Rinviare decisioni su Lumen, Nanite e capelli a confronto A/B con qualità misurata.
4. **Ipotesi di partenza**. Per testare una modalità 60 fps, cercare p95 del tempo di fotogramma ≤16,7 ms e p99 ≤33,3 ms nelle tre corse calde, nessuno stallo ripetibile oltre 50 ms durante il controllo e nessuna saturazione persistente del pool. Pubblicare anche il dato a freddo, gli scostamenti e il loro costo per reparto. Hardware e soglie sono proposte da tarare dopo M2 come richiesto dai [criteri di rilascio](https://github.com/eidolon-game/eidolon-docs/blob/de96384c68a9758321e43a21de5183cd3a79432e/production/release-criteria.md). Nessun valore misurato in UE e nessuna estrapolazione alle console.

### Priorità, dipendenze e spesa

| Ordine | Responsabili secondo il piano | Esito da richiedere prima di estendere il lavoro |
|---|---|---|
| P0, in parallelo | 00/19/20 e 01/02/06/08 | Distinguere le revisioni da confrontare, assicurare host e prova M1, definire camera, contatto, portata e scrittura del ritorno. Conservare la separazione fra sandbox e campagna. |
| P0, in parallelo | 07/09/10/11/12/13/14/18 | Approvare immagini originali in scala e viste ortogonali di Kael, Noah, spada e Crawler. Ricetta e hash univoci per ciascun modello. Prima prova di contatto con rig semplici e controlli tangenti. |
| P1 | 10–18 con 01/02/05/06/08 | Un set Veyr, banco e letto essenziali, corridoio e arena 001. Portare nel gioco i modelli selezionati con materiali e animazioni. Registrare H0–H5, approcci al nemico, sequenza completa e controlli bilingui. |
| P1, uscita | 19/20 e 00 | Archivio con SHA, log, video senza tagli, immagini comparabili e profilo delle prestazioni. Rivedere le criticità in gioco. Approvare, richiedere interventi o mantenere il prototipo. |
| P2 | 00 e responsabili di reparto | Applicare il metodo a una seconda famiglia, usando il Perforatore e la cava come controllo. Solo dopo misurare il costo unitario e pianificare gli altri lotti. Nessun ridimensionamento del canone. |

**Stima di pianificazione per la sola prova preliminare.** Ipotizzando host, competenze e strumenti già disponibili, 2–4 giornate-persona per preparazione e verifica Win64, 3–5 per allineamento di camera, collisioni e importazione, 4–8 per stanza, incontro e luce, 6–12 per blocco delle pose con rig provvisori e contatti, 2–4 per catture e QA. Totale indicativo 17–33 giornate-persona. Non include modelli umani definitivi, produzione facciale, doppiaggio, correzioni impreviste alla build o produzione AAA del gioco. Non è un preventivo. Calcolare separatamente giornate per tariffa interna, eventuale runner/GPU per ora, archiviazione e trasferimento, registrazione, outsourcing e diritti. Nessun acquisto e nessuna tariffa commerciale presunta.

**Provenienza da verificare prima di accettare il lotto.** Applicare `COPYRIGHT.md`, `CONTRIBUTING.md`, D006 e `studio-tranche-01.md`. Privilegiare materiali interni o gratuiti con uso commerciale e distribuzione compatibili. Per ogni ID conservare autore, origine, versione, prova della licenza, diritti su sorgente, derivati, redistribuzione nel gioco e deposito pubblico, attribuzione, vincoli e hash. Verificare condizioni applicabili a UE, eventuali MetaHuman, Fab o scansioni, texture, font, mocap, voci, musica e plug-in. Per volti e interpretazioni verificare le liberatorie pertinenti. Nessuna autorizzazione dedotta da immagini di riferimento o dal prezzo zero. SDK e asset soggetti a restrizioni restano fuori dai repository pubblici. Per M6 mantenere i requisiti di autorizzazione, strumenti e certificazione delle console.

**Consegna proposta a 00.** Approvare la soglia e il Crawler come primo confronto, decidere se gli indizi restano osservabili o diventano obiettivi e quale profilo combat governa le pose. Chiedere prima una prova giocabile con le inquadrature e gli errori documentati. Conservare l’inventario e le scene di prova a supporto della produzione. Non promuovere gli studi isolati a qualità di rilascio.

## Ripetere la misura della gola

Questo controllo di sola lettura lavora nella scena temporanea di un processo Blender. Salvarlo come `mask_readable.py` fuori dai tre repository. Avviare `blender -b --factory-startup --python-exit-code 1 -t 4 -P /percorso/mask_readable.py` dalla cartella che contiene `eidolon-game` e `eidolon-tools`, entrambi agli SHA Cloud della sezione 1. Le righe `MASK` corrispondono alle cinque colonne della prova della sezione 4. Il blocco ricostruisce solo i volumi che interessano la proiezione e rappresenta il varco chiuso con un parallelepipedo.

```python
import sys, math
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True
root = Path.cwd()
sys.path.insert(0, str(root / 'eidolon-game/scripts'))
import create_first_descent_floor as m
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root / 'eidolon-tools/previews/art-fidelity/crawler/CatacombCrawler.glb'))
crawler = list(sc.objects)
for obj in crawler:
    if obj.parent is None:
        obj.location += Vector((5, 15, -0.01))
bpy.context.view_layer.update()

def build_tree(objs):
    pts = []
    faces = []
    flags = []
    for obj in objs:
        if obj.type != 'MESH':
            continue
        v = len(pts)
        pts.extend((obj.matrix_world @ q.co for q in obj.data.vertices))
        for p in obj.data.polygons:
            faces.append(tuple((v + i for i in p.vertices)))
            flags.append(bool(obj.data.materials and obj.data.materials[p.material_index].name == 'Exposed throat'))
    return (BVHTree.FromPolygons(pts, faces), flags)
layout, cells, gate = m.read_layout()

def conv(v):
    return Vector((v[1] / 100, v[0] / 100, v[2] / 100))

def box(name, loc, dimensions):
    bpy.ops.mesh.primitive_cube_add(size=1, location=conv(loc))
    o = bpy.context.object
    o.scale = conv(dimensions)
    o.name = name
    return o
m.build_shell(layout, cells, box)
box('closed', (2000, 500, 150), (25, 200, 300))
pawn = box('test pawn', (1240, 500, 96), (65, 65, 160))

def visible(tree, flags, cam):
    count = 0
    for y in range(540):
        for x in range(960):
            direction = Vector(((x + 0.5 - 480) / 480, 1, (270 - y - 0.5) / 480))
            p, n, index, dist = tree.ray_cast(cam, direction)
            if index is not None and flags[index]:
                count += 1
    return count
for r in (260, 140):
    for dy in (0, -60, -100, 100):
        x = 1500 - math.sqrt(r * r - dy * dy)
        pawn.location = conv((x, 500 + dy, 96))
        bpy.context.view_layer.update()
        alone = build_tree(crawler)
        pair = build_tree(crawler + [pawn])
        full = build_tree(list(sc.objects))
        cam = conv((x - 350, 545 + dy, 156))
        print('MASK', r, dy, visible(*alone, cam), visible(*pair, cam), visible(*full, cam), flush=True)
```

## Allegato A · Inventario Git

I dati descrivono gli alberi Git prima della revisione. Ogni elenco riporta i percorsi Markdown tracciati. Da develop in poi sono indicati i percorsi aggiunti o modificati rispetto allo stadio precedente. La tilde indica un file modificato. La colonna «comune» mostra il commit comune con integration/studio, indipendentemente dalla base di confronto di GitHub.

### eidolon-docs

21 rami, 116 percorsi Markdown distinti.

**main** · 7 Markdown · `857df181b304a5a56ee1a425b35c3fec8238da20`

`CONTRIBUTING.md` `COPYRIGHT.md` `README.md` `SECURITY.md` `game-design/GDD.md` `production/roadmap.md` `technical-design/TDD.md`

**develop** · 8 Markdown · `b6bbf9bd5a2e62d71f287c85c65c53e3eb4e7173`

`narrative/story.md`

**integration/studio** · 18 Markdown · `de96384c68a9758321e43a21de5183cd3a79432e`

`~ game-design/GDD.md` `production/decision-log.md` `production/department-ownership.md` `production/dependencies.md` `production/handoff/00.md` `production/integration-plan.md` `production/integration-register-cycle02.md` `production/master-plan.md` `production/project-status.md` `production/release-criteria.md` `production/risk-register.md` `~ production/roadmap.md` `~ technical-design/TDD.md`

**studio/cloud-foundation** · 40 Markdown · `bfd1fdcd97c18706aa3b871cad7301357aaf8f9a`

`AGENTS.md` `art/asset-fidelity-review.md` `art/creatures/first-descent-bestiary.md` `production/asset-register.md` `production/canon-decisions.md` `production/creative-direction.md` `~ production/handoff/00.md` `production/handoff/17.md` `production/integration-register-cloud.md` `production/open-world-progression.md` `production/studio-tranche-01.md` `world/dungeons/abyss-001-production.md` `world/dungeons/abyss-010-boss-brief.md` `world/dungeons/abyss-branch-terraces-fern-basin.md` `world/dungeons/abyss-buried-forest-plan.md` `world/dungeons/abyss-catacombs-plan.md` `world/dungeons/abyss-crystal-lands-plan.md` `world/dungeons/abyss-floor20-capstone.md` `world/dungeons/abyss-hollow-trunk-rootlet-canal.md` `world/dungeons/abyss-lost-mines-plan.md` `world/dungeons/abyss-necropolis-plan.md` `world/dungeons/abyss-sunken-kingdom-plan.md` `world/dungeons/abyss-suspended-trunks-double-clearing.md`

| PR | Ramo | SHA della proposta | Base GitHub e SHA dichiarato | Comune | Già nella base |
|---|---|---|---|---|---|
| [#2](https://github.com/eidolon-game/eidolon-docs/pull/2) | `feature/core-architecture` | `bb9fdcf1603189d134b4e40f9878b776997964e7` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#3](https://github.com/eidolon-game/eidolon-docs/pull/3) | `feature/rpg-economy` | `148c578d30d2eb3fa7ba1f861b3c494c087ae64c` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#4](https://github.com/eidolon-game/eidolon-docs/pull/4) | `feature/ui-ux` | `7336218179662676ec6c78fc7e405e306cbbfaac` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#5](https://github.com/eidolon-game/eidolon-docs/pull/5) | `feature/world-bible` | `e3360990547db4aa43ee88010df7dbb08794bb9e` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#6](https://github.com/eidolon-game/eidolon-docs/pull/6) | `feature/character-art` | `b4ac0c84b21258187e9362615108b997e9fa23ce` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#7](https://github.com/eidolon-game/eidolon-docs/pull/7) | `feature/creature-art` | `478ccf94def449a20f326badad3a83faa1392347` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#8](https://github.com/eidolon-game/eidolon-docs/pull/8) | `feature/environment-art` | `ad840f02aa4d1cec9b09e54d11cb2d716b99ec1c` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#9](https://github.com/eidolon-game/eidolon-docs/pull/9) | `feature/asset-pipeline` | `6bf6567794f5b260a779d7a098db517502f7b833` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#10](https://github.com/eidolon-game/eidolon-docs/pull/10) | `feature/dungeons-level-design` | `e8464c99131f78b2284c9baf623bba3478e7b5b5` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#11](https://github.com/eidolon-game/eidolon-docs/pull/11) | `feature/animation-cinematics` | `2ab9a19f3fe86b9ce3223a1b3d6a4702b6851aa1` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#12](https://github.com/eidolon-game/eidolon-docs/pull/12) | `feature/open-world` | `4b28f49ede8a927c386fe9c73e415db2fe5e904f` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#13](https://github.com/eidolon-game/eidolon-docs/pull/13) | `feature/audio-design` | `f1003cc26ecad50623b1ff2807bf67514f9f2dcf` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#14](https://github.com/eidolon-game/eidolon-docs/pull/14) | `feature/qa-automation` | `98e0aab7a370578903f559a5cc767bd26fbc14c1` | `integration/studio` · `1050aa9763` | `b6bbf9bd5a` | no |
| [#15](https://github.com/eidolon-game/eidolon-docs/pull/15) | `integration/studio` | `de96384c68a9758321e43a21de5183cd3a79432e` | `develop` · `b6bbf9bd5a` | `de96384c68` | sì |
| [#16](https://github.com/eidolon-game/eidolon-docs/pull/16) | `feature/weapons-equipment-art` | `2f06b82234d58900979b60e99b19463b8ea29b2a` | `integration/studio` · `1050aa9763` | `1050aa9763` | no |
| [#17](https://github.com/eidolon-game/eidolon-docs/pull/17) | `feature/quest-dialogue` | `7b98d914f8f3dd6c6e389a1bdf59e25fac0733ea` | `integration/studio` · `1050aa9763` | `1050aa9763` | no |
| [#18](https://github.com/eidolon-game/eidolon-docs/pull/18) | `feature/build-engineering` | `f0a4e22d3eb679c4abc180dc289b4176e48f4465` | `integration/studio` · `1050aa9763` | `1050aa9763` | no |
| [#19](https://github.com/eidolon-game/eidolon-docs/pull/19) | `feature/main-screenplay` | `69bef36e5bb87971191aebdeea9aecb17656cfc2` | `integration/studio` · `1050aa9763` | `1050aa9763` | no |

**Altri Markdown delle proposte**

- #2 · `production/handoff/01.md` `technical-design/core-architecture.md` `technical-design/runtime-contract-v1.md`
- #3 · `production/handoff/03.md` `production/handoffs/rpg-economy.md`
- #4 · `production/handoff/05.md` `technical-design/ui-ux-handoff.md`
- #5 · `narrative/lore/README.md` `narrative/lore/canon-proposals.md` `narrative/lore/cycle02-reconciliation.md` `narrative/world-bible/README.md` `narrative/world-bible/characters.md` `narrative/world-bible/collectibles.md` `narrative/world-bible/cosmology.md` `narrative/world-bible/cultures.md` `production/handoff/09.md` `production/handoffs/world-bible.md`
- #6 · `art/characters/production-guide.md` `production/handoff/10.md` `production/handoffs/character-art.md`
- #7 · `production/handoff/11.md` `production/handoffs/creature-art.md`
- #8 · `art/environment/art-bible.md` `art/environment/cycle02-visual-review.md` `production/handoff/12.md` `production/handoffs/environment-art.md`
- #9 · `production/handoff/18.md` `production/handoffs/asset-pipeline.md`
- #10 · `production/handoff/17.md` `production/handoffs/dungeons-level-design.md` `world/dungeons/first-descent.md`
- #11 · `art/animation/m2_runtime_contract.md` `production/handoff/14.md` `technical-design/animation-cinematics-coverage.md` `technical-design/animation-cinematics.md`
- #12 · `production/handoff/16.md` `production/open-world-handoff.md`
- #13 · `audio/audio-bible.md` `production/handoff/15.md` `production/handoffs/audio-design.md`
- #14 · `production/handoff/20.md` `production/handoffs/qa-automation.md`
- #16 · `art/equipment/art-direction.md` `production/decision-log.md` `production/handoff/00.md` `production/handoff/13.md` `production/project-status.md` `production/risk-register.md`
- #17 · `production/decision-log.md` `production/handoff/00.md` `production/handoff/08.md` `production/project-status.md` `production/risk-register.md`
- #18 · `production/decision-log.md` `production/handoff/00.md` `production/handoff/19.md` `production/project-status.md` `production/risk-register.md`
- #19 · `narrative/screenplay/act-01/chapter-01.md` `narrative/screenplay/act-01/chapter-02.md` `narrative/screenplay/act-01/chapter-03.md` `narrative/screenplay/act-02/chapter-04.md` `narrative/screenplay/act-03/chapter-05.md` `narrative/screenplay/act-03/chapter-06.md` `narrative/screenplay/act-03/chapter-07.md` `narrative/screenplay/act-04/chapter-08.md` `narrative/screenplay/act-04/chapter-09.md` `narrative/screenplay/act-04/chapter-10.md` `narrative/screenplay/act-05/chapter-11.md` `narrative/screenplay/act-05/chapter-12.md` `narrative/screenplay/act-05/chapter-13.md` `narrative/screenplay/act-06/chapter-14.md` `narrative/screenplay/act-06/chapter-15.md` `narrative/screenplay/act-06/chapter-16.md` `narrative/screenplay/act-07/chapter-17.md` `narrative/screenplay/act-07/chapter-18.md` `narrative/screenplay/act-07/chapter-19.md` `narrative/screenplay/act-08/chapter-20.md` `narrative/screenplay/act-08/chapter-21.md` `narrative/screenplay/act-08/chapter-22.md` `narrative/screenplay/act-09/chapter-23.md` `narrative/screenplay/act-09/chapter-24.md` `narrative/screenplay/act-09/chapter-25.md` `narrative/screenplay/act-10/chapter-26.md` `narrative/screenplay/endings/ending-01.md` `narrative/screenplay/endings/ending-02.md` `narrative/screenplay/endings/ending-03.md` `narrative/screenplay/endings/ending-04.md` `production/decision-log.md` `production/handoff/00.md` `production/handoff/07.md` `production/project-status.md` `production/risk-register.md`

### eidolon-game

24 rami, 35 percorsi Markdown distinti.

**main** · 5 Markdown · `a850fa37fb9cf73633e62b80270e055b6500a50e`

`CONTRIBUTING.md` `COPYRIGHT.md` `Content/Eidolon/README.md` `README.md` `SECURITY.md`

**develop** · 5 Markdown · `a850fa37fb9cf73633e62b80270e055b6500a50e`

Nessuna variazione Markdown.

**integration/studio** · 8 Markdown · `82dc0451c7f00ea090249fa4dfb22e7941da0ac7`

`~ README.md` `docs/STUDIO-INTEGRATION.md` `docs/campaign-integration.md` `docs/first-playtest.md`

**studio/cloud-foundation** · 13 Markdown · `863c0e14770bf5b4361c750bc9a2bda28c209f97`

`AGENTS.md` `~ docs/first-playtest.md` `docs/handoff/04.md` `docs/handoff/17.md` `docs/handoff/19.md` `docs/windows-campaign-package.md`

| PR | Ramo | SHA della proposta | Base GitHub e SHA dichiarato | Comune | Già nella base |
|---|---|---|---|---|---|
| [#4](https://github.com/eidolon-game/eidolon-game/pull/4) | `feature/third-person-prototype` | `8c1d809ff29383601aa899469e9de7e454f426c7` | `develop` · `a850fa37fb` | `8c1d809ff2` | sì |
| [#5](https://github.com/eidolon-game/eidolon-game/pull/5) | `feature/arena-demo` | `4269d0d1c88560062c59f490a5555b0437a06e19` | `feature/third-person-prototype` · `8c1d809ff2` | `4269d0d1c8` | sì |
| [#6](https://github.com/eidolon-game/eidolon-game/pull/6) | `feature/campaign-foundation` | `fc9cf93c896f3338356fc584b72f773a3d281181` | `feature/arena-demo` · `4269d0d1c8` | `fc9cf93c89` | sì |
| [#7](https://github.com/eidolon-game/eidolon-game/pull/7) | `feature/core-architecture` | `ffeab7af44d90287ead740c1f6ad7d8f8dc28d4d` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#8](https://github.com/eidolon-game/eidolon-game/pull/8) | `feature/combat-system` | `c759d155964f6f778c68c39f11efd3308bc367ae` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#9](https://github.com/eidolon-game/eidolon-game/pull/9) | `feature/npc-ai-companions` | `6c7db9f11d732fdc701227ec0bbb6687c536d428` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#10](https://github.com/eidolon-game/eidolon-game/pull/10) | `feature/rpg-economy` | `1967b9521e15fc51dee7e8919684a78024a457d5` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#11](https://github.com/eidolon-game/eidolon-game/pull/11) | `feature/ui-ux` | `4c2321c931b650c96c67f1a8f5c79d39ea76df57` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#12](https://github.com/eidolon-game/eidolon-game/pull/12) | `feature/discrepancy-save-system` | `04edc1858a3f02d6f283646e1b85d4874c807724` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#13](https://github.com/eidolon-game/eidolon-game/pull/13) | `feature/character-art` | `1f18a0899199e45f8471ea06bddd41aeebbd2550` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#14](https://github.com/eidolon-game/eidolon-game/pull/14) | `feature/creature-art` | `cd4e399597ebb576f09625d5c702e732197f970c` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#15](https://github.com/eidolon-game/eidolon-game/pull/15) | `feature/environment-art` | `cb7c289f09ca0a9a4eb6206e4671412a2c2d3efc` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#16](https://github.com/eidolon-game/eidolon-game/pull/16) | `feature/dungeons-level-design` | `82c869f35e384c2b1462274e45612f928ea9e57e` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#17](https://github.com/eidolon-game/eidolon-game/pull/17) | `feature/animation-cinematics` | `e008eeacc8b7ad051cbb8b4e7a890eff87340def` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#18](https://github.com/eidolon-game/eidolon-game/pull/18) | `feature/open-world` | `17621e8b0bf69e8b4105167eee7a7345dd4854b2` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#19](https://github.com/eidolon-game/eidolon-game/pull/19) | `feature/audio-design` | `7bc72d38d58025ef3ed0cd853d1f3889da6c7aaa` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#20](https://github.com/eidolon-game/eidolon-game/pull/20) | `feature/qa-automation` | `b76eaf00d34ceb8ad52500b764b619eb532f74d9` | `integration/studio` · `82dc0451c7` | `fc9cf93c89` | no |
| [#21](https://github.com/eidolon-game/eidolon-game/pull/21) | `integration/studio` | `82dc0451c7f00ea090249fa4dfb22e7941da0ac7` | `develop` · `a850fa37fb` | `82dc0451c7` | sì |
| [#22](https://github.com/eidolon-game/eidolon-game/pull/22) | `feature/weapons-equipment-art` | `453294297bfd646a831ae6365e98e3a8ca62c1d4` | `integration/studio` · `82dc0451c7` | `82dc0451c7` | no |
| [#23](https://github.com/eidolon-game/eidolon-game/pull/23) | `feature/quest-dialogue` | `8fbdaeab26a53cefab3a84ca8db98ca7067ea782` | `integration/studio` · `82dc0451c7` | `82dc0451c7` | no |
| [#24](https://github.com/eidolon-game/eidolon-game/pull/24) | `feature/build-engineering` | `cab784eed3856c764a85161ef30e317471024c9b` | `integration/studio` · `82dc0451c7` | `82dc0451c7` | no |

**Altri Markdown delle proposte**

- #7 · `docs/core-architecture-handoff.md` `docs/core/runtime-contract-v1.md` `docs/handoff/01.md`
- #8 · `docs/combat-handoff.md` `docs/handoff/02.md`
- #9 · `docs/handoff/04.md` `docs/handoff/npc-ai-companions.md`
- #10 · `docs/handoff/03.md`
- #11 · `docs/handoff/05.md`
- #12 · `docs/discrepancy-handoff.md` `docs/handoff/06.md` `docs/save-integration-proposal.md`
- #13 · `Content/CharacterArt/README.md` `docs/handoff/10.md`
- #14 · `docs/handoff/11.md`
- #15 · `docs/handoff/12.md`
- #16 · `docs/handoff/17.md`
- #17 · `docs/handoff/14.md`
- #18 · `docs/handoff/16.md`
- #19 · `Source/Eidolon/Private/Audio/README.md` `docs/handoff/15.md`
- #20 · `docs/handoff/20.md`
- #22 · `docs/handoff/13.md`
- #23 · `docs/handoff/08.md`
- #24 · `docs/handoff/19.md`

### eidolon-tools

17 rami, 28 percorsi Markdown distinti.

**main** · 4 Markdown · `13abd66348b1f1f2066a64a63ae1e284ba06d4ea`

`CONTRIBUTING.md` `COPYRIGHT.md` `README.md` `SECURITY.md`

**develop** · 4 Markdown · `13abd66348b1f1f2066a64a63ae1e284ba06d4ea`

Nessuna variazione Markdown.

**integration/studio** · 5 Markdown · `b0b03fccc9dc76cc0334e08ba75d9e24e3578315`

`docs/STUDIO-INTEGRATION.md`

**studio/cloud-foundation** · 17 Markdown · `fbe3975cad233f2cd7542de212f8f8d72f51c528`

`AGENTS.md` `~ README.md` `docs/handoff/11.md` `docs/handoff/12.md` `docs/handoff/15.md` `docs/handoff/18.md` `previews/art-fidelity/README.md` `previews/art-fidelity/buried-forest/README.md` `previews/art-fidelity/catacombs/README.md` `previews/buried-forest/README.md` `previews/catacombs/README.md` `previews/first-descent/README.md` `previews/lost-mines/README.md`

| PR | Ramo | SHA della proposta | Base GitHub e SHA dichiarato | Comune | Già nella base |
|---|---|---|---|---|---|
| [#2](https://github.com/eidolon-game/eidolon-tools/pull/2) | `feature/rpg-economy` | `3514388b2961c80fca7936ed1d01757fb51dee07` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#3](https://github.com/eidolon-game/eidolon-tools/pull/3) | `feature/character-art` | `5ddf7fd0de44ea2ea5bb477f502f156844b57ab4` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#4](https://github.com/eidolon-game/eidolon-tools/pull/4) | `feature/creature-art` | `fc0f7db547d8e58646ba2d382db8379439d05cfa` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#5](https://github.com/eidolon-game/eidolon-tools/pull/5) | `feature/environment-art` | `31edb07e086fd7ca18e1d6ac344083bae986bdbb` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#6](https://github.com/eidolon-game/eidolon-tools/pull/6) | `feature/asset-pipeline` | `8daebceb7667808737930eb925878445d80d4371` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#7](https://github.com/eidolon-game/eidolon-tools/pull/7) | `feature/dungeons-level-design` | `abbf2ec75125eb74250d5079a15d64dd3177d1f8` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#8](https://github.com/eidolon-game/eidolon-tools/pull/8) | `feature/animation-cinematics` | `a5dd119934fc2fdff32ccfe864671915ecec0c43` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#9](https://github.com/eidolon-game/eidolon-tools/pull/9) | `feature/open-world` | `05a608f7fdbf5dc726f32cd4ce9ed0071b2d107a` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#10](https://github.com/eidolon-game/eidolon-tools/pull/10) | `feature/audio-design` | `4418ef821521f47d2d36f26954f0e4313abd8cba` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#11](https://github.com/eidolon-game/eidolon-tools/pull/11) | `feature/qa-automation` | `f2f98266889eba22c1a667e0ffd671ba2f7da1e1` | `integration/studio` · `b0b03fccc9` | `13abd66348` | no |
| [#12](https://github.com/eidolon-game/eidolon-tools/pull/12) | `integration/studio` | `b0b03fccc9dc76cc0334e08ba75d9e24e3578315` | `develop` · `13abd66348` | `b0b03fccc9` | sì |
| [#14](https://github.com/eidolon-game/eidolon-tools/pull/14) | `feature/weapons-equipment-art` | `1338649c5e0b8e410296849b20954766ee3e0595` | `integration/studio` · `b0b03fccc9` | `b0b03fccc9` | no |
| [#15](https://github.com/eidolon-game/eidolon-tools/pull/15) | `feature/quest-dialogue` | `bd285e74f10a664f2e03f471b7f09ff3e44fa92b` | `integration/studio` · `b0b03fccc9` | `b0b03fccc9` | no |
| [#16](https://github.com/eidolon-game/eidolon-tools/pull/16) | `feature/build-engineering` | `42858e4ecfd846801a6d7232eccd5b1bb53eae50` | `integration/studio` · `b0b03fccc9` | `b0b03fccc9` | no |

**Altri Markdown delle proposte**

- #2 · `docs/handoff/03.md`
- #3 · `docs/handoff/10.md`
- #4 · `docs/handoff/11.md`
- #5 · `docs/handoff/12.md` `environment_art/cycle02-evidence.md`
- #6 · `docs/handoff/18.md`
- #7 · `docs/handoff/17.md`
- #8 · `docs/handoff/14.md`
- #9 · `docs/handoff/16.md`
- #10 · `audio/README.md` `docs/handoff/15.md`
- #11 · `docs/handoff/20.md`
- #14 · `docs/handoff/13.md`
- #15 · `docs/handoff/08.md`
- #16 · `docs/handoff/19.md`
