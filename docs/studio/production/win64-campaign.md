# Prima Discesa · Campaign Win64 UE 5.6

18 dicembre 2026 UTC · **Win64 bloccato in attesa di un host gratuito autorizzato.** Nel pacchetto Development senza Editor, partire da una partita pulita, terminare la Prima Discesa fino a Noah, uscire e verificare lo stesso checkpoint prima di parlare con Riven in un secondo processo. Solo risorse autorizzate senza costi. Questo registro conserva gli esiti e le prove del traguardo Win64.

## Coordinamento prima delle modifiche

Integrazione 00 su worktree locali separati `integration/00-prima-discesa-win64`. Il titolare di un percorso comune conserva il suo ramo. Nessun contatto esterno presunto. Consultare [indice](coordination-first-descent.md) e [conflitti](qa-entry/conflicts-08.md) prima di applicare differenze.

|Area e base locale|Responsabilità riservata su questo ramo|Dipendenza o esclusione|
|---|---|---|
|Game `d22cbb04eada752002858621ab3ec098ff1a6f48`|00, sole tracce QA Development dei GameMode Valdris e Abisso, fixture standalone e handoff 00|08 e 06 conservano quest e persistenza. Nessuna modifica al salvataggio, nessun innesto Route. 19 conserva build, launcher e workflow|
|Tools `17c09447a56646c309cd2638013fc2a72e224a1f`|00 → 20, controllo opzionale di due log completi, test e handoff 00|Mantenere anche la prova breve. Nessuna modifica ad asset o rig|
|Docs `33522e89309d85b0f8778048912c5873f1e339c7`|00, registro, indice, QA e consegna su questo ramo|19 build e 20 prova grafica su host idoneo. Demo web separata|

I tre HEAD discendono dalle copie locali di integration/studio. Raccordo V1 già incluso con f2190c8 e d22cbb0. Gli 11 casi confrontati con le fixture testuali di 08 non autorizzano a considerare disponibile Game 5791c74. Le proposte visive rimangono escluse, compreso lo scambio dei telai R9 da verificare in gioco. Nessuna reimportazione delle PR 4–6 o 30. Il kit Ingresso resta congelato.

## Decisione di integrazione

Il controllo Ingresso si fermava alla Gilda. Per accettare la Prima Discesa servono anche il ritorno registrato da Valdris, il dormitorio, Noah e la ripresa al capitolo 3 prima di Riven. Richiedere Riven o il capitolo 4 cambierebbe la fine della prova e coinvolgerebbe gli innesti di 08. Il collaudo di quel confine resta separato. Manteniamo il controllo breve per isolare gli errori iniziali.

Su Game `c04ceac48098cd278692f2b53e49cfa4fbefa006` si aggiungono soltanto ricevute Development per un profilo sintetico, dopo il collegamento della mappa e la conferma dello stato. Il controllo finale richiede il giocattolo, Noah, la memoria di famiglia, i capitoli 1 e 2 risolti e lo stato precedente a Riven. Lo schema di salvataggio resta invariato. In Tools `72bf774006288e5ac8bad9e303a76351c17d7fb5` la modalità `--first-descent` aggiunge il confronto SHA-256 di due copie diverse dello stesso slot sintetico, dopo ogni uscita. Senza copie, riavvio reale e riscontro visivo non c'è accettazione. Il parser verifica la coerenza dei dati forniti e non certifica la loro origine.

## Verifiche locali ripetibili

Da ciascun repository pulito, Python 3.10+, C++17 e PowerShell 7. Le prove sono eseguite su Linux x86_64. Le fixture di mondo e persistenza usano sostituti in memoria.

