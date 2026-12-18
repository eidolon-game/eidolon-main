# Generare i corpi base degli NPC con MPFB2: istruzioni

*12 nov 2026. Seguito di `Docs/NPC_TESTE_COMPONIBILI.md` (passi 1-3 della pipeline). Gli script sono stati scritti leggendo il sorgente di MPFB 2.0.18, ma **non sono ancora stati lanciati in Blender**: la prima esecuzione è anche il collaudo (vedi "Cose da verificare").*

## File

| File | Cosa fa |
|---|---|
| `Tools/Blender/npc_genera.py` | Script per Blender in background: installa e abilita MPFB, installa gli asset pack CC0, genera i tipi di corpo, esporta FBX + JSON + anteprima. |
| `Tools/Blender/npc_genera.bat` | Lancia lo script con i controlli di sicurezza: niente Unreal aperto, almeno 4 GB di RAM libera, file utente di Blender su D:. Log in `Saved/npc_genera.log`. |
| `D:\Fab_Download\MakeHuman\mpfb_src\` | Il sorgente dell'estensione, scompattato solo per leggerlo. Non serve a Blender e si può cancellare. |

## Come si lancia

Con Unreal chiuso (e niente compilazioni in corso):

```
D:\LaGola\Tools\Blender\npc_genera.bat prova          (solo elenco: --dry-run, non installa e non scrive niente)
D:\LaGola\Tools\Blender\npc_genera.bat                (6 tipi, seme 1000)
D:\LaGola\Tools\Blender\npc_genera.bat 12 2000 --no-render --keep-blend
```

Opzioni dello script (dopo i primi due numeri): `--no-render`, `--no-clothes`, `--tieni-corpo` (non cancella il corpo sotto i vestiti), `--keep-blend` (salva il .blend di ogni tipo per controllarlo a mano), `--solo-installa`, `--out`, `--data-dir`, `--packs-dir`, `--mpfb-zip`.

La prova a secco si può lanciare anche senza Blender, con il Python incluso in Blender, che è leggero:
`"D:\SteamLibrary\steamapps\common\Blender\5.3\python\bin\python.exe" -I D:\LaGola\Tools\Blender\npc_genera.py -- --dry-run`
Fatta il 12 nov: i **105 file target** usati dai 56 morph esistono tutti nello zip di MPFB 2.0.18. I tipi di corpo sono quelli elencati più sotto.

**Tempi e RAM previsti** (stima, da misurare): 2-5 minuti per tipo di corpo, quasi tutti spesi a trasferire i morph a capelli e sopracciglia. RAM sui 1,5-3 GB, sempre un umano alla volta, con pulizia dei dati orfani fra un umano e l'altro (nel log c'è la RAM dopo ogni pulizia). Si può far girare di notte, ma mai insieme a Unreal.

## Dove finisce cosa (tutto su D:)

- `BLENDER_USER_RESOURCES=D:\Fab_Download\MakeHuman\blender_user` (impostata nel .bat): l'estensione si installa in `...\blender_user\extensions\user_default\mpfb`. Così il Blender di Steam che usa Brendon resta com'è e su C: non si scrive niente.
- Dati utente di MPFB: preferenza `mpfb_user_data = D:\Fab_Download\MakeHuman\mpfb_data`. Gli asset pack vengono estratti in `mpfb_data\data\` (MPFB aggiunge da solo la sottocartella `data`). Lo script imposta la preferenza a ogni avvio, perché con `--factory-startup` le preferenze non vengono lette, e poi ricostruisce sul posto il singleton `LocationService`.
- Pacchetti già installati: c'è un segnaposto in `mpfb_data\_pacchetti_installati\<zip>.ok` (dimensione + data del file). Se lo zip cambia, viene reinstallato. Uno zip ancora in scaricamento viene saltato e segnalato nel log.
- Uscita: `D:\LaGola\Content_Raw\NPC\`
  - `SK_Umano_01_UomoAdulto.fbx`: corpo + occhi, sopracciglia, ciglia, denti, lingua, capelli e vestiti, tutti sullo scheletro `game_engine` (radice `Root`, ossa tipo UE4: `pelvis`, `spine_01`, `clavicle_l`…). L'oggetto armatura si chiama `Armature`, così UE non aggiunge un osso radice in più.
  - le texture copiate accanto all'FBX (`path_mode=COPY`);
  - `SK_<nome>.json`: fenotipo, asset usati, elenco delle shape key con morph, polo, target MakeHuman, intervallo consigliato e parti che la contengono;
  - `SK_<nome>_anteprima.png`: griglia 2×2 da 640×960 (corpo di fronte, corpo di 3/4, testa di 3/4, testa con morph a caso);
  - `npc_indice.json`: elenco dei tipi generati.

## Cosa produce

**Tipi di corpo** (i primi 6 sono fissi, dal 7° in poi sono a caso, uomo o donna tra 16 e 70 anni): uomo adulto 25-45 anni, donna adulta 22-42, uomo anziano 50-70, donna anziana 50-70, ragazzo 16-22, ragazza 16-22. La gente del popolo è più magra e più bassa di oggi. L'etnia è per lo più "caucasica", ma il 30% ha tratti misti: Soglia è una città di passaggio. La pelle CC0 è scelta per genere, età ed etnia; gli occhi sono castani, azzurri, verdi o grigi con frequenze da Europa medievale. Il 15% degli uomini è calvo. Vestiti: al massimo un capo e un paio di scarpe, preferendo parole "medievali" e scartando quelli moderni (jeans, t-shirt…). Se il pacchetto `suits02` ha solo abiti moderni, non ne prende nessuno.

**Morph del viso** (56, cioè 105 shape key): naso 10, bocca 7, mento e mascella 7, guance 4, occhi 8, sopracciglia e fronte 6, orecchie 5, testa e collo 7, asimmetria 2. L'elenco completo, con i target MakeHuman e gli intervalli, è in `MORPH` dentro lo script e in ogni JSON.
- Bipolari: `N_Gobba_neg` / `N_Gobba_pos`. Unipolari: solo `_pos` (es. `M_Fossetta_pos`, `C_DoppioMento_pos`).
- I morph di sinistra e destra sono uniti in una sola shape key (`l-` + `r-`), per esempio `O_Distanza_pos`.
- `E_Punta_pos` (orecchie a punta) ha intervallo 0: non è per gli umani, è lì per eventuali razze fantasy.
- Il fenotipo (genere, età, peso…) viene **cotto** nella forma di base: in UE ogni FBX è un corpo diverso, e i morph aggiungono solo le differenze del viso.
- Le stesse shape key vengono trasferite a occhi, sopracciglia, ciglia, denti, lingua e capelli: ogni parte viene riadattata da MPFB (`ClothesService.fit_clothes_to_human`) con il morph a 1. Così, se gli occhi si allargano, il bulbo li segue. I vestiti non ricevono i morph: costerebbe troppo e servirebbe a poco.
- Il corpo sotto i vestiti viene **cancellato davvero** (sono i gruppi `Delete.*` che MPFB usa come maschere), insieme alla geometria di aiuto. Con `--tieni-corpo` resta.

## Import in Unreal (da fare: `Content/Python/gola_npc_import.py`)

Commandlet come `gola_nemici_import.py`, con l'editor chiuso:

```python
import unreal, os, json
RAW = os.path.join(unreal.SystemLibrary.get_project_directory(), "Content_Raw", "NPC")
DEST = "/Game/LaGola/NPC/Umani"
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
SKEL = DEST + "/SK_Gola_Umano_Skeleton"          # scheletro condiviso da TUTTI i corpi
indice = json.load(open(os.path.join(RAW, "npc_indice.json"), encoding="utf-8"))
for k, tipo in enumerate(indice["tipi"]):
    t = unreal.AssetImportTask(); t.filename = tipo["fbx"]; t.destination_path = DEST
    t.replace_existing = True; t.automated = True; t.save = True
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True
    o.import_animations = False; o.import_materials = True; o.import_textures = True
    o.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    o.set_editor_property("create_physics_asset", k == 0)
    o.skeletal_mesh_import_data.set_editor_property("import_morph_targets", True)   # <- le shape key
    o.skeletal_mesh_import_data.set_editor_property("use_t0_as_ref_pose", False)
    if EAL.does_asset_exist(SKEL):
        o.set_editor_property("skeleton", EAL.load_asset(SKEL))                   # riusa lo scheletro
    t.options = o
    AT.import_asset_tasks([t])
    if k == 0:   # il primo import crea SK_<nome>_Skeleton: rinominarlo nello scheletro condiviso
        src = DEST + "/" + os.path.splitext(os.path.basename(tipo["fbx"]))[0] + "_Skeleton"
        if EAL.does_asset_exist(src) and not EAL.does_asset_exist(SKEL): EAL.rename_asset(src, SKEL)
