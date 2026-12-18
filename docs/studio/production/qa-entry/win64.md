# 00 → 19 → 20 · sequenza Win64 per il candidato Ingresso

**Stato aperto.** Nel workspace Linux mancano un host Win64 di prova collegato e UE 5.6. Non sono stati lanciati Editor, UAT o gioco. È necessario un host autorizzato con toolchain UE 5.6 Win64, GPU, Git con LFS, PowerShell 7 e Python 3.10+. Questa prova non richiede un cambio di versione. Non usare il checkout remoto da solo, una copia col ramo QA applicato, il candidato precedente o l'archivio dei sorgenti come eseguibile.

## 1. Preparare e impacchettare

Usare una macchina di prova dedicata, senza dati personali e senza istanze di Eidolon già in esecuzione. Preparare i tre cloni puliti come indicato nel [LEGGIMI](README.md). Mantenere la verifica QA fuori dai checkout. Specificare i percorsi locali nelle prime tre righe. UE_ROOT deve puntare alla copia autorizzata di UE 5.6. Eseguire i blocchi nella stessa sessione PowerShell 7. Conservare gli hash e i log solo in locale.

```powershell
$qa = 'D:\QA\qa-entry'
$root = 'D:\QA\ingresso'
$archives = 'D:\QA\sorgenti'
$ErrorActionPreference = 'Stop'
$pin = Get-Content -Raw (Join-Path $qa 'provenance.json') | ConvertFrom-Json
$sha = $pin.repositories.'eidolon-game'.commit
$verify = Join-Path $qa 'verify.py'
python -B $verify $root sources --archives $archives
if ($LASTEXITCODE) { throw 'Provenienza non confermata' }
$test = Join-Path $env:TEMP ('EidolonQA-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $test | Out-Null
$build = Join-Path $test 'source'
git clone --no-hardlinks --no-checkout (Join-Path $root 'eidolon-game') $build
if ($LASTEXITCODE) { throw 'Clone fallito' }
git -C $build switch --detach $sha
if ($LASTEXITCODE) { throw 'Revisione assente' }
pwsh -NoProfile -File (Join-Path $build 'scripts/build/Invoke-StudioWin64.ps1') -EngineRoot $env:UE_ROOT -Campaign
if ($LASTEXITCODE) { throw 'Studio Campaign fallito' }
$delivery = Join-Path $build 'Saved/StudioWin64/delivery'
python -B $verify $root package $delivery
if ($LASTEXITCODE) { throw 'Pacchetto non coerente' }
$zip = Join-Path $delivery "Eidolon-Campaign-Prototype-Win64-$sha.zip"
$play = Join-Path $test 'play'
Expand-Archive -LiteralPath $zip -DestinationPath $play
```

Non omettere -Campaign. Il wrapper altrimenti prepara Arena. La compilazione usa i comandi Editor per automazione e generazione. Controllare Build.version, esito di Eidolon.Campaign.Rules, le 22 mappe ordinate e i log di cook in Saved/StudioWin64. Verificare manifesto, eseguibile Win64, PAK e SHA del pacchetto. Fermarsi al primo errore. Il benchmark `-Campaign -CrawlerRig` è una build separata da una copia nuova e richiede le sue prove di binding. Non mescolare prove o log fra le due.

## 2. Avviare senza Editor

Chiudere l'Editor. Aprire nella cartella estratta `Launch-Campaign-Prototype.bat` invariato. Verificare che avvii il processo della copia estratta, ValdrisPrologue e il personaggio controllabile. Confermare movimento reale e HUD, quindi uscire normalmente e attendere la fine dei processi del gioco. Se appare Arena interrompere. In caso di video limitare la cattura alla sola finestra priva di dati personali. Nessuna cattura dell'intero monitor o input di sistema automatizzato.

## 3. Primo processo diagnostico

Ora usare il comando del launcher con le sole opzioni diagnostiche in più. Ogni coppia ha un GUID nuovo. Non riutilizzare lo slot ordinario e non cancellare salvataggi. Verificare nel log che lo slot sintetico sia libero. Completare il saluto, camminare al suolo con input continuo per almeno un metro, registrarsi alla Gilda e fermarsi prima di entrare nell'Abisso. Confermare capitolo 2, obiettivo di scendere e marker all'ingresso. Uscire normalmente. Il comando attende la chiusura.

```powershell
$profileId = [guid]::NewGuid().ToString('N')
$exe = Join-Path $play 'Eidolon.exe'
$probe = @('/Game/Eidolon/Maps/ValdrisPrologue','-EidolonAuthoredCampaign','-EidolonSmokeLog',"-EidolonSmokeProfile=$profileId")
$first = Join-Path $test 'first.log'
$second = Join-Path $test 'second.log'
Start-Process -FilePath $exe -WorkingDirectory $play -ArgumentList ($probe + "-abslog=`"$first`"") -Wait
if (!(Test-Path $first)) { throw 'Log del primo avvio assente' }
```

Il salvataggio deve produrre le scritture 2/0/0 e 2/1/0 per capitolo, cursore e revisione della realtà. Attendere stop e verificare che il processo sia terminato. Una scrittura da sola non chiude la prova.

## 4. Secondo processo e confronto

Mantenere il medesimo GUID. Avviare nuovamente l'eseguibile, osservare senza muoversi o interagire, poi uscire normalmente. Verificare a vista la stessa destinazione e lo stesso obiettivo. Non usare la funzione di ricarica dentro il primo processo.

```powershell
Start-Process -FilePath $exe -WorkingDirectory $play -ArgumentList ($probe + "-abslog=`"$second`"") -Wait
if (!(Test-Path $second)) { throw 'Log del secondo avvio assente' }
$receipt = python -B $verify $root link $delivery $first $second
if ($LASTEXITCODE) { throw 'Ripresa da verificare, conservare i log locali' }
$receipt | Set-Content -Encoding utf8 (Join-Path $test 'receipt.json')
```

Occorrono profilo identico, processi e run distinti, tempi non sovrapposti, slot occupato, lettura 2/1/0 e mappa Valdris con obiettivo abyss_floor_1. In caso di PID riutilizzato ripetere l'intera coppia con nuovo GUID. Le sonde non attestano il controllo fisico o l'origine del log. Annotare esito umano, SHA, hash, versione UE, dispositivo, lingua e anomalie. Se manca il secondo processo, la ripresa rimane non verificata.

## 5. Prova separata del confine 3 → 4

Su un altro profilo sintetico, raggiungere Noah dopo il dormitorio, confermare capitolo 3, parlare con Riven al piano 1 e tornare alla Gilda. Dopo l'avvertimento controllare che si passi al capitolo 4 una sola volta e che l'ingresso indichi il piano 2. Uscire e ripartire con lo stesso profilo. Confermare a vista capitolo, obiettivo, destinazione e accesso al piano 2 senza premio ripetuto. Il parser della coppia al punto 4 è dedicato alla Gilda nel capitolo 2. Questa seconda verifica richiede un resoconto distinto. Completare poi il playtest umano con tastiera, controller, IT/EN, sconfitta e ripresa. Nessuna pubblicazione delle evidenze.
