# Build cotta di La Gola (Development, Win64)

Perché: il gioco oggi gira dentro l'editor (`UnrealEditor.exe -game`): 2-3 minuti di avvio, shader compilati al volo (scatti),
animazioni ancora in compressione, moduli dell'editor caricati. Una build *cotta* parte in pochi secondi e guadagna sul thread
di gioco (vedi `Docs\OTTIMIZZAZIONE.md` §2). Questo documento dice cosa cambiare **prima** del primo cook e quali sono i rischi
trovati leggendo il codice (12 nov 2026). Niente di questo è stato ancora eseguito.

File coinvolti:
- `Tools\build_cotta.ps1` — fa il cook e l'archivio in `D:\LaGola_Build`, poi crea `GIOCA_cotto.bat` (log in `Saved\build_cotta.log`).
- `Content\Python\gola_lod.py` — LOD automatici per static e skeletal mesh (facoltativo, ma da fare prima del cook: i LOD finiscono nella build).

---

## 1. Ordine delle operazioni

1. Chiudere editor, gioco e guardiano (niente `Saved\ciclo_in_corso.txt`); RAM libera ≥ 6 GB (chiudere Chrome/Steam/Xbox).
2. (Facoltativo) LOD: `"D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" D:\LaGola\LaGola.uproject -run=pythonscript -script="D:/LaGola/Content/Python/gola_lod.py" -unattended -nosplash -nopause`
   — prima una prova a vuoto con `set GOLA_LOD_PROVA=1` (elenca soltanto). Risultati: `findstr /C:"[LOD]" Saved\Logs\LaGola.log`.
3. Aggiungere a `Config\DefaultGame.ini` le righe del §2 e sistemare i file letti a runtime (§3).
4. `powershell -ExecutionPolicy Bypass -File D:\LaGola\Tools\build_cotta.ps1` (dalla seconda volta `-Iterativo`).
   Lo script si rifiuta di partire se un Unreal è aperto, se la RAM libera è sotto 6 GB, se D: ha meno di 30 GB liberi
   o se `DefaultGame.ini` non contiene ancora `DirectoriesToAlwaysCook` per `/Game/LaGola`.
5. Provare `GIOCA_cotto.bat` (stessi argomenti di `GIOCA.bat`: schermo intero, `-registra`, `-d3d11`, 60 fps).
   Le foto di `-registra` e i resoconti finiscono in `D:\LaGola_Build\Windows\LaGola\Saved\…`, non in `D:\LaGola\Saved`.

Tempi e memoria attesi (stima): primo cook 1-3 ore su questo portatile (shader di tutti i materiali), cook iterativi 5-20 minuti.
Il cooker usa 6-10 GB di RAM: con 16 GB va fatto da solo.

---

## 2. Righe da aggiungere a `Config\DefaultGame.ini`

La sezione esiste già (contiene `+DirectoriesToAlwaysStageAsUFS=(Path="Dati")`): aggiungere sotto la stessa intestazione.

```ini
[/Script/UnrealEd.ProjectPackagingSettings]
+DirectoriesToAlwaysStageAsUFS=(Path="Dati")
BuildConfiguration=PPBC_Development
UsePakFile=True
bUseIoStore=True
bShareMaterialShaderCode=True
bSharedMaterialNativeLibraries=True
bSkipEditorContent=True

; --- mappe: SOLO la nostra. Senza questa riga il cooker, non trovando mappe elencate, cuoce TUTTE le mappe del progetto
;     comprese le demo dei pacchetti Fab (21 mappe: Demonstration, LV_Soul_Cave, Industrial_OldMine, Overview...),
;     che si portano dietro interi pacchetti da GB.
+MapsToCook=(FilePath="/Game/LaGola/Maps/Gola")

; --- da cuocere sempre: il codice carica quasi tutto per stringa (LoadObject("/Game/LaGola/..."), 85 percorsi nel sorgente),
;     il cooker non può vedere questi riferimenti e senza questa riga gli asset mancherebbero nella build.
+DirectoriesToAlwaysCook=(Path="/Game/LaGola")

; --- cartelle Fab "usate" (vedi nota sotto: OGGI il codice non le carica per stringa)
+DirectoriesToAlwaysCook=(Path="/Game/MedievalDungeon")
+DirectoriesToAlwaysCook=(Path="/Game/UndergroundTunnel")
+DirectoriesToAlwaysCook=(Path="/Game/SoulCave")
+DirectoriesToAlwaysCook=(Path="/Game/Scene_OldMine")
+DirectoriesToAlwaysCook=(Path="/Game/BillemotdonggulLavaTubePack")
+DirectoriesToAlwaysCook=(Path="/Game/Burlap_Sacks")
+DirectoriesToAlwaysCook=(Path="/Game/Hanseatic_Barrel")
+DirectoriesToAlwaysCook=(Path="/Game/TA_Sample_Statue")

; --- mai da cuocere: pacchetti pesanti non usati dal gioco
+DirectoriesToNeverCook=(Path="/Game/ApexNature")
+DirectoriesToNeverCook=(Path="/Game/LavaMat")
+DirectoriesToNeverCook=(Path="/Game/Human_Skeleton")
+DirectoriesToNeverCook=(Path="/Game/Monster")
+DirectoriesToNeverCook=(Path="/Game/RockSample")
+DirectoriesToNeverCook=(Path="/Game/Magma_Material")
+DirectoriesToNeverCook=(Path="/Game/Developers")
+DirectoriesToNeverCook=(Path="/Game/Collections")
; DA DECIDERE (potrebbero servire presto: torce della Caldera / Bosco Rovesciato):
;+DirectoriesToNeverCook=(Path="/Game/TorchFire")
;+DirectoriesToNeverCook=(Path="/Game/Megaplant_Library")
```

