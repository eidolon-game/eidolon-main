# Seconda revisione visiva · revisore indipendente → 00 → reparti

17 dicembre 2026 UTC · **Ricevuto il rapporto. R1, R2 e R3 sono proposte da verificare. Nessuna patch applicata.** Questo passaggio è copiabile. Resta locale, senza trasmissione ai reparti. [Indice e conflitti](../coordination-first-descent.md) · [Decisioni](../decision-log.md) · [Primo rapporto e protocolli A/B](../review-first-descent.md).

## Ricevuta e perimetro

Il revisore dichiara come basi Tools Cloud `fbe3975cad233f2cd7542de212f8f8d72f51c528` e Game Cloud `863c0e14770bf5b4361c750bc9a2bda28c209f97`. Docs del revisore `a50ab7e5d5d006a20b6a146264f85b120cd93864`. Il pacchetto indicato di 38 MB resta nella chat di revisione. Sono riferiti due GLB riprodotti con gli stessi hash in ambiente DCC. Mancano qui file, digest di confronto e ricetta esatta. Nessuna attestazione di import, resa o giocabilità UE.

Alla verifica iniziale nessuno dei quattro SHA dichiarati era disponibile come oggetto commit nei tre repository locali o come punta nei ref di rami e PR esaminati. Nessuno dei tre nomi di patch è stato trovato nel workspace. Questo controllo non dà accesso alle cartelle del revisore. Nessun trasferimento o pubblicazione.

| Proposta e SHA del produttore | Risposta di 00 | Verifica da eseguire alla ricezione |
|---|---|---|
| R1 · `01-crawler.patch` · `ec1afea31889bc091b62cd97850825a632b8b389` | Candidata separata prioritaria per il master Tools. Il revisore riferisce 93 → 0 primitive prive di tangenti. Confermato localmente solo il valore iniziale. | 11/18 isolano R1 sulla base indicata. Verificare primitive con normal map, tangenti finite, orientamento, UV, materiali, assenza di alterazioni geometriche e ripetibilità. Confrontare con i due derivati prima di promuovere il master. |
| R2 · `02-bone.patch` · `5308f5c52e38015390e9ec37140cb0fcdf9d0f2d` | Sospesa per revisione artistica. Richiede R1. Riduzione del reticolo osseo dichiarata, nessuna deduzione sulle ossa del rig. | 11/14/18 confrontano R1 con R1 + R2 a parità di scala, luce e posa. Controllare silhouette, leggibilità del gesto, pesi, mandibole, contatti e deformazioni in attacco. Conservare la possibilità di adottare solo R1. |
| R3 · `03-veyr.patch` · `1518087cd2135c55745e514848a7c3a3691d786f` | Studio indipendente. Il rapporto indica 651 posizioni geometriche e marker invariato. La posa va riconciliata con quella locale. | 12/16/18 verificano dipendenze effettive della patch, assi, pivot, unità, impronta e varco. Provare una variante per volta. 20 verifica navigazione, collisione, camera, contatti e le sei riprese A. |

## Riscontro sul candidato locale

Docs di partenza `21bcadacc2e5de19a3f2bb2b78bec9e7bee7ffeb`, Game `38a7e27f7db29da60d574f247881af05938c8554`, Tools `ccb1114f0595d1503dae31f3e56765bd00cb63b0`. I due ZIP [originale](19-win64.md) e [staging](../verification-staging.md) restano congelati. Questo rapporto è successivo a entrambi.

- **Crawler.** Master `CatacombCrawler.glb` con 93 primitive senza TANGENT sulle 174 con normal map. `SM_Descent_Crawler.glb` e `SK_CrawlerStrike.glb` ne hanno già 0 su 11 ciascuno. Il primo è statico. Il secondo contiene una skin e una clip. La presenza dell'attributo non ne garantisce la qualità. I due manifest Game puntano allo stesso master SHA-256 `9b670d65475e087e5bbc87b87c915f0e68248196b945d9095fed758ff8ee8094`. Se il master cambia, 18 rigenera in copia con `environment/build_first_descent.py` e `scripts/creatures/rig_first_crawler.py`, ripete i controlli [di staging](../verification-staging.md) e confronta entrambi i manifest, le mesh, il rig e gli hash. Evitare una semplice sostituzione del digest.
- **Gola.** Il revisore la vede ancora quasi interamente nascosta frontalmente nella prova statica. Restano aperte posa, camera e collisione. 01/02/14/17/20 eseguono il protocollo B in `abyss_001` con camera e rig reali, 140 e 190 cm di portata, spalla 0/60/100 cm, ausilio spento e acceso. Filmare l'attacco e annotare visibilità, impatto e salute a 0,55 s. Distinguere lo spostamento della camera da quello del giocatore. Usare la variante statica come controllo. Nessuna attribuzione al modello finché mancano le immagini in movimento.
- **Soglia.** In Game `scripts/create_valdris_prologue.py` la facciata è a (−1370, −630, 0), yaw +90°. La proposta (−1175, −630, 0), yaw −90°, differisce di +195 cm su X e di 180° nominali. Confrontare il pivot e la conversione assi in `scripts/first_descent_art.py` prima di dedurre l'orientamento in scena. Non sovrapporre due facciate. Conservare `veyr_farewell` (−1330, −420, 110), `veyr_reveal_door` (−1120, −350, 110) e verificare l'oggetto nascosto a (−1554, −598, 52,2 cm). Confrontare V1–V3 al capitolo 1 e al 3 dopo conferma. Il dormitorio lascia il capitolo 2 attivo. Nessun effetto soprannaturale su Noah.

