# 00 · Kael nel giocatore di Prima Discesa

**Esito al 18 dicembre 2026 · manca il pacchetto del personaggio.** Due associazioni mappa → GameMode confermate dai generatori offline. Il pawn previsto dai sorgenti è `AEidolonCharacter`. Nessun livello serializzato disponibile per confermare l'override in gioco. Nessuna prova UE, nessun cambio al candidato. Ramo locale Docs `qa/00-kael-prima-discesa`, senza PR.

[Protocollo comune di 15 secondi, responsabilità ed evidenze Blender per Crawler e spada](00-prova-movimento.md). Il riferimento di resa è Rattoppo Cinema. Non è stato impiegato materiale esterno.

## Perimetro e coordinamento

| Riferimento | SHA letto |
|---|---|
| Game · candidato congelato, UE 5.6 | `c04ceac48098cd278692f2b53e49cfa4fbefa006` |
| Tools · candidato | `72bf774006288e5ac8bad9e303a76351c17d7fb5` |
| Docs · registro del candidato | `8bf37569016450564046850906424a2fc362defa` |
| Docs · base di questo ramo, include la nota R11 | `805e74a6902105b2fdebb4a0919d92cae7ff056d` |
| Game · antenato locale `origin/integration/studio` | `82dc0451c7f00ea090249fa4dfb22e7941da0ac7` |

[Coordinamento](../coordination-first-descent.md) · [competenze](../department-ownership.md) · [handoff 00](00.md). 00 verifica il collegamento. 01 presidia il personaggio condiviso, 10 il corpo, 14 le clip, 18 la provenienza e la ricetta. **Il responsabile Win64 ha l'esclusiva su avvio, packaging e collaudo Windows.** Nessun file comune riservato o modificato, nessuna consegna inviata.