**Nota importante sulle cartelle Fab.** Cercando nel sorgente (`Source\LaGola`) e negli script (`Content\Python`) l'unica radice
caricata per stringa è `/Game/LaGola` (più `/Game/Characters/…/SKM_Manny`, che non esiste: vedi §4). Nessun `.cpp` nomina
MedievalDungeon, SoulCave, UndergroundTunnel, Scene_OldMine, LavaTube, Burlap_Sacks, Hanseatic_Barrel o TA_Sample_Statue.
Quindi:
- se questi pacchetti sono usati solo **tramite** asset di `/Game/LaGola` (un materiale o una mesh che punta a una loro texture),
  il cooker li segue da solo e le righe `DirectoriesToAlwaysCook` delle cartelle Fab **non servono**: cuocerebbero anche tutto
  il resto del pacchetto (BillemotdonggulLavaTubePack da solo pesa **5,7 GB**);
- servono invece appena il codice li caricherà per stringa (es. `LoadObject<UStaticMesh>(nullptr, TEXT("/Game/MedievalDungeon/Meshes/…"))`).
  In quel caso meglio elencare le sottocartelle effettivamente usate (es. `/Game/MedievalDungeon/Meshes`) invece dell'intero pacchetto.
- Le cartelle `Maps` / `Demo` dei pacchetti Fab cuociono comunque solo se finiscono in `MapsToCook` o in una cartella AlwaysCook:
  con `DirectoriesToAlwaysCook=/Game/SoulCave` anche `LV_Soul_Cave.umap` verrebbe cotta. Se si tengono le righe Fab, aggiungere
  `+DirectoriesToNeverCook=(Path="/Game/<Pacchetto>/Maps")` (o `/Demo`, `/Demoo` per Burlap_Sacks) per ciascuno.

Ordine di grandezza dei pacchetti (da `du`): BillemotdonggulLavaTubePack 5,7 GB, Human_Skeleton 560 MB, ApexNature 451 MB,
Burlap_Sacks 289 MB, Hanseatic_Barrel 71 MB, Content\Dati 16 MB (gli altri non misurati: il conteggio è lento).

Alternativa più pulita a lungo termine (OTTIMIZZAZIONE §2): `UPrimaryAssetLabel` per cartella oppure sostituire le stringhe con
`TSoftObjectPtr` in un `UDataAsset`; così il cooker vede i riferimenti veri e cuoce solo ciò che serve.

Se un giorno si passa a DirectX 12 SM6 (OTTIMIZZAZIONE §2), aggiungere in `DefaultEngine.ini`:
```ini
[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
+D3D12TargetedShaderFormats=PCD3D_SM6
+D3D11TargetedShaderFormats=PCD3D_SM5
```
Oggi il progetto non imposta nulla e il motore (BaseEngine.ini) cuoce PCD3D_SM5 per DX11 e DX12: va bene per `-d3d11`.

---

## 3. File non-asset letti a runtime

