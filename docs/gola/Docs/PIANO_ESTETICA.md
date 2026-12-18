# Piano estetica — La Gola (turno 13 → 16 nov, poi si prosegue)

**Obiettivo:** il gioco deve sembrare il più fotorealistico possibile **sulla GTX 1660 Ti** (6 GB, niente RT/DLSS, 16 GB RAM), con **≥ 40 fps a Soglia e ≥ 50 nei piani** a 1080p (anche con upscaling). Tutto ciò che si fa deve restare valido con una GPU migliore (lì si accendono solo Lumen pieno/Nanite/VSM sopra lo stesso lavoro).

Regole di Brendon: asset già fatti e di qualità prima (generati in Blender solo se mancano); di giorno RAM leggera, 1-8 di notte RAM libera ma **mai un crash**; un processo Unreal alla volta; **editor del personaggio per ultimo**; cinematiche: solo pianificate, non ora; cercare da soli strumenti/codice/tecniche esistenti.

Fonti: tre ricerche del 13 nov (resa su 1660 Ti, generazione procedurale, archivi di asset) — link in fondo.

---

## Principio guida (Brendon, 13 nov): NIENTE PIATTO, NIENTE RETTILINEO
"Le forme delle cose sono brutte, non basta cambiare texture… devono sembrare naturali, quale mondo è perfettamente piatto?"
- Terreno di Soglia/campagna: mesh di terreno (DynamicMesh/ProceduralMesh) con rumore a più ottave, avvallamenti, sentieri incassati, orlo irregolare della Gola; materiale con blend per pendenza (erba/fango/roccia); case e oggetti appoggiati con raycast + zoccolo di pietra.
- Edifici: modelli veri; quelli generati con imperfezioni (fuori squadra di 1-3°, tetti incurvati, piani sporgenti).
- Dungeon: pavimenti di roccia irregolare (pezzi LavaTube `SM_Floor*`), dislivelli, detriti; pareti organiche; stanze non rettangolari.
- Bordi: sassi/terra/cespugli dove gli oggetti toccano terra (PCG o scatter C++).

## 0. Fondamenta tecniche (prima di tutto, perché cambiano il look ovunque)

| Decisione | Scelta | Perché |
|---|---|---|
| RHI | **Provare DX12 + SM6** in una prova separata; se regge, tenerla | Serve per Lumen Lite. In DX11 Lumen non parte. Attenzione: regressione nota 5.8 su GTX 1660 in DX12 **con MegaLights/VSM** → quelle restano spente |
| Luce globale | **Lumen Lite** (`sg.GlobalIlluminationQuality=1`, `sg.ReflectionQuality=1`, `r.Lumen.Reflections.Allow=0`). Tenerla se costa < 4-5 ms (`stat GPU`) | È il salto di realismo più grande; in 5.8 costa circa metà di Lumen High (quello provato). SSGI è deprecato in 5.8 |
| Ripiego GI | Skylight Movable + **DFAO** + GTAO + luci di riempimento senza ombre (colore della superficie illuminata) + emissivi | Funziona anche in DX11; distance field per asset → va bene coi livelli generati |
| Ombre | **CSM** 2 cascade 1024, distanza dinamica ~2000 uu, **Distance Field Shadows** oltre, **contact shadows** 0,05 su torce e sole; ombre solo alle 3 luci vicine (già); niente ombre sui piccoli oggetti | VSM senza Nanite dimezza gli fps; Nanite costa troppo sulla 1660 |
| Nanite | **No** per ora (LOD con `gola_lod.py`) | Costo fisso alto senza vantaggi se non è tutto Nanite |
| Upscaling | **TSR al 67%**, `sg.AntiAliasingQuality=2`, `r.TSR.History.ScreenPercentage=100`, `r.TSR.History.R11G11B10=1` | Più nitido del TAA a pari costo; FSR non dichiarato per 5.8 |
| Texture | **Streaming Virtual Texture** sulle texture 4K Megascans | VRAM da ~8 a ~3,5 GB in casi simili |
| Esposizione | **Manuale o range stretto per bioma** (Min≈Max) + compensazione per stanza | L'auto-esposizione larga è il look "videogioco" (e i lampi visti nei video) |
| Post | ACES (Toe 0,55, Shoulder 0,26, Slope 0,88), film grain 0,15, vignetta 0,35, bloom 0,4, **una LUT per bioma**, saturazione < 1, ombre fredde/luci calde, Light Shafts sul sole | Look cinematografico a costo quasi zero |
| Nebbia | Height fog + **Local Fog Volumes**; volumetrica solo con `r.VolumetricFog.GridPixelSize=16`, `GridSizeZ=64`, distanza 3000-6000 nei piani | Profondità e atmosfera; god ray con coni additivi (tecnica Souls) |
| Istanze | **ISM** (non HISM) per ciò che si ripete non-Nanite; cull distance; warmup materiali al caricamento | Consiglio staff Epic 5.6+; meno scatti |

**Verifica:** foto `-foto` e Sentinella (`Saved\prestazioni.txt`) prima/dopo, stessa inquadratura.

