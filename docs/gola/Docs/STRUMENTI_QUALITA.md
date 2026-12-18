# Strumenti e asset GRATUITI per alzare la qualità de La Gola

Ricerca del 20 nov 2026 (Claude Code). Vincoli: 0 €, UE 5.8, GTX 1660 Ti 6 GB, 16 GB RAM, 4 core, solo disco D:.
Legenda affidabilità: **[verificato]** = fonte ufficiale o più fonti concordi; **[da controllare]** = fonte secondaria o dato vecchio, controllare la pagina Fab prima di scaricare.
Tutto ciò che viene da Fab si prende così: pagina Fab → *Add to My Library* (o *Free*) → Epic Games Launcher → Unreal Engine → Libreria → Fab Library → *Add to project* (LaGola, 5.8) oppure *Create project* per i progetti di esempio (crearli su D:, mai su C:).

---

## CLASSIFICA: le 10 cose da fare per prime (qualità / sforzo)

| # | Cosa | Perché ora | Sforzo |
|---|------|-----------|--------|
| 1 | **Megascans di nuovo gratis su Fab** (dal 5 nov 2026, tutto entro il 12 nov) | Rocce, pareti di caverna, terreni, rovine, decal, props medievali scansionati: è *esattamente* il materiale iperrealistico che non andrà rifatto con la GPU nuova. Sostituisce le texture Poly Haven dove serve. | Basso: Launcher → Add to project, poi `gola_mat_flags_pacchetti.py` |
| 2 | **Game Animation Sample Project (GASP)** | 500+ animazioni mocap Epic (locomozione, salti, scivolate) con Motion Matching; si retargettano su MetaHuman e sul giocatore. Il salto di qualità più visibile nel movimento. | Medio: progetto a parte, Migrate delle animazioni + IK Retargeter |
| 3 | **Impostazioni prestazioni per la 1660 Ti** (sez. 6) | Senza fps tutto il resto è inutile: CSM al posto di VSM, Lumen Lite basso o spento, upscaler a 60-70% di risoluzione. | Basso: solo ini/cvar |
| 4 | **AMD FSR plugin (fallback FSR 3.1 su GPU non AMD)** | Upscaler molto più economico di TSR (che ci costava 5 ms); permette di renderizzare a ~67% e salire verso 90 fps. | Basso: copiare il plugin in `Engine\Plugins\Marketplace`, attivarlo |
| 5 | **Megaplants + Procedural Vegetation Editor** | Alberi e sottobosco europei (ontano, faggio, abete rosso, pino morto, felce, erica, ortica) scansionati e procedurali: perfetti per la campagna di Soglia e per il Bosco. | Medio: plugin sperimentali, Nanite Foliage → provare il costo |
| 6 | **Niagara Examples Pack (Epic, UE 5.7+)** | 50+ sistemi Niagara gratuiti (fuoco, impatti, passi, Niagara Data Channels): base per le magie degli 8 elementi al posto degli effetti fatti a codice. | Basso-medio |
| 7 | **MetaHuman Animator da webcam/audio (già nel motore)** | Labiale e mimica dei dialoghi dagli audio delle voci (audio-driven) senza nessun hardware: Brannock, Maud, i padroni che parlano. | Medio |
| 8 | **City Sample aggiornato (PCG + Shape Grammar, 5.8)** e **Cassini Sample** | Esempi ufficiali di Shape Grammar per edifici: si copia la logica e la si riveste coi pezzi Medieval Village Megascans per generare case di Soglia. | Alto (ma è la via giusta per un borgo procedurale) |
| 9 | **Paragon (personaggi e mostri Epic gratis)** | Creature e personaggi AAA già animati (Minions, Grux, Sevarog, Khaimera, Howitzer...): mostri e padroni provvisori molto migliori dei Quaternius. | Medio: alcuni pacchetti vanno sistemati per UE5 |
| 10 | **Houdini Engine Indie (gratis sotto 100.000 $/anno)** | Generatori procedurali (HDA) di case medievali, rocce, caverne dentro UE. Da fare solo dopo i punti 1-8: richiede Houdini Indie installato e RAM. | Alto |

