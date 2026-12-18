# Audit del 17 dicembre 2026 UTC prima delle modifiche

I tre checkout Cloud erano puliti sul ramo locale `work` e identici a `origin/main` (anche HEAD remoto). Il bootstrap su main ha 29 file totali. Le tre basi ufficiali di integrazione sono `integration/studio`. Le rispettive punte di `studio/cloud-foundation` discendono linearmente da queste basi per quanto riguarda la raggiungibilità (zero commit esclusivi a sinistra). Sono lavoro sperimentale aggiuntivo, senza promozione. Per conservarlo tutto, il ramo locale `feature/first-descent-validation` parte in ciascun repository dalla relativa punta cloud. Nessun recupero selettivo di PR, merge o push.

| Repo | Checkout iniziale e main | develop | integration/studio | studio/cloud-foundation | delta commit | file main / develop / studio / cloud |
|---|---|---|---|---|---:|---|
| docs | 857df181b304a5a56ee1a425b35c3fec8238da20 | b6bbf9bd5a2e62d71f287c85c65c53e3eb4e7173 | de96384c68a9758321e43a21de5183cd3a79432e | bfd1fdcd97c18706aa3b871cad7301357aaf8f9a | +27 | 8 / 9 / 19 / 41 |
| game | a850fa37fb9cf73633e62b80270e055b6500a50e | come main | 82dc0451c7f00ea090249fa4dfb22e7941da0ac7 | 863c0e14770bf5b4361c750bc9a2bda28c209f97 | +31 | 14 / 14 / 37 / 218 |
| tools | 13abd66348b1f1f2066a64a63ae1e284ba06d4ea | come main | b0b03fccc9dc76cc0334e08ba75d9e24e3578315 | fbe3975cad233f2cd7542de212f8f8d72f51c528 | +30 | 7 / 7 / 8 / 298 |

## Fonti e copertura

| Repository | Percorsi con blob e byte, quattro alberi più delta PR | Stati e SHA GitHub | Diff per file e confronto col ramo cloud |
|---|---|---|---|
| docs | [141 versioni, 121 Markdown](docs-inventory.tsv) | [18 PR](docs-pr.tsv) | [109 file, +13032 −0](docs-files.tsv) |
| game | [408 versioni, 41 Markdown](game-inventory.tsv) | [21 PR](game-pr.tsv) | [222 file, +35004 −54](game-files.tsv) |
| tools | [363 versioni, 33 Markdown](tools-inventory.tsv) | [14 PR](tools-pr.tsv) | [65 file, +2622 −0](tools-files.tsv) |

Il conteggio per PR riconta i file toccati più volte. Gli inventari indicizzano il percorso e il blob, con `#N` per file nel delta della PR. GitHub search_prs (is:open, limite 100 per repository) e get_pr_info per ogni numero, poi fetch Git HTTPS di tutti i rami (21 docs, 24 game, 17 tools) e dei ref pull. Tutti i 53 head corrispondono. Tutte le PR risultano aperte, draft e senza merge. `mergeable` è il valore restituito dal connettore, variabile nel tempo, senza valore di approvazione. Per 17 PR docs il connettore riporta 1050aa97 come SHA base, otto commit dietro al ref attuale de96384. Il confronto a tre punti sulla base corrente produce lo stesso diff byte per byte per tutte le 53 PR. Le colonne `fork`, `in_studio`, `in_cloud`, `patch_unique_cloud`, `same_blob_cloud` riportano rispettivamente merge-base, inclusione storica dell'head, numero di commit con + da git cherry contro cloud e corrispondenze esatte del file finale sul delta.

Verifica da ogni clone, sostituendo le variabili con i valori completi della tabella o del TSV. Per lo SHA del diff usare Git 2.56.1, configurazione standard, senza conversioni del terminale.

```bash
git status --short --branch
git ls-remote --symref origin HEAD 'refs/heads/*'
git fetch --no-tags origin 'refs/heads/*:refs/remotes/origin/*' 'refs/pull/*/head:refs/audit/pr/*'
git rev-parse "refs/audit/pr/$pr"
git ls-tree -rl "$cloud"
git rev-list --left-right --count "$studio...$cloud"
git merge-base "$base_sha" "$sha"
git merge-base --is-ancestor "$sha" "$studio"
git cherry "$cloud" "$sha"
git diff --no-renames --numstat "$base_sha...$sha"
git diff --no-renames --binary "$current_base...$sha" | sha256sum
```

