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

- [201 riferimenti iniziali](ref.tsv) comprendono 86 rami, 57 teste di PR, 57 merge di prova e un riferimento tecnico di Gola. Le simulazioni di GitHub non sono commit integrati. Ogni riga riporta l'ora di lettura, lo SHA del commit e l'albero. La colonna dei file selezionati misura la corrispondenza iniziale per percorso e blob. Gli adattamenti sono descritti nella [mappa](mappa.md).
- Per ciascun repository sono stati letti i riferimenti pubblicizzati da Git, le PR e le issue in stato `all`, le release, le discussioni, i commenti in linea e gli artefatti. Pagine da 100 elementi, avanzamento fino all'esaurimento del collegamento `next`. Nella fotografia iniziale è bastata una pagina per endpoint e repository. Gli identificativi di tutte le PR coincidono con le teste Git. Le versioni dei rami sono risolte allo SHA, senza affidarsi ai titoli.
- [PR](pr.tsv), [commit per PR](commit-pr.tsv), [diff per percorso](file-pr.tsv), [issue](issue.tsv) e [artefatti](azioni.tsv). La firma SHA-256 del diff è calcolata sui byte restituiti da Git per la base comune e la testa, con `-c core.quotepath=false diff --no-ext-diff --no-textconv --no-renames`. Le 57 verifiche di review non riportano approvazioni o richieste di modifica formali. Le conversazioni sono separate. Sono stati individuati sette artefatti CI di IA e quattro di Pages. I [sette archivi di Game](artefatti-ci.tsv) sono stati verificati successivamente. Il contenuto dei quattro ZIP Pages rimane non verificato.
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

