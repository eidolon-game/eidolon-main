#requires -Version 7.2
<#
    Assemblaggio locale Win64 Development su D, una sola azione alla volta.
    In UE 5.9.0 UBT apre Trace.uba nel profilo prima di elaborare gli argomenti.
    Per il PC con il profilo su un'altra unità si esportano invece le azioni UBT
    in una sessione dedicata. L'esito del piano è distinto da quello di MSVC.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Checkout,
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-f]{40}$')][string]$Sha,
    [ValidateSet('Editor','Gioco')][string]$Target='Editor',
    [string]$Unreal='D:\UE_5.9\Engine',
    [switch]$Controlla
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. "$PSScriptRoot\Sessione.ps1"

function Get-EidolonCopyPair {
    param($Action,[string]$Root,[string]$Engine)
    # UBT rappresenta le sei copie di Game con un comando di shell.
    # Qui confrontiamo la riga intera e usiamo solo i due percorsi ricostruiti.
    $files = @{
        'LaGola-Default.rc2'=@('Build\Windows\Resources\Default.rc2','Intermediate\Build\Win64\x64\LaGola\Development\LaGola-Default.rc2')
        'D3D12Core.dll'=@('Source\ThirdParty\Windows\AgilitySDK\1.619.3\Binaries\x64\D3D12Core.dll','Binaries\Win64\D3D12\x64\D3D12Core.dll')
        'd3d12SDKLayers.dll'=@('Source\ThirdParty\Windows\AgilitySDK\1.619.3\Binaries\x64\d3d12SDKLayers.dll','Binaries\Win64\D3D12\x64\d3d12SDKLayers.dll')
        'DirectML.dll'=@('Source\ThirdParty\DirectML\bin\Win64\DirectML.dll','Binaries\Win64\DML\x64\DirectML.dll')
        'tbb12.dll'=@('Source\ThirdParty\Intel\TBB\Deploy\oneTBB-2022.3.0\VS2015\x64\bin\tbb12.dll','Binaries\Win64\tbb12.dll')
        'tbbmalloc.dll'=@('Source\ThirdParty\Intel\TBB\Deploy\oneTBB-2022.3.0\VS2015\x64\bin\tbbmalloc.dll','Binaries\Win64\tbbmalloc.dll')
    }
    $name = $Action.StatusDescription
    if ($Action.Type -cne 'BuildProject' -or $Action.CommandDescription -cne 'Copy' -or
        $name -cnotin $files.Keys -or $Action.WorkingDirectory -ine "$Engine\Source" -or
        $Action.CommandPath -ine "$env:SystemRoot\System32\cmd.exe" -or
        $Action.ProducedItems.Count -ne 1 -or $Action.ResponseFileContents.Count -ne 0) {
        throw 'Copia Game inattesa'
    }
    $src=Resolve-EidolonPath "$Engine\$($files[$name][0])"
    $dst=Resolve-EidolonPath "$Root\$($files[$name][1])"
    $command='/C "copy /Y "'+$src+'" "'+$dst+'" 1>nul"'
    if ($Action.CommandArguments -cne $command -or $Action.ProducedItems[0] -cne $dst -or
        !(Test-Path -LiteralPath $src -PathType Leaf)) { throw "Copia non conforme per $name" }
    return @{origine=$src; destinazione=$dst}
}

function Copy-EidolonGameInput {
    param($Action,[string]$Root,[string]$Engine,[string]$Out,[string]$Step)
    $pair = Get-EidolonCopyPair $Action $Root $Engine
    $src=$pair.origine
    $dst=$pair.destinazione
    $hash=Get-EidolonHash $src
    $start=[DateTimeOffset]::UtcNow
    if (!(Test-Path -LiteralPath $dst)) {
        $null=[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst))
        $null=Resolve-EidolonPath $dst
        [IO.File]::Copy($src,$dst,$false)
    }
    if ((Get-EidolonHash $dst) -cne $hash -or (Get-EidolonHash $src) -cne $hash) {
        throw "Copia diversa, nessuna sovrascrittura automatica per $dst"
    }
    $receipt=[ordered]@{tipo='copia';inizio=$start.ToString('o');fine=[DateTimeOffset]::UtcNow.ToString('o');origine=$src;destinazione=$dst;sha256=$hash;codice=0}
    Write-EidolonReceipt "$Out\$Step.copia.json" $receipt
    return $receipt
}

