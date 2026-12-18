# La Gola — Ottimizzazione delle prestazioni (UE 5.8, GTX 1660 Ti 6 GB, 16 GB RAM)

Guida pratica per far girare La Gola a 60 fps sul portatile di Brendon. Ogni tecnica dice **cosa fare, quando serve, numeri tipici e nomi esatti** (API, CVar). Dove non sono sicuro del comportamento in 5.8 lo scrivo ("da verificare").

Situazione attuale (12 nov 2026): gira da `UnrealEditor.exe -game` senza cook, DX11, niente Lumen/Nanite/VSM, TAA, `r.ScreenPercentage=85` (vedi `Config\DefaultEngine.ini`). Tutto è spawnato da C++: centinaia di `AStaticMeshActor` Movable, HISM per le case e per i piani (157×157 caselle da 260 cm), 1600 cittadini simulati con 40-70 corpi `ASkeletalMeshActor` in pool, fino a ~200 `APointLight` per piano (`AGolaGameMode::LuciTick`), sole Movable con CSM, SkyLight ricatturato, nebbia esponenziale, HUD su Canvas con minimappa dipinta. Misure: con Lumen città 31 fps contro 54, dungeon 16-22 contro 53 (1280×720, qualità media).

**Perché GTA V va e noi no.** GTA V è un gioco *cotto* (shader e PSO pronti), con LOD aggressivi, impostori per la città lontana, poche luci con ombra, draw call fuse e un renderer pensato per l'hardware del 2013. Noi giriamo dentro l'editor, con migliaia di attori separati, luci dinamiche e niente LOD. Nessuno dei due problemi è la "grafica semplice": il collo di bottiglia vero è quasi sicuramente la **CPU** (thread di gioco e di rendering), non la GPU.

---

## 1. Prima misurare

| Comando | Cosa dice | Quando |
|---|---|---|
| `stat unit` | Frame, Game, Draw (render thread), RHIT, GPU in ms | sempre, per prima cosa |
| `stat unitgraph` | grafico nel tempo: picchi (hitch) e andamento | stutter, GC, caricamenti |
| `stat gpu` | ms GPU per passata (BasePass, Shadows, Lights, PostProcess, Translucency) | se GPU ≈ Frame |
| `stat scenerendering` | draw call (Mesh draw calls), luci, tempi InitViews | se Draw ≈ Frame |
| `stat initviews` | primitivi visti, frustum/occlusion culled, tempo di culling | troppi oggetti |
| `stat rhi` | DrawPrimitive calls, triangoli, memoria render target | draw call |
| `stat game` / `stat anim` | tick degli attori, animazioni | se Game ≈ Frame |
| `dumpticks` | elenca tutte le funzioni Tick registrate | trovare tick inutili |
| `ProfileGPU` (Ctrl+Shift+,) | albero dettagliato del frame GPU | dettaglio di stat gpu |
| `r.ScreenPercentage 50` | se i fps non salgono, NON sei GPU-bound | test veloce |

