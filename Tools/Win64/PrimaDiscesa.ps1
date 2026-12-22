#requires -Version 7.2
<#
    Eseguire ogni fase separatamente sulla revisione esplicita, senza Editor aperto.
    Risorse ripristina le sole dipendenze autorizzate da indici fissati.
    Dopo Compila.ps1 -Target Editor, passare la ricevuta con -BuildEditor.
    Mappe crea i pacchetti, Sala e RisorseUE li leggono in due processi nuovi.
    Prova -Percorso Noah usa gli input da Valdris fino alla rivelazione.
    Ripetere Prova con -Riprendi <directory QA> per la sola rilettura.
    Le cartelle dei lettori B1, B2 e B3 possono essere checkout separati.
    Movimento apre solo AbyssFloor001 da profilo vuoto per il confronto
    di 15 s prima dell'incontro. Non accredita il minuto o la campagna.
    Minuto richiede la variante S1, un profilo vuoto e il lettore B2.
    Dopo i 15 s osserva la sala, affronta un solo Strisciante e ripassa
    il varco senza accrediti o scritture. Verificare a parte tutte le immagini.
    Rientro prova una sconfitta in combattimento e il ritorno al checkpoint
    con il comando di gioco. Usare un profilo nuovo, senza -Riprendi.
    -Rilievi è facoltativo per Movimento e Minuto. Gesti.out.log contiene le
    misure prima degli input. Rimane necessaria la verifica visiva delle pose.
    -MixLocale abilita solo per Minuto una seconda prova con uscita silenziata
    e renderer offline. Suono.out.log confronta il mix con l'ambiente di 12 s.
    Lasciare la traccia locale e verificare a parte gli effetti e il sincronismo.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Checkout,
    [Parameter(Mandatory)][string]$Sha,
    [Parameter(Mandatory)][string]$Deposito,
    [Parameter(Mandatory)][ValidateSet('Risorse','Mappe','Sala','RisorseUE','Prova')][string]$Azione,
    [string]$BuildEditor,[string]$Unreal='D:\UE_5.9\Engine',
    [string]$B1=$Checkout,[string]$B2=$Checkout,[string]$B3=$Checkout,
    [string]$Python,[ValidateSet('Gilda','Noah','Rientro','Movimento','Minuto')][string]$Percorso='Noah',
    [string]$Riprendi,[switch]$Serie,[switch]$Gamepad,[switch]$Rilievi,[switch]$MixLocale,[switch]$Controlla
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. "$PSScriptRoot\Sessione.ps1"
$root = Resolve-EidolonPath $Checkout
$engine = Get-EidolonEngine $Unreal
$depot = Resolve-EidolonPath $Deposito
$base = "$root\Saved\Win64"
Assert-EidolonCheckout $root $Sha
if (!$Python) { $Python = "$engine\Binaries\ThirdParty\Python3\3.13\Win64\python.exe" }
if ($Azione -ne 'Prova' -and ($Serie -or $Riprendi -or $Gamepad -or $Rilievi -or $MixLocale)) { throw 'Opzioni riservate alla partita' }
if ($MixLocale -and $Percorso -cne 'Minuto') { throw 'Il mix locale richiede Minuto' }
if ($Rilievi -and $Percorso -notin 'Minuto','Movimento') { throw 'I rilievi richiedono Minuto o Movimento' }
if ($Azione -eq 'Risorse') {
    Invoke-EidolonExclusive {
        $items = Confirm-EidolonInputs $root $depot -Restore:(!$Controlla)
        Assert-EidolonCheckout $root $Sha
        Write-Host "Pacchetti locali verificati $($items.Count), SHA $Sha"
    }
    return
}
$null = Confirm-EidolonInputs $root $depot
$null = Confirm-EidolonBuild $root $Sha $BuildEditor -Editor
$index = "$root\Saved\EidolonAuthoredMaps.json"
if ($Azione -ne 'Mappe') {
    & "$root\Tools\prima_discesa.ps1" -Verifica
    $maps = Get-Content -Raw -LiteralPath $index | ConvertFrom-Json
    if (!$maps.crawler_rig -or $maps.map_files.Count -ne 224 -or
        $maps.startup_map -cne '/Game/Eidolon/Maps/ValdrisPrologue') { throw 'Preparazione non confermata' }
}
if ($Azione -eq 'Mappe' -and $engine -ne 'D:\UE_5.9\Engine') {
    throw 'La procedura di generazione del progetto richiede il motore nel percorso fissato'
}
if ($Azione -eq 'Sala') { $tool = Get-EidolonQaTool $B1 'sala' }
if ($Azione -in 'Mappe','RisorseUE','Prova') { $tool = Get-EidolonQaTool $B2 'risorse' }
if ($Azione -eq 'Prova') { $null = Get-EidolonQaTool $B3 'ripresa' }
if ($Azione -in 'Mappe','Prova' -and !(Test-Path -LiteralPath (Resolve-EidolonPath $Python) -PathType Leaf)) {
    throw 'Indicare un interprete Python locale sul disco D'
}
if ($Controlla) {
    Write-Host "Controllo dei prerequisiti $Azione, nessun avvio"
    return
}

