# Richiede UnrealEditor Development, profilo RAM e pacchetti audio privati su D:.
# La mappa vuota isola una sorgente per volta. Nessun WAV o salvataggio del giocatore.
param([ValidateRange(60,1800)][int]$Timeout = 420)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$engine = 'D:\UE_5.9\Engine'
$exe = Join-Path $engine 'Binaries\Win64\UnrealEditor.exe'
if ($root -notlike 'D:\*') { throw 'Usare una copia di prova su D:' }
if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw 'Editor in uso' }

$assets = [ordered]@{
    FX = 'Audio/S_Cassa'
    VOCE = 'Audio/Voci/V_00360bf1_F'
    MUSICA = 'Musica/M_Soglia_Calma'
}
foreach ($file in @($exe, "$engine\Binaries\Win64\UnrealEditor-NonRealtimeAudioRenderer.dll",
                    "$engine\Content\Maps\Entry.umap", "$root\LaGola.uproject",
                    "$root\Binaries\Win64\UnrealEditor-LaGola.dll") +
                    @($assets.Values | ForEach-Object { "$root\Content\LaGola\$_.uasset" })) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Assente $file" }
}

. "$PSScriptRoot\profilo_ram.ps1"
$id = [Guid]::NewGuid().ToString('N')
$suffix = "AudioQA$id"
$dir = Join-Path $root "Saved_$suffix"
$log = Join-Path $dir 'Logs\audio.log'
if (Test-Path -LiteralPath $dir) { throw 'Directory di prova gia presente' }
if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1572864) { throw 'RAM insufficiente' }

$parameters = @(
    ('"{0}\LaGola.uproject"' -f $root), '/Engine/Maps/Entry?game=/Script/Engine.GameModeBase',
    '-game', '-GolaProvaAudio', '-NonRealtimeAudio', '-muteaudio', '-novideo',
    "-saveddirsuffix=$suffix", '-EidolonAuthoredCampaign', '-EidolonSmokeLog', "-EidolonSmokeProfile=$id",
    '-unattended', '-nosplash', '-nullrhi', '-RenderOffscreen', '-windowed', '-ResX=640', '-ResY=360',
    ('-abslog="{0}"' -f $log), '-ExecCmds="t.MaxFPS 30,au.NeverMuteNonRealtimeAudioDevices 1,gola.ProvaAudio"'
) + @(Get-GolaArgomentiRidotti)
if ($parameters -match '^-(nosound|muto|benchmark|DeterministicAudio)$') { throw 'Opzione audio incompatibile' }

$null = New-Item -ItemType Directory -Path (Split-Path $log) -Force
$oldTemp = $env:TEMP
$oldTmp = $env:TMP
try {
    $env:TEMP = $env:TMP = (New-Item -ItemType Directory -Path "$dir\Temp").FullName
    $p = Start-Process -FilePath $exe -ArgumentList $parameters -WorkingDirectory $root -WindowStyle Hidden -PassThru
} finally {
    $env:TEMP = $oldTemp
    $env:TMP = $oldTmp
}
"PID $($p.Id) $log"
$clock = [Diagnostics.Stopwatch]::StartNew()
try {
    if (!$p.HasExited) { $p.PriorityClass = 'BelowNormal' }
    while (!$p.WaitForExit(2000)) {
        $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory
        if ($clock.Elapsed.TotalSeconds -gt $Timeout -or $free -lt 1350000) {
            throw "Prova interrotta per tempo o RAM ($free KiB liberi). Vedere $log"
        }
    }
} finally {
    if (!$p.HasExited) { $p.Kill(); $null = $p.WaitForExit(10000) }
}
$lines = Get-Content -LiteralPath $log
$lines -match '\[GOLA_AUDIO\]'
if ($p.ExitCode -ne 0 -or $lines -match 'Fatal error:|Unhandled Exception|Assertion failed:|\[GOLA_AUDIO\] FAIL|render mode: Realtime|Using Realtime\.|Failed to start sound source') {
    throw "Errore durante il collaudo, vedere $log"
}
foreach ($pattern in @('Audio device \d+ render mode: NonRealtime', 'Audio output will be muted',
    'EIDOLON_QA event=slot occupied=0', "\[GOLA_AUDIO\] INIZIO NonRealtime muteaudio profilo=$suffix",
    '\[GOLA_AUDIO\] PASS esempi=3 silenzi=4', 'LogExit: Game engine shut down')) {
    if (!($lines -match $pattern)) { throw "Manca $pattern in $log" }
}
$pcm = @($lines -match '\[GOLA_AUDIO\] PCM ')
if ($pcm.Count -ne 3 -or @($lines -match '\[GOLA_AUDIO\] SILENZIO ').Count -ne 4) {
    throw "Campioni o intervalli di silenzio incompleti in $log"
}
foreach ($tipo in $assets.Keys) {
    $path = [regex]::Escape('/Game/LaGola/' + $assets[$tipo])
    if (!($pcm -match "tipo=$tipo asset=$path hz=[1-9]\d* canali=[1-9]\d* .*attivi=[1-9]\d* rms=")) {
        throw "Riscontro audio $tipo assente"
    }
}
"PCM verificato sul master per FX, voce e musica. Registro $log"