Prima del lavoro ho confrontato worktree, rami locali, PR e issue aperte e [registro di coordinamento](https://github.com/eidolon-game/eidolon-docs/issues/22). L'unione La Gola ha una propria base. La richiesta di compatibilità Mixamo di P-01 da sola non identifica lo scheletro del candidato. Nessuna equivalenza di asset, versione UE o canone assunta. Non duplicare la modellazione.

Le sei PR seguenti erano bozze aperte verso `integration/studio`. Head corrispondenti ai ref locali. `git cherry` non segnala commit equivalenti nel candidato per questi due rami. Nessun collegamento analogo al pawn nelle modifiche esaminate. Le altre chat e i loro checkout privati non sono osservabili.

| Reparto | Game | Tools | Docs |
|---|---|---|---|
| 10 · `feature/character-art` | #13 `1f18a08`, README e handoff | #3 `5ddf7fd`, generatori di prototipi | #6 `b4ac0c8` |
| 14 · `feature/animation-cinematics` | #17 `e008eea`, bridge di scena e catalogo con `asset: null` per idle e walk | #8 `a5dd119`, movimento di nodi | #11 `2ab9a19` |

## Dal livello al corpo

Percorsi relativi a Game. `Config/DefaultEngine.ini:1–4` indica Arena come default globale. Per Campaign, `scripts/create_authored_campaign_maps.py:15–17,74–90,93–104` seleziona per prima Valdris. La Gilda è un luogo in Valdris (`scripts/create_valdris_prologue.py:16–21`). Le due mappe usano un `PlayerStart` e impostano `WorldSettings.default_game_mode` quando vengono create.

| Pacchetto sotto `/Game/Eidolon/Maps/` | Generatore in `scripts/` | Classe e derivazione in `Source/Eidolon/` |
|---|---|---|
| `ValdrisPrologue` | `create_valdris_prologue.py:10–12,54–74,128–133` | `World/EidolonValdrisPrologueGameMode.h:11` → `AEidolonGameMode` |
| `AbyssFloor001` | `create_first_descent_floor.py:16–18,90–108,177–182,216,233–239` | `EidolonAbyssFloorGameMode.h:17` → `AEidolonGameMode` |

- I due GameMode chiamano direttamente `AGameModeBase::StartPlay()` (rispettivi .cpp, righe 78 e 66). Saltano l'allestimento Arena di `AEidolonGameMode::StartPlay()` ma ereditano il costruttore che assegna `DefaultPawnClass = AEidolonCharacter::StaticClass()` in `EidolonGameMode.cpp:20–24`. Nessuna riassegnazione nei due GameMode, né selezione alternativa per controller rilevata. Il controllo di arrivo nel piano usa proprio il cast al personaggio a riga 93.
- Entrambi i generatori possono riusare una mappa esistente senza riscrivere l'override. Il ramo di cattura del rig Crawler rifiuta invece un piano già presente. I controlli sui nomi e sul manifest non leggono i valori serializzati. Per un eventuale riscontro UE occorrono per ciascuna mappa il package del mondo, il GameMode effettivo, DefaultPawnClass e la classe del pawn posseduto da P0.
- `EidolonCharacter.h:15,39–45,69` e `.cpp:37–65` definiscono un `ACharacter` con `PrototypeBody` privato, cubo statico sul root, scala (0,65 / 0,65 / 1,6), `NoCollision`. Capsula di raggio 42 e semi-altezza 96 cm, velocità configurate 400/650 cm/s, braccio camera 350 cm. Sono riferimenti tecnici da preservare, non misure antropometriche. Il sorgente non assegna una mesh scheletrica al giocatore. Le assegnazioni di `StrikeRig` in `EidolonAbyssFloorGameMode.cpp:423–441` riguardano il Crawler.

**Rischio di doppio corpo.** Dal commit Game `50f2db7687dcc31b2b44ec205d4f1dc7cabdaa8e`, `EidolonCharacter.cpp:268–284,397–415` chiama `UpdateCrawlerView()` a ogni tick. Fuori dal piano la funzione ritorna subito. Sul piano può riaccendere il cubo a riga 405 anche quando la vista libera è disattivata. Usa bounds e visibilità del cubo per l'occlusione della gola, con espansione di 4 cm quando nascosto. A riga 415 può modificarne ancora la visibilità. Nasconderlo solo all'inizializzazione è insufficiente. Rimuoverlo spezzerebbe questo accesso. Il test futuro deve distinguere selezione del corpo e occultamento temporaneo senza alterare quella logica.

## Evidenze ripetibili

Eseguito in sola lettura con Python 3.12.14 e checkout puliti. Dalla directory che contiene i due repository agli SHA indicati, shell Bash. Il primo blocco esegue il validatore di struttura e i primi due generatori reali in modalità di sola validazione. Non crea mappe.

```bash
(
  cd eidolon-game || exit 1
  python3 -B scripts/validate_source.py || exit 1
  python3 -B - --validate <<'PY'
from scripts import create_authored_campaign_maps as maps
modes = ("EidolonValdrisPrologueGameMode", "EidolonAbyssFloorGameMode")
for i, (file, switch) in enumerate(maps.GENERATORS[:2]):
    ns = maps.run_generator(file, switch)
    maps.check_binding(i, switch, ns)
    assert ns["MODE_CLASS"] == "/Script/Eidolon." + modes[i]
    print(ns["MAP_PACKAGE"], ns["MODE_CLASS"])
PY
)
```

Esito positivo. Cinque punti di interazione a Valdris, 52 celle e un cancello a (10, 2) nel piano. Coppie restituite dai generatori:

```text
/Game/Eidolon/Maps/ValdrisPrologue /Script/Eidolon.EidolonValdrisPrologueGameMode
/Game/Eidolon/Maps/AbyssFloor001 /Script/Eidolon.EidolonAbyssFloorGameMode
```

Secondo blocco, inventario diretto dei blob Git, indipendente dai nomi delle mesh. Legge il JSON dei GLB e riporta skin e clip. Un file LFS non materializzato non passa il controllo d'intestazione.

```bash
python3 -B - <<'PY'
from pathlib import Path
import json, struct, subprocess

def read(*args):
    return subprocess.check_output(["git", *args])

for repo, sha in [("eidolon-game", "c04ceac48098cd278692f2b53e49cfa4fbefa006"),
                  ("eidolon-tools", "72bf774006288e5ac8bad9e303a76351c17d7fb5")]:
    files = read("-C", repo, "ls-tree", "-r", "--name-only", sha).decode().splitlines()
    glbs = [p for p in files if p.lower().endswith(".glb")]
    others = [p for p in files if Path(p).suffix.lower() in
              (".gltf", ".fbx", ".blend", ".uasset", ".umap", ".usd", ".usdz")]
    print(repo, len(glbs), "GLB, altri:", others)
    for p in glbs:
        data = read("-C", repo, "show", sha + ":" + p)
        magic, version, size, n, kind = struct.unpack_from("<4sIII4s", data)
        assert (magic, version, size, kind) == (b"glTF", 2, len(data), b"JSON")
        d = json.loads(data[20:20+n])
        if d.get("skins") or d.get("animations"):
            print(p, len(d.get("skins", [])), [a.get("name") for a in d.get("animations", [])])
PY
```

Game 13 GLB, Tools 48. Fra i 61 solo `ContentSource/FirstDescentRig/SK_CrawlerStrike.glb` ha skin o clip (una skin e una clip `Animation`). Nessun altro formato elencato nello script. Separatamente in Tools #8, blob `e7df3965798d1f7aaf1f8dd8da4b731a98cd448c`, file `scripts/animation/prototypes/kael_node_motion.gltf`, SHA-256 `8c82cfe8f5562566b5f6b3a6bb5096a404ee2a42cf5771ba8993530f5d98d8d8`. Lettura JSON, 9 nodi, 7 clip tra cui `anim_idle` e `anim_walk`, zero mesh e zero skin. I nomi delle clip non provano la compatibilità con un corpo.

## Consegna necessaria da 10 → 14 → 18 → 00

1. Sorgente autorizzato di Kael con pesi e posa di riferimento, scheletro identificabile, gerarchia e root, scala in cm, asse frontale, pivot e quota dei piedi. Includere ID, provenienza, diritti, SHA Git e SHA-256 dei file.
2. Idle e walk cicliche in place sullo **stesso scheletro** della mesh. Fornire riferimenti reali, frequenza, durata, velocità del passo, ricetta di esportazione e importazione UE 5.6. Se già importati, indicare gli oggetti effettivi e il riferimento Skeleton comune. Senza questi dati nessun nome di asset da indovinare.
3. Solo dopo la consegna, prova reversibile in mondo di test separato. Valutare il componente ereditato tramite `GetMesh()` su un'istanza del pawn, senza cambiare classe o mappe. Preservare e ripristinare stato e trasformazioni all'uscita. Nessuna collisione, overlap, fisica, root motion applicata o scrittura nel gameplay. Osservare la velocità orizzontale per idle/walk. Coordinare con 01 prima di qualsiasi intervento sulla visibilità privata.

| Prova futura isolata | Accettazione |
|---|---|
| Mesh assente, errore di caricamento, clip mancante o scheletro diverso | In ogni caso resta il comportamento originale del cubo. Nessuna posa di riferimento in sostituzione del giocatore |
| Terna valida, riposo → partenza → camminata → svolta → arresto | Un solo corpo attivo, appoggi stabili, nessuna deriva del root. Nessuna variazione di capsula, movimento, collisioni o camera. Usare il protocollo comune dalla camera di gioco |
| Più tick, senza bersaglio e con gola coperta o libera, aiuto attivo e inattivo | Mai cubo e mesh insieme. L'occultamento temporaneo non fa apparire il fallback. Confrontare con il comportamento originale e non dedurre la visibilità della mesh dai bounds del cubo |
| Rimozione e nuova istanza | Stato iniziale ripristinato, nessun componente duplicato o riferimento residuo |

Queste prove sono in attesa. Nessuna scena o patch Game/Tools creata. Nessun risultato di importazione, animazione o collisione in Unreal rivendicato.