Nella build cotta `FPaths::ProjectDir()` diventa `..\..\..\LaGola\` dentro la cartella della build e lì c'è solo ciò che è stato
*staged*. Elenco completo trovato nel sorgente:

| File | Dove si legge | Oggi | In build cotta |
|---|---|---|---|
| `Content\Dati\armi.json` | `GolaGear.cpp:107-108` (prima `ProjectContentDir()/Dati/armi.json`, poi `Content_Raw/Dati/armi.json`) | ok | **ok**: già staged da `+DirectoriesToAlwaysStageAsUFS=(Path="Dati")` |
| `Content_Raw\Dati\ultime_parole.txt` | `GolaGameMode.cpp:1069` (`ProjectDir()/Content_Raw/Dati/…`) | ok | **manca** → i padroni muoiono senza ultime parole |
| `Content_Raw\UI\*.png` (manina_punta, manina_presa, gemma_*, sfera_bianca/nera, pietra_grezza) | `GolaHUD.cpp:1932-1935` (`TexUI`, `ImportFileAsTexture2D`) | ok | **manca** → si torna al disegno vecchio (nessun crash: c'è il ripiego) |
| `Content_Raw\UI\Mappa\*.png` (12 icone della cartina) | `GolaHUD.cpp:2114`, via `TexUI("Mappa/…")` | ok | **manca** → simboli disegnati a mano |
| `Saved\opzioni.txt` | `GolaAudio.h:24-25` | ok | ok (si crea nel `Saved` della build) |
| `Saved\*.txt`, `Saved\Foto`, `Saved\Registrazioni`, `Saved\Video` (solo scrittura) | `GolaTest.cpp:57/116/182/925/946/960`, `GolaCharacter.cpp:847`, `GolaSentinella.cpp:35` | ok | ok, ma nel `Saved` della build |
| registro del gioco (`GetAbsoluteLogFilename`) | `GolaTest.cpp:790-791` | ok | ok in Development; **in Shipping non c'è log** → quella prova del collaudo fallirebbe |

`manina_punta.txt` è citato solo in un commento (`GolaHUD.cpp:1943`): i valori sono scritti nel codice.

**Come portarli nella build (due strade, da scegliere):**

A) **Senza spostare file né cambiare il C++** — dipendenze di runtime in `Source\LaGola\LaGola.Build.cs`
   (le righe vanno dentro il costruttore; cambiare il Build.cs fa ricompilare il modulo):
   ```csharp
   // file letti a runtime da Content_Raw (PNG dell'interfaccia, ultime parole dei padroni): copiati nella build cotta (pak)
   RuntimeDependencies.Add("$(ProjectDir)/Content_Raw/UI/*.png", StagedFileType.UFS);
   RuntimeDependencies.Add("$(ProjectDir)/Content_Raw/UI/Mappa/*.png", StagedFileType.UFS);
   RuntimeDependencies.Add("$(ProjectDir)/Content_Raw/Dati/ultime_parole.txt", StagedFileType.UFS);
   ```
   Con `UFS` i file finiscono nel `.pak` e `FFileHelper` / `FPaths::FileExists` / `ImportFileAsTexture2D` li leggono uguale.
   Si copia solo ciò che serve (UI = 829 KB), non tutto `Content_Raw` (che contiene zip e sorgenti Blender).

B) **Spostarli sotto `Content`** (come già fatto per `Dati\armi.json`): copiare `Content_Raw\UI` in `Content\Raw\UI` e
   `ultime_parole.txt` in `Content\Dati\`, aggiungere `+DirectoriesToAlwaysStageAsUFS=(Path="Raw")` e cambiare i percorsi in
   `GolaHUD.cpp:1932` e `GolaGameMode.cpp:1069` a `FPaths::ProjectContentDir()` (tenendo `Content_Raw` come seconda via, come
   fa `GolaGear.cpp:107`). Più ordinato, ma tocca il codice e duplica i PNG finché i vecchi restano in `Content_Raw`.

`+DirectoriesToAlwaysStageAsNonUFS=(Path="../Content_Raw")` **non** funziona: i percorsi sono relativi a `Content` e il motore
non stage cartelle fuori da `Content`. Per questo la strada A usa `RuntimeDependencies`.

---

## 4. Rischi per il target Game trovati nel codice

**Moduli e plugin**
- `LaGola.Build.cs:7`: dipendenze `Core, CoreUObject, Engine, InputCore, EnhancedInput, UMG, Slate, SlateCore, NavigationSystem,
  AIModule, ProceduralMeshComponent, RenderCore, RHI, Json` — **nessun modulo dell'editor** (niente UnrealEd, AssetTools,
  EditorScriptingUtilities…). Nessun `#include` di header dell'editor nel sorgente. ✔
- `LaGola.uproject`: `PythonScriptPlugin` ed `EditorScriptingUtilities` sono abilitati senza `TargetAllowList`. Il primo ha un
  modulo `Runtime` (solo Preload) e uno `UncookedOnly`, il secondo è di tipo `Editor`: in un target Game vengono esclusi da soli,
  rischio basso. Per pulizia si può aggiungere `"TargetAllowList": ["Editor"]` a entrambi, come per `ModelingToolsEditorMode`.
- `LaGola.Target.cs` esiste già (`TargetType.Game`, BuildSettingsVersion V7): il cook userà `-target=LaGola`. ✔