```

- **Scheletro condiviso:** tutti i tipi hanno la stessa gerarchia `game_engine`, quindi possono usare un solo Skeleton. Le proporzioni però cambiano (un ragazzo è più basso di un uomo adulto): nello Skeleton va messo *Translation Retargeting = Skeleton* sulle ossa, tranne su `Root` e `pelvis` (Animation Scaled), come scritto nel piano. Le animazioni (Idle, Walk…) si portano dagli scheletri Cittadino/Quaternius con l'IK Retargeter (passo 5 del piano).
- **Morph:** `import_morph_targets = True`. UE unisce in un solo SkeletalMesh tutte le mesh dell'FBX legate allo scheletro (corpo, occhi, capelli…), con una sezione e un materiale per ciascuna; le shape key con lo stesso nome dovrebbero diventare un solo morph target (da verificare).
- **LOD:** con `gola_lod.py` si possono aggiungere LOD1/LOD2. I morph vanno tenuti solo nel LOD0 (vedi i rischi qui sotto).
- **Scala:** l'FBX esce con `apply_unit_scale=True` e `FBX_SCALE_ALL`. Al primo import va controllato che il corpo sia alto 155-185 cm e che lo scheletro abbia scala 1. Se è 100 volte più grande o più piccolo, si cambia `apply_scale_options` in `FBX_SCALE_UNITS` oppure *Import Uniform Scale*.

## C++: volto da seme (solo per gli NPC vicini)

Rispetta le regole del progetto: niente variabili locali che oscurano altre (prefisso `Mz`) e commenti a metà riga con `/* */`. La tabella va tenuta uguale a `MORPH` in `npc_genera.py`; più avanti la può generare uno script dal JSON.

```cpp
/* GolaVolto.cpp - volto deterministico: lo stesso seme da' sempre la stessa faccia */
#include "Components/SkeletalMeshComponent.h"

