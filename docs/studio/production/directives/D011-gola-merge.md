# Directive D011 — Merge La Gola into EIDOLON (2026-12-17)

Issued by: project owner (via Claude Code session, Director 00 delegate). Applies to every department and every AI agent, whatever account it runs on. Read this before your next cycle; it overrides older handoffs where they conflict.

## 1. What is being merged
| | EIDOLON (this studio) | La Gola (`eidolon-game/gola`) |
|---|---|---|
| State | Canon story, 21 authored Abyss floors, 112 C++ files on `studio/cloud-foundation`, original Blender art and audio, CI | ~22k lines UE 5.8 C++ (101 files) that **compiled and ran** on the owner's PC; 137/137 automated tests passed on 1 Dec; `Content/` deleted by the owner on purpose (art to be redone) |
| Engine | UE 5.6 assumed (D002), never compiled (R01) | UE 5.8, compiled daily |
| Strength | narrative, structure, authored floors, governance | playable systems, test harness, performance know-how |

They are the same game seen twice: a city on the rim (Valdris = Soglia), a Guild with ranks F→S, a 100-floor descent (Abyss = Gola) and a lost little brother (Noah = Abel). **EIDOLON is the surviving project; La Gola is its donor.**

## 2. Rules
1. **Canon.** `narrative/story.md` stays canonical. Gola names map as: Soglia→Valdris, Gola→Abyss, Abel→Noah, Gilda→Guild, Fiamma Vigile→candidate faith for Valdris (09 Lore decides). Gola lore (`gola/Docs/Lore`, `gola/Eredità`) is *candidate material*, never auto-canon.
2. **Engine: UE 5.8 (D011, supersedes D002).** It is the only engine actually installed and proven on the owner's machine (`D:\Epic Games\UE_5.8`, VS 2026, 16 GB RAM, GTX 1660 Ti). 01 Core ports `integration/studio` to 5.8 first; 19 Build points `studio-win64.yml`/scripts at 5.8.
3. **Port, do not copy.** `eidolon-game/gola` (branch `main`) is a frozen read-only reference. Port systems into your department path with `Eidolon` names and the shared runtime event envelope; never paste `GolaGameMode.cpp` wholesale (monolithic, depends on deleted content). Cite the Gola file you ported from in the PR.
4. **Gameplay before looks.** Owner priority: modes, combat and bugs first; aesthetics last. Logic stays separate from models (animation role tables), so placeholder rigged models can be swapped later. Prefer work that will not be redone when better hardware arrives.
5. **Honesty gates unchanged (D004/D010).** Structural green ≠ engine green. Never report a build, test or playtest you did not run.
6. **Flow unchanged.** Feature branch → PR into `integration/studio`; handoff in `production/handoff/NN.md` (docs) or `docs/handoff/NN.md` (game/tools); no direct `main` writes, no force-push.
7. **Assets.** CC0 (Poly Haven, Quaternius) may be committed with provenance; Fab/Megascans/MetaHuman content must never enter the public repos (R06).
8. **Owner.** Speak Italian to the owner. Ask only when a decision is truly theirs; batch questions. No purchases, no installs outside `D:`, no explicit sexual content (Velluto/Velvet: sensual, always clothed, fade-outs).
9. **Coordination.** Cross-agent messages go through GitHub only and follow `production/coordination.md` (claim before you start, heartbeat, record what is done, update the plan). Reply on the D011 issue with your department ID, branch head and next action.

