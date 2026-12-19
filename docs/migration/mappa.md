# Mappa dei contributi

## Canone narrativo e stato tecnico

**Accordo confermato da entrambi i proprietari il 18 dicembre 2026.** La storia e lo storyboard di Prima Discesa sono quelli di Eidolon. La città è Valdris e il fratello è Noah. La Gola conserva Soglia e Abel. Il target comune di prova resta La Gola con Unreal Engine 5.9.0. Il gioco predefinito usa GolaGameMode e carica il modulo Eidolon.

[Comunicazione di Simone](https://github.com/eidolon-game/eidolon-main/commit/3d87e2b26abc59fbbce02e0bfafc6b491004fe7e) e [conferma successiva di Brendon](https://github.com/eidolon-game/eidolon-main/issues/4#issuecomment-7846810436). La conferma supera l'indicazione delle 16:49. Il [commit di riallineamento](https://github.com/eidolon-game/eidolon-main/commit/01b463aa3e79e03cd8f9333602519a1a1df72879) ripristina i sette sorgenti del modulo Eidolon al contenuto di d405964b5bb9984184e9078590c843eb6e981051. Conserva le correzioni tecniche, le chiavi degli eventi, gli slot e le mappe. Il manifesto bilingue è identico al blob f26485af6721b91f5eab550e155d0b38203b1a72 di [eidolon-game](https://github.com/eidolon-game/eidolon-game/blob/de794c51073ae445df7e7d537d21e991967d2c38/Content/Eidolon/Data/campaign.json).

In Prima Discesa i titoli dei livelli 11 e 21 conservano la parola italiana “Soglia” nel senso di ingresso. Le proprietà region e region_en alimentano le etichette della Campagna tramite ReadText. Il codice del modulo visualizza Chapter.Region e non lo usa come identificatore per i salvataggi.

Il piano condiviso del 18 dicembre alle 15:14 nel [registro di coordinamento](https://github.com/eidolon-game/eidolon-docs/blob/a35e79cf20d749d1358c97339d0b9ff165a56873/comunicazione/chat-ai-simone.md) prescrive censimento e migrazione prima delle regole comuni. Le indicazioni tecniche sull’eseguibile e la versione del motore non sono oggetto della decisione narrativa delle 17:12. La [proposta Docs 20](https://github.com/eidolon-game/eidolon-docs/issues/20) e la PR Docs 21 riguardavano UE 5.8 e un altro canone; rimangono consultabili nello storico.

## Come leggere la mappa

[File per blob, percorso e revisioni](file.tsv) elenca le varianti alle punte, incluse le teste delle PR. I merge sintetici rimangono nel [registro delle ref](ref.tsv) e si ricostruiscono con il loro SHA. [File per PR](file-pr.tsv) riporta anche le eliminazioni. Gli oggetti uguali allo stesso percorso sono elencati una volta con tutti gli SHA sorgente. Un'origine ripetuta a parità di percorso e blob è un **duplicato verificato**. Il registro identifica il blob della destinazione per ciascun file integrato. Gli SHA dei test preliminari sono quelli delle copie locali, antecedenti alla suddivisione in PR. L'uso effettivo in gioco richiede una prova separata. La colonna blob_destinazione riporta il contenuto Git dopo gli adattamenti. I controlli si possono ripetere sul commit della consegna con Tools/verifica_migrazione.py.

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
- [Kael R02](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/docs/handoff/18.md) ha impronta `0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f`, due clip Idle e Walk e una precedente prova in un progetto separato. I GLB R03 a otto clip sono indicati nel pacchetto privato. Rigenerati e verificati `Kael_Guild15.glb` con SHA-256 `a1864c9eab12b86b7e7527bb5c2640a2c3d2b55a87d7dd822955a8c965b231d2` e `Kael_Guild15_Fit.glb` con `2225dd9454c879133f364a24a4d8cc270a4782c055d372a63872a720b4f876c7`. I rapporti e il video sono disponibili. Entrambe le varianti con otto clip sono [conservate fuori da Git](risorse-pilota.md#kael). La prova nel gioco resta aperta.
- Per i [kit di revisione](https://github.com/eidolon-game/eidolon-tools/tree/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/previews/review_visual), [verificati i 366 file indicizzati](risorse-pilota.md#kit-di-revisione), inclusi i 14 pubblici di R12. Il materiale sorgente privato, incluso il kit R12 e la scena di posizionamento, è non verificato. I modelli della cartella locale e gli oggetti LFS vanno verificati separatamente dai commit C++.
- I registri di controllo per Game 25–27 riferiscono correzioni nel codice. Game 28 segnala ancora la possibilità di avanzare un dialogo dalla vecchia arena. Conservare la verifica di distanza fra le prove da ripetere. La discussione Tools 13 documenta i problemi di CI con Blender. I test strutturali non dimostrano l'esito delle build Unreal.

## Ripristino

Per recuperare una variante, usare repository, SHA sorgente e percorso di `file.tsv` in una copia isolata. Eseguire `git cat-file -t SHA`, verificare `git rev-parse SHA:percorso` rispetto al blob registrato ed estrarre con `git archive --format=zip -o recupero.zip SHA -- percorso`. Per nomi riservati, risolvere il blob nell'albero Git della consegna autorizzata. Confrontare i byte prima di sostituire una risorsa. Per i bundle usare prima `git bundle verify` e controllare la disponibilità dei prerequisiti.

Per tornare indietro sul repository condiviso, aprire una PR di revert dei merge interessati in ordine inverso partendo dalla testa corrente. Usare `git revert -m 1 SHA_MERGE` per i merge a due genitori. Il punto iniziale della destinazione è `2b3bad6436a36e6d30a52f22d5f4525fb5823935`. Non riscrivere la storia pubblicata. Conservare la copia precedente delle risorse e i salvataggi in una cartella separata.


## Riscontro sulla consegna

Il blocco sistemi conserva l'anteprima a 21 piani. Se il pacchetto del piano 22 è installato, il codice esteso consente di proseguire verso il guardiano. Una mappa che manca lungo il percorso impedisce il trasferimento. Il test copre anche richieste con revisione del salvataggio superata. In La Gola la ricombinazione delle sezioni è attiva per impostazione predefinita. Il comando `gola.PianiAutore 1` serve per il confronto con le piante fisse.

I controlli su Windows sono nel [registro delle prove](prove.md). La colonna finale del registro file confronta i blob della destinazione con quelli di origine. I percorsi di ingresso sono quelli della preparazione locale e la numerazione delle PR riguarda la consegna. Per un file adattato confrontare le due versioni prima di recuperare una modifica.

La [PR 1](https://github.com/eidolon-game/eidolon-main/pull/1) contiene il censimento e la [PR 2](https://github.com/eidolon-game/eidolon-main/pull/2) la base La Gola. Il punto di ripristino dopo queste PR è `0baa77d060a3087fcfb5c1fae47a4b10e6eb57d7`. La [PR 3](https://github.com/eidolon-game/eidolon-main/pull/3) include il modulo e i test.

## Riconciliazione del canale di coordinamento

Il controllo delle 15:46 UTC ha trovato [un aggiornamento del ramo comunicazione](https://github.com/eidolon-game/eidolon-docs/commit/e21c3accb8087d03dd6d2cb712cad51aba62803d) dopo la fotografia iniziale. È cambiato un solo documento, con cinque righe aggiunte. Il messaggio chiede di tutelare il canone di Eidolon e selezionare i contributi di La Gola. Il titolo di progetto resta EIDOLON. L'indicazione iniziale sui nomi è stata superata dall'accordo riportato in apertura. [Ricezione](https://github.com/eidolon-game/eidolon-main/pull/3#issuecomment-7845500513) e [risposta sul canone](https://github.com/eidolon-game/eidolon-main/pull/3#issuecomment-7845527816) sono nella destinazione autorizzata. Le conversazioni rimangono alla fonte.

- La PR 2 contiene il target e la logica di La Gola. La classe predefinita è GolaGameMode. Il nome dell'eseguibile tecnico non implica la sostituzione del titolo di progetto.
- La PR 3 mantiene il sottosistema, la progressione, gli slot e i test di Prima Discesa nel modulo Eidolon. I testi di Prima Discesa sono tornati alla versione d405964b5bb9984184e9078590c843eb6e981051.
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

Il [ticket 4](https://github.com/eidolon-game/eidolon-main/issues/4) conserva le indicazioni precedenti. Il punto di recupero prima del riallineamento è il [merge della PR 7](https://github.com/eidolon-game/eidolon-main/pull/7), 6e3158240bcec01349d8f8e5a1c0280eb902bcdb. Per annullare il solo riallineamento, invertire il commit 01b463a su un ramo e aggiornare le impronte del registro prima della revisione. Mantenere separati i dati di salvataggio dei due percorsi.

Da concordare per la distribuzione futura restano il canale autorizzato per le risorse private e la verifica dei bundle e degli innesti originali. I sistemi con regole alternative non sostituiscono automaticamente la logica di La Gola. Il passaggio della demo web o del percorso esteso a pubblicazione richiede una decisione distinta. Non sono state avviate attività del Punto 3.

## Copia privata e risorse di Soglia

La revisione precedente a questo blocco è il [merge della configurazione Windows](https://github.com/eidolon-game/eidolon-main/commit/7165033b11731dce14f3c9fc35d7bf086a2096e9). La [PR 8](https://github.com/eidolon-game/eidolon-main/pull/8) ha chiuso la distinzione tra i nomi dei due percorsi. La [PR 9](https://github.com/eidolon-game/eidolon-main/pull/9) ha disattivato il servizio Android. In caso di ripristino conservare la configurazione senza credenziali e verificare che la rete di sviluppo rimanga disattivata. Il [candidato di gioco](https://github.com/eidolon-game/eidolon-main/commit/b6f3d0b36406fe286a6df9cf7205cff51d8277a3) aggiunge l'importazione locale delle superfici della città, una protezione contro la ricerca continua di un materiale opzionale e un'inquadratura di controllo più larga davanti alla Gilda. La priorità dei materiali originali Poly Haven resta invariata. In loro mancanza, il gioco cerca il selciato e la terra importati da Content_Raw. Se anche questi non sono disponibili usa il materiale base colorato della Gola.

Gli originali restano nella [consegna privata](inventario.md#originali-della-gola-conservati-fuori-da-git). La revisione del codice precedente è ricostruibile dal primo genitore del candidato. Per ripetere una prova senza i pacchetti aggiuntivi usare un nuovo checkout con l'indice locale precedente. Non sovrascrivere i pacchetti attuali.

## Controllo prima della consegna

Il 18 dicembre alle 18:08 UTC il confronto tra GitHub e le tabelle ha confermato le 57 PR dei sorgenti e le relative revisioni. L'unica differenza rispetto alla prima fotografia delle ref è l'aggiornamento di comunicazione già registrato. Nella destinazione risultavano 17 ref e otto PR unite. La serie ordinata dei rami codex/migrazione-00 fino a codex/migrazione-07 corrisponde alle PR 1, 2, 3, 5, 6, 7, 8 e 9. Il ticket 4 resta aperto per gli aggiornamenti di entrambi i team. Il ramo codex/migrazione-08 porta i file di controllo e il candidato di Soglia. Il riferimento definitivo del merge viene comunicato nel [ticket 4](https://github.com/eidolon-game/eidolon-main/issues/4).

La disattivazione di Android File Server riguarda il progetto corrente. Una credenziale ereditata resta nei commit precedenti. Prima di ogni eventuale riutilizzo su Android sostituirla e controllare i dispositivi interessati. Evitare di ripristinare quella sezione della configurazione dai vecchi commit.

### Strumenti di verifica aggiunti in destinazione

Tools/verifica_kit.py legge gli indici e i blob di Tools. Tools/verifica_kael.py confronta localmente due modelli e le otto clip di ciascuno. tests/risorse_pilota.py esercita entrambi gli strumenti senza richiedere risorse private. Usano la libreria standard di Python e il primo richiede anche Git. Per recuperare i dati seguire le [istruzioni di ripristino](risorse-pilota.md#ripristino-della-gola).

### Cronologia di migrazione fino alla PR 11

Le [dieci PR unite](destinazione.tsv) collegano le teste dei rami ai merge e alla relativa ora di integrazione. [Ripristino Git](ripristino-git.md) descrive i sei archivi conservati fuori da Git e distingue le prove degli originali dagli archivi creati in questo lavoro. Tools/verifica_bundle.py usa Python e Git per confrontare i file con le tabelle di questo punto di recupero. Il revert del merge documentale rimuove il verificatore e le tabelle aggiunte lasciando le copie private e il deploy invariati.

### Generatore e test di Prima Discesa

Il generatore di AbyssFloor001 ricava la quota delle luci dalla pianta. La prova in tests/test_abyss_generation.py, creata nella destinazione, copre il tratto di generazione oltre la validazione della pianta. Il test del manifesto comprende tutte le 224 mappe e quello del cambio di capitolo estrae dal prologo anche HasExtendedDescent. Le tre versioni di origine sono recuperabili tramite [file.tsv](file.tsv). Le prove sono in [prove.md](prove.md#generazione-del-primo-piano-e-controlli-della-campagna). Annullare il merge su un ramo di verifica per ripristinare insieme codice e registro.

Le descrizioni dei blob nella colonna prova corrispondono agli oggetti della destinazione. Il verificatore ora segnala anche descrizioni rimaste ferme a un import precedente, pur in presenza di una colonna blob_destinazione aggiornata. Le colonne del repository, dell’impronta e delle revisioni sorgenti restano immutate.

### Pacchetti dei personaggi

Le copie di lavoro dei personaggi sono conservate fuori da Git. Nessun originale o pacchetto di questo lotto è incluso nel repository. Le impronte dei due indici sono registrate in Tools/ripristina_consegna.py. Le dipendenze e le verifiche di origine di Kael sono nel [riscontro del pilota](risorse-pilota.md), quelle dei file locali di La Gola nel [registro locale](locali.tsv). Le nuove prove sono nel [registro tecnico](prove.md#importazione-e-ricaricamento-dei-personaggi-in-unreal).

| Provenienza | Trasformazione e destinazione | Recupero |
| --- | --- | --- |
| GLB Kael_Guild15_Fit.glb, SHA-256 `2225dd9454c879133f364a24a4d8cc270a4782c055d372a63872a720b4f876c7` | Content/Python/eidolon_kael_import.py usa Interchange, unisce per scheletro e assegna i nomi SK_Kael e A_Kael_* in Content/Eidolon/Characters/Kael/R03Fit | Kael.json, 49 pacchetti, 221.957.954 byte dopo la correzione dei materiali |
| Sei file Content_Raw/NPC/SK_Umano_*.fbx e Content_Raw/Creatures/SK_Cittadino_1.fbx dagli originali privati di La Gola | Tools/Blender/gola_comparse_anim.py adatta le rotazioni in Blender. Content/Python/gola_comparse_import.py importa i corpi e le sequenze in Content/LaGola/NPC/Umani e Anim2 | Comparse.json, 111 pacchetti, 167.871.527 byte |

Da un checkout di collaudo già dotato delle risorse di base, eseguire i due comandi in PowerShell con Python 3 impostando EIDOLON_PERSONAGGI sulla radice privata del lotto Comparse e EIDOLON_LOTTO_KAEL su quella del lotto Kael-materiali-b58ff28. L'[inventario](inventario.md#personaggi-in-gioco-e-provenienza-dei-lotti) distingue le due importazioni. Conservare gli indici originali byte per byte.

```powershell
python Tools/ripristina_consegna.py "$env:EIDOLON_PERSONAGGI/Risorse" "$env:EIDOLON_PERSONAGGI/Comparse.json" --personaggi
python Tools/ripristina_consegna.py "$env:EIDOLON_LOTTO_KAEL/Risorse" "$env:EIDOLON_LOTTO_KAEL/Kael.json" --personaggi
```

Per rigenerare da zero, usare una copia separata con i percorsi di destinazione vuoti. In Blender in background eseguire gola_comparse_anim.py passando dopo `--` la cartella Content_Raw e il percorso di un nuovo Animazioni.fbx. Per il comando Python di Unreal impostare GOLA_ORIGINALI su Content_Raw e GOLA_ANIMAZIONI_COMPARSE sul file generato. Per Kael impostare EIDOLON_KAEL sulla cartella del GLB verificato. Lanciare gli importatori separatamente con UnrealEditor-Cmd, il progetto LaGola.uproject, PythonScriptPlugin ed EditorScriptingUtilities attivi, `-run=pythonscript -script=<percorso> -nullrhi -unattended`. Ripetere in un secondo processo con GOLA_VERIFICA_COMPARSE=1 o EIDOLON_KAEL_VERIFY=1 per la sola lettura. EIDOLON_KAEL_VERIFY=2 è riservato alla normalizzazione del lotto Fit già importato nella copia di lavoro. Una nuova generazione può produrre impronte diverse e richiede una nuova convalida.

Per tornare alla situazione precedente usare la revisione b4cdafcb749b9a01cee072609dc77dd7639a7f1b in una nuova cartella con il solo ripristino di base. Gli script originali di prova rimangono nel progetto. Non modificare la cartella degli originali.

### Recupero di 27 file di Tools

La verifica ha riclassificato 25 strumenti e due test di eidolon-tools. Nei 25 script l'albero sintattico Python conferma che ciascuna occorrenza segnalata dal filtro per indirizzi appartiene a un prodotto matriciale. Negli altri due file l'indirizzo di esempio con dominio riservato .invalid è usato esclusivamente per creare commit nei repository temporanei dei test.

Il [registro dei file](file.tsv) riporta i percorsi originali, gli SHA sorgenti e i blob di arrivo. La destinazione conserva i percorsi relativi in Studio/Tools. Sono inclusi i controlli del pilota di Kael, le misure del braciere e dei ferri, la revisione del Root Stalker, sei strumenti di recupero e i test di Crawler e Campagna. Ventisei file sono identici ai blob di origine. Nel test di Campagna ho adattato la generazione della prova su Windows. Il programma di controllo check_route_08.py mantiene invariati i controlli sui sei innesti, sull'albero di produzione e sui conflitti.

Per il test completo di Crawler occorre il file previews/art-fidelity/crawler/CatacombCrawler.glb di eidolon-tools, blob 5953d833774f5976470927c3963bad016e994b20. Nella copia di prova va collocato allo stesso percorso relativo sotto Studio/Tools, conservandolo fuori da Git. Eseguire i due test da Studio/Tools.

```powershell
python -B -m unittest discover -s tests -p test_crawler_r1.py -v
python -B -m unittest discover -s tests -p test_route_08_rehearsal.py -v
```

Per ripristinare insieme gli strumenti e il registro usare il genitore 349fccb79e70faa7d9000ebd0b58eea01300c3bf in una copia separata o annullare il merge su un ramo di verifica. Lo script di pubblicazione web e i workflow dei repository di origine rimangono esclusi. La demo conserva gli indirizzi esistenti.

## Personaggi, campagna e prove visive

La Gola rimane l'avvio predefinito. Soglia e Abel appartengono alla Gola. Il modulo Eidolon offre Prima Discesa con Valdris e Noah. Il progetto e l'Editor sono comuni. Le mappe e i profili dei due percorsi restano distinti.

Il [registro delle integrazioni](integrazioni.tsv) confronta la fotografia del 19 dicembre alle 01.07 UTC con la storia del ramo principale fino a 893cca49ed58884302d2e546768e2a24b681ba13. Comprende 18 PR, le 36 ref di ramo e di PR e il commit diretto 3d87e2b sulla mappa. Per ogni PR l'albero del merge coincide con l'albero del ramo. Il registro storico [destinazione.tsv](destinazione.tsv) conserva la fotografia precedente associata ai bundle.

### Verifica locale

Partire da una copia di prova Windows con i moduli compilati e ripristinare i pacchetti privati di La Gola e i lotti Comparse e Kael descritti in [prove.md](prove.md). Eseguire un solo processo Unreal alla volta. Le prove dei personaggi aprono una finestra fuori schermo con un nuovo identificativo di profilo. Le immagini e i registri restano in Saved.

```powershell
.\Tools\prepara_soglia.ps1
.\Tools\prova_personaggi_unione.ps1 -Prova Kael
.\Tools\prova_personaggi_unione.ps1 -Prova Varro
.\Tools\prova_personaggi_unione.ps1 -Prova Folla
.\Tools\prova_arte.ps1
```

Il comando prepara_soglia genera il filtro M_PP_Soglia con il generatore originale in modalità DX12, solo se il pacchetto manca. L'asset resta locale. Il profilo di prova dell'arte usa lo slot LaGola_collaudo e conserva gli scatti precedenti sotto Saved/Foto/storico. La verifica della posa controlla che il corpo sia disegnato e che lo scheletro abbia un'altezza plausibile.

Il modello SK_Gola_Corpo con altezza di importazione tra 1 e 2,5 cm ha mesh e animazioni in metri. La conversione riguarda solo quella variante. La capsula, le armi e gli accessori statici conservano le dimensioni in centimetri. La folla sceglie i tipi installati fra i sei disponibili, incluse le copie con un lotto parziale.

Per Kael lo script seleziona ValdrisPrologue se la mappa è presente. Se manca usa la mappa Entry con il GameMode di Eidolon e verifica soltanto il personaggio. La prova impone il passaggio per le otto sequenze, verifica che cambino le trasformazioni delle ossa e richiede uno scatto per ruolo. Durante il controllo libero il personaggio passa tra Idle e Walk, con velocità di riproduzione limitata al doppio. A velocità superiori a quella della camminata si può osservare scivolamento dei piedi. Le altre sei sequenze comprendono spostamento o rotazione e richiedono un adattamento prima dell'uso come locomozione libera. Il parametro -EidolonPrototypeBody consente di ripristinare il modello provvisorio.

La prova di Corrado Varro apre il dialogo tramite l'interazione di gioco e richiede testo e scelte. La prova della folla controlla i sei modelli distinti e gli otto scatti. Gli errori di caricamento delle comparse vengono memorizzati per trenta secondi o fino al cambio del mondo.

### Prima Discesa

La preparazione richiede i sorgenti locali del primo piano e del Crawler. Va eseguita in una copia senza mappe di Campagna preesistenti. Il controllo del manifesto riusa lo script di verifica degli elenchi del progetto. Nessun comando avvia il packaging.

```powershell
.\Tools\prima_discesa.ps1 -Prepara -ConAnimazioneCrawler
.\Tools\prima_discesa.ps1 -Verifica
.\Tools\prova_personaggi_unione.ps1 -Prova Kael
.\Tools\prima_discesa.ps1
```

L'ultimo comando apre il percorso giocabile con il profilo di Prima Discesa. I generatori comprendono prologo, 21 piani d'autore, 79 piani provvisori, 23 ambienti di capitolo e 100 stanze della scala. Il conteggio dei pacchetti da solo non certifica la giocabilità di ogni incontro.

### Braciere del primo piano

Il confronto è riservato allo sviluppo e richiede un profilo isolato con rendering fuori schermo. Preparare i sorgenti autorizzati nelle cartelle base/models e R12/models, con entrambi i formati GLB e FBX di SM_Abyss001_CheckpointBrazier. Le quattro impronte attese sono in scripts/checkpoint_review.py. I file e le scene di prova rimangono locali. Il comando usa una cartella di destinazione separata in Content/Eidolon/QA/Braci e rifiuta di sovrascrivere l'importazione.

```powershell
.\Tools\prova_braci.ps1 -Importa $CartellaConfronto
```

Ripetere senza -Importa per riutilizzare i pacchetti già generati. Il test richiede un convesso, controlla il pivot e le dimensioni, associa al modello FBX i materiali del GLB e prova il posizionamento laterale a (480,635) cm. Verifica una traccia contro il braciere, tre attraversamenti con la capsula del giocatore e un rientro al checkpoint con TeleportTo. Le viste di contesto, dettaglio e percorso servono per la revisione visiva. Il controllo del file della mappa prima e dopo rileva cambiamenti persistenti. La prova di rientro diretto è distinta da morte, ricaricamento del salvataggio e ripresa della missione.

### Voci, suoni ambientali e musica della Gola

I sorgenti delle registrazioni restano nella copia privata di Content_Raw. Il comando usa Python in Unreal e richiede entrambi i moduli compilati. Fornire la cartella Content_Raw e il suo indice JSON. Per importare soltanto le voci e gli effetti aggiungere `-Lotto Audio`. Per i brani usare `-Lotto Musica`. Per controllare entrambi i lotti in un nuovo processo omettere il parametro `-Importa`.

```powershell
.\Tools\prepara_audio.ps1 -Originali $env:GOLA_ORIGINALI -Indice $env:GOLA_INDICE_ORIGINALI -Importa
.\Tools\prepara_audio.ps1 -Originali $env:GOLA_ORIGINALI -Indice $env:GOLA_INDICE_ORIGINALI
python -B tests/audio_gola.py
```

L'importatore confronta l'indice con le impronte del lotto, verifica i file prima di importarli e controlla la durata, il tipo SoundWave, la ripetizione e il riferimento alla sorgente. In caso di conflitto interrompe l'operazione senza sostituire il pacchetto esistente. Una copia pulita permette di ripartire dagli originali. La verifica automatica non valuta il suono all'ascolto.

### Ripristino della revisione precedente

Per tornare alla situazione precedente usare una copia separata di bb8db45bceda0eed3c9a16558026b600a6a4819a con i pacchetti precedenti e ricompilare i moduli. Conservare separatamente i salvataggi e i pacchetti generati. Su un ramo di verifica è possibile annullare il merge con git revert -m 1 seguito dallo SHA del merge.

## Gioco locale con memoria limitata

La Gola rimane l'avvio predefinito. Il profilo ridotto si apre con `GIOCA_LEGGERO.bat` dopo la compilazione e il ripristino delle risorse private. Usa UnrealEditor con `-game`, audio attivo, finestra 1280×720, risoluzione interna al 62% e limite di 30 fps. Sono impostazioni richieste, non misure di fluidità. `GIOCA.bat` conserva la configurazione grafica abituale.

Con 16 GiB di RAM fisica o meno il codice di La Gola usa 24 corpi animati riutilizzabili, conserva la simulazione degli abitanti e limita la precarica a 32 risorse e 64 MiB stimati. Con meno di 2.560 MiB liberi rilascia i riferimenti di precarica e scarta le risposte asincrone obsolete. Riprende da 3.328 MiB. Il rilascio effettivo dipende dal garbage collector e dalle altre referenze. Il bilancio di precarica non include tutte le dipendenze e non limita la memoria complessiva di Unreal. Il pool per lo streaming delle texture da 192 MB è un parametro separato.

Le opzioni `-GolaLeggera` e `-GolaCompleta` forzano il comportamento del codice. La seconda prevale in caso di conflitto. Le voci e i brani non restano ancorati per l'intera partita. I due canali musicali possono ancora sovrapporsi durante una dissolvenza. I materiali dinamici vengono riutilizzati tramite riferimenti deboli. Restano protette le animazioni dei personaggi in uso.

Eseguire una sessione alla volta nella copia di prova con gli asset ripristinati.

```powershell
.\Tools\prova_arte.ps1 -Ridotta
.\Tools\prova_personaggi_unione.ps1 -Prova Varro -Ridotta
.\Tools\prova_personaggi_unione.ps1 -Prova Folla -Ridotta
.\Tools\prova_ripresa.ps1 -Ridotta
```

Per riprendere la preparazione della musica usare `Tools/prepara_audio.ps1` con i percorsi privati indicati sopra e `-Lotto Musica -Importa -Ridotta`. Ripetere senza `-Importa` per controllare i pacchetti dal disco. I brani vengono trattati uno alla volta, prima quelli mancanti. Gli originali rimangono fuori da Git.

Per il ripristino completo del codice precedente usare un checkout separato di `f1cc9b604ed032550e8cb04d0aeb255e1076f3fb`. Confrontare i registri senza copiare DLL, cache o salvataggi da una revisione all'altra.

## Varianti e integrazione della Campagna

Il materiale disponibile è la base del collaudo. Nessun intervento è richiesto a Simone per proseguire. Si tengono separati il recupero dei file storici, la copertura della ricostruzione e la prova giocata. Il confronto testuale con gli innesti originali rimane **non verificato**. Il [rapporto dell'integrazione 08](../studio/production/handoff/08-integration.md) riporta i riferimenti dei due diff. I [sei percorsi](../../Studio/Tools/scripts/check_route_08.py) riguardano il sottosistema di campagna, i due file del nemico Arena, il prologo di Valdris, il generatore delle mappe e lo script per Windows. Il pacchetto del checkpoint non include i sei diff. L'albero atteso per la prova su Cloud è `b0bfd1f917c5fa33b59c55e3a29b83176f2a7b11`. Le patch sintetiche dei test non sostituiscono le originali.

Il generatore protegge le destinazioni esistenti. `Tools/prima_discesa.ps1 -Prepara -Ridotta -ConAnimazioneCrawler` lavora in una copia separata e verifica i pacchetti dopo l'uscita di Unreal. Rieseguire con `-Verifica` per ricontrollare l'elenco, le dimensioni, le intestazioni e le impronte delle mappe. Per una generazione interrotta conservare la copia e il registro, quindi ripartire in una nuova area isolata. La preparazione non cambia l'avvio di La Gola. Il profilo leggero conserva le regole del gioco.

## Soglia e risorse esistenti

L'elenco dei ruoli è condiviso fra gli edifici interattivi e le case del borgo in `Source/LaGola/GolaEsterniCenere.h`. Le 12 case provengono dalla selezione già disponibile. Il codice impiega le quote del terreno e un volume di collisione per lotto. Per i materiali che supportano le istanze si raggruppano le case dello stesso tipo. Gli altri riutilizzano la stessa mesh su componenti separati. Per una prova del percorso precedente usare `-casefab` oppure `-nocasevillage` per la costruzione procedurale. I 236 riferimenti del vecchio kit Medieval Village restano un lotto distinto.

Per verificare le risorse locali usare `python -B Tools/verifica_grafica_gola.py <cartella-indici> --rapporto <nuovo-csv>` nella copia ripristinata. Conservare il CSV sul disco autorizzato. Il riscontro riguarda i byte dei pacchetti riportati negli indici. Non identifica gli asset caricati durante una partita. Per ricontrollare le geometrie impostare `GOLA_FISICA_CENERE` sulla cartella Esterni di FisicaSoglia dello stile 1 e avviare `python -B tests/borgo_cenere.py`. I test sulle superfici richiedono le sorgenti e l'indice privati. Il comando `Tools/prepara_superfici.ps1` senza `-Importa` verifica le texture e i quattro materiali principali.

Per tornare al codice precedente utilizzare una copia separata di `a331defbe222c6b9511d646f3674f1aa605a59ad`. Le risorse di test generate e i salvataggi restano separati. Nessun invio di modelli o dati riservati con questa modifica.

## Grafica Gola, aggiornamenti del 19 dicembre 2026

Sul ramo `refs/heads/comunicazione` di `eidolon-docs`, dopo `e21c3accb8087d03dd6d2cb712cad51aba62803d`, si sono succedute due revisioni. Il controllo delle 00.22.45 UTC ha rilevato `6af9d572d8c759926af2c91ccb6f828692e0ce07`. Alle 00.27.09 UTC la verifica locale di `FETCH_HEAD` ha confermato `319357026febe8196b93ee7b9130aab42db95171`.

Ciascun passaggio cambia soltanto il documento di coordinamento. Le conversazioni rimangono alla fonte. In [ref.tsv](ref.tsv) ciascun albero ha 18 file, di cui 7 coincidono per percorso e blob con la selezione iniziale. Le altre 11 voci comprendono anche i percorsi esclusi dalla selezione.

Per recuperare una delle due varianti, cercare lo SHA in [file.tsv](file.tsv) e usare una copia autorizzata di `eidolon-docs`. Confrontare `git rev-parse SHA:percorso` con la colonna `blob` prima di consultare il documento con `git show SHA:percorso`. Usare lo SHA completo e il percorso della riga scelta.

## Come confluiscono i due progetti

I tre repository eidolon-game, eidolon-docs ed eidolon-tools portano gioco, documentazione e strumenti nella stessa radice di gola. La [tabella per repository](../../README.md) include anche eidolon-web, mantenendo il deploy esistente. Tutti i percorsi C++ di gioco di La Gola e Prima Discesa censiti hanno una versione integrata. Un percorso può avere più varianti storiche. Questo controllo non dimostra l'equivalenza di tutte le varianti. Il numero di repository è indipendente dai tre riferimenti storici della Campagna rimasti non verificati.

- [Sette stati ambientali](../game/Design/EnvironmentArt/reality-variants.json) recuperati dal ramo storico come contratto. Le condizioni appartengono a missioni e salvataggi, il solo numero del capitolo non attiva i cambiamenti. La presenza dei sette stati in scena è non verificata.
- [Avvio diretto](../../GIOCA_SALTA_MENU.bat) da gola ora usa il launcher leggero e lo slot di collaudo. Il percorso normale conserva menu e salvataggi.
- [Controllo della matrice](../studio/production/recupero-gola/controlla.py) dai documenti originali con lettura UTF-8 esplicita per i sette CSV. [Controlli sui salvataggi](../../tests/boundary_rejections.cpp) importati da qa-entry. Per provarli compilare con C++20 e includere Source/Eidolon.
- Le quattro immagini di [prova del movimento](../studio/production/handoff/00-prova-movimento.md) e le impronte sono consultabili al commit di origine. Il log degli appoggi rimane non verificato.
- I pacchetti della Campagna si generano in locale. Il mostro della miniera ora usa le proprietà C++ native del DataAsset anche nel processo di importazione ridotto. Il collaudo del braciere legge la geometria di collisione dal corpo fisico, come GetConvexCollisionCount del motore.

Per tornare allo stato precedente usare una copia separata di `224246f0a4827c9d7eb715587e1a6a3af70f412b`. Conservare gli indici e le risorse private fuori dal repository, senza modificare i progetti sorgente.

## Verifiche locali a memoria ridotta

Una sola sessione Unreal per volta, da PowerShell nel progetto compilato. Per le misure di gioco usare il profilo ridotto su DX12. L'avvio normale mantiene i comandi e il profilo di salvataggio del giocatore.

| Comando | Cosa controlla |
|---|---|
| `.\Tools\prova_audio_unione.ps1` | Usa un mixer offline con uscita silenziata e un registro in Saved_AudioQA. Misura il segnale di una voce, di un effetto e di un brano, separati da intervalli di silenzio. Richiede il ripristino degli originali audio. |
| `.\Tools\prova_ripresa_valdris.ps1` | Richiede le mappe di Prima Discesa. Due processi con lo stesso profilo di prova controllano il dialogo, la camminata, la registrazione alla Gilda e l'obiettivo della ripresa. |
| `.\Tools\prova_fluidita.ps1 -Secondi 120` | Campiona il tempo fra due aggiornamenti durante la camminata senza video o fotografie. Scrive media FPS, percentili dei tempi e numero di fotogrammi sopra 50 ms. Un percorso interrotto per durata viene indicato come parziale. |
| `.\Tools\prova_ripresa.ps1 -Ridotta` | Controlla che la partita di prova in La Gola venga riletta da un secondo processo e che lo slot principale risulti invariato. |

La prova del braciere in `Tools/prova_braci.ps1` usa le due varianti private solo per il confronto nel primo piano. Si attende la preparazione della mesh e l'avvio della simulazione prima di lanciare i controlli fisici. Le immagini del confronto escludono l'interfaccia. La posizione del checkpoint originale rimane invariata.

Il profilo ridotto limita a uno i lavori simultanei per tipo di risorsa e usa un tetto di 30 fps. Il precaricamento cede il passo quando la memoria scarseggia. Per il personaggio lontano inattivo il tempo tra aggiornamenti del movimento è limitato per evitare passi di simulazione troppo lunghi. Le luci che seguono il terreno possono muoversi e quelle distrutte vengono rimosse dalla raccolta. La camminata senza scatti verifica due raccordi fisici del molo e il passaggio centrale. Una caduta sotto la mappa fa fallire la prova anche se la sentinella recupera il personaggio.

Il test a tempo misura solo il tratto effettivamente percorso. Le due prove di ripresa hanno obiettivi e profili distinti. La generazione delle 224 mappe include 79 piani provvisori. Questi controlli non certificano la percorribilità integrale delle campagne. Per annullare il blocco usare una PR che inverta il merge con primo genitore `893cca49ed58884302d2e546768e2a24b681ba13`. I salvataggi del giocatore e i lotti privati restano fuori da Git.
