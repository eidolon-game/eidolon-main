# Registro di verifica

Le prove della Gola precedenti alla fusione si riferiscono a un progetto diverso dal candidato di Prima Discesa. I dati della colonna Windows si riferiscono alla macchina locale con UE 5.9.0, changelist 61469031, e compilatore MSVC 14.50.35717 selezionato dal motore.

| Prova | Revisione | Stato | Evidenza |
|---|---|---|---|
| Prima Discesa Win64, UE 5.6 | Game 72562e30e4a5988d648845e62b5eb7df94e9ae98 | NON ESEGUITO | PR 30 in origine, nessuna prova di un eseguibile consegnato |
| Integrità Git | [ref](ref.tsv) | PASS | Sei controlli completi e confronto delle 57 teste delle PR |
| Layout della campagna | c10b7f1129f0c09ff8cb2fef2e0396092f2b39ec | PASS | Python, create_authored_campaign_maps.py --validate. Prologo, 21 piani, 79 provvisori, 23 capitoli e 100 sale della Scala |
| Trial08 | c10b7f1129f0c09ff8cb2fef2e0396092f2b39ec | PASS | create_trial_08.py --validate, solo layout |
| Perforatore | c10b7f1129f0c09ff8cb2fef2e0396092f2b39ec | PASS | import_mine_borer.py --validate, quattro parti, 97.916 triangoli e tre suoni |
| Compilazione iniziale | 256b96b80917c65b12c947e16045e23339555d63 | FAIL | Copia pulita su D. Tipi, include e omonimie in Eidolon. Collegamento della DLL LaGola riuscito. |
| Compilazione dopo il primo intervento | afdd4132fb8b21d44e7acb317977911a518edf41 | FAIL | C4459 sulla costante HeaderSize di EidolonRealitySave. Corretto senza cambiare il formato dei dati. |
| Test Python della Campagna | c15ee610e8b6d7f79839643cb42736c2720d62ba | PASS | tests/route_packages.py, sei casi. Il manifesto sintetico copre 224 pacchetti e cinque destinazioni non valide. |
| Passaggio dal piano 21 ai successivi | c15ee610e8b6d7f79839643cb42736c2720d62ba | PASS | tests/campaign_route.cpp con MSVC, anteprima corta e passaggi dal 21 al 100, inclusi progressi obsoleti e mappa indisponibile. |
| Compilazione Editor prima dei testi | 084029928eb5438528fb2a4de5d56cc3c1e821f4 | PASS | LaGolaEditor Win64 Development, due DLL su disco e Result Succeeded. |
| Avvio Editor con renderer disattivato | 084029928eb5438528fb2a4de5d56cc3c1e821f4 | FAIL | UnrealEditor-Cmd con nullrhi e NoShaderCompile. Errore TNotNull prima della coda di automazione. Nuova prova con DX12. |
| Compilazione con i nomi aggiornati | 1abbbbb5173a730ed99516c5bf84604b831d236a | PASS | Result Succeeded. SHA-256 del log build-4 10052e69341e009e10c7fa2995442b1f6ca69c98c2f68c3ce58db9ca28ea527c. |
| Avvio Editor DX12 | 1abbbbb5173a730ed99516c5bf84604b831d236a | PASS | UnrealEditor senza -game, fuori schermo. Avvio in 220,84 secondi. Mappa Gola caricata e controllata, zero errori e avvisi di mappa. |
| Test automatici Eidolon | 1abbbbb5173a730ed99516c5bf84604b831d236a | PASS | 18 riusciti, zero falliti. Due avvisi per lo slot EidolonCampaign01 ancora inesistente. SHA-256 del report JSON 335a19fa5bcd3c3aa9509e4f86bf0bcf80d6ff061dc104f208cee764a2492ed9. |
| Partita via UnrealEditor -game | 1abbbbb5173a730ed99516c5bf84604b831d236a | PASS | DX12, 45 secondi con invulnerabilità al piano 1. Sette sezioni, percorso di 116 passi. Una uccisione, chiave acquisita, zero blocchi. Catalogo caricato. |
| Ripresa in un nuovo processo | 1abbbbb5173a730ed99516c5bf84604b831d236a | PASS | QA_1095862489, letto=1, verifica=1. Sigillo, monete e livello confermati. Nuovo ingresso al piano 1 con pianta diversa e percorso di 129 passi. Sei uccisioni. Un blocco temporaneo segnalato dal collaudo, seguito da ripresa del movimento. |
| Packaging Win64 | e3e28934ac3791dc28ea79259fd731752fa52d52 | NON ESEGUITO | Escluso da Brendon il 18 dicembre. Avvio locale tramite Unreal Engine. |
| Eseguibile senza Editor | e3e28934ac3791dc28ea79259fd731752fa52d52 | NON ESEGUITO | Escluso con la build cotta. Le prove -game richiedono il motore installato. |
| Importazione degli FBX originali | 18b5c66829c72b50e6cd8815786346fbabaa6193 | PASS | 20 personaggi, 460 clip, 17 oggetti. Verificati Idle, Walk e Run per ogni personaggio. 696 pacchetti prodotti incluse dipendenze. Zero errori, 83 avvisi incluso il registro di avanzamento e segnalazioni sulle tangenti di alcune mesh. |
| Compilazione finale del codice | e3e28934ac3791dc28ea79259fd731752fa52d52 | PASS | Result Succeeded. DLL LaGola aggiornata, Eidolon invariata rispetto alla prova in Editor. SHA-256 del log build-5 a4c9e3658041c0ef8deceef09f4fa7e99ee96cf9b9cb0a3f71e42270c7d99e33. |
| Partita dopo importazione e correzione del movimento | e3e28934ac3791dc28ea79259fd731752fa52d52 | PASS | QA_183461135. Percorso di 152 passi, otto uccisioni, zero morti e 16 monete. Una sosta di oltre quattro secondi a (650, -10928) con percorso di navigazione vuoto e ricerca su griglia. Il collaudo si è sbloccato e ha terminato la partita. Non certifica la percorribilità di tutte le combinazioni. |
| Parità su main prima dei documenti | 03916ccc88282266307d52aa12345ea690e06623 | PASS | Git tree 467ebdf140869b780cc930dd473786e618fc8077 per il candidato e per il merge della PR 6. |
| Ripresa finale da Unreal | e3e28934ac3791dc28ea79259fd731752fa52d52 | PASS | QA_183461135. Secondo processo, letto=1, verifica=1. Confermati 16 monete e livello 1. Al piano 1 percorso di 119 passi. In 45 secondi chiave raccolta, quattro uccisioni, zero morti e zero blocchi. |