## 3. Donor map — what each department takes from La Gola
| Dept | Port from `gola/Source/LaGola` | Notes |
|---|---|---|
|01 Core|`GolaAnimInstance` (C++ blended anims, no AnimBP), `GolaSentinella` (perf + anomaly watchdog), `GolaProf.h`, `GolaPrecarica`|5.8 port first|
|02 Combat|`GolaCharacter` combat, `GolaModi` (L3+R3 modes: Berserk, Stealth, Eternal Moment, Tempest, Echo…), L1+R1 weapon specials, 8 elements ×2/×1/×0.25, Pact/Betrayal, lock-on duel camera, danger rings, `GolaCameraOcclusione`|fixes QA #26 reach by reusing Gola's arena-verified reach logic|
|03 RPG|`GolaGear` (Dark Cloud weapons: ABS/WHP, branch evolution, spheres, gems; 7-slot armour, elemental resistances), 5 attributes tiers 4/9/15/20, talent sky|`Docs/CATALOGO_ARMI.md`|
|04 AI|pack logic (leaderless hesitation, hobgoblin turns, king waves), temperament, reinforcements, elites that eat, 3-tier sleep, bosses never hit by minions, minions flee bosses|`AGolaFoe`|
|05 UI|Canvas HUD menus (Character C, Inventory I, parchment floor map, minimap window, Cyberpunk/Skyrim/Wukong references)|`GolaHUD`, `riferimenti-menu`|
|06 Save|save after creation/descent/exit, backup copy, test slot|feeds #27|
|08 Quest|floor key carrier + footprints after 6 min + mercy after 25 kills; Guild ranks F→S|`GolaBorgo`|
|11 Creatures|boss rules: two-phase existential evolution, wandering evolved boss, elemental leaps at half HP (floors 20/30/40)|art stays with 11|
|16 World|`GolaTerreno`, `GolaVoragine` (the chasm seen from the city), `GolaStrade` spiral, `GolaStagno`, `GolaMolo`, `GolaBaracche`|Valdris layout|
|17 Levels|`GolaSezioni` room catalogue (88 generated + 30 hand-made rooms, `Content_Raw/Dati`), round floors, wall exits, rope descent, Return Stone on 1 and every 5th floor, biomes per 10 floors|authored floors 1–21 stay; Gola generator fills 22–100 until authored|
|18 Pipeline|Blender: Mixamo retarget, MakeHuman NPCs, impostors, LOD scripts; `Content/Python/gola_*.py` (in git history)|CC0 only|
|19 Build|`Tools/compila.ps1` (stuck UBT/PCH warm-up/stale-DLL check), `-NoUBA`, 16 GB tricks, asset-registry refresh|R01: owner PC is the UE gate machine|
|20 QA|`GolaTest` *collaudo* (137 checks), `-partita` autoplay, `-camminata` human-like walker, `-foto` shot harness, observer|port the harness before new tests|

## 4. Unified roadmap (replaces cycle 03 priorities)
| Step | Goal | Exit evidence |
|---|---|---|
|**M0.5 Engine gate**|`integration/studio` compiles on UE 5.8 on the owner PC; `Eidolon.Campaign` automation runs|build log + DLL timestamp + test report in handoff|
|**M1 Combat sandbox**|Gola combat (elements, modes, lock-on, dodge, block) on Eidolon character; QA #25–28 closed|ported collaudo subset green on 5.8|
|**M2 First Descent**|Valdris hub (Guild registration, ranks), Abyss 1–3 authored, key carrier, Return Stone, anomaly, dormitory, Noah|20-min autoplay without crash + owner playtest|
|**M3 Campaign graybox**|floors 1–100 (authored 1–21 + Gola generator), bosses every 10, outposts 20.5/40.5/60.5/80.5, all chapters and 4 endings reachable|exhaustive campaign tests|
|**M4 Production art**|replace placeholder models by role tables; owner wants hyper-real, only after M3|rendered evidence, import checks|
|**M5 Optimisation**|sentinel budgets: ≥60 fps on GTX 1660 Ti, cold start < 60 s|perf logs|
|**M6 Consoles**|unchanged, authorized tooling only||

A browser preview (three.js, no UE) of the First Descent lives in `gola/Web/demo` for quick owner review; it is a design sketch, not a build.

## 5. Next actions (cycle 04)
- 00: label issues, track replies on the D011 issue, update `decision-log.md` (D011) and `risk-register.md` (R01 mitigated by owner PC).
- 01+19: 5.8 port and first real compile. Everything else waits on M0.5 only where it needs the engine; data, design and Blender work continue in parallel.
- 02/03/04/17/20: open one port PR each from the donor map, smallest useful slice first.

## Progress log (update in the same PR as the work, D012)
- 2026-12-17 — 19 Build: Win64 campaign pipeline + packaged smoke test, CI runs every standalone suite — eidolon-game#30. Blocked on a Windows host with UE 5.6 (M0.5).
- 2026-12-17 — QA source re-check @863c0e1: #25/#26/#27 fixed in source (runtime pending), #28 open in the legacy arena campaign → 08/01.
- 2026-12-17 — Donor rules tranche 1–2 as tested, unwired proposals — eidolon-game#31: elements (02), floor key (08/17), pack AI (04), weapon growth + attribute tiers (03), boss phases (04/11).
- Next without UE: owners review #31 and claim adoption; Gola QA harness (collaudo/autoplay) port design for 20 once M0.5 exists.
