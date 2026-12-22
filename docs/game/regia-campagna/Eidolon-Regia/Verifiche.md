# Prove, limiti e decisioni

**Stato della regia · REGIA PRONTA**

**Partita, ripresa nativa e resa audiovisiva · DA VERIFICARE IN UNREAL**

Queste verifiche riguardano il dossier iniziale. [#91](https://github.com/eidolon-game/eidolon-main/issues/91) riguarda il minuto e la riserva in [#109](https://github.com/eidolon-game/eidolon-main/issues/109) riguarda il tratto della [#111](https://github.com/eidolon-game/eidolon-main/pull/111). La [successiva pubblicazione del dossier](../README.md) riguarda solo la documentazione. La regia specifica i comportamenti attesi. Le richieste in fondo alle schede sono proposte per chi integra e produce.

## Riscontri documentali

- [Indice iniziale](01-Indice.md) con 10 atti, 26 capitoli, 4 finali, 29 missioni con tutte le voci di obiettivo del registro. Il suo stato in calce fotografa l’uscita dell’indice. Lo stato successivo si legge nel [registro aggiornato](Registro.md).
- [Repertorio](Riferimenti.md) confrontato con i 30 copioni di capitolo ed epilogo. Le 84 intestazioni di scena comprendono 74 scene di capitolo e 10 dei finali. Le schede nuove citano direttamente 76 ID. Altri 8 sono coperti dalle due consegne precedenti. `ch_02_sc_002` è condivisa al varco. Le 318 battute sono contate dalle definizioni, escludendo i richiami interni. I 19 elenchi di battute dello storyboard del primo atto coincidono con i rispettivi copioni.
- 16 schede di blocco con **97 verifiche aperte**. Ogni prova ha regia visiva e sonora, ripresa e condizione osservabile. Ogni scheda chiude con al massimo tre richieste. Le prove dei due riferimenti precedenti restano nei rispettivi documenti.
- Collegamenti locali e percorsi dei file sorgente confrontati con la revisione [`b11d418`](https://github.com/eidolon-game/eidolon-main/commit/b11d418b85cd27a3121c578bbd58a20e4ada7b25). I rimandi a GitHub richiedono accesso al progetto.

## Esecuzioni fuori motore

Compilazione C++17 in area temporanea a partire dai sorgenti della revisione di riferimento. Per riprodurre le tre prove autonome compilare da radice con `c++ -std=c++17 -Wall -Wextra -Werror -pedantic tests/NOME.cpp -o /tmp/NOME` sostituendo NOME con uno dei tre nomi sotto, poi eseguire il relativo binario. Le tre esecuzioni si sono concluse senza errori di asserzione.

| Prova | Risultato osservato | Limite |
|---|---|---|
| [abyss_progression](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/tests/abyss_progression.cpp) | 100 avanzamenti nell’ordine, memoria al 90. Autorità errata, salti, ripetizioni e valori fuori limite respinti. | Convalida la progressione. Non misura distanze o collisioni. |
| [route_abyss](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/tests/route_abyss.cpp) | Al 90 sono distinguibili sconfitta, ultima parola, scrittura interrotta e ripresa. | Da ascoltare la voce in partita. |
| [route_campaign](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/tests/route_campaign.cpp) | Otto attraversamenti dal Custode al 26, 100 Giganti, 720 ordini di visita, tre alleati, 100 prove della Scala, sette leggi, percorsi con incarichi anticipati, tardivi e omessi, quattro esiti. | Il modello simula le interruzioni. Non dimostra che la campagna sia percorribile su Windows. |
| [Confronto della Scala](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L109-L156) | Per ogni piano chiamata a `StairTrial` con insieme di conferme vuoto e poi esteso per ogni alternativa fino a `route_trial`. Le 125 sequenze locali risultanti coincidono con stazioni, profili e pacchetti della [tavola](Piani.md). | Il conteggio somma le possibilità per piano. Restano da verificare leggibilità, segnaletica e percorribilità. |

## Quattro finali, otto stati di controllo

Prova integrativa locale sul modello di [route_campaign](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/tests/route_campaign.cpp). Dopo `Traverse(true,true,false,0)` copiare lo stato subito prima della scelta. Per ogni riga rimuovere dalla copia i segnali assenti. Ripartire da una copia indipendente per ciascuna azione `Ending` alla stazione 5, ordinale da 1 a 4. Dopo ogni accettazione ricaricare la copia salvata e riprovare tutte le scelte. Accettate 25 scelte su 32. Respinte tutte le 100 ripetizioni dopo la conferma.

| Memorie | Aiuto | Verità | I · custodian | II · origin | III · guild | IV · freedom |
|---|---|---|---|---|---|---|
| No | No | No | Accettata | Accettata | Accettata | Respinta |
| No | No | Sì | Accettata | Accettata | Accettata | Respinta |
| No | Sì | No | Accettata | Accettata | Accettata | Respinta |
| No | Sì | Sì | Accettata | Accettata | Accettata | Respinta |
| Sì | No | No | Accettata | Accettata | Accettata | Respinta |
| Sì | No | Sì | Accettata | Accettata | Accettata | Respinta |
| Sì | Sì | No | Accettata | Accettata | Accettata | Respinta |
| Sì | Sì | Sì | Accettata | Accettata | Accettata | Accettata |

I tre segnali tecnici corrispondono a `lost_memories`, `eidolon_aid`, `origin_truth`. La matrice forza stati sintetici. Il [percorso tecnico](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L304-L316) scrive la verità alla partenza dal 24 e [il controllo di ripresa](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoutePort.h#L150) la esige oltre quel capitolo. Quindi le righe con “Verità · No” verificano l’isolamento della scelta e non provano che si possa arrivare così al 26. Il [registro narrativo](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1585) richiede `mq_26`, `mem_lost`, `sq_eidolon_aid` e `sec_origin` per IV. Restano da approvare quali azioni dimostrino le tre piste. La simulazione non abilita automaticamente il finale.

## Altri scarti da portare in revisione

Questi casi precisano il registro delle decisioni aperte nell’indice. Nessuna battuta diventa definitiva per effetto di una prova tecnica.

| Punto | Fonti in tensione | Decisione da confermare |
|---|---|---|
| Piano 2 | [Nicchie basse](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/world/dungeons/abyss-catacombs-plan.md) e [Ossario degli Archi Bassi](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Content/Eidolon/Data/Dungeons/abyss_002_authored.json) | Sviluppo e Quest chiariscano se l’elusione sia valida. Provare entrambe le letture su profili separati. |
| Capitolo 12 | [Cronache](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-12.md#L11) e [mq_12_line_1](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L654) | Regia e Quest distinguano il sospetto di rimozione dalla certezza espressa nella battuta storica. Mantenere nascosto l’autore. |
| Capitolo 13 | [Archivio](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-13.md#L5) e [mq_13](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L707) | Iris distrae il personale ed è citata nella descrizione. Manca dalla lista degli interlocutori. Verificare chi deve comparire e chi avvia l’interazione. |
| Capitolo 14 | [Testimonianza](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-06/chapter-14.md#L5) e [mq_14_line_1](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L760) | Il copione dà voce ad Aldren, il registro indica `archivio`. Regia e Audio confermino la fonte della voce prima della registrazione. |

## Protocollo minimo per Qualità e Brendon

1. Annotare versione, SHA, mappa, profilo isolato, checkpoint iniziale e ramo. Fare una prima percorrenza senza suggerimenti esterni. Registrare esitazioni, primo gesto spontaneo e durata reale distinta da pause e lettura.
2. Ripetere la prova della scheda interrompendo prima e dopo la conferma. Riaprire in un nuovo processo, registrare luogo, stato e controllo prima di muoversi. Tornare indietro e tentare la soglia in anticipo.
3. Provare morte o interruzione, uscita negata e ripresa. Verificare silenzio o sottotitoli, variante con stimoli ridotti e segnali visivi senza audio. Controllare che nessuna presentazione, ricompensa o rivelazione venga anticipata o ripetuta.
4. Per gli epiloghi duplicare il profilo **prima** della scelta. Dopo la conferma verificare un solo ramo. Allegare riscontro di stato e tempo di riavvio. Distinguere difetto, contenuto assente e scelta editoriale aperta.

**Riga di riscontro suggerita** · versione / mappa / profilo / scheda e scena / azione / atteso / osservato / tempo / stato alla riapertura / evidenza. Nessuna sessione del gioco è stata eseguita per questo dossier.