Cosa NON fare (per ora): Electric Dreams (40+ GB, scheda potente, mondo 4×4 km: solo per studiare i grafi PCG), Cascadeur gratuito (non esporta FBX), Lumen pieno/VSM/MegaLights sulla 1660 Ti.

---

## 1. Città / borgo medievale realistico (anche procedurale)

### 1.1 PCG Framework di UE (nel motore, gratis) [verificato]
- **Cos'è**: grafi procedurali per spargere e costruire (punti, spline, superfici, Shape Grammar dalla 5.4/5.5, *Subdivide Spline/Segment* con grammatica tipo `[Muro]*,Porta,[Finestra Muro]*`). In 5.8 si può **ritoccare a mano l'output procedurale** senza perdere la logica.
- **Perché**: Soglia oggi è costruita dal C++ (BuildBorgo); con PCG si generano facciate, tetti, recinti, vicoli e vegetazione con regole, e si vedono nell'editor.
- **Integrazione**: plugin `PCG` e `PCGGeometryScriptInterop` (Edit → Plugins); un `APCGVolume` o un `UPCGComponent` creato da C++ su un attore della città; grafo che legge una spline (contorno della casa) → Subdivide con grammatica → Static Mesh Spawner con i moduli. Si può lanciare `Generate` da C++ (`UPCGComponent::Generate`). Peso: zero download.
- Tutorial utili: "UE 5.5 Advanced PCG Grammar – Tile-by-Tile Building Roof Generation" (forum Epic), "PCG + Geometry Script – Wall Generator" (forum Epic).

### 1.2 City Sample aggiornato (Epic, gratis) [verificato che esiste e che è gratis; versione 5.8 da controllare]
- Link: https://www.unrealengine.com/learning/city-sample-gets-a-major-update-with-pcg-and-unreal-mcp-workflows (Fab / Launcher)
- **Perché**: contiene asset di *definizione di Shape Grammar* per edifici e strade, rifatti in PCG per la 5.8: è il modello ufficiale di "città procedurale".
- **Peso**: enorme (storicamente ~100 GB installato) → crearlo su D:, aprirlo solo per copiare i grafi (Migrate dei soli asset PCG, non della città). Con 16 GB di RAM aprire la mappa grande è rischioso: aprire solo gli asset.

### 1.3 Cassini Sample (Epic, gratis) [verificato: gratis su Fab]
- Fab, categoria Tutorials & Examples. Vetrina di PCG con Shape Grammar (spline e primitive). È una stazione spaziale, ma i grafi sono piccoli e leggibili: il modo più veloce per imparare i nodi grammaticali.

### 1.4 Electric Dreams (Epic, gratis, UE 5.2+) [verificato]
- https://www.fab.com/listings/d79688f5-29be-4fb2-a650-2d4a813f5306 — licenza: solo prodotti Unreal, commerciale ok.
- Pesantissimo (mondo 4×4 km, DX12, scheda potente). Utile solo per studiare i grafi PCG di sottobosco/rocce e gli "assembly". **Bassa priorità.**

### 1.5 Kit modulari medievali gratuiti
- **Medieval Village Megascans Sample** — già nel progetto. Con Megascans gratis (sez. 2) si possono aggiungere i singoli asset della collezione "Medieval" (muri, travi, tetti, carri, botti) per variare le case.
- **Megascans "Medieval Banquet" / "Medieval Village" / "Dark Ruins"/ "Castle" collezioni**: ora singolarmente gratis su Fab (vedi 2.1). [da controllare asset per asset]
- **Omaggi a tempo di Fab** (Limited-Time Free, cambiano ogni 2 settimane): a dic 2025 un villaggio medievale da 400 asset, a feb 2026 un kit di mura medievali, a lug 2025 una "fantasy town" da 350 asset, a mag 2025 un dungeon modulare da 110 pezzi. Quelli già presi restano per sempre nella libreria: **controllare la Fab Library di Brendon** (forse ne ha già alcuni) e guardare la sezione https://www.fab.com/limited-time-free ogni due settimane. [da controllare]
- Nessun kit "Modular Medieval Town" gratuito e permanente trovato oggi.