- Lettura integrale del bootstrap e del testo del [canone](../../narrative/story.md), esclusi i riferimenti visivi esterni. Blob `1472f5be51fcfff4c7020d14cc70ab1723ac8104` identico in develop, studio e cloud, assente in main. Letti AGENTS, README, STUDIO-INTEGRATION, GDD, TDD, ownership, dipendenze, decisioni, piano, criteri, rischi, roadmap e handoff pertinenti. Esaminati i passaggi M2 dei registri, direzione creativa, fedeltà, asset, copione proposto, playtest, configurazione e sorgenti coinvolti. Indicizzazione completa dei Markdown, ispezione selettiva dei 49 handoff nei diff e dei materiali dei reparti. Nessuna certificazione riga per riga delle PR o delle aree successive.
- Docs cloud contiene 40 Markdown e CODEOWNERS. La suddivisione in 10 atti, 26 capitoli, 2 × 100 piani, 4 finali, 7 città note, 2 cinte e 7 divinità resta vincolata al canone. La rivelazione avviene nel capitolo 2, Riven nel 3. Restano aperte le [decisioni su Edran e finale IV](../canon-decisions.md). Non anticipare «Ricorda» al piano 1.
- Game cloud contiene 68 header, 64 cpp inclusi 21 test autonomi, 26 Python, 3 PowerShell, 3 ini, 3 cs, uproject, 24 JSON, 13 Markdown, 2 workflow, 4 GLB, 3 WAV e un PNG oltre ai file di controllo. Zero umap o uasset tracciati. L'editor genera Valdris e i piani 1–21. Arena è il default e usa uno slot distinto. La CI verifica la struttura e il runner Windows ospitato è diagnostico. Il workflow manuale Studio è limitato a integration/studio e al runner isolato, invoca Arena. Nessun workflow in docs o tools cloud.
- Tools cloud contiene 51 Python, uno script shell, 17 Markdown, 39 JSON, 118 PNG, 48 GLB e 22 WAV oltre ai file di controllo. Cataloghi e revisioni rappresentano anche più varianti dello stesso asset. Su game e tools cloud verificati parser JSON, PNG (Pillow verify), frame WAV e header, JSON e presenza mesh GLB. Il Crawler revisionato contiene 141 mesh e 15 immagini, senza skin o animazioni. Il runtime del piano 1 ereditava la sfera dell'arena. Valdris era un piano di 36 × 26 m, tre volumi pieni e cinque ancore, senza Lyra al commiato o variante visiva al rientro. Il piano 1 usa 52 celle, due avversari in sequenza e un cancello.
- Accessibili tutti gli alberi e i diff richiesti. Le discussioni, le approvazioni individuali, le esecuzioni Actions e gli allegati storici non sono stati ricertificati. Riferimenti esterni, host Windows autorizzato, SDK console, editor, import UE, pacchetti, hardware grafico e sessioni dei giocatori fuori dalla copertura. Nessuna licenza acquisita.

## Decisioni di integrazione sul confronto

Game #4–6 e #21, docs #15 e tools #12 sono antenati delle rispettive punte sperimentali. Gli altri 47 head non lo sono e nessuno dei loro file modificati coincide esattamente con il corrispondente file cloud. Possibili adattamenti parziali richiedono comunque confronto semantico. Conservare stato e storia. Game #7 propone altri GameMode e bridge eventi, #8 un incontro separato, #12 transazioni e migrazione distinte, #23 dati in Data/Quests fuori dal percorso UFS attivo. Non attivarli senza test tra produttore e consumatore, salvataggi preesistenti e packaging. Docs #19 è sceneggiatura proposta. I saluti ai tre familiari e la scoperta al ritorno derivano dal canone. Game #24 e tools #16 hanno workflow propri da riconciliare con i comandi correnti. Per gli altri reparti i singoli file e head sono nei registri, revisione funzionale pendente.

## Base testata

Su Linux x86-64, Python 3.12.14, Git LFS 3.6.1, GCC 14.2, Blender 4.3.2. Passano `./eidolon-tools/scripts/init-cloud.sh`, `python3 -B scripts/validate_source.py`, `python3 -B scripts/create_authored_campaign_maps.py --validate` in game e i 21 file tests/*.cpp compilati singolarmente con `c++ -std=c++17 -Wall -Wextra -Werror -pedantic` ed eseguiti. Il probe `--require-ue` esce 1 per UE_ROOT assente. Nessun UnrealEditor o RunUAT trovato nei percorsi di lavoro, /opt, /usr/local e home accessibili. Assenti pwsh e /dev/dri. CMake, Ninja e Clang non trovati.

Il passaggio al ramo game cloud segnala tre WAV modificati su checkout pulito. Per ogni file sotto ContentSource/MineBorer/Audio, `git hash-object --no-filters` coincide con `git rev-parse HEAD:percorso`. Sono blob WAV ordinari assegnati per errore al filtro LFS. Il controllo iniziale di Invoke-StudioWin64.ps1 richiede un checkout pulito. Correggere gli attributi esatti prima del tentativo Win64, senza ricodificare gli originali.
