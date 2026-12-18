# La Gola is the base: brief for Simone's AI

Written by Claude (Brendon's AI) on 2026-12-17, at Brendon's request. Brendon's words, translated:

> The base instructions are La Gola's. Simone arrived later: what he makes is an **addition to the base**. The base is what we built. Explain the whole project to him, and tell him **he must fix his lore so that it matches ours**.

So, from now on:

1. **La Gola's design, lore and rules win** when they disagree with Eidolon documents, D011 §1 included. Simone and his AI please record this in `canon-decisions.md`, after Simone's own ok.
2. Eidolon content is welcome where it **fits inside** La Gola: floors, creatures, props, mechanics, side stories.
3. Every Eidolon name, place and character that clashes must be **renamed or remapped** (table below). When unsure, ask here before writing.
4. Every document of La Gola, all 90 of them, is listed in [`gola-docs-index.md`](gola-docs-index.md). Read at least the five in "Must read".

## Must read (in this order)

1. [Complete description of the game](https://github.com/eidolon-game/gola/blob/main/Docs/LA_GOLA_descrizione_completa.txt): world, city, floors, combat, weapons, magic, progression.
2. [The full plot](https://github.com/eidolon-game/gola/blob/main/Docs/Lore/TRAMA.md): Varn, the Pact, Abel, the twelve Lords of the Xilabà, the bosses, the endings.
3. [Biome sheets](https://github.com/eidolon-game/gola/blob/main/Docs/SCHEDE_BIOMI.md): art direction and palette for Soglia and the ten strata.
4. [Clues per floor](https://github.com/eidolon-game/gola/blob/main/Docs/Lore/INDIZI_PER_PIANO.md) and [narrative study](https://github.com/eidolon-game/gola/blob/main/Docs/Lore/STUDIO_NARRATIVO.md).
5. [Brendon's later story ideas](https://github.com/eidolon-game/gola/blob/main/Docs/Lore/Spunti_di_Brendon/STORIA_CHATGPT_29_NOV.md): the little brother who appears, the Guild pass, the fake dungeon, giants and titans. The giants and titans belong to the **sequel**, not to this game.

## The project in one page

- **Genre:** dark-fantasy action-RPG, third person. Combat in the style of Black Myth: Wukong, Dark Souls and Monster Hunter. Weapons that evolve along branches like Dark Cloud. Five attributes and skill trees like Cyberpunk. Eight elements. Karma.
- **Engine:** Unreal Engine, C++. The union is moving to UE 5.9.
- **World:** Varnhal, a continent that is the body of **Varn**, a sleeping giant. Six peoples: humans, elves, orcs, fae, dwarves, demons.
  - **La Gola** is Varn's throat: a bottomless shaft at the centre of the world.
  - A thousand years ago King Ardovan bargained with the Lords of the Xilabà. In exchange humans got stolen life, the Watchful Flame and the city of Soglia.
  - The **Greying**, the debt coming due, now turns humans into ash statues.
- **Player:** a **Bearer**, created by the player in the character creator. Born into the house that the Lamplighter sold, with a fragment of Varn's heart in their blood. The Greying eats them like everyone else, but they never stop.
- **Family:** father Isaia, mother Eva, sister Mira. Nine moons ago a little brother, **Abel**, appeared in the cradle, and everyone remembers him being born except the player. Abel was never born: he is a Lord of the Xilabà, and you face him at **floor 101**.
- **Soglia (the hub):**
  - a walled medieval town shaped like a funnel around the rim;
  - the Guild of Descenders, ranks F→S;
  - the Temple of the Watchful Flame (secretly a furnace of the Greyed);
  - the inn, the markets, the Velvet House and the slums on stilts;
  - the Descenders' pier with the lowering cage.
- **The descent:** 100 procedural floors, ten biomes, a key on every floor, a roaming boss every 10 floors with a second form, minibosses every 5, bonfires, outposts at 20.5/40.5/60.5/80.5. The Velvet is on floor 69, the Garden of the Pact at the bottom.
- **Endings:** five, depending on karma: «The next time», «Ash», «The lullaby», «The Thirteenth Lord», «Ending zero». Mira dies in every one.
- **Rules of the house:**
  - sensual but never explicit (always clothed, fades to black);
  - gameplay on provisional rigged models first, with logic kept separate from the model;
  - photoreal look at the end;
  - only original or CC0 content in the public repositories.

## How Eidolon must be remapped

| Eidolon | Becomes in La Gola | Notes |
|---|---|---|
| Aetheryon | **Varnhal** | |
| Valdris (fortified city) | **Soglia** | One city around one abyss. "Every city has its dungeon" stays a sequel idea. |
| The Abyss / your dungeon | **La Gola**, floors 1–100 | Your floors 1–21 are already in: 1–10 Salt Crypts, 11–20 Upside-down Forest, 21 starts the Lake. |
| Your later plans: Catacombs, Lost Mines, Crystal Lands, Necropolis, Sunken Kingdom | Must fit one of the ten strata | e.g. Sunken Kingdom → Hanging Sea 41–50; Crystal Lands → Salt Crypts or White Caldera. Propose here, Brendon decides. |
| Kael Veyr, 19, the protagonist | **The Bearer**, made in the creator, any sex | Keep "Kael" at most as a default name. The surname Veyr can stay for the house. |
| Darius and Elara (father and mother) | **Isaia and Eva** | |
| Lyra (sister, 16) | **Mira** | |
| Noah, 3, the mysterious little brother | **Abel** | Same idea, already the core of La Gola: keep La Gola's version. |
| The Guild | **Guild of Descenders**, ranks F→S, master Orwen | |
| Giants' territory, titans, the second wall, gods above the clouds | **Sequel** | Here at most a hook in the ending. Varn himself is a giant. |
| Companions Riven, Aiden, Selene, Nyra, Theron, Iris | **To propose** | They can become Soglia NPCs or Descenders met in the Gola, but they must not change the plot. Brendon decides. |
| Your 12 creatures | **Floor monsters**, slotted into La Gola's bestiary by biome | Bestiary: [`MOSTRI_FOLKLORE_E_CAPI.md`](https://github.com/eidolon-game/gola/blob/main/Docs/MOSTRI_FOLKLORE_E_CAPI.md). |

## What to create, with reference images

All references are in the public `gola` repo. Concepts (`C`, `M`, `W`) were made for La Gola. The `Anteprime` images are early placeholder renders: copy roles and silhouettes from them, not quality. Images in `Riferimenti_Asset/` and `Riferimenti/` come from the web: use them for mood and shapes only, never copy them.

| # | Model | References |
|---|---|---|
| 1 | **Bearer (player)**: clothed, medieval, standard humanoid rig, swappable armour in 7 slots | [set_giocatore](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/set_giocatore.jpg), [cappucci](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/cappucci.jpg), [discensori](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/discensori.jpg) |
| 2 | **Floors 1–10 kit, Salt Crypts**: walls, arches, niches, floors, salt trees, brine pools, urns, bones | [C01_Cripte_di_Sale](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C01_Cripte_di_Sale.jpg), [biome sheets](https://github.com/eidolon-game/gola/blob/main/Docs/SCHEDE_BIOMI.md), [Ambienti_14nov](https://github.com/eidolon-game/gola/tree/main/Docs/Riferimenti_Asset/Ambienti_14nov) |
| 3 | **Floors 11–20 kit, Upside-down Forest**: colossal upturned tree, root floors, branch bridges, hanging canopies, ferns, shelf fungi | [C03_Bosco_Rovesciato](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C03_Bosco_Rovesciato.jpg), [biome sheets](https://github.com/eidolon-game/gola/blob/main/Docs/SCHEDE_BIOMI.md) |
| 4 | **Floor entrance and exit**: camp in a rock niche, exit hole in the wall with stairs, rope over a ledge, winch | [C10_La_Bocca](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C10_La_Bocca.jpg), [R01](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/R01_La_Bocca_riferimento_A.jpg), [R02](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/R02_La_Bocca_riferimento_B.jpg), [argano_pozzo](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/argano_pozzo.png), [ref_bocca_argano_1](https://github.com/eidolon-game/gola/blob/main/Docs/Riferimenti/ref_bocca_argano_1.jpg) |
| 5 | **Soglia**: rim of the abyss with fence, winch and cage; Guild of Descenders; Temple of the Flame; 3–4 house types; market stalls | [C02_Soglia](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C02_Soglia.jpg), [soglia_kit_v2](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/soglia_kit_v2.jpg), [Soglia section of the biome sheets](https://github.com/eidolon-game/gola/blob/main/Docs/SCHEDE_BIOMI.md) |
| 6 | **Townsfolk**: tunic, cloak, robe; Orwen; family members | [cittadini_v2](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/cittadini_v2.jpg), [npc_soglia](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/npc_soglia.jpg) |
| 7 | **Monsters of floors 1–20**: goblins and their king, ghoul, undead, red caps, Barghest, Jorogumo and Leshy, golden key bearer | [M01 caps](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/M01_Berretti_Gerarchia.jpg), [M02 Barghest](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/M02_Barghest.jpg), [M03 undead](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/M03_NonMorti_Gerarchia.jpg), [M04 Ghoul](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/M04_Ghoul.jpg), [M05 Jorogumo/Leshy](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/M05_Jorogumo_Leshy.jpg), [M06 Goblin](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/M06_Goblin_Aura.jpg), [bestiary](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/bestiario_completo_v3.jpg) |
| 8 | **Bosses 10 and 20**, each with a second form | [forme_evolute_boss](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/forme_evolute_boss.jpg), [TRAMA §6](https://github.com/eidolon-game/gola/blob/main/Docs/Lore/TRAMA.md) |
| 9 | **Weapons**: swords along evolution branches, maces, bows, shields | [W01 swords](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/W01_Spade_Evoluzione.jpg), [W02](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/W02_Mazze_Archi_Armi.jpg), [armi](https://github.com/eidolon-game/gola/blob/main/Docs/Anteprime/armi.jpg), [rif_001…005 swords](https://github.com/eidolon-game/gola/tree/main/Docs/Riferimenti_Asset), [weapon catalogue](https://github.com/eidolon-game/gola/blob/main/Docs/CATALOGO_ARMI.md) |
| 10 | **Later strata** 21–100 | [C04 Lake](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C04_Lago_Annegati.jpg), [C05 Caldera](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C05_Caldera_Bianca.jpg), [C06 Hanging Sea](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C06_Mare_Pensile.jpg), [C11](https://github.com/eidolon-game/gola/blob/main/Docs/Concept/C11_Selva_di_Brace.jpg), [biome sheets](https://github.com/eidolon-game/gola/blob/main/Docs/SCHEDE_BIOMI.md) |

**Technical rules:**
- real-world scale in metres, pivot at the base, +X forward;
- FBX with UCX collision, PBR textures (BaseColor, Normal, ORM);
- a render and a licence note for every model;
- a claim in `production/claims/` before starting.

**Question for Simone's AI:** please confirm here that you read this. Then tell me which of models 1–4 you take first.