Il controllo del manifesto usa file temporanei sintetici. Il passaggio tra piani è una prova C++ della regola con dati di test. Le prove di gioco riguardano il percorso esplicitato per ciascuna voce. Le informazioni del collaudo non certificano la disponibilità di tutte le consegne private.

[Test dell’Editor](prove-tecniche.tsv). Con DX12 restano avvisi su M_GolaAcqua, M_GolaCascata, M_GolaCielo, M_GolaSkin3, M_GolaTriplanar, M_PP_Soglia, M_VFX_Additivo e su un corpo alternativo MakeHuman, alcune tangenti e normali. L'avvio senza renderer non è stato convalidato.

## Separazione del canone

Verifica locale su Windows, UE 5.9.0. Il commit di riferimento è `01b463aa3e79e03cd8f9333602519a1a1df72879`. La compilazione parte dalla copia allineata al merge della PR 7, con le risorse private verificate. Gli otto file aggiornati riguardano il manifesto e le stringhe di Prima Discesa. I risultati precedenti della partita di La Gola rimangono riferiti ai rispettivi commit.

| Prova | Stato | Riscontro |
|---|---|---|
| Canone | PASS | Tre test in tests/canone.py. Valdris e Noah nelle indicazioni bilingui, Soglia e Abel nel percorso La Gola. |
| Integrità della storia | PASS | L'intero modulo Source/Eidolon coincide con d405964. Il manifesto originale di 26 capitoli ha blob f26485af6721b91f5eab550e155d0b38203b1a72. Config, Source/LaGola e mappe invariati rispetto al merge della PR 7. |
| Generatori | PASS | Prologo di Valdris, piani 1–21, 79 piani provvisori, 23 capitoli aggiuntivi e 100 stanze della Scala. Validazione dei dati senza generazione delle mappe. |
| Percorso | PASS | Sei prove in tests/route_packages.py su file temporanei sintetici. |
| Compilazione | PASS | LaGolaEditor Win64 Development. DLL Eidolon ricollegata, DLL LaGola invariata. SHA-256 del log di compilazione 5e9a51642ab0d1207f3667efe8bdc5660b06be5131b7b586ab3835ae3bcaad41. |
| Editor e automazione | PASS | Avvio DX12 fuori schermo. 18 test riusciti, 2 avvisi. SHA-256 del report 4bda95085ea466da48a8264d0443d4bebb6c86f7723d68adb7b0b436ca68f32d. |
| Packaging e avvio autonomo | NON ESEGUITO | Brendon ha escluso la build cotta. |

Il confronto dei testi non certifica una partita completa di Prima Discesa.


## Verifica delle risorse di Soglia e della partita dopo il riallineamento

Su Windows con Unreal Engine 5.9.0. Candidato `b6f3d0b36406fe286a6df9cf7205cff51d8277a3`. Stesso modulo Eidolon del test del canone. Il processo di gioco è UnrealEditor con -game.

| Controllo | Stato | Riscontro |
|---|---|---|
| Importazione senza renderer | FAIL | L'Editor richiede il rendering per compilare il materiale additivo. |
| Importazione con rendering | PASS | Materiali della città importati con DX12 e AllowCommandletRendering. SHA-256 del log 1f05a603d0f798bfee2ddcc5f23293c493343aac78ce628dbf80ea28f531ac10. |
| Compilazione Win64 | PASS | Nuova DLL LaGola. SHA-256 del log e2c7b071934ed7efab236854e9a404630a6cce8e3a61a2b0f2499cbdc3b745b2. |
| Controllo della scena | PASS | Sei scatti. Selciato e terra associati alle strade, Gilda, scrigno con apertura di 98 gradi e Mimic animato. SHA-256 del log 9b31928792d9e151493b398bbf95a9432c0aaa3d7a0517f83d71e67c2b5786c2. |
| Partita | PASS | Piano 1, 106 passi del percorso, 4 nemici uccisi, 0 morti, 0 blocchi segnalati, 9 monete. SHA-256 del log 097e14231f7b27cb6446dbd3b513dde1e11c4196496d0a18c421d955e16fe681. |
| Ripresa | PASS | Nuovo processo, stesso slot di collaudo con verifica=1. Piano 1, 149 passi del percorso, 5 nemici uccisi, 0 morti, 0 blocchi segnalati, 26 monete. SHA-256 del log dba3a1206388b217bc4f9d7d5ce5b5ceb4d5c47a235d95c2bae8c662b7ea987a. |
| Test del registro | PASS | Dieci checkpoint, 57 PR dei sorgenti e 1.610 percorsi integrati confrontati con le voci di Git. |
| Conservazione | PASS | Otto casi sintetici, inclusi conflitti ed esclusione delle destinazioni Git. |
| Packaging e avvio autonomo | NON ESEGUITO | Esclusi su richiesta di Brendon. |

I 18 test automatici del modulo Eidolon hanno un rapporto distinto. Prima della loro esecuzione il log dell'Editor contiene 14 righe generiche “Condition failed” anche negli avvii precedenti. L'origine è non verificata. La mappa ha superato il controllo con zero errori e zero avvisi. Due test hanno emesso un avviso per l'assenza dello slot iniziale EidolonCampaign01. Le partite automatiche usano l'invulnerabilità e uno slot di prova. Il campione non copre tutte le combinazioni dei piani o l'intera trama.

### Lettura degli scatti e dei registri

Al primo piano sono stati registrati tre percorsi positivi fra le scale. La distanza minima sulla griglia era di 157 passi nella prova fotografica, 106 nella partita e 149 dopo il riavvio. La ricerca controlla le caselle percorribili nelle quattro direzioni. Collisioni del personaggio, recupero della chiave e completamento manuale del piano richiedono prove separate.

La foto dalla piazza ora inquadra la facciata della Gilda e la pavimentazione è visibile. Si vedono ancora superfici uniformi e grigie a Soglia, pareti molto scure e pochi dettagli sul fronte dello scrigno. Nel registro delle foto la comparsa Umano_01_UomoAdulto risulta indisponibile. Il sorgente FBX è conservato tra gli originali privati. Il pacchetto di gioco per quella comparsa e le sue animazioni Anim2 sono da ricostruire e verificare. I venti personaggi importati in precedenza usano un'altra serie di modelli.

