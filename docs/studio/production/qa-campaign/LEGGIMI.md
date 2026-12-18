# Eidolon · kit sorgenti Campaign UE 5.6

Per la build e la prova seguire [WIN64.md](WIN64.md). Usare il digest ricevuto separatamente prima dell'estrazione. Nessun altro ZIP necessario. Nessuna connessione durante il ripristino. Il kit non contiene il motore né l'eseguibile.

Per il solo ripristino offline, da questa directory estratta e con Python 3.10+ e Git 2.31+, scegliere una destinazione inesistente sotto una directory esistente.

```powershell
python -I -B .\Ripristina.py ..\Candidato
if ($LASTEXITCODE) { throw 'Ripristino fallito' }
python -B .\qa-entry\regress.py ..\Candidato
if ($LASTEXITCODE) { throw 'Regressione delle fixture fallita' }
```

Ripristina verifica SHA256SUMS, i tre bundle in Git vuoti, gli oggetti, i tree, i file QA e la provenienza. Crea checkout detached senza remoti. La seconda istruzione usa esclusivamente dati sintetici e richiede il ripristino completato. Per la vera build scegliere una directory di lavoro nuova. Non usare i comandi dei vecchi kit presenti nello storico Docs.

|Repo|Commit|
|---|---|
|Game|c04ceac48098cd278692f2b53e49cfa4fbefa006|
|Tools|72bf774006288e5ac8bad9e303a76351c17d7fb5|
|Docs sorgenti|24961c68e72d212ea56bb0470be5573670a8de39|

Il manifesto distingue la revisione Docs dei sorgenti dal successivo commit QA con i riferimenti verificabili. Le versioni di assemblaggio sono in manifest.json. Per rigenerare da questa directory con gli stessi strumenti eseguire `python -B make_kit.py ../Candidato ../nuovo.zip`. Con altre versioni Git o Python confrontare i tree e i commit prima di considerare un digest diverso. Conservare in privato.
