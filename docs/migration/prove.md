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
