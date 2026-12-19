# Ripristino della cronologia e verifica della demo

Il 18 dicembre 2026 la base di lavoro era [eidolon-main su main al commit 334567a](https://github.com/eidolon-game/eidolon-main/tree/334567a2113fd8d98af35a7a44a43a3e1b4e633f), con La Gola su Unreal Engine 5.9.0. Questa fotografia si ferma alla PR [#11](https://github.com/eidolon-game/eidolon-main/pull/11). Le PR successive vanno confrontate con il remoto prima della consegna finale.

## Cosa è recuperabile

I [sei bundle creati durante il controllo](bundle.tsv) coprono 223 riferimenti con data, per 1.008.701.438 byte. Sono conservati nella cartella privata Git-334567a. Includono le revisioni storiche dei file di configurazione. Non distribuire gli archivi. Il registro privato registro.json ha SHA-256 `0fb7f7b939da814dd973f921936a4e0b1804af10dc03ef3420637d5432217034`.

- [ref.tsv](ref.tsv) contiene 201 righe della fotografia iniziale più l’aggiornamento del ramo comunicazione di Docs a e21c3ac.
- [destinazione.tsv](destinazione.tsv) aggiunge 21 righe di eidolon-main alle 19.18 UTC. Include main, dieci rami e le corrispondenti teste delle PR con gli SHA dei merge verificati sulla prima linea di discendenza. Il contributo diretto [3d87e2b](https://github.com/eidolon-game/eidolon-main/commit/3d87e2b26abc59fbbce02e0bfafc6b491004fe7e) è incluso fra i merge delle PR 6 e 7. Il numero 4 identifica la discussione di coordinamento.
- Le date distinguono letture diverse dello stesso nome, inclusi i due stati di main e comunicazione. I commit condivisi da più riferimenti si recuperano una sola volta per archivio. Ogni bundle contiene l’intera cronologia raggiungibile da quelle punte.
- La cartella Git-334567a non comprende pacchetti e salvataggi del giocatore. Per le risorse esterne seguire il [ripristino privato della Gola](risorse-pilota.md#ripristino-della-gola).

Su Windows ho importato ogni bundle in un deposito vuoto, senza accesso agli oggetti dei repository locali. Ho confrontato i nomi e gli SHA dei riferimenti dopo il ripristino, eseguito `git fsck --full --no-reflogs --no-dangling` e verificato che `git rev-list --objects --all --missing=print` non riportasse oggetti mancanti. Il primo tentativo su eidolon-main aveva assegnato HEAD a un riferimento esterno a refs/heads e fsck lo ha rifiutato. Ho ripetuto la prova in un deposito nuovo con HEAD sul commit. Tutti e sei i ripristini sono riusciti.

Per verificare le copie in seguito usare `python -B Tools/verifica_bundle.py CARTELLA_BUNDLE`. Il programma confronta byte, impronte e tutte le punte contro le tabelle di questo commit. Per recuperare il progetto su D usare un percorso nuovo. In PowerShell partire dalla cartella che contiene Git-334567a.

~~~powershell
$bundle = (Resolve-Path .\Git-334567a\eidolon-main.bundle).Path
if (Test-Path .\RipristinoMain) { throw 'Usare una cartella nuova' }
git init RipristinoMain
if ($LASTEXITCODE) { throw 'Inizializzazione fallita' }
git -C RipristinoMain bundle verify $bundle
if ($LASTEXITCODE) { throw 'Controllare il bundle' }
git -C RipristinoMain fetch --no-tags $bundle 'refs/snapshot/*:refs/snapshot/*'
if ($LASTEXITCODE) { throw 'Recupero fallito' }
git -C RipristinoMain switch --detach refs/snapshot/20261218T191848Z/heads/main
if ($LASTEXITCODE) { throw 'Controllare la revisione' }
git -C RipristinoMain fsck --full --no-reflogs --no-dangling
~~~

Per un altro punto di recupero usare la riga del repository selezionato. Dopo `refs/snapshot/` indicare la colonna UTC, una barra e il nome della ref senza il prefisso `refs/`. Confrontare `git rev-parse HEAD` con lo SHA della riga. Lavorare sulla copia e mantenere il checkout precedente per tornare indietro.

## Limiti del recupero

I bundle privati originali di Simone e gli eventuali oggetti LFS senza riferimenti restano **non verificati**. Le copie di sicurezza create ora preservano solo la cronologia raggiungibile. I controlli API in Game per 318ef39, de59764 e c04ceac come alberi e come commit hanno restituito HTTP 404. I precedenti 408cfb0, 6f3dfea, 8eb466a, e453a88, 75660a2 e 6048b66d293bf331611cee7295c6a50197a9e0cc hanno restituito HTTP 422 sul percorso dei commit. Restano da confrontare i sei innesti originali del [passaggio di consegne di Campagna](https://github.com/eidolon-game/eidolon-game/blob/ac293a926bad3f600019caa5d827ba668d8fde98/docs/handoff/08-campaign-route.md).

I [sette archivi di Game](artefatti-ci.tsv) corrispondono per dimensione e SHA-256 alle registrazioni di GitHub Actions. Il controllo CRC degli ZIP è superato. Ciascuno contiene soltanto compiler.txt, source-sha.txt e tests.log. Nessuno dei 21 elementi è un bundle Git o un puntatore LFS. I quattro ZIP storici di Pages sono non verificati. Il download tramite GitHub ha restituito HTTP 404.

## Basic e Ultra

Su Windows la ricostruzione statica isolata dal [commit 4c5066c di Web](https://github.com/eidolon-game/eidolon-web/tree/4c5066cfcd36234965de79088d3e39c06a396a82) ha superato i controlli di build.py e SHA256SUMS. Il [confronto dei 16 file pubblicati](verifica-web.tsv) ha dato PASS per tutti i 3.859.458 byte, comprese le risorse di Ultra. Rimangono attivi [ingresso](https://eidolon-game.github.io/eidolon-web/), [Basic](https://eidolon-game.github.io/eidolon-web/basic) e [Ultra](https://eidolon-game.github.io/eidolon-web/ultra).

Il commit di pubblicazione b1023cb e 4c5066c differiscono solo in docs/handoff/web.md. Il registro GitHub documenta il successo della [prova di gioco prima della pubblicazione](https://github.com/eidolon-game/eidolon-web/actions/runs/50133937659/job/155019129727), della [pubblicazione](https://github.com/eidolon-game/eidolon-web/actions/runs/50133937659/job/155019173865) e del [controllo online di gioco, touch e modalità di riserva](https://github.com/eidolon-game/eidolon-web/actions/runs/50133937659/job/155019127761). L’esecuzione locale ha confrontato i contenuti. La prova interattiva è quella documentata dal workflow. Nessuna modifica al deploy o ai repository di origine.

## Aggiornamenti successivi

La colonna `fino_UTC` di [bundle.tsv](bundle.tsv) identifica l'ultima fotografia coperta per ogni deposito. Il controllo esclude dal confronto solo le osservazioni successive alla chiusura di quell'archivio. I 223 riferimenti originali e i relativi SHA rimangono obbligatori. Le due revisioni di coordinamento grafico del 19 dicembre sono successive al backup. Per recuperarle usare i riferimenti in [ref.tsv](ref.tsv) con una copia autorizzata del ramo di comunicazione.
