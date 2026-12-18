# Prima Discesa · indice operativo

**18 dicembre · [Campaign Win64 UE 5.6, obiettivo, riserve, prove e consegna](win64-campaign.md)** · 00 → 19 → 20. Kit Campaign verificato offline, SHA Game c04ceac, Tools 72bf774, Docs 24961c6, QA 341c3e1. [Prova di ripresa standalone](win64-campaign.md#riavvio-standalone-con-le-tracce-development) · [Procedura Win64](qa-campaign/WIN64.md). **Win64 bloccato.** Per compilare e provare il gioco serve un host Windows x64 gratuito e autorizzato con UE 5.6 e GPU.

[Obiettivo e fasi](first-descent.md) · [Responsabilità](department-ownership.md) · [Contratti](dependencies.md) · [Integrazione](integration-plan.md) · [Decisioni](decision-log.md) · [Passaggi](handoff/00.md) · [Verifiche](verification-2026-12-17.md) · [Criteri](release-criteria.md)

[Staging Ingresso e QA](verification-entry.md) · [Campagna 08](handoff/08-integration.md) · [Proposte R1–R4 e controllo Game #30](handoff/visual-review-02.md). La cronologia sotto riporta gli esiti ai singoli orari.

**00 → 08 · Raccordo V1** · [Confronto con 11 fixture e correzione isolata](chapter-four/fixtures-v1.md) · [Produttore del capitolo 4, prova isolata e confronto richiesto](chapter-four/README.md) · [Evidenza standalone](chapter-four/standalone.log). Variante esterna al kit Ingresso.

**Storico Ingresso · 00 → 19 → 20** · [Kit unico Ingresso, SHA e stato del lotto E](handoff/00.md#kit-unico-per-win64) · [Ripristino](kit-win64/LEGGIMI.md) · [Build e playtest](kit-win64/WIN64.md).

**Solo risorse esistenti a costo zero** · [Manifest di staging F e R6](staging-manifest.json) · [Stato delle evidenze](handoff/00.md#staging-f-e-r6). Sorgenti e kit pronti. Win64 non giocato.

**Storico della VM privata Win64** · [Stato cloud e comandi per 19 e 20](cloud-win64/README.md) · [Consegna del bootstrap](handoff/00.md#vm-privata-win64). Ramo Docs locale `qa/00-cloud-win64`. Il kit Ingresso resta invariato.

## Apertura del ciclo · 17 dicembre 2026 UTC

Rami di lavoro locali `feature/first-descent-staging` nei tre repository. Partenza dalla precedente consegna `feature/first-descent-validation`. Docs `2699969577fe3dc897fbfdeb7fd44594536e335e`, game `d4d3aa3631566d8ce981724e986187a8ca17010a`, tools `6bb46045c788cdc771c7b1b8f0ac95415ef723e9`. Gli antenati includono le rispettive basi ufficiali integration/studio e quelle sperimentali studio/cloud-foundation. Non cambiare la base di una PR per incorporare il lavoro locale.

Controllati i 21, 24 e 17 rami remoti di docs, game e tools con ls-remote. Le 18, 21 e 14 PR aperte su GitHub restano bozze. Ricontrollati head, ramo sorgente, base Git attuale e hash dei 53 diff a tre punti contro i [TSV di partenza](audit-2026-12-17/README.md). Nessun cambiamento. Solo il processo di sviluppo locale risulta visibile nel gruppo agenti. Nessuna ricevuta dagli altri collaboratori. Non abbiamo visibilità dei checkout privati e delle sessioni esterne. Rapporto esterno sulla base cloud ricevuto dopo il primo export del cortile. Il perimetro delle riprese è stato aggiornato.

## Aree e precedenze

I nomi feature nella colonna PR sono rami remoti osservati. La loro presenza non prova che il titolare sia attivo. Tutte le modifiche di questo ciclo sono isolate sui tre rami locali indicati sopra. Le responsabilità sono funzionali. L'unico autore locale serializza gli interventi sui file condivisi per conto di 00. Gli altri reparti continuano nei loro percorsi isolati.

| Area e file riservati nel ciclo | Owner | Ramo e PR da confrontare | Dipendenze e consegna |
|---|---|---|---|
| Indice, decisioni, ricezione e conflitti | 00 | docs integration/studio #15 | Leggere evidenze da 05, 16–20. Autorizzazione esterna per ogni pubblicazione |
| Arredo e materiali della città, esportazione e import | 12 → 18 | tools feature/environment-art #5 e feature/asset-pipeline #6 | 16 definisce ingombri e orientamento. 18 restituisce GLB, bounds e hash |
| Valdris, script create_valdris_prologue | 16 | game feature/open-world #18 | 18 consegna asset. Conservare ID di 08, verifica percorsi di 20 |
| Volume del piano e luci, script create_first_descent_floor | 17 | game feature/dungeons-level-design #16 | 02 e 08 mantengono stato del cancello. 20 misura visuali e accessi |
| HUD e pausa, EidolonArenaHUD, interfaccia di lettura | 05 | game feature/ui-ux #11, docs #4 | 01 coordina input su EidolonCharacter. 06 mantiene esclusiva sul salvataggio. 07/09 sul testo |
| Camera e input, EidolonCharacter | 01 | game feature/core-architecture #7 | 05 consegna azioni. 02 e 14 verificano combattimento e pose |
| Personaggi, creature e animazione | 10/11/14 | game feature/character-art #13, feature/creature-art #14, feature/animation-cinematics #17 | Nessuna sostituzione dei master. Fornire a 20 scala, contatti ed escursioni per riprese in movimento |
| Ambiente e preview Windows | Claude Code, incarico previsto via 19 | build/win64-campaign-preview, game #30 su cloud | Dipende da consegna autorizzata e Win64 UE 5.6. Restituire prove a 00 e 20 |
| Correzioni indipendenti | Revisore esterno | [turno 2 concluso](handoff/visual-review-02.md), patch da ricevere | Consegna di delta isolati verificati a 00. Nessuna integrazione implicita |
| Cattura di riferimento e prove | 19 → 20 | game feature/build-engineering #24, feature/qa-automation #20 | 16/17 consegnano mappe. Conservare launcher, log, profilo e SHA. Valutazione artistica esterna distinta dalle misure |

## Conflitti e scambio

- **C01 · Shared.** Le modifiche storiche di game #4–6 e #21 includono file legacy già presenti. Vietato riprodurle sopra le versioni correnti. Per #7 e #11 allineare input, proprietario del focus, tema e contratto sottotitoli prima di sostituire il Canvas. Nessuna assunzione di widget disponibili.
- **C02 · Ambiente.** Il grafo di #16 e i dati di #18 non sostituiscono i generatori di questa tratta. Tenere fisse le coordinate sorgente e i tag. Confermare con 18 prima di cambiare layout, scala o materiale condiviso.
- **C03 · Build e QA.** #20 tocca docs/handoff/20.md e #24 propone una procedura propria. Conservare separatamente i resoconti, confrontare per SHA e integrare soltanto dopo revisione con 19 e 20.
- **C04 · Realismo.** Rapporto ricevuto sulle basi cloud, esiti in riesame sulle revisioni locali. Per ogni punto ricevuto registrare identificativo, osservazione, decisione accolta/parziale/respinta, motivo, applicazione con percorso e SHA, prova e titolare del residuo. Non chiudere per assenza di risposta.

- **C05 · Preview Win64.** Aggiornamento della direzione, successivo al rapporto. Il vecchio incarico sulla soglia è superato. Claude Code è destinato esclusivamente ad ambiente, compilazione, packaging e verifica della preview giocabile. Ramo ora osservato in C08. Ricezione del candidato e avvio su Windows non confermati. [Consegna pronta da copiare](handoff/19-win64.md). Nessun invio autorizzato. Le correzioni isolate del secondo turno sono tracciate in C12–C13. Prima di ogni integrazione 00 deve ricevere base, SHA, file e test e rivedere i conflitti. Nessuna modifica concorrente ai suoi file. Questa consegna resta separata dal candidato congelato.
- **C06 · Versioni della build.** Il wrapper sperimentale locale aggiunge un'opzione di rig. Il candidato congelato usa il wrapper di game d4d3aa3 con il solo -Campaign. Non mescolare file tra le directory. Il checkout remoto isolato non contiene la consegna.

Prima di ogni fase rileggere indice, registro decisioni, ultimi handoff, stato Git e nuovi diff di PR. Prima di una modifica condivisa controllare nuovamente percorso, owner e modifiche locali. Se c'è lavoro nuovo sullo stesso percorso, mantenere i due delta separati e annotare il conflitto. Nessuna richiesta di merge implicita. Al passaggio copiare il blocco del reparto nel canale autorizzato. Il destinatario aggiunge al proprio handoff SHA esaminato, esito, prove mancanti e risposta. Segnalare esplicitamente quando la consegna resta locale.

## Aggiornamento GitHub · 17 dicembre, 17:09 UTC

L'indice di apertura resta uno storico. Al nuovo controllo GitHub risultano **55 PR aperte**. Le 53 bozze non sono cambiate. Due nuovi head pubblici al team sono leggibili e non integrati. I ref di sviluppo, main, integration/studio e studio/cloud-foundation restano invariati. Nessuna visibilità sui file locali di altre sessioni. Sotto si riportano i percorsi toccati in comune rispetto a cloud e il responsabile della riconciliazione.

| Area | Owner e ramo osservato | Delta, conflitto e dipendenze |
|---|---|---|
| C07 · Direzione | 00 · [docs #21](https://github.com/eidolon-game/eidolon-docs/pull/21) `directive/d011-gola-merge` @ `61055e55687ea95775deddcc9a2b3261405ad072` | Su integration/studio de96384, 5 file +99, 3 commit originali. [Issue #20](https://github.com/eidolon-game/eidolon-docs/issues/20). Si sovrappongono production/roadmap.md e production/decision-log.md. D011 e D012 locali restano riferiti a 2699969 e qualificati come FD. Le direttive omonime su La Gola e UE 5.8 sono proposte incompatibili col collaudo UE 5.6 qui richiesto. Nessuna migrazione o prelievo dal donor. Allineare variante, versione e priorità con la direzione prima di cambiare. |
| C08 · Packaging | 19 · Claude Code · [game #30](https://github.com/eidolon-game/eidolon-game/pull/30) `build/win64-campaign-preview` @ `c8666e96a271d7f875481deb199f58bf1680ea17` | Su cloud 863c0e1, 4 file +149 −4, un commit distinto. Sovrapposti .github/workflows/studio-win64.yml e docs/handoff/19.md. Nessun cambio a runtime o asset da questa PR. Non includere automaticamente la nuova eccezione sul ramo di esecuzione. Riesaminare con 19 il default diverso di campaign e conservare il controllo LFS. |
| C09 · Telemetria | 06 produttore su EidolonCampaignSubsystem.cpp, 08/01 definiscono i campi, 19/20 consumatori | Il suggerimento di #30 diventa un singolo commit locale su feature/first-descent-staging. Solo Development, log opt-in dei dati già validati, nessun altro autore visibile sul file. Non alterare lo schema e non copiare il test PowerShell. |
| Web | Responsabile esterno da confermare, ramo non osservato | La demo web separata citata dalla direzione è fuori da questa consegna. Nessuna modifica locale a Pages o Actions. |

Git diff --no-renames --binary a tre punti su base corrente. SHA-256 docs #21 `37b9a7c3a8b87b68ff5fb6aecb566395b0b516fa300f70ad0a0e6d0f9313cdc3`, game #30 `a0b52a65af875fc0760e6c850c4811db85c1052a839fd66ecd02ec542f3bccf1`. I due ref pull corrispondono agli head dei rami. Git cherry positivo per i rispettivi commit. Alla lettura di #20 non risultavano commenti o issue in-progress trovate nei tre repository. production/claims assente da integration/studio. La regola D012 proposta nella PR richiederebbe anche pubblicazioni non autorizzate. Tenere questa prenotazione locale senza post, label, cambi di ramo o rebase condivisi.

**Risposta pronta per 19.** La PR rende osservabile il lavoro sul packaging, non la ricezione del bundle. Prima dell'adozione del test controllare che il PID appartenga all'eseguibile estratto, che la finestra attiva sia quella del gioco prima di inviare tasti, che l'immagine sia limitata al gioco, che il profilo sia di prova e che chiusura e ripresa siano verificate senza terminare un processo estraneo. Un timestamp o due schermate diverse non dimostrano progressione. [Candidato separato](handoff/19-win64.md). Nessun commento inviato.

**C10 · Spada.** 13 → 18 verifica isolata in tools/equipment/stage_recruit_sword.py. Cinque esecuzioni della ricetta originale hanno prodotto hash diversi, incluse tre con un solo thread. Nessuna modifica al master, a environment/refine_valdris_props.py o all'urna. Restituire a 14 un controllo dei perni e una ricetta separata prima di qualsiasi attacco alla mano di Kael. In caso di correzioni dal revisore indipendente, confrontare gli hash prima di scegliere un produttore.

**C11 · Separazione delle chat.** L'ultima assegnazione della direzione sostituisce la riga Web sopra. Solo chat 3 possiede Pages, demo e workflow web. Chat 4, già avviata secondo la direzione, possiede la continuazione funzionale della campagna. [Handoff copiabile e contratti comuni a cloud e staging](handoff/campaign-systems.md) · [Matrice aggiornata](department-ownership.md). Nessuna conferma di ricezione o accesso ai suoi file locali. 00 resta titolare dei punti d'ingresso, dei contratti condivisi e della revisione incrociata.

## Riconciliazione · 17:16–17:18 UTC

56 PR aperte al controllo GitHub, 19 docs, 23 game, 14 tools. Confrontati anche i nuovi ref Git. La tabella C07–C09 resta storica. Nessun nuovo commit di altri incorporato.

- **Chat 3.** Visibile [feature/web-prima-discesa](https://github.com/eidolon-game/eidolon-tools/tree/feature/web-prima-discesa) a `a7358129e1fa79b8a7fedd58e4e59956069ef991` in tools. Letto il suo docs/handoff/web.md. Riservati esclusivamente web/first-descent/, .github/workflows/first-descent-web.yml e quel file. Il ref mostra una prenotazione. Nessuna prova di pubblicazione dedotta.
- **19.** [Game #30](https://github.com/eidolon-game/eidolon-game/pull/30) ora a `72562e30e4a5988d648845e62b5eb7df94e9ae98`, stessa base cloud. 5 file +154 −6. Diff SHA-256 `6ebb12211eff7a278813051f0376b2b0657046f8d4c392f508ec56921122b9a2`. Si aggiunge il conflitto .github/workflows/validate.yml, che scopre le suite C++ come fa già la verifica portabile del candidato congelato. Conservare un solo punto di ingresso che includa anche i test Python. Sintassi dello smoke script verificata, nessun lancio. Rivedere #28 per il percorso Arena separatamente. Il produttore diagnostico richiesto è in game ea5627f, solo nello staging.
- **Chat 4.** [Game #31](https://github.com/eidolon-game/eidolon-game/pull/31) su `feature/gola-port-rules` a `b679e174d6fe6ade3d561a940144e407e1d25ee9` dalla base cloud. Autore del lotto da distinguere dalla chat 4. 11 file +351. Diff SHA-256 `1859cd3e579c0f29a559e11178842cd8e6f60c359f9a3f7eba46589becabb1ec`. Nessun file in comune con lo staging. Letto il passaggio del produttore e [ripetute le cinque suite in isolamento](evidence-staging/pr31.log). Confrontare prima del lotto D e del lavoro sulle chiavi del piano. Nessuna adozione implicita di otto elementi, IA, sistema armi o canone del donor.

## Riconciliazione mirata · 17 dicembre, dalle 17:21 UTC

Solo Docs locale su `feature/00-visual-review-02` da 21bcada. [Ricevuta, evidenze e passaggio copiabile](handoff/visual-review-02.md). Nessuna modifica a Game o Tools. Il rapporto è arrivato, il pacchetto di 38 MB resta nella chat del revisore. Nessun inoltro effettuato.

| Conflitto | Owner e origine | Dipendenze e risoluzione |
|---|---|---|
| C12 · Master e derivati | Revisore → 11/14/18 → 00, Tools Cloud fbe3975, R1 ec1afea e R2 5308f5c dichiarati | R1 isolabile, R2 dipende da R1. Entrambi i derivati locali hanno già tangenti. Rigenerare su copie e verificare i due manifest se cambia il master. Gola da verificare con 01/02/17/20 |
| C13 · Soglia | Revisore → 12/16/18 → 00, R3 1518087 dichiarato | Posa proposta diversa dalla facciata di Game 38a7e27. Verificare assi e marker prima delle riprese con 20. Nessuna duplicazione del prototipo |
| C07/C08 · Versione e build | 00/19/20, Docs #21 f911ee8 e Game #30 72562e3 | Nuovo log Docs, Game invariato dal precedente controllo. Le PR sono aperte. Log Windows e zero artefatti confermano l'assenza di build in quella corsa. Resta UE 5.6. Qualsiasi passaggio a 5.8 richiede una decisione e prove distinte |

## Ingresso campagna · 17 dicembre, dalle 17:34 UTC

00 lavora sul ramo esclusivamente locale `feature/00-campaign-entry-staging` nei tre repository da Docs 819aa5f, Game 38a7e27, Tools ccb1114. I candidati precedenti sono congelati.

| Area | Responsabile | Percorsi e dipendenze |
|---|---|---|
| Ripresa da Valdris e limite della preview | 00 con 01/06/16/17/20 | Game World/EidolonCampaignEntry.h, World/EidolonValdrisPrologueGameMode, EidolonCampaignSubsystem, Dungeons/EidolonAuthoredAbyssGameMode e relativi test. Nessun cambio a salvataggi, calendario della storia o percorsi Continuation |
| Campagna | Chat 4 | Lotti A–D su percorsi isolati. Nessun ramo di continuazione identificato al controllo. 00 consegna la lettura dello stato e il vincolo sui pacchetti |
| Verifica R1 | 00 con 11/18/20 | Tools, controllo locale dei materiali consegnati. R2 e R3 esclusi dal primo innesto. Nessun cambiamento ai master |
| Web | Solo chat 3 | [Tools #18](https://github.com/eidolon-game/eidolon-tools/pull/18) in bozza, feature/web-prima-discesa d63d3a40c32b505a7c75530cfdb6292fdf139761 su b0b03fc. Verificato il perimetro dei 18 nuovi file e letto il passaggio web. Il produttore segnala un 403 alla creazione del repository, pubblicazione non verificata. Nessuna azione Pages da 00 |

**C14 · QA di QA indipendente, Game #30.** 00 con 01/06/20 riserva in questo incremento le sole sonde Development del personaggio, sottosistema e Valdris, più la verifica dei log in Tools. 19 conserva la proprietà di packaging, PR e workflow. Nessuna acquisizione del desktop. Conservare le sessioni diagnostiche e i salvataggi sintetici su host di prova dedicato. Lo smoke di 19 rimane distinto dal gate di accettazione di 20.

**C15 · Campagna 08.** [Rapporto e risposta ai sei innesti](handoff/08-integration.md). La consegna testuale sostituisce la proposta dei nomi di ramo iniziali. Nessuna patch disponibile nella copia separata. Conservare il percorso breve. [Limiti di cook e prove](verification-entry.md).

**C16 · Demo web.** Alle 17:48 UTC Tools #18 in bozza a `4d3f5ef714d75e71022664cf3991410ad907ff43`. Nuovo delta limitato a docs/handoff/web.md, publish.py e test_publish.py nel perimetro di chat 3. Il coordinamento ha poi confermato la creazione separata del repository web. Superata la segnalazione storica di blocco alla creazione. Nessuna deduzione di deploy o giocabilità da questo aggiornamento. Web resta estraneo a Unreal.

**C17 · R4.** [Passaggio visivo aggiornato e digest attesi](handoff/visual-review-02.md). Library identifica i due ZIP. R4 su b0b03fc richiede R1, resta esclusa R2. Nessuna nuova autorizzazione di pubblicazione.