**Come capire chi comanda** ([Epic, Performance and Profiling](https://dev.epicgames.com/documentation/en-us/unreal-engine/introduction-to-performance-profiling-and-configuration-in-unreal-engine)): `Frame` è circa il massimo tra Game, Draw e GPU. Se `Game` ≈ Frame → thread di gioco (tick, IA, HUD, trace). Se `Draw` ≈ Frame → thread di rendering (troppi primitivi/draw call/luci). Se `GPU` ≈ Frame → pixel (risoluzione, ombre, post process). A 60 fps il budget è 16,6 ms per ciascuno; obiettivo pratico: Game ≤ 8 ms, Draw ≤ 10 ms, GPU ≤ 14 ms.

**Unreal Insights** ([doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine)): avvia il gioco con `-trace=default,gpu,frame,bookmark -statnamedevents` (oppure `trace.start default,gpu` da console), apri `Engine\Binaries\Win64\UnrealInsights.exe`, trascina il file `.utrace` da `Saved\Profiling` (o dalla cartella di Insights). `-statnamedevents` dà i nomi degli scope `SCOPE_CYCLE_COUNTER`. Per marcare i nostri pezzi: `TRACE_CPUPROFILER_EVENT_SCOPE(Gola_LuciTick);` in testa alle funzioni sospette (LuciTick, DrawHUD, DrawMinimappaRotonda, tick della città). `TRACE_BOOKMARK(TEXT("Discesa piano %d"), N)` per i momenti chiave.

**Log dal C++** (per il collaudo automatico: scrivere in `Saved\partita.txt` ogni 5 s):
```cpp
#include "RenderCore.h"      // GRenderThreadTime, GGameThreadTime
#include "RHI.h"             // RHIGetGPUFrameCycles
const float GameMs = FPlatformTime::ToMilliseconds(GGameThreadTime);
const float DrawMs = FPlatformTime::ToMilliseconds(GRenderThreadTime);
const float GpuMs  = FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0));  // indice GPU 0
const float RhiMs  = FPlatformTime::ToMilliseconds(GRHIThreadTime);          // se presente in 5.8
```
Sono gli stessi numeri di `stat unit` (`FStatUnitData`). Aggiungere alla nota anche `GNumDrawCallsRHI[0]` e `GNumPrimitivesDrawnRHI[0]` (contatori RHI; nomi da verificare in 5.8, in 5.x sono array per GPU). Così ogni partita automatica dice se un piano è CPU- o GPU-bound senza guardare lo schermo.

---

## 2. Build cotta contro editor `-game`

**Cosa cambia.** `UnrealEditor.exe -game` carica tutti i moduli dell'editor, legge asset non cotti (conversione/DDC al volo), compila shader quando servono (stutter di secondi la prima volta), tiene attivi controlli e tracking da editor, e gli asset hanno formati non ottimizzati. Una build cotta *Development* di solito guadagna 10-30% sul thread di gioco e molto di più nei picchi; *Shipping* toglie `stat`, log e check (altro 5-15% CPU). La GPU cambia poco: se un piano è GPU-bound resta GPU-bound. Numeri indicativi, da misurare con la §1.

**Come cuocere** (`RunUAT BuildCookRun`):
```
"D:\Epic Games\UE_5.8\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="D:\LaGola\LaGola.uproject" -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive -archivedirectory="D:\LaGola_Build" -NoUBA
```
**Problema nostro: carichiamo tutto per stringa** (`LoadObject<>(nullptr, TEXT("/Game/LaGola/..."))`, `TexUI`, PNG in `Content_Raw`). Il cooker cuoce solo ciò che è referenziato da mappe o elencato, quindi in build cotta quei `LoadObject` restituirebbero null. Soluzioni ([Cooking content](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-in-unreal-engine)):
- `Config\DefaultGame.ini`, sezione `[/Script/UnrealEd.ProjectPackagingSettings]`: `+DirectoriesToAlwaysCook=(Path="/Game/LaGola")` (e le cartelle Fab usate davvero). È il metodo più semplice per noi.
- `+DirectoriesToNeverCook=(Path="/Game/NomePackFabNonUsato")` per escludere i pacchetti grossi del marketplace che non usiamo (vedi `Docs\ASSET_NEL_PROGETTO.txt`). Ogni GB in meno = cook più rapido e meno RAM.
- Alternativa pulita: `UPrimaryAssetLabel` con "Label Assets in My Directory" + Asset Manager (`PrimaryAssetTypesToScan`), oppure sostituire le stringhe con `TSoftObjectPtr` in un `UDataAsset`.
- File non-asset (`Content_Raw\UI\*.png`, `Content_Raw\Dati\*.txt`): `+DirectoriesToAlwaysStageAsNonUFS=(Path="../Content_Raw")` non funziona fuori da Content; spostarli sotto `Content\Raw\` e usare `+DirectoriesToAlwaysStageAsUFS=(Path="Raw")`, leggendoli con `FPaths::ProjectContentDir()`.

**Shader e PSO (stutter).** ([PSO Precaching](https://dev.epicgames.com/documentation/unreal-engine/pso-precaching-for-unreal-engine?lang=en-US), [blog Epic sullo stutter](https://www.unrealengine.com/en-US/tech-blog/game-engines-and-shader-stuttering-unreal-engines-solution-to-the-problem), [guida Tom Looman](https://tomlooman.com/unreal-engine-psocaching/))
- Il precaching (`r.PSOPrecaching=1`, default da 5.3) funziona con **DX12/Vulkan**; in DX11 i PSO non esistono come oggetto e lo stutter viene dalla compilazione del driver. In build cotta provare **DX12 SM6** (`DefaultGraphicsRHI=DefaultGraphicsRHI_DX12`): la 1660 Ti (Turing) lo supporta. Confrontare fps DX11 contro DX12 col log della §1: su CPU deboli DX12 spesso aiuta il thread RHI.
- Precaching compila in anticipo i PSO dei componenti *al caricamento*: per noi che spawniamo tutto a runtime vale la stessa cosa (precache alla creazione del componente). `r.PSOPrecache.ProxyCreationWhenPSOReady=1` evita lo stutter non disegnando l'oggetto finché il PSO non è pronto (si vede "apparire" un frame dopo: accettabile).
- Bundled PSO cache: opzionale, solo per i PSO globali dei primi frame. `r.ShaderPipelineCache.Enabled=1`, registrare con `-logPSO`, convertire con `ShaderPipelineCacheTools`. Farla solo se dopo il precaching restano scatti.
- Schermata di caricamento: alla discesa di piano, prima di togliere il nero, aspettare che `FShaderPipelineCache::NumPrecompilesRemaining()` sia 0 (o 1-2 s fissi).

---

## 3. Draw call e instancing

**Regola:** ogni componente visibile = almeno 1 draw call **per sezione di materiale**, più una per ogni passata d'ombra che lo vede. Budget pratico su questo portatile in DX11: **1500-2500 draw call** visibili (`stat rhi`). Centinaia di `AStaticMeshActor` con 2-3 materiali e ombre di 3 cascade arrivano facilmente a 5000+.

- **Fondere in ISM/HISM:** ogni oggetto ripetuto (botti, casse, torce, staccionate, pietre, alberi, lapidi) → un `UInstancedStaticMeshComponent` per (mesh, materiale) per zona. Un ISM con 500 istanze costa ~1 draw call per sezione. In UE5 anche l'ISM semplice ha culling per istanza su GPU; HISM aggiunge cluster e LOD per gruppo: usare **HISM per >200 istanze sparse su area grande** (case, alberi), ISM per gruppi piccoli. API: `AddInstance(FTransform, bWorldSpace)`, `AddInstances`, `RemoveInstance`, `UpdateInstanceTransform`, `SetCullDistances(Start, End)`, `bDisableCollision` se non serve.
- **Dati per istanza:** `NumCustomDataFloats = 3`; `SetCustomDataValue(Index, 0, R)` ecc.; nel materiale il nodo `PerInstanceCustomData` (o `PerInstanceRandom`). Serve per tingere istanze diverse (tinte dei mostri, varianti di legno) senza materiali dinamici separati.
- **Interazione con istanze** (casse da aprire, porte): l'istanza resta nell'ISM finché il giocatore non è vicino (< 5 m); poi la si nasconde (scala 0 o `RemoveInstance`) e si spawna l'attore vero dal pool. È il trucco "ISM lontano, attore vicino".
- **Static contro Movable:** per oggetti che non si muovono mai impostare `SetMobility(EComponentMobility::Static)` **prima** della registrazione (`SpawnActorDeferred` → mobility → `FinishSpawning`). Con luci tutte dinamiche il guadagno non è nella luce ma nella cache dei comandi di disegno e delle ombre (`r.Shadow.CacheWholeSceneShadows` riusa le shadow map delle luci se nulla di Movable si muove nel loro raggio) e nell'evitare aggiornamenti di transform. Movable solo per ciò che si muove davvero.
- **Costo degli attori:** ogni `AActor` pesa su spawn (~0,05-0,5 ms), GC, iteratori, registrazione dei componenti, e ha almeno un `USceneComponent`. 1000 attori statici costano molto più di 10 ISM. Per i prop decorativi niente attori: componenti ISM appesi a un unico attore "Arredo" per zona/blocco.
- **Merge Actors** (Tools → Merge Actors, [doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/merging-actors-in-unreal-engine)): fonde mesh in una sola (con atlas dei materiali). Da noi si usa offline solo per i "pezzi" composti (una casa fatta di 12 mesh → 1 mesh + 1 materiale). A runtime l'equivalente è l'ISM.
- **HLOD per la città lontana:** World Partition HLOD richiede contenuto piazzato nel livello (noi non ne abbiamo). Alternativa manuale: per ogni quartiere di Soglia generare offline (Blender o Merge Actors con "Merge Materials") una **mesh a bassa definizione** del quartiere intero, mostrarla oltre ~120 m e nascondere gli ISM dettagliati del quartiere (vedi §9). Costo: 1 draw call per quartiere.

---

## 4. Visibilità per distanza ("vicino dettagliato, lontano semplice")

**LOD delle static mesh** ([doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-levels-of-detail-in-blueprints-and-python-in-unreal-engine)): la maggior parte dei nostri asset (Quaternius, Poly Haven, Fab) ha un solo LOD. Generarli automaticamente con Python nel commandlet esistente:
```python
opts = unreal.EditorScriptingMeshReductionOptions()
opts.reduction_settings = [unreal.EditorScriptingMeshReductionSettings(1.0, 1.0),
                           unreal.EditorScriptingMeshReductionSettings(0.5, 0.4),
                           unreal.EditorScriptingMeshReductionSettings(0.25, 0.2),
                           unreal.EditorScriptingMeshReductionSettings(0.1, 0.08)]
unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(mesh, opts)
```
(percentuale triangoli, screen size). Oppure `LODGroup` = `SmallProp` / `LargeProp` / `Foliage` in `BaseDeviceProfiles`. Screen size tipici: LOD1 0,4-0,5; LOD2 0,2; LOD3 0,08. CVar globali: `r.StaticMeshLODDistanceScale` (1,0 default; 1,3-1,5 sul portatile = LOD più aggressivi), `r.ForceLOD` per prova. `r.SkeletalMeshLODBias 1` per i personaggi.

**Distanze di cull** (la cosa più efficace per noi):
- Per componente: `UPrimitiveComponent::SetCullDistance(float)` (imposta `LDMaxDrawDistance`); `MinDrawDistance` per impostori. Per ISM: `SetCullDistances(Start, End)` (dissolvenza tra Start e End se il materiale lo supporta).
- Valori proposti: oggetti piccoli (sassi, ciotole, candele) **2000-3000 cm**; prop medi (casse, botti, sedie) **5000 cm**; alberi/carri **12000 cm**; edifici **mai** (sostituiti da HLOD oltre 120 m).
- `ACullDistanceVolume` funziona sugli oggetti piazzati; da noi meglio chiamare `SetCullDistance` nel codice di spawn in base alla dimensione dei bounds (`Bounds.SphereRadius`: <50 cm → 2500, <200 → 5000, altrimenti 12000).
- Globale: `r.ViewDistanceScale` (0,6-0,8 sul portatile) scala tutte le distanze di cull; è esattamente quello che fa `sg.ViewDistanceQuality`.

**Occlusion culling:** di default UE usa query hardware con **un frame di ritardo** (gli oggetti appena scoperti compaiono un frame dopo) e costo CPU sul render thread per ogni primitivo. Con migliaia di primitivi le query pesano: fondere in ISM riduce sia draw call sia query. `r.HZBOcclusion=1` sposta il test su GPU (meno CPU, più robusto con tanti oggetti). `r.AllowOcclusionQueries=1` tenerlo. Precomputed visibility: impossibile (richiede livello piazzato e lighting build).

**Nascondere il pop:**
- Nebbia: `ExponentialHeightFog` con `FogDensity` e `StartDistance` tali che a ~80% della distanza di cull l'oggetto sia già quasi nella nebbia. Nel dungeon è perfetto e coerente col tono cupo.
- **Dithered LOD Transition**: flag del materiale (`bDitheredLODTransition`), funziona con TAA/TSR; dissolve tra LOD invece di scattare. Attivarlo sui materiali padre (`M_GolaTriplanar2`, `M_Gola`, kit). Costa un po' (mascherato invece di opaco nel cambio).
- Isteresi: mai una sola soglia. Accendi a D, spegni a D×1,2.
- `r.DetailMode` (0/1/2) e la proprietà `DetailMode` del componente: marcare come `DM_High` i dettagli puramente decorativi (ragnatele, candele spente, cocci) così a qualità bassa non vengono creati.
- Erba/foliage: `grass.DensityScale` e `foliage.DensityScale` (0,3-0,5 sul portatile); se spawniamo erba con ISM, applicare noi una densità proporzionale a `sg.FoliageQuality`.

---

## 5. Personaggi e folle (Soglia: 1600 cittadini, 40-70 corpi)

**Il bug del pop dei PNG** nasce dal riassegnare i corpi del pool con frustum/occlusione ogni 0,25 s: girando la camera, i corpi "volano" da un cittadino all'altro, e l'occlusione ha un frame di ritardo. Correzione:
1. **Anello solo-distanza**: tutti i cittadini entro **25-30 m** hanno un corpo, sempre, a prescindere dalla camera.
2. **Priorità** oltre l'anello: punteggio = distanza pesata (dietro la camera ×2,5), non "visibile sì/no".
3. **Isteresi**: un cittadino perde il corpo solo se il suo punteggio supera quello del candidato di almeno il 30% e se ha il corpo da almeno 2 s.
4. **Dissolvenza**: nuovo corpo che compare oltre 15 m → materiale con parametro `Fade` (opacity mask dithered, `DitherTemporalAA`) da 0 a 1 in 0,4 s; mai far comparire un corpo entro 10 m nel campo visivo (riassegnare solo se fuori schermo).
5. Oltre ~60 m: niente corpo scheletrico ma **impostore** (vedi sotto) o nulla, nascosto dalla nebbia.

**Significance Manager** ([doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/significance-manager-in-unreal-engine)): plugin `SignificanceManager`, classe `USignificanceManager::Get(World)`. `RegisterObject(Obj, Tag, SignificanceFunction, PostSignificanceType::Sequential, PostFunction)`; ogni frame il manager chiama la funzione (distanza/visibilità → float) e la Post (dove cambi tick interval, LOD, ombre). Va chiamato `Update(TArrayView<const FTransform>(ViewTransforms))` dal nostro GameMode o lo fa il viewport client. Ideale per mostri, luci e cittadini con un solo punto di verità invece di logiche sparse.

**Animation Budget Allocator** ([doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine)): plugin `AnimationBudgetAllocator`. I corpi usano `USkeletalMeshComponentBudgeted` invece di `USkeletalMeshComponent` (`bAutoRegisterWithBudgetAllocator`, `bAutoCalculateSignificance`); il sistema riduce frequenza di tick e interpola per restare nel budget. CVar: `a.Budget.Enabled 1`, `a.Budget.BudgetMs 1.5` (ms di animazione per frame sul portatile), `a.Budget.Debug.Enabled 1` per vederlo. Nota: con `ASkeletalMeshActor` bisogna creare il componente budgeted noi (attore custom col componente sottoclasse).

**Update Rate Optimizations (URO):** su ogni skeletal mesh `bEnableUpdateRateOptimizations = true` (+ `bDisplayDebugUpdateRateOptimizations` per vederlo, `a.URO.Enable`); il componente anima a 1/2, 1/4… del frame in base allo screen size. `VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered` (oppure `OnlyTickMontagesWhenNotRendered`) per tutti i PNG e i mostri lontani. `bComponentUseFixedSkelBounds = true` evita di ricalcolare i bounds. `SetComponentTickInterval(0.033f)` oltre 20 m.

**LOD scheletrici:** i modelli Quaternius/Creatures hanno 1 LOD. Generare 2-3 LOD (Skeletal Mesh → LOD Settings → Number of LODs + reduction; o Python `unreal.SkeletalMeshEditorSubsystem.regenerate_lod`) con screen size 0,5/0,25/0,1; nei LOD bassi togliere ossa (dita, faccia) con "Bones to remove".

**Animation Sharing plugin** ([doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-sharing-plugin-in-unreal-engine)): molti cittadini condividono pochi "master" animati (cammina, sta fermo, parla) via leader pose; costo di animazione quasi fisso. Utile se i corpi salgono sopra 40; per 40-70 corpi con single-node animation probabilmente basta URO + budget.

**Impostori con vertex animation (AnimToTexture)**: plugin `AnimToTexture` (sperimentale, nato con City Sample, nel motore da 5.1). Cuoce le animazioni di uno scheletrico in texture → static mesh animata dal materiale → migliaia di istanze in un **ISM** con `PerInstanceCustomData` (fotogramma di partenza, velocità, animazione). Tutorial: [forum Epic](https://forums.unrealengine.com/t/community-tutorial-animtotexture-plugin-how-to-use-it-to-make-vertex-animation-textures-for-crowds/746648), [baking in editor](https://forums.unrealengine.com/t/community-tutorial-baking-out-vertex-animation-in-editor-with-animtotexture/778222), API [UAnimToTextureDataAsset](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/AnimToTexture/UAnimToTextureDataAsset), helper [kromond/AnimToTextureHelpers](https://github.com/kromond/AnimToTextureHelpers) (licenza non indicata: solo da leggere). Per Soglia: cittadini 30-80 m come istanze VAT (cammina/fermo), oltre 80 m niente. Lavoro medio, ma non andrà rifatto con la GPU nuova.

**Mass / MassCrowd** ([Mass Entity](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-mass-entity-in-unreal-engine), City Sample su Fab): ECS con LOD di rappresentazione (Actor → ISM → niente). È l'architettura "giusta" ma riscrivere la simulazione dei 1600 cittadini in Mass è un lavoro grosso; noi possiamo copiarne lo **schema a livelli** dentro il sistema esistente (vedi tabella §9).

---

## 6. Luci e ombre su fascia bassa

- **Luci con ombra:** una point light con ombra disegna la scena 6 volte (cubo). Regola: **massimo 2-4 point light con ombra a schermo**, il resto `SetCastShadows(false)`. Nel dungeon: ombra solo alle 2 torce più vicine al giocatore entro 12 m, aggiornata ogni 0,3 s nel LuciTick esistente (con isteresi).
- **Raggio:** il costo del deferred è proporzionale ai pixel coperti dalla sfera della luce. `AttenuationRadius` delle torce 600-900 cm (non 2000). `stat scenerendering` → "Lights" per contarle.
- **Distanza con dissolvenza integrata:** `ULightComponent::MaxDrawDistance` (es. 4000 cm) e `MaxDistanceFadeRange` (1000 cm). Il motore sfuma da solo la luce lontana: sostituisce `SetVisibility` on/off di LuciTick, che fa "scattare" l'illuminazione quando giri la camera (le luci lontane dietro di te si spengono e riaccendono).
- **Ombre leggere:** `bCastVolumetricShadow=false`, `bUseInverseSquaredFalloff` va bene; `r.Shadow.RadiusThreshold 0.04` (non disegna nell'ombra oggetti piccoli sullo schermo); `bCastShadow=false` sui prop piccoli (< 40 cm: candele, ciotole, monete) e su tutte le istanze di erba.
- **Sole e CSM:** `r.Shadow.CSM.MaxCascades 2` (3 al massimo), `DynamicShadowDistanceMovableLight` 5000-8000 cm sul `UDirectionalLightComponent` (città), `r.Shadow.DistanceScale 0.7`, `r.Shadow.MaxResolution 1024`, `r.Shadow.MaxCSMResolution 1024`, `r.Shadow.CSM.TransitionScale 1`. Nei piani dove il cielo non si vede (dungeon chiuso o di notte): **sole senza ombre** o spento.
- **Contact shadows** (`bContactShadow`/`ContactShadowLength` per luce): costano poco a 720p, utili per il personaggio; non su 200 torce.
- **Distance field shadows / DFAO:** richiedono `r.GenerateMeshDistanceFields=1` (memoria e tempo di build alti). Lasciare spenti.
- **SkyLight:** `RecaptureSky()` rende un cubemap completo = picco di diversi ms; farlo solo a cambio piano o a gradini dell'ora del giorno (ogni 10-15 minuti di gioco), mai in un tick. `bRealTimeCapture=false`. `CubemapResolution` 128.
- **Finta GI senza Lumen:** `r.SSGI.Enable 1` + `r.SSGI.Quality 1` (~1-2 ms a 720p sulla 1660 Ti, da misurare), SkyLight con `Intensity` bassa e colore del bioma, 1-2 point light di riempimento senza ombra e con `bAffectsWorld` ma `SpecularScale 0` attorno al giocatore, AO in screen space (`r.AmbientOcclusionLevels 1`, `r.AmbientOcclusion.Method 0`). Il bake non si può fare (tutto runtime).
- **Nebbia volumetrica:** `r.VolumetricFog 0` sul portatile, oppure `r.VolumetricFog.GridPixelSize 16` + `GridSizeZ 64`. La nebbia esponenziale semplice è quasi gratis.
- Luci con funzione luce (light function) o IES: evitarle sulle torce numerose.

---

## 7. Lato GPU

- **Risoluzione e upscaling:** TAA a `r.ScreenPercentage 85` con `r.TemporalAA.Upsampling 1` (TAAU) è economico. **TSR** (`r.AntiAliasingMethod 4`) è più bello ma costa ~1,5-3 ms sulla 1660 Ti a 1080p ([TSR](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine)); se si passa a TSR scendere a `r.ScreenPercentage 66-75`. `r.TSR.History.ScreenPercentage 100` per risparmiare.
- **FSR (AMD, gratuito, open source):** plugin per UE da [GPUOpen](https://gpuopen.com/learn/ue-fsr3/); FSR 3.1 richiede DX12 / SM6, che la 1660 Ti supporta. L'ultima versione indicata è per UE 5.6: **verificare l'esistenza di una build per 5.8** prima di contarci. **DLSS: no** (serve una RTX). NVIDIA Image Scaling (spaziale) funziona su GTX ma vale poco più di un buon sharpen.
- **Post process** (ms indicativi a 1080p su questa classe di scheda): bloom 0,3-0,5; DOF (Gaussian/Bokeh) 0,5-2 → spento in gioco, solo nei dialoghi; motion blur 0,3-0,8 → spento (`r.MotionBlurQuality 0`); SSR 1-2 ms → `r.SSR.Quality 0` (o 1 solo per il Lago/Mare); AO 0,5-1; auto exposure trascurabile.
- **Overdraw/traslucenza:** particelle di fumo/nebbia grandi, vetri e acqua traslucidi sono i killer di fill-rate. `r.ParticleLightQuality 0`, particelle in risoluzione ridotta (`r.SeparateTranslucencyScreenPercentage 50` — nome da verificare in 5.8, in passato `r.SeparateTranslucencyScreenPercentage`), viewmode `Quad Overdraw` / `Shader Complexity` nell'editor per trovarli.
- **Texture streaming:** `r.Streaming.PoolSize 2000` (MB) su 6 GB di VRAM, `r.Streaming.LimitPoolSizeToVRAM 1`; texture del Poly Haven a 2K max (4K solo se servono davvero). `stat streaming` per vedere se il pool è pieno (texture sfocate).
- **Materiali:** `World Aligned Texture`/triplanare = **3 campionamenti per texture** (×3 per albedo, normale, ORM = 9). Usarlo solo su pareti/pavimenti grandi, e passare a UV normali a LOD1+ con il nodo `LODIndex`/`QualitySwitch` o a materiale semplice a distanza. Contare le istruzioni nel Material Editor (Stats): obiettivo < 200 istruzioni pixel, < 16 sampler. Materiali dinamici: un `UMaterialInstanceDynamic` per attore impedisce il batching tra istanze → usare `PerInstanceCustomData` o `SetCustomPrimitiveDataFloat` (Custom Primitive Data, non rompe il batching).
- **Scalability sensata per la 1660 Ti** (in `Config\DefaultScalability.ini` o `GameUserSettings`): `sg.ResolutionQuality 85`, `sg.ViewDistanceQuality 2`, `sg.AntiAliasingQuality 2`, `sg.ShadowQuality 1`, `sg.GlobalIlluminationQuality 1`, `sg.ReflectionQuality 1`, `sg.PostProcessQuality 1`, `sg.TextureQuality 2`, `sg.EffectsQuality 1`, `sg.FoliageQuality 1`, `sg.ShadingQuality 2`. In C++: `UGameUserSettings::GetGameUserSettings()->RunHardwareBenchmark(); ApplyHardwareBenchmarkResults(); ApplySettings(false);` al primo avvio, poi menu opzioni. Aggiungere `t.MaxFPS 60` e `r.VSync 0`/`1` a scelta.

---

## 8. CPU e codice di gioco

- **Tick:** ogni attore con `PrimaryActorTick.bCanEverTick = true` costa anche se non fa nulla (overhead ~1-3 µs, ×1000 attori = 1-3 ms). Regola: prop, casse, porte, luci → `bCanEverTick = false`. Mostri lontani: `SetActorTickInterval(0.2f)` oltre 30 m, `SetActorTickEnabled(false)` oltre 80 m se dormono. Logiche lente (fame, sete, karma, meteo, tregua) → `GetWorldTimerManager().SetTimer(H, this, &X::F, 0.5f, true)`. `dumpticks` per l'elenco.
- **`TActorIterator` ogni frame è da eliminare:** scorre tutti gli attori della classe (e passa per l'hash della classe). In `AGolaHUD::DrawMinimappaRotonda` ci sono `TActorIterator<AGolaChest>` e `TActorIterator<AGolaFoe>` **a ogni frame**, e in `FiltroSoglia` un `TActorIterator<APostProcessVolume>` (solo al cambio, va bene). Sostituire con liste registrate: in `BeginPlay`/`EndPlay` di `AGolaFoe`/`AGolaChest` aggiungere/togliere `TWeakObjectPtr` in un array del GameMode (`Foes`, `Chests`).
- **Line trace:** ~5-30 µs l'uno (dipende dalla scena di fisica). Budget: < 100 per frame. Per IA e visibilità usare `GetWorld()->AsyncLineTraceByChannel(...)` (risultato al frame dopo), oppure distribuire i controlli (ogni mostro fa il suo trace ogni 0,2 s, sfasato con un offset casuale).
- **HUD su Canvas:** ogni `DrawText`/`DrawTile`/`DrawLine` è un elemento in batch per il render thread; centinaia vanno bene, migliaia no (cerchi a 48 segmenti × 4 anelli = 192 linee/triangoli solo per la cornice). La minimappa rotonda ricalcola una texture 128×128 (16.384 pixel, ognuno con 2-3 funzioni di rumore `GolaPittura`/`GolaRumM` e 4 lookup di vicini) **ogni 0,08 s e a ogni grado di rotazione** → probabilmente 1-3 ms di thread di gioco. Soluzione: dipingere **una volta per piano** (e quando `Seen` cambia, al massimo ogni 0,5 s) una texture grande della mappa (157×4 = 628 px) e disegnarla con un **materiale UI** (`DrawMaterial` / `FCanvasTileItem` con `UMaterialInstanceDynamic`) che ruota e trasla le UV con parametri `Yaw`, `CentroU`, `CentroV` e maschera il cerchio. Costo CPU per frame ≈ 0. Stesso trucco per la cartina grande (`CartaAggiorna`): già cache-abile. Le cornici: pre-renderizzarle in PNG (come le icone di Blender) e disegnarle con un `DrawTexture`.
- **GC:** in UE 5.4+ esiste la raggiungibilità incrementale: `gc.AllowIncrementalReachability 1`, `gc.IncrementalReachabilityTimeLimit 0.002`; `gc.IncrementalBeginDestroyEnabled 1`; `gc.TimeBetweenPurgingPendingKillObjects 60` (default ~61 s; non abbassarlo). Per le discese di piano chiamare `GEngine->ForceGarbageCollection(true)` durante la schermata nera, così il GC pesante cade lì e non in combattimento. `gc.CreateGCClusters 1` (cluster per asset cotti: utile solo in build cotta). Gli `AddToRoot` delle animazioni e texture vanno bene (sono pochi oggetti).
- **Spawn/Destroy vs pool:** `SpawnActor` costa 0,05-0,5 ms (di più con molti componenti e collisione), `Destroy` sposta il costo sul GC. Pool già usato per i corpi della città: estenderlo a proiettili, numeri di danno, effetti, gocce di bottino, mostri dei branchi (disattivare: `SetActorHiddenInGame(true)`, `SetActorEnableCollision(false)`, `SetActorTickEnabled(false)`).
- **Caricamento asincrono:** `UAssetManager::GetStreamableManager().RequestAsyncLoad(SoftPaths, Delegate)` per i modelli del bioma successivo durante il piano attuale; `LoadObject` sincrono durante il gioco = scatto. In build cotta il caricamento sincrono è molto più rapido che nell'editor.
- **Generazione del piano:** se la costruzione dei 157×157 blocchi impiega secondi, farla a pezzi (tot righe per frame) dietro la schermata, o calcolare la griglia in un `UE::Tasks::Launch` e creare solo i componenti sul game thread.

---

## 9. Regolamento per il mondo aperto (cosa sparisce, quando)

Distanze in metri. "Isteresi": si spegne al valore ×1,2. Nel dungeon la nebbia deve coprire l'ultimo 20% di ogni fascia.

| Classe di oggetto | Vicino | Medio | Lontano | Note |
|---|---|---|---|---|
| Prop piccoli (candele, ciotole, sassi, cocci) | ISM, ombra no, 0-25 m | — | spariti oltre 25 m | `DetailMode High`, cull 2500 cm |
| Prop medi (casse, botti, sedie, carri) | ISM con LOD0, ombra sì 0-20 m | LOD1-2, ombra no, 20-50 m | spariti oltre 50 m | casse interattive: attore vero < 5 m |
| Alberi, staccionate, lapidi | HISM LOD0-1 | LOD2, ombra no oltre 40 m | LOD3/impostore 80-120 m, poi spariti | dithered LOD |
| Edifici di Soglia | HISM LOD0 (interno caricato solo entrando) | LOD1-2, 40-120 m | mesh HLOD del quartiere oltre 120 m | il quartiere HLOD non sparisce mai |
| Pareti/pavimento del piano | HISM, triplanare | HISM, materiale semplice oltre 40 m | coperto dalla nebbia oltre 80 m | cull per cluster HISM |
| Cittadini (1600) | corpo scheletrico 0-30 m sempre, URO | corpo se in budget 30-60 m, tick a 15-30 Hz | VAT in ISM 60-100 m, poi solo simulazione | isteresi 2 s, fade 0,4 s |
| Mostri | attore completo, tick pieno 0-30 m | tick 5 Hz, anim solo se visibili, 30-80 m | dormienti (no tick, no anim) oltre 80 m | padroni sempre attivi |
| Point light (torce) | ombra solo le 2 più vicine < 12 m | senza ombra fino a 40 m | `MaxDrawDistance` 40 m + fade 10 m | raggio 600-900 cm; la fiamma = emissivo |
| Sole (CSM) | 2 cascade fino a 50-80 m | — | niente ombra oltre | spento/ombre off nei piani chiusi |
| Particelle (fuoco, fumo) | complete 0-20 m | metà spawn rate 20-40 m | spente oltre 40 m | Niagara `Scalability` + `CullDistance` |
| Suoni ambientali | 3D 0-30 m | attenuati | virtualizzati oltre l'`AttenuationRadius` | `bVirtualizeWhenSilent` |
| UI/minimappa | ridisegno quando cambia | — | — | texture pronta + materiale che ruota |

---

## 10. Codice aperto da cui prendere spunto

| Progetto | Licenza | Cosa copiare |
|---|---|---|
| **Lyra Starter Game** ([doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/lyra-sample-game-in-unreal-engine)) | EULA Epic (uso libero in progetti UE) | `ULyraSettingsLocal` (scalability, frame rate limit, benchmark al primo avvio), `ULyraPerformanceStatSubsystem` (overlay fps/ms da gioco), device profiles per fascia |
| **City Sample** (Fab, gratis) | EULA Epic | MassCrowd a livelli (Actor/ISM/off), `BP_AnimToTexture`, materiali VAT, HLOD di una città |
| **Documentazione Mass** ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-mass-entity-in-unreal-engine)) | EULA Epic | schema di LOD di rappresentazione e di simulazione |
| **AnimToTexture** (plugin nel motore) + [AnimToTextureHelpers](https://github.com/kromond/AnimToTextureHelpers) | EULA Epic / non indicata (solo lettura) | come cuocere e istanziare folle con VAT |
| **BenPyton/ProceduralDungeon** ([GitHub](https://github.com/BenPyton/ProceduralDungeon)) | MIT | gestione stanze, occlusione per stanza (nasconde stanze non adiacenti: utile per i nostri piani grandi) |
| **shun126/DungeonGenerator** ([GitHub](https://github.com/shun126/DungeonGenerator)) | MIT secondo i mirror (verificare il LICENSE) | generazione a griglia con mesh per casella, minimappa generata come texture |
| **tomlooman/ActionRoguelike** ([articolo](https://tomlooman.com/action-roguelike-cpp-ue4)) | asset solo per UE; licenza del codice da verificare nel repo | esempi C++ puliti di tick ridotto, pool, async trace; il blog di Looman ha anche la [guida PSO](https://tomlooman.com/unreal-engine-psocaching/) |
| **Esempi ufficiali Significance/Budget** ([Significance](https://dev.epicgames.com/documentation/en-us/unreal-engine/significance-manager-in-unreal-engine), [Budget Allocator](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine)) | EULA Epic | snippet di registrazione e funzioni di significance |

Minimappe su Canvas: non ho trovato un repo autorevole e libero dedicato; la tecnica standard (texture statica + materiale UI che ruota le UV con maschera circolare) è descritta in molti tutorial e si implementa in ~40 righe (vedi §8).

---

## 11. Piano d'azione per La Gola (ordinato per guadagno / fatica)

**1. Misura automatica nel collaudo (fatica bassa, prerequisito).** In `GolaTest`/partita: ogni 5 s scrivere `GameMs/DrawMs/GpuMs/DrawCalls` (§1) in `Saved\partita.txt`, con nome del piano e luogo (città, interno, piano N). Aggiungere `TRACE_CPUPROFILER_EVENT_SCOPE` in `LuciTick`, `DrawHUD`, `DrawMinimappaRotonda`, tick della città, generazione del piano. Lanciare una partita con `-trace=default,gpu -statnamedevents` e leggere l'`.utrace`. Senza questo, tutte le stime sotto restano ipotesi.

**2. Build cotta di prova (guadagno alto su CPU e stutter, fatica media).** `DefaultGame.ini`: `+DirectoriesToAlwaysCook=(Path="/Game/LaGola")` + cartelle Fab usate, `+DirectoriesToNeverCook` per i pacchetti inutilizzati; spostare i `Content_Raw` letti a runtime sotto `Content\Raw` e metterli in staging. `BuildCookRun` Development in `D:\LaGola_Build`, poi un `GIOCA_cotto.bat`. Confrontare DX11 e DX12 (con `r.PSOPrecaching=1`). Se regge, GIOCA.bat passa alla build cotta.

**3. Torce: niente ombre, raggio piccolo, dissolvenza nativa (guadagno alto nel dungeon, fatica bassa).** Allo spawn delle `APointLight`: `SetCastShadows(false)`, `AttenuationRadius` 700, `MaxDrawDistance` 4000, `MaxDistanceFadeRange` 1000, `bAffectTranslucentLighting=false`. In `LuciTick`: tenere `SetCastShadows(true)` solo sulle 2 più vicine entro 1200 cm (isteresi a 1500), togliere il `SetVisibility` direzionale (causa scatti di luce girando la camera). `SetIntensity` ogni 0,3 s su molte luci marca lo stato di render "sporco": limitare lo sfarfallio alle 6 più vicine o farlo nel materiale della fiamma.

**4. Prop in ISM invece di centinaia di `AStaticMeshActor` (guadagno alto su Draw, fatica media).** Una funzione unica `AggiungiArredo(Mesh, Transform, Materiale?)` che trova/crea un `UInstancedStaticMeshComponent` per (mesh, materiale) in un attore "Arredo" per blocco di 10×10 caselle; `SetCullDistances` dai bounds (2500/5000/12000), `bCastShadow=false` sotto 40 cm, `NumCustomDataFloats` per la tinta. Tutto ciò che non si muove: `Mobility Static` prima della registrazione. Le casse/porte interattive restano attori (o istanza → attore entro 5 m).

**5. Cull distance e `r.ViewDistanceScale` (guadagno medio-alto, fatica bassa).** Dove si spawnano componenti ancora separati: `SetCullDistance` in base a `Bounds.SphereRadius`. In `BeginPlay` per il portatile: `r.ViewDistanceScale 0.75`, `r.StaticMeshLODDistanceScale 1.3`. Nebbia del dungeon tarata in modo che a 60-80 m la scena sia già velata.

**6. Ombre del sole e scalability di default (guadagno medio su GPU, fatica bassa).** `r.Shadow.CSM.MaxCascades 2`, `DynamicShadowDistanceMovableLight` 6000 in città, `r.Shadow.MaxCSMResolution 1024`, `r.Shadow.RadiusThreshold 0.04`; nei piani chiusi o di notte sole senza ombre. Blocco `sg.*` della §7 in `DefaultScalability`/`GameUserSettings`, benchmark al primo avvio, post process costosi spenti (DOF in gioco, motion blur, SSR fuori da Lago/Mare). SkyLight ricatturato solo al cambio piano / a gradini d'ora.

**7. HUD senza lavoro per frame (guadagno medio su Game, fatica bassa-media).** Minimappa: texture del piano dipinta una volta (+ aggiornamento quando `Seen` cambia, max ogni 0,5 s) e disegnata con un materiale UI che ruota le UV; cornice in PNG. Togliere `TActorIterator<AGolaFoe>`/`<AGolaChest>` dal HUD: liste di `TWeakObjectPtr` mantenute in `BeginPlay`/`EndPlay`. Cercare con Grep gli altri `TActorIterator` dentro Tick/DrawHUD (sono ~130 occorrenze nei sorgenti: molte nel collaudo, innocue; quelle per-frame vanno tolte).

**8. Folla di Soglia senza pop e con budget (risolve il bug visibile + guadagno medio, fatica media).** Nel riassegnatore dei corpi: anello fisso 30 m indipendente dalla camera, punteggio per distanza (dietro ×2,5), isteresi 30% e minimo 2 s, riassegnazione solo fuori schermo, fade dithered 0,4 s sui corpi nuovi oltre 15 m. Sui corpi: `bEnableUpdateRateOptimizations=true`, `VisibilityBasedAnimTickOption=OnlyTickPoseWhenRendered`, `bComponentUseFixedSkelBounds=true`, `SetComponentTickInterval` per distanza. Poi plugin Animation Budget Allocator (`a.Budget.BudgetMs 1.5`).

**9. LOD automatici per mesh e scheletri (guadagno medio su GPU/ombre, fatica media, non andrà rifatto).** Script Python nel commandlet (`set_lods` con 4 livelli 100/50/25/10%) su tutte le static mesh di `/Game/LaGola` e dei pacchetti Fab usati che hanno 1 solo LOD; `regenerate_lod` sugli scheletrici dei nemici e dei cittadini (3 LOD). `Dithered LOD Transition` acceso sui materiali padre. Tick dei mostri per distanza (5 Hz oltre 30 m, dormienti oltre 80 m tranne i padroni).

**10. Città lontana e folla lontana (guadagno alto in città, fatica alta: dopo gli altri).** Per ogni piazza/quartiere di Soglia una mesh HLOD (Merge Actors o Blender) mostrata oltre 120 m al posto degli HISM dettagliati; cittadini 60-100 m come VAT istanziati (`AnimToTexture`, animazioni cammina/fermo, `PerInstanceCustomData` per fotogramma e tinta). Valutare GC incrementale (`gc.AllowIncrementalReachability 1`) e `ForceGarbageCollection` durante le discese.

Ordine consigliato di esecuzione: 1 → 3 → 5 → 6 → 7 (tutti piccoli, un pomeriggio) → 4 → 8 → 2 → 9 → 10. Dopo ogni passo: ripetere la stessa partita automatica e confrontare i ms nel resoconto.