### 1.6 Houdini Engine Indie [verificato]
- https://www.sidefx.com/unreal/ — gratis per chi fattura < 100.000 $/anno, fino a 3 licenze. **Attenzione**: NON funziona con Houdini *Apprentice*; serve installare Houdini (versione Indie, licenza Engine Indie gratuita) che "cucina" gli HDA sotto UE.
- **Perché**: generatori di edifici/rocce/caverne come asset digitali (HDA) dentro UE.
- **Peso**: installer Houdini ~3-4 GB (su D:), RAM in uso alta mentre cucina. Plugin "Houdini Engine for Unreal" incluso nell'installer (copiarlo in `D:\LaGola\Plugins`).
- **Consiglio**: dopo PCG. PCG + Geometry Script (già attivo nel progetto: `gola_gs_kit.py`) coprono gran parte del bisogno senza un altro programma.

### 1.7 Blender (gratis) [verificato per Buildify; compatibilità attuale da controllare]
- **Buildify 1.0** (Pavel Oliva, Gumroad, gratis con donazione facoltativa): generatore di edifici a Geometry Nodes da kit di moduli. Nato per Blender 3.2: verificare su Blender 4.x. Uso: si danno i propri moduli (es. pezzi Medieval Village esportati) e lui li distribuisce su un'impronta.
- **Building Tools** (GitHub `ranjian0/building_tools`, GPL, gratis): crea pianta, piani, finestre, porte, tetti con operatori; buono per volumi base da rivestire.
- Generatori medievali specifici gratuiti: nessuno trovato (quelli medievali sono a pagamento).
- Integrazione: Blender `-b --python` come già per Mixamo/NPC → FBX in `Content_Raw` → import Interchange.

---

## 2. Ambienti realistici: Megascans, vegetazione, rocce, caverne

### 2.1 Quixel Megascans — **di nuovo gratis** [verificato da più fonti, nov 2026]
- Annuncio Quixel del 5 nov 2026: l'intera libreria Megascans gratis su Fab (tutti gli asset entro il 12 nov 2026); termini aggiornati (ammesso anche l'addestramento di AI). Fonti: CG Channel, 80.lv, Digital Production, Creative Bloq (nov 2026).
- **Perché**: il punto 1 della classifica. Per La Gola servono soprattutto: rocce e pareti di scogliera/caverna (piani 11-70 e la Gola di Soglia), terreni fangosi, ossa, rovine, muri di pietra e legno medievali, decal (sangue, sporco, crepe), superfici per i biomi (lava raffreddata, ghiaccio, sabbia, muschio).
- **Peso**: ogni asset 50-500 MB a seconda della qualità; scegliere **qualità "Medium"/2K** dal Launcher per non saturare D: e la VRAM (6 GB). Tenere D: sopra 30 GB liberi.
- **Integrazione**: Fab → Add to My Library → Launcher → Fab Library → Add to project → finiscono in `/Game/Fab/Megascans/...`. Poi: flag ISM con `gola_mat_flags_pacchetti.py`; sostituzione in `GolaAssetReali.cpp` (`GolaEnvMesh`) e `GolaRocceAiCubi.cpp`. Nanite: i 3D Megascans sono Nanite-ready; sulla 1660 Ti Nanite funziona (DX12, SM6) — tenerlo sulle rocce grandi, spento sui piccoli se costa.
- In alternativa, dentro l'editor: finestra **Fab** (plugin Fab, Window → Fab) per cercare e importare direttamente.

### 2.2 Megaplants + Procedural Vegetation Editor (PVE) [verificato, sperimentale]
- Megaplants gratuiti su Fab (UE 5.7+): Ontano nero, Acero, Nocciolo, Pioppo tremolo, Faggio, poi Abete rosso, Pino morto, Cipresso, Felce aquilina, Erica, Ortica, Mirtillo, Quercia...
- Richiede: plugin **Procedural Vegetation Editor** (sperimentale) e **Nanite Foliage** (sperimentale) nelle impostazioni del progetto; vento "Dynamic Wind" con mesh scheletriche.
- **Per la 1660 Ti**: provare il costo con `-camminata -novideo`. Se pesa, PVE permette di **esportare come Static Mesh** con meno dettaglio (attenzione: in 5.7 le mesh PVE convertite si rompevano a Nanite spento — verificare in 5.8).
- Pino morto, erica, felce, ortica = sottobosco cupo perfetto per la campagna di Soglia.

