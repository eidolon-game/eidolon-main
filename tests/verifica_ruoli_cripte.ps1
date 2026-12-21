# Controllo dei ruoli delle prime Cripte sulla copia integrata.
param(
    [Parameter(Mandatory)][string]$Content,
    [string]$Base = (Split-Path $PSScriptRoot),
    [switch]$Completo
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
function Verifica-Condizione($ok, $motivo) {
    if (!$ok) { throw $motivo }
}
function Leggi-Testata($percorso, $classe, $scheletro) {
    $stream = [IO.File]::OpenRead($percorso)
    try {
        $buf = [byte[]]::new(65536)
        $n = $stream.Read($buf,0,$buf.Length)
    } finally { $stream.Dispose() }
    $testo = [Text.Encoding]::ASCII.GetString($buf,0,$n)
    Verifica-Condizione ([BitConverter]::ToString($buf,0,4) -eq 'C1-83-2A-9E') "Firma $percorso"
    Verifica-Condizione ($testo.Contains("/Script/Engine.$classe" + [char]0)) "Classe $percorso"
    Verifica-Condizione ($testo.Contains($scheletro + [char]0)) "Scheletro $percorso"
    if ($classe -eq 'AnimSequence') {
        $durata = [regex]::Match($testo,'SequenceLength\x00.{4}(\d+\.\d+)').Groups[1].Value
        Verifica-Condizione ([double]$durata -gt 0) "Durata $percorso"
        return [double]$durata
    }
}
function Trova-Attacco($clip, $indice, $tipo) {
    if ($tipo -in 'Imparabile','Onda' -and $clip.ContainsKey('Special')) { return 'Special' }
    $inizio = $indice + 2 * [int]($tipo -ne 'Normale')
    foreach ($i in 0..3) {
        $nome = $ordine[($inizio + $i) % 4]
        if ($clip.ContainsKey($nome)) { return $nome }
    }
    throw "Attacco assente per $tipo"
}
$rel = 'Source/LaGola/GolaFoe.cpp'
$modificato = [IO.File]::ReadAllText("$Base/$rel")
$inizio = $modificato.IndexOf('void AGolaFoe::PlayAnim(')
$play = $modificato.Substring($inizio,$modificato.IndexOf('/* (27 nov) ogni attacco') - $inizio)
foreach ($frammento in @(
    'Def.Fam == EGolaFam::Bestia && Act == TEXT("Jump") && !GfClipEsiste(this, TEXT("Jump"))',
    'GfClipEsiste(this, TEXT("Attack2")) ? TEXT("Attack2") : TEXT("Attack")',
    'if (StrikeIn <= 0.f) StrikeIn = 0.55f;',
    'FCString::Strcmp(MzClip, TEXT("Attack2")) == 0 ? 0.45f',
    'P.Replace(TEXT("_Run"), TEXT("_Walk"))',
    'if (!S->GetSkeleton() || S->GetPlayLength() <= 0.f || S->GetSkeleton() != GetMesh()->GetSkeletalMeshAsset()->GetSkeleton()) return;',
    'if (Act == TEXT("Death")) GetMesh()->Stop();',
    'bMzMorso ? TEXT("Morso") : *Act',
    '13.f / 30.f',
    'FMath::Max(0.1f, (bBoss ? 2.6f : 1.5f) - DeadT)',
    'FMath::Clamp(S->GetPlayLength() / MzTempoMorte, 1.f, 2.5f)'
)) { Verifica-Condizione ($play.Contains($frammento)) "Controllare $frammento" }
Verifica-Condizione ($play -match '(?s)#if WITH_EDITOR\s+S->WaitOnExistingCompression\(true\);[^\n]*\s+if \(!S->IsCompressedDataValid\(\)\) return;\s+#endif\s+GetMesh\(\)->PlayAnimation') 'Guardia compressione'
Verifica-Condizione ($modificato.Contains('DeadT > (bBoss ? 2.6f : 1.5f)') -and $modificato -match '(?s)F->PlayAnim\(TEXT\("Jump"\).{1,1100}?\}, 0\.55f, false\);') 'Tempi di gioco cambiati'
$tabella = $modificato.Substring($modificato.IndexOf('static FString CreatureFor(')).Split('// Una sola clip')[0]
$nomi = @{}
foreach ($m in [regex]::Matches($tabella,'\{TEXT\("([^"]+)"\),TEXT\("([^"]+)"\)\}')) { $nomi[$m.Groups[1].Value] = $m.Groups[2].Value }
$ordine = [regex]::Matches([regex]::Match($modificato,'MzN\[4\] = \{ [^}]+').Value,'TEXT\("(\w+)"\)') | ForEach-Object { $_.Groups[1].Value }
Verifica-Condizione ("$ordine" -eq 'Attack Attack1 Attack2 Attack3') 'Ordine attacchi'
Verifica-Condizione ((Trova-Attacco @{Attack=1} 1 'Pesante') -eq 'Attack') 'Ripiego circolare'
Verifica-Condizione ((Trova-Attacco @{Special=1;Attack=1} 0 'Onda') -eq 'Special') 'Priorita Special'
$presenti = 0
$assenti = 0
$tagli = 0
$balzi = 0
$conteggio = 0
$righe = [IO.File]::ReadAllLines("$Base/Source/LaGola/GolaGameMode.cpp")
for ($r=0; $r -lt $righe.Length; $r++) {
    $linea = $righe[$r]
    if ($linea -notmatch 'Mob\(TEXT\("([^"]+)"\), EGolaFam::(\w+), (\d+), (\d+),') { continue }
    $nome,$fam = $Matches[1],$Matches[2]
    if ([int]$Matches[3] -gt 10 -or [int]$Matches[4] -lt 1) { continue }
    $forme = @($nome)
    if ($linea -match 'Boss\(TEXT\("[^"]+"\), TEXT\("([^"]+)"\)') { $forme += $Matches[1] }
    $mosse = [regex]::Matches($linea,'Atk\(EGolaAtk::(\w+)')
    foreach ($forma in $forme) {
        $a = if ($nomi.ContainsKey($forma)) { $nomi[$forma] } else { $forma.Replace(' ','_').Replace("'","").Replace('-','_') }
        $dir = "LaGola/Nemici/$a"
        if (!(Test-Path "$Content/$dir/SK_$a.uasset")) { $dir = "LaGola/Creatures/$a" }
        $rif = "L$($r+1) | $forma | $a"
        if (!(Test-Path "$Content/$dir/SK_$a.uasset")) {
            "$rif | manca modello diretto | attacchi definiti $($mosse.Count)"
            $assenti++
            continue
        }
        $presenti++
        $sk = "/Game/$dir/SK_$($a)_Skeleton"
        Verifica-Condizione (Test-Path "$Content/$dir/SK_$($a)_Skeleton.uasset") "Manca $sk"
        Leggi-Testata "$Content/$dir/SK_$a.uasset" SkeletalMesh $sk
        $clip = @{}
        foreach ($u in Get-ChildItem "$Content/$dir" -Filter "A_$($a)_*.uasset") {
            $ruolo = $u.BaseName.Substring($a.Length + 3)
            if ($ruolo -notmatch '^(Idle|Walk|Run|Death|Attack[123]?|Special|Jump)$') { continue }
            $clip[$ruolo] = Leggi-Testata $u.FullName AnimSequence $sk
            $conteggio++
        }
        foreach ($ruolo in 'Idle','Walk','Run','Death','Attack','Attack2') {
            Verifica-Condizione ($clip.ContainsKey($ruolo)) "Manca $a $ruolo"
        }
        $scelte = for ($i=0; $i -lt $mosse.Count; $i++) {
            $tipo = $mosse[$i].Groups[1].Value
            "$tipo=$(Trova-Attacco $clip $i $tipo)"
        }
        $durate = foreach ($k in ($clip.Keys | Sort-Object)) { "$k=$($clip[$k])" }
        "$rif | $durate | $scelte"
        if ($fam -eq 'Bestia' -and !$clip.ContainsKey('Jump')) {
            $balzi++
            $contatto = $clip.Attack2 * 0.45
            $rate = [Math]::Clamp([double]($contatto/0.55),0.35,2.5)
            Verifica-Condizione ([Math]::Abs($contatto/$rate - 0.55) -lt 0.001) "Balzo $a"
            "  Jump assente -> Attack2 | velocita $([Math]::Round($rate,4)) | contatto teorico 0.55 s"
        }
        if ($clip.Death -gt 1.5) { $tagli++ }
        foreach ($limite in 1.5,2.6) {
            foreach ($ritardo in 0,0.2) {
                $resto = [Math]::Max(0.1, $limite-$ritardo)
                $rate = [Math]::Clamp([double]($clip.Death/$resto),1.0,2.5)
                Verifica-Condizione ($clip.Death/$rate -le $resto + 0.0001) "Morte $a"
            }
        }
    }
}
$dir = 'Eidolon/Vivi/Mimic'
foreach ($tipo in 'SK_Mimic','A_Mimic_Morso') {
    $classe = if ($tipo -eq 'SK_Mimic') { 'SkeletalMesh' } else { 'AnimSequence' }
    $durata = Leggi-Testata "$Content/$dir/$tipo.uasset" $classe "/Game/$dir/Mimic_Skeleton"
}
"Mimic | Morso=$durata | nessun ciclo, arresto alla morte"
Verifica-Condizione ($presenti + $assenti -eq 18 -and $presenti -ge 6) 'Inventario dei nemici cambiato'
"OK controlli statici | $presenti modelli diretti | $conteggio clip + Morso | $balzi balzi senza Jump | $tagli morti oltre 1.5 s | $assenti forme senza modello diretto"
if ($Completo -and $assenti) { throw "Copertura incompleta per $assenti forme" }
