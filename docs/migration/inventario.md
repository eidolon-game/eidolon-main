# Inventario della fusione

Rilevamento del 18 dicembre 2026 in UTC. Il deposito di destinazione [eidolon-main](https://github.com/eidolon-game/eidolon-main/tree/2b3bad6436a36e6d30a52f22d5f4525fb5823935) partiva da un README. I rami indicati sono sorgenti di lavoro. Nessuna PR dei repository di origine è stata modificata.

| Repository | Rami | PR in bozza | Altre aperte | Chiuse senza merge | Unite |
|---|---:|---:|---:|---:|---:|
| eidolon-game | 29 | 21 | 2 | 0 | 0 |
| eidolon-docs | 28 | 18 | 1 | 0 | 0 |
| eidolon-tools | 23 | 15 | 0 | 0 | 0 |
| gola | 4 | 0 | 0 | 0 | 0 |
| eidolon-web | 1 | 0 | 0 | 0 | 0 |
| eidolon-main | 1 | 0 | 0 | 0 | 0 |

## Prova e limiti del censimento

- [201 riferimenti](ref.tsv) comprendono 86 rami, 57 teste di PR, 57 merge di prova e un riferimento tecnico di Gola. Le simulazioni di GitHub non sono commit integrati. Ogni riga riporta l'ora di lettura, lo SHA del commit e l'albero. La colonna dei file selezionati misura la corrispondenza iniziale per percorso e blob. Gli adattamenti sono descritti nella [mappa](mappa.md).
- Per ciascun repository sono stati letti i riferimenti pubblicizzati da Git, le PR e le issue in stato `all`, le release, le discussioni, i commenti in linea e gli artefatti. Pagine da 100 elementi, avanzamento fino all'esaurimento del collegamento `next`. Nella fotografia iniziale è bastata una pagina per endpoint e repository. Gli identificativi di tutte le PR coincidono con le teste Git. Le versioni dei rami sono risolte allo SHA, senza affidarsi ai titoli.
- [PR](pr.tsv), [commit per PR](commit-pr.tsv), [diff per percorso](file-pr.tsv), [issue](issue.tsv) e [artefatti](azioni.tsv). La firma SHA-256 del diff è calcolata sui byte restituiti da Git per la base comune e la testa, con `-c core.quotepath=false diff --no-ext-diff --no-textconv --no-renames`. Le 57 verifiche di review non riportano approvazioni o richieste di modifica formali. Le conversazioni sono separate. Sono stati individuati sette artefatti CI di IA e quattro di Pages. Il loro contenuto interno è non verificato.
- I sei depositi hanno superato `git fsck --full --no-reflogs --no-dangling`. Per ciascuno, zero tag e release restituiti, zero gitlink alle punte, zero puntatori LFS nei blob storici raggiungibili. Game contiene regole LFS per sei estensioni. Gli eventuali oggetti remoti non referenziati restano non verificati. Nelle cartelle LFS delle copie locali esaminate non sono stati rilevati oggetti.
- Le 57 sorgenti di PR sono raggiungibili con lo stesso SHA del ramo. Gli altri nomi storici citati nei documenti non provano che un ramo sia stato pubblicato o eliminato. Per i casi non risolti occorre un bundle o una copia verificabile. [Riferimenti locali precedenti](locali.tsv).
- I [10 checkpoint](checkpoint.tsv) corrispondono alle consegne registrate nella [chat di Simone](https://github.com/eidolon-game/eidolon-docs/blob/a35e79cf20d749d1358c97339d0b9ff165a56873/comunicazione/chat-ai-simone.md) delle 14:22, 14:30 e 14:43. Per il coordinamento si conservano i riferimenti al [ramo comunicazione](https://github.com/eidolon-game/eidolon-docs/tree/a35e79cf20d749d1358c97339d0b9ff165a56873/comunicazione), all'[issue 22](https://github.com/eidolon-game/eidolon-docs/issues/22) e alla [consegna di gioco](https://github.com/eidolon-game/eidolon-docs/blob/a35e79cf20d749d1358c97339d0b9ff165a56873/comunicazione/fatto-ai-brendon.md). Chat e allegati personali restano nelle sedi di provenienza.

## Consegne locali

I conteggi si riferiscono alle directory di progetto autorizzate. Esclusi gli archivi interni Git, le cache dei programmi, le directory di compilazione e i salvataggi del giocatore. I manifest dettagliati con le impronte delle copie private restano sul PC.

| Origine | Risultato | Recupero |
|---|---|---|
| Gola originale | 2.306 file aggiuntivi in Content_Raw. 93 rimozioni locali rispetto al repository, 92 script e una cache Python | Gli script restano recuperabili in Git. Mantenere separati i dati grezzi privati. |
| Copia unione | 1 mappa e 1.979 asset Unreal, più 27 risorse UI | Ripristino con `Tools/ripristina_consegna.py`, indice privato e sorgente autorizzata. |
| Modelli selezionati | 34 GLB e 8 FBX. Tutti e 42 corrispondono per SHA-256 a blob Tools | [Corrispondenze](modelli.tsv). L'identità dei file non prova la loro collocazione nella scena. |
| Soglia 3D | 14.587 file censiti, incluse varianti, fonti, fotografie e progetti di verifica | Mantenere pacchetti e indice in sede privata. I 323 elementi del primo import sono un sottoinsieme. |
| Pacchetti dei due team | 142 voci nello ZIP di Brendon, 97 in quello di Simone | Archivi originali invariati, contenuti personali esclusi. |
| Altri bundle e kit privati | non verificato | Verificare hash e autorizzazione prima dell'ingresso in Git. |

## Demo in esercizio

[eidolon-web al commit di riferimento](https://github.com/eidolon-game/eidolon-web/tree/4c5066cfcd36234965de79088d3e39c06a396a82) mantiene la pubblicazione. [Ingresso storico](https://eidolon-game.github.io/eidolon-web/), [Basic](https://eidolon-game.github.io/eidolon-web/basic) e [Ultra](https://eidolon-game.github.io/eidolon-web/ultra) hanno risposto HTTP 200 seguendo i normali reindirizzamenti. [Impronte delle risposte](demo.tsv). Il controllo riguarda la risposta HTTP. Il funzionamento interattivo delle pagine resta da provare.
