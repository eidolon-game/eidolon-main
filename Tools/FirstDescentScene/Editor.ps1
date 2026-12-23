# Windows / Brendon. Use a separate prepared checkout built as LaGolaEditor Development.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9a-f]{40}$')][string]$Revision,
    [Parameter(Mandatory=$true)][string]$Editor,
    [ValidateSet('it','en','default')][string]$Language = 'it',
    [switch]$Measure,
    [switch]$CameraA,
    [switch]$CameraC
)
if ($CameraA -and $CameraC) { throw 'Scegliere una sola camera. Senza opzioni si usa B.' }
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$head = git -C $root rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $head -cne $Revision) { throw 'Revisione inattesa' }
$modified = git -C $root status --porcelain --untracked-files=no
if ($LASTEXITCODE -ne 0 -or $modified) { throw 'File versionati modificati' }
$project = Join-Path $root LaGola.uproject
$module = Join-Path $root 'Binaries\Win64\UnrealEditor-Eidolon.dll'
$map = Join-Path $root 'Content\Eidolon\Maps\AbyssFloor001.umap'
foreach ($file in @($Editor,$project,$module,$map)) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Assente $file" }
}
$slot = [guid]::NewGuid().ToString('N')
$profile = Join-Path ([System.IO.Path]::GetTempPath()) "Eidolon-Scene-$slot"
New-Item -ItemType Directory -Path $profile -ErrorAction Stop | Out-Null
$log = Join-Path $profile 'Scene.log'
$arguments = @(
    ('"' + $project + '"'), '/Game/Eidolon/Maps/AbyssFloor001', '-game', '-dx12',
    '-EidolonAuthoredCampaign', '-EidolonSmokeLog', "-EidolonSmokeProfile=$slot",
    '-EidolonQA=Minuto', '-EidolonScene', '-windowed', '-ResX=1280', '-ResY=720',
    '-nosplash', ('-UserDir="' + $profile + '"'), ('-abslog="' + $log + '"')
)
if ($Language -ne 'default') { $arguments += "-culture=$Language" }
if ($CameraA) { $arguments += '-EidolonSceneCameraA' }
if ($CameraC) { $arguments += '-EidolonSceneCameraC' }
if ($Measure) { $arguments += '-EidolonMeasure' }
Write-Output "HEAD $head"
Write-Output "DLL SHA256 $((Get-FileHash -LiteralPath $module).Hash)"
Write-Output "MAP SHA256 $((Get-FileHash -LiteralPath $map).Hash)"
Write-Output "Log locale $log"
$process = Start-Process -FilePath $Editor -ArgumentList $arguments -WorkingDirectory $root -PassThru
Write-Output "PID $($process.Id)"