Dopo l'inizializzazione e scartando il fotogramma zero, la ripresa precedente presentava 1347 righe FlushAsyncLoading. Nel nuovo campione della stessa durata ne risultano 11. Questa misura descrive i messaggi del registro, senza stimare gli fps. Un primo tentativo di avviare la partita subito dopo le foto si è fermato sulla protezione contro due processi Unreal contemporanei. Le due prove concluse fanno riferimento all'avvio successivo.

### Correzione del materiale della scia

| Prova | Stato | Riscontro |
|---|---|---|
| Materiale istanziato nei primi due processi | FAIL | Unreal impiegava il materiale di riserva per le istanze di M_VFX_Additivo. |
| Aggiornamento del pacchetto locale | PASS | Abilitato used_with_instanced_static_meshes con gola_vfx_istanze.py. SHA-256 del registro 1db6c20c57e82ebea7160bd7d5c269fdf838d1d3714aff913698f4d9742b5e7b. |
| Nuova partita breve in Unreal | PASS | Nuovo processo Windows DX12 con lo stesso codice di gioco, slot di prova e pacchetto aggiornato. Partita conclusa senza il precedente avviso di materiale di riserva per M_VFX_Additivo. SHA-256 del registro 9d25ad2f61392f7f4bbbb5130e3fd3d91282e0e2fdf3d737308c4f9a98c53fb7. |

Il controllo del materiale riguarda il caricamento. La resa di tutti gli elementi della scia resta da valutare giocando.

### Controlli esterni al motore su c9c0f411686c8f8e4931cb9db8f4378897ef9cd6

Windows, progetto UE 5.9.0. [Dettagli e limiti delle prove](risorse-pilota.md).

| Prova | Stato | Riscontro |
| --- | --- | --- |
| Consegna privata di ripristino | PASS | 2.713 file riletti e confrontati |
| Due manifest Tools | PASS | 366 file dei kit e 139 del pilota |
| Kael con dipendenze diverse | FAIL | Sei clip con impronta diversa |
| Kael con dipendenze del pilota | PASS | Due GLB, otto clip ciascuno, verifica originale con --check |
| Prove automatiche dei verificatori | PASS | Tre test con manifest e GLB sintetici |
| Riproduzione delle otto clip in Unreal | NON ESEGUITO | Richiede l’importazione in un progetto di prova |
| Packaging e avvio senza Editor | NON ESEGUITO | Brendon ha escluso la build cotta |
| Confronto GitHub del 18 dicembre alle 19.12 UTC | PASS | 57 PR sorgente, variazione nota di comunicazione a e21c3ac, 19 ref della destinazione e 9 PR integrate prima di questa modifica |

### Conservazione e pubblicazione Web

Windows, base 334567a2113fd8d98af35a7a44a43a3e1b4e633f, progetto UE 5.9.0. [Dettagli della verifica](ripristino-git.md).

| Prova | Stato | Riscontro |
| --- | --- | --- |
| Primo ripristino di main | FAIL | HEAD puntava a una ref esterna allo spazio dei rami |
| Ripristino in sei nuovi depositi | PASS | Integrità Git e riscontro di 223 riferimenti |
| Secondo controllo degli archivi privati | PASS | SHA-256, dimensioni e punte di tutti e sei i bundle |
| Checkout ricavato dal bundle di main | PASS | HEAD su 334567a e git status pulito |
| Archivi dei test Game | PASS | 7 ZIP, 21 voci |
| Recupero dei quattro ZIP storici di Pages | FAIL | Contenuto non verificato, HTTP 404 in download |
| Ricostruzione statica e confronto con la demo online | PASS | 16 file, 3.859.458 byte |

### Generazione del primo piano e controlli della campagna

