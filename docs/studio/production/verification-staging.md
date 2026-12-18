# Prove di staging · 17 dicembre 2026 UTC

[Indice](coordination-first-descent.md) · [Risposta alla revisione](review-first-descent.md) · [Candidato congelato e ripristino PowerShell](handoff/19-win64.md) · [Chat 4](handoff/campaign-systems.md).

| Repository | HEAD locale da verificare | Contratto |
|---|---|---|
| game | `38a7e27f7db29da60d574f247881af05938c8554` | docs/handoff/00.md e docs/first-descent-staging.md |
| tools | `ccb1114f0595d1503dae31f3e56765bd00cb63b0` | docs/handoff/18.md, docs/handoff/20-staging.md e tre gallerie in previews/first-descent |
| docs | revisione contenente questo rapporto, con 03f09d8 nella storia | Questi controlli si riferiscono allo staging. Per gli hash storici usare le revisioni del [primo rapporto](verification-2026-12-17.md) |

Branch feature/first-descent-staging. Bundle incrementali separati dal candidato originale. Ripristinare in nuovi cloni sulle basi cloud dell'[audit](audit-2026-12-17/README.md). Dalla directory dei bundle impostare la variabile consegna al percorso assoluto prima di entrare in una directory vuota contenente i tre cloni puliti. Usare Git e Git LFS. Lo script Restore-FirstDescent.ps1 resta esclusivo dello ZIP originale e respinge lo staging.

```bash
set -eu
for repo in eidolon-docs eidolon-game eidolon-tools; do
  git -C "$repo" bundle verify "$consegna/$repo.bundle"
  git -C "$repo" fetch --no-tags "$consegna/$repo.bundle" refs/heads/feature/first-descent-staging
  git -C "$repo" switch --detach FETCH_HEAD
  git -C "$repo" rev-parse HEAD
  git -C "$repo" fsck --no-dangling
  git -C "$repo" lfs fsck
  git -C "$repo" status --short --branch
done
(cd eidolon-docs && sha256sum -c production/evidence-staging/SHA256SUMS)
./eidolon-tools/scripts/init-cloud.sh --verify
(cd eidolon-tools && python3 -B -m unittest discover -s tests -v && python3 -B scripts/validate_project.py ../eidolon-game)
(cd eidolon-game && pwsh -NoProfile -File tests/test_campaign_cook.ps1)
```

Su Linux x86-64, GCC 14.2, Python 3.12.14, PowerShell 7.5.4, Git 2.56.1 e Git LFS 3.6.1, da ripristino su soli antenati cloud.

| Esecuzione | Risultato e limiti |
|---|---|
| [Verifica portabile](evidence-staging/verify.log) | 24 suite C++17 e 12 test Python game. Tra le prove, 654 campioni del tempo di attacco, 126 configurazioni geometriche di HUD, 3 visuali domestiche contro i volumi e 6 linee del proxy. Layout Valdris e piani 1–21. Nessun font rasterizzato o attore eseguito. |
| [Tools](evidence-staging/tools.log) e [cook](evidence-staging/cook.log) | 3 test Python su pacchetti/log simulati, 9 casi PowerShell su file sintetici. Nessun pacchetto o log di gioco autentico disponibile. |
| [Hash di staging](evidence-staging/SHA256SUMS) | 22 file. Due esportazioni identiche degli otto statici e dei due audio inclusi. Confrontati con i file game senza alterare i cinque GLB e i WAV della consegna precedente. Rendering Cycles del cortile. Due esportazioni identiche del rig definitivo e tre della spada derivata. Blender 4.3.2. Dettagli e limiti in tools/previews/first-descent/{courtyard,strike,sword-staging}/README.md. |
| Ripristino del candidato originale | PowerShell 7.5.4 su Linux con -LocalRepositories ha ricostruito i tre commit e verificato i 14 file. Rifiutati archivio con hash diverso e directory già esistente. Parser sulle sei procedure PS e sul frammento di avvio. Nessuna esecuzione Windows. |
| [UE Linux](evidence-staging/no-ue.log) · [Campaign](evidence-staging/campaign.log) · [Campaign con rig](evidence-staging/rig.log) · [avvio](evidence-staging/launch.log) | Quattro tentativi, codice 1. UE_ROOT assente, Linux senza GPU esposta o host Win64, /opt/UE_5.6 inesistente come percorso sentinella. [Rig senza campagna](evidence-staging/no-flag.log) respinto correttamente prima della build. |
| [Game #31](evidence-staging/pr31.log) | Cinque suite nel delta b679e17 compilate ed eseguite in una directory diversa. Escluse dai conteggi dello staging. |

### Ingresso Windows

Usare due cloni **di staging** puliti separati su host autorizzato con PowerShell 7, Git LFS, UE 5.6, VS 2022 C++ per giochi e SDK compatibile. Impostare UE_ROOT. La procedura normale senza -Campaign costruisce Arena. Primo clone con -Campaign per riferimento statico. Secondo clone per rig come segue.

```powershell
if ((git rev-parse HEAD) -cne '38a7e27f7db29da60d574f247881af05938c8554') { throw 'Staging non corrispondente' }
./scripts/build/Invoke-StudioWin64.ps1 -EngineRoot $env:UE_ROOT -Campaign -CrawlerRig
```

Per il secondo clone verificare in Saved/StudioWin64/delivery/manifest.json commit, engine, crawler_rig_requested, SHA di GLB, archivio e mappe. Estrarre in una directory nuova. Eseguire Launch-Campaign-Prototype.bat, poi le prove diagnostiche in game/docs/first-descent-staging.md. Serve evidenza del binding reale per entrambi i nemici. Usare gli altri profili separatamente. Conservare launcher, video, sei viste, log integrali, configurazioni, prove IT/EN con due dispositivi e profilo Unreal Insights. Esito ancora aperto per compilazione UE, automazione, import, cook, avvio, salvataggi, rendering e prestazioni. Nessun eseguibile distribuito.