## 1. Materiali (vale per tutto)
- Megascans/Poly Haven 2K, ORM. **Macro variation** (rumore a scala mondo sull'albedo) + **detail normal** su tutto; **TextureVariation**/stochastic tiling (WitchDev/RandomizedTilingMaterials) su grandi pavimenti e pareti.
- **Decal** deferred: sporco, muschio, sangue, crepe, fuliggine sotto le torce.
- Via le tinte piatte: `TexMatFor` diventa l'ultima risorsa, non la regola. Niente oggetti bianchi (i "bianchi" visti sono materiali mancanti/tinte chiare sovraesposte).

## 2. Soglia (la città) — prima area da rifare
**Strumento:** PCG **Shape Grammar in editor, cotta nel livello** (costo zero a runtime) + kit veri.
1. Asset: **Medieval Village Megascans Sample** (dal launcher, stanotte), Goddess Temple Megascans (tempio della Fiamma Vigile), Dark Ruins; Poly Haven per props. Se mancano pezzi a graticcio: scansioni Sketchfab CC0/CC-BY (es. *Maison à colombages*) decimate in Blender, oppure moduli generati in Blender.
2. Esportare il layout attuale di Soglia (strade, sei piazze, lotti, buco della Gola) dal C++ in un livello (commandlet).
3. Grafo PCG "casa": contorno del lotto → piani → facciata `[Zoccolo][Graticcio]*[Angolo]` → tetto; grafo "arredo": detriti, piante, carri, barili lungo i muri (filtri distanza/pendenza).
4. Terreno: fango/ciottoli/erba a strati con blend + decal; strade lastricate vere.
5. Folla: corpi MakeHuman con vestiti CC0 per ora (MetaHuman dopo).
6. Prova fps a ogni passo (obiettivo ≥ 40).

## 3. Dungeon per bioma
**Strumento:** layout C++ esistente + **pezzi veri per bioma adattati alla casella** (come le Cripte) + **PCG GenerateLocal** dopo la costruzione per vestire (seed = piano). Il Surface Sampler non va su geometria creata a runtime (bug 5.7.3): il C++ passa al grafo spline/punti (muri, orli, angoli).

| Piani | Bioma | Pezzi (già in Content) | Vestizione PCG |
|---|---|---|---|
| 1-10 | Cripte di sale | MedievalDungeon Crypt (fatto) | ossa, candele, bare, macerie, cristalli di sale |
| 11-20 | Bosco sotterraneo | LavaTube `SM_Wall/Floor/Ceiling` + SoulCave alberi/radici | radici, funghi, foglie, Megaplant |
| 21-30 | Lago | SoulCave rocce di fiume, cascate | pozze, ciottoli, nebbia bassa |
| 31-40 | Caldera | LavaTube + LavaMat/Magma | lingue di lava, fuliggine, braci |
| 41-50 | Mare pensile | SoulCave/RockSample + acqua | conchiglie, alghe, sale |
| 51-60 | Selva di pietra | ApexNature dolomiti, RockSample | muschio, felci |
| 61-70 | Sole nero | OldMine (travi, binari) + rocce scure | cristalli, detriti |
| 71-80 | Cenere/tempo | UndergroundTunnel (mattoni, condotti) come rovine | cenere, oggetti fermi nel tempo |
| 81-90 | Ventre | da generare (Blender: carne/ossa, triplanare) | membrane, ossa |
| 91-100 | La bocca | da generare | denti, saliva/nebbia |
- Caverne organiche: **pezzi di caverna cotti in editor** (Geometry Script/Blender: capsule → voxel → smooth → rumore → static mesh con LOD), composti a runtime con `Adatta`. Geometry Script a runtime solo per i raccordi, dopo misure.
- Stanze fatte a mano (già 47): passare a template per bioma (Level Instance), stile Spelunky; studiare BenPyton/ProceduralDungeon (CeCILL-C) per il sistema porte.
- Niente più pavimenti a scacchiera/esagoni.

## 4. Luce e atmosfera per bioma
- Una "ricetta luce" per bioma: colore e intensità skylight/sole, esposizione fissa, LUT, nebbia (colore/densità/volumi locali), luci di riempimento, particelle (polvere, cenere, spore, gocce: SoulCave ha effetti pronti).
- Torce: luce calda tremolante + contact shadows; fuliggine decal sopra.

## 5. Mostri e personaggi
- **Paragon** (gratis su Fab, solo Unreal, senza marchio): Sevarog, Khaimera, Grux, Rampage… come padroni/élite realistici con animazioni. **Game Animation Sample** (500+ animazioni mocap) per giocatore e umanoidi.
- Mostri comuni: sostituire i Quaternius più visibili; Sketchfab CC-BY solo se ben fatti (crediti nei titoli di coda: file `Docs\CREDITI_ASSET.md`).
- Armatura visibile sul personaggio (estetica rimandata finora).
- MetaHuman per gli NPC principali (dopo); MetaHumanCrowd per la folla (da valutare per prestazioni).
- **Ultimo:** editor del personaggio.

## 6. Cinematiche (solo pianificate — non ora)
- Level Sequence fatte in editor con **binding per tag** (`SetBindingByTag`) → funzionano con padroni e piani generati; `ALevelSequenceActor` spawnato a runtime.
- CineCamera + Rail/Crane; volti con **MetaHuman Animator** da video; trailer con **Movie Render Queue** (lento ma fattibile sulla 1660).
- Prime candidate: arrivo a Soglia, apertura della Gola, morte di un padrone (già c'è il rallentatore), il 69 (dissolvenze), finale al 101.

## 7. Ottimizzazione continua
- Dopo ogni blocco: Sentinella + `stat GPU`; se < obiettivo: cull distance, LOD, ombre, densità PCG (`pcg.FrameTime`), risoluzione TSR.
- PSO/shader: warmup dei materiali al caricamento del piano.

## Asset: dove prenderli
- **Senza account (subito):** Poly Haven, ambientCG, cgbookcase, ShareTextures, TextureCan (CC0), Smithsonian CC0 (teschi/minerali), API pubblica Sketchfab per cercare.
- **Launcher Epic (sempre loggato, di notte con computer use):** Medieval Village Megascans, Goddess Temple, Dark Ruins, Paragon, Game Animation Sample.
- **Serve un account (da proporre a Brendon solo quando chiede altri asset):** Sketchfab (download), Mixamo (Adobe ID), BlenderKit, Poliigon.
- Scartati perché stilizzati: Kenney, Quaternius (in uso provvisorio), OpenGameArt, Poly Pizza, ElderBoom Hollow (fantasy colorato, 12 GB). Dungeon Architect: a pagamento.

## Ordine di esecuzione
1. **Fondamenta (§0)**: prova DX12 + Lumen Lite vs ripiego, TSR, esposizione per bioma, post. Foto prima/dopo + fps. *(il giorno 14)*
2. **Notte 13→14**: launcher → Medieval Village Megascans (+ templi/rovine, Paragon, Game Animation Sample).
3. **Soglia** (§2). 4. **Biomi 11-40** coi pezzi LavaTube/SoulCave (§3). 5. **Luce per bioma** (§4). 6. Biomi 41-100. 7. Mostri (§5). 8. Ottimizzazione finale. 9. Editor del personaggio.

## Stato
- 13 nov 19:20: inventario; ricerche fatte; piano scritto. Compilazione della correzione della rotolata in corso (si era bloccata due volte: riavviata pulita).
- Notte: launcher alle 1:07 (programmato).
- 20:25: compilazione riuscita (40 min: ffmpeg di Foodja occupava la CPU). `prova_leggera.ps1 -Qualita gioco` (1600x900, scalability 2) per le foto "prima/dopo". Il gioco oggi è **forzato in DX11** (`-d3d11`): la prova DX12+Lumen Lite richiede la compilazione degli shader SM6 → di notte.
- 20:40 (scritto, da compilare dopo le foto "prima"): contact shadow 0,05 sulle 3 luci con ombra e 0,03 sul sole; light shaft bloom del sole; ACES Toe 0,56/Shoulder 0,26/Slope 0,88; ombre fredde/luci calde; grana 0,15; TSR al 67% provato e TOLTO (14 nov 04:00: ProfileGPU = 5,3 ms sulla 1660 Ti) → di nuovo TAA all 85%. Da fare: DFAO (serve GenerateMeshDistanceFields → notte), esposizione per bioma (misurare prima).
- 14 nov 01:00 (commit 5567e73): fondamenta compilate; falò = SM_Fire_Pit + P_Pit_Fire; Cripte: Sale_Pilastro/Lapide/Statue → MedievalDungeon (GolaAssetReali, percorsi completi); **terreno naturale di Soglia** (GolaTerreno.cpp, camminata 6/6 ok); **Gola rifatta** (GolaVoragine.cpp: tubo di roccia scuro + 154 pareti LavaTube + speroni + catene + nebbia scura locale + respiro rosso); 146 materiali dei pacchetti con flag ISM (gola_mat_flags_pacchetti.py). Fps Soglia 33-48 a 1600x900.
- Pipeline AI pronta in D:\AI (riusa D:\ComfyUI_Gola con DreamShaperXL Lightning e D:\Trellis2_Gola; genera.ps1 -Modo img|3d -Avvia). TRELLIS ~2h20 a modello: lanciarlo di notte. TripoSR NON reinstallare (Brendon: TRELLIS è superiore).
- 14 nov 02:00 (commit 7c17d20): **kit rovinato Geometry Script** (`gola_gs_kit.py` → /Game/LaGola/GS: 3 muri ±40 cm con bordo frastagliato, 2 pavimenti, 1 soffitto, 1 pilastro) usato dal piano 11 in giù (varianti a caso, texture del bioma, soffitti al posto della lastra piatta, Adatta non schiaccia lo spessore). **Materiali fotografici sulle case** (GolaCittaMateriali.cpp: intonaco muschiato, tegole, legno scrostato, pietra, tempio in blocchi). Plugin GeometryScripting abilitato.
- **Launcher Epic: il controllo automatico non funziona** (né clic né tasti: probabilmente gira con privilegi elevati). Serve Brendon per 5 minuti: aggiungere/scaricare Medieval Village Megascans Sample, Goddess Temple Megascans Sample, Dark Ruins, Paragon (Sevarog/Khaimera/Grux), Game Animation Sample.
- Da fare: cubo color marmo e "bolle" del vecchio kit nei piani; dominante blu del Mare; carri bianchi; case-cubo procedurali (camini bianchi) con imperfezioni; vista orizzontale della Gola dalla piazza.
- Prossimo (vecchio): kit di pareti/soffitti/pavimenti "rovinati" con Geometry Script (Brendon: "prova gli strumenti di Unreal"); vista orizzontale della Gola dalla piazza; notte: launcher (Medieval Village Megascans).

## Fonti principali
Lumen Performance Guide · Tom Looman, 5.8 performance highlights · note 5.8 · forum Epic: SSGI deprecato, regressione GTX 1660 DX12 5.8, Lumen e SM6, VSM vs CSM, ISM vs HISM · contact shadows, DFAO, TSR, volumetric fog, virtual texturing (doc Epic) · WitchDev/RandomizedTilingMaterials · PCG generation modes, Shape Grammar, Biome Core, Cassini, Electric Dreams · BenPyton/ProceduralDungeon · mxgmn/WaveFunctionCollapse · watabou TownGeneratorOS · Geometry Scripting · SetBindingByTag/Dynamic binding (Sequencer).
- 14 nov 04:40 — **Misura fps pulita**: `prova_leggera.ps1 -Modo "-camminata -novideo" -Qualita gioco` (la registrazione video e gli scatti falsano gli fps: 2 fps con la registrazione a 1600x900!). Soglia: **42 fps di media** (mediana 41) a 1600x900 qualità 2, TAA 85%. ProfileGPU automatico negli scatti 09_piazza e 11_piano1 del -foto (log `foto_run.log`, cercare "GPU Profile").
  - Gola alleggerita: 3 anelli x 15 pareti LavaTube (prima 7x22: base pass 24 ms), 40 massi sull'orlo, cull 9-11k.
  - Kit GS alleggerito (muro 10x2x11 suddivisioni, pavimento continuo 3x3 per casella, cull 90 m). Piano 15 ~22 fps nelle foto (da rimisurare con -novideo in un piano).
  - Da valutare: DBuffer forza il depth prepass (2-3 ms) ma non usiamo decal → r.DBuffer=False (ricompila tutti gli shader: farlo di notte).
- 14 nov 05:20 — DBuffer spento (r.DBuffer=False): il prepass ora è forzato dalle Virtual Texture (1,7-3,7 ms), nessun guadagno ma nessun danno. **Luci puntiformi oltre (raggio + 35 m) spente** dal gestore delle ombre (riaccese solo quelle spente da lui): Soglia **da 42 a 55 fps** di media (mediana 60) a 1600x900. Da verificare di notte in città che le vie lontane non sembrino troppo buie.
- 14 nov 05:50 — **DX12 + LUMEN LITE ADOTTATO.** Prova `Tools\prova_lumen.ps1`: 69 foto senza crash; camminata pulita Soglia **50,7 fps media / 54 mediana** (senza Lumen 55/60). Luce più realistica (ombre e rimbalzi sotto portici e tempio). Ora: DefaultEngine `r.DynamicGlobalIlluminationMethod=1`, `r.ReflectionMethod=2` (SSR), `r.GenerateMeshDistanceFields=True`; GIOCA.bat `-dx12` + `sg.GlobalIlluminationQuality 1, sg.ReflectionQuality 1, r.Lumen.Reflections.Allow 0` (vecchio GIOCA in `_to_delete\GIOCA_dx11.bat`). `prova_leggera -Qualita gioco` usa DX12+Lumen; la modalità leggera resta DX11 (Lumen non attivo). Attenzione: nei piani chiusi Lumen scurisce → controllare l'esposizione per bioma. Niente MegaLights/VSM (regressione nota della 1660 in DX12).
- 14 nov 06:35 — Campagna fuori dalle mura: sottobosco fotografico (forest_floor) al posto del prato piatto. Con Lumen le Cripte sono cupe e calde (bene); la vista dall'orlo della Gola in DX12 è più slavata (rimbalzo del cielo sulle pareti): da scurire.
- 14 nov 06:55 — Gola con Lumen: nebbia scura fin quasi all'orlo + **esposizione che si abbassa guardando giù nell'abisso** (GolaVoragineEsposizione: fino a -1,8 EV quando la camera è vicina e punta in basso). Il pozzo ora resta buio.
- 14 nov 07:10 — **Collaudo 128/129** (DX11 leggero). Le prove della capriola ora passano. Nuovo KO: "Schivata (Spazio)" da ferma = 55 cm (soglia 60), stamina recuperata: indagare (terreno non piatto dietro al giocatore? parata della prova prima?).
- 14 nov 07:50 — Secondo collaudo: la schivata ora passa, ma 6 KO diversi (prima persona V, colpire un mostro, scale, affondo, fogne) mai visti nel giro precedente con lo stesso codice → probabilmente il PC era in uso (finestra senza fuoco / fps). Da ripetere a PC libero prima di indagare.

## Rilievo dei piani (14 nov, Brendon: "è tutta roba piatta, studia come si modellano i piani")
Ricerca fatta (Level Design Book, Red Blob, Ghost Ship/DRG, doc Epic navmesh). Regole adottate:
- Griglia 2D = topologia; una funzione `GolaRilievoQuota(x,y)` (pavimento) e `GolaRilievoSoffitto(x,y)`; `TileToWorld` aggiunge la quota → tutto segue il terreno.
- Pendenze ≤ 30-35°, mai 40-50°; gradini veri ≤ 30 cm (navmesh sale 35, personaggio 45: da allineare); pochi piani di calpestio netti meglio di ondulazioni continue.
- Compressione/espansione: corridoi 3-3,2 m, sale 7-12 m, padroni 14-20 m; strozzatura prima delle sale, ingresso sopraelevato di 1,5-3 m ("vista e poi raggiungi").
- 1 landmark alto e illuminato per piano; luce calda sull'obiettivo.
- Prossimi passi in ordine: (fatto) campo di quote + soffitto variabile + muri alti; soffitto per tipo di stanza (distanza dal muro); piatto attorno a porte/uscita/template; terrazze nelle sale grandi con 2 accessi; colonne/archi nelle sale alte; erosione dei bordi con automa cellulare + controllo connessione; soppalchi per ultimi. No SDF/marching cubes ora.
- Rischio principale: tutto ciò che assume Z = 0 (teletrasporti, Sentinella, FellOutOfWorld, effetti a terra) → collaudo + camminata + foto per bioma dopo ogni passo.
- Ricette per bioma: vedi la ricerca (bosco ±1,2 m con radici-creste e albero gigante; lago con isole e passerelle; caldera a terrazze da 1,5 m con colate; mare con conche e scogli; selva con altopiani a +3 m e pilastri; rovine con lastre inclinate; ventre con conche e creste morbide, strozzature a sfintere).
- 14 nov 11:55 — **RILIEVO DEI PIANI fatto** (GolaPavimento.cpp + TileToWorld): quote fino a 1,9-3,8 m per bioma dal piano 11, soffitto 3,4-8 m, muri affondati e alti, pavimento a blocchi 12x12 con collisione e navmesh (una mesh unica dava 8 fps: navmesh dinamico). Partita automatica piano 15: combatte, nessuna anomalia, 26-32 fps (gioco ~27 ms: 250 mostri; scheda 12 ms) → ottimizzare la logica dei mostri lontani.
- 14 nov 12:30 — Cripte con Lumen: +0,9 EV (solo F<=10; negli altri piani l'esposizione era gia giusta). Da sistemare: forzieri che galleggiano di qualche decina di cm sulle pendenze (appoggiare con la quota del punto, non del centro casella).
- 14 nov 13:10 — Collaudo col rilievo **129/129**. Soffitto per forma della stanza (distanza dal muro: corridoi/bordi 3,2 m, centro sale fino a ~9 m). Prossimo: colonne/pilastri di roccia nelle sale alte, landmark illuminato, terrazze; mostri (i Quaternius tinti sono ora il difetto piu visibile: servono Paragon dal launcher).

## SVOLTA DI DIREZIONE (14 nov 13:30) — riferimenti di Brendon in `Docs\Riferimenti_Asset\Ambienti_14nov\` ("ti sembra esteticamente simile?" → no)
Cosa hanno i riferimenti e a noi manca: scala enorme e spazi APERTI (pareti di centinaia di metri, vuoto, nuvole sotto), luce abbondante (raggi nella foschia), verde ovunque (muschio, erba, fiori, rampicanti), acqua (cascate, laghi turchesi), forme giganti uniche per strato (alberi colossali, piattaforme a calice, pilastri), città in una conca sul pendio con montagne e mare attorno.
Regola: prendere scala/luce/vegetazione/atmosfera, NON copiare luoghi o disegni specifici di un'altra opera; usare i biomi già decisi da Brendon.
Ordine: 1) Soglia a conca a terrazze + corona di montagne + foschia e raggi. 2) Bosco 11-20 come STRATO APERTO (niente soffitto, parete lontana altissima, tronchi giganti Megaplant, tappeto d'erba/fiori, raggi, cascate). 3) Lago 21-30 e Mare 41-50: acqua turchese, isole, nebbia d'acqua. 4) gli altri strati, ognuno con la sua forma gigante. Le Cripte 1-10 restano chiuse (contrasto: si esce dal buio nello strato aperto).
- 14 nov 13:50 — Brendon: **cielo aperto quasi ovunque** (grotte chiuse solo ogni tanto) → GolaCieloAperto: 80% dei piani aperti. Soglia a conca scritta (terrazze +18 m, corona di montagne, rete di sicurezza per giocatore/NPC sotto il terreno, folla appoggiata): in compilazione.
- **Vegetazione (Brendon, 14 nov 13:55)**: un bioma **estremamente rigoglioso** (il Bosco 11-20: tappeto d'erba e fiori, felci, rampicanti, tronchi giganti, chiome); vegetazione anche nelle altre aree ma **coerente col luogo**: alberi di sale (Cripte), alberi elettrici (Tuono), alberi di vuoto (**attaccano se sei Sacro**), alberi di luce (**attaccano se sei Vuoto**), di brace (Caldera, già c'è la Selva di Brace), di ghiaccio, coralli (Mare)… → GAMEPLAY: alberi ostili in base all'elemento del giocatore (Patto/arma): da progettare (radici che frustano? scarica? spore?) con danno dell'elemento dell'albero.
- 14 nov 14:50 — Brendon ha ripreso il PC: tutto fermo. Stato (commit d65244f): Soglia a conca + montagne (montagne ancora chiare/senza dettaglio: materiale da sistemare), cielo aperto all'80%, vegetazione degli strati compilata con le misure corrette ma NON ancora rivista in foto (prima prova: 14 mila piante al piano 15, radici/rocce fuori scala → corrette; caricamento del piano 29 s e 20 fps: da ottimizzare con celle e meno specie pesanti). Alberi Poly Haven grandi saltati dall'import (>60 MB): jacaranda, fir, pine.
- 14 nov 15:20 (scritto, NON compilato: Brendon usa il PC) — vegetazione: istanze in blocco (AddInstances) e tappeto al 60%; montagne di Soglia in roccia (sezione 2 del terreno, rock_wall_10 a scala 14 m). Alla ripresa: compilare, foto piano 15 + città, camminata -novideo, collaudo.
- 14 nov 15:40 — Compilato (bassa priorità). Prova leggera chiusa dalla guardia RAM (Chrome aperto: il gioco non ci sta) dopo 23 foto: **niente prove mentre Brendon usa il PC**. Dalle foto di città (qualità minima): la corona di montagne ora è di roccia e chiude l'orizzonte; da controllare a PC libero: NPC enormi/vicinissimi alla camera nelle foto 03-04, gente sui tetti, vegetazione del Bosco non ancora vista.
- 14 nov 17:10 — Brendon: **non un tempio ma una CHIESA** per la religione (Fiamma Vigile): sostituire l'edificio del tempio a Soglia (modello vero da kit/Megascans o Blender). Bosco a cielo aperto visto in foto (felci, alberi, pareti lontane): suolo verde troppo saturo → scurito; fps 14-16 (gioco 37 ms: 250 mostri + ~60 gruppi di piante; scheda 27 ms) → URO sui mostri, max 2 varianti per pianta, distanze di disegno 14-45 m.
- 14 nov 17:50 — Bosco: fps da 15 a 22 (mediana, in combattimento continuo): ombre a cubo solo per 1 luce nei piani aperti, mai dalla luce del giocatore; URO mostri; max 2 varianti per pianta. Profilo GPU 25 ms; il limite ora è il thread di gioco (33 ms, di cui ~10 la logica dei 250 mostri, il resto animazione/movimento dei mostri svegli) → prossima ottimizzazione: meno mostri attivi contemporaneamente / ossa a frequenza ridotta per i mostri in combattimento lontani.
- 14 nov 18:15 — Piani aperti: pareti in roccia muschiosa (non mattoni); suolo del Bosco con foglie. Restano: suolo ancora verde-lime sotto il sole (probabile: tinta del materiale PBR + esposizione), vegetazione rada rispetto ai riferimenti, mostri low-poly che dominano l'inquadratura. Il salto vero richiede asset: Megascans (fogliame a LOD) e Paragon dal launcher (Docs\DA_FARE_BRENDON_LAUNCHER.md).
- 14 nov 18:50 — **Scoperto e corretto**: dalle 15:21 le compilazioni non partivano (cmd vecchio che teneva il log) → le prove del pomeriggio usavano codice vecchio. Ricompilato davvero (dll 18:38): suolo del Bosco marrone di foglie (non lime), tinte PBR corrette (x0,5), case non slavate, montagne di roccia attorno a Soglia, sole dorato nel Bosco, esposizione dei piani aperti -1,1. Da rimisurare gli fps col codice nuovo.

### 14 nov 19:30 — Cieli rubati e Bosco Rovesciato
- Misura col codice nuovo: Bosco in combattimento 16-17 fps (gioco 33 ms = logica di 250 mostri, scheda 26 ms). Prossima ottimizzazione: thread di gioco.
- **Cieli**: 10 cieli unici (`GolaCieli.cpp`, `M_GolaCielo` da `gola_cieli.py`, foto Poly Haven 8K in `/Game/LaGola/Cieli`, dettagli in `SCHEDE_BIOMI.md`). Giro foto: `-foto -fotocieli`.
  Prima prova: mare sopra la testa, sole nero, aurora e luna annegata riusciti; menu del titolo davanti alle foto (corretto), cielo frantumato troppo regolare (corretto), spore invisibili (corrette).
- **Bosco Rovesciato**: guglie dagli affacci e alberi capovolti dalle pareti (58 alberi, 10 guglie); Nanite su tronchi/radici/cliff (`gola_nanite_alberi.py`, flag nanite su `/InterchangeAssets/gltf/M_Default`).
- 14 nov ~20:00: giro foto dei cieli riuscito su tutti e 10 gli strati (cupola che segue la camera: lontano dall'origine il cielo era nero; tour invulnerabile). Foglio mandato a Brendon (`Saved\Foto\Brendon\cieli_strati.jpg`).
  Da ritoccare: Cripte piatte (cristalli poco visibili), fulmini della Selva rari nelle foto, vene del Ventre troppo regolari, stelle della Bocca invisibili; i piani aperti restano scuri al suolo.
  Prossimo: ottimizzare il thread di gioco nel Bosco (16 fps), poi ritocchi dei cieli.
- 14 nov 21:00 — **Ottimizzazione del Bosco**: `-statdump` (sentinella: classi che fanno Tick + `stat dumpave`) ha mostrato ~300 mostri svegli che giravano a ogni fotogramma (scheletro, movimento, AIController, percorso). Ora anche i mostri che ti hanno visto rallentano con la distanza (20/10/4 volte al secondo oltre 20/45/80 m), compresi cervello e percorso. **Bosco in combattimento: 16 → 27 fps** (gioco 33 → 18 ms). Collo di bottiglia ora: thread di disegno ~35 ms e scheda ~25 ms.
- 14 nov 21:30 — Ritocchi dei cieli: cristalli di sale più grandi, fulmini più frequenti, vene del Ventre irregolari, stelle della Bocca visibili; esposizione dei piani a cielo aperto da -1,1 a -0,75 (suolo non più nero). Il primo scatto delle Cripte resta nero solo perché lo shader del cielo, ricreato a ogni ritocco, si compila al primo uso.
  Prossimo: la CHIESA al posto del tempio (richiesta di Brendon), poi alberi che reagiscono all'elemento.
- 14 nov 21:55 — **CHIESA della Fiamma Vigile al posto del tempio** (richiesta di Brendon): modellata in Blender con `Tools\Blender\chiesa.py` (navata romanico-gotica con contrafforti, finestre ogivali, rosone, portale strombato, abside, campanile con cella campanaria e cuspide, fiamma di ferro in cima), import `gola_chiesa_import.py` -> `/Game/LaGola/Env/SM_Soglia_Chiesa`, materiali fotografici automatici (pietra, coppi, legno). Testi "Tempio" -> "Chiesa" (città, missioni, riti, finale). Foto: `-foto -fotochiesa`. Da fare: l'interno è ancora quello del vecchio tempio (sala con panche): rifarlo da chiesa (navata, colonne, altare con la Fiamma).
- 14 nov 22:40 — **Interno della chiesa** rifatto: basilica a tre navate 14x28 m alta 11,5 (colonne del kit Crypt con capitelli, architravi, cleristorio con finestre alte e fasci di luce, capriate e tetto a due falde, panche di legno scuro lungo la corsia rossa, lampadari, candelieri, braciere della Fiamma Vigile dietro l'altare tra due stendardi). Foto `-foto -fotochiesa` (scatti 5-7 dentro). Mandata a Brendon.
  Prossimo: alberi che reagiscono all'elemento (progetto in SCHEDE_BIOMI.md).
- 14 nov 23:40 — **Alberi vivi** (`GolaAlberiVivi.cpp`): 3-5 per piano aperto (dall'11), una specie per strato (luce, acqua, ghiaccio, corallo, elettrico, vuoto/luce al Sole Nero, brace, vene, vuoto), frutti luminosi e luce del loro colore. Se porti l'elemento che li irrita (Patto/Tradimento o elemento dominante dell'arma) entro 9 m: avviso 1,2 s, poi colpo del loro elemento (10 + 0,7 x piano), ricarica 4 s; col loro stesso elemento una volta ti curano (+25%). Il log li conferma su tutti gli strati; **le foto non li inquadrano ancora bene** (scatto "albero" nel `-fotocieli`): da rifare con una camera migliore. Cripte (1-10) senza alberi di sale: lì il piano non usa il pavimento continuo.
- 15 nov 00:20 — Alberi vivi e Bosco Rovesciato rifatti con alberi IN PIEDI: `dead_tree_trunk` di Poly Haven è un tronco caduto (sdraiato), sembravano travi. Ora quiver tree per gli alberi vivi; nel Bosco solo modelli verticali (filtro sulle misure). Foto ok: alberi vivi visibili con i frutti luminosi (ancora un po' bianchi). Camera delle foto con ricerca della vista libera.
- 15 nov 01:30 — **Collaudo 130/130.** Trovati e corretti: i posti dei personaggi (`PlaceLoc`) non seguivano la conca della città (Sela davanti alla baracca era sotto terra: nessuno poteva parlarle); il posto "tempio" (Padre Aldo, fedeli) era dentro la navata della chiesa -> spostato sul sagrato. I KO di prima persona e cavalcatura erano solo shader in compilazione all'avvio (5 fps). Porta della tana: dipende dalla pianta casuale del piano 10 (a volte nessun varco attorno all'arena): da guardare.
- 15 nov 02:00 — **Bosco Rovesciato giocabile in verticale** (richieste di Brendon, dettagli in `Docs\BIOMA_FUNGHI.md`):
  - `GolaFunghi.cpp`: l'uscita dei piani 11-20 è una DISCESA DI FUNGHI CAPOVOLTI (14 cappelli a spirale nell'affaccio, gradini di 48 cm, un vuoto da passare in CORRENTE ASCENSIONALE, dal fungo più profondo si scende). Prova `-foto -fotofunghi [-fotofunghipiano=N]`: resta in piedi sul fungo, la corrente solleva di 5 m.
  - Piani 16-20: lamelle NEON azzurre/viola (`M_FungoNeon`, `gola_fungo_neon.py`), 18 funghi capovolti giganti sopra lo strato con passerelle a zig-zag.
  - `GolaRampino.cpp`: RAMPINO [Y / rotella] sugli anelli d'ambra entro 16 m; aree segrete con forziere sopra ogni corrente (raggiungibili solo corrente + rampino); anello sull'orlo per risalire.
  - `GolaTrappole.cpp`: TRAPPOLA A GANASCE dal fabbro e negli avamposti (35 monete), [U] per posarla, ferisce e blocca il mostro 3,5 s (padroni 1,2 s).
  - Cielo: sotto l'orizzonte ora c'è l'abisso (prima si vedeva un piano grigio dagli affacci).
  - Sentinella: chi sta su un fungo o galleggia in corrente non viene "salvato".
  Da fare: Chimera che vola (piano 20), nemici dei funghi, funghi eretti coi ponti (11-15), lamelle meno regolari; rampino e trappole non ancora provati a mano.
- 15 nov ~02:40 — Brendon: "migliora l'estetica per ora; come prossima cosa voglio il sistema di combattimento, il parry, ecc." -> DOPO il turno estetico (o quando lo dice lui): rifare il combattimento (parata/parry con finestra precisa, contrattacco, schivata, combo, hit-stop, reazioni dei nemici). Coda già aperta: Chimera che vola (piano 20), nemici dei funghi, funghi eretti coi ponti (11-15).
- 15 nov 03:10 — **Collaudo 132/132** (nuove prove: trappole dal fabbro, trappola che cattura un mostro, rampino fino al fungo segreto a 19 m). Corretto un CRASH: le forme del motore caricate in variabili statiche (cono, cilindro, sfera, materiali) senza radice venivano liberate dal GC al cambio di piano -> AddToRoot in GolaFunghi/GolaRampino/GolaTrappole.
- 15 nov 04:00 — **Acqua** (`GolaAcqua.cpp`, `gola_acqua.py`: M_GolaAcqua traslucida con onde e riflessi, M_GolaCascata): pozze del colore di ogni strato, LAGO negli affacci del Lago degli Annegati (si guada), cascate dalle pareti della Gola. Prova `-foto -fotoacqua`.
  **Meteo** (`GolaMeteo.cpp`): particelle per strato attorno alla camera (sale, spore, pioggia, neve, plancton, polvere, cenere, cenere che sale, spore rosse, braci) in un solo gruppo di istanze + nebbia bassa (Bosco, Lago, Ventre).
  **Funghi-torre** piani 11-15 (`GolaFunghiTorre.cpp`): 5-7 torri con lamelle neon, piattaforme, scala a chiocciola, ponti, forziere e anello del rampino in cima. Prova `-foto -fototorri` (resta in piedi sulla piattaforma a 14 m).
  **Forme giganti** (`GolaFormeGiganti.cpp`): torre sommersa, colonna di fiamma gelata, leviatano, gigante pietrificato, cattedrale spezzata, cassa toracica colossale, anello di denti. Visibili: gigante, costole, denti; ingrandite le altre (erano dietro la corona).
- 15 nov 05:00 — Forme giganti spostate tra il quadrato giocabile e la corona (oltre la corona le pareti alte le nascondevano: verificato con una foto dall'alto, `-fotoalto`) e scalate sulla distanza. Visibili: gigante pietrificato, cassa toracica, cranio del leviatano, denti, cattedrale spezzata, colonna gelata (poco leggibile). La torre sommersa del Lago ancora fuori inquadratura. **Cripte (1-10)**: alberi di sale, pozze di salamoia, colonna di sale. Foglio mandato a Brendon.
  Prossimo: interni della città (Gilda, Locanda, botteghe), rifiniture (lamelle, bordi degli affacci), torre sommersa.
- 15 nov 06:00 — **Interni** della città rivestiti (pietra o intonaco fotografici, assi/lastricato, travi a vista, intelaiatura di legno, finestre con fasci di luce; prova `-foto -fotointerni`). Lamelle neon irregolari. **Pareti di roccia dentro gli affacci** (prima dal vuoto si vedevano i quadrati scuri del sotto-pavimento).
- 15 nov 06:50 — Misura del Bosco dopo le aggiunte: combattimento ~20 fps di mediana (prima 27): scheda 13 ms nella scena tranquilla (ProfileGPU nello scatto funghi_2), il limite è il thread di gioco (300 mostri, 21-24 ms) più ~700 attori nuovi (pezzi dei funghi, spore, frutti, pozze, anelli). Ottimizzati: spore delle correnti a fotogrammi alterni e solo vicino, mira del rampino 10 volte al secondo, niente ombre su pali e piattaforme delle torri. DA FARE: convertire spore/frutti/pezzi dei funghi in gruppi di istanze (meno attori).
- 15 nov 08:00 — Spore delle correnti in un gruppo di istanze: **Bosco in combattimento 23 fps di mediana** (gioco 16,6 ms, attori 2820 da 3370). Corretto un bug della discesa dei funghi: negli affacci stretti la spirale si sovrapponeva e la corrente risucchiava chi stava sui funghi bassi (ora: corrente solo nei 4,5 m sotto la cima, vuoto con corrente solo se un giro ha più di 10 funghi; correnti degli altri affacci più vicine al centro). Provato sui piani 12, 13, 17: si resta in piedi sul fungo più profondo, la corrente solleva.
  **Collaudo 131/132**: KO solo "Cavalcatura" ferma (0 cm), probabile shader in compilazione all'avvio (materiale neon appena ricostruito, come il 15 nov alle 00:10): da riverificare a cache calda.
- 15 nov 08:40 — **Collaudo 132/132** a cache calda (la cavalcatura passa: era la compilazione degli shader). Torre sommersa al posto giusto (foto dall'alto) ma chiara su cielo coperto: ora scura con una luce calda in alto.
- 15 nov 09:30 — Meno attori: orli luminosi dei funghi-pedana (un gruppo di istanze per piano) e frutti degli alberi vivi (un gruppo per albero). Giro foto leggero senza crash.
- 15 nov 10:15 — Colonna di fiamma gelata della Caldera leggibile: lingue di fiamma azzurre, strette e alte, ferme a mezz'aria attorno e sopra la colonna.
- 15 nov 11:00 — **Arredo degli strati profondi** (`GolaArredoBiomi.cpp`, istanze senza collisioni): Sole Nero schegge d'ossidiana e cristalli viola, Tempo massi sospesi e colonne spezzate, Ventre ossa sparse, Bocca denti dal terreno (260 pezzi per strato).
- 15 nov 12:00 — Soglia: **ex voto sull'orlo della Gola** (171 tra candelieri, lanterne, ceste e ciotole, 15 fiammelle). Scatto dell'orlo aggiunto a `-fotochiesa` (n. 8).
- 15 nov 12:40 — Alberi elettrici (Selva, 51-60): archi a zig-zag tra le punte della chioma ogni 1,5-4 s con lampo della luce. Piano 52 senza errori (arco troppo breve per la foto).
- 15 nov 13:30 — **Vegetazione coerente per strato** (`GvAmmessa` in GolaVegetazione.cpp, 9 specie nuove: erbe, muschio, ortiche, tarassaco, piante cristalline, rami secchi, ceppi): Bosco 21 specie, Lago 12 (canneti, erbe, ceppi), Caldera 5 (cristalline e rami secchi), Mare 6 (muschi, radici a corallo), Selva 7, Sole Nero 3 (secco), Tempo 4 (carbonizzato). Prima ogni strato aveva le piante del Bosco.
- 15 nov 14:10 — Misura di Soglia (camminata, qualità di gioco, -novideo): **45 fps di mediana, 49 di media** (gioco 9 ms, scheda 21 ms). Prima della conca, della chiesa e degli ex voto erano 51. Foglio delle novità mandato a Brendon (interni, colonna gelata, Bocca).
- 15 nov 15:00 — Soglia: **canale che cade nella Gola** (ruscello di acqua fino all'orlo, cascata di 50 m nel buio). Foto `-fotochiesa` n. 9: il ruscello si vede, la cascata è dietro i massi dell'orlo. **Lavoro fermato su richiesta di Brendon** (promemoria del turno annullati): si riprende quando lo dice lui. Prossimo concordato: sistema di combattimento.