function Assert-EidolonAction {
    param($Action,[string]$Root,[string]$Engine,[string]$Session,[switch]$Game)
    if ($Action.Type -ceq 'BuildProject') {
        if (!$Game) { throw 'Copia non prevista per il target Editor' }
        $null=Get-EidolonCopyPair $Action $Root $Engine
        return
    }
    $tool = Resolve-EidolonPath $Action.CommandPath
    $argsText = $Action.CommandArguments
    $folder = Resolve-EidolonPath $Action.WorkingDirectory
    if ($folder -ne "$Engine\Source" -or $argsText -match '[\r\n]') { throw 'Directory o riga comando inattesa' }
    $msvc = '^D:\\Program Files\\Microsoft Visual Studio\\18\\Community\\VC\\Tools\\MSVC\\[\d.]+\\bin\\Hostx64\\x64\\'
    $sdk = '^D:\\Windows Kits\\10\\bin\\[\d.]+\\x64\\'
    $build = [regex]::Escape("$Root\Intermediate\Build\")
    $response = $argsText.Trim().Replace('/','\')
    if ($Action.Type -eq 'WriteMetadata') {
        $prefix = '"'+$Engine+'\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll"'
        if ($tool -ne "$Engine\Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe" -or
            !$argsText.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase) -or
            $argsText -notmatch ('-Session="?'+[regex]::Escape($Session)+'"?(?:\s|$)') -or
            $argsText -notmatch '\s-Mode=WriteMetadata\s' -or
            $response -notmatch ('-Input="'+$build+'[^"]+TargetMetadata\.json"')) { throw 'Metadati inattesi' }
    } else {
        $valid = ($Action.Type -eq 'Compile' -and ($tool -match ($msvc+'cl\.exe$') -or $tool -match ($sdk+'rc\.exe$'))) -or
                 ($Action.Type -eq 'Link' -and $tool -match ($msvc+'(?:link|lib)\.exe$'))
        if (!$valid) { throw "Azione da verificare $($Action.Type) $tool" }
        if ($tool -match ($sdk+'rc\.exe$')) {
            # VCToolChain.CompileRCFiles esporta gli argomenti in linea e scrive lo stesso elenco nel .rsp.
            if ($Action.ProducedItems.Count -ne 1 -or $argsText -notmatch '^/nologo (?:/D_WIN64 )?/l 0x409 .+ /fo "([^"]+\.res)" "([^"]+\.rc2?)"$') {
                throw 'Comando risorse inatteso'
            }
            $res = Resolve-EidolonPath ([IO.Path]::GetFullPath($Matches[1],$folder))
            $rc = Resolve-EidolonPath ([IO.Path]::GetFullPath($Matches[2],$folder))
            $expectedRC = if ($Game) { "$Root\Intermediate\Build\Win64\x64\LaGola\Development\LaGola-Default.rc2" }
                          else { "$Engine\Build\Windows\Resources\Default.rc2" }
            if ($res -ne (Resolve-EidolonPath $Action.ProducedItems[0]) -or
                !$res.StartsWith("$Root\Intermediate\Build\",[StringComparison]::OrdinalIgnoreCase) -or
                $rc -ne $expectedRC) { throw 'Percorso risorse inatteso' }
            $rsp = Resolve-EidolonPath ($res+'.rsp')
            if (([IO.File]::ReadAllLines($rsp) -join ' ') -cne $argsText) { throw 'Comando risorse non corrispondente' }
        } else {
            if ($response -notmatch ('^(?:\\LIB\s+)?@"?('+$build+'[^"]+\.rsp)"?$')) {
                throw "Argomenti da verificare per $($Action.StatusDescription)"
            }
            $rsp = Resolve-EidolonPath $Matches[1]
            if (!$rsp.StartsWith("$Root\Intermediate\Build\",[StringComparison]::OrdinalIgnoreCase) -or
                !(Test-Path -LiteralPath $rsp -PathType Leaf)) { throw 'File di risposta non valido' }
        }
    }
    if (!$Action.ProducedItems.Count) { throw 'Azione priva di destinazioni' }
    foreach ($item in $Action.ProducedItems) {
        $dest = Resolve-EidolonPath $item
        if (!$dest.StartsWith("$Root\Intermediate\",[StringComparison]::OrdinalIgnoreCase) -and
            !$dest.StartsWith("$Root\Binaries\",[StringComparison]::OrdinalIgnoreCase)) { throw "Output inatteso $dest" }
    }
}

function Read-EidolonPch {
    param([string]$Pch)
    $stream = [IO.FileStream]::new($Pch,'Open','Read','ReadWrite',65536,[IO.FileOptions]::SequentialScan)
    try {
        $buffer = [byte[]]::new(4MB)
        $since = 0
        while (($n = $stream.Read($buffer,0,$buffer.Length)) -gt 0) {
            $since += $n
            if ($since -ge 512MB) {
                if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1900*1024) { break }
                $since=0
            }
        }
    } finally { $stream.Dispose() }
}

function Invoke-EidolonSerialBuild {
    param([string]$Root,[string]$Engine,[string]$Name,[string]$Out,[string]$Session)
    $dotnet = "$Engine\Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe"
    $ubt = "$Engine\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll"
    $plan = "$Out\azioni.json"
    $log = "$Out\piano.log"
    $params = @($ubt,$Name,'Win64','Development',"-Project=$Root\LaGola.uproject",
        "-Session=$Session","-WriteOutdatedActions=$plan","-Log=$log",
        '-NoHotReload','-NoEngineChanges','-NoXGE','-NoSNDBS','-NoFASTBuild',
        '-NoUBA','-UBADisableRemote',"-UBARootDir=$Out\UBA",'-MaxParallelActions=1','-WaitMutex')
    $export = Invoke-EidolonProcess -Exe $dotnet -Arguments $params -Directory "$Engine\Source" -Logs $Out -Step Piano
    $lines = [IO.File]::ReadAllText($log)
    if (!(Test-Path -LiteralPath $plan -PathType Leaf) -or
        !$lines.Replace('/','\').Contains("Exported build actions to $plan") -or
        $lines -match '(?im)^(?:.*: )?(?:fatal |compilation )?error(?:\s+\w+)?:') {
        throw "Piano non valido. Vedere $log"
    }
    if ($export.codice -ne 0) {
        # Unico caso ammesso per leggere il piano già esportato. Non è un successo UBT.
        $known = 'Unhandled exception: Exception: UBA executor is not expected to be invoked from a recursive UBT call.'
        if ($lines.IndexOf($known) -lt $lines.IndexOf('Exported build actions to') -or
            [regex]::Matches($lines,'Unhandled exception:').Count -ne 1 -or
            $lines -notmatch 'Result: Failed \(OtherCompilationError\)') { throw "Esportazione fallita. Vedere $log" }
        Write-Warning "UBT ha segnalato un errore UBA in chiusura dopo l'esportazione. Il piano verrà verificato prima di usare MSVC."
    }
    $doc = Get-Content -LiteralPath $plan -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
    $envBuild=@{}
    foreach ($key in $doc.Environment.Keys) {
        if ($key -notin 'Path','VC_COMPILER_DIR','VC_TOOLCHAIN_DIR','VC_COMPILER_PATH','PGO_PATH_TRANSLATION','INCLUDE','LIB') {
            throw "Variabile di compilazione da verificare $key"
        }
        $envBuild[$key] = $doc.Environment[$key]
    }
    $planSha = Get-EidolonHash $plan
    $pending = [ordered]@{}
    foreach ($action in $doc.Actions) {
        Assert-EidolonAction $action $Root $Engine $Session -Game:($Name -ceq 'LaGola')
        if ([string]$action.Id -notmatch '^[0-9]+$') { throw 'Numero di azione inatteso' }
        $pending.Add([string]$action.Id,$action)
    }
    $done = @{}
    $read = @{}
    Assert-EidolonCheckout $Root $Sha
    if ($planSha -cne (Get-EidolonHash $plan)) { throw 'Piano cambiato' }
    while ($pending.Count) {
        $selected=$null
        foreach ($a in $pending.Values) {
            $ready=$true
            foreach ($id in $a.PrerequisiteActions) {
                if (!$done.ContainsKey([string]$id)) { $ready=$false; break }
            }
            if ($ready) { $selected=$a; break }
        }
        if (!$selected) { throw 'Ordine delle azioni non risolvibile' }
        $key=[string]$selected.Id
        $step="Passo$key"
        $argsText=$selected.CommandArguments
        if ($selected.Type -eq 'WriteMetadata') { $argsText += ' -Log="'+$Out+'\metadati'+$key+'.log"' }
        if ($done.Count % 10 -eq 0) { Assert-EidolonHost 2000 4608 5 }
        if ($selected.Type -eq 'Compile' -and $selected.CommandPath -match 'cl\.exe$') {
            foreach ($line in $selected.ResponseFileContents) {
                if ($line -match '^/Fp"([^"]+\.pch)"' -and !$read.ContainsKey($Matches[1])) {
                    $pch = $Matches[1]
                    if (Test-Path -LiteralPath $pch -PathType Leaf) {
                        Read-EidolonPch (Resolve-EidolonPath $pch)
                        $read[$pch]=$true
                    }
                }
            }
        }
        if ($selected.Type -ceq 'Compile' -and $selected.CommandPath -match 'rc\.exe$' -and $Name -eq 'LaGola') {
            $rcFile=Resolve-EidolonPath "$Root\Intermediate\Build\Win64\x64\LaGola\Development\LaGola-Default.rc2"
            if ((Get-EidolonHash $rcFile) -cne (Get-EidolonHash "$Engine\Build\Windows\Resources\Default.rc2")) { throw 'Risorsa Game non conforme' }
        }
        Write-Host "[$($done.Count+1)/$($doc.Actions.Count)] $($selected.StatusDescription)"
        if ($selected.Type -ceq 'BuildProject') {
            $r=Copy-EidolonGameInput $selected $Root $Engine $Out $step
        } else {
            $r = Invoke-EidolonProcess -Exe $selected.CommandPath -NativeArguments $argsText -Variables $envBuild -Directory $selected.WorkingDirectory -Logs $Out -Step $step
        }
        if ($r.codice -ne 0) { throw "$step fallito. Controllare $Out" }
        foreach ($file in $selected.ProducedItems) {
            if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Prodotto mancante $file" }
        }
        $done[$key]=$true
        $pending.Remove($key)
    }
    return @{piano_ubt_codice=$export.codice; piano_sha256=$planSha; azioni_msvc_e_metadati=$done.Count}
}

$root = Resolve-EidolonPath $Checkout
$engine = Get-EidolonEngine $Unreal
Assert-EidolonCheckout $root $Sha
$editor = $Target -eq 'Editor'
$name = if ($editor) { 'LaGolaEditor' } else { 'LaGola' }
$products = if ($editor) { 'UnrealEditor-Eidolon.dll','UnrealEditor-LaGola.dll','LaGolaEditor.target' }
            else { 'LaGola.exe','LaGola.target' }
if ($Controlla) {
    Write-Host "Solo controllo, $Target Win64 Development a $Sha per UE 5.9.0"
    return
}
Invoke-EidolonExclusive {
    Assert-EidolonHost 3800 6800 14
    $session = [guid]::NewGuid().ToString()
    $out = New-EidolonOutput "$root\Saved\Win64" $session
    Write-Host "Prove in $out"
    $result = Invoke-EidolonSerialBuild $root $engine $name $out $session
    Assert-EidolonCheckout $root $Sha
    $hashes=[ordered]@{}
    foreach ($product in $products) {
        $path = "$root\Binaries\Win64\$product"
        if (!(Get-Item -LiteralPath $path).Length) { throw "Prodotto vuoto $product" }
        $hashes[$product] = Get-EidolonHash $path
    }
    $targetInfo = Get-Content -Raw -LiteralPath "$root\Binaries\Win64\$name.target" | ConvertFrom-Json
    if ($targetInfo.TargetName -ne $name -or $targetInfo.Platform -ne 'Win64' -or
        $targetInfo.Configuration -ne 'Development') { throw 'Ricevuta del target incoerente' }
    $result.sha=$Sha
    $result.ue='5.9.0'
    $result.target=$name
    $result.prodotti=$hashes
    $result.compilazione='PASS'
    Write-EidolonReceipt "$out\Compilazione.json" $result
    Write-Host "MSVC e metadati verificati per $name. Ricevuta $out\Compilazione.json"
}
