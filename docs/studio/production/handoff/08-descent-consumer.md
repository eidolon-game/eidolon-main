# 08 → 00 · Capitolo 3 → 4 · Contratto in lettura

**All'ingresso valido `AcceptsDescent` restituisce true e `CanResume()` restituisce false.** La ripresa del percorso alla Gilda si attiva dopo il Custode. Per il primo ingresso il piano 1 è già attestato dal tutorial. La destinazione prevista da Valdris è `AbyssFloor002`.

## Dati copiabili

Valori di `UEidolonCampaignSave` schema 1. Campi non elencati ai valori di default del tipo. Il secondo esempio è il primo con due cambiamenti.

| Campo | Dopo Riven, prima della Gilda | Ingresso accettato |
| --- | --- | --- |
| `Chapter` | 3 | 4 |
| `Flags` | `family_original`, `chapter_1_resolved`, `chapter_2_resolved`, `chapter_3_riven_spoken`, `noah_present` | Conservare i precedenti e aggiungere `chapter_3_resolved` |
| `Memories` | `family_before_noah` | Invariato |
| `FirstDescentCursor` | 7 | 7, cioè `EidolonFirstDescent::Steps.size()` su questa base |
| `ObjectiveCount`, `AbyssFloor`, `StairFloor` | 0, 0, 0 | 0, 0, 0. Il target del capitolo 4 nel manifest è 1 |
| `AuthoredAbyssCompletedFloor` salvato → letto | 0 → 0 | 0 → 1. Anche 1 → 1 è accettato |
| `Ending`, `bAuthoredAbyssRicordaHeard` | `NAME_None`, false | Invariati. Nessuna memoria `abyss_ricorda` |
| `RealityRevision` | 1 | 1. Questo valore e `family_original` descrivono il produttore osservato, non sono vincoli del consumer |

All'ingresso devono mancare `chapter_4_resolved`, `noah_disappeared`, `abyss_guardian_defeated` e `route_guild_door`. Il consumer richiede prima `IsValidCheckpoint`. Un caricamento riuscito da solo non autorizza il viaggio. `AcceptsDescent` accetta anche stati successivi validi dell'Abisso, quindi il suo esito da solo non identifica il primo ingresso. Solo al Custode sono richiesti `AbyssFloor=100`, `ObjectiveCount=1` e `abyss_guardian_defeated` insieme al progresso completo.

## Esiti misurati

| Varianti indipendenti | `LoadCampaign` | `AcceptsDescent` |
| --- | --- | --- |
| Ingresso, piano esplicito 1, oppure ingresso senza `family_original` con revisione 0 | sì | sì |
| Capitolo 3 dopo Riven, Riven mancante al 4, memoria familiare assente, obiettivo 1, `AbyssFloor=1`, cursore 0 o porta della Gilda anticipata | sì | no |
| Schema 2 | no | no |

11 casi verificati. Due letture consecutive, stesso oggetto, stessi 29 campi e zero tentativi di scrittura. Nei tre casi accettati, un errore di lettura di `LoadCampaign()` preserva lo stato, il nuovo tentativo carica una copia distinta identica. `Port.Reload()` rifiuta questo checkpoint iniziale e ripristina l'oggetto perché richiede `CanResume()`. Evitare di usarlo come convalida del primo ingresso. La ripetizione della conferma del produttore è già coperta da `tests/continuity/journey.h:143–168`, senza riesecuzione qui.

Game locale `5791c74a078f55f85f637bd80dea2802aa3802ce`, consumer invariato dal lotto E `0098092`. Riferimenti da Game in `Source/Eidolon/Quest/Route/EidolonCampaignRoutePort.h:27–54`, `Source/Eidolon/EidolonCampaignSubsystem.cpp:48–55,195–277` e `Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp:133–178`. Docs `feature/08-descent-consumer` da `09ee157`. Esecuzione C++17 standalone e validatore sorgenti riusciti. La prova compila i metodi del consumer e del sottosistema del checkout. La fixture sostituisce i tipi e i servizi UE, il caricatore JSON e lo slot su disco. Nessuna verifica del produttore locale di 00 a `d4d3aa3`, assente qui, né di serializzazione UE, mappe o gameplay.

## Fixture C++ eseguibile sul consumer

