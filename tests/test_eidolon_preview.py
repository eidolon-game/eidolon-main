"""Prove sintetiche Win64. Nessun avvio di Unreal, dell'eseguibile o del packaging.

Per l'estrazione impostare EIDOLON_TEST_ROOT a una cartella temporanea
già esistente su D, esterna a tutti i checkout. Si usano solo byte di prova.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "Tools/Win64"
DRIVER = ROOT / "Source/Eidolon/Private/WindowsQA/PrimaDiscesaQA.cpp"
PWSH = shutil.which("pwsh")
WINDOWS = os.name == "nt" and PWSH is not None
BASE = os.environ.get("EIDOLON_TEST_ROOT")


def ps(code, **env):
    preamble = """
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. .\\Tools\\Win64\\Sessione.ps1
function Require-Rejection([scriptblock]$test) {
    try { & $test | Out-Null } catch { return }
    throw "Doveva essere respinto $test"
}
"""
    result = subprocess.run(
        [PWSH, "-NonInteractive", "-NoProfile", "-NoLogo", "-Command", preamble + code],
        cwd=ROOT, env=dict(os.environ, **env), timeout=80, check=False,
        text=True, encoding="utf-8", errors="replace", capture_output=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout


class Contract(unittest.TestCase):
    def test_driver_only_development(self):
        source = DRIVER.read_text(encoding="utf-8")
        self.assertIn("#if PLATFORM_WINDOWS && UE_BUILD_DEVELOPMENT", source)
        for option in ("EidolonQA=", "unattended", "RenderOffscreen", "NoSound", "-UserDir=",
                       "EidolonCampaignProbe::Get().Slot.IsEmpty()"):
            self.assertIn(option, source)
        self.assertTrue(source.rstrip().endswith("#endif"))

    def test_actual_gameplay_inputs(self):
        source = DRIVER.read_text(encoding="utf-8")
        for signal in ("CreateSimulated(", "InjectInputForAction(", "IsFalling()", "IsMovingOnGround()",
                       "IsDodging()", "OnEncounterDefeated", "HasStrikeRig()", "PD_GATE", "HasVeyrEvidence()"):
            self.assertIn(signal, source)
        for bypass in ("->Interact(", "->SetActor", "->Teleport", "->Commit", "->Save", "->Load",
                       "ApplyDamage(", "LaunchCharacter(", "SpawnActor", "->Destroy(", "SetGamePaused("):
            self.assertNotIn(bypass, source)

    def test_no_publication(self):
        for script in TOOLS.glob("*.ps1"):
            body = script.read_text(encoding="utf-8")
            self.assertNotRegex(body, r"(?i)\b(?:Invoke-RestMethod|Invoke-WebRequest|Register-ScheduledTask|"
                                      r"Start-Job|Remove-Item|git push|gh release|git merge)\b")

    def test_isolated_cache_arguments(self):
        editor = (TOOLS / "PrimaDiscesa.ps1").read_text(encoding="utf-8")
        cook = (TOOLS / "Confeziona.ps1").read_text(encoding="utf-8")
        session = (TOOLS / "Sessione.ps1").read_text(encoding="utf-8")
        self.assertIn("$vars['UE-CmdLineArgs']=$cacheArgs -join ' '", editor)
        self.assertIn("foreach ($k in $previous.Keys)", editor)
        self.assertIn("-SkipZenStore", cook)
        for text in (editor, cook, session):
            self.assertIn("Get-EidolonCacheArgs", text)
            self.assertIn("Assert-EidolonCacheLog", text)
            self.assertNotIn("-ddc=noshared", text.lower())

    def test_distinct_packaging_and_launch(self):
        pack = (TOOLS / "Confeziona.ps1").read_text(encoding="utf-8")
        play = (TOOLS / "VerificaPreview.ps1").read_text(encoding="utf-8")
        self.assertIn("branch --show-current", pack)
        self.assertIn("Assert-EidolonCheckout", pack)
        self.assertIn("Assert-EidolonExternal", pack)
        self.assertIn("avvio_autonomo='NON ESEGUITO'", pack)
        shared = (TOOLS / "Sessione.ps1").read_text(encoding="utf-8")
        self.assertIn("Get-EidolonLauncher", pack)
        self.assertIn("-EidolonAuthoredCampaign", shared)
        self.assertIn("/Game/Eidolon/Maps/ValdrisPrologue", pack)
        self.assertNotIn("/Game/LaGola/Maps/", pack)
        self.assertNotIn("UnrealEditor", play)
        self.assertIn("Confirm-EidolonArchive", play)
        self.assertIn("if ($Azione -ne 'Prova') { return }", play)
        self.assertLess(play.index("Confirm-EidolonExtract"), play.index("Invoke-EidolonPlay"))


@unittest.skipUnless(PWSH, "Richiede PowerShell")
class Receipts(unittest.TestCase):
    @unittest.skipUnless(WINDOWS and BASE and Path(BASE).drive.upper() == "D:", "Occorre EIDOLON_TEST_ROOT su D")
    def test_game_copy_contract(self):
        # Configurazione sintetica su D, senza motore, processi di build o copie di librerie reali.
        with tempfile.TemporaryDirectory(dir=BASE) as folder:
            ps(r"""
