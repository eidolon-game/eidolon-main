# 00 → chat 4 · campagna giocabile e sistemi → 00 e 20

**Aggiornamento successivo.** [Consegna 08 ricevuta in forma testuale, nomi reali dei rami, file e punti di raccordo](08-integration.md). I lotti e i percorsi sotto erano una proposta iniziale. 08 ha usato Quest/Route, create_route_* e tests/route_*. I sei innesti sono da riconciliare con 00 prima dell'adozione.

**Blocco copiabile.** Avvio comunicato dalla direzione. Ramo e ricezione da confermare. Integrazione locale su feature/first-descent-staging, game 38a7e27f7db29da60d574f247881af05938c8554, tools ccb1114f0595d1503dae31f3e56765bd00cb63b0, docs contenenti 9702e91. Nessun accesso automatico agli SHA locali. Nessun permesso di pubblicazione o merge di Unreal.

### Perimetro

La chat 4 implementa i lotti funzionali dopo la Prima Discesa. Ramo isolato suggerito `feature/08-campaign-continuation`. Usare game `studio/cloud-foundation` a `863c0e14770bf5b4361c750bc9a2bda28c209f97` come riferimento accessibile discendente di integration/studio. Se il checkout è differente comunicare lo SHA e verificare i tre blob sotto prima di adattare. Nessun cherry-pick delle PR storiche. Verificare separatamente game #7, #8, #10, #12 e #23. Il fatto che una proposta esista non prova che sia collegata al gioco.

Riservare alla chat 4 soltanto i nuovi percorsi game `Source/Eidolon/Quest/Continuation/`, `Content/Eidolon/Data/Quests/Continuation/`, `tests/continuation_*.cpp`, `tests/test_continuation_*.py` e il proprio handoff. In docs proporre cambi narrativi separati in `narrative/quests/continuation/`. UI, camera, asset, Prima Discesa, menù, file di build, launcher, schema condiviso, GameMode, Subsystem, Character, campaign.json e mappa di avvio restano a 00 e ai titolari già registrati. Proporre adattatori in file nuovi. Nessun secondo gestore di salvataggi. La chat 3 detiene esclusivamente la demo Pages e i relativi workflow, separati dal gioco.

### Contratti verificabili

Da game confrontare `git rev-parse HEAD:percorso` con i blob seguenti, identici in cloud e staging.

| File | Blob e uso |
|---|---|
| Source/Eidolon/Quest/EidolonFirstDescentRules.h | 795fb049a68ac81355526c6dbce148998428e9a1 · i sette eventi restano invariati |
| Source/Eidolon/Dungeons/EidolonAbyssProgression.h | dfe6adbcb3d196a7fdf6a5d95e55eb6c79fa319a · Advance, Revision ed eventi autenticati |
| Source/Eidolon/EidolonCampaignSave.h | e838e3b93a2549542df5a703c406df8ab1cde377 · schema 1 in sola lettura |

Il sottosistema e campaign.json differiscono fra cloud e staging. EidolonDescentScene.h è un'aggiunta locale. Evitare dipendenze da quei file nel lotto isolato. Canone docs narrativa in narrative/story.md, blob 1472f5be51fcfff4c7020d14cc70ab1723ac8104.

Il confine è la conferma riuscita di FinishSecondDay in ValdrisPrologue dopo la conversazione con Riven sul piano 1 e l'avvertimento alla Gilda. Capitolo 4, ObjectiveCount 0, FirstDescentCursor 7, chapter_3_riven_spoken e chapter_3_resolved, nessun finale. Il primo piano può essere implicito. Usare GetAuthoredAbyssCompletedFloor() = 1 e GetAuthoredAbyssRevision() = 1, non dedurre il piano dal solo campo grezzo e non confondere la revisione con RealityRevision. Il prossimo ingresso è AbyssFloor002. Un errore di scrittura mantiene il vecchio stato e consente un nuovo tentativo.

Per ogni proposta distinguere ActiveChapter, AuthenticatedFloor, TargetFloor, ExpectedRevision, Kind, Source e Subject. Il produttore runtime autentica contesto e vicinanza. Il riduttore propone lo stato. 06 persiste una sola copia con tutte le ricevute e solo allora 00 pubblica lo stato in memoria. Le interazioni speciali dei piani usano i propri adattatori. Nessuna scorciatoia tramite contatore Arena. Dialoghi con ID stabili e testi IT/EN, mai testo come chiave. La progressione deve rispettare Ricorda al 90 e Custode al 100.

### Lotti eseguibili indipendenti

| Lotto | Ingresso e prodotto della chat 4 | Accettazione prima della consegna |
|---|---|---|
| A · Ripresa | Fixture del confine capitolo 3 → 4 e proposta di ripresa basata su stato e disponibilità mappa | Cursor 6 rifiutato, nessun salto a 3, ripresa su 2, errore → retry senza duplicazione, mappa assente → nessun avanzamento |
| B · Dopo il piano 21 | Evento di uscita dalle Miniere e obiettivo successivo isolati, conservando i produttori 2–21 | Non ricreare i 21 piani. Bloccare l'accesso al 22 finché manca la mappa. Provare revisione obsoleta, replay e save fallito. Nessun premio doppio |
| C · Capitoli e dialoghi | Pacchetti dati IT/EN e condizioni di transizione fine 4 → 5 → 6. Confrontare testo e ordine col canone. | Nessuna apertura prima del Custode. Edran e diario facoltativi secondo le decisioni aperte. Nessuna anticipazione o dipendenza da una scena mancante |
| D · Sistemi | Proposte pure di costi, ricompense, compagni e sblocco con ricevute e prerequisiti espliciti | Testare limite, rollback, morte e ricarica. Non scrivere file utente. Nessuna seconda autorità o modifica del formato condiviso |

A e C possono partire dai dati. B dipende dalle regole esistenti, non dal rendering. D consuma il contratto concordato con 03/04/06/08. Le prove su fixture non indicano che la campagna sia giocabile. La promozione richiede il test in motore con la build integrata.

### Risposta da copiare alla consegna

Restituire lotto, owner, base e head Git completi, stato PR se esiste, elenco percorsi, diff, ID e contratto modificato, comandi e risultati, prove in motore mancanti, rischi e punto di innesto richiesto a 00. In game compilare ogni test isolato con `c++ -std=c++17 -Wall -Wextra -Werror -pedantic tests/continuation_nome.cpp -o /tmp/continuation_nome` ed eseguirlo. Per Python usare `python3 -B -m unittest discover -s tests -p 'test_continuation_*.py' -v`. In staging 00 riesegue la suite portabile, applica l'adattatore su un ramo isolato e rinvia a 19/20 la verifica di avvio e ripresa. Al primo conflitto fermare solo il file condiviso e restituire il delta. Nessun invio effettuato.

**Aggiornamento sul lotto D.** Rivedere [game #31](https://github.com/eidolon-game/eidolon-game/pull/31) a b679e174d6fe6ade3d561a940144e407e1d25ee9. Le regole di chiavi e tracce, crescita armi, affinità, branco e fasi boss sono proposte isolate. Non duplicare i cinque file. Nessun trasferimento automatico del sistema di elementi nel canone. A e C restano disponibili. Il suggerimento di game #30 per le ricevute di scrittura è già implementato in staging ea5627f. Non aggiungere un altro produttore di log.