|Da|Comando|Esito e log|
|---|---|---|
|Game|`python3 -B scripts/verify_portable.py`|[16 test Python, 26 suite C++17](evidence-campaign/game-portable.log). Incluse le funzioni reali di commit da un seme del capitolo 1, con otto scritture riuscite, errore prima di Noah, retry e 29 campi uguali su una nuova istanza|
|Game|`ENTRY_SANITIZE=1 python3 -B tests/test_chapter_four_handoff.py -v`|[Prova con sanitizer e 11 confronti 08 testuali](evidence-campaign/game-sanitize.log)|
|Game|`pwsh -NoProfile -File tests/test_campaign_cook.ps1`|[11 casi di manifest simulati](evidence-campaign/cook-fixture.log), Valdris più 21 piani. Nessun cook reale|
|Tools|`python3 -B -m unittest discover -s tests -v`|[13 test](evidence-campaign/tools.log), inclusi eventi mancanti, doppioni, mappa, stato o slot diversi e mancato secondo avvio|
|Tools|`python3 -B scripts/validate_project.py ../eidolon-game`|[Struttura conforme](evidence-campaign/layout.log)|

## Blocco e passaggio 00 → 19 → 20

Alle 09:16 UTC il cloud assegnato resta Linux x86_64, senza UE_ROOT. La configurazione dell’istanza coincide con l’ultima versione disponibile. Il desktop remoto appartiene a questa istanza Linux. Nessun nuovo ramo locale o handoff di build visibile. Lo [stato dei runner visibili](cloud-win64/README.md) non dimostra l'esistenza di un host gratuito e autorizzato. Non è stato lanciato un altro probe. Serve accesso a un host di prova Windows x64 già predisposto con UE 5.6 e toolchain, con desktop grafico e GPU per il gioco. Un servizio di build da solo non copre il playtest. Conservare log e salvataggi sintetici su quell'host. Non allegare dati personali o immagini del monitor.

Riprendere dal [controllo dell’host e build Campaign](qa-campaign/WIN64.md) quando 19 dispone della macchina e dell’accesso autorizzato al kit. Non servono altri test simulati per sbloccare questa fase. Il kit Campaign contiene WIN64.md nella radice estratta. Usare quel file per il comando corrente, ignorando le guide della precedente variante Ingresso. Sono in attesa compilazione UE, generazione, automazione, cook, packaging, lancio dal .bat, osservazione e ripresa in un processo nuovo. Annotare qui SHA Game e ZIP, Build.version, hardware, lingua e input, esiti, tempi, posizione privata dei due log, receipt.json e riscontro umano. Nessuna pubblicazione.

## Consegna del 18 dicembre · 09:09 UTC

**Sorgenti e kit verificati offline. Campaign Win64 non compilata e non giocata.** Il file privato è `Eidolon-Win64-Campaign-UE56.zip`, 400.485.064 byte. SHA-256 esterno da confrontare prima dell'estrazione

```text
bb9b9f2a0e6ba0f020c4d05c369f0c0d46113ed590186c8ab6e420046b87f463
```

[Guida di ripristino](qa-campaign/LEGGIMI.md) · [Guida di build e gioco](qa-campaign/WIN64.md) · [Manifest, versioni e hash Git](kit-campaign/manifest.json) · [SHA-256 dei file dello ZIP](kit-campaign/SHA256SUMS). Questi comandi si eseguono dalla cartella estratta. L'assemblaggio preleva i file QA da più directory del commit Docs. Il vecchio kit Ingresso ed4399e2… resta intatto e non è necessario.

|Repository nel kit|SHA completo|Contenuto|
|---|---|---|
|Game|c04ceac48098cd278692f2b53e49cfa4fbefa006|Prologo, diagnostica completa, raccordo V1 isolato|
|Tools|72bf774006288e5ac8bad9e303a76351c17d7fb5|Controllo dei log e delle copie dello slot|
|Docs sorgenti|24961c68e72d212ea56bb0470be5573670a8de39|Stato, decisioni e log portabili|
|Docs QA|341c3e17f8f9950f7e21c850eddb9fee3167e548|Comandi di verifica e prove, preflight e procedura guidata|

I checkout ripristinati usano `rc/00-first-descent` in detached HEAD. Il bundle Docs contiene anche `qa/00-first-descent`, discendente di Docs sorgenti e del fascicolo iniziale c588057. In questo modo la provenienza può fissare tre SHA senza riferirsi al proprio hash. Questo consuntivo è successivo all'archivio. I riferimenti 08 E/F e authoring, Game 5791c74, R1–R4, R6 Tools 77860a7 e R9 non rappresentano patch installate. Nessun invio ad altri collaboratori.

