# 00 → 08 · Primo ingresso nel capitolo 4

Game `f2190c8` → `d22cbb04eada752002858621ab3ec098ff1a6f48`, ramo locale `feature/00-entry-consumer-parity`. Confronto col testo `Eidolon-08-consumer.md` di Game `5791c74a078f55f85f637bd80dea2802aa3802ce`. Servizi UE simulati. Il modulo 08 non è presente nel checkout di 00.

## Tre casi copiabili

Slot campagna, Schema 1, tutti i campi non indicati ai valori predefiniti. **A** ha Chapter 4, FirstDescentCursor 7, ObjectiveCount 0, AbyssFloor 0, StairFloor 0, AuthoredAbyssCompletedFloor 0, bAuthoredAbyssRicordaHeard false, Ending None e RealityRevision 1. Flags contiene esattamente family_original, chapter_1_resolved, chapter_2_resolved, chapter_3_riven_spoken, chapter_3_resolved, noah_present. Memories contiene solo family_before_noah. Ogni variante riparte da A.

| Caso | Unica variazione | LoadCampaign | Vista V1 corretta / AcceptsDescent riferito da 08 |
|---|---|---|---|
| A · entry | Nessuna | true | presente / true |
| B · wrong_counter | AbyssFloor = 1 | true | assente / false |
| C · missing_memory | Togliere family_before_noah | true | assente / false |

Il vettore proiettato da ReadRouteCheckpoint è identico per A, B e C. I due rifiuti dipendono dallo stato persistente fuori dalla proiezione. Confrontare sulla stessa istanza del sottosistema. La vista finale esiste soltanto per A.

```text
Committed = {4,7,0,true,true,false,{0,false}}
FEntryV1  = {1,Committed,1,1,2,1}
```

- **Committed** contiene Chapter, Cursor e ObjectiveCount di tipo int, RivenSpoken, SecondDayResolved e HasEnding di tipo bool e Abyss con CompletedFloor int e RicordaHeard bool. Proietta capitolo, cursore, conteggio, flag Riven e risoluzione del terzo capitolo, presenza del finale e progresso authored salvati.
- **FEntryV1** contiene ContractVersion, Committed, ObjectiveTarget, EffectiveFloor, TargetFloor ed ExpectedRevision. I cinque scalari sono int. Obiettivo dungeon a 0/1. Piano grezzo 0 implicito o 1 esplicito → piano effettivo 1 → AbyssFloor002, revisione authored 1. La vista non viene salvata. La revisione authored è distinta da RealityRevision. Anche senza family_original e con RealityRevision 0 la fixture è accettata.
- **Commit** dopo Riven e l'avviso transitorio alla Gilda. La successiva interazione chiama FinishSecondDay. La copia riceve chapter_3_resolved, capitolo 4 e conteggio zero. Solo al successo di SaveGameToSlot tramite WriteCheckpoint si esegue `State = Snapshot`. Se fallisce, il capitolo 3 resta attivo. Nessuna chiave di idempotenza separata. Capitolo e ricevuta persistente impediscono la seconda conferma.
- **Gate di 08** all'ingresso valido, `AcceptsDescent=true` e `CanResume=false`. Evitare CanResume e Port.Reload come condizioni d'ingresso. CanResume riguarda il ritorno dopo il Custode. La sola accettazione della discesa non identifica il primo ingresso. Preservare la verifica di destinazione, revisione e pacchetto nel prologo.

## Riscontro sui due lati

LoadCampaign, V1_f2190c8 e V1_corrected provengono dalle prove locali sul codice di Game. L'ultima colonna proviene esclusivamente dal testo di 08. LoadCampaign coincide su tutti i casi. Schema 2 è un errore di caricamento.

```text
case LoadCampaign V1_f2190c8 V1_corrected AcceptsDescent_reported
after_riven 1 0 0 0
entry 1 1 1 1
explicit_floor 1 1 1 1
descriptive_only 1 1 1 1
missing_riven 1 0 0 0
missing_memory 1 1 0 0
early_credit 1 0 0 0
wrong_counter 1 1 0 0
missing_cursor 1 0 0 0
premature_return 1 1 0 0
bad_schema 0 0 0 0
```

Il controllo V1 iniziale era troppo permissivo in tre casi. Solo la vista isolata ora richiede evidenza Veyr, contatori inutilizzati a zero e assenza di chapter_4_resolved, noah_disappeared, abyss_guardian_defeated e route_guild_door. Il seme artificiale AbyssFloor 14 è diventato un caso negativo. Per l'ingresso canonico il produttore reale con servizi sostitutivi corrisponde su 29 campi sia dopo Riven sia dopo la Gilda. Verificate doppia lettura senza scrittura, conservazione dello stato su errore di lettura e nuova copia identica al retry. Il sottosistema non espone una lettura generica dei ricordi. La memoria abyss_ricorda assente nella fixture non è verificata separatamente dalla vista.

Da Game corretto eseguire `python3 -B tests/test_chapter_four_handoff.py -v`. Passati 11/11 confronti con i valori attesi di 08, 16 test Python, 26 suite C++17, ASan, UBSan e tre regressioni deliberate rilevate. La patch incrementale `Eidolon-00-V1-08.patch` richiede Game f2190c8. SHA-256 `60b7462c6b5cbc4b79e6e9048786fdfd5797cce21eeb8c1b5e310e47c5f77896`. Nessuna modifica al produttore, al formato della vista o al kit. Restano da verificare il controllo reale di 08 sul medesimo checkout e il gioco in UE.
