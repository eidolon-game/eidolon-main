# Eidolon · Riscontri tecnici della revisione visiva

[Indice e stato del checkpoint](../review/visual/index.md). Le sigle e i nomi delle patch nel registro identificano le prove di origine. I percorsi di consegna pubblici sono elencati nell’indice.

## R1 · base tangente del Crawler

- Produttore revisione visiva, destinatari 18 e 11 con QA 20. Tools feature/review-crawler-pbr @ ec1afea31889bc091b62cd97850825a632b8b389, codice 0b6dbda, base integration/studio b0b03fc. Patch 01-crawler.patch SHA-256 66e6ba857caad222fff9b1fe6bd730b53d5f5dd23b18693b70130ebd7f3b32e1. Solo nuovi scripts/review_visual/{crawler,blender_crawler,test_crawler}.py e docs/handoff/review-visual.md. git apply --check passa sulla base e su Cloud. Richiede input Cloud fbe3975cad233f2cd7542de212f8f8d72f51c528 anche se applicata sulla base.
- Contratto. Partire dal GLB statico previews/art-fidelity/crawler/CatacombCrawler.glb 9b670d65… senza riesportarlo. Rigenerare le 15 mappe 1024 e confrontarle byte per byte. Calcolare tangenti sulla triangolazione finale e preservare segno e direzione esistenti. Il percorso alternativo da first-descent cambia la triangolazione di 78 primitive. Scartato per questa prova.
- Eseguire da Tools con CLOUD al checkout fbe3975 e OUT nuovo fuori Git. `python3 -B scripts/review_visual/crawler.py "$CLOUD" --out "$OUT" --render`, poi `python3 -B scripts/review_visual/crawler.py "$CLOUD" --check "$OUT/CatacombCrawler.glb"` e `python3 -B scripts/review_visual/test_crawler.py "$CLOUD"`.
- Verificato su CPU Linux x86_64 con Blender 4.3.2, Python 3.12.14, NumPy 2.3.5 e Pillow 13.0.0. 93 → 0 senza tangenti su 174 primitive con normal map. 11.198 vertici coperti in più. Due build uguali SHA-256 677f7967fb815fdc9b70968380e167d124900d8b6985b0104f4028c8e21f208e, +192.852 byte. Normali e tangenti entro 0,001 per lunghezza e prodotto scalare. Indici, posizioni, UV, nodi, trasformazioni e materiali preservati. Cinque prove negative rifiutate, inclusi originale, segno errato, immagine corrotta, scala alterata e sovrascrittura.
- Reimport Blender. 141 mesh, 30.032 triangoli, 12 materiali, estensione reale 291,41 × 345,27 × 199,18 cm, punto più basso a +1 cm. Viste intere e dettaglio identiche per tutti i pixel RGB. 960 × 540 AgX 12 campioni. Nessun miglioramento visivo dimostrato in R1. Resta da verificare in Unreal l'uso delle tangenti, l'orientamento delle normali, il rig, la collisione e la posa di attacco. Nessun nuovo diritto o costo richiesto da questa prova interna.

## R2 · materiale osseo opzionale

- Revisione → 11, 18 e 20. Ramo locale Tools feature/review-crawler-bone @ 5308f5c52e38015390e9ec37140cb0fcdf9d0f2d su R1. Patch 02-bone.patch SHA-256 5a2aad94caaa0c2c480da00128a2eab5f567d0f8f61e24216903a37d2ae0b3a1, nuovi scripts/review_visual/bone_ab.py e docs/handoff/review-bone.md. Richiede l'output esatto di R1. Eseguire `python3 -B scripts/review_visual/bone_ab.py "$CLOUD" "$OUT/CatacombCrawler.glb" "$B"` con B nuova cartella sorella di OUT.
- Riscontro sul dettaglio del GLB reimportato. Un reticolo di celle attraversava fronte e corna. Il generatore usa la stessa famiglia di formule di pietra e osso. Variante con pori e macchie discontinue generati internamente. Cambiano solo 3 payload su 797, colore, normali e rugosità/metallicità dell'osso a 1024. Cinque materiali ne dipendono, incluso lo smalto. SHA-256 risultato 22cb7b61d4c86863cd7c3feda0b398e89beccbdd14b918dafaa8e076fe30c3ba.
- Contrasto assoluto medio RGB codificato fra bordi della vecchia maschera e zone interne 0,21389 → 0,00056. Media colore 0,8503 → 0,8330 e rugosità 0,7548 → 0,7609. Il campione ora ha meno contrasto. Restano da giudicare smalto, microdettaglio, reticolo della chitina e giunti. Il parametro misura solo la traccia della vecchia maschera.
- Ripetuta la prova del rapporto §4 con il solo percorso del GLB sostituito. Otto terne di conteggi immutate. Nei due casi centrati il manichino lascia 1/820 e 1/1419 pixel di gola. La superficie da sola non risolve l'occlusione. Nessuna conclusione su camera e nemico in UE. R2 rimane facoltativa e separabile da R1.

## R3 · soglia Veyr, correzione della proposta di ripresa

