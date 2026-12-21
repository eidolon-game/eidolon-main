# Chi decide e chi esegue

[Ingresso per gli agenti](../../AGENTS.md) · [Guida operativa](guida.md)

## Due chat principali

C’è una chat principale per il team di Simone e una per il team di Brendon. Ogni chat può delegare a **massimo tre specialisti** con compiti separati. La chat elenca nel ticket incarico, area, file, permessi e risultato atteso di ciascuno. I sotto-agenti riferiscono alla propria chat senza creare altre catene di delega. La chat controlla le prove e risponde dal proprio account.

| Area | Referente | Cosa consegna |
|---|---|---|
| Sviluppo e integrazione del codice condiviso | Simone | Sorgenti, dipendenze, revisione e prove ripetibili senza Unreal |
| Asset sorgente verificabili senza Unreal | Simone | Posizione autorizzata, ref, commit, file, SHA-256 e controlli sul formato o sulle animazioni |
| Import e integrazione in Unreal | Brendon | Corrispondenza con la sorgente, versione UE, impostazioni, esito di import e riferimenti ai pacchetti |
| Collaudo Windows | Brendon | Build e ambiente, percorso provato, risultati distinti per compilazione, avvio, partita, ripresa e packaging |

È valida la ripartizione approvata dai proprietari. Per una variazione collegare la loro decisione al ticket e aggiornare questa mappa con una PR. La disponibilità di Unreal o di un PC non trasferisce da sola un incarico.

## Responsabilità esclusive

- Ogni ticket ha **un responsabile** che tiene aggiornati stato e prossimo passo. Ogni area di lavoro ha **un solo responsabile alla volta**. Prima di scrivere, indicare nel ticket i nomi delle persone, i file riservati, il ramo e lo SHA di base. La [scheda di lavoro](guida.md#aprire-un-lavoro) accompagna i passaggi tra i team.
- Per mappe e altri binari condivisi, compresi `.umap`, `.uasset` e GLB, può scrivere **un solo autore alla volta**. La riserva copre lo stesso file anche su rami diversi. Il titolare indica l’ultima revisione o impronta e rilascia il file nel ticket. Il successore conferma la presa in carico prima di scrivere. Le verifiche indipendenti in sola lettura restano possibili.
- Per ogni PR nominare **un solo responsabile dell’integrazione** e scrivere quali test deve controllare. Su un lavoro misto distinguere il referente della prova Unreal dalla persona che esegue il merge. Attendere le approvazioni previste e rispettare le protezioni. I merge sulla destinazione comune avvengono uno per volta.
- In caso di conflitto indicare nel ticket percorsi contesi e altri ticket coinvolti. Sospendere la scrittura solo su quei percorsi. I due referenti concordano chi li completa per primo, registrano la decisione e lasciano proseguire le attività indipendenti.

## Storia e compatibilità

Per [decisione dei proprietari](https://github.com/eidolon-game/eidolon-main/issues/4#issuecomment-7846140485), il gioco è **Eidolon**. In **Prima Discesa** storia e storyboard sono di Eidolon, con Valdris e Noah. La Gola è una fonte separata di contributi compatibili. Il suo ruolo tecnico non le attribuisce autorità sul canone. La [mappa della migrazione](../migration/mappa.md#canone-narrativo-e-stato-tecnico) distingue i percorsi e spiega i nomi conservati per compatibilità.