### 2.3 Poly Haven (già usato) e ambientCG (gratis CC0) [verificato]
- https://ambientcg.com — texture PBR CC0 (anche 8K), complementare a Poly Haven; scaricabili via script (API pubblica). Utile per i materiali che Megascans non ha o per avere licenza CC0.

### 2.4 Samples gratuiti di ambiente (Fab, Epic)
- **Valley of the Ancient** (gratis, Fab): rocce Nanite giganti di canyon — ottime pareti per la Gola e per i piani rocciosi. Pesante (~100 GB in origine): Migrate delle sole rocce.
- **Derelict interior Megascans** (mag 2025, 260 asset scansionati di interni in rovina) e **modular temple** (gen 2026, 80 asset): omaggi passati; controllare se sono nella libreria. [da controllare]

---

## 3. Mostri e creature realistiche gratuite e animate

### 3.1 Paragon (Epic) [verificato che è gratis; compatibilità UE5 da controllare pacchetto per pacchetto]
- Fab → filtro Price: Free, cercare "Paragon". 39 personaggi AAA + 1500 pezzi di ambiente, con animazioni, FX e suoni.
- **Utili per La Gola** (mostri/padroni): *Minions* (fanteria, con animazioni e FX), *Grux* (bestia), *Sevarog* (mietitore), *Khaimera* (demone), *Rampage* (gigante di pietra), *Riktor*, *Aurora*/*Kallari* (umani). Alcuni (Greystone, Sparrow) non si trovano più su Fab; segnalati problemi di export di alcuni modelli.
- **Peso**: 1-4 GB ciascuno. Prenderne 3-4 al massimo.
- **Integrazione**: Add to project (scegliere 5.8; se il Launcher non offre 5.8, creare un progetto vuoto della versione più alta disponibile e fare Migrate) → `/Game/ParagonX`. Retarget sullo scheletro UE5 con IK Retargeter se serve; agganciarli in `AGolaFoe::CreatureRoot` come ora i Quaternius.

### 3.2 Infinity Blade (Epic, gratis) [verificato]
- *Infinity Blade: Adversaries* (mostri/guerrieri), *Warriors*, *Weapons*, *Effects*, *Grass Lands*, *Ice Lands*, *Fire Lands*. Modelli UE4 di buona qualità, molto adatti al fantasy cupo (golem, troll, cavalieri). Stessa procedura di Paragon.

### 3.3 MetaHuman (già nel motore)
- Per i nemici umanoidi (briganti, cultisti, Nemesi) e i padroni con volto: MetaHuman 5.6+ è nell'editor (non più cloud), licenza EULA UE (gratis sotto 1 M$/anno). 5.8 aggiunge strumenti per **folle** in tempo reale [da controllare i dettagli]: utile per gli NPC di Soglia.
- Corpo mostruoso: si può scolpire il MetaHuman (o il suo export FBX in Blender, round-trip FBX dalla 5.7) per non-morti, mutati, ecc.

### 3.4 Mixamo (già usato) — personaggi e mostri Mixamo gratuiti (es. Mutant, zombie, Vampire, Warrok) con animazioni compatibili col retarget già pronto.

---

## 4. Animazioni realistiche

### 4.1 Game Animation Sample Project (GASP) [verificato]
- https://dev.epicgames.com/documentation/unreal-engine/game-animation-sample-project-in-unreal-engine — Fab, gratis; aggiornato per 5.7 (Mover sperimentale, scivolata, Foot Placement Control Rig). Per 5.8: verificare sul Launcher la versione offerta.
- **Contenuto**: 500+ animazioni mocap (camminata, corsa, partenze/arresti, salti, volteggi, scivolate), Motion Matching, Pose Search, Chooser; usabili anche senza i Blueprint e retargettabili su altri personaggi.
- **Peso**: diversi GB (≈5-10 GB scaricato) [da controllare].
- **Integrazione**: Launcher → Create project su D: → aprirlo → Migrate di `Characters/UEFN_Mannequin/Animations` (o solo le cartelle che servono) in LaGola → IK Retargeter (UE5 Manny → scheletro del giocatore/MetaHuman; per MetaHuman c'è già il retargeter RTG standard). Per il Motion Matching: Pose Search Database + nodo *Motion Matching* nell'Anim Blueprint, oppure usare solo le clip nel sistema attuale (prima scelta, meno lavoro e niente Blueprint complessi).
- Ricordare la trappola del progetto: prima di `PlayAnimation` → `WaitOnExistingCompression(true)` + `IsCompressedDataValid()`.

### 4.2 Motion Matching (nel motore, plugin PoseSearch) [verificato]
- Produzione dalla 5.4. Costo CPU: con 4 core tenerlo solo sul giocatore e su pochi NPC vicini; mostri con animazioni classiche.

### 4.3 Lyra Starter Game (Epic, gratis) [verificato]
- Animazioni di pistola/fucile e sistema di animazione a layer: utile soprattutto per la **balestra/armi a distanza** e come esempio di Anim Layer. Poco utile per la spada.

### 4.4 Animazioni di combattimento con spada gratuite
- **Mixamo** resta la fonte migliore e gratuita: pacchetti "Sword and Shield", "Great Sword", "Longbow", "Magic", "Pro Melee" (già presi 6 pacchetti, vedi memoria).
- **Paragon**: i personaggi da mischia (Kwang, Greystone, Aurora, Grux) hanno set di attacchi completi, retargettabili su UE5 Manny → giocatore.
- **GameDevHero Great Sword V1**: 108 animazioni gratis in cambio di iscrizione al Discord (offerta a tempo). [da controllare]
- **Melee Combat Animations UE** (itch.io, uisco, "paga quanto vuoi", 0 € ammesso): poche animazioni.
- Fab "Limited-Time Free": a volte compaiono pacchetti di spada; controllare ogni 2 settimane.

### 4.5 Retarget (nel motore) [verificato]
- IK Rig + IK Retargeter, dalla 5.4 *auto-retarget* e retarget "batch" (Retarget Animations). Da script: `unreal.IKRetargetBatchOperation` (attenzione al problema già visto "USkeleton di destinazione non trovato": passare lo SkeletalMesh di destinazione, non lo scheletro).

### 4.6 MetaHuman Animator (nel motore, gratis) [verificato]
- Da 5.6: animazione facciale da **qualunque webcam mono** (qualità media) e **dall'audio** (interpreta l'emozione, aggiunge movimento della testa). Ideale per i dialoghi: dato un WAV (anche delle voci già generate), produce l'animazione del volto. Plugin `MetaHumanAnimator` / Live Link Hub.

### 4.7 Mocap da video gratuito
- **Rokoko Video** (gratis con account, limiti mensili) e **Move.ai "Move One"** (prova gratuita): richiedono account → li crea Brendon. [da controllare limiti attuali]
- Alternative open source locali (girano sulla CPU/GPU senza account): **FreeMoCap** (https://freemocap.org, AGPL), modelli 2D→3D come WHAM/4DHumans via script — pesanti, da tenere come ultima risorsa.

### 4.8 Cascadeur
- Versione gratuita: solo uso non commerciale ed **esporta solo nel formato .casc (niente FBX)** → inutile per noi. La versione Indie costa: esclusa.

---

## 5. VFX / magie Niagara gratuite

| Nome | Dove | Note |
|------|------|------|
| **Niagara Examples Pack** (Epic, 50+ sistemi, UE 5.7+) [verificato] | Fab, gratis | Fuoco, impatti, passi con Niagara Data Channels e Anim Notify. Base per le magie degli 8 elementi e per i colpi (`GolaVfx.cpp`). |
| **Content Examples** (Epic) [verificato] | Fab/Launcher, gratis | Mappe `Niagara_*` con decine di esempi (fluidi Niagara Fluids, scintille, nebbia, ribbon per lame). Migrare solo i sistemi utili. |
| **Infinity Blade: Effects** (Epic) [verificato] | Fab, gratis | Effetti fantasy (Cascade, ma convertibili in Niagara col convertitore integrato `Niagara Cascade Converter`). |
| **Paragon** (FX dei personaggi) | Fab, gratis | Magie, scie, esplosioni di qualità AAA incluse nei pacchetti dei personaggi. |
| **PotaVFX – Smoke Semi-realistic Free** | Fab, gratis [da controllare] | Fumo realistico per braci, incendi, la Gola. |
| **CGHOW – Sparks/Embers** (+ tutorial YouTube CGHOW gratuiti) | Fab [prezzo da controllare] | Scintille e braci. |
| **TorchFire Niagara** | già nel progetto | — |
| **Niagara Fluids** (plugin nel motore) | gratis | Fuoco/fumo simulati: **troppo pesanti** per la 1660 Ti in gioco; utili solo per cuocere *flipbook* (Baker di Niagara) da usare come sprite. |

Consiglio: usare il **Niagara Baker** per trasformare le simulazioni pesanti in flipbook leggeri: qualità "realistica" a costo quasi zero in gioco.

---

## 6. Prestazioni: verso 90 fps sulla GTX 1660 Ti

Fatti: la 1660 Ti (Turing senza RT core né Tensor core) **non ha DLSS né ray tracing hardware**; supporta DX12/SM6, quindi Nanite e Lumen *software* funzionano ma costano. Misure nostre: TSR ≈ 5 ms, Lumen Lite → ~51 fps a 1600×900 a Soglia.

### 6.1 Upscaler
- **AMD FSR plugin per UE** [verificato]: https://gpuopen.com/learn/ue-fsr4/ — v4.1.2, UE 5.3.2 → **5.8**, solo DX12 e Windows 10/11, download ~2,5 GB (zip). FSR 4 (ML) solo su Radeon; **sulle altre GPU usa il fallback analitico FSR 3.1.6/2.3.4**, dichiarato per "RX 500 e superiori o equivalenti di altri produttori" → la 1660 Ti dovrebbe rientrare (da provare). La Frame Generation analitica chiede SM 6.2 (la 1660 Ti ce l'ha) ma con base < 60 fps dà latenza e artefatti: usarla solo se si arriva già a ~50-60.
  - Installazione: estrarre lo zip in una cartella nuova su D:, prendere la sottocartella della 5.8, copiare `FSR` in `D:\Epic Games\UE_5.8\Engine\Plugins\Marketplace\` → Edit → Plugins → "FSR" → riavvio. CVar: `r.FidelityFX.FSR.Enabled 1`, `r.ScreenPercentage 67` (Qualità) o `59` (Bilanciato), `r.FidelityFX.FSR.QualityMode`.
- **NVIDIA Image Scaling (NIS) plugin** (gratis, NVIDIA): upscaler spaziale leggerissimo, funziona su GTX. Qualità inferiore a FSR 3.1 ma costo ~0,3 ms. [da controllare la versione per 5.8]
- Alternativa senza plugin: TAAU (`r.AntiAliasingMethod 2`, `r.TemporalAA.Upsampling 1`, `r.ScreenPercentage 67`): costa meno di TSR.

### 6.2 Illuminazione e ombre
- **Virtual Shadow Maps: OFF** → CSM (già fatto: 2 cascate 1024). Report dal forum: VSM può dimezzare gli fps su schede medie.
- **Lumen**: in 5.8 c'è **Lumen Lite** (pensato per Switch 2 a 60 fps). Per 90 fps: Lumen Lite a qualità bassa *solo* in Soglia, oppure GI precalcolata/ambiente + luci finte nei piani del dungeon. Riflessi Lumen spenti (già fatto), SSR basso.
- **MegaLights** (production-ready in 5.8): pensato per console attuali; sulla 1660 Ti probabilmente troppo costoso → non usarlo; restare col gestore ombre attuale (3 luci con ombra).
- Nebbia volumetrica: `r.VolumetricFog.GridPixelSize 16`, `GridSizeZ 64`.

### 6.3 Geometria
- **Nanite**: funziona sulla 1660 Ti. Conviene per le rocce/rovine Megascans molto dense (evita LOD a mano) ma con CSM le ombre Nanite costano: misurare. Sui props piccoli usare LOD classici (`gola_lod.py`) e cull distance (già fatto).
- **HLOD / World Partition** per la città se diventa grande; **instancing (HISM)** già usato per la vegetazione.

### 6.4 Scalability consigliata per 90 fps (punto di partenza, poi misurare con `-camminata -novideo`)
```
sg.ViewDistanceQuality=2  sg.ShadowQuality=1  sg.GlobalIlluminationQuality=1
sg.ReflectionQuality=1    sg.PostProcessQuality=1  sg.TextureQuality=2
sg.EffectsQuality=2       sg.FoliageQuality=1   sg.ShadingQuality=2
r.ScreenPercentage=67 (+FSR)  r.Shadow.Virtual.Enable=0  r.MotionBlurQuality=0
r.DepthOfFieldQuality=0   t.MaxFPS=90  r.Streaming.PoolSize=2500 (6 GB VRAM)
```
Strumenti di misura: `stat unit`, `stat gpu`, `ProfileGPU` (già automatico negli scatti), Unreal Insights (`-trace=cpu,gpu,frame`).

---

## 7. Note operative per Claude (come farlo davvero)
1. Il Launcher Epic **non** è controllabile in automatico: gli *Add to project* li fa Brendon (o io via pannello browser + launcher quando è libero). Preparare la lista in `Docs\DA_FARE_BRENDON_LAUNCHER.md`.
2. Un processo Unreal alla volta (import Megascans/GASP = editor aperto: niente foto/collaudo in parallelo).
3. Dopo ogni import da pacchetti: `gola_mat_flags_pacchetti.py` (flag ISM, altrimenti grigio di riserva).
4. Progetti di esempio (GASP, City Sample, Valley) **su D:**, aprirli solo per Migrate, poi spostarli in `_to_delete/` o lasciarli fuori dal progetto.
5. Tenere D: sopra 30 GB liberi: City Sample e Valley of the Ancient sono i più voraci.

## Fonti principali
- Megascans gratis (nov 2026): https://cgchannel.com/2026/11/epic-has-made-megascans-free-again-for-good-this-time , https://80.lv/articles/entire-quixel-megascans-library-now-available-for-free/ , https://digitalproduction.com/2026/11/13/quixel-megascans-free-again
- Megaplants/PVE: https://80.lv/articles/create-lush-nanite-foliage-ready-forests-with-this-free-quixel-asset-pack
- GASP: https://www.unrealengine.com/blog/game-animation-sample , https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7
- City Sample PCG: https://www.unrealengine.com/learning/city-sample-gets-a-major-update-with-pcg-and-unreal-mcp-workflows
- Electric Dreams: https://dev.epicgames.com/documentation/en-us/unreal-engine/electric-dreams-environment-in-unreal-engine
- Contenuti gratuiti Epic (Paragon, Infinity Blade, samples): https://dev.epicgames.com/documentation/en-us/unreal-engine/free-epic-games-content-for-unreal-engine
- Niagara 50+ sistemi: https://www.unrealengine.com/en-US/news/discover-over-50-free-niagara-systems-ready-to-use-in-unreal-engine-5-7
- MetaHuman 5.6 (webcam/audio): https://metahuman.com/news/metahuman-leaves-early-access-with-a-feature-packed-new-release
- UE 5.8 (MegaLights, PCG, PVE, Lumen Lite): https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- FSR per UE: https://gpuopen.com/learn/ue-fsr4/
- Houdini Engine Indie: https://www.sidefx.com/unreal/ , https://www.sidefx.com/faq/question/houdini-engine-plugin-free-for-unity-and-ue4/
- Cascadeur piani: https://cascadeur.com/plans
- Buildify: https://www.cgchannel.com/2022/07/download-free-blender-3d-building-generator-buildify/
- Tutorial PCG Grammar: https://forums.unrealengine.com/t/community-tutorial-unreal-engine-5-5-advanced-pcg-grammar-tutorial-tile-by-tile-building-roof-generation/2230234