$errors=$null
$ast=[Management.Automation.Language.Parser]::ParseFile((Resolve-Path .\Tools\Win64\Compila.ps1).Path,[ref]$null,[ref]$errors)
if ($errors.Count) { throw 'Sintassi' }
foreach ($name in 'Get-EidolonCopyPair','Copy-EidolonGameInput','Assert-EidolonAction') {
    $def=@($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq $name},$false))
    if ($def.Count -ne 1) {throw "Funzione $name"}
    Set-Item -Path "Function:\$name" -Value $def[0].Body.GetScriptBlock()
}
$dir=$env:QA_DIRECTORY
$root="$dir\Copia"
$engine="$dir\Motore"
$cases=@(
    @('Build\Windows\Resources\Default.rc2','Intermediate\Build\Win64\x64\LaGola\Development\LaGola-Default.rc2'),
    @('Source\ThirdParty\Windows\AgilitySDK\1.619.3\Binaries\x64\D3D12Core.dll','Binaries\Win64\D3D12\x64\D3D12Core.dll'),
    @('Source\ThirdParty\Windows\AgilitySDK\1.619.3\Binaries\x64\d3d12SDKLayers.dll','Binaries\Win64\D3D12\x64\d3d12SDKLayers.dll'),
    @('Source\ThirdParty\DirectML\bin\Win64\DirectML.dll','Binaries\Win64\DML\x64\DirectML.dll'),
    @('Source\ThirdParty\Intel\TBB\Deploy\oneTBB-2022.3.0\VS2015\x64\bin\tbb12.dll','Binaries\Win64\tbb12.dll'),
    @('Source\ThirdParty\Intel\TBB\Deploy\oneTBB-2022.3.0\VS2015\x64\bin\tbbmalloc.dll','Binaries\Win64\tbbmalloc.dll')
)
$n=0
foreach ($pair in $cases) {
    $src="$engine\$($pair[0])"
    $dst="$root\$($pair[1])"
    $null=[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($src))
    [IO.File]::WriteAllText($src,"Byte di prova $n")
    $action=@{Type='BuildProject';CommandDescription='Copy';StatusDescription=[IO.Path]::GetFileName($dst);
        WorkingDirectory="$engine\Source";CommandPath="$env:SystemRoot\System32\cmd.exe";
        CommandArguments='/C "copy /Y "'+$src+'" "'+$dst+'" 1>nul"';ProducedItems=@($dst);ResponseFileContents=@()}
    Assert-EidolonAction $action $root $engine 'QA' -Game
    Require-Rejection { Assert-EidolonAction $action $root $engine 'QA' }
    foreach ($key in 'CommandPath','WorkingDirectory','StatusDescription','CommandDescription','CommandArguments','ProducedItems','ResponseFileContents','Type') {
        $bad=$action.Clone()
        if ($key -in 'ProducedItems','ResponseFileContents') { $bad[$key]=@("$root\altro") }
        elseif ($key -eq 'CommandArguments') { $bad[$key]+=' & altro' }
        else { $bad[$key]='altra azione' }
        Require-Rejection { Assert-EidolonAction $bad $root $engine 'QA' -Game }
    }
    if(Test-Path -LiteralPath $dst){throw 'Il controllo non deve scrivere'}
    $r=Copy-EidolonGameInput $action $root $engine $dir "Passo$n"
    if($r.codice -ne 0 -or $r.sha256 -cne (Get-EidolonHash $src) -or
       (Get-EidolonHash $dst) -cne $r.sha256){ throw 'Copia di prova' }
    $r2=Copy-EidolonGameInput $action $root $engine $dir "Ripresa$n"
    if($r2.sha256 -cne $r.sha256){throw 'Ripresa diversa'}
    [IO.File]::WriteAllText($dst,'diverso')
    Require-Rejection { Copy-EidolonGameInput $action $root $engine $dir "Rifiuta$n" }
    if([IO.File]::ReadAllText($dst) -cne 'diverso'){ throw 'Sovrascrittura inattesa' }
    $n++
}
if($n -ne 6){throw 'Casi mancanti'}
""", QA_DIRECTORY=str(folder))

    def test_parse_every_script(self):
        ps(r"""
foreach ($f in Get-ChildItem Tools\Win64\*.ps1) {
    $problems=$null
    $null=[Management.Automation.Language.Parser]::ParseFile($f.FullName,[ref]$null,[ref]$problems)
    if ($problems.Count) { throw "$($f.Name) $($problems.Message)" }
}
""")

    def test_paths(self):
        ps(r"""
foreach ($n in 'Gioca-Eidolon.cmd','Eidolon.json','LaGola/Binaries/Win64/LaGola.exe',
              'LaGola/Content/Paks/LaGola-Windows.pak','Engine/Binaries/ThirdParty/one.dll') {
    Assert-EidolonEntry $n
}
foreach ($n in '../a','dir/./b','/root','a//b','..\profile','b/..','d:/out','ok:stream',
              'dir/a.','x/nul','con.exe','Logs/a.log','SaveGames/test.sav','p/UnrealEditor.exe',
              'a/Source/b.cpp','b/.git/config','A/Content_Raw/tex.png','Data/K.glb','a.zip',
              'Backup/K.fbx','x.pdb','a.pem','a.umap','x/.env','a/Profilo/pref.ini') {
    Require-Rejection { Assert-EidolonEntry $n }
}
""")

    @unittest.skipUnless(WINDOWS and BASE and Path(BASE).drive.upper() == "D:", "Occorre EIDOLON_TEST_ROOT su D")
    def test_cache_log_must_identify_the_checkout(self):
        with tempfile.TemporaryDirectory(dir=BASE) as folder:
            ps(r"""