struct FGolaMorphDef { const TCHAR* Nome; float Min; float Max; bool bBipolare; };

static const FGolaMorphDef GMzMorphVolto[] = {
    { TEXT("N_Lunghezza"), -0.6f, 0.7f, true }, { TEXT("N_Larghezza"), -0.5f, 0.7f, true },
    { TEXT("N_Narici"), -0.5f, 0.7f, true },    { TEXT("N_Ponte"), -0.5f, 0.6f, true },
    { TEXT("N_Sporgenza"), -0.5f, 0.6f, true }, { TEXT("N_Gobba"), -0.4f, 0.9f, true },
    { TEXT("N_Punta"), -0.6f, 0.5f, true },     { TEXT("N_PuntaLarga"), -0.5f, 0.8f, true },
    { TEXT("N_Volume"), -0.5f, 0.7f, true },    { TEXT("N_Ali"), -0.4f, 0.6f, true },
    { TEXT("B_Larghezza"), -0.5f, 0.6f, true }, { TEXT("B_LabbroSup"), -0.6f, 0.6f, true },
    { TEXT("B_LabbroInf"), -0.6f, 0.6f, true }, { TEXT("B_Sporgenza"), -0.5f, 0.5f, true },
    { TEXT("B_Angoli"), -0.6f, 0.4f, true },    { TEXT("B_ArcoCupido"), -0.5f, 0.6f, true },
    { TEXT("B_Filtro"), -0.5f, 0.5f, true },
    { TEXT("M_Mascella"), -0.5f, 0.7f, true },  { TEXT("M_AngoloMascella"), -0.5f, 0.5f, true },
    { TEXT("M_Sporgenza"), -0.6f, 0.6f, true }, { TEXT("M_Altezza"), -0.5f, 0.6f, true },
    { TEXT("M_Larghezza"), -0.5f, 0.6f, true }, { TEXT("M_Fossetta"), 0.f, 0.7f, false },
    { TEXT("M_Triangolo"), 0.f, 0.6f, false },
    { TEXT("G_Zigomi"), -0.5f, 0.7f, true },    { TEXT("G_ZigomiAltezza"), -0.5f, 0.5f, true },
    { TEXT("G_Volume"), -0.8f, 0.6f, true },    { TEXT("G_Interno"), -0.5f, 0.5f, true },
    { TEXT("O_Dimensione"), -0.5f, 0.4f, true },{ TEXT("O_Distanza"), -0.4f, 0.4f, true },
    { TEXT("O_Altezza"), -0.4f, 0.4f, true },   { TEXT("O_Inclinazione"), -0.5f, 0.5f, true },
    { TEXT("O_Palpebra"), -0.6f, 0.5f, true },  { TEXT("O_Profondita"), -0.5f, 0.4f, true },
    { TEXT("O_Epicanto"), -0.3f, 0.5f, true },  { TEXT("O_Borse"), -0.3f, 0.8f, true },
    { TEXT("S_Altezza"), -0.5f, 0.5f, true },   { TEXT("S_Angolo"), -0.5f, 0.5f, true },
    { TEXT("S_Arcata"), -0.4f, 0.8f, true },    { TEXT("F_Altezza"), -0.5f, 0.5f, true },
    { TEXT("F_Inclinazione"), -0.5f, 0.4f, true }, { TEXT("F_Tempie"), -0.6f, 0.4f, true },
    { TEXT("E_Dimensione"), -0.5f, 0.6f, true },{ TEXT("E_Sventola"), -0.4f, 0.8f, true },
    { TEXT("E_Lobo"), -0.5f, 0.6f, true },      { TEXT("E_Rotazione"), -0.4f, 0.4f, true },
    { TEXT("T_Larghezza"), -0.4f, 0.5f, true }, { TEXT("T_Lunghezza"), -0.4f, 0.5f, true },
    { TEXT("T_Grasso"), -0.7f, 0.7f, true },    { TEXT("T_Eta"), -0.5f, 0.8f, true },
    { TEXT("T_Quadrata"), 0.f, 0.6f, false },   { TEXT("C_DoppioMento"), 0.f, 0.7f, false },
    { TEXT("C_Collo"), -0.4f, 0.6f, true },
    { TEXT("A_Occhio"), 0.f, 0.5f, false },     { TEXT("A_Guancia"), 0.f, 0.5f, false },
    /* E_Punta escluso: intervallo 0 per gli umani */
};