[eidolon-web al commit di riferimento](https://github.com/eidolon-game/eidolon-web/tree/4c5066cfcd36234965de79088d3e39c06a396a82) mantiene la pubblicazione. [Ingresso storico](https://eidolon-game.github.io/eidolon-web/), [Basic](https://eidolon-game.github.io/eidolon-web/basic) e [Ultra](https://eidolon-game.github.io/eidolon-web/ultra) hanno risposto HTTP 200 seguendo i normali reindirizzamenti. [Impronte delle risposte](demo.tsv). Il controllo riguarda la risposta HTTP. Per i controlli di gioco del workflow e la verifica integrale degli asset vedere [Basic e Ultra](ripristino-git.md#basic-e-ultra).


## Verifica delle risorse private

La verifica locale ha calcolato SHA-256 per 19.203 file tra copie di progetto, cartelle artistiche, modelli e consegne. Il conteggio comprende copie degli stessi contenuti. Per Soglia 3D sono stati controllati 14.443 file escludendo 144 log. La copia di collaudo ha ricevuto e verificato 2.007 file mediante indice locale, tra cui la mappa, gli asset Unreal e la UI. L'impronta SHA-256 dell'indice usato è `e0c1f9fa607026e9f506103c8fb9b0061463cb64365b7ad9cf42aeb6534a2096`. In aggiunta sono stati recuperati e verificati tre file dalla Gola originale, con indice separato `94e5f4155ed8e7c1f10f539d06b2b207b5c04d8d8d63d88d19953a6ff872d3d7`. In Content_Raw/Dati si trovano armi.json (11.880 forme di arma, 792 di scudo, 16 basi), stanze.txt (47 intestazioni) e ultime_parole.txt. Il totale nel collaudo è 2.010 risorse private. L'indice dettagliato, i salvataggi e i pacchetti privati restano fuori da Git. In caso di conflitto ripristinare in una nuova copia pulita. Le impronte di Kael R03 non hanno trovato riscontro nella ricerca iniziale. La [rigenerazione successiva](risorse-pilota.md) ha restituito entrambi i GLB esatti. Eventuali altre consegne restano non verificate.


## Importazione integrativa

Dalla cartella Content_Raw della Gola originale sono stati recuperati 20 FBX di personaggi e 17 di oggetti segnalati in collaudo o appartenenti alla stessa serie dei cittadini. Le 460 animazioni includono per ogni personaggio Idle, Walk e Run. I 696 pacchetti prodotti nel progetto di prova, comprese dipendenze e materiali, sono esterni a Git e aggiuntivi rispetto ai 2.010 file del ripristino. SHA-256 dell'indice locale delle aggiunte `c06a9f9215a1a6124c3cc52648700c116c1407e3d894edf6bf5cec5952871f21`. Il [procedimento di importazione](../../Eidolon/Strumenti/importa_giocatore.py) e il [README](../../README.md) descrivono il ripristino. Questo sottoinsieme non esaurisce l'archivio artistico originale.


## Aggiornamenti successivi alla fotografia

Il 18 dicembre alle 15:46 UTC le 57 PR di origine corrispondevano al censimento. Un aggiornamento del ramo comunicazione è riportato in ref.tsv e file.tsv con un'ulteriore riga temporale. L'[issue 4 della destinazione](https://github.com/eidolon-game/eidolon-main/issues/4) e la [sezione sulle decisioni aperte](mappa.md#destinazione-e-decisioni-aperte) documentano il chiarimento sulla distinzione tra base tecnica e storia. I conteggi della tabella iniziale restano riferiti all'inventario precedente alle PR.

## Originali della Gola conservati fuori da Git

Il 18 dicembre 2026 la copia privata di Content_Raw è stata verificata file per file. Le impronte SHA-256 dei 2.339 originali riletti dopo la copia coincidono con l'indice privato. Dimensione totale 4.726.443.940 byte. Sono inclusi i 33 file di dati già tracciati, verificati anche contro il checkout ignorando le differenze CRLF e LF, e 2.306 file locali, tra cui 596 FBX, 12 GLB e 1.134 WAV. L'impronta SHA-256 di indice-originali-gola.json è `66435bb46395e26fc9f4309f6c320c3a74a108981696d8ccaf158837af27c707`. Non sommare questi conteggi ai pacchetti di gioco. La copia contiene i sorgenti, inclusi quelli di materiali non ancora importati in Unreal.

Nella ricerca separata di Kael R03 sono stati aperti sette ZIP, inclusi gli archivi annidati esaminabili. I 100 GLB interni confrontati non corrispondono alle due impronte R03. Il GLB di prova locale corrisponde a R02. Anche la cronologia raggiungibile nei cinque archivi Git iniziali è stata controllata con git rev-list --objects --all. Tra gli oggetti con suffisso GLB compaiono 13 elementi in Game, cinque in Gola e 96 in Tools. Nessuno corrisponde alle due impronte R03. In Tools il blob 790cc278bb64660749ebe820a741dd6b1e82e076 corrisponde a R02. Su GitHub i tre SHA 318ef39, de59764 e c04ceac restano non verificati sia nel repository del gioco sia nella destinazione. Gli originali dei kit privati, dei bundle e dei sei innesti di Campagna rimangono da confrontare. La ricostruzione disponibile resta separata da questi riscontri.

Per controllare nuovamente le copie usare Python 3.11 o successivo e l'indice privato autorizzato. La destinazione deve trovarsi fuori da qualsiasi repository. Con --verifica lo strumento legge entrambi gli alberi senza scrivere. Per recuperare i file in una nuova cartella privata, usare la consegna verificata come sorgente e omettere --verifica. I conflitti fermano la copia.

```powershell
python -B Tools/conserva_originali.py D:/percorso/originale D:/percorso/consegna D:/percorso/indice-originali-gola.json --verifica
python -B tests/originali_privati.py
python -B Tools/verifica_migrazione.py
```

L'ultimo comando confronta le impronte Git al commit corrente con le 1.641 destinazioni della tabella, le relazioni interne delle 57 PR di origine e i 10 checkpoint. I file nati nella destinazione, compresi README, .gitattributes, verificatori e registro stesso, sono elencati a parte. Il controllo offline non interroga i remoti.

## Risorse locali dopo il collaudo di Soglia

I quattro indici privati individuano 2.713 percorsi distinti. Ai 2.010 file del ripristino e ai 696 pacchetti di personaggi e oggetti si aggiungono quattro texture, due materiali stradali e il materiale additivo degli effetti. SHA-256 iniziale di indice-strade-vfx.json `ba312afc7d7e568acfeff5da0bc4eba6d023da23a2fe48e58255348006911efe`. Questi sette file si rigenerano con la [procedura nel README](../../README.md#superfici-di-soglia-e-scia-delle-armi) e gli originali privati della Gola. Il controllo finale sulle quattro liste ha riletto e confrontato tutti i file con SHA-256. Totale 2157358720 byte.

Durante il controllo della scia il materiale additivo è stato aggiornato per consentire le istanze. Per il ripristino attuale usare indice-strade-vfx-finale.json al posto di indice-strade-vfx.json. SHA-256 del nuovo indice 845e766b959bcdd455ee8c454fb70fe924b5694bea83d1712faecf246cad79cd. I sette pacchetti sono stati riletti dopo l'aggiornamento. È cambiato soltanto M_VFX_Additivo, di cui è disponibile anche la copia precedente fuori da Git. Il conteggio resta 2.713 percorsi.

## Verifiche dopo il primo avvio su main

[Provenienza, impronte, comandi e ripristino](risorse-pilota.md) per i due GLB rigenerati, i 366 file pubblici dei kit, i 139 file del pilota e la nuova copia privata di ripristino dei 2.713 file. I due modelli di Kael sono conservati separatamente. La verifica degli oggetti Git in 16 depositi locali non ha risolto 318ef39, de59764 e c04ceac. Restano non verificati anche gli eventuali oggetti LFS non referenziati e i bundle privati di origine.

## Copie Git e stato della destinazione

Il [registro delle copie](bundle.tsv) copre i sei repository fino al merge della PR 11. Le 201 righe della fotografia iniziale, l’aggiornamento della comunicazione e le [21 righe di eidolon-main](destinazione.tsv) sono recuperabili da copie private provate in depositi vuoti. Le istruzioni e le eccezioni sono nella [guida al ripristino](ripristino-git.md). Rimangono non verificati i bundle originali esterni a queste copie.

## Personaggi in gioco e provenienza dei lotti

Il lotto Comparse mantiene 111 pacchetti. Per Kael usare il lotto privato Kael-materiali-b58ff28. L'indice Kael.json ha SHA-256 `8a1320813e6c874d6a79fb1384fe274b176d18a2bdb0978fa060ff1be2ad32b1`. I 49 pacchetti pesano 221.957.954 byte. Sostituiscono le stesse 49 destinazioni della prima importazione. Il totale dei due lotti resta 160. Entrambe le revisioni sono conservate fuori da Git. In caso di ripristino scegliere una sola revisione di Kael in una copia senza i suoi pacchetti. La versione precedente permette di riprodurre il difetto dei materiali.

Il filtro della città è rigenerabile dal sorgente con Tools/prepara_soglia.ps1. Il suo pacchetto è locale e aggiuntivo rispetto alle 2.713 risorse di base. [Procedura di prova](mappa.md#personaggi-campagna-e-prove-visive) e [risultati](prove.md#prove-dei-personaggi-e-delle-mappe-su-windows).

Il censimento dei 2.339 originali comprende 1.134 file audio PCM a 16 bit per 10.693 secondi complessivi. Si tratta di 1.051 battute in Audio/Voci, 19 effetti, 12 suoni ambientali e 52 brani musicali. I pacchetti di destinazione sono in Content/LaGola/Audio e Content/LaGola/Musica. Gli originali e i pacchetti generati sono conservati fuori dal repository. [Procedura audio](mappa.md#voci-suoni-ambientali-e-musica-della-gola).

## Grafica Gola, verifica locale del 19 dicembre

Le fonti sono i manifesti privati di Grafica Gola. Le impronte degli indici identificano le versioni senza pubblicare i file. Il primo indice di 12 case è un sottoinsieme del secondo. Le cinque alternative sono già comprese nelle quantità.

| Gruppo | Modelli censiti | Modelli con riscontro | Pacchetti mesh verificati |
|---|---:|---:|---:|
| Esterni | 435 | 87 | 87 |
| Interni | 135 | 27 | 27 |
| Moduli | 500 | 100 | 100 |
| Natura | 160 | 32 | 32 |
| Monumenti | 200 | 40 | 40 |
| Diario | 95 | 19 | 19 |
| Oggetti e Mimic | 75 | 15 | 18 |
| Totale | 1.600 | 320 | 323 |

Il cassone, lo scrigno e il tesoro hanno ciascuno base e coperchio separati. Per 1.280 alternative manca una destinazione nel manifesto di questo lotto. Si conservano fuori da Git. In altra raccolta si trovano 30 anteprime statiche del creatore e 31 parti FBX. Non sono una prova di importazione del nuovo creatore. I 213 pacchetti verificati di esterni e interni comprendono anche materiali e immagini. Non sommarli ai 323 modelli Unreal.

| Manifesto | SHA-256 |
|---|---|
| 01_case_cenere.json | `fcfb5de656306fa66856f17f954e48ca5cd967abb90e27cb53ea4aa0b5fb1176` |
| 02_esterni_interni.json | `5440df01cd9925b889de3be448a1223b4a09ea190005cd9c7160490a0e77438b` |
| 03_ambienti.json | `fcac9cae25e03616a3a5744cf0776065ad16746add93d80c592a3a4165fc61fa` |

L'inventario rileva 1.295 esportazioni con dipendenze attribuite a Poly Haven e 305 da verificare. La classificazione delle dipendenze non concede diritti sull'intero modello. I file locali e le licenze restano separati dal codice. Per il recupero selezionare la versione corretta dai manifesti, mantenere affiancati glTF, buffer e immagini e confrontare le impronte con l'indice dei pacchetti. Le luci incorporate e le finiture procedurali richiedono una verifica in scena.

## Ripristino del progetto unico

Da un clone pulito seguire la [preparazione](../../README.md). Il ripristino controlla prima gli indici e poi ogni file tramite SHA-256. I quattro lotti locali sono pacchetti e interfaccia (2.710), dati di gioco (3), comparse (111), Kael con materiali corretti (49). Il totale di 2.873 riguarda il contenuto del deposito e non si somma al conteggio dei file Git. Il comando non recupera file da Internet. Senza accesso alla copia privata, la disponibilità dei binari su un altro PC rimane non verificata. Il clone pubblico da solo non riproduce la prova locale.