[Inventario dei cinque GLB con hash](../evidence-review-02/staging.json) · [Script di sola lettura](../evidence-review-02/inventory.py). Da Docs con i tre repository affiancati, agli SHA indicati e puliti, dopo il ripristino di staging e con questo supplemento Docs, su Linux con Git e Python 3 eseguire

```sh
python3 -B production/evidence-review-02/inventory.py > /tmp/eidolon-review-02.json
cmp /tmp/eidolon-review-02.json production/evidence-review-02/staging.json
(cd ../eidolon-game && python3 -B -m unittest discover -s tests)
```

Esito locale del 17 dicembre · confronto identico, 12 test Python superati. Misure dei file disponibili, nessuna esecuzione delle tre patch.

## Verifica alla fonte · 19 → 00/20

Alle 17:21 UTC [Game #30](https://github.com/eidolon-game/eidolon-game/pull/30) risultava aperta, fuori bozza, senza merge né review registrate nel controllo GitHub. Base `studio/cloud-foundation` allo SHA Game Cloud indicato sopra. Head `build/win64-campaign-preview` e ref `refs/pull/30/head` a `72562e30e4a5988d648845e62b5eb7df94e9ae98`. I blocchi del diff GitHub per tutti e cinque i file coincidono con Git, +154/−6. SHA-256 del diff binario a tre punti `6ebb12211eff7a278813051f0376b2b0657046f8d4c392f508ec56921122b9a2`. Staging ha 12 commit esclusivi, la PR ne ha 2. `git cherry` segna entrambi con +. **Nessuna adozione.**

Ripetere da Game con i due oggetti Git presenti, verificando prima che i ref remoti e lo stato della PR siano ancora gli stessi. Un nuovo head richiede un nuovo esame.

```sh
base=863c0e14770bf5b4361c750bc9a2bda28c209f97
head=72562e30e4a5988d648845e62b5eb7df94e9ae98
staging=38a7e27f7db29da60d574f247881af05938c8554
git ls-remote origin refs/heads/studio/cloud-foundation refs/heads/build/win64-campaign-preview refs/pull/30/head
git diff --no-renames --binary "$base...$head" | sha256sum
git rev-list --left-right --count "$staging...$head"
git cherry "$staging" "$head"
```

- Tre sovrapposizioni con staging in `.github/workflows/studio-win64.yml`, `.github/workflows/validate.yml` e `docs/handoff/19.md`. La PR aggiunge anche `docs/build/win64-preview.md` e `scripts/build/Test-PackagedCampaign.ps1`. Quest'ultimo sceglie il primo processo recente Eidolon*, invia input globale, cattura lo schermo primario e può arrestare il processo. Prima di adottarlo isolare processo e finestra, verificare il focus e limitare la cattura al gioco. Nessun lancio dello script.
- Il [workflow proposto](https://github.com/eidolon-game/eidolon-game/blob/72562e30e4a5988d648845e62b5eb7df94e9ae98/.github/workflows/studio-win64.yml) preseleziona Campaign. Il [wrapper a quello SHA](https://github.com/eidolon-game/eidolon-game/blob/72562e30e4a5988d648845e62b5eb7df94e9ae98/scripts/build/Invoke-StudioWin64.ps1) controlla UE 5.6 in `Engine/Build/Build.version`. Senza `-Campaign` sceglie Arena. Usare la [procedura del candidato](19-win64.md), controllare `Launch-Campaign-Prototype.bat` e `Eidolon.exe /Game/Eidolon/Maps/ValdrisPrologue -EidolonAuthoredCampaign`. Tenere separati `-CrawlerRig`, `-EidolonSmokeLog` e sonde della camera propri di staging. Il solo checkout di #30 non li contiene.
- [EIDOLON CI 50110436467](https://github.com/eidolon-game/eidolon-game/actions/runs/50110436467) ha superato source e windows-probe. Nel [log del job 154505634084](https://github.com/eidolon-game/eidolon-game/actions/runs/50110436467/job/154505634084) alle 17:11:17 UTC il runner segnala Unreal assente e nessun binario prodotto. Elenco artefatti della corsa vuoto. Nessuna prova di packaging o gameplay.
- [Docs #21](https://github.com/eidolon-game/eidolon-docs/pull/21) ancora aperta a `f911ee84832cf6752b9dedcb3bec52d6c6c9a53c` su `de96384c68a9758321e43a21de5183cd3a79432e`. Rispetto a 61055e5 aggiunge sei righe di avanzamento a `production/directives/D011-gola-merge.md`, tra cui il blocco di #30 su Win64 5.6. Resta una proposta di passaggio a 5.8. Compatibilità tra le due versioni non dimostrata. Per questa milestone serve un host autorizzato Windows con toolchain, UE 5.6 e GPU per build e prova del pacchetto.

## Prossimo scambio copiabile · revisore → 00

> Quando autorizzato dalla direzione, consegnare in privato le tre patch separate o un bundle con le revisioni dichiarate e il report Docs. Includere repository, base e genitore di ogni commit, percorsi, SHA-256 dell'archivio, delle patch e dei due GLB, versioni, comandi, provenienza e prove DCC. Specificare assi e pivot di R3, marker e modalità di conteggio delle 651 posizioni. Indicare se per il Crawler si spostava la camera o il giocatore. Nessuna richiesta di pubblicazione.

00 registra la ricevuta solo all'arrivo, verifica integrità, provenienza e diff prima di eseguire codice. Controllare le patch in copie isolate sui genitori dichiarati con `git apply --check` o verificare il bundle e la catena dei commit. Confrontare poi con lo staging corrente. R2 segue R1. Verificare separatamente l'indipendenza tecnica di R3. Per ogni variante riportare SHA, test, regressioni ed esito a 00. Nessun aggiornamento automatico del candidato o dei rami condivisi.

## R4 · ricevuta successiva, 17 dicembre 2026 alle 17:51 UTC

Il coordinamento segnala un nuovo studio di leggibilità della posa in Blender su 71 casi. Mancano i dati per riprodurli, il confronto delle pose e ogni esito UE. Tools dichiarato `eed869740e6b91c38716fbb48ba83287de5699c5`, Docs dichiarato `3bf7c44f41ab38d6ac98364f622d5d8c5b5dd33d`. Oggetti non presenti nelle rispettive copie locali. `05-sight.patch` si riferisce a Tools integration/studio `b0b03fccc9dc76cc0334e08ba75d9e24e3578315`, antenato verificato di 17c0944, e richiede il GLB R1. Non usare R2 per questo confronto.

| Archivio privato identificato da Library | Byte dichiarati | SHA-256 atteso comunicato dal produttore |
|---|---:|---|
| Eidolon-revisione.zip · R1–R3 | 39 583 648 | `ce2c8b6d7a685e6782d111d324490855eaeeca32df48787feff3f7a67b005fb6` |
| Eidolon-R4-leggibilita.zip | 3 883 959 | `f281ada24f944771725430a6bd934c86e3669f1d9a999f8e9bb3e3ac1ba70cd6` |

Nessun archivio installato, nessun hash calcolato sui byte dei produttori. Nessuna patch applicata. Il precedente stato della chat di revisione è superato dalla presenza privata in Library, senza acquisizione locale. Il controllo Tools 4a86a26 è stato eseguito sul master disponibile e su un repository sintetico. [Riscontri del master](../evidence-entry/r1.json).

Alla ricezione verificare prima i digest dei due ZIP e le somme interne. Leggere la ricetta e controllare R1 con Tools `docs/handoff/00.md`. Provare R4 in una copia separata su b0b03fc con l'esatto GLB di R1, poi verificare compatibilità sulla variante di staging. Confrontare i 71 casi mantenendo scala, rig, camera e profilo dell'attacco. Conservare il protocollo B in UE 5.6 con 140/190 cm e 0/60/100 cm. Nessuna modifica al gameplay in base alla sola leggibilità Blender.
