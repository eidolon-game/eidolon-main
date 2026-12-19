# Due processi Development di UnrealEditor -game. Il profilo di prova rimane separato dalla partita.
param([ValidateRange(60,3600)][int]$Timeout = 900)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$exe = 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$python = 'D:\UE_5.9\Engine\Binaries\ThirdParty\Python3\3.13\Win64\python.exe'
$checks = Join-Path $root 'Studio\Tools\scripts'
$project = Join-Path $root 'LaGola.uproject'
$map = '/Game/Eidolon/Maps/ValdrisPrologue'
. "$PSScriptRoot\profilo_ram.ps1"

foreach ($needed in $exe, $python, $project, "$checks\check_campaign_resume.py", "$checks\report_first_descent.py",
        "$root\Binaries\Win64\UnrealEditor-LaGola.dll", "$root\Binaries\Win64\UnrealEditor-Eidolon.dll",
        "$root\Content\Eidolon\Maps\ValdrisPrologue.umap") {
    if (!(Test-Path -LiteralPath $needed -PathType Leaf)) { throw "File mancante. $needed" }
}
function Get-ValdrisSaveHash([string]$Path) {
    if (Test-Path -LiteralPath $Path -PathType Leaf) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash }
    return 'absent'
}

$guid = [Guid]::NewGuid().ToString('N').ToUpperInvariant()
$saves = Join-Path $root 'Saved\SaveGames'
$slot = Join-Path $saves "EidolonQA_$guid.sav"
$protected = @{}
foreach ($name in 'EidolonCampaign01.sav','EidolonAuthoredCampaign01.sav','LaGola_0.sav') {
    $file = Join-Path $saves $name
    $protected[$file] = Get-ValdrisSaveHash $file
}
$dir = (New-Item -ItemType Directory -Path "$root\Saved\QA_Valdris_$guid").FullName
$before = 'absent'
$oldTemp = $env:TEMP
$oldTmp = $env:TMP
try {
    $env:TMP = $env:TEMP = $dir
    foreach ($phase in 'Register','Resume') {
        if (Get-Process UnrealEditor, UnrealEditor-Cmd, LaGola, LaGola-Win64-Development -ErrorAction SilentlyContinue) {
            throw 'Unreal gia attivo'
        }
        if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3200000) { throw 'RAM insufficiente' }
        if ((Get-ValdrisSaveHash $slot) -ne $before) { throw 'Slot di prova inatteso o modificato' }
        $log = Join-Path $dir "$phase.log"
        $flags = @(('"{0}"' -f $project), $map, '-game', '-EidolonAuthoredCampaign', '-EidolonSmokeLog',
            "-EidolonSmokeProfile=$guid", "-EidolonValdris$phase", '-windowed', '-ResX=960', '-ResY=540',
            '-dx12', '-novideo', '-unattended', '-RenderOffscreen', '-nosplash', '-nosound', ('-abslog="{0}"' -f $log))
        $flags += Get-GolaArgomentiRidotti
        $flags += ('-ExecCmds="{0}"' -f (Get-GolaComandiRidotti))
        $deadline = (Get-Date).AddSeconds($Timeout)
        $proc = Start-Process -FilePath $exe -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
        Write-Host "Valdris $phase PID $($proc.Id) $log"
        try {
            $null = $proc.Handle
            $proc.PriorityClass = 'BelowNormal'
            while (!$proc.WaitForExit(3000)) {
                if ((Get-Date) -gt $deadline -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1350000) {
                    throw "Interruzione per tempo o memoria. $log"
                }
            }
            $lines = Get-Content -LiteralPath $log
            if ($proc.ExitCode -ne 0 -or !($lines -match 'LogInit: Build Configuration: Development') -or
                !($lines -match "EIDOLON_QA event=start profile=$guid run=[0-9A-F]{32} pid=$($proc.Id) ticks=") -or
                !($lines -match "\[VALDRIS\] pass=$phase result=PASS") -or !($lines -match 'LogExit: Exiting\.') -or
                ($lines -match 'Fatal error:|Unhandled Exception|Assertion failed:|: Error:|result=FAIL|operation=write_failed')) {
                throw "Prova $phase incompleta. $log"
            }
        } finally {
            if (!$proc.HasExited) { $proc.Kill(); $proc.WaitForExit() }
            $proc.Dispose()
        }
        $current = Get-ValdrisSaveHash $slot
        if ($current -eq 'absent' -or (Get-Item -LiteralPath $slot).Length -le 0) { throw 'Salvataggio QA mancante o vuoto' }
        if ($phase -eq 'Register') { $before = $current }
        elseif ($current -ne $before) { throw 'Il secondo avvio ha cambiato il salvataggio QA' }
        $lines -match 'EIDOLON_QA |EIDOLON_CHECKPOINT |\[VALDRIS\]'
    }

    # Il controllo dei log e indipendente dallo ZIP richiesto dalla CLI del pacchetto.
    $verify = @'
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from check_campaign_resume import check
result = check(Path(sys.argv[2]).read_bytes(), Path(sys.argv[3]).read_bytes())
result["checkpoint_sha256"] = sys.argv[4]
result["runtime"] = "UnrealEditor -game"
print(json.dumps(result, indent=2))
'@
    $result = $verify | & $python -B -I -S -X utf8 - $checks "$dir\Register.log" "$dir\Resume.log" $before
    if ($LASTEXITCODE -ne 0 -or !$result) { throw "Sequenza della ripresa non verificata. $dir" }
} finally {
    $env:TEMP = $oldTemp
    $env:TMP = $oldTmp
    foreach ($file in $protected.Keys) {
        if ((Get-ValdrisSaveHash $file) -ne $protected[$file]) { throw "Slot principale modificato. $file" }
    }
}
$result | Set-Content -LiteralPath "$dir\esito.json" -Encoding UTF8
Write-Output "PASS Valdris, registrazione e ripresa alla Gilda. $dir\esito.json"
