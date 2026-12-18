# Prima Discesa · Campaign Win64 Development · UE 5.6

**Solo sorgenti.** Nessun motore, pacchetto giocabile o playtest incluso. Richiede un computer di test esistente, gratuito e autorizzato. Non installare o attivare servizi. Per build servono Windows x64, UE 5.6.x, VS 2022 con C++ x64 e Windows SDK, .NET 8, Git 2.31+ con LFS, Python x64 3.10+ e PowerShell 7. Per giocare servono anche GPU, driver D3D, audio, tastiera o controller e desktop interattivo. Usare un profilo Windows di prova pulito senza dati o salvataggi personali. Tenere privati kit, ZIP, log e slot.

## 1. Build senza interazione

In PowerShell 7 dalla cartella che contiene lo ZIP. Usare lo SHA-256 della consegna privata esterna allo ZIP. Impostare UE_ROOT sulla copia esistente. Scegliere directory brevi, nuove, sotto una cartella esistente. Riserva iniziale 100 GiB, senza una misura reale del picco di cook. Il comando check è facoltativo e build ripete i controlli. La configurazione non registra runner e rifiuta i job GitHub Actions.

```powershell
$ErrorActionPreference = 'Stop'
$zip = (Resolve-Path .\Eidolon-Win64-Campaign-UE56.zip).Path
$sha = (Read-Host 'SHA-256 indicato nel passaggio di consegne').Trim()
if ($sha -notmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $zip).Hash -ne $sha) { throw 'ZIP diverso' }
$env:UE_ROOT = 'C:\Program Files\Epic Games\UE_5.6'
$work = 'C:\Eidolon\run01'
$guide = 'C:\Eidolon\guida01'
if ((Test-Path -LiteralPath $guide) -or (Test-Path -LiteralPath $work)) { throw 'Scegliere cartelle nuove' }
Expand-Archive -LiteralPath $zip -DestinationPath $guide
$bootstrap = Join-Path $guide 'Eidolon-Win64/win64.py'
python -I -B $bootstrap check --kit $zip --work $work --sha256 $sha
if ($LASTEXITCODE) { throw 'Preflight fallito' }
python -I -B $bootstrap build --kit $zip --work $work --sha256 $sha
if ($LASTEXITCODE) { throw 'Build o verifica pacchetto fallita' }
```

Il comando imposta la revisione Game dal kit, verifica i tre repository, clona Game in source ed esegue `scripts/build/Invoke-StudioWin64.ps1 -EngineRoot $env:UE_ROOT -Campaign`. Senza -Campaign si rischia Arena. Non usare il solo ramo remoto. L'Editor a riga di comando interviene soltanto nella produzione e nell'automazione. Controllare Build.version, esito di Eidolon.Campaign.Rules, 22 mappe ordinate, manifest, launcher e digest del pacchetto in `source/Saved/StudioWin64/delivery`. Conservare anche i log di Studio e UAT. La variante CrawlerRig richiede una prova separata.

## 2. Lancio reale e ripresa

Chiudere l'Editor. Nella stessa sessione PowerShell avviare la prova guidata sulla macchina autorizzata. Se la build è avvenuta senza desktop, aprire la sessione grafica di test e reimpostare la variabile work. Il controllo grafico di base non misura gli FPS. Non automatizzare input di sistema e non riprendere il monitor intero.

```powershell
$work = 'C:\Eidolon\run01'
pwsh -NoProfile -File (Join-Path $work 'Eidolon-Win64/Prova.ps1') -Work $work
if ($LASTEXITCODE) { throw 'Verifica incompleta, conservare le prove locali' }
```

1. **Avvio ordinario.** Lo script verifica il pacchetto e lo estrae in una cartella nuova. Apre Launch-Campaign-Prototype.bat invariato. Controllare Valdris, HUD, movimento e camera. Uscire normalmente senza avanzare. Se compare Arena fermarsi.
2. **Primo avvio diagnostico.** Lo script avvia lo stesso Eidolon.exe con profilo sintetico nuovo. Muoversi continuativamente a terra per almeno un metro. WASD e mouse, E per interagire più volte fino a chiusura del dialogo, pulsanti mouse per gli attacchi, Q schivata e F difesa. Salutare la famiglia, registrarsi alla Gilda, entrare nell'Abisso al piano 1, battere entrambi i Crawler, osservare e confermare l'anomalia, tornare in superficie, dormire e rientrare a casa. Confermare Noah e capitolo 3. Uscire normalmente prima di parlare con Riven. Nessun riavvio interno o altra azione dopo il traguardo.
3. **Secondo avvio diagnostico.** Stesso profilo e nuovo processo. Osservare prima di muoversi o interagire. Valdris, capitolo 3, indizio familiare e obiettivo di incontrare Riven. Chiudere normalmente. In caso di errore o morte ripetere la coppia con un nuovo GUID. Conservare separatamente il problema osservato.

## 3. Evidenza richiesta

Dentro la cartella locale qa-<GUID> lo script conserva first.log e second.log, copie private dello stesso slot sintetico in first e second, receipt.json e, dopo conferma visiva, osservazioni.txt. Se il salvataggio non è individuato sotto le directory di prova, fermarsi e verificare la destinazione effettiva di UserDir. Evitare di cercare o copiare altri profili. Il nuovo controllo richiede i seguenti riscontri.

- Due processi e run distinti, slot libero poi occupato, GUID uguale, stop prima del secondo start. Movimento reale registrato in Valdris, collegamento di AbyssFloor001 e ritorno in Valdris.
- Scritture ordinate di capitolo/cursore/revisione 2/0/0 fino a 2/6/0 e infine 3/7/1. Ricevuta noah_reveal, secondo caricamento 3/7/1 e obiettivo meet_riven, SHA-256 identico per due copie distinte dello stesso slot.
- La ricevuta automatica lascia il playtest in attesa di revisione. Registrare nel Markdown di integrazione SHA, versione UE, GPU, lingua IT/EN, dispositivo, risultati umani e problemi con posizione privata dei log. Per eventuali filmati usare solo la finestra del gioco priva di dati personali. Non pubblicare.

La verifica breve della Gilda rimane disponibile separatamente. La prova 3 → 4, il Riven successivo, gli innesti di 08 e le revisioni visive richiedono un'altra valutazione.
