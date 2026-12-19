# Profilo con audio e controlli normali. L'avvio e' interattivo.
param([switch]$Diretto, [switch]$Atelier, [switch]$MemoriaRidotta)
if ($Diretto -and $Atelier) { throw 'Scegliere una sola destinazione' }
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$exe='D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
if(Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue){throw 'Unreal gia in esecuzione'}
if(!(Test-Path -LiteralPath "$root\Content\LaGola\Maps\Gola.umap")){throw 'Ripristinare la mappa La Gola'}
foreach($mod in 'LaGola','Eidolon'){
    if(!(Test-Path -LiteralPath "$root\Binaries\Win64\UnrealEditor-$mod.dll")){throw 'Prima compilare LaGolaEditor'}
}
. "$PSScriptRoot\profilo_ram.ps1"
$env:TMP=$env:TEMP=(New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$a=@(('"{0}\LaGola.uproject"' -f $root),'/Game/LaGola/Maps/Gola','-game','-windowed',
    '-ResX=1280','-ResY=720','-dx12','-unattended','-nosplash')
# -novideo usa il salvataggio LaGola_collaudo e lascia intatto LaGola_0.
if ($Diretto) { $a+=@('-salta','-novideo') }
if ($Atelier) {
    if (!(Test-Path -LiteralPath "$root\Content\LaGola\Protagonista\SK_PG_Corpo.uasset")) { throw 'Ripristinare Il Portatore' }
    $a+=@('-atelier','-novideo')
}
$a+=Get-GolaArgomentiRidotti -MemoriaRidotta:$MemoriaRidotta
$a+=('-ExecCmds="{0}"' -f (Get-GolaComandiRidotti -MemoriaRidotta:$MemoriaRidotta))
Start-Process -FilePath $exe -ArgumentList $a -WorkingDirectory $root
