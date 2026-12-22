# Decisioni per Simone

**Tre decisioni narrative prioritarie** · E01 Edran, N01 Noah, F01 quarto finale. Le varianti descrivono il lavoro che cambierebbe. Nessuna selezione predefinita. Le altre cinque voci raggruppano dubbi di produzione già emersi nel dossier. Si possono verificare separatamente. Le sigle appartengono solo a queste schede.

Per registrare una risposta annotare codice, variante o modifica, prova richiesta, fonte approvata, data. Prima dell’applicazione nel progetto serve il riscontro nel ticket pertinente. Questa consegna non lo modifica.

## E01

### La caccia può proseguire senza aver preso il diario di Edran?

La [storia, capitolo 6](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L278-L305) presenta una missione secondaria. Il [copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-03/chapter-06.md#L5) associa la chiusura a incontro e consegna. L’[inserto](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-03/chapter-06.md#L24) propone un incontro narrativo necessario in attesa di decisione. [mq_06](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L318) è principale ed è prerequisito di [mq_07](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L375). La [proposta in revisione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/production/canon-decisions.md#L3-L11) e la [rotta tecnica](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L182-L201) ammettono il passaggio dal campo e la pista separata.

- **A · Campo obbligatorio, racconto e diario rinviabili.** B03.02 → campo → B03.05 anche con diario assente. B03.03–04 recuperabili più tardi. Richiede allineare la dipendenza di mq_07 senza cancellare il capitolo 6.
- **B · Colloquio e presa prima della caccia successiva.** B03.02 → B03.03 → B03.04 → B03.05. Entrambe le risposte davanti alle pagine consentono di prendere il diario. Finché manca la presa si può tornare alla tenda. Questa variante impone di chiarire il carattere secondario dell’incontro rispetto alla storia.

**Prova discriminante** · Copia al campo con un solo Gigante registrato. Uscire senza il colloquio, poi dopo il dubbio ma senza la presa. In A si prosegue, in B rimane la via di ritorno a Edran. Dopo consegna ripetuta deve restare un solo diario. In entrambe le letture occorrono cento Giganti distinti, compreso il primo. L’idoneità di questo diario come prova per IV si decide in F01.

[B03.03](B03-Produzione.md#b0303) · [B03.04](B03-Produzione.md#b0304) · [B03.05](B03-Produzione.md#b0305) · [B03.06](B03-Produzione.md#b0306) · [B07.09](B07-Produzione.md#b0709)

## N01

### Quale segnale conferma che Noah è al sicuro prima del taglio ad Aureth?

La [storia, 22–23](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L786-L841) fissa la promessa e l’obiettivo. [Riunione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-08/chapter-22.md#L13) e [racconto](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-08/chapter-22.md#L25) lasciano Noah nell’Oblio. [mq_22](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1182) e il [controllo dopo il 22](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L72-L84) attestano il ritrovamento. Nessuno di questi dati specifica come Kael possa ripartire in sicurezza.

- **A · Conferma in campo alla fine del racconto.** Concludere la battuta sulla spada e rimanere sullo stesso gesto. Solo se Regia, Quest e salvataggio riconoscono questa situazione come sicura, confermare il completamento insieme alla stabilità della scena. Alla riapertura, prima del viaggio, tornare sulle mani unite.
- **B · Ellissi distinta e controllata.** Conservare il racconto concluso e lasciare la camera sulla soglia senza mostrare la partenza. Attendere la condizione di sicurezza definita da Simone con Quest e salvataggio. Solo dopo si può aprire il primo quadro di Aureth. Se manca quella condizione restare all’ultimo punto sicuro senza ripetere la promessa.

**Vincolo comune** · Il solo `noah_found_in_oblivion` non autorizza un trasferimento. Niente abbandono come obiettivo, guardiano aggiunto, ritorno anticipato a Valdris o presunzione di morte. Entrambe le opzioni specificano il momento della conferma. La circostanza che rende Noah al sicuro resta da approvare.

**Prova discriminante** · Interruzione dopo 003/004 e prima del trasferimento. In A l’ultima conferma valida comprende già la sicurezza. In B il racconto è concluso ma il viaggio resta sospeso finché la sicurezza non è verificata. Provare B09 su profilo separato per tutta la durata della decisione.

[B08.07](B08-Produzione.md#b0807) · [B08.08](B08-Produzione.md#b0808) · [B09.01](B09-Produzione.md#b0901)

## F01

### Quali prove completano le tre piste del finale IV e quando vengono riconosciute?

[Storia IV](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L1021-L1064) e [copione IV](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/endings/ending-04.md#L5) richiedono missioni, memorie, aiuto e conoscenza. [Registro freedom](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1585) richiede `mq_26` insieme a `mem_lost`, `sq_eidolon_aid`, `sec_origin`. Il [copione 24](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-24.md#L5) distingue testimonianza e prova segreta. Il [26](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-10/chapter-26.md#L15) separa sconfitta e arrivo dalla scelta. Concordare il punto in cui `mq_26` soddisfa il prerequisito senza attendere l’epilogo che dipende da esso.

| Pista | A · accettare l’evidenza del prototipo come prova della missione, previa convalida | B · richiedere la conferma separata del registro |
|---|---|---|
| [mem_lost](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1460) | Il diario e il suo contenuto valgono per `lost_memories`. Confermare il trattamento del credito ottenuto al 6. | Il diario orienta la ricerca. Fissare elenco di memorie e verifica dopo mq_19. |
| [sq_eidolon_aid](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1495) | Richiesta → segnale → riscontro producono `eidolon_aid`. Chiarire disponibilità dopo la frattura. | Confermare la missione dopo mq_20 e stabilire quale aiuto concreto e quale riscontro la chiudono. La conversazione da sola non basta. |
| [sec_origin](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L1530) | La rivelazione compresa viene accreditata alla partenza dal 24 come `origin_truth`. | Separare la verifica dopo mq_24 dalla rivelazione. Specificare la prova e come rivederla prima di scegliere. |

**Compatibilità** · La [proposta](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/production/canon-decisions.md#L13-L21) è provvisoria. [Scelta e azioni secondarie](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L265-L293), [partenza dal 24](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L304-L316), [ripresa oltre il 24](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoutePort.h#L150) e [sottosistema](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/EidolonCampaignSubsystem.cpp#L902-L913) hanno significati distinti. La rotta tecnica permette i recuperi tardivi di memorie e aiuto fuori dalla Scala. Non offre una nuova verifica di Elyria al 26. Il ritorno a B10.03 è solo un riferimento di prova per la variante B.

**Prova discriminante** · A vittoria e arrivo validi verificare ogni requisito mancante, poi il profilo completo. Senza tutti i requisiti approvati rimangono I–III. Non cambiare un esito salvato, ricalcolare crediti storici o imporre la quarta scelta. In modalità prova separare stati sintetici e profili effettivamente caricabili.

[B07.09](B07-Produzione.md#b0709) · [B08.03](B08-Produzione.md#b0803) · [B10.03](B10-Produzione.md#b1003) · [B11.07](B11-Produzione.md#b1107) · [B15.01](B15-Produzione.md#b1501)

## G01

### Quando si considera formato il gruppo?

[Storia 3](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L139-L168) distribuisce gli incontri su più giorni. [Inserto degli inviti](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-01/chapter-03.md#L56) e [mq_03](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L139) non fissano una formazione obbligatoria di cinque persone. Il [banco attuale](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L211-L226) può chiudere il secondo giorno in modo aggregato.

**A** · Visite al riparo prima dell’avvertimento, senza credito ai piani. **B** · Collocare le visite nei primi tratti effettivi dell’esplorazione e allineare il momento di `companion_formation`. Chiarire se bastano le presentazioni o servono le risposte agli inviti. Confrontare il primo rientro e un profilo senza Iris. Evitare di chiudere il gruppo alla prima interazione al banco.

[B01.02](B01-Produzione.md#b0102) · [B01.03](B01-Produzione.md#b0103) · [B01.06](B01-Produzione.md#b0106) · [B02.01](B02-Produzione.md#b0201)

## V01

### Cosa basta per proseguire dalla regione scelta al risveglio di Vareth?

- [Crocevia](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-08.md#L10) e [mq_08](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L433) rispetto alle [sei destinazioni tecniche](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L192-L207). Confermare la rotta scelta oppure richiedere il completamento dei riferimenti sulla carta. Distinguere sempre informazione e viaggio.
- [Danni locali](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-09.md#L11) e [mq_09](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L485). La storia continua con le conseguenze. Concordare se un insuccesso nel quartiere consenta la risoluzione immediata del confronto o se si riprovi solo la parte mancante. Conservare danni e soccorsi.
- [Mattino](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-10.md#L12) e [pianura](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-04/chapter-10.md#L19) rispetto a [mq_10](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L543) e al [sottosistema](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/EidolonCampaignSubsystem.cpp#L871). Scegliere una versione coerente fin dal risveglio oppure una rappresentazione temporanea coerente fino alla scrittura di fine capitolo. Interrompere fra due riscontri. La traccia privata rimane anche al 19.

[B04.02](B04-Produzione.md#b0402) · [B04.03](B04-Produzione.md#b0403) · [B04.04](B04-Produzione.md#b0404) · [B04.06](B04-Produzione.md#b0406) · [B04.07](B04-Produzione.md#b0407) · [B07.08](B07-Produzione.md#b0708)

## C01

### A quale punto diventano certe le deduzioni e chi parla?

[Osservatorio](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-11.md#L5) e [cronache](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-12.md#L11) distinguono visione e deduzione. [Storia 11](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L428-L465) e [registro 12](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L654) hanno una formulazione più netta. Fissare se il diario esponga il sospetto oppure la certezza a fine ricerca. Confermare anche la condizione della convocazione senza inventare un grado. Al 13 [Iris](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-05/chapter-13.md#L5) è presente ma manca nell’elenco di [mq_13](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L707). Al 14 la fonte della voce è [Aldren nel copione](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-06/chapter-14.md#L5) e `archivio` nella [vecchia battuta](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L760). Tenere separate la persona che parla e la fonte consultata prima di assegnare le registrazioni.

[B05.01](B05-Produzione.md#b0501) · [B05.02](B05-Produzione.md#b0502) · [B05.04](B05-Produzione.md#b0504) · [B05.05](B05-Produzione.md#b0505) · [B06.01](B06-Produzione.md#b0601)

## R01

### Quali esiti dei rapporti consentono opposizione o sostegno?

[Colloquio con Riven](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-07/chapter-17.md#L26), [ingresso della Scala](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-23.md#L5) e [via all’Origine](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/act-09/chapter-25.md#L11) ammettono presenze ed esiti condizionati. La [prova tecnica](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L218-L251) usa una sola richiesta di sostegno e due chiavi. Separare i profili con solo sostegno tecnico da quelli con relazioni narrative. Definire condizioni di presenza, opposizione, chiavi richieste e opzioni pacifiche consentite. L’assenza non certifica una morte e il dissenso al campo non obbliga al duello.

[B07.02](B07-Produzione.md#b0702) · [B07.03](B07-Produzione.md#b0703) · [B07.04](B07-Produzione.md#b0704) · [B09.01](B09-Produzione.md#b0901) · [B09.02](B09-Produzione.md#b0902) · [B10.04](B10-Produzione.md#b1004) · [B10.05](B10-Produzione.md#b1005) · [B10.06](B10-Produzione.md#b1006)

## A01

### Quale variante dell’apertura deve guidare l’integrazione?

Confrontare [storia 1–2](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/story.md#L75-L138), [ordine del primo atto](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/studio/narrative/screenplay/first-descent-contract.json), [mq_01](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L5) e [mq_02](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/Data/Quests/campaign_quests.json#L56). Un’unica mattina nel montaggio. Confermare l’anticipo dei saluti e il ruolo del funzionario senza attribuirgli un nome per deduzione. Per gli ingressi C5–C7 distinguere la base aggregata dalla separazione di rapporto e reperti della [#111](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md#checkpoint). Verificare [#163](https://github.com/eidolon-game/eidolon-main/pull/163) e [#164](https://github.com/eidolon-game/eidolon-main/issues/164) prima di affidarsi alla persistenza di informazioni parziali.

[B16.03](B16-Produzione.md#b1603) · [B16.04](B16-Produzione.md#b1604) · [B16.05](B16-Produzione.md#b1605) · [B16.08](B16-Produzione.md#b1608) · [B16.09](B16-Produzione.md#b1609) · [B16.10](B16-Produzione.md#b1610) · [B16.11](B16-Produzione.md#b1611) · [B16.12](B16-Produzione.md#b1612)