void GolaVoltoDaSeme(USkeletalMeshComponent* Corpo, int32 Seme)
{
    if (!Corpo) return;
    FRandomStream MzRnd(Seme);
    for (const FGolaMorphDef& MzDef : GMzMorphVolto)
    {
        /* campana: media di tre uniformi, quasi tutti al centro dell'intervallo, pochi estremi */
        const float MzT = (MzRnd.FRand() + MzRnd.FRand() + MzRnd.FRand()) / 3.f;
        const float MzPeso = FMath::Lerp(MzDef.Min, MzDef.Max, MzT);
        const FString MzBase(MzDef.Nome);
        if (MzDef.bBipolare)
        {
            Corpo->SetMorphTarget(FName(*(MzBase + TEXT("_neg"))), MzPeso < 0.f ? -MzPeso : 0.f);
        }
        Corpo->SetMorphTarget(FName(*(MzBase + TEXT("_pos"))), MzPeso > 0.f ? MzPeso : 0.f);
    }
}

/* Da chiamare ogni ~0,5 s (timer), non a ogni Tick: morph accesi solo vicino al giocatore */
void GolaVoltoPerDistanza(USkeletalMeshComponent* Corpo, int32 Seme, float DistanzaCm, bool& bVoltoAcceso)
{
    if (!Corpo) return;
    const bool MzVicino = DistanzaCm < 1500.f;   /* 15 m; con isteresi se serve */
    if (MzVicino && !bVoltoAcceso)      { GolaVoltoDaSeme(Corpo, Seme); bVoltoAcceso = true; }
    else if (!MzVicino && bVoltoAcceso) { Corpo->ClearMorphTargets();  bVoltoAcceso = false; }
}
```

- Il seme si salva con l'NPC (cittadino della città o del borgo). Per le famiglie: `Seme = SemeFamiglia * 131 + Indice`, oppure stessa tabella con intervalli dimezzati attorno ai valori della famiglia.
- Regole di coerenza da aggiungere: per esempio `B_Angoli` verso il basso e `O_Borse` più forti nei poveri della Gola, `T_Eta` legato all'età del tipo di corpo.
- Con `SetLeaderPoseComponent` i morph vanno messi sul componente che ha la mesh col viso. Qui corpo e testa sono nella stessa mesh, quindi il problema non c'è.
- L'anteprima di Blender usa la stessa formula (centro dell'intervallo + campana). Attenzione: con un intervallo asimmetrico la media non è 0 ma il centro dell'intervallo (es. `N_Gobba` -0,4..0,9 → in media un naso un po' aquilino). È voluto, ma si può cambiare.

## Cose da verificare alla prima esecuzione (non ho potuto lanciare Blender)

1. **Installazione dell'estensione in background**: `blender --command extension install-file -r user_default <zip>` (nel .bat) e, in alternativa, `bpy.ops.extensions.package_install_files(filepath, repo="user_default")` (nello script). Va verificato che il modulo diventi `bl_ext.user_default.mpfb` (lo script lo cerca per suffisso `.mpfb`) e che `addon_utils.enable` funzioni anche con `--factory-startup`.
2. **`BLENDER_USER_RESOURCES`** in Blender 5.3: deve spostare le estensioni su D:. Lo script stampa la cartella delle estensioni e avvisa se i dati finiscono su C:.
3. **Preferenza `mpfb_user_data` + `LocationService.__init__()` rifatto a mano**: il sorgente lo permette (il costruttore rilegge la preferenza), ma qualche servizio potrebbe aver già salvato i vecchi percorsi. Se gli asset non si trovano, il ripiego è mettere `mpfb_data\data` come `mpfb_second_root`.
4. **Nomi degli asset** nei pacchetti (pelli, capelli, vestiti): non ho potuto leggerli, perché `makehuman_system_assets_cc0.zip` era ancora in scaricamento e gli altri pacchetti mancavano. La scelta va per parole chiave (`female`/`male`, `young`/`middleage`/`old`, `caucasian`/`african`/`asian`, `long`/`short`, `brown`/`blue`…) e ripiega sul caso. Il log elenca gli asset trovati: dopo la prima esecuzione vanno aggiustate le parole chiave.
5. **`O_Inclinazione`** usa `eye-corner2-*`: presumo che `corner2` sia l'angolo esterno dell'occhio. Si vede nell'anteprima con morph a caso, oppure aprendo il .blend (`--keep-blend`).
6. **Verso del personaggio** nell'anteprima: suppongo che guardi verso -Y. Se l'anteprima mostra la nuca, va girata la camera di 180°.
7. **Motore EEVEE** in background: il nome in 5.x dovrebbe essere `BLENDER_EEVEE` (con ripiego su `BLENDER_EEVEE_NEXT` e poi Workbench). EEVEE in `-b` ha bisogno della GPU: con la 1660 Ti dovrebbe andare.
8. **Cancellazione dei vertici con le shape key** (bmesh in Edit Mode): Blender di solito tiene le shape key allineate, ma va controllato che nessun morph risulti "rotto" sul corpo.
9. **FBX**: che le shape key escano con `use_mesh_modifiers=False` (le maschere le togliamo prima), e la scala in UE (vedi sopra). Nei materiali GAMEENGINE va controllato che le texture vengano copiate.
10. **UE**: che i morph con lo stesso nome su corpo, sopracciglia e capelli diventino un solo morph target. Per i morph solo nel LOD0: in UE 5.8 non ho trovato un'opzione "togli i morph da questo LOD" di cui sia sicuro, quindi per ora si usano `ClearMorphTargets()` da lontano (codice sopra) o un LOD generato dopo l'import senza morph; `bDisableMorphTarget` sul componente è da verificare.

## Rischi e domande aperte

- **Licenze:** i pacchetti hanno nomi `_cc0`, ma conviene comunque aprire il `packs/*.json` di ognuno dopo l'installazione e compilare `Docs/CREDITI_ASSET.txt`.
- **`suits02`** probabilmente contiene abiti moderni (completi): lo script li scarta se riconosce le parole. Mancano ancora i vestiti medievali veri (tunica, mantello, grembiule): vanno fatti come `.mhclo` (piano, §5).
- **Corpo nudo:** se non c'è un vestito adatto, l'anteprima mostra il corpo MakeHuman senza vestiti (senza genitali, ma con il seno nelle donne). Per le foto di prova di Brendon conviene avere almeno una tunica prima di generare la folla.
- **Peso dell'FBX:** il corpo intero ha ~13k vertici, e con i capelli si arriva a 20-30k. Per la folla serve il proxy a bassa risoluzione: si può aggiungere `info["proxy"]` e trasferire i morph come per le altre parti (non fatto).
- **Domanda per Brendon:** vanno bene i 6 tipi (adulti, anziani, ragazzi, uomo/donna) per il primo giro, o ne vuole altri (bambini, nani della Gola, gente deformata dalla fame)?
