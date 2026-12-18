# Eidolon · ripristino per Win64

**Sorgenti privati di Prima Discesa, variante Ingresso.** Questo ZIP permette di ricostruire tre repository locali, inclusa la cronologia necessaria, senza GitHub, Library, altri ZIP o basi Git esterne. Nessun eseguibile del gioco, motore, SDK o installatore. Non pubblicare il contenuto.

## Ripristino

1. Confrontare il digest dello ZIP ancora chiuso con lo SHA-256 indicato nel passaggio di consegne. In PowerShell usare `Get-FileHash .\Eidolon-Win64-Kit.zip -Algorithm SHA256`. Estrarre l'archivio in una cartella dal percorso breve, per esempio `C:\Eidolon`.
2. Servono Git 2.31+ e Python 3.10+ disponibili nel PATH. Per il solo ripristino sono sufficienti circa 2 GB liberi oltre ai file estratti. Scegliere una destinazione **inesistente** sotto una cartella già presente. Dal percorso contenente la cartella Eidolon-Win64 eseguire

```powershell
python -B .\Eidolon-Win64\Ripristina.py .\Candidato
```

3. Attendere le tre righe OK e la conferma finale. Il comando controlla gli hash, verifica ciascun bundle in un repository vuoto, esegue Git fsck, crea checkout detached senza remoti, confronta i tree e il fascicolo QA e chiama il controllo sorgenti di c588057. Un errore restituisce un codice non nullo. La destinazione appare soltanto alla fine. Se il nome esiste, scegliere un altro nome. Non occorre installare o configurare nulla tramite il kit.

| Checkout | Revisione |
|---|---|
| Candidato/eidolon-game | `d2def393a8f7d454c7a48b74ae0f8ed603577fb2` |
| Candidato/eidolon-tools | `17c09447a56646c309cd2638013fc2a72e224a1f` |
| Candidato/eidolon-docs | `89afc19ce14ee7b82293925e8e65c6200d4b0d85` |

[Manifesto](manifest.json) · [SHA-256 interni](SHA256SUMS) · [Procedura aggiornata per Windows](WIN64.md). Il fascicolo `qa-entry` è identico a `production/qa-entry` nel commit Docs `c588057276dbe3b272d7fb7481229e4fce56032b`, disponibile anche sul ramo QA nel bundle Docs. Lasciare Docs sulla revisione del candidato. Le istruzioni storiche nel fascicolo sui due vecchi ZIP riguardano la distribuzione incrementale. Qui usare Ripristina.py e WIN64.md, senza il parametro --archives del vecchio formato.

## Build e prova di gioco

Su host di prova autorizzato servono UE 5.6 con toolchain C++ Win64 e SDK Windows, Git con LFS, Python e PowerShell 7. Per la prova occorrono GPU, tastiera e controller. I bundle non contengono puntatori LFS da scaricare. La disponibilità dei sorgenti non garantisce il funzionamento degli strumenti Windows.

Seguire [WIN64.md](WIN64.md) nell'ordine. La compilazione usa un clone nuovo di Game e richiede **-Campaign**. Senza questo parametro il wrapper sceglie Arena. L'avvio del pacchetto avviene senza Editor, con Launch-Campaign-Prototype.bat. Verificare la registrazione alla Gilda, uscire e ripartire con lo stesso profilo sintetico. L'osservazione manuale del passaggio 3→4 è separata. Non usare acquisizioni del desktop e non trasferire salvataggi o log personali. La variante con rig facoltativo è una prova distinta.

La preview comprende Valdris e i primi 21 piani. Il lotto Campagna 08 E e i sei innesti restano esterni. R1–R4, Pages e la proposta UE 5.8 non fanno parte della build. Gli SHA di proposte esterne nel manifesto sono riferimenti informativi.

## Riproduzione del kit

Facoltativa, senza modifiche ai checkout. Da questa cartella si può eseguire `python -B make_kit.py ..\Candidato ..\Copia.zip` usando una destinazione nuova. La ricetta legge soltanto i ref locali indicati e il fascicolo fissato. Verificare gli SHA dei commit e i tree nel manifesto. Versioni differenti di Git o Python possono produrre pack o archivi con byte differenti.
