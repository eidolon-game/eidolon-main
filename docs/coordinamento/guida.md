# Lavorare insieme su Eidolon

[Ingresso per gli agenti](../../AGENTS.md) · [Mappa delle responsabilità](responsabilita.md) · [Versioni e prove](../../README.md#come-provare-lultima-versione-verificata)

## Aprire un lavoro

GitHub in `eidolon-game/eidolon-main` è il registro condiviso. Cercare prima tra ticket e PR aperti. Usare **un ticket per attività** e aggiornare quello esistente se il lavoro è già registrato. Collegare ticket e PR in entrambe le direzioni. Una decisione presa in chat va riportata nel ticket prima di applicarla.

Copiare questa scheda nel ticket e compilare i primi cinque campi **prima di scrivere**. Per un controllo in sola lettura indicare i percorsi da leggere e dichiarare che nessun file verrà modificato.

| Campo | Dati da registrare |
|---|---|
| Obiettivo e responsabile | Risultato osservabile, una persona responsabile del ticket e la chat referente |
| Dipendenze | Ticket, PR, consegna di origine e disponibilità di strumenti o risorse autorizzate |
| Revisione | Repository, ramo di destinazione, SHA completo di partenza e ramo separato di lavoro |
| Perimetro | Percorsi esatti, responsabile di ogni area, autore esclusivo dei binari e incarichi distinti dei delegati |
| Accettazione | Un solo responsabile dell’integrazione, controlli richiesti e prove attese |
| Consegna | Link alla PR, SHA candidato, risultati, ambiente, prove, limiti, stato e prossima azione con responsabile |

Se `main` avanza, confrontare i due SHA e documentare la base effettiva. Se cambiano i file da toccare aggiornare la riserva prima di editarli. Applicare la [regola sui conflitti](responsabilita.md#responsabilità-esclusive) solo ai percorsi contesi.

## Consegna tra i due account

Le chat principali scrivono **quattro commenti distinti e in ordine nello stesso ticket**. Ogni risposta collega il commento precedente. Registrare sempre quale revisione e quale impronta si sta accettando. Un allegato, una menzione o una reazione non documentano la ricezione.

| Passaggio | Account | Evidenza minima |
|---|---|---|
| **CONSEGNATO** | Simone | Artefatto, repository, ref, commit completo, percorso, SHA-256 calcolato, prova disponibile e verifica richiesta |
| **PRESO IN CARICO** | Brendon | Conferma esplicita sullo stesso file, commit e SHA-256 della consegna |
| **ESITO** | Brendon | Ambiente, metodo, valori osservati, prova ripetibile, limiti e difetti. Dichiarare separatamente import in Unreal e riproduzione in gioco, con `NON ESEGUITO` per ogni prova omessa |
| **RICEVUTO** | Simone | Conferma dell’esito identificato dal link e indicazione del prossimo passo oppure del difetto aperto |

Se manca una risposta, lasciare il ticket aperto con ultimo passaggio verificato, link e azione ancora dovuta. Nessuno scrive per l’altro team. In caso di discordanza riportare atteso e osservato, sospendere quel passaggio e chiedere la rettifica sullo stesso ticket. Conservare la traccia del tentativo.

### Prova Kael R02

Il [ticket unico #88](https://github.com/eidolon-game/eidolon-main/issues/88) fissa la sorgente pubblica, il commit, il percorso e l’impronta attesa di Kael R02. Sono esclusi i GLB privati R03. È richiesto un singolo turno di prova, senza avviare un Goal di produzione. Ciascuna chat incarica **un proprio sotto-agente in sola lettura** e riporta il suo identificativo, il metodo e i risultati nel rispettivo riscontro. Ogni delegato verifica la ref, legge il blob al commit indicato, misura la dimensione, calcola lo SHA-256 sui byte originali e controlla nel GLB le animazioni Idle e Walk.

Verificare su [GitHub](https://github.com/eidolon-game/eidolon-tools/tree/checkpoint/kael-lotto01-3b38b38) che `refs/heads/checkpoint/kael-lotto01-3b38b38` punti al commit del ticket. Il seguente controllo usa Python 3 e Git per leggere il file versionato in una copia autorizzata della sorgente già disponibile, senza estrarlo. Confrontare i valori con il ticket e con il [registro del pilota](../migration/risorse-pilota.md).

```python
import hashlib, json, struct, subprocess

commit = "4b893e2a3794a4bb720dc89da84a5ed3e80f5676"
path = "pilot/export/Kael.glb"
glb = subprocess.check_output([
    "git", "--no-optional-locks", "--no-lazy-fetch", "--no-replace-objects",
    "cat-file", "blob", f"{commit}:{path}",
])
digest = hashlib.sha256(glb).hexdigest()
print(len(glb), digest)
if len(glb) != 104633092 or digest != "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f":
    raise ValueError("File diverso dal riferimento R02")
magic, version, size, n, kind = struct.unpack_from("<4sIII4s", glb)
if (magic, version, size, kind) != (b"glTF", 2, len(glb), b"JSON"):
    raise ValueError("Intestazione GLB inattesa")
data = json.loads(glb[20:20+n])
clips = [clip.get("name") for clip in data.get("animations", [])]
print(clips)
if len(clips) != 2 or set(clips) != {"Idle", "Walk"}:
    raise ValueError("Animazioni diverse da quelle attese")
```

Il controllo rifiuta impronte, dimensioni o nomi delle clip discordanti. La loro resa in gioco richiede una prova distinta. Per attestare lo scambio controllare gli autori, la sequenza, i link e i due riscontri indipendenti. Registrare i quattro collegamenti permanenti. Il [vincolo sui Prompt 3](../../AGENTS.md) resta valido anche dopo il quarto commento.

## Verificare e integrare una PR

1. Collegare il ticket e riportare in PR base, candidato, file toccati, responsabile unico dell’integrazione e prove richieste. Indicare per ciascuna prova esito e link oppure `NON ESEGUITO` con il limite.
2. Il responsabile controlla le differenze, le prove e le approvazioni sulla revisione proposta. Prima del merge ricontrolla la destinazione e l’assenza di altri merge in corso. Se è cambiata, rivaluta conflitti e prove interessate e registra la nuova situazione.
3. Solo dopo le approvazioni previste e i controlli richiesti, il responsabile integra una PR per volta. Verifica lo SHA risultante su `main`, collega le prove applicabili, rilascia le riserve e indica nel ticket cosa resta aperto. Una PR unita da sola non certifica la correzione di un difetto.

## Feedback delle demo

Cercare duplicati e aprire un ticket per ogni difetto riproducibile. Indicare demo, build o SHA testato, ambiente, punto di partenza, passi numerati, risultato atteso, osservato, frequenza, priorità motivata e prova pubblicabile. Se manca la build, segnare il dato come da identificare. Collegare la PR di correzione. Ripetere gli stessi passi sulla build corretta e registrare SHA, verificatore, risultato e prova prima di chiudere. Se la prova manca o fallisce il ticket rimane aperto.

## Finestra di build ogni due ore

**Procedura futura, inattiva.** Nessun pianificatore, runner o canale di pubblicazione viene attivato dal Prompt 2.

1. Ogni due ore, una volta autorizzata la procedura, controllare che sia disponibile un runner Windows autorizzato e che su `main` esista un nuovo SHA idoneo. Deve avere approvazioni e controlli richiesti, dipendenze disponibili e risorse autorizzate. In assenza di uno dei requisiti, o con una build già in corso, saltare la finestra e annotare il motivo.
2. Fissare lo SHA e predisporre un checkout isolato a quella revisione su Windows con UE 5.9.0, cache e cartella di uscita separate. Lasciare libere le copie di sviluppo. Compilare e produrre il pacchetto in una nuova destinazione senza sovrascrivere l’ultima build buona.
3. Provare il pacchetto fuori dall’Editor. Registrare separatamente **compilato**, **avviato in Unreal**, **giocato**, **ripreso dal salvataggio** in un nuovo processo e **pacchettizzato**. Aggiungere esito dell’avvio autonomo, ambiente, SHA, impronta del pacchetto, percorso provato e prove. Distinguere giocatore umano e prova assistita.
4. Aggiornare il riferimento all’ultima build buona e il README solo dopo i controlli richiesti e l’autorizzazione alla distribuzione. Se la build fallisce, viene saltata o il pacchetto non parte, mantenere disponibile la precedente e registrare il problema. Se manca una build buona, dichiararlo. Nessun materiale riservato nella PR o nelle prove pubbliche.

## Base del protocollo

La [consegna della migrazione](https://github.com/eidolon-game/eidolon-main/issues/4#issuecomment-7850889711) fissa `334567a2113fd8d98af35a7a44a43a3e1b4e633f`. Il [confronto con la base scelta](https://github.com/eidolon-game/eidolon-main/compare/334567a2113fd8d98af35a7a44a43a3e1b4e633f...9e2264bfb41a75fae0e7111890630fccab51d3e8) mostra 32 commit successivi e 138 file interessati. Comprende gli aggiornamenti di integrazione e verifica fino alla [PR #21](https://github.com/eidolon-game/eidolon-main/pull/21) e gli interventi su Portatore, Soglia e materiali delle [PR #22](https://github.com/eidolon-game/eidolon-main/pull/22) e [#23](https://github.com/eidolon-game/eidolon-main/pull/23).

Il ramo del protocollo parte da `main` a `9e2264bfb41a75fae0e7111890630fccab51d3e8` per includere questi lavori già integrati. Il [registro della migrazione](../migration/prove.md) e le consegne del [ticket #4](https://github.com/eidolon-game/eidolon-main/issues/4) rimangono le prove storiche. La prova del protocollo è documentale e non estende la copertura del gioco.