**Codice `#if WITH_EDITOR`** (tutti controllati: il ramo senza editor è valido)
- `GolaPlayerBody.cpp:23-27` — `#else` esplicito: `AddToRoot` anche senza editor. ✔
- `GolaBassifondi.cpp:27-30`, `GolaCity.cpp:588-590`, `GolaFoe.cpp:122,127-130`, `GolaGameMode.cpp:1866-1869` — dentro il blocco
  c'è solo `WaitOnExistingCompression` / `IsCompressedDataValid` (che nella build cotta non servono: le animazioni sono già
  compresse); `AddToRoot` è fuori dal blocco. ✔

**Riferimenti che nella build cotta possono mancare**
- `GolaCharacter.cpp:79` — `ConstructorHelpers::FObjectFinder<USkeletalMesh>("/Game/Characters/Mannequins/Meshes/SKM_Manny")`:
  la cartella `Content\Characters` **non esiste**. Già oggi fallisce in silenzio; nel cook e all'avvio cotto scrive un errore
  "CDO Constructor … Failed to find" (non blocca). Da togliere o far puntare a un asset di `/Game/LaGola`.
- `GolaCharacter.cpp:85` — Input Action caricate con `FObjectFinder("/Game/LaGola/Input/…")`: coperte da `AlwaysCook /Game/LaGola`.
- Tutti i `LoadObject` con percorso composto (`Printf("/Game/LaGola/Creatures/%s/…")`, `GolaAI.cpp:294/413/423/504/601`,
  `GolaBorgo.cpp:57`, `GolaCharacter.cpp:487`, …): coperti da `AlwaysCook /Game/LaGola`. Se un asset esiste solo come sorgente in
  `Content_Raw` e non è stato importato, nella build manca come già manca in editor (stesso ripiego).
- `GolaHUD.cpp:915` — `OpenLevel("Gola")`: la mappa è in `MapsToCook`. ✔ (`Soglia.umap` e `Gola_Piano3.umap` non sono aperte dal
  codice: non serve cuocerle.)

**Comportamenti diversi tra editor e build**
- `-ExecCmds`, `scalability 1` in `BeginPlay` (`GolaGameMode.cpp:238`) e i comandi `gola.*` funzionano in Development;
  in **Shipping** la console è tolta e `-ExecCmds` è ignorato (anche `t.MaxFPS 60` di `GIOCA.bat`): per Shipping impostare
  i valori in `DefaultEngine.ini` / `DefaultScalability.ini` o da codice.
- Prove automatiche (`-collaudo`, `-partita`, `-foto`): funzionano anche nella build cotta Development, ma scrivono nel `Saved`
  della build; `Tools\ciclo.bat` e `giro_claude.ps1` leggono `D:\LaGola\Saved` → da adattare se si vuole collaudare la build cotta.
- Texture create a runtime (`GolaHUD.cpp:1988-2008`, `2060-2109`, `UTexture2D::CreateTransient` + `BulkData.Lock`): API di
  runtime, ok anche cotte.
- `FImageUtils::ImportFileAsTexture2D` (`GolaHUD.cpp:1934`): modulo Engine + ImageWrapper, disponibile a runtime; legge anche
  dal `.pak` (§3, strada A).
- Mesh con Nanite acceso nei pacchetti Fab: il progetto ha `r.Nanite.ProjectEnabled=False` e `gola_nanite_off.py` spegne Nanite
  solo nelle cartelle di `/Game/LaGola`. Nella build si vedrebbe la mesh di riserva (fallback) — `gola_lod.py` salta queste mesh
  senza generare LOD: se servono, estendere `gola_nanite_off.py` alle cartelle Fab e rilanciare `gola_lod.py`.

---

## 5. Cosa fa `Tools\build_cotta.ps1`

- Controlli: RunUAT presente, nessun `UnrealEditor*` / `LaGola` in esecuzione, niente ciclo del guardiano, RAM libera ≥ 6 GB,
  ≥ 30 GB liberi su D:, `DirectoriesToAlwaysCook=/Game/LaGola` presente in `DefaultGame.ini`; chiude `UbaHost`/`UbaCli` rimasti.
- Comando: `RunUAT BuildCookRun -project=… -target=LaGola -platform=Win64 -clientconfig=Development -build -cook -stage -pak
  -archive -archivedirectory=D:\LaGola_Build -ubtargs="-NoUBA" -NoXGE -SkipCookingEditorContent -unattended -utf8output -nop4`
  più `-nocompileeditor` (salvo `-CompilaEditor`) e `-iterativecooking` con `-Iterativo`. UAT non conosce `-NoUBA`: va passato a
  UBT con `-ubtargs`.
- A fine build cerca `LaGola.exe` in `D:\LaGola_Build` (di solito `D:\LaGola_Build\Windows\LaGola.exe`) e scrive
  `D:\LaGola\GIOCA_cotto.bat` con gli stessi argomenti di `GIOCA.bat`.