Invoke-EidolonExclusive {
    if ($Azione -eq 'Prova') {
        Invoke-EidolonPlay -Root $root -Sha $Sha -Out $base -Route $Percorso -Engine $engine -Risorse $B2 -Ripresa $B3 -Python $Python -Continue $Riprendi -Serie:$Serie -Gamepad:$Gamepad -Rilievi:$Rilievi -MixLocale:$MixLocale
    } else {
        Assert-EidolonHost 3800 6300 8
        $run = New-EidolonOutput $base ($Azione+'_'+[guid]::NewGuid().ToString('N').Substring(0,12))
        $cacheArgs = @(Get-EidolonCacheArgs $base)
        $vars = @{'UE-CmdLineArgs'=''; EIDOLON_QA_SALA='0'}
        Write-Host "Verifica su Windows $run"
        if ($Azione -eq 'Mappe') {
            # La procedura già in uso scrive prima un indice temporaneo. Non tocca le mappe esistenti.
            $vars.TEMP = $vars.TMP = [IO.Directory]::CreateDirectory("$run\Temp").FullName
            $vars.PYTHONDONTWRITEBYTECODE = '1'
            $vars.PYTHONNOUSERSITE = '1'
            $vars['UE-SharedDataCachePath']='None'
            $vars['UE-CmdLineArgs']=$cacheArgs -join ' '
            $vars['UE-CloudDataCacheHost']='None'
            $logDir = [IO.Directory]::CreateDirectory((Resolve-EidolonPath "$root\Saved\Logs")).FullName
            $oldLogs = @(Get-ChildItem -LiteralPath $logDir -Filter 'campagna_*.log' -File | ForEach-Object FullName)
            $previous = @{}
            try {
                foreach ($k in $vars.Keys) {
                    $previous[$k] = [Environment]::GetEnvironmentVariable($k,'Process')
                    [Environment]::SetEnvironmentVariable($k,$vars[$k],'Process')
                }
                & "$root\Tools\prima_discesa.ps1" -Prepara -Ridotta -ConAnimazioneCrawler
            } finally {
                foreach ($k in $previous.Keys) { [Environment]::SetEnvironmentVariable($k,$previous[$k],'Process') }
            }
            $newLogs = @(Get-ChildItem -LiteralPath $logDir -Filter 'campagna_*.log' -File |
                Where-Object { $_.FullName -notin $oldLogs })
            if ($newLogs.Count -ne 1) { throw 'Occorre il solo registro della generazione corrente' }
            Assert-EidolonCacheLog ([IO.File]::ReadAllText($newLogs[0].FullName)) $base
            $proof = Invoke-EidolonReader $tool $Python @('--progetto',$root) $run 'Pacchetti'
        } else {
            $log = "$run\Comando.log"
            $plugins = 'PythonScriptPlugin,EditorScriptingUtilities,Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,InterchangeEditor,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin,ControlRig,IKRig,RigLogic,FullBodyIK'
            $options = @("$root\LaGola.uproject",'-run=pythonscript',"-script=$tool",'-nullrhi',
                '-NoPythonPipInstall','-NoLiveCoding','-nop4','-unattended','-nosound','-nosplash','-nopause',
                '-AssetGatherAll=false','-NoEnginePlugins',"-EnablePlugins=$plugins",
                '-CoreLimit=3','-AsyncTextureCompilationMaxConcurrency=1','-AsyncStaticMeshCompilationMaxConcurrency=1',
                '-AsyncSkinnedAssetCompilationMaxConcurrency=1',"-abslog=$log") + $cacheArgs
            if ($Azione -eq 'Sala') { $vars.EIDOLON_QA_SALA = '1' }
            $before = Get-EidolonHash "$root\Content\Eidolon\Maps\AbyssFloor001.umap"
            $proc = Invoke-EidolonProcess -Exe "$engine\Binaries\Win64\UnrealEditor-Cmd.exe" -Directory $root -Logs $run -Step Lettura -Arguments $options -Variables $vars -Seconds 1200
            $data = [IO.File]::ReadAllText($log)
            if ($proc.codice -ne 0 -or $data -notmatch 'Success - 0 error\(s\)' -or
                $data -match ': (Error|Fatal):|Fatal error:|Traceback \(most recent call last\)' -or
                (Get-EidolonHash "$root\Content\Eidolon\Maps\AbyssFloor001.umap") -cne $before) {
                throw "Lettura della sala fallita $log"
            }
            Assert-EidolonCacheLog $data $base
            if ($Azione -eq 'Sala') {
                $read = [regex]::Matches($data,'EIDOLON_SALA (\{[^\r\n]+\})')
                if ($read.Count -ne 1) { throw 'Rapporto della sala assente o doppio' }
                $room = $read[0].Groups[1].Value | ConvertFrom-Json
                if ($room.metodo -cne 'mappa' -or $room.mappa_sha256 -cne $before) { throw 'Sala diversa dal pacchetto' }
                Write-Host $read[0].Value
            } elseif ($data -cnotmatch 'EIDOLON_RISORSE RIFERIMENTI_OK riproduzione=NON_ESEGUITA resa=NON_VERIFICATA') {
                throw 'Riferimenti di gioco non confermati'
            }
            $proof = Get-EidolonHash $log
        }
        Assert-EidolonCheckout $root $Sha
        $null = Confirm-EidolonInputs $root $depot
        Write-EidolonReceipt "$run\$Azione.json" ([ordered]@{
            fase=$Azione; sha=$Sha; ue='5.9.0'; indice=(Get-EidolonHash $index)
            lettore=(Get-EidolonHash $tool); prova=$proof; esito='PASS'; partita='NON ESEGUITO'
        })
    }
    Assert-EidolonCheckout $root $Sha
}