$dir=$env:QA_DIRECTORY
$opt=@(Get-EidolonCacheArgs $dir)
$expected=$dir.Replace('\','/')+'/Cache'
if ($opt.Count -ne 4 -or '-DDC-NoDefaultGraph' -notin $opt -or '-NoZenAutoLaunch' -notin $opt -or
    '-ForceUseProjectForEngineSavedDir' -notin $opt -or !$opt[0].Contains("Type=FileSystem,Path=$expected,") -or
    $opt[0] -match 'Zen|Shared|Cloud|EditorOverrideSetting|EnvPathOverride') { throw 'Cache errata' }
$ok="LogDerivedDataCache: EidolonLocal: Using data cache path $expected"+': Writable'
Assert-EidolonCacheLog $ok $dir
Assert-EidolonCacheLog ($ok.Replace('/','\')) $dir
Require-Rejection { Get-EidolonCacheArgs "$dir\spazio qui" }
Require-Rejection { Get-EidolonCacheArgs "$dir\altro,Cloud" }
Require-Rejection { Assert-EidolonCacheLog $ok "$dir\altra" }
Require-Rejection { Assert-EidolonCacheLog ($ok.Replace('Writable','ReadOnly')) $dir }
Require-Rejection { Assert-EidolonCacheLog ($ok+" LOG LogDerivedDataCache: ZenLocal: Using ZenServer HTTP service") $dir }
Require-Rejection { Assert-EidolonCacheLog ($ok+" LOG LogDerivedDataCache: Other: Using data cache path C:/DDC") $dir }
""", QA_DIRECTORY=folder)

    def test_process_identity_and_route(self):
        ps(r"""
$guid='F'*32
$log = @'
LogInit: Build Configuration: Development
LogTemp: Display: PD_DRIVER mode=assisted route=Noah pad_buttons=0
LogTemp: Display: EIDOLON_QA event=start profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=100
LogTemp: Display: EIDOLON_QA event=slot occupied=0
LogTemp: Display: [KAEL] Corpo attivo /Game/Eidolon/Characters/Kael/R03Fit/SK_Kael.SK_Kael, 8 clip
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/ValdrisPrologue t=0.1
LogTemp: Display: PD_SHOT request=Eidolon_Noah_0001_Valdris t=1.6 frame=78
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=8.5
LogTemp: Display: PD_INPUT key=SpaceBar t=10.4
LogTemp: Display: PD_JUMP t=10.5
LogTemp: Display: PD_LAND t=11.4
LogTemp: Display: PD_INPUT key=Q t=12.4
LogTemp: Display: PD_DODGE t=12.5
LogTemp: Display: PD_ENEMY id=68 t=13.0 x=1500.0 y=500.0 rig=1
LogTemp: Display: PD_INPUT key=LeftMouseButton t=13.4
LogTemp: Display: PD_DEFEAT id=68 t=16.0
LogTemp: Display: PD_ENEMY id=71 t=16.3 x=1600.0 y=500.0 rig=1
LogTemp: Display: PD_DEFEAT id=71 t=19.0
LogTemp: Display: PD_GATE t=22.0 x=2056.0 y=500.0 defeated=2
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/ValdrisPrologue t=34.0
LogTemp: Display: EIDOLON_WIN route=Noah result=PASS reason=input_path elapsed=48.000 enemies=2 defeated=2 jump=1 land=1 dodge=1 crossed=1 requests=1
LogTemp: Display: EIDOLON_QA event=stop profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=600
LogExit: Exiting.
'@
$r=Confirm-EidolonRuntime $log 124 $guid Noah
if ($r.nemici -ne 2 -or $r.immagini.Count -ne 1 -or $r.secondi -ne 48) { throw 'Lettura incompleta' }
Require-Rejection { Confirm-EidolonRuntime $log 122 $guid Noah }
Require-Rejection { Confirm-EidolonRuntime $log 124 ('B'*32) Noah }
Require-Rejection { Confirm-EidolonRuntime $log 124 $guid Minuto }
Require-Rejection { Confirm-EidolonRuntime ($log+$log) 124 $guid Noah }
Require-Rejection { Confirm-EidolonRuntime ($log+'LoadMap: /Game/LaGola/Maps/Gola') 124 $guid Noah }
foreach ($edit in @(
    @('occupied=0','occupied=1'),@('ticks=600','ticks=90'),@('8 clip','7 clip'),
    @('AbyssFloor001','Arena'),@('requests=1','requests=2'),@('Noah_0001','Gilda_0001'),
    @('PD_INPUT key=Q','PD_INPUT key=R'),@('PD_DODGE','OTHER'),@('PD_JUMP','PD_LAND'),
    @('rig=1','rig=0'),@('PD_DEFEAT id=71','PD_DEFEAT id=68'),@('crossed=1','crossed=0'),
    @('id=71','id=68'),@('LogExit: Exiting.',''),@('result=PASS','result=FAIL'),
    @('mode=assisted','mode=human'),@('Development','Shipping')
)) { Require-Rejection { Confirm-EidolonRuntime ($log.Replace($edit[0],$edit[1])) 124 $guid Noah } }
""")

    def test_motion_never_credits_an_encounter(self):
        ps(r"""
$guid='F'*32
$log = @'
LogInit: Build Configuration: Development
LogTemp: Display: PD_DRIVER mode=assisted route=Movimento pad_buttons=0
LogTemp: Display: EIDOLON_QA event=start profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=100
LogTemp: Display: EIDOLON_QA event=slot occupied=0
LogTemp: Display: [KAEL] Corpo attivo /Game/Eidolon/Characters/Kael/R03Fit/SK_Kael.SK_Kael, 8 clip
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=0.1
LogTemp: Display: PD_SHOT request=Eidolon_Movimento_0001_Abisso t=1.6 frame=78
LogTemp: Display: PD_JUMP t=2.1
LogTemp: Display: PD_LAND t=3.0
LogTemp: Display: PD_DODGE t=4.5
LogTemp: Display: EIDOLON_MOV15 {"t":0.0}
LogTemp: Display: PD_MOV_END t=23.0 duration=15.0 wall=15.0
LogTemp: Display: EIDOLON_WIN route=Movimento result=PASS reason=input_path elapsed=24.000 enemies=0 defeated=0 jump=1 land=1 dodge=1 crossed=0 requests=1
LogTemp: Display: EIDOLON_QA event=stop profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=600
LogExit: Exiting.
'@
# Qui si testa solo l'identità della sessione. Misure, camera e clip sono lette da B2.
$m = Confirm-EidolonRuntime $log 124 $guid Movimento
if ($m.percorso -cne 'Movimento' -or $m.nemici -ne 0) { throw 'Percorso errato' }
Require-Rejection { Confirm-EidolonRuntime $log 124 $guid Minuto }
Require-Rejection { Confirm-EidolonRuntime $log 124 $guid Noah }
foreach ($edit in @(
    @('PD_MOV_END','PD_WAIT_ENCOUNTER'),@('PD_DODGE','OTHER'),@('enemies=0','enemies=1'),
    @('AbyssFloor001','ValdrisPrologue'),@('land=1','land=0'),@('crossed=0','crossed=1')
)) { Require-Rejection { Confirm-EidolonRuntime ($log.Replace($edit[0],$edit[1])) 124 $guid Movimento } }
Require-Rejection { Confirm-EidolonRuntime ($log+' EIDOLON_CHECKPOINT operation=written') 124 $guid Movimento }
Require-Rejection { Confirm-EidolonRuntime ($log+' PD_ENEMY id=99') 124 $guid Movimento }
""")
        script = (TOOLS / "Sessione.ps1").read_text(encoding="utf-8")
        section = script.split("if ($isolated) {")[-1].split("} elseif (!$second)")[0]
        self.assertIn("@('--movimento',$log)", section)
        solo, minuto = section.split("if ($minute) {")
        self.assertNotIn("$report.partita = 'PASS'", solo)
        self.assertIn("@('--registro',$log)", minuto)
        self.assertIn("$report.minuto = 'PASS'", minuto)
        self.assertNotIn("Get-EidolonSlotHash", section)

    def test_minute_incomplete_noah_log_is_rejected(self):
        # Controesempio di #92. Il vecchio controllo accettava questa sequenza.
        ps(r"""
$guid='F'*32
$log = @'
LogInit: Build Configuration: Development
LogTemp: Display: PD_DRIVER mode=assisted route=Minuto pad_buttons=0
LogTemp: Display: EIDOLON_QA event=start profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=100
LogTemp: Display: EIDOLON_QA event=slot occupied=0
LogTemp: Display: [KAEL] Corpo attivo /Game/Eidolon/Characters/Kael/R03Fit/SK_Kael.SK_Kael, 8 clip
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=8.5
LogTemp: Display: PD_SHOT request=Eidolon_Minuto_0001_Abisso t=9.6 frame=78
LogTemp: Display: PD_INPUT key=SpaceBar t=10.4
LogTemp: Display: PD_JUMP t=10.5
LogTemp: Display: PD_LAND t=11.4
LogTemp: Display: PD_INPUT key=Q t=12.4
LogTemp: Display: PD_DODGE t=12.5
LogTemp: Display: PD_WAIT_ENCOUNTER t=12.8
LogTemp: Display: PD_ENEMY id=68 t=13.0 x=1500.0 y=500.0 rig=1
LogTemp: Display: PD_INPUT key=LeftMouseButton t=13.4
LogTemp: Display: PD_DEFEAT id=68 t=16.0
LogTemp: Display: PD_GATE t=22.0 x=2056.0 y=500.0 defeated=1
LogTemp: Display: EIDOLON_WIN route=Minuto result=PASS reason=input_path elapsed=61.000 enemies=1 defeated=1 jump=1 land=1 dodge=1 crossed=1 requests=1
LogTemp: Display: EIDOLON_QA event=stop profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=600
LogExit: Exiting.
'@
Require-Rejection { Confirm-EidolonRuntime $log 124 $guid Minuto }
foreach ($edit in @(@('61.000','59.000'),@('PD_DEFEAT id=68','PD_DEFEAT id=69'),@('PD_WAIT_ENCOUNTER','X'))) {
    Require-Rejection { Confirm-EidolonRuntime ($log.Replace($edit[0],$edit[1])) 124 $guid Minuto }
}
""")

    # Sintesi delle due tracce, senza attestare gli appoggi o la qualità delle clip.
    # B2 controlla a parte l'intero contenuto dei campioni MOV15 nel processo reale.
    minute_log = r"""
$samples = (0..150 | ForEach-Object {
    $time = ([double]$_ / 10).ToString('F6', [Globalization.CultureInfo]::InvariantCulture)
    'LogTemp: Display: EIDOLON_MOV15 {"t":'+$time+',"frame":'+($_+50)+'}'
}) -join [Environment]::NewLine
$guid='F'*32
$log = @'
LogInit: Build Configuration: Development
LogTemp: Display: PD_DRIVER mode=assisted route=Minuto pad_buttons=0
LogTemp: Display: EIDOLON_QA event=start profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=100
LogTemp: Display: EIDOLON_QA event=slot occupied=0
LogTemp: Display: [KAEL] Corpo attivo /Game/Eidolon/Characters/Kael/R03Fit/SK_Kael.SK_Kael, 8 clip
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=8.5
LogTemp: Display: PD_SHOT request=Eidolon_Minuto_0001_Abisso t=9.6 frame=78
LogTemp: Display: EIDOLON_MINUTE event=entry t=0.0000 x=100.00 y=500.00 id=17
LogTemp: Display: PD_STEP chapter=1 cursor=0 t=9.9
LogTemp: Display: PD_INPUT key=SpaceBar t=10.4
LogTemp: Display: PD_JUMP t=10.5
LogTemp: Display: EIDOLON_MINUTE event=jump t=1.9000 x=244.00 y=500.00 id=17
LogTemp: Display: EIDOLON_MINUTE event=land t=2.9000 x=247.00 y=500.00 id=17
LogTemp: Display: PD_LAND t=11.4
LogTemp: Display: PD_INPUT key=Q t=12.4
LogTemp: Display: EIDOLON_MINUTE event=dodge t=3.9000 x=451.00 y=500.00 id=17
LogTemp: Display: PD_DODGE t=12.5
LogTemp: Display: EIDOLON_MINUTE event=checkpoint t=4.0000 x=480.00 y=500.00 id=17
LogTemp: Display: EIDOLON_MINUTE event=movement t=8.0000 x=1100.00 y=500.00 id=17
SAMPLES
LogTemp: Display: PD_WAIT_ENCOUNTER t=31.6
LogTemp: Display: EIDOLON_MINUTE event=ready t=23.0000 x=1702.00 y=710.00 id=17
LogTemp: Display: PD_SURVEY step=1 t=35.1 x=1580.00 y=900.00
LogTemp: Display: PD_SURVEY step=2 t=41.4 x=1200.00 y=900.00
LogTemp: Display: PD_SURVEY step=3 t=52.6 x=1200.00 y=235.00
LogTemp: Display: PD_SURVEY step=4 t=60.8 x=1690.00 y=235.00
LogTemp: Display: PD_SURVEY step=5 t=65.0 x=1690.00 y=500.00
LogTemp: Display: PD_SURVEY step=6 t=73.0 x=1200.00 y=500.00
LogTemp: Display: PD_INPUT key=E t=73.2
LogTemp: Display: EIDOLON_MINUTE event=spawn t=64.7000 x=1500.00 y=500.00 id=68
LogTemp: Display: PD_ENEMY id=68 t=73.3 x=1500.0 y=500.0 rig=1
LogTemp: Display: PD_INPUT key=LeftMouseButton t=74.0
LogTemp: Display: PD_DEFEAT id=68 t=77.0
LogTemp: Display: EIDOLON_MINUTE event=defeat t=68.5000 x=1420.00 y=500.00 id=68
LogTemp: Display: EIDOLON_MINUTE event=exit t=73.5000 x=2056.00 y=500.00 id=17
LogTemp: Display: PD_GATE t=82.1 x=2056.0 y=500.0 defeated=1
LogTemp: Display: PD_REPASS step=outbound t=83.0 x=2161.00 y=500.00 wall=74.5
LogTemp: Display: PD_REPASS step=inside t=85.2 x=1899.00 y=500.00 wall=76.7
LogTemp: Display: PD_REPASS step=outside t=87.5 x=2161.00 y=500.00 wall=79.0
LogTemp: Display: EIDOLON_WIN route=Minuto result=PASS reason=input_path elapsed=89.500 enemies=1 defeated=1 jump=1 land=1 dodge=1 crossed=1 requests=1
LogTemp: Display: EIDOLON_QA event=stop profile=FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF run=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA pid=124 ticks=600
LogExit: Exiting.
'@
$log = $log.Replace('SAMPLES',$samples)
"""

    def test_minute_joins_game_input_and_actor_identity(self):
        ps(self.minute_log + r"""
$seen = Confirm-EidolonRuntime $log 124 $guid Minuto
if ($seen.sala.strisciante -cne '68' -or $seen.sala.campioni -ne 151 -or $seen.sala.secondi_al_varco -ne 73.5) { throw 'Dati incrociati errati' }
$pad = $log.Replace('pad_buttons=0','pad_buttons=1').Replace('key=SpaceBar','key=Gamepad_FaceButton_Bottom').Replace('key=Q','key=Gamepad_FaceButton_Right').Replace('key=E ','key=Gamepad_FaceButton_Left ').Replace('key=LeftMouseButton','key=Gamepad_RightShoulder')
$null = Confirm-EidolonRuntime $pad 124 $guid Minuto
$retry = $log.Replace('PD_INPUT key=E t=73.2',"PD_INPUT key=E t=71.9"+[Environment]::NewLine+"LogTemp: Display: PD_INPUT key=E t=73.2")
if ((Confirm-EidolonRuntime $retry 124 $guid Minuto).sala.azioni -ne 2) { throw 'Nuovo tentativo perso' }
foreach ($edit in @(
    @('occupied=0','occupied=1'),@('event=entry','event=unknown'),@('event=land','event=jump'),
    @('x=247.00 y=500.00 id=17','x=247.00 y=500.00 id=18'),@('dodge t=3.9000','dodge t=2.0000'),
    @('event=checkpoint','event=movement_reset'),@('ready t=23.0000','ready t=22.7500'),
    @('PD_INPUT key=E ','PD_INPUT key=F '),@('PD_WAIT_ENCOUNTER','PD_OTHER'),@('PD_SURVEY step=3','PD_SURVEY step=4'),
    @('x=1500.00 y=500.00 id=68','x=1500.00 y=500.00 id=80'),@('id=68','id=17'),
    @('x=1420.00 y=500.00 id=68','x=1420.00 y=500.00 id=69'),@('PD_ENEMY id=68','PD_ENEMY id=64'),
    @('PD_DEFEAT id=68','PD_DEFEAT id=70'),@('PD_INPUT key=LeftMouseButton','PD_INPUT key=E'),
    @('event=exit','event=spawn'),@('exit t=73.5000','exit t=59.0000'),@('x=2056.00','x=2054.99'),
    @('x=2056.00 y=500.00','x=2056.00 y=533.01'),@('y=500.0 defeated=1','y=466.9 defeated=1'),
    @('wall=74.5','wall=59.5'),@('x=1899.00','x=2099.00'),@('step=inside','step=outside'),
    @('EIDOLON_MOV15','NOT_MOV15'),@('15.000000,','14.999999,'),@('elapsed=89.500','elapsed=59.000')
)) { Require-Rejection { Confirm-EidolonRuntime ($log.Replace($edit[0],$edit[1])) 124 $guid Minuto } }
foreach ($extra in @('EIDOLON_CHECKPOINT operation=written','EIDOLON_MINUTE event=exit t=78.0000 x=2160.00 y=500.00 id=17',
    'EIDOLON_MINUTE event=rejected','PD_INPUT key=E t=75.0','EIDOLON_QA event=completed')) {
    Require-Rejection { Confirm-EidolonRuntime ($log+[Environment]::NewLine+"LogTemp: Display: $extra") 124 $guid Minuto }
}
Require-Rejection { Confirm-EidolonRuntime ($log.Replace('PD_SURVEY step=1',"PD_INPUT key=E t=34.9"+[Environment]::NewLine+"LogTemp: Display: PD_SURVEY step=1")) 124 $guid Minuto }
Require-Rejection { Confirm-EidolonRuntime $log 124 $guid Noah }
""")

    def test_defeat_is_not_a_process_restart(self):
        ps(r"""
$log = @'
LogTemp: Display: EIDOLON_CHECKPOINT operation=written chapter=2 cursor=0 revision=0
LogTemp: Display: EIDOLON_CHECKPOINT operation=written chapter=2 cursor=1 revision=0
LogTemp: Display: EIDOLON_CHECKPOINT operation=written chapter=2 cursor=2 revision=0
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=3.0
LogTemp: Display: PD_ENEMY id=42 t=4.0 x=1200.0 y=500.0 rig=1
LogTemp: Display: PD_DAMAGE hit=1 t=9.0 from=1.000 to=0.333 enemy=42
LogTemp: Display: PD_DAMAGE hit=2 t=10.0 from=0.333 to=0.000 enemy=42
LogTemp: Display: PD_DEATH t=10.0 hits=2 chapter=2 cursor=2 gate=closed
LogTemp: Display: PD_INPUT key=R t=11.6
LogTemp: Display: EIDOLON_CHECKPOINT operation=loaded chapter=2 cursor=2 revision=0
LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=12.0
LogTemp: Display: PD_ENEMY id=56 t=13.0 x=1230.0 y=500.0 rig=1
LogTemp: Display: PD_RETURN t=13.0 x=500.0 y=500.0 z=98.0 hp=1.000 distance=0.00 gate=closed
LogTemp: Display: PD_CONTROL t=14.0 delta=105.00 v=120.00
'@
Confirm-EidolonRecovery $log
Confirm-EidolonRecovery ($log.Replace('key=R','key=Gamepad_FaceButton_Top'))
foreach ($edit in @(
    @('from=0.333','from=0.334'),@('to=0.000','to=0.001'),@('enemy=42','enemy=56'),
    @('operation=loaded','operation=written'),@('key=R','key=E'),@('hits=2','hits=3'),
    @('distance=0.00','distance=40.01'),@('gate=closed','gate=open'),@('hp=1.000','hp=0.500'),
    @('delta=105.00','delta=99.99'),@('v=120.00','v=0.00'),@('PD_CONTROL','PD_GATE')
)) { Require-Rejection { Confirm-EidolonRecovery ($log.Replace($edit[0],$edit[1])) } }
Require-Rejection { Confirm-EidolonRecovery ($log+$log) }
Require-Rejection { Confirm-EidolonRecovery ($log+' PD_GATE t=20') }
""")

    @unittest.skipUnless(WINDOWS, "Richiede disco D e Windows")
    def test_d_and_git_boundaries(self):
        ps(r"""
if ((Resolve-EidolonPath 'D:\Test\Eidolon\') -ne 'D:\Test\Eidolon') { throw 'Percorso inatteso' }
Require-Rejection { Resolve-EidolonPath 'C:\example' }
Require-Rejection { Resolve-EidolonPath 'relative' }
Require-Rejection { Resolve-EidolonPath 'D:\name:stream' }
Require-Rejection { Assert-EidolonExternal $PWD.Path }
Require-Rejection { Assert-EidolonSeparate 'D:\Test' 'D:\Test\Sub' }
Assert-EidolonSeparate 'D:\Test' 'D:\Test2'
Require-Rejection { Assert-EidolonCheckout $PWD.Path ('a'*40) }
""")


@unittest.skipUnless(WINDOWS and BASE, "Impostare EIDOLON_TEST_ROOT esterna su D")
class LocalData(unittest.TestCase):
    def setUp(self):
        path = Path(BASE).resolve(strict=True)
        self.assertEqual(path.drive.upper(), "D:")
        self.assertFalse(any((p / ".git").exists() for p in (path, *path.parents)))
        tmp = tempfile.TemporaryDirectory(prefix="Eidolon_Test_", dir=path)
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.source = self.path / "Confezione"
        self.source.mkdir()
        self.target = self.path / "Estratta"

    def prepare(self, extra=None, minute=False, altered=False):
        data = b"SOLO DATI SINTETICI, NON ESEGUIBILI"
        version = "1" * 40
        exe = sha256(data).hexdigest()
        header = dict(sha=version, ue="5.9.0", mappa="/Game/Eidolon/Maps/ValdrisPrologue",
                      exe_sha256=exe, ingresso="Gioca-Eidolon.cmd")
        files = {
            "Gioca-Eidolon.cmd": ps("[Console]::Write((Get-EidolonLauncher))").replace("\n", "\r\n").encode("ascii"),
            "Eidolon.json": json.dumps(header).encode(),
            "LaGola/Binaries/Win64/LaGola.exe": data,
            "LaGola/Content/Paks/LaGola-Windows.pak": data,
        }
        if minute:
            header["minuto"] = "Prova-Minuto.cmd"
            files["Eidolon.json"] = json.dumps(header).encode()
            manual = ps("[Console]::Write((Get-EidolonLauncher -Minuto))").replace("\n", "\r\n")
            if altered:
                manual = manual.replace("AbyssFloor001", "ValdrisPrologue")
            files["Prova-Minuto.cmd"] = manual.encode("ascii")
        archive = self.source / "Eidolon-Win64.zip"
        with zipfile.ZipFile(archive, "w") as out:
            for name, value in files.items():
                out.writestr(name, value)
            if extra:
                out.writestr(extra, data)
        digest = sha256(archive.read_bytes()).hexdigest()
        (self.source / "input.json").write_bytes(b"{}")
        receipt = dict(sha=version, ue="5.9.0", compilazione="PASS", packaging="PASS",
                       zip_sha256=digest, indice_sha256=sha256(b"{}").hexdigest(), exe_sha256=exe,
                       file={name: sha256(value).hexdigest() for name, value in files.items()})
        if minute:
            receipt["minuto_editor_sha256"] = sha256(b"PROVA SINTETICA").hexdigest()
        (self.source / "Confezione.json").write_text(json.dumps(receipt), encoding="utf-8")
        return dict(TEST_SOURCE=str(self.source), TEST_DEST=str(self.target), TEST_SHA=version, TEST_HASH=digest)

    def test_extract_and_detect_mutation(self):
        ps(r"""
$a=@{Confezione=$env:TEST_SOURCE;Estrazione=$env:TEST_DEST;Sha=$env:TEST_SHA;ZipSha256=$env:TEST_HASH}
$check='.\Tools\Win64\VerificaPreview.ps1'
& $check @a -Azione Estrai
& $check @a -Azione Verifica
Require-Rejection { & $check @a -Azione Estrai }
[IO.File]::AppendAllText("$env:TEST_DEST\Eidolon.json",' ')
Require-Rejection { & $check @a -Azione Verifica }
""", **self.prepare())

    def test_player_launch_arguments_and_profiles(self):
        self.target = self.path / "Eidolon Test (D) !"
        env = self.prepare(minute=True)
        ps(r"""
$a=@{Confezione=$env:TEST_SOURCE;Estrazione=$env:TEST_DEST;Sha=$env:TEST_SHA;ZipSha256=$env:TEST_HASH}
& .\Tools\Win64\VerificaPreview.ps1 @a -Azione Estrai
""", **env)
        # Eseguo solo lo sviluppo degli argomenti. La riga di avvio è sostituita
        # con echo e l'eseguibile della fixture contiene esclusivamente testo.
        def arguments(name):
            batch = (self.target / name).read_text(encoding="ascii")
            self.assertEqual(batch.count('start "" '), 1)
            self.assertNotIn("-unattended", batch.lower())
            self.assertNotIn("-renderoffscreen", batch.lower())
            self.assertNotIn("-nosound", batch.lower())
            self.assertNotIn("-muteaudio", batch.lower())
            with tempfile.TemporaryDirectory(dir=self.path) as scratch:
                folder = Path(scratch) / self.target.name
                shutil.copytree(self.target, folder)
                probe = folder / "Stampa.cmd"
                probe.write_text(batch.replace('start "" ', "echo ") + "\nexit /b 0\n", encoding="ascii")
                result = subprocess.run([os.environ["COMSPEC"], "/d", "/v:off", "/c", probe.name],
                                        check=False, cwd=folder, capture_output=True, timeout=30,
                                        text=True, creationflags=subprocess.CREATE_NO_WINDOW)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(result.stderr)
                line = result.stdout.strip()
                self.assertTrue(line.startswith(r'".\LaGola\Binaries\Win64\LaGola.exe" /Game/Eidolon/Maps/'), line)
                self.assertIn(" -EidolonAuthoredCampaign ", line)
                match = re.search(r'-UserDir="([^"]+)"$', line)
                self.assertIsNotNone(match, line)
                relative = Path(match[1]).relative_to(Path(str(folder) + "-Profilo"))
                return line, relative

        for _ in range(2):
            line, profile = arguments("Gioca-Eidolon.cmd")
            self.assertIn("/Game/Eidolon/Maps/ValdrisPrologue ", line)
            self.assertNotIn("EidolonQA=", line)
            self.assertNotIn("EidolonSmoke", line)
            self.assertEqual(profile, Path("Valdris"))
        guids = set()
        for _ in range(2):
            line, profile = arguments("Prova-Minuto.cmd")
            self.assertIn("/Game/Eidolon/Maps/AbyssFloor001 ", line)
            self.assertIn("-EidolonQA=Minuto ", line)
            match = re.search(r"-EidolonSmokeProfile=([a-fA-F0-9]{32}) ", line)
            self.assertIsNotNone(match, line)
            self.assertTrue(int(match[1], 16))
            self.assertEqual(profile, Path("Minuto") / match[1])
            guids.add(match[1])
        self.assertEqual(len(guids), 2)
        profile_path = Path(str(self.target) + "-Profilo") / "Valdris/Saved/Config/Windows"
        profile_path.mkdir(parents=True)
        (profile_path / "GameUserSettings.ini").write_bytes(b"TEST")
        ps(r"""
$r=Confirm-EidolonArchive $env:TEST_SOURCE $env:TEST_SHA $env:TEST_HASH
$null=Confirm-EidolonExtract $env:TEST_DEST $r
$r.Remove('minuto_editor_sha256')
Require-Rejection { Confirm-EidolonExtract $env:TEST_DEST $r }
""", **env)

    def test_reject_altered_minute_launch(self):
        ps(r"""
$r=Confirm-EidolonArchive $env:TEST_SOURCE $env:TEST_SHA $env:TEST_HASH
Require-Rejection { Expand-EidolonArchive "$env:TEST_SOURCE\Eidolon-Win64.zip" $env:TEST_DEST $r }
""", **self.prepare(minute=True, altered=True))

    def test_editor_minute_required_for_extra_entry(self):
        ps(Receipts.minute_log + r"""
$root=$env:TEST_DIR
$dir="$root\Saved\Win64\QA_Editor_$guid"
$shots="$dir\Utente\Saved\Screenshots\Windows"
$null=New-Item -ItemType Directory -Path $shots -Force
[IO.File]::WriteAllText("$dir\Primo.log",$log)
[IO.File]::WriteAllText("$dir\Movimento.out.log","SINTETICO")
[IO.File]::WriteAllText("$dir\Risorse.out.log","SINTETICO")
$name='Eidolon_Minuto_0001_Abisso'
$shot="$shots\$name.png"
[IO.File]::WriteAllBytes($shot,[Convert]::FromBase64String('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII='))
$r=[ordered]@{
    sha='1'*40; ue='5.9.0'; origine='Editor'; percorso='Minuto'; profilo=$guid; pid=124; riscontro='A'*32
    avvio='PASS'; minuto='PASS'; movimento='PASS'; partita='PASS'; comandi='assistiti'; impronta='2'*64
    registro=(Get-EidolonHash "$dir\Primo.log"); misure=(Get-EidolonHash "$dir\Movimento.out.log")
    risorse=(Get-EidolonHash "$dir\Risorse.out.log"); immagini=@{$name=(Get-EidolonHash $shot)}
}
Write-EidolonReceipt "$dir\Primo.json" $r
$actual = Get-EidolonMinuteEvidence $root $r.sha $dir $r.impronta
if ($actual -cne (Get-EidolonHash "$dir\Primo.json")) { throw 'Impronta errata' }
Require-Rejection { Get-EidolonMinuteEvidence $root ('0'*40) $dir $r.impronta }
Require-Rejection { Get-EidolonMinuteEvidence $root $r.sha $dir ('0'*64) }
Require-Rejection { Get-EidolonMinuteEvidence "$root\Altra" $r.sha $dir $r.impronta }
[IO.File]::AppendAllText("$dir\Primo.log","alterato")
Require-Rejection { Get-EidolonMinuteEvidence $root $r.sha $dir $r.impronta }
[IO.File]::WriteAllText("$dir\Primo.log",$log)
[IO.File]::AppendAllText($shot,"alterato")
Require-Rejection { Get-EidolonMinuteEvidence $root $r.sha $dir $r.impronta }
""", TEST_DIR=str(self.path))

    def test_bad_zip_hash_and_sha(self):
        ps(r"""
Require-Rejection { Confirm-EidolonArchive $env:TEST_SOURCE $env:TEST_SHA ('0'*64) }
Require-Rejection { Confirm-EidolonArchive $env:TEST_SOURCE ('a'*40) $env:TEST_HASH }
""", **self.prepare())

    def test_preflight_bad_entry(self):
        for name in ("../escape", "EIDOLON.json", "LaGola/SaveGames/Other.sav", "unexpected.txt"):
            with self.subTest(name=name):
                ps(r"""
$r=Confirm-EidolonArchive $env:TEST_SOURCE $env:TEST_SHA $env:TEST_HASH
Require-Rejection { Expand-EidolonArchive "$env:TEST_SOURCE\Eidolon-Win64.zip" $env:TEST_DEST $r }
""", **self.prepare(name))
                self.assertFalse(self.target.exists())
                self.assertFalse((self.path / "escape").exists())

    def test_slot_must_be_only_one(self):
        profile = "A" * 32
        save = self.path / "Utente" / "Saved" / "SaveGames"
        save.mkdir(parents=True)
        (save / f"EidolonQA_{profile}.sav").write_bytes(b"DATI DI PROVA")
        ps(r"""
$hash=Get-EidolonSlotHash "$env:TEST_DIR\Utente" ('A'*32) "$env:TEST_DIR\Prima"
if ($hash -cne (Get-EidolonHash "$env:TEST_DIR\Prima\EidolonQA_$('A'*32).sav")) { throw 'Copia diversa' }
Require-Rejection { Get-EidolonSlotHash "$env:TEST_DIR\Utente" ('B'*32) }
[IO.File]::WriteAllText("$env:TEST_DIR\Utente\Saved\SaveGames\Other.sav",'test')
Require-Rejection { Get-EidolonSlotHash "$env:TEST_DIR\Utente" ('A'*32) }
""", TEST_DIR=str(self.path))

    def test_missing_and_truncated_frames(self):
        folder = self.path / "Saved" / "Screenshots" / "Windows"
        folder.mkdir(parents=True)
        (folder / "test.png").write_bytes(bytes.fromhex("89504E470D0A1A0A") + bytes(60))
        ps(r"""
Require-Rejection { Confirm-EidolonFrames $env:TEST_DIR @('test') }
Require-Rejection { Confirm-EidolonFrames $env:TEST_DIR @('other') }
""", TEST_DIR=str(self.path))


if __name__ == "__main__":
    unittest.main()
