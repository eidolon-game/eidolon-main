# Eidolon • Obiettivo e avanzamento

**18 dicembre · [Campaign Win64 UE 5.6, obiettivo, riserve, prove e consegna](win64-campaign.md)** · 00 → 19 → 20. Kit Campaign verificato offline, SHA Game c04ceac, Tools 72bf774, Docs 24961c6, QA 341c3e1. [Prova di ripresa standalone](win64-campaign.md#riavvio-standalone-con-le-tracce-development) · [Procedura Win64](qa-campaign/WIN64.md). **Win64 bloccato.** Per compilare e provare il gioco serve un host Windows x64 gratuito e autorizzato con UE 5.6 e GPU.

Obiettivo aperto. Rendere giocabile da inizio a fine l'Action RPG dark fantasy single player in UE 5.6, con una direzione iperrealistica verificata sul gioco, in italiano e inglese. PC Win64 prima, PlayStation e Xbox con accessi autorizzati. Restano 10 atti, 26 capitoli, 100 piani distinti per ciascuno dei due dungeon, quattro finali e il [canone](../narrative/story.md). Il tempo di gioco è una stima. I criteri di chiusura sono [M0–M6](release-criteria.md). Questo registro resta aggiornabile senza la chat.

## Obiettivo di lungo periodo · ciclo di allestimento

Il primo traguardo è una sezione giocabile e collaudata su Windows in UE 5.6, da Valdris fino al ritorno e alla verifica di continuità. Richiede M1 e M2 completi. Subito dopo valgono M3–M6. Vanno conservati i confronti in motore, il profilo misurato e una prova del gioco completo in entrambe le lingue. Il registro di questo file è il riferimento per l'obiettivo. La continuazione automatica del 18 dicembre ha confermato il traguardo Win64. [Indice operativo e conflitti](coordination-first-descent.md).

## Storico · 17 dicembre, ingresso campagna

[Prove e consegna](verification-entry.md) · [Handoff della campagna 08](handoff/08-integration.md) · [Aggiornamento visivo R4](handoff/visual-review-02.md). Game d2def39 e Tools 17c0944 sul ramo locale feature/00-campaign-entry-staging. In sorgente, ripresa controllata dal capitolo 4 e profilo QA isolato. L'elenco attivo resta Valdris più 21 piani. Il rapporto 08 è leggibile, gli archivi 08 e visivi non sono stati installati. Preview UE 5.6 Win64 senza prova di compilazione o di gioco. Obiettivo aperto, M1–M3 da accettare.

## Storico · 17 dicembre, secondo incremento

Ramo locale feature/first-descent-staging. [Prove, commit, build e limiti](verification-staging.md) · [Risposta alla revisione e sei riprese](review-first-descent.md) · [Passaggio alla quarta chat](handoff/campaign-systems.md) · [Candidato originale congelato per 19](handoff/19-win64.md). La sezione seguente conserva la cronologia del primo incremento.

Piazza e imbocchi, rig facoltativo del Crawler, sottotitoli e pausa, camera diagnostica e ricevute checkpoint sono in sorgente. Ultima verifica portabile positiva. Nessuna prova UE. M0 parziale, M1 e M2 aperte. La priorità è il collaudo con accesso a Win64 e UE 5.6 autorizzato. Chat 4 mantiene la campagna oltre il secondo giorno. [Secondo turno della revisione concluso](handoff/visual-review-02.md). Le tre proposte restano in attesa di consegna autorizzata. Il controllo GitHub di #30 conferma che il runner non ha prodotto un binario Windows. Chat 3 detiene il web. L'integrazione del gioco resta locale in attesa di decisione sui delta di reparto. Obiettivo complessivo aperto.

## Stato della precedente consegna al 17 dicembre 2026

- [Audit iniziale](audit-2026-12-17/README.md) registrato in docs `6df651c`. Ramo locale comune `feature/first-descent-validation`. Nessuna promozione.
- Build 19 e QA 20, game `15796e9`. Il comando `python3 -B scripts/verify_portable.py` dalla radice game esegue i controlli di input, di layout e le suite C++ scoperte in tests. Prima esecuzione positiva con 21 suite. CI Linux usa lo stesso comando. Il workflow Windows manuale accetta campaign e resta limitato al runner isolato e al ramo d'integrazione. Ripristinata la pulizia del checkout con eccezioni ai soli tre WAV storici. Controllo di sintassi YAML locale. Nessuna esecuzione Actions per questi commit.
- M1 e M2 aperte. Non sono disponibili UE 5.6 e l'host Win64. Nessun artefatto Windows verificato. M3–M6 aperte. Vietato dedurre la giocabilità dalla copertura dei dati.

## Perimetro e responsabilità

Prima tratta della città fortificata di Valdris, casa Veyr, Gilda, dormitorio, imbocco dell'Abisso e [piano 1](../world/dungeons/abyss-001-production.md). Non introdurre un nuovo borgo. Stesso quartiere al ritorno, memoria della casa originaria distinta dalla realtà osservabile. Riven è la verifica di continuità del giorno successivo. Si conservano gli altri generatori senza dare per conclusi i piani successivi.

Per questo incremento l'integrazione 00 serializza i file condivisi. 19 possiede workflow e avvio. 20 i controlli indipendenti. 18 consegna gli originali di 11/12/15 con manifest e scene di verifica. 16 e 17 consumano gli asset nei generatori. 01/02 gestiscono la presentazione del combattimento, 05 il testo, 06/08 la conferma persistente, 07/09 la verifica della rivelazione. Nessuna modifica concorrente allo schema di salvataggio, a GameMode o agli input. [Confini per tutti i reparti](department-ownership.md) · [dipendenze](dependencies.md) · [integrazione](integration-plan.md).

## Consegna sperimentale • aggiornamento del 17 dicembre

| Repository | Revisione da riprodurre | Dove vedere il cambiamento |
|---|---|---|
| game | `d4d3aa3631566d8ce981724e986187a8ca17010a` | `0f66314` asset e stato, `33632ed` HUD, `c92dd6d` cook, `596e7b5` volumi, `docs/handoff/19.md` e `20.md` |
| tools | `6bb46045c788cdc771c7b1b8f0ac95415ef723e9` | `e806706` generatori, opzione --verify, sei viste Cycles in `previews/first-descent/studio/README.md`, `docs/handoff/18.md` |
| docs | il ramo locale che contiene questo registro | [audit](audit-2026-12-17/README.md), [architettura](../technical-design/first-descent.md), [prove](verification-2026-12-17.md), [qualità](../art/first-descent-targets.md), [handoff](handoff/00.md) |

Il prototipo è in sorgente. Il personaggio è ancora un volume. La città ha volumi di riferimento e una facciata, senza interni. I familiari sono resi con testo e oggetti. La posa del nemico è rigida e l'anomalia ha una didascalia. Nessun traguardo UE promosso.

## Riproduzione

I commit sono locali. Non cercarli su main. Partire dai tre checkout di questa consegna in cartelle sorelle oppure dai bundle Git generati dalla consegna, con Git LFS attivo. Per un bundle incrementale usare un clone separato che contenga la relativa base cloud indicata nell'audit. Dentro il clone usare `git bundle verify /percorso/eidolon-game.bundle`, poi `git fetch /percorso/eidolon-game.bundle refs/heads/feature/first-descent-validation` e `git switch --detach FETCH_HEAD`. Ripetere per docs e tools con i rispettivi nomi. Confrontare gli SHA prima di lavorare. Tenere eventuali modifiche in checkout separati.

Da una cartella contenente i tre checkout puliti, su Linux x86-64, con Git, Git LFS, Python 3.10+ e compilatore C++17 (combinazioni provate nel rapporto). I test portabili non richiedono CMake, Blender o un'installazione di Unreal.

```bash
set -eu
for repo in eidolon-docs eidolon-game eidolon-tools; do
  git -C "$repo" rev-parse HEAD
  git -C "$repo" status --short --branch
done
./eidolon-tools/scripts/init-cloud.sh --verify
cd eidolon-game
python3 -B scripts/verify_portable.py
pwsh -NoProfile -File tests/test_campaign_cook.ps1
```

L'ultimo comando richiede PowerShell 7. Il secondo avvio Python è l'equivalente della fase portabile CI se si lavora solo su game. Il probe Linux `./eidolon-tools/scripts/init-cloud.sh --require-ue` richiede UE_ROOT e verifica UBT/UAT separatamente. La rigenerazione facoltativa degli asset usa i comandi e le versioni in tools, `previews/first-descent/studio/README.md`.

Per Windows usare **due cloni game puliti** della revisione indicata, uno per Arena e uno per la campagna. PowerShell 7, UE 5.6 autorizzato, Visual Studio 2022 con strumenti C++ per giochi e Windows SDK compatibile. Registrare versione esatta di Engine/Build/Build.version, MSVC, SDK, driver, hardware e commit prima di ogni tentativo. Il minor è fissato. Hotfix, compilatore e SDK esatti restano da congelare dopo la prima build riuscita. Impostare UE_ROOT sulla cartella che contiene Engine. Dalla radice del primo clone avviare il wrapper senza -Campaign. Dal secondo eseguire il comando completo.

```powershell
pwsh -NoProfile -File scripts/build/Invoke-StudioWin64.ps1 -EngineRoot "$env:UE_ROOT" -Campaign
```

Il wrapper verifica host e revisione, compila l'editor, richiede `Eidolon.Campaign.Rules` e tutti i risultati positivi, lancia il packaging e scrive i log in `Saved/StudioWin64/diagnostics`. Conservare la cartella completa o estrarre lo ZIP in `Saved/StudioWin64/delivery`, confrontare SHA-256 con manifest.json. Avviare `Launch-Campaign-Prototype.bat` per Valdris oppure `Eidolon.exe` nel pacchetto Arena. Per una prova diretta senza archivio in un terzo clone pulito usare `pwsh -NoProfile -File scripts/Package-Windows.ps1 -EngineRoot "$env:UE_ROOT" -Campaign -Launch`. Non sostituisce le prove di automazione. Nessuna garanzia di avvio finché non viene provato l'artefatto.

Eseguire `docs/first-playtest.md` di game. E / X interagisce, R / Y riprende, mouse sinistro e destro o RB e RT attaccano, Q / B schiva, F / LB para. Con il launcher si usa lo slot EidolonAuthoredCampaign01. Ripetere la riga del launcher aggiungendo -culture=it e -culture=en in profili di prova separati. Conservare log e filmati di successo e fallimento. Non cancellare salvataggi reali.

## Roadmap e condizioni per avanzare

| Fase | Responsabili e ingresso | Prova di uscita |
|---|---|---|
| M0 • prototipo | 00/19/20, basi e ownership fissate | Da clone pulito ripetere verifiche sopra, fissare versioni host, import e manifest. Stato parziale finché manca il profilo Windows verificato. |
| M1 • sandbox | 01/02/19/20, host Windows autorizzato | Editor e Game compilati, automazione, cook e avvio Arena verificati. Attacco, parata, schivata, morte e ripartenza con entrambe le configurazioni input. |
| M2 • qualità verticale | 06/08/16/17, asset 10–15 via 18, UX 05, testo 07/09 | Intera tratta casa → Gilda → due nemici → anomalia → ritorno → dormitorio → Noah e prosecuzione con Riven. Reload a ogni passo, almeno un retry di salvataggio e spawn fallito. Superare le [prove qualitative](../art/first-descent-targets.md), inclusi personaggi, luci e audio nel pacchetto. |
| M3 • campagna | 01–09/16/17, contratti verificati da 20 | Prima collegare i piani successivi, verificare sblocco E al 20 e fermata al confine dei dati. Poi 100 + 100 piani distinti, Giganti, Titani e ricostruzione, compagni, progressione, economia, Oblio e Scala. Percorrere i 26 capitoli e i quattro finali con prove negative dei requisiti, nessuna duplicazione o blocco. |
| M4 • produzione | 10–18, registro asset e prestazioni misurate a M2 | Rig, animazione, VFX, audio, materiali e ambienti revisionati in movimento. Provenienza per ogni file e zero sostituti non approvati. |
| M5 • candidato PC | 05/06/19/20 e direzione | Playthrough indipendenti IT/EN, carico e recupero, profili hardware concordati, accessibilità, nessun difetto bloccante o critico, artefatto Win64 riproducibile con firma e approvazione. |
| M6 • console | 19/20 dopo autorizzazione piattaforma | Build, prove di piattaforma e certificazione separata per ogni destinazione. |

Nessuna data implicita. [Registro rischi](risk-register.md) · [Decisioni motivate](decision-log.md). Mantenere separati qualità di una scena, copertura della campagna e disponibilità di una distribuzione.