- Revisione → 12, 16, 08, 14, QA 20. Tools feature/review-veyr-fit @ 1518087cd2135c55745e514848a7c3a3691d786f da b0b03fc. Patch 03-veyr.patch SHA-256 ac315737f9f7d781a52693e25e84203457b643937b0d14f242ce21f45afb46b1, indipendente da R1/R2. Nuovi scripts/review_visual/veyr_fit.py e docs/handoff/review-veyr.md. Game 863c0e14770bf5b4361c750bc9a2bda28c209f97 in sola lettura. I quattro input coincidono su Game PR 30 a 72562e3.
- Usare `python3 -B scripts/review_visual/veyr_fit.py "$GAME" --original` (uscita 1 attesa per l'ipotesi del rapporto §5), poi senza `--original` (uscita 0). Ogni prova legge il layout e verifica gli hash del generatore, di EidolonCharacter, del GameMode e della verifica d'interazione. Il test usa il raggio 42 cm, la semialtezza 96 e la distanza massima 220 da sorgente.
- Il rapporto proiettava l'origine sul marker. Restavano 280 cm dalla facciata. Una porta da 120 cm centrata alla medesima X sporgerebbe di 25 cm. Per il solo studio assumere luce 120 × 220 cm sulla facciata, yaw −90°, origine (−1175,−630,0), 30 cm di muro a destra. Portare i piedi di Kael a (−1175,−530,0), conservare il marker (−1120,−350,110). Nessuna modifica a Game.
- Campionati 651 punti su griglia a 1 cm, ±10 cm di profondità e ±15 laterali. Distanza massima 202,97 cm. Margine laterale teorico 3 cm sul passaggio rettilineo, da verificare con abiti e animazioni. I margini sotto sono distanze minime firmate del segmento camera–bersaglio dalla capsula verticale. Negativo indica attraversamento del proxy. Nessuna misura in Unreal.

| Presa | Camera mondo → bersaglio in cm | Ottica su 36 mm | Prima → dopo, cm |
|---|---|---|---|
| H1 | (−910,−260,153) → (−1175,−645,123) | 35 mm | −40,66 → +5,18 |
| H2 | (−1355,−386,88) → (−1175,−645,78) | 50 mm | −29,14 → +5,61 |
| H5 | (−1050,−418,142) → (−1205,−765,139) | 50 mm | −41,98 → +8,68 |

Il volume di casa è ancora pieno. Apertura e pose sono ipotesi. Il test non misura la sagoma sul fotogramma, lo spessore della parete, il movimento dell'anta, H0/H3/H4 o la linea di vista di gioco. Provare dopo il dormitorio, mantenendo la familiarità dei Veyr con Noah e l'assenza di anticipazioni. Verificare che lo spostamento in camera non tagli il gesto o nasconda lo stipite.

## R4 · Posa di recupero del Crawler

Produttore revisione indipendente. Destinatari 11/14, 17/18/20, 00. Ramo Tools feature/review-crawler-sight eed869740e6b91c38716fbb48ba83287de5699c5, codice adc2610c6133d63b8bee10d95abe912ba5222e92 dalla base b0b03fccc9dc76cc0334e08ba75d9e24e3578315. Nuovi scripts/review_visual/crawler_sight.py e docs/handoff/review-sight.md. Patch 05-sight.patch SHA-256 8c898c7915dfd0ad87c60ec5537185e54c051293061c2dddc31953528865eaca. Nessuna PR esterna.

### Verifica e limiti

| Distanza | Visibile prima / isolata | Visibile dopo / isolata | Regione contigua dopo | Margine prudenziale capsula |
|---|---|---|---|---|
| 140 cm | 1 / 1419 | 792 / 1461 | 211 px | 6,1 cm |
| 220 cm | 1 / 965 | 696 / 867 | 564 px | 15,4 cm |
| 240 cm | 1 / 887 | 639 / 790 | 518 px | 35,0 cm |
| 260 cm | 1 / 820 | 602 / 745 | 484 px | 54,7 cm |

A 220–260 cm, orientamento di recupero +23° su Z Blender. A 140 cm, +46°, zampa anteriore lato −1 articolata, mandibole aperte di 8° ciascuna. Si tratta di fotogrammi distinti, con centro e camera fissi. Prima soluzione vicina scartata per 18 coppie di triangoli intersecanti al margine −10 cm. Con la nuova posa e bersaglio fissato, nessuna intersezione con il manichino nei 21 spostamenti a passi di 1 cm. Minimo 3,605 cm di margine sulla capsula. Al margine +10 cm, 38,8% visibile a mandibole chiuse e 40,5% con apertura. Margine esiguo rispetto al criterio esplorativo del 40%. La prova individua superfici visibili e non dimostra che il giocatore le riconosca.

71 casi. Blender 4.3.2 CPU. Ripetizione da patch su base pulita e con render, JSON identici. Il test indipendente del rapporto §4, riapplicando le matrici esportate e controllando ogni pixel, restituisce gli stessi 792 e 602. Rifiutati R2 al posto di R1 e riuso di OUT. Passati validate_project.py, validate_source.py e create_first_descent_floor.py --validate. Nessuna verifica UE. Restano da controllare appoggio e passaggio tra pose, corrispondenza con il bersaglio di danno, camera in collisione (caso 260/+100), Kael equipaggiato, lettura temporale con due nemici, luce del livello e prestazioni. Nessun nuovo contenuto esterno o acquisto.

## R5 · Appoggi e continuità fra gli estremi R4

Revisione indipendente → 11 creature e 14 animazione, con 17/18/20 e direzione 00. Ramo locale Tools feature/review-crawler-step c1c27e83bf4267058d0d3d66e96ebd7224a6a76d, codice 328bcaf259ad90875d5b28e8c4a713b2f9488aae da R4 eed869740e6b91c38716fbb48ba83287de5699c5. Due file nuovi, scripts/review_visual/crawler_step.py e docs/handoff/review-step.md. Patch 07-step.patch SHA-256 3f813c7259158713def0a47ac306abb949a063edba8964339908b09ff5bd2f92. Applicare su copia isolata dopo 05-sight.patch da Tools b0b03fc, con Game 863c0e1 in sola lettura. Indice e bozza locali, nessun claim pubblicato. Verificare D012 con 00 prima di qualsiasi adozione.

Prova costruita in Blender 4.3.2 CPU, senza clip di produzione disponibili. Riposo a 260 cm → recupero a 260 cm → recupero a 140 cm → ritorno speculare. 193 campioni per variante, 97 nella finestra di recupero. L'interpolazione diretta accumula fino a 257,45 cm di scivolamento per zampa nel viaggio completo e una nuova intersezione omero/placca dorsale in 22 campioni. Gola sotto soglia 10 volte con minimo 475 pixel a 960 × 540. Con lo scambio alternato di tre zampe, correzione delle ginocchia anteriori e apertura temporanea delle mandibole, slittamento misurato 0, almeno tre appoggi e 23,51 cm di margine geometrico della radice. Nessuna nuova coppia intersecante tra gruppi monitorati, nessun contatto con cubo o ostacoli. Minimo 550 pixel, frazione minima 47,904%. Rimangono escluse le 109 coppie di superfici già a contatto a riposo. Il controllo non certifica la stabilità dinamica.

Prova ripetuta dopo git apply su copia pulita, tre output identici byte per byte. Controllo separato su 582 proiezioni di caviglia dalle matrici esportate. Rifiutati materiale R2, matrici alterate e cartella esistente. Passati validate_project.py, validate_source.py e create_first_descent_floor.py --validate. UE non eseguito, nessun nuovo probe. Decisione richiesta a 11/14 su peso, durata reale e appoggi. Verificare nel motore collisioni e retrazione della camera, terreno, Kael equipaggiato, secondo nemico, gola rispetto al bersaglio effettivo, luce, lettura fuori asse e tempi CPU/GPU. Solo 00 decide l'integrazione. Nessun invio esterno, modifica al gioco o spesa.

## R6 · Veyr, confronto di materiali e luce nelle due visite

Revisione indipendente → 12 e 16 con 08/14/18/20. Integrazione 00. Tools feature/review-veyr-surface 77860a70c4ede232c0a529c295acc19b4d4f2515 da R3 1518087cd2135c55745e514848a7c3a3691d786f, codice 9401c079ca72938a8c3090b8a44157835b05d339. Nuovi scripts/review_visual/veyr_surface.py e docs/handoff/review-surface.md. SHA-256 di 09-veyr-surface.patch 1bf4a5a103c3d1148d4a0325028c1a4602e554ede6bc85c4265fbcd16581167e. Sequenza Tools 03 → 09 da b0b03fc, Game in sola lettura 863c0e1. Nessuna dipendenza da R4 o R5.

La facciata di produzione non è verificabile negli artefatti disponibili. A usa gli spaccati aperti home_before e home_present di 12, rigenerati da 31edb07 con manifesto identico a cycle02-evidence.md. Apertura comune 120 × 220 cm, profonda 25 cm. Cassa alla partenza, letto e giocattolo al ritorno. Camera H1 e H2 ripetute, D dettaglio, W contesto. Tre luci fisse, AgX a esposizione 0. Dati e comandi in handoff-review-surface.md, misure in AB/review.json e C/review.json. Studio tecnico, nessun evento narrativo eseguito.

B aggiunge tre flussi UV per i soli stipiti e architrave. Sugli originali il rapporto massimo tra densità è 11,25. Dopo la correzione è 1 su 36 triangoli per stato, con 128 texel/m per asse e mappe identiche. Controllo separato di 216 lati, contenuto binario originale e riferimenti agli arredi invariati. Sul montante destro in H1 mediana di luminanza relativa 0,105810 → 0,106025 in entrambe le visite. C con calcare procedurale Cycles arriva a 0,124495. È una prova artistica distinta senza esportazione. 20 render Blender 4.3.2 CPU, doppia replica ridotta A/B concorde, controlli negativi e strutturali superati.

12/18 valutino densità, giunti, ripetizione e tangenti sul vero modello. 16/14/08 confermino soglia, camera e stati con 00. 20 ripeta con interni chiusi, anta, personaggi, luci e adattamento dell'esposizione nel motore. La prova non verifica resa UE, navigazione, leggibilità narrativa o prestazioni. Nessun cambiamento al gioco, agli asset altrui, al Crawler o al canone. Nessuna pubblicazione, spesa o prenotazione remota. Rileggere D012 prima di qualsiasi adozione.

## R7 · Gate statico Prima Discesa

Revisione → 12, 13, 18 e QA 20. Integrazione 00. Tools locale feature/review-slice-import b5df1ae765dbb5470dc15ed8df464d2826b3c13a da b0b03fccc9dc76cc0334e08ba75d9e24e3578315. Patch autonoma 11-slice-import.patch SHA-256 e15a6f744b8bc46fa006ebac4f08679c48a6b3296f3e99c69e4eb577af4c483f. Aggiunge scripts/review_visual/slice_gate.py, scripts/review_visual/slice_tests.py e docs/handoff/review-import.md. Nessuna modifica al Crawler, alla soglia o a contenuti condivisi.

Da Tools Cloud fbe3975 in sola lettura e [kit di 12](https://github.com/eidolon-game/eidolon-tools/pull/5) 31edb07, dieci visivi, dieci collisioni e tre versioni di spada. La proiezione planare della copia PBR e3a4141d collassa sei triangoli del fondo della lama. Correzione isolata ee5d1b69 su otto U, nessun cambio di geometria o immagini. Blender 4.3.2, 358,8 mm² e area UV 0 → 0,000553683. Non applicare alla spada rifinita 30bb84e7.

Il gate originale restituisce 2 BLOCK, quello con --repair restituisce 1 REVIEW. 11 PASS tecnici e 12 REVIEW su 23 file attivi. Il modello sostituito resta nel JSON di controllo. 55 primitive su 79 con normal map non hanno tangenti esplicite. Dieci GLB di collisione corrispondono alle 37 scatole dichiarate. Otto test automatici superati, prove negative su copie, JSON e derivato identici dopo replica da patch. Il rapporto privato Eidolon-R7-rapporto.md riporta ogni SHA. L'apertura del file da parte degli altri reparti non è verificata.

12 e 13 devono scegliere densità e modello. 18 e 20 devono verificare importazione, tangenti, direzione delle normali, collisioni, pivot e socket in Unreal. Nessun test nel motore. Rileggere D012 prima di adottare. Nessuna prenotazione remota, pubblicazione o spesa.

## R8 · Revisione → 12, 18, 20 e 00 · Pilastro delle catacombe

Tools feature/review-pier-tangents c44551a8831a15a21a5bb5bd69d3c2edf9b52cb2 su b5df1ae765dbb5470dc15ed8df464d2826b3c13a. Applicare 11-slice-import.patch su b0b03fc se R7 manca, poi 13-pier.patch (SHA-256 2e7c5ec4e466a9719e48bbeaa9a7eb0d58ee09697cd6ed81dd4fa8e4ebd513e8). Aggiunte scripts/review_visual/pier_tangents.py, pier_blender.py, pier_tests.py e docs/handoff/review-pier.md. Copia offline in Eidolon-R8-pilastro.zip. Consegna privata da materializzare e verificare nel workspace ricevente.

Solo catacomb_pier di 12 a 31edb07. A ff0a866560bdc8ec97e1293a837f722f06f30327e11c6e02f04c11a2873cf82c. B 8a26a869008b6a8e6a9b2667bfea35ab837f94fc7dd11ee6899c3c5f5197c11e. Tangenti opzionali in glTF. R7 inspect passa da REVIEW a PASS tecnico, 0/3 → 3/3 primitive con tangenti. Geometria, scala, normali, UV, materiale, immagini, trasformazioni e proxy separato invariati. Nessuna sostituzione nel manifesto di 12.

Sei test superati. R8 rileva direzioni e segni invertiti che superano i controlli formali R7. Confronto su 108 angoli con ricalcolo Blender 4.3.2 e riesportazione da A, nessuna discordanza di segno. Doppia vista Cycles senza differenza RGB. File GLB e rapporti identici dopo replica da patch. La verifica riguarda solo la base di questo pilastro piano a vertici separati. Nessun miglioramento estetico dimostrato.

12 confermi la versione, 18/20 provino A e B verificando in UE l'import effettivo della base contro MikkTSpace, le facce specchiate, il canale verde, pivot, scala e associazione del proxy. 00 decide l'adozione. Nessun test nel motore, diritto web concesso o modifica al prototipo. Nessuna pubblicazione o spesa.

## R9 · Revisione → 12, 17, 18, 20 e 00 · Varco del primo piano

Tools feature/review-door-clearance 245a71d238eb9bd27e0478ec956815b3767a915a su R7 b5df1ae765dbb5470dc15ed8df464d2826b3c13a. Su b0b03fc applicare 11 se R7 manca, poi 15-door-clearance.patch (SHA-256 362d23245b421fddf9d8eb3572ef6a7d23d5346f89fcf04c82061edf317ce9ca). Aggiunte scripts/review_visual/door_clearance.py, door_clearance_tests.py e docs/handoff/review-door-clearance.md. Nessuna dipendenza dalle tangenti R8. Materializzare il pacchetto privato Eidolon-R9-varco.zip nel contesto ricevente, disponibilità presso altri agenti non verificata.

Game 863c0e14770bf5b4361c750bc9a2bda28c209f97. Eseguite le chiamate geometriche di build_map, nessun attore UE. Pavimenti 09_02 e 10_02 alla stessa quota e giunto a X 2000. Capsula R42, semialtezza 96. Luce 150 × 240, 33 cm per lato e 48 sopra. Ad anta chiusa primo contatto centrale a X 1945,5. Studio di 12 cb7c289 e 31edb07, istanze 4, 8 e 20. Verificati visivi e proxy separati posizionati secondo la shell. Luce 120 × 220, 18 per lato e 28 sopra. Contatto locale soltanto. A ±25 rimangono 8 cm nel generatore e si interseca lo stipite dello studio di 7 cm. Nessuna prova che il livello usi quel telaio. Nessuna variante o correzione giustificata.

Sei test superati, con controlli negativi su scarti di 1 cm. JSON SHA-256 fc3f1500b855514b9a7f03b68fcb75605f03731a6745ea6953ef488bc22e4145 identico dopo replica da patch. Entrata campagna --validate superata. 00 identifichi la mappa salvata e la base. 12/17 scelgano la luce netta e 18/20 verifichino pivot, UCX, collisione reale, scorrimento, anta e navmesh in Unreal. Nessuna approvazione della giocabilità. Nessun riuso web.

## R10 · Revisione → Integrazione 00 e 12/14/17/18/20

Tools feature/review-threshold-motion d8f1ff11dc2229faa0f2bbbab76442db9679adbe, base integration/studio b0b03fccc9dc76cc0334e08ba75d9e24e3578315. Sola 17-threshold-motion.patch, SHA-256 d952feda78103186979348bfc1f44ac4aeb5c3fc125248722cafae1c035f3dbd. Aggiunti scripts/review_visual/threshold_assets.py, threshold_oak.py, threshold_blender.py, threshold_checks.py, threshold_clip.py, threshold_marks.py e docs/handoff/review-threshold-motion.md. Nuovi GLB originali del lotto 12 ca91bf3157a60269257b1b6ff4427877197b3923 letti senza alterarne il generatore. Verifiche degli SHA contro il registro del produttore.

**Handoff a 00.** Nel set Veyr a −38° passano da 84 a zero le coppie di triangoli della ferramenta che attraversano lo stipite in legno. Candidato B con due occhielli forati, perni e raccordi al posto dei solidi compenetrati, asse e ante in scala originale. Nessuna intersezione fra le due mesh nelle 181 pose misurate. Clip GLB da 2,4 secondi, 145 pose verificate. C varia solo le mappe del rovere e porta il peso della coppia da 1,79 a 19,72 MB. Tenere C come studio per macro. Non usare l'anta e il telaio come sostituti del cancello di abyss_001. Luce di prova al checkpoint su geometria del generatore 863c0e1, nessuno spostamento di gameplay.

Cinque test Python, replica da patch su base pulita e verifica clip Blender 4.3.2 superati. Khronos Validator su otto GLB senza errori o avvisi. Nessun FBX aggiornato, collisione, prova di salvataggio, Lumen, prestazioni o verifica UE eseguiti. Per il confronto concreto usare il pacchetto privato R10. I file locali non sono visibili automaticamente agli altri agenti. Nessun messaggio esterno, push o approvazione dell'unione.

**Correzione R3 applicata allo studio di regia.** Con il nuovo telaio la posa ipotizzata sporgerebbe di 22,28 cm dal bordo esterno, l'anta attraverserebbe il centro della capsula nelle pose da −32° a −83° e H2 sarebbe intercettata a −90°. Verificare la proposta R10 con origine (−1205, −630, 0), appoggio (−1205, −435, 0), H2 (−1025, −386, 88) e mira (−1205, −645, 78), tutte in cm. Margine conservativo di almeno 10,16 cm per 651 posizioni, tre raggi centrali liberi a porta aperta e marcatore invariato. La facciata della mappa salvata resta da verificare. R3 e canone preservati.

**Luce.** Aggiunta locale di una luce da 43 W a Z 126 cm nel laboratorio. Nella regione di parete 200 × 170 px, Y mediana dopo AgX da 0,02881 a 0,08447. Laboratorio Blender riaperto con sette texture incluse. Da ritarare nel livello di destinazione.

## R11 · Revisione → Integrazione 00 e 12/14/17/18/20

Tools `feature/review-veyr-fbx` `c22c632a79493964ff26d97d9262f72a1e2dc1a1`, base `b0b03fccc9dc76cc0334e08ba75d9e24e3578315`. Applicare solo `19-veyr-fbx.patch` (SHA-256 `2bc5c83db8e221a789d612a68c92b0b7d2e056429b2c9ef3ced206d57cdf4940`). Nuovi `scripts/review_visual/veyr_fbx.py`, `veyr_fbx_camera.py`, `veyr_fbx_passage.py` e `docs/handoff/review-veyr-fbx.md`. Il kit privato `Eidolon-R11-Veyr-FBX.zip` va reso disponibile nel contesto ricevente. Include input A da 12 ca91bf3, GLB B e helper da R10 d8f1ff1, FBX derivati con texture, prove, foto e SHA-256. Nessuna dipendenza Git dalle altre patch Tools.

A porta chiusa i volumi originali si sovrappongono di 28 mm per lato. La battuta a gradino conserva l'anta e il traverso. A parità di asse, il conteggio di pose in sovrapposizione su 901 scende da 901 a zero. Minimo misurato +3,219 mm, limite conservativo continuo +2,108 mm fra volumi ideali. Controprova triangolata 91/91 → 0/91. Rigenerazione da patch con identico report `29b3b6b113caecf5bbb22e6d31436645f5b769e986f4edf8ace2240ee843f657`. Rifiutati vecchio telaio e ORM mancante. Stessa fotografia Cycles a −38° sugli FBX reimportati, variazione media di B rispetto al GLB meccanico di R10 di 0,0129 livelli RGB su 255. Il cambiamento visibile della cerniera è di R10.

Per il solo attraversamento a −90° il chiavistello riduce la luce utile rettilinea. Dai 114,2 cm degli UCX si passa ai 110,89 cm della sagoma visibile. Per R42 provare X locale +4 ±8 cm, con almeno 5,2 cm per lato sulla geometria studiata fra Z 4 e 196 cm. Confermare in UE cartella di import separata, scala 1, 5 + 1 convessi, pivot, verso, canali dei materiali, soglia, collisione in moto, capsula, camera e navmesh. Non trasferire al cancello del piano 1 o al fallback Gola. Nessun aggiornamento di mappa, gameplay o demo web. Nessuna convalida Unreal.

## R12 · Revisione → Integrazione 00 e 12/17/18/20

Tools `feature/review-checkpoint-embers` `40018e3dc7c7baf894ffa31da61e1675475dfd5d` su `b0b03fccc9dc76cc0334e08ba75d9e24e3578315`. Applicare solo `21-checkpoint-embers.patch`, SHA-256 `9c59739195e974979a1336d022409970f7cea2326662acc04a47036f71234284`. Cinque nuovi file `scripts/review_visual/checkpoint_*.py` e `docs/handoff/review-checkpoint-embers.md`. Il kit privato `Eidolon-R12-Braci.zip` va materializzato presso il destinatario. Contiene anche i dati e i controlli R7, R10 e R11 necessari. Nessun accesso automatico dato per acquisito.

**Posa da provare nel riferimento Game 863c0e1.** Preservare il marker a (500,500,0) cm. Il rientro di `EidolonAbyssFloorGameMode.cpp` righe 81–84 e 99 porta il centro della capsula a Z 110 cm. Se si copiasse la posizione centrale del laboratorio, il punto (500,500,100) cm apparterrebbe sia al convesso sia alla capsula. Proposta (480,635,0) cm per il braciere. Margine conservativo 52,49 cm al rientro, almeno 31 cm dal braciere attraversando Y 500 ±20 cm. Controllare anche la luce preesistente del generatore, la camera, la collisione e la navmesh. Non è stato osservato un blocco nel gioco.

Nel dettaglio a 50 mm il fondo continuo passa dal 55,941% allo 0,217% dell'area visibile del carbone. Le coppie di frammenti che si attraversano scendono da 12 a zero. Corrette solo sul derivato le 24 UV collassate e 78 molto stirate del ferro, preservando posizioni, normali e mappe. R7 e Khronos superati. Rientro da salvataggio, Lumen, leggibilità in movimento e costo dei 1.064 triangoli aggiunti restano da verificare in UE. Confronti Blender, emissione finale 3 come in A. Nessuna mappa di produzione modificata.

## R13 · Revisione → Integrazione 00 e 12/17/18/20

Tools `feature/review-approach-light` `5be098cba68302958c3b27c5e03c0000412fc047` su `b0b03fccc9dc76cc0334e08ba75d9e24e3578315`. Applicare solo `23-approach-light.patch` (SHA-256 `ef2d7844828a2875a133cff6da22aa12cfb65ecf3f703efeec69e1363687cc7b`). Quattro script `scripts/review_visual/approach_*.py` e `docs/handoff/review-approach-light.md`. Il kit privato `Eidolon-R13-Arena.zip` va materializzato presso Integrazione e contiene la scena di partenza R12, prove e due scene Blender. Nessuna modifica Game.

Prova sulla geometria generata da Game 863c0e1. I 400 campioni del corridoio sono coperti, il laboratorio R12 ometteva le sorgenti del livello. Nel perimetro prima del cancello si trovano 289 campioni a terra senza linea diretta su 12.505. Provare `light_secret` a (1460,1120,260) cm locali al posto di (1300,1300,260), senza spostare `secret_alcove`. Campioni scoperti a terra 289 → 0. I raggi triangolati confermano l'insieme dei punti coperti in entrambe le scene, con due divergenze su raggi singoli radenti. Il fondo dell'alcova risulta meno luminoso. Nessun aumento del raggio o del numero di luci. Controllare il costo delle ombre.

La striscia nera di giunzione nel laboratorio scompare a luce uguale ricostruendo il contorno dell'unione dei volumi. Verificare le facce coplanari dei moduli effettivi. Lo script d'inventario per la mappa aperta è in sola lettura e provato su interfaccia simulata. Nessun collaudo UE eseguito.

## R14 · Revisione → 00 Integrazione, 12 Ambiente, 18 Pipeline e QA

Tools feature/review-quarry-fit da b0b03fccc9dc76cc0334e08ba75d9e24e3578315 a f9a6693173615039400c6bee45550238ea610633. File nuovi scripts/review_visual/quarry_{bench,readback,gate,tests}.py e docs/handoff/review-quarry-fit.md. Patch privata 25-quarry-fit.patch SHA-256 bbcfadbedfb2e835bbc45d263842a30656231136d570d4ba2738dc3bc08f2fff. Blender SHA-256 8007b7448cbb036b1e66f04f38464a40f5988873264800e6917eb2553d66d118. Nessun cambiamento condiviso.

Gola 13d552c richiede due tipi di moduli di miniera per i primi dieci piani e li distribuisce separatamente. Le pose effettive e la corrispondenza con i GLB Tools ca91bf3 restano da acquisire. Banco Blender con due tratti da 4 m e un telaio. Nel caso allineato a un passo da 2,60 m, sormonto di 1,40 m. Passo locale 4,006 m, intersezioni fra tratti 3.102 → 0 coppie di triangoli. Fondo dei pali inizialmente a +9,929…+26,336 mm. Traslazione verticale −27,336 mm soltanto sul legno del telaio come gruppo, finiture incluse. Confronti A/B a tre camere fisse e nove test automatici superati.

Accettare solo per verifica su piano libero e misurato. Il gruppo richiede 13 celle con margine di 5 cm, 4,724 m di luce arrotondata per eccesso ed esclusione degli accessi. La capsula nominale interseca le traverse fino a 5,61 cm sul piano Z zero. Prop richiede NoCollision. Controllare in UE piedi, percorso, pivot, soffitti, porte, collisioni e navmesh. Docs comunicazione cf01bd8 cita una build UE 5.9 di terzi. Nessuna conferma indipendente di build o resa in gioco.

## R15 · Revisione → Integrazione, 12, 18 e QA

Tools feature/review-timber-uv da b5df1ae765dbb5470dc15ed8df464d2826b3c13a a 14cc2856d7c565d8ec18c364e6ff542b2df9ac44. File scripts/review_visual/timber_{uv,readback,map,tests}.py e docs/handoff/review-timber-uv.md. Patch 27-timber-uv.patch SHA-256 b630f54acada66a15ee026f84451ee11392b0bcb6f2e7a38a44acf02048f811e. Variante GLB SHA-256 5a8595544cf7ecb5c1e759c05c6df90c72dc0f4b94756ec1e02f4b7713277481. Richiede Repeat su U e V, nessuna dipendenza da R14.

Sul legno del telaio la deformazione oltre 8× passa da 6,803 m² a zero, da 2.474 a zero triangoli. Conferma indipendente in Blender a camere fisse e otto test automatici. Il controllo completo R7 si ferma sia su A sia su B su 34 triangoli delle fasce di ferro, per 27,23 cm². Sul legno 93 angoli su 33.096 hanno oltre 5° fra tangente archiviata e ricalcolata in entrambi i casi. Verificare ingestione, mipmap, lettura in luce radente e aspetto da camera in UE sulla build confermata da 00. Nessuna verifica UE o modifica della mesh condivisa.

## R16 · Revisione → 00, regia, reparti 3D, 18 e QA

Tools feature/review-timber-iron da 14cc2856d7c565d8ec18c364e6ff542b2df9ac44 a 9eab3b3b23ffcb7d5cae2652459fff3e9b19bb22. File scripts/review_visual/iron_{fit,verify,contact,cameras,tests}.py e docs/handoff/review-timber-iron.md. Patch 29-timber-iron.patch SHA-256 74478ecb9370e1cffc1fbf37deae52c96f7ec5fe74e65e0a86dcb8444ec82620. GLB SHA-256 6461adbfba7ff7e7dc2e9df49ee177fffa7a44acaf02d7eca6a13972cbad89e7.

Sei fasce sagomate sul palo. Volume orientato positivo su tutte, normali discordi da 34 a zero triangoli. Legno davanti al ferro da 7.720 a zero su 19.440 raggi campionati. Sette test, due luci e due distanze per versione. Proposta di trattenere la geometria per verifica artistica, senza adozione automatica. Restano 474 triangoli dei perni oltre soglia UV e verifica usura, LOD, camera e prestazioni UE. Nessuna modifica della build.

## R17 · Revisione → 00, 12, 18 e 20

Tools feature/review-brace-pins da 9eab3b3b23ffcb7d5cae2652459fff3e9b19bb22 a e6294f4605433cfedb6fed420c40a468195e89d0. File scripts/review_visual/pin_{form,contact,verify,tests,cameras}.py e docs/handoff/review-brace-pins.md. Patch 31-brace-pins.patch SHA-256 c89abc62a10180a8d8d94e6b88b6b55fcf019c27dfba4f42377cc458b41a4974. Proposta GLB B SHA-256 c96bebe71517bfdd983c3fb2b6e858a9f93ecf37f16e9dfe5cbd0dbb9bfb2ccd.

Sul telaio R16 i due assi esterni mancano le saette. Il perno esterno destro non interseca alcuna altra parte. R17 corregge i quattro perni, porta i campioni supportati da 865 a 1.732 su 1.732 e i triangoli oltre 8× da 474 a zero. Sette test e dodici render Blender. R7 ora passa su tutto il telaio. Nel confronto a 1080p fra B e D la distanza massima degli inviluppi convessi è 0,77 px in vista orbit e 14,27 px in dettaglio. B proposta per la valutazione artistica. Verificare usura, corrispondenza della Static Mesh, transizioni, illuminazione e prestazioni in UE. Nessuna adozione automatica.

## R18 · Revisione → 00, 12, 14, 18 e 20

Tools feature/review-veyr-latch da c22c632a79493964ff26d97d9262f72a1e2dc1a1 a ccffac7b39cdd029dfa5e91dfcb57d342608ddff. Solo scripts/review_visual/latch_{build,verify,gate,tests,camera,read}.py e docs/handoff/review-veyr-latch.md. Patch 33-veyr-latch.patch SHA-256 3fb6be507fcce28cd6d733d343cff6cd27bb4ced183acf84252e3f2ca3348d58. Anta B GLB SHA-256 480c854b3d8e2fbd1e3df12748b5148e149cc0dc3be83df10b00e01a53728785.

R10 e R11 reimportati presentano un vuoto di 26–31 mm fra barra e tavole. Proposta B con arretramento di 27 mm, due staffe e quattro chiodi. I due appoggi risultano in contatto. Sporgenza rispetto a UCX da 30 a 7,85 mm. Nessuna intersezione anta e telaio nelle 145 pose Blender. Otto test e otto render. Restano da rivedere il legno, otto triangoli UV delle bandelle originali e il costo dei 1.192 triangoli aggiunti. Verificare in UE la coppia effettiva, camera, collisione, luci e LOD. Nessuna adozione automatica.

## R19 · Revisione → 00, 12, 14, 18 e 20

Tools feature/review-veyr-endgrain da ccffac7b39cdd029dfa5e91dfcb57d342608ddff a 471fd3c9d678e744611c6fb36629f3493a08ba44. Nuovi file scripts/review_visual/endgrain_{build,finish,camera,gate,read,tests}.py e docs/handoff/review-veyr-endgrain.md. Patch 35-veyr-endgrain.patch SHA-256 4fe0418aa6c3135d5916ea638b85a693848f1b8c8b74a117bcd0a605228947e9.

Rettifica del verdetto R18 sui segni delle tangenti del ferro. Confrontando con Blender dopo conversione di V, il numero di angoli discordi scende da 3.576 a zero. Per il primo controllo di import usare repair, anta GLB 145384e6419acd9ef7de0c95f01697093e4a2d5e57a913467da892fd474e4933. Per il confronto artistico usare candidate, anta GLB 2bd8fb94e6629bf35295418398857d05514b340ded3ad2e7c40a35c2ff5faaf8. La seconda versione distingue il taglio di testa dal fianco della barra con un quarto materiale. Nessuna modifica a quote, UCX o curva. Dieci test superati. R7 mantiene otto triangoli oltre 8× sulle vecchie bandelle e segnala dispersione UV. Da verificare la tinta, le ombre, i mip, LOD, collisioni e costo nella build autorizzata. Nessun aggiornamento automatico.

## R20 · Revisione → 00, 12, 17, 18 e 20

Tools feature/review-abyss-studs da b0b03fccc9dc76cc0334e08ba75d9e24e3578315 a 15f7719691276415d19b8462683d12399bd8f181. File scripts/review_visual/gate_studs*.py e docs/handoff/review-abyss-studs.md. Patch 37-abyss-studs.patch SHA-256 14b5be639d38f38d44627f17cc5b984497bd6631c03abdd3c360e3f2af17a7df. GLB B SHA-256 6b52991fef78301b0e6abeca652bd20c3a2d27f328fd45a56cd6d0fbebc25631.

Su SM_Abyss001_CombatGate di 12 tre borchioni senza contatto, altri due sulla fuga. Corrette solo le dieci posizioni, ora 7.170 campioni con appoggio su entrambe le letture. Nove test e otto render Blender. Tenere B per l'esame ravvicinato se l'asset è in uso. Il cubo Game ha il perno a metà altezza, la mesh alla base. La collocazione è riferita al generatore 863c0e1. A f94ef4a responsabile ambienti indica ambienti di sua competenza e stanze modulari ricombinabili. 00 coordini l'eventuale impiego del singolo modulo. Nessun nuovo layout o cambio del canone. Verifiche UE ancora da eseguire.

## R21 · Revisione → 00, 12, 18, 14 e 20

Tools feature/review-veyr-strap-uv da 471fd3c9d678e744611c6fb36629f3493a08ba44 a 6fcbe956d229b0e9994178810c5b9284a7a1115a. File scripts/review_visual/strap_{uv,gate,tests,camera,screen,read}.py e docs/handoff/review-veyr-strap-uv.md. Patch 39-veyr-strap-uv.patch SHA-256 3848d667d3cafc19ffbead15b6e6a1ab38d5536726598de01d91aa8507741059. GLB B SHA-256 bf26e1cc652078e2321f9eb388c04250dd1ee9306cc18fc45da072678bd6dffb.

Sul solo R19 repair eliminate le righe dell'ossido dovute alla deformazione UV. Distorsione massima delle bandelle da 9,54× a 2,15×. Le facce larghe scendono da 6,05× a 1,0004×. Undici test e dieci immagini Blender. Copertura di 1,06% nella vista simulata. File e arte restano da rivedere per UV_SPREAD, estremo locale della ruvidità e chiodo sfaccettato. Verifiche UE, LOD e prestazioni non eseguite. 00 e owner confermino l'asset e la distanza prima di ogni adozione. Nessun intervento sulle varianti di interni, sulla galleria o sui raccordi segnalati in comunicazione 0f69a86. R19 candidate resta separata.

## R22 · Revisione → 00, 12, 18, 14 e 20

Tools feature/review-veyr-rivet-seat da 6fcbe956d229b0e9994178810c5b9284a7a1115a a 6039936d49b6e17529986b0e276224cceb92d607. File scripts/review_visual/rivet_*.py e docs/handoff/review-veyr-rivet-seat.md. Patch 41-veyr-rivet-seat.patch SHA-256 d1a8acb831975afcf616910bd93460d490413bff7a24faae0698d79053595fab. GLB B SHA-256 3266be1888bae9444602803d690bc1b99375d0cd1a88a5434bd04b600dc636de. GLB C SHA-256 89b6f583d01f66f19a6879d004ec5e8f60628ea9e4ace21797aa52a1fe60ed6f.

Sull'anta R21 dieci teste separate dalla bandella e due basi oltre la faccia piana. Entrambe le varianti ripristinano l'appoggio nel GLB e nell'FBX. Undici test e dodici render Blender. Se pertinente, provare C a distanza di gioco e B per i primi piani. A 70 cm il massimo scarto proiettato B/C è di 1,08 px a 1080p con campo orizzontale 90°. Verificare in Unreal transizione, collisione, resa e prestazioni. Rimane UV_SPREAD per l'anta. Adozione e corrispondenza dell'asset riservate a 00 e owner. Nessuna modifica alle scene, alla build o ai moduli del responsabile ambienti citati in comunicazione ac0f3ee.

## R23 · Revisione → 00, 12, 18, 14 e 20

Tools feature/review-veyr-oak-front da 6039936d49b6e17529986b0e276224cceb92d607 a 6ca73fe51b85b0918c3a9eb09c04bb9331bf9888. File scripts/review_visual/oak_front*.py e docs/handoff/review-veyr-oak-front.md. Patch 43-veyr-oak-front.patch SHA-256 ea7da5bbdf7325e1a35afeccbaceeacc975e15f4a21cab49d8aae3b1d8674ced. GLB B SHA-256 6a18ae9c78107f2483d6038d188501923b970c8fc1519ee776d2486b6a93dbec.

Sui 90 triangoli frontali di R22 C eliminata la ripetizione a un metro. Tre mappe da 4.096 × 2.048 e una sezione materiale aggiuntiva. Dieci test e dodici render Blender. Raccordo con i fianchi da 36,25 a 1,26 di scarto al 95° percentile. Contrasto ravvicinato maggiore, a distanza di gioco da 7,29 a 6,02. Rimane UV_SPREAD per il resto dell'anta. Adozione condizionata alla conferma dell'asset, al giudizio dell'owner e ai costi effettivi. Import UE, mip, stabilità e prestazioni non eseguiti. responsabile ambienti ha segnalato una rifinitura dei materiali in comunicazione 005e710. Mantenere separato il banco di prova e riutilizzare i controlli se l'asset effettivo è diverso.

## R24 · Revisione → 00, 12, 18, 14 e 20

Tools feature/review-veyr-oak-budget da 6ca73fe51b85b0918c3a9eb09c04bb9331bf9888 a 23e3ff470a014eeee8046b6606c92056c8f7c72f. File scripts/review_visual/oak_budget*.py, parametri opzionali in oak_front.py e oak_front_{camera,gate,reimport}.py, docs/handoff/review-veyr-oak-budget.md. Patch 45-veyr-oak-budget.patch SHA-256 ae6434fcc35006faaaf7ad52f6a21f8c57872e9e27387eadcf1eb943eb433f7e. GLB B SHA-256 2fd15679ee7ce6b983dab7245589f56f10b681d9acbe17948a5b78fd037f5522.

Unica variante leggera nella copia privata R23. Riduzione lungo la fibra sulle sole tre mappe frontali. GLB da 30.182.280 a 8.179.376 byte. Tredici test e dodici render Blender. Errore RGB sulle tavole in gioco simulato 0,37 e 0,30 su 255. Ingrandimento presso la bandella con contrasto fino al 6,8% inferiore. Bordi p95 da 1,26 a 4,34. UV_SPREAD sulle altre tre primitive. Verificare anzitutto il modello effettivo con 00 e l'owner. responsabile ambienti segnala lavori sugli esterni e ingresso della Gilda in comunicazione db6fe6a. Riutilizzare solo il test se il modello è diverso. Conservare A come controllo e per il dettaglio. Import, pressione sulla memoria, filtraggio anisotropo, streaming, LOD, stabilità e prestazioni UE da provare.