|Controllo|Evidenza locale|
|---|---|
|Assemblaggio e contenuto|[Creazione](evidence-campaign/pack.log), [screening degli oggetti](evidence-campaign/scan.log) senza corrispondenze per firme di credenziali note, puntatori LFS e binari inattesi. Screening euristico, nessuna distribuzione autorizzata.|
|Ripristino a vuoto|[Tre repository e tree verificati](evidence-campaign/restore.log), nessun remoto e nessun prerequisito Git esterno. Il valore archives_checked=false si riferisce ai vecchi ZIP incrementali non usati.|
|Riproducibilità|[Seconda generazione dai checkout ripristinati](evidence-campaign/repack.log) con Python 3.12.14 e Git 2.56.1, identica byte per byte. [Clone pulito e sintassi PowerShell delle guide](evidence-campaign/clone.log), [bundle alterato respinto](evidence-campaign/corruption.log).|
|Build su host simulato|[19 casi](evidence-campaign/host-fixture.log) via `python3 -B -m unittest discover -s cloud-win64 -v` da production sul commit QA. Controllo host, versione 5.6, SHA, spazio, ordine e arresto prima di eseguire materiale incompatibile.|
|Script di prova|[Fixture PowerShell 7](evidence-campaign/prova-fixture.log) via `pwsh -NoProfile -File test_prova.ps1` dal kit. Avvii simulati, due copie e rifiuto di slot assente o ambiguo.|
|Collegamento delle prove|[31 rifiuti previsti e controlli positivi](evidence-campaign/qa-receipt.log) via `python -B qa-entry/regress.py ../Candidato` dal kit. Archivio fittizio inerte, log e byte inventati per il test. Nessun gameplay.|

Per rigenerare il kit dai tre repository di lavoro dello stesso workspace, dalla loro directory comune eseguire `python3 -B eidolon-docs/production/kit-campaign/make_kit.py . nuovo.zip` con i riferimenti sopra. Per rigenerarlo dai soli checkout ripristinati usare la copia di make_kit.py presente nella radice dello ZIP. Non modificare i file dei candidati.

### Verbale da completare su host di prova

|Fase|Stato al 18 dicembre|Riferimento da registrare|
|---|---|---|
|19 · Build e cook|Bloccata|Build.version, toolchain, SHA Game e ZIP giocabile, 22 mappe, automazione e log Studio|
|20 · Lanciatore|Non eseguita|Valdris controllabile, senza Editor, sessione grafica, GPU, lingua e input|
|20 · Prima Discesa|Non eseguita|Due Crawler, anomalia, ritorno, dormitorio, Noah, capitolo 3 prima di Riven e prima uscita|
|20 · Ripresa|Non eseguita|Nuovo processo, stesso slot, 3/7/1 e meet_riven, hash uguali, percorsi locali di first.log, second.log, receipt.json e osservazioni.txt|
|00 · Accettazione|Aperta|Confronto fra osservazioni, provenienza e ricevuta. La matrice IT/EN e tastiera/controller resta da collaudare|

## 00 → 20 · Prova tra processi del produttore e del lettore

Coordinamento del 18 dicembre 2026 UTC, prima delle modifiche. Sul ramo locale `integration/00-prima-discesa-win64` 00 riserva in Docs `production/qa-campaign/restart/`, il registro, l'indice, le evidenze e il proprio handoff. Game c04ceac, Tools 72bf774, il kit bb9b9f2a… e le procedure di 19 rimangono in sola lettura. Nessun aggiornamento locale successivo da 08 o 19. Il contesto di continuazione conferma l'obiettivo Win64. Nessun accesso aggiuntivo a un host idoneo.

### Riavvio standalone con le tracce Development

Docs `4acd7e32eeb179d64d6f01d561095b6d40b395dc` · [Test](qa-campaign/restart/restart.py) · [Log](evidence-campaign/restart.log) · [ASan e UBSan](evidence-campaign/restart-sanitize.log).

