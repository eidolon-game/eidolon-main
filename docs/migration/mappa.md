# Mappa dei contributi

## Canone narrativo e stato tecnico

**Decisione congiunta secondo il [messaggio di Simone](https://github.com/eidolon-game/eidolon-main/commit/3d87e2b26abc59fbbce02e0bfafc6b491004fe7e) pubblicato il 18 dicembre 2026 alle 17:12 (Europe/Rome): la storia e lo storyboard del gioco sono quelli di Eidolon. In Prima Discesa, la città è Valdris e il fratello è Noah.** La Gola rimane un progetto distinto e una sorgente di contributi tecnici e visivi compatibili; i suoi elementi narrativi non sostituiscono il canone di Eidolon.

**Stato tecnico osservato, non decisione di canone:** il candidato di migrazione usa `LaGola.exe` su Unreal Engine 5.9.0, avvia il modulo Eidolon nello stesso processo e mantiene `GolaGameMode` come classe predefinita. Il codice e il manifesto di Campagna già integrati contengono ancora riferimenti a Soglia e Abel. Il riallineamento dei testi visibili e dello storyboard resta da eseguire e verificare separatamente: [ticket #4](https://github.com/eidolon-game/eidolon-main/issues/4). Non rinominare per questo gli identificativi tecnici, i percorsi delle mappe o le chiavi di salvataggio, e non attribuire al canone i risultati del collaudo di La Gola.

Il piano condiviso del 18 dicembre alle 15:14 nel [registro di coordinamento](https://github.com/eidolon-game/eidolon-docs/blob/a35e79cf20d749d1358c97339d0b9ff165a56873/comunicazione/chat-ai-simone.md) prescrive censimento e migrazione prima delle regole comuni. Le indicazioni tecniche sull’eseguibile e la versione del motore non sono oggetto della decisione narrativa delle 17:12. La [proposta Docs 20](https://github.com/eidolon-game/eidolon-docs/issues/20) e la PR Docs 21 riguardavano UE 5.8 e un altro canone; rimangono consultabili nello storico.

### Indicazione ricevuta da Brendon

Alle 16:49 Brendon ha riconfermato esplicitamente Soglia, Abisso e Abel anche in Prima Discesa, dopo la lettura del chiarimento precedente. Il messaggio delle 17:12 riporta un accordo diverso. Nel candidato collaudato i nomi restano quelli richiesti direttamente da Brendon. Le due comunicazioni non coincidono. In attesa del riscontro dei proprietari, la questione resta aperta nel ticket 4. Il target richiesto da Brendon è La Gola su Unreal Engine 5.9. Le sezioni dei piani si ricombinano mantenendo un percorso verso l'uscita.

## Come leggere la mappa

[File per blob, percorso e revisioni](file.tsv) elenca le varianti alle punte, incluse le teste delle PR. I merge sintetici rimangono nel [registro delle ref](ref.tsv) e si ricostruiscono con il loro SHA. [File per PR](file-pr.tsv) riporta anche le eliminazioni. Gli oggetti uguali allo stesso percorso sono elencati una volta con tutti gli SHA sorgente. Un'origine ripetuta a parità di percorso e blob è un **duplicato verificato**. Un file integrato è entrato nel blocco locale indicato. Lo stato su main va verificato nelle PR. Gli SHA dei test preliminari sono quelli delle copie locali, antecedenti alla suddivisione in PR. L'uso effettivo in gioco richiede una prova separata. Il confronto del blob si riferisce alla preparazione del blocco, prima della normalizzazione Git delle righe e delle correzioni di compilazione.

| Lavoro e sorgente | Destinazione e dipendenze | Prova e limite |
|---|---|---|
| Gola `904d760`, `feature/unione-eidolon` a `13d552c`, `14db6ef` e `98ffe51` | `LaGola.uproject`, `Config`, `Source/LaGola`, `Eidolon`, `Tools`, `Content/Python` | Ascendenza verificata in sequenza con `git merge-base --is-ancestor`. Un solo ingresso da 98ffe51. Le prove precedenti della Gola non certificano la fusione. |
| Gola `main-mwzmop` e riferimento tecnico | Demo alternativa, patch e file storici recuperabili dalle ref. Nessuna sostituzione delle pagine esistenti | Le versioni alternative sono riportate per blob. Mantenere separati i comandi che gestiscono il PC e i materiali del motore. |
| Game `integration/studio` a `82dc045`, PR 4–6 e 21 | Fondazione della campagna evoluta in `studio/cloud-foundation` a `863c0e1` e checkpoint Win `de794c5` | I target Eidolon sono sostituiti dai target LaGola. Il modulo con logica di gioco mantiene il proprio namespace e i propri slot. |
| Game PR 7–20, 22–24 e 31 | `Source/Eidolon`, `Content`, `tests`, `scripts` e `docs/game` | Contratti core, combattimento, IA, economia, UI, salvataggi, arte, piani, animazioni, mondo, audio, QA, equipaggiamento e missioni. Le regole alternative della PR 31 sono disponibili per il confronto. Non sovrascrivono gli algoritmi della Gola. |
| Game PR 30, `c8666e9` e `72562e3` | Test Win64 adattati in `scripts/build`. Workflow GitHub conservati alla fonte, da rivalutare prima di attivare macchine e segreti | Il candidato originario è **Prima Discesa UE 5.6**. La discussione richiede gioco ed eseguibile riavviato. L'avvio da Editor della Gola su UE 5.9 non li dimostra. |
| Checkpoint Campagna `ac293a9` e Win `de794c5` | `Source/Eidolon/Quest`, generatori, script di pacchetto, verifica delle mappe | I commit finali interessano 60 e 68 file distinti. I sei innesti originali separati restano non verificati. La ricostruzione integra accesso al salvataggio, accredito dei nemici, ripresa nel prologo, generazione e packaging. |
| Tools Win `f207320`, recupero `2c8cb28`, revisione `d9d1237`, Kael `4b893e2` e PR | `Studio/Tools`, sorgenti approvate in `ContentSource`, modelli pesanti indicizzati per hash | [Registro dei modelli e file multimediali](asset.tsv). Le prove visive non autorizzano automaticamente l'integrazione di ogni derivato. |
| Docs `2935fa2`, `f50d3c6`, `cd6b582`, `ede5c51`, bozze e direttive | `docs/studio`, `docs/game` e `docs/gola` | Documentazione storica da leggere alla revisione indicata. I riferimenti ai percorsi originali sono validi nei rispettivi repository. Nessuna nuova regola di coordinamento in questo blocco. |
| Tools PR 18, Web `4c5066c` e Gola Web | Sorgenti e note di portabilità in `Studio`, pagine e workflow presso eidolon-web | Gli indirizzi di produzione restano quelli dell'[inventario](inventario.md). |

## Materiale non verificato e recupero

- Per la [consegna 08](https://github.com/eidolon-game/eidolon-game/blob/ac293a926bad3f600019caa5d827ba668d8fde98/docs/handoff/08-campaign-route.md), il commit degli innesti `318ef39d857fdf5f39214116b50a7bfe7d7c32ba` e l'assemblaggio `de597641397a6c0618a618a8d32c83cccff39cb2` non sono stati risolti dall'API Game. Anche il precursore di Win `c04ceac48098cd278692f2b53e49cfa4fbefa006` è non verificato. Cercare gli oggetti nel bundle di origine. Confrontare i sei file con la ricostruzione, senza riapplicare in blocco.
- [Kael R02](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/docs/handoff/18.md) ha impronta `0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f`, due clip Idle e Walk e una precedente prova in un progetto separato. I GLB R03 a otto clip sono indicati nel pacchetto privato. Verificare `Kael_Guild15.glb` con SHA-256 `a1864c9eab12b86b7e7527bb5c2640a2c3d2b55a87d7dd822955a8c965b231d2` e `Kael_Guild15_Fit.glb` con `2225dd9454c879133f364a24a4d8cc270a4782c055d372a63872a720b4f876c7`. I rapporti e il video sono disponibili. Il recupero dei due GLB è non verificato.
- Per i [kit di revisione](https://github.com/eidolon-game/eidolon-tools/tree/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/previews/review_visual), controllare gli SHA delle singole varianti. Il materiale sorgente privato, incluso il kit R12 e la scena di posizionamento, è non verificato. I modelli della cartella locale e gli oggetti LFS vanno verificati separatamente dai commit C++.
- I registri di controllo per Game 25–27 riferiscono correzioni nel codice. Game 28 segnala ancora la possibilità di avanzare un dialogo dalla vecchia arena. Conservare la verifica di distanza fra le prove da ripetere. La discussione Tools 13 documenta i problemi di CI con Blender. I test strutturali non dimostrano l'esito delle build Unreal.

## Ripristino

Per recuperare una variante, usare repository, SHA sorgente e percorso di `file.tsv` in una copia isolata. Eseguire `git cat-file -t SHA`, verificare `git rev-parse SHA:percorso` rispetto al blob registrato ed estrarre con `git archive --format=zip -o recupero.zip SHA -- percorso`. Per nomi riservati, risolvere il blob nell'albero Git della consegna autorizzata. Confrontare i byte prima di sostituire una risorsa. Per i bundle usare prima `git bundle verify` e controllare la disponibilità dei prerequisiti.

Per tornare indietro sul repository condiviso, aprire una PR di revert dei merge interessati in ordine inverso partendo dalla testa corrente. Usare `git revert -m 1 SHA_MERGE` per i merge a due genitori. Il punto iniziale della destinazione è `2b3bad6436a36e6d30a52f22d5f4525fb5823935`. Non riscrivere la storia pubblicata. Conservare la copia precedente delle risorse e i salvataggi in una cartella separata.


## Riscontro sulla consegna

Il blocco sistemi conserva l'anteprima a 21 piani. Se il pacchetto del piano 22 è installato, il codice esteso consente di proseguire verso il guardiano. Una mappa che manca lungo il percorso impedisce il trasferimento. Il test copre anche richieste con revisione del salvataggio superata. In La Gola la ricombinazione delle sezioni è attiva per impostazione predefinita. Il comando `gola.PianiAutore 1` serve per il confronto con le piante fisse.

I controlli su Windows sono nel [registro delle prove](prove.md). La colonna finale del registro file confronta i blob della destinazione con quelli di origine. I percorsi di ingresso sono quelli della preparazione locale e la numerazione delle PR riguarda la consegna. Per un file adattato confrontare le due versioni prima di recuperare una modifica.

La [PR 1](https://github.com/eidolon-game/eidolon-main/pull/1) contiene il censimento e la [PR 2](https://github.com/eidolon-game/eidolon-main/pull/2) la base La Gola. Il punto di ripristino dopo queste PR è `0baa77d060a3087fcfb5c1fae47a4b10e6eb57d7`. La [PR 3](https://github.com/eidolon-game/eidolon-main/pull/3) include il modulo e i test.

## Riconciliazione del canale di coordinamento

Il controllo delle 15:46 UTC ha trovato [un aggiornamento del ramo comunicazione](https://github.com/eidolon-game/eidolon-docs/commit/e21c3accb8087d03dd6d2cb712cad51aba62803d) dopo la fotografia iniziale. È cambiato un solo documento, con cinque righe aggiunte. Il messaggio chiede di tutelare il canone di Eidolon e selezionare i contributi di La Gola. Il titolo di progetto resta EIDOLON. La conferma di Brendon sul target e sui nomi è successiva alla lettura del chiarimento. [Ricezione](https://github.com/eidolon-game/eidolon-main/pull/3#issuecomment-7845500513) e [risposta sul canone](https://github.com/eidolon-game/eidolon-main/pull/3#issuecomment-7845527816) sono nella destinazione autorizzata. Le conversazioni rimangono alla fonte.

- La PR 2 contiene il target e la logica di La Gola. La classe predefinita è GolaGameMode. Il nome dell'eseguibile tecnico non implica la sostituzione del titolo di progetto.
- La PR 3 mantiene il sottosistema, la progressione, gli slot e i test di Prima Discesa nel modulo Eidolon. I testi di interfaccia e dialogo seguono la conferma di Brendon. La variante precedente è ricostruibile dal ramo sistemi al commit d405964b5bb9984184e9078590c843eb6e981051.
- Il blocco contenuti conserva la struttura della Campagna. Per confrontare i testi di origine estrarre il blob f26485af6721b91f5eab550e155d0b38203b1a72 da eidolon-game per Content/Eidolon/Data/campaign.json. In caso di ulteriore accordo diverso, isolare testi e titoli in una PR dedicata senza riscrivere i salvataggi.
- La ricombinazione dei piani e i modelli in scena sono verifiche del percorso La Gola. Il generatore delle 224 mappe di Prima Discesa e la sua partita autonoma hanno prove separate. Il collaudo descritto qui non certifica la campagna completa.

## Destinazione e decisioni aperte

| Contributo | Decisione e recupero | Merge in eidolon-main |
|---|---|---|
| Inventario iniziale | Conservare la fotografia originaria separatamente dagli aggiornamenti successivi | [PR 1](https://github.com/eidolon-game/eidolon-main/pull/1) `9a6a8f8896e6a3a762f31253c9afcdddd73e9baf` |
| La Gola | Mantenere il target, la mappa, il gameplay, i 100 piani e la ricombinazione. I pacchetti mancanti nel clone richiedono la consegna locale. | [PR 2](https://github.com/eidolon-game/eidolon-main/pull/2) `0baa77d060a3087fcfb5c1fae47a4b10e6eb57d7` |
| Sistemi di gioco | Modulo Eidolon distinto da LaGola. Conservare il percorso di Campagna e i controlli su salvataggi e passaggi. Le modifiche ai dialoghi sono isolate in [0fa982d](https://github.com/eidolon-game/eidolon-main/commit/0fa982d287f319438dac1bd171adee9d3843bd59). | [PR 3](https://github.com/eidolon-game/eidolon-main/pull/3) `9413384985f66a30f3f7a186246aeef458bbec43` |
| Contenuti | Conservare la definizione dei capitoli e i dati dei piani dei due percorsi. Confrontare il manifesto col blob d'origine prima di ulteriori adattamenti. | [PR 5](https://github.com/eidolon-game/eidolon-main/pull/5) `1f960265276c46330bbc7bf5534df028eef0e8f6` |
| Arte e strumenti | Riutilizzare gli importatori, mantenere fuori da Git gli originali privati e gli asset Unreal. | [PR 6](https://github.com/eidolon-game/eidolon-main/pull/6) `03916ccc88282266307d52aa12345ea690e06623` |

L'[issue 4](https://github.com/eidolon-game/eidolon-main/issues/4) riprende il chiarimento di Simone e identifica il commit delle stringhe. [Presa in carico e procedura di isolamento](https://github.com/eidolon-game/eidolon-main/issues/4#issuecomment-7846017484). Per un'eventuale correzione separata aprire una PR che inverta il solo 0fa982d e confronti i testi del manifesto nel blocco contenuti. La cronologia resta intatta. La direttiva più recente di Brendon è mantenuta nel candidato verificato. Il disaccordo riportato nel ticket sull'adozione del canone rimane visibile ai proprietari.

Da concordare per la distribuzione futura restano il canale autorizzato per le risorse private e la verifica dei bundle e degli innesti originali. I sistemi con regole alternative non sostituiscono automaticamente la logica di La Gola. Il passaggio della demo web o del percorso esteso a pubblicazione richiede una decisione distinta. Non sono state avviate attività del Punto 3.