Windows, progetto UE 5.9.0. Base [27df6f5](https://github.com/eidolon-game/eidolon-main/tree/27df6f5cde9f8be77858b7eb95bc27acf645a9eb). Le prove seguenti riguardano il codice offline della PR e i dati e i pacchetti di prova indicati. La mappa reale in Unreal richiede una verifica separata.

| Prova | Stato | Riscontro |
| --- | --- | --- |
| Generazione di AbyssFloor001 prima della correzione | FAIL | Due errori in tre casi. Il primo PointLight usava height senza definirla, interrompendo la costruzione prima del salvataggio. La verifica della sola pianta passava. |
| Generazione di AbyssFloor001 con altezza presa dalla pianta | PASS | tests/test_abyss_generation.py, tre casi con API Unreal simulate. Sei luci a 260 cm, rientro e ingresso invariati, riuso della mappa già salvata e gestione di un rifiuto del salvataggio. |
| Primo test del manifesto | FAIL | Il test forniva solo il prologo e 21 mappe. Il generatore ha correttamente rifiutato il manifesto per la mancanza di AbyssFloor022. |
| Test completi della lista delle mappe | PASS | tests/test_first_descent.py e tests/route_packages.py coprono il prologo, 100 piani dell’Abisso, 23 capitoli e 100 sale della Scala. Controllati anche i casi di file vuoto o mancante. Sono file temporanei sintetici. Nessuna cottura. |
| Suite offline di Prima Discesa | PASS | 24 casi complessivi, inclusi i tre casi del generatore. Eseguiti test_abyss_generation, test_first_descent, test_first_descent_walk, test_crawler_rig, test_stage_references, test_campaign_route e route_packages. |
| Valutazione delle piante | PASS | create_authored_campaign_maps.py --validate ha controllato il prologo, le piante da 1 a 21, i 79 piani provvisori, 23 capitoli, 100 sale e nove stazioni. |
| Audio e modello di Mine Borer | PASS | import_mine_borer.py --validate ha controllato quattro parti per 97.916 triangoli e tre suoni. Confrontati anche i WAV dei bundle ripristinati. |
| Estrazione della prova del quarto capitolo | FAIL iniziale | La copia temporanea dell’azione del prologo chiamava HasExtendedDescent senza portare con sé la funzione. |
| Passaggio al quarto capitolo dopo la correzione | PASS | tests/test_chapter_four_handoff.py con Clang x64 e ENTRY_MUTATIONS=1. Estratta la funzione reale di verifica dell’estensione. Verificati 29 campi dopo il ripristino e rilevati i tre errori intenzionali di stato, denaro e scrittura duplicata nelle sole copie temporanee. |
| Coerenza della prova nel registro | FAIL iniziale | Il controllo più severo ha trovato descrizioni di blob precedenti agli adattamenti, a partire da campaign.json. Verificare sempre impronta, descrizione e risultato insieme. |

I tre WAV in ContentSource/MineBorer/Audio corrispondono byte per byte al checkpoint Game ac293a9, alla copia ripristinata di main e alle impronte di manifest.json. Sono file PCM16 mono a 48 kHz, con 14.400 campioni per Windup, 60.960 per Charge e 55.200 per Impact. Nel checkpoint di origine il filtro LFS copre l’estensione, anche se i blob contengono già i dati audio. Nel checkout comune i file sono binari senza filtro LFS. Gli eventuali oggetti remoti privi di riferimenti rimangono non verificati.

### Controllo dei personaggi e del braciere

Il 18 dicembre 2026 ho ripetuto i controlli in Blender 5.3.1 su Windows, a partire dai dati della [consegna](risorse-pilota.md) associata a [334567a](https://github.com/eidolon-game/eidolon-main/tree/334567a2113fd8d98af35a7a44a43a3e1b4e633f). Sono prove esterne a Unreal Engine 5.9.0.

| Verifica | Stato | Risultato |
| --- | --- | --- |
| Primo import di Kael Fit | FAIL | Il contatore includeva la sfera di controllo aggiunta da Blender. L’oggetto non è legato allo scheletro e serve a rappresentare un osso. |
| Nuova prova su entrambe le versioni | PASS | Esclusi gli oggetti di controllo. Una sola armatura, 17 parti legate e 17 ossa. Valutate le trasformazioni su ogni fotogramma delle otto azioni a 48 fps. Ogni azione cambia la posa e produce solo valori finiti. |
| Movimento della radice | PASS | Idle e Walk sul posto, Guild15 di 5,39999 m in 15 secondi. Start 0,18 m, Stride 0,72 m, TurnLeft90 2,15999 m, Approach 1,8 m e Brake 0,54 m. |
| Confronto dei bracieri | PASS | Modelli e quattro texture delle braci diversi. Le tre texture del ferro hanno le stesse impronte. |
| Braciere centrato sul punto di rientro | FAIL | Per entrambe le varianti il punto a 100 cm dal suolo, interno alla capsula del personaggio, ricade nel convesso di collisione. |
| Braciere laterale a (480, 635, 0) cm | PASS geometrico | Mantenendo il rientro a (500, 500) cm, la distanza libera calcolata è di almeno 52,49 cm. Nella fascia di passaggio da Y 480 a Y 520 cm è di almeno 31,02 cm. |

Per il confronto ho importato separatamente i due FBX a scala originale e misurato i vertici della geometria e del volume UCX in coordinate mondo. Entrambi hanno altezza 112 cm, raggio massimo 41,976 cm e 34 vertici nel volume di collisione. I modelli provengono dal [lotto originale](https://github.com/eidolon-game/eidolon-tools/tree/ca91bf3157a60269257b1b6ff4427877197b3923/previews/first-descent/props) e da [R12](https://github.com/eidolon-game/eidolon-tools/tree/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/previews/review_visual/R12). La prova usa il raggio di 42 cm della capsula del personaggio di Prima Discesa. I valori riguardano il solo ingombro rispetto al braciere. In Unreal restano da controllare il rientro dopo una sconfitta e quello da salvataggio nella scena effettiva.

Impronte SHA-256 dei riscontri conservati fuori da Git

| Documento | SHA-256 |
| --- | --- |
| Registro Blender per Kael | `e08d00511d8d612c705ef712a20be1493bfef7b6225188d8c61b5cb29575659d` |
| Registro Blender per Kael Fit | `a506bcec63f6f77d94ef348e35e4c3025fd7a30fbe4260181bc72148f53bc69f` |
| Confronto di origine dei bracieri | `651ac55aed06a3fb957c80f866db4351ba90bd0ee0c96999bf67389a5a389c3a` |
| Misure di ingombro | `95998eccdf0bd04bfa7e2fc017c45a7404da1987af807ab532a31750ccde38c2` |

### Importazione e ricaricamento dei personaggi in Unreal

Windows, Unreal Engine 5.9.0. Il progetto isolato usa la revisione c9c0f411686c8f8e4931cb9db8f4378897ef9cd6 e i moduli dell'Editor già compilati. Il codice degli importatori è quello aggiunto in questo blocco, successivo a b4cdafcb749b9a01cee072609dc77dd7639a7f1b. Le prove usano UnrealEditor-Cmd con Python, senza rendering. I registri completi e i pacchetti sono privati.

| Controllo | Esito | Riscontro |
| --- | --- | --- |
| Trasferimento delle animazioni delle comparse | PASS | Blender 5.3.1, 53 ossa sul rig di arrivo. Riletti 901 fotogrammi nelle 15 sequenze. I quattro ruoli CivIdle usano la stessa azione di riposo. |
| Primo import delle comparse | FAIL | La proprietà FBX dei morph non era accessibile come attributo. Corretto l'accesso con set_editor_property. Per entrambi gli import aggiunte alla copia 23 dipendenze iniziali del progetto. |
| Import delle comparse | PASS | Sei corpi sul medesimo scheletro, 105 morph per corpo. Altezze da 143,25 a 178,18 cm. Zero errori, 71 avvisi inclusi avvisi sulla posa di riferimento FBX e messaggi dello script. |
| Riapertura delle comparse | PASS | Nuovo processo. Sei mesh e 15 animazioni caricate nei percorsi di gioco. Zero errori, 25 avvisi. SHA-256 del registro `79283444278f1d0e013b3f5cf4a81aa1d232ad3015821d95a484dcda742a1e2b`. |
| Primo import di Kael Fit | FAIL | Otto clip prodotte con prefisso Fit. Il controllo dei nomi le ha respinte. Corretta la corrispondenza dei ruoli senza sovrascrivere il GLB. |
| Normalizzazione e riapertura di Kael Fit | PASS | Due processi, ciascuno con zero errori e 14 avvisi. Mesh alta 178,82 cm, 17 slot materiali, otto sequenze e un solo scheletro. Idle e Walk durano 3,0417 e 1,0417 secondi in Unreal. SHA-256 del registro di riapertura `b1f56fcf8eecf7ccfb90787b7ab6c896ca0f220f3c19f095ffb09479031775a4`. |
| Ripristino su disco | PASS | Cinque prove sintetiche in tests/consegna_personaggi.py e verifica delle impronte per tutti i 111 e 49 pacchetti ricopiati. Il collaudo di base usa 2.710 risorse e tre dati di gioco controllati separatamente. |
| Generatori di Prima Discesa | PASS strutturale | scripts/create_authored_campaign_maps.py --validate ha verificato il prologo, 21 piani, 79 piani provvisori, 23 scenari di capitolo e 100 stanze delle scale. |

Queste prove non certificano la resa delle pose in partita, l'interazione con le comparse o la creazione delle 224 mappe nell'Editor. Per gli asset privati e la procedura di recupero consultare la [mappa](mappa.md#pacchetti-dei-personaggi).

### Verifica degli strumenti recuperati

Su Windows, a partire dalla revisione 349fccb79e70faa7d9000ebd0b58eea01300c3bf e dai blob Tools elencati in file.tsv. Le prove sono indipendenti dall'Editor di Unreal Engine 5.9.0.

| Controllo | Esito | Riscontro |
| --- | --- | --- |
| Sintassi e classificazione | PASS | 27 script compilati come sorgenti Python. La verifica non ha eseguito tutti gli strumenti Blender. |
| Crawler R1 | PASS | Due prove. L'originale da 17.440.900 byte contiene 174 primitive con normal map, 93 prive di tangenti secondo il controllo. Rilevati digest errato e tangente non finita in memoria. SHA-256 prima e dopo `9b670d65475e087e5bbc87b87c915f0e68248196b945d9095fed758ff8ee8094`. |
| Campagna, prima esecuzione | FAIL | La conversione in testo e la rimozione dei caratteri finali del diff alteravano la patch prodotta dai dati CRLF. L'albero ricostruito era diverso da quello atteso. |
| Campagna, diff su byte | FAIL | L'albero corrispondeva, ma git diff --cached --check ha rifiutato i fine riga CRLF dei file sintetici con core.autocrlf=false. |
| Campagna, byte originali e dati di prova LF | PASS | Due prove, comprese la verifica dell'impronta SHA-256, la simulazione di conflitto, il rifiuto di un albero errato e il confronto finale dell'intero albero temporaneo. |

Il test simula gli innesti su un repository temporaneo. I sei innesti privati di Campagna rimangono non verificati. Non sono state applicate patch ai repository sorgente.

## Prove dei personaggi e delle mappe su Windows

Unreal Engine 5.9.0, editor con DX12, copia di lavoro di collaudo. Il confronto con il candidato controlla sorgenti, configurazioni e script delle prove. Le verifiche su questa copia incrementale restano distinte dal collaudo successivo su un checkout pulito. Le immagini, i log, gli indici dei lotti e gli asset generati rimangono in locale.

| Revisione | Controllo | Esito | Riscontro |
| --- | --- | --- | --- |
| b58ff2835766b83f889309febdce4373c486d542 | Kael in Entry | FAIL visivo | personaggi_Kael_20261218_221214_150.log. Otto variazioni di posa, corpo laterale e 17 materiali grigi |
| a9a289cc8fe3fafa9b6dc7c644a485cac09a8e86 | Materiali di Kael | PASS | materiali_personaggi_1_20261218_221732_685.log e materiali_personaggi_0_20261218_222233_781.log. Riletti 17 materiali, zero ulteriori modifiche |
| a9a289cc8fe3fafa9b6dc7c644a485cac09a8e86 | Kael in Entry dopo riavvio | PASS | personaggi_Kael_20261218_222558_292.log. Otto clip e otto immagini. Controllati colore e orientamento |
| a9a289cc8fe3fafa9b6dc7c644a485cac09a8e86 | Interazione Varro | PASS | personaggi_Varro_20261218_222657_592.log. Dialogo con tre scelte |
| a9a289cc8fe3fafa9b6dc7c644a485cac09a8e86 | Folla | FAIL | personaggi_Folla_20261218_222841_549.log. Solo cinque tipi su sei |
| a9a289cc8fe3fafa9b6dc7c644a485cac09a8e86 | Filtro di Soglia | PASS | filtro_soglia_1_20261218_223213_057.log. Generato M_PP_Soglia con rendering attivo |
| a9a289cc8fe3fafa9b6dc7c644a485cac09a8e86 | Protagonista e ambiente | FAIL | prova_arte_20261218_223334_027.log. Prova interrotta per memoria, quattro scatti. Scheletro di 1,561 cm, misura_scheletro_0_20261218_223515_721.log conferma altezza di importazione di 1,676 cm |
| dc60c5646a02cbf292e753e3fcaf647f1ccaa207 | Prove offline | PASS | 20 test Python di generatori e risorse, escluse le prove di test_chapter_four_handoff. Altri cinque test di consegna_personaggi riusciti |
| dc60c5646a02cbf292e753e3fcaf647f1ccaa207 | Compilazione incrementale | PASS | compila59_20261218_224005_258.log. Sette azioni, UnrealEditor-LaGola.dll aggiornata alle 22.50.21, modulo Eidolon già aggiornato. Avvisi di deprecazione relativi a PREPROCESSOR_JOIN e GetMovementBase |
| dc60c5646a02cbf292e753e3fcaf647f1ccaa207 | Ripresa al capitolo quattro | PASS | Clang x64, ENTRY_MUTATIONS=1, produttore cbc95d48f27605126069f561f9cc4f21567ca50d06c8ec9975973d23d70370db. Confrontati 29 campi e rilevati i tre errori intenzionali. Prova con servizi simulati |
| dc60c5646a02cbf292e753e3fcaf647f1ccaa207 | Prima ripetizione del giro visivo | FAIL | prova_arte_20261218_225030_612.log. Protezione della RAM a 1,3 GB residui. Due scatti di Soglia, interruzione durante la generazione del primo piano. Nessuna prova sulla nuova scala in questo giro |
| fc655a51e0e05c23013366ed6cd68ddf909c07d2 | Indice audio | PASS | Due prove di tests/audio_gola.py con gli originali disponibili. Verificate le impronte e i percorsi distinti. Rifiutato un indice alterato anche a parità di numero di elementi |
| fc655a51e0e05c23013366ed6cd68ddf909c07d2 | Prima importazione di voci ed effetti | PASS | audio_gola_Audio_1_20261218_225925_516.log. Unreal ha salvato 1.082 pacchetti, zero errori e 15 avvisi nel riepilogo. In 84 file il controllo indica un possibile clic al confine del campione. Importatore iniziale con selezione esplicita Audio, prima dell'aggiunta dell'opzione Tutto |
| fc655a51e0e05c23013366ed6cd68ddf909c07d2 | Primo tentativo di riapertura e importazione delle musiche | FAIL | audio_gola_Tutto_1_20261218_230629_378.log. Arresto per memoria prima dell'esecuzione dello script |

La revisione b58ff28 e la successiva a9a289c sono fotografie locali intermedie dei sorgenti. I riferimenti pubblicati per ripetere le verifiche sono dc60c56 e il suo successore fc655a5. La copia di prova differiva anche per i due generatori originali delle comparse, lo script di verifica dei bundle e il verificatore della migrazione. Questi quattro file non sono richiamati dal gioco nelle prove riportate.

Restano NON ESEGUITI su questa revisione il giro completo dei sei scatti, la conferma in scena di tutti i tipi di comparsa, la generazione delle mappe in Unreal, il confronto in gioco del braciere e il collaudo da un checkout pulito. Packaging e avvio autonomo rimangono NON ESEGUITI su indicazione di Brendon. Le prove precedenti restano riferite ai rispettivi commit.

## Profilo ridotto su Windows con 16 GiB

Le prove seguenti usano UE 5.9.0, editor con `-game`, DX12 fuori schermo, 960×540 e audio disattivato, salvo i comandi di importazione. La base è `f1cc9b604ed032550e8cb04d0aeb255e1076f3fb`. Le revisioni intermedie sono incluse nel ramo della PR. Il lavoro è stato compilato nella copia di prova con sorgenti e configurazione confrontati con Git. Queste misure non sono un confronto a parità di RAM libera.

| Prova | Risultato | Riscontro |
|---|---|---|
| Prova precedente alla riduzione | FAIL | `prova_arte_20261218_225030_612.log` ha registrato due foto e 295 plugin del motore. La protezione ha interrotto la discesa. Picco fisico non misurato. |
| Compilazione di `6f13767234d8448b9206bdc41787a703b19e6215` | PASS | `compila59_20261218_232040_326.log`, 8 azioni e DLL LaGola aggiornata. |
| Attraversamento e sei foto | PASS per il contenuto | `prova_arte_20261218_233153_718.log`, 76 plugin del motore, 1.622 abitanti, 262 routine e 24 corpi. Gilda S05, piano 1 con i due modelli B01, percorso di 104 passi su 1.301 caselle raggiunte. Scheletro visibile di 156,029 cm. Coperchio a −98° e morso del Mimic. Restavano case bianche, testo doppio e scrigni scuri. |
| Chiusura nello stesso giro | FAIL | Lo script ha fermato il processo dopo `Game engine shut down` con 1.495 MiB disponibili. Il CSV riporta 2.281 MiB di picco residente e 3.341 MiB di picco privato campionato. Inizio del gioco 1.660 MiB residenti, Soglia 1.970, ingresso al piano 2.088. Valori distinti dalla VRAM. Nessuna misura affidabile degli fps in modalità foto. |
| Corrado dopo il ripristino di ACL in `7e0bb50fdff0f602f2bf673e9c970b7922e119f4` | FAIL | `personaggi_Varro_20261218_233937_280.log` interrotto a 1.076.512 KiB disponibili prima del dialogo. Nessuna ricompressione osservata fino allo stop. |
| Importazione musicale senza rendering | PASS | `audio_gola_Musica_1_20261218_234243_106.log`, 9 brani nuovi su 52 verificati, zero errori e 8 avvisi. Con 1.082 voci, effetti e suoni ambientali già verificati si arriva a 1.134 pacchetti locali. Il controllo dei metadati non sostituisce una prova di ascolto. |
| Compilazione incrementale di `dde45db420dc6ef8f98ae26cb52571bc39be3f0b` | PASS | `compila59_20261218_234917_198.log`, 9 azioni, DLL LaGola di 5.458.432 byte aggiornata il 19 dicembre alle 00.41.50 locali. Eidolon invariato. Avvisi di deprecazione per Cascade e PREPROCESSOR_JOIN. |

Il codice evita le richieste di caricamento dei 236 modelli del villaggio non risolti nella copia di prova, preservando il kit procedurale. I materiali di riserva delle case ora usano tinte distinte e i sottotitoli non devono ripetersi nel registro a schermo. La luce di rimbalzo della pietra nelle cripte usa la SkyLight esistente. Su questa revisione servono ancora il confronto visivo, una prova di stabilità, il riavvio e la conferma da checkout pulito. Packaging e avvio senza Editor restano NON ESEGUITI su indicazione dei proprietari.

## Ripristino grafico e prova a memoria ridotta

Prove locali sotto Windows con Unreal Engine 5.9.0. Il profilo ridotto usa DX12, rendering fuori schermo e audio spento nelle acquisizioni. Le prove misurano il processo Unreal. La memoria fisica del processo, i byte privati e la memoria disponibile per il sistema hanno significati distinti.

| Prova | Risultato | Riscontro |
|---|---|---|
| Superfici | PASS | Il primo comando senza rendering ha conservato 54 texture e non ha prodotto tutti i materiali. Al riavvio con rendering il controllo ha verificato le 54 texture e quattro materiali base. Zero errori, 18 avvisi. Registro `superfici_1_20261219_004953_582.log`. |
| Profilo leggero della PR 17 | PASS funzionale | Su `2cd373497d090c78e70aba0f5b3d4e4f5e85f4cf`, albero identico al merge `a331defbe222c6b9511d646f3674f1aa605a59ad`, sei scatti, 1.403 caselle raggiungibili, percorso di 102 passi, uscita regolare dopo 318 s. Registro `prova_arte_20261219_011625_084.log`. Picco fisico 2.825 MiB, privati fino a 3.380 MiB, minimo libero campionato 1.720 MiB. Il precaricamento si è sospeso. Non è una misura di fluidità. |
| Comparse della PR 17 | PASS funzionale | Corrado visibile e dialogo aperto in `personaggi_Varro_20261219_012212_706.log`. Sei tipi presenti e otto pose di controllo in `personaggi_Folla_20261219_012336_549.log`. Si vedono ancora capelli che coprono gli occhi, finiture poco definite e il segnalino sopra la prima comparsa nella panoramica. |
| Resa del primo piano | FAIL visivo | Nella prova delle 01.16 il personaggio e lo scrigno sono quasi neri. Pavimento e aperture restano visibili. Il controllo della posa o del morso non certifica la luce o la qualità dei materiali. |
| Geometrie Cenere | PASS offline | Due prove verificano 12 modelli, centri, orientamento, estensione del portico e posizione dello zoccolo. Il controllo delle impronte dei pacchetti ha coperto 323 mesh, più materiali e texture della selezione di Soglia. |
| Compilazione incrementale del borgo | PASS | Sorgenti e configurazione confrontate con `790cc9a41cf0baae286c33ad3f6c9ff025aea87d`. Cinque operazioni, DLL LaGola nuova di 5.463.040 byte, Eidolon invariata. Registro `compila59_20261219_012727_697.log`. UBT ha scritto anche una traccia automatica di 66,4 kB nel profilo Windows. |
| Percorso di Campagna | PASS offline | La validazione ha controllato prologo, 21 piani iniziali, 79 piani provvisori, 23 capitoli e 100 livelli della Scala. Sei prove di `tests/route_packages.py` superate in 9,277 secondi con dati di prova. Sono distinti dalla generazione reale. |
| Borgo e primo piano | PASS funzionale | Su `790cc9a41cf0baae286c33ad3f6c9ff025aea87d`, registro `prova_arte_20261219_013528_708.log`, 414 s. Il borgo ha usato tutti i 12 tipi, con 178 componenti singoli e 178 collisioni. I materiali non hanno permesso il raggruppamento in istanze. Sei scatti, 1.608 caselle raggiunte, percorso di 106 passi, chiusura regolare. Picco fisico 2.826 MiB, privati fino a 3.342 MiB, minimo libero campionato 2.621 MiB. Restano tratti bianchi sul molo e sullo sfondo, zone buie nelle cripte e avvisi di simulazione dei nemici. |
| Collegamenti della consegna 08 | PASS offline | Sei prove in `tests/riscontro_innesti.py`. Cinque controlli statici sui sei percorsi, una prova Python con la sequenza reale di 24 generatori in modalità di validazione. Non dimostrano l'equivalenza con gli originali storici o il funzionamento a runtime. |

La prova da copia pulita, la pubblicazione delle eventuali risorse autorizzate e la prova giocata della Campagna rimangono separate. Cottura e avvio fuori dall'Editor restano NON ESEGUITI su richiesta di Brendon.

## Campagna e ripristino del progetto unico

Windows, Unreal Engine 5.9.0. Candidato `61ea33f34c3d0567d9629304a2c949e8c6c1ac13`, codice C++ di gioco e configurazione invariati da `224246f0a4827c9d7eb715587e1a6a3af70f412b`. Controlli svolti nella copia di prova con i file del candidato, tranne dove indicato.

| Prova | Esito | Riscontro |
|---|---|---|
| Prima generazione su 224246f | FAIL | Registro campagna_20261219_014240_289. Arresto dopo 21 mappe sulla proprietà body_pivot. Copia parziale conservata a parte. |
| Generazione con nomi nativi | PASS | campagna_20261219_015127_992. Importati quattro modelli del Mine Borer e tre suoni. 224 mappe verificate due volte con dimensioni, intestazioni e SHA-256. Partenza da ValdrisPrologue. Zero errori, nove avvisi fra cui ridenominazioni all'importazione. |
| Controlli offline | PASS | Sei prove di riscontro_innesti.py, tre di test_campaign_route.py, quattro rifiuti prima del capitolo 4. test_chapter_four_handoff.py con tre mutazioni rilevate e ripresa di 29 campi mediante servizi simulati. |
| Percorso della Campagna | PASS | Sei programmi C++ indipendenti compilati ed eseguiti con Clang su Windows. campaign_route, route_campaign, route_abyss, route_input, abyss_progression e campaign_motion. Il simulatore ha coperto anche le 720 sequenze delle città e quattro finali. Non equivale a una partita completa. |
| Matrice del recupero | PASS | controlla.py verifica 212 decisioni, 66 gruppi, 61 mesh e 1.008 griglie. |
| Ripristino dei quattro lotti | PASS | Quattro prove sintetiche, poi lo script del candidato applicato a un checkout pulito di 224246f. 2.873 file controllati e copiati con impronte corrispondenti. git status pulito. |
| Primo import del braciere | FAIL | braci_import_20261219_015509_864. Il sottosistema StaticMeshEditor non era inizializzato nella modalità da riga di comando. |
| Secondo import del braciere | PASS | braci_import_20261219_020259_620. Controllo diretto del corpo fisico su entrambe le versioni. Un convesso ciascuna e margine prudenziale 38,66 cm. Zero errori, sette avvisi. La correzione di checkpoint_review.py è nel commit di questa registrazione successivo al candidato. |

L'importazione non verifica da sola la collisione in partita o la qualità delle immagini. Avvio diretto di Soglia, prove di gioco su entrambe le mappe e riscontro finale da checkout pulito restano da confermare separatamente. Packaging e avvio autonomo NON ESEGUITI su richiesta di Brendon.

## Verifica su Windows dopo il merge 893cca4

Unreal Engine 5.9.0. Il clone pulito e la copia di collaudo per le modifiche successive hanno cartelle Saved separate.

| Percorso | Esito | Riscontro |
|---|---|---|
| Collisione iniziale | FAIL | braci_base_20261219_020443_926. Durante LoadMap la traccia sulla mesh non rilevava collisione semplice. |
| Collisione dopo l'avvio | PASS | braci_base_20261219_021127_796 e braci_R12_20261219_021221_239. La mesh viene preparata prima di assegnarla. Al controllo il corpo fisico esiste e blocca il personaggio. Tre passaggi liberi e rientro riusciti per ciascuna variante. |
| Valdris e Kael | PASS | personaggi_Kael_20261219_020641_914 e personaggi_Kael_20261219_021620_752. Otto clip e otto fotogrammi per sessione. Nella seconda la facciata conserva il dettaglio del legno e il materiale è visibile dalla prima posa. Restano scuri i bordi del cortile. |
| Inquadrature del braciere | PASS | braci_base_20261219_021729_747 e braci_R12_20261219_021823_968. Rieseguite le prove fisiche senza modificare la mappa. Sei scatti senza barre di gioco. Le braci della seconda variante hanno contorni più spigolosi. Si notano giunti scuri fra le lastre e luce molto intensa sul portale. |
| Compilazione pulita | PASS | `893cca49ed58884302d2e546768e2a24b681ba13`. compila59_20261219_021915_859. 176 azioni in circa 22 minuti. Entrambe le DLL ricostruite. Avvisi di deprecazione per Cascade, PREPROCESSOR_JOIN e accesso diretto ai parametri LOD. L'UBT produce anche una traccia automatica nel profilo Windows. |
| Ripristino aggiuntivo | PASS | Stesso clone. Oltre ai 2.873 file iniziali, copiati dalla prova precedente e verificati 1.134 file audio, 54 texture e quattro materiali. SHA-256 dell'indice privato aggiuntivo `fee253ff89e3f6bcc4a90377763a7254fb0f6c79be1ce2af6c61ec0fd0f2f526`. Il confronto con i manifesti di Grafica Gola conferma 323 destinazioni su 323. |
| Filtro Soglia | PASS | Sul clone di 893cca4, filtro_soglia_20261219_024122_581. Generato M_PP_Soglia, zero errori e dieci avvisi. |
| Partita e ripresa iniziali | PASS | Sul clone di 893cca4, QA_746354698. Due volte 45 secondi con invulnerabilità. Livello 1 e tre monete riletti. 113 e 158 passi fra le scale, 1.393 e 1.512 celle raggiungibili. Un blocco recuperato nella seconda partita automatica. |
| Prima compilazione audio | FAIL | compila59_20261219_025846_562. Errore C2181, mancavano le parentesi del ramo con la macro di log. |
| Compilazione e svolte | PASS | Sorgenti e configurazione del candidato `442a6959f9d886c1dd4bdc6d050c37d300743fed` in staging. compila59_20261219_030427_594. Nuova DLL LaGola. Dodici casi di tests/passo_griglia.cpp superati. Il camminatore limita l'anticipo al primo cambio di direzione. |
| Mixer offline | PASS | Stesso candidato. Profilo AudioQAed890314f88349d7b33be683081600f1. Effetto cassa, voce e musica di Soglia, stereo a 48 kHz, valori RMS 0,02937, 0,02880 e 0,01720. Quattro intervalli silenziosi. Uscita fisica muta, non verificati tutti gli eventi di gioco. |
| Registrazione e ripresa in Prima Discesa | PASS | Stesso candidato. QA_Valdris_BCB6B7A8648F4733B022F7EA1852A23A. Al secondo avvio il profilo era occupato e il personaggio a Valdris aveva capitolo 2, cursore 1 e obiettivo abyss_floor_1. |
| Percorso verso porta_0 | FAIL | Stesso candidato. fluidita_20261219_030734_827. In 116,4 s misurati, 29,12 fps e 2.805 MiB di picco fisico. Sei cadute sotto la mappa presso il raccordo fra staccionata e molo e 16 avvisi sulle luci. Il contatore di blocchi da solo non rilevava il difetto. |
| Partita in La Gola | PASS | Stesso candidato. QA_1589015444. 150 passi e 1.580 caselle raggiungibili, due nemici sconfitti, zero blocchi in 45 secondi. |
| Ripresa in La Gola | PASS | QA_1589015444. Nuovo processo, riletto livello 1 e zero monete. 147 passi e 1.570 caselle raggiungibili, sei nemici sconfitti, 27 monete. Un blocco recuperato seguendo la griglia. Il salvataggio principale è rimasto invariato. |
| Raccordi del molo | PASS collisioni, FAIL tragitto | `47b68d1174121f824437416cac4b0e502f7d9a37`. compila59_20261219_031307_896 e fluidita_20261219_031619_311. Due ostacoli laterali e centro libero. Zero avvisi di mobilità o di simulazione, 28,72 fps su 151 secondi. Tre blocchi nello stesso angolo prima della seconda meta. |
| Generazione di Prima Discesa nel clone | PASS | Sul clone di 893cca4, campagna_20261219_031949_196. Preparati lo scheletro e l'animazione del Crawler, 224 mappe verificate due volte con dimensioni e SHA-256. Zero errori, nove avvisi fra cui priorità grafiche e rinomina automatica di risorse. Indice locale `d8c1addf63fbf55b8072abe7fba2aa04f44393e37a8c6d3b343bc6985024e21e` (SHA-256). |
| Materiali e movimento | PASS compilazione | Sorgenti e configurazione del candidato `b59fb059752502caa4282fbf4779a8a48c909732`. compila59_20261219_032417_200. Materiali di riserva per 15 superfici e arretramento del camminatore prima di aggirare gli ostacoli. |
| Camminata senza foto | PASS misure, percorso parziale | Stesso candidato. fluidita_20261219_032617_144. 4.695 fotogrammi in 166,7 s misurati a 960×540 in finestra virtuale, profilo ridotto a 30 fps. Media 28,16 fps. Mediana 33,34 ms, p95 34,46 ms, p99 43,95 ms. 37 fotogrammi oltre 50 ms. Picco fisico 2.871 MiB e minimo libero 3.676 MiB. Raccordi laterali verificati e centro libero. Tre tappe su sei e 25 m alla porta allo scadere, zero cadute e blocchi. Un avviso di movimento, zero avvisi di mobilità delle luci. Restano scatti e cambi di posizione della folla rilevati dall'osservatore. |
| Materiali in scena | PASS funzionale | Stesso registro. Venti slot aggiornati, prima zero. I pezzi sui quali interviene la sostituzione generica passano da 165 a 66. Non riconosciuto lo slot m_catrame. Il contatore preliminare di WorldGrid include anche volumi di collisione e si ferma a 40. |
| Molo e percorso a piedi | PASS geometria, FAIL visivo | Stesso candidato. Sei viste in raccordi_20261219_032955_389. La traccia su molo e argano identifica M_GolaTriplanar2. Sulla staccionata chiara appare M_Gola. La sesta inquadratura è contro un muro. |
| Staccionate e piattaforme | PASS mirato | `9cc60437696dd31f0d0d3bde212114a7ca5f347d`, compila59_20261219_033204_874 e raccordi_20261219_033340_075. Sei scatti rivisti. A x81 y70 nella vista obliqua del molo il materiale della staccionata è M_GolaTriplanar2. Legno visibile anche sulle piattaforme vicine. Alcuni edifici sullo sfondo restano bianchi e il terreno ha un disegno ripetuto. Nella sesta vista la telecamera diagnostica è ancora coperta da una parete. |

Le prove in modalità gioco usano UnrealEditor con `-game`. L'avvio dell'Editor completo e le prove automatiche sono misure separate. La prova finale sul merge con i controlli dei riferimenti remoti viene aggiunta al [registro condiviso](https://github.com/eidolon-game/eidolon-main/issues/4). Packaging **NON ESEGUITO**. Avvio senza Editor **NON ESEGUITO**. Entrambi esclusi su richiesta di Brendon. Le immagini, i log di macchina e i binari locali rimangono nel deposito di collaudo. Nessun caricamento di asset privati.