La prova precedente eseguiva il produttore con le tracce disattivate. Il lettore lavorava su log scritti a mano. Per individuare disaccordi fra i due, la nuova prova compila in una cartella temporanea le funzioni del candidato con UE_BUILD_DEVELOPMENT attivo. Riusa l'estrattore di Game e l'header della sonda. Esegue Initialize e Deinitialize, le interazioni di Valdris, le conferme dei due Crawler, l'anomalia e il ritorno. Il primo processo termina prima di avviare il secondo. I messaggi emessi passano al comando Tools `check_campaign_resume.py --first-descent` invariato.

Il controllo positivo ha osservato otto scritture, una lettura, due PID distinti, Noah e la ripresa 3/7/1 con meet_riven. La ricodifica dei 29 campi attivi del nuovo processo corrisponde al file del primo. Le due esecuzioni hanno prodotto lo stesso SHA-256 del formato di test `1f32070436ea43a7ab27c738b40e959946719140b9479bb640137e07ff5e6eba`. Nessun errore rilevato dai sanitizer.

- Una perdita di family_before_noah in memoria viene respinta anche con capitolo, cursore, revisione e file invariati.
- Un profilo diverso e un checkpoint troncato non passano il controllo. Sul checkpoint troncato la scrittura successiva viene bloccata. Un identificatore invalido non abilita lo slot ordinario.
- Una seconda conferma del primo Crawler non vale per il secondo. Il dormitorio precede Noah.

Per ripetere da Docs sul ramo di integrazione usare i checkout puliti ripristinati dal kit, Python 3.10+ e un compilatore C++17. Prova svolta su Linux con GCC 14.2.0 e Python 3.12.14. Impostare la prima riga sul percorso effettivo della cartella contenente i tre checkout.

```sh
ROOT='./Candidato'
python3 -B production/qa-campaign/restart/restart.py "$ROOT"
python3 -B production/qa-campaign/restart/restart.py "$ROOT" --sanitize
```

**Limite.** I due processi sono piccoli programmi C++ di test. Le mappe sono considerate già collegate. Attori, interazioni spaziali, sconfitta dei nemici, movimento, servizi di piattaforma e codec testuale sono simulati. Il parametro del pacchetto riceve byte inerti per la sola funzione di hash. Non ci sono file SaveGame Unreal, esecuzione del launcher, finestra, rendering o convalida Win64. Nessun aggiornamento del kit richiesto. Resta necessario l'host gratuito descritto nel verbale.

### R11 · 18 dicembre 2026 · 00 → 12/17/18/20 · in attesa dello ZIP

Nessuna altra presa in carico R11 visibile nei registri o rami locali. Letto il passaggio privato, righe 1–93. L'unico trasferimento del pacchetto R11 tramite Library non si è concluso. Il lettore ha indicato di non riprovare. Accesso ai byte non confermato, nessun checksum verificato, nessuna patch provata o applicata. Quando sarà disponibile una copia autorizzata, controllare SHA256SUMS e i digest di telaio, anta e report contro il Markdown. Provare esclusivamente `git apply --check 19-veyr-fbx.patch` su copia separata di Tools `b0b03fccc9dc76cc0334e08ba75d9e24e3578315` e verificare a parte la compatibilità con `72bf774`. Il produttore indica `c22c632` per la consegna e `4c4a65e` per il codice. Escludere la patch Docs 20.

Mantenere la coppia `candidate/models/SM_Veyr_HouseDoor_{Frame,Leaf}.fbx` separata da `input` e dagli import di produzione. Consentire solo i due percorsi esatti in una destinazione di prova dedicata a Casa Veyr, senza sostituzione per nome o import ricorsivo. In Game `c04ceac`, conservare il volume `abyss_001_combat_gate` e la grata `abyss_001_grate` di `scripts/create_first_descent_floor.py` (173, 196), collegati da `Source/Eidolon/EidolonAbyssFloorGameMode.cpp` (123, 125). Nessuna modifica al candidato o al kit Win64. Import, collisioni e navmesh UE 5.6 restano da verificare.