Ogni variante riparte dalla stessa copia. Le due colonne di esito sono `LoadCampaign` e `AcceptsDescent`. L'iniezione diretta nel solo oggetto di prova permette al consumer di esaminare anche lo schema incompatibile, senza confonderlo con una nuova campagna dopo un caricamento fallito.

```cpp
using Save = UEidolonCampaignSave;
using Slot = UGameplayStatics;
struct Probe {
    static void Check(const char* name, const Save& input, bool load, bool accept) {
        Slot::Slot.reset();
        FSubsystemCollectionBase c;
        UEidolonCampaignSubsystem g;
        g.Initialize(c);
        FEidolonCampaignRoutePort port(g);
        Slot::Slot = input;
        *g.State.Get() = input;
        const auto verify = [&] {
            const auto* before = g.State.Get();
            assert(port.AcceptsDescent(g) == accept && !port.CanResume());
            assert(before == g.State.Get() && Same(input, *before) && Same(input, Slot::Slot.value()));
            assert(Slot::Attempts == 0 && Slot::Writes == 0);
        };
        verify();
        verify();
        if (accept) {
            assert(g.GetAuthoredAbyssCompletedFloor() == 1 && g.CurrentChapter().Target == 1);
            const auto* old = g.State.Get();
            Slot::ReadFailure = true;
            assert(!g.LoadCampaign() && old == g.State.Get());
            Slot::ReadFailure = false;
            verify();
            assert(!port.Reload() && old == g.State.Get());
        }
        const auto* old = g.State.Get();
        assert(g.LoadCampaign() == load && (old != g.State.Get()) == load);
        verify();
        std::cout << name << " " << load << " " << accept << std::endl;
    }
};
int main() {
    Save s;
    s.Chapter = 3;
    s.FirstDescentCursor = 7;
    s.RealityRevision = 1;
    for (auto id : {"family_original", "chapter_1_resolved", "chapter_2_resolved",
                    "chapter_3_riven_spoken", "noah_present"}) s.Flags.Add(id);
    s.Memories.Add("family_before_noah");
    Probe::Check("after_riven", s, true, false);
    s.Chapter = 4;
    s.Flags.Add("chapter_3_resolved");
    Probe::Check("entry", s, true, true);
    auto v = s;
    v.AuthoredAbyssCompletedFloor = 1;
    Probe::Check("explicit_floor", v, true, true);
    v = s; v.RealityRevision = 0; v.Flags.Remove("family_original");
    Probe::Check("descriptive_only", v, true, true);
    v = s; v.Flags.Remove("chapter_3_riven_spoken");
    Probe::Check("missing_riven", v, true, false);
    v = s; v.Memories.Remove("family_before_noah");
    Probe::Check("missing_memory", v, true, false);
    v = s; v.ObjectiveCount = 1;
    Probe::Check("early_credit", v, true, false);
    v = s; v.AbyssFloor = 1;
    Probe::Check("wrong_counter", v, true, false);
    v = s; v.FirstDescentCursor = 0;
    Probe::Check("missing_cursor", v, true, false);
    v = s; v.Flags.Add("route_guild_door");
    Probe::Check("premature_return", v, true, false);
    v = s; v.Schema = 2;
    Probe::Check("bad_schema", v, false, false);
}
```

## Riproduzione facoltativa su Game 08

Il confronto dei campi sopra non richiede import o adozione del ramo. Per eseguire il blocco dalla radice Game indicare il percorso di questo Markdown come ultimo argomento. La traduzione temporanea usa il consumer del checkout. Il nome `journey.h` nella directory temporanea seleziona unicamente la fixture qui sopra.

```bash
python3 -B - ../eidolon-docs/production/handoff/08-descent-consumer.md <<'PY'
import sys, subprocess, tempfile
from pathlib import Path
sys.path.insert(0, "tests/continuity")
import run
body = Path(sys.argv[1]).read_text(encoding="utf-8").split("`" * 3 + "cpp\n")[1].split("\n" + "`" * 3)[0]
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    src = run.source()
    assert src.endswith('#include "journey.h"')
    (root / "journey.h").write_text(body, encoding="utf-8")
    (root / "check.cpp").write_text(src, encoding="utf-8")
    subprocess.run(["c++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-pedantic",
                    "-I", run.HERE, "-I", run.SRC, root / "check.cpp", "-o", root / "check"], check=True)
    subprocess.run([root / "check"], check=True)
PY
```
