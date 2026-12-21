# PowerShell 7. Prove strutturali e matrice su pacchetti simulati, senza Unreal.
param([string]$Foe = "$PSScriptRoot/../Source/LaGola/GolaFoe.cpp")
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
function Verifica-Condizione($ok, $motivo) {
    if (!$ok) { throw "KO $motivo" }
}
function Leggi-Fonte($file) {
    return [IO.File]::ReadAllText("$PSScriptRoot/../Source/LaGola/$file")
}
function Verifica-Ordine([string]$s,[string[]]$frammenti) {
    $pos = 0
    foreach ($t in $frammenti) {
        $indice = $s.IndexOf($t,$pos,[StringComparison]::Ordinal)
        Verifica-Condizione ($indice -ge 0) "ordine o presenza di $t"
        $pos = $indice + $t.Length
    }
}
function Estrai-Tabella([string]$s) {
    $tabella = @{}
    foreach ($m in [regex]::Matches($s,'\{TEXT\("([^"]+)"\),TEXT\("([^"]+)"\)\}')) {
        $tabella[$m.Groups[1].Value] = $m.Groups[2].Value
    }
    foreach ($m in [regex]::Matches($s,'if \(Name == TEXT\("([^"]+)"\)\) return TEXT\("([^"]+)"\)')) {
        $tabella[$m.Groups[1].Value] = $m.Groups[2].Value
    }
    return $tabella
}
$cpp = [IO.File]::ReadAllText($Foe)
$gm = Leggi-Fonte GolaGameMode.cpp
$fin = Leggi-Fonte GolaFinale.cpp
$stat = Estrai-Tabella $cpp.Substring($cpp.IndexOf('static UStaticMesh* MeshFor'), $cpp.IndexOf('static FString CreatureFor') - $cpp.IndexOf('static UStaticMesh* MeshFor'))
$nomi = Estrai-Tabella $cpp.Substring($cpp.IndexOf('static FString CreatureFor'))
$riserva = @{}
foreach ($m in [regex]::Matches($cpp,'Modello == TEXT\("(\w+)"\) \|\| Modello == TEXT\("(\w+)"\)\) return TEXT\("(\w+)"\)')) {
    $riserva[$m.Groups[1].Value] = $riserva[$m.Groups[2].Value] = $m.Groups[3].Value
}
Verifica-Condizione ($riserva.Count -eq 4 -and $nomi['Servo di Abel'] -eq 'Cittadino_3' -and !$riserva.ContainsKey('Cittadino_3')) 'perimetro'
Verifica-Ordine $cpp @('if (GfBaseCamazotzBakunawa(CreatureAsset) && !GfClipEsiste(this, *Act))',
    'Act == TEXT("Command")','GfClipEsiste(this, TEXT("Roar"))) MzClip = TEXT("Roar")','else return;',
    'Act == TEXT("Hurt")) MzClip = TEXT("Hit")','Act == TEXT("Attack") || Act == TEXT("Attack2")',
    'GfClipEsiste(this, TEXT("Attack1")) ? TEXT("Attack1") : (Act == TEXT("Attack") ? TEXT("Attack2") : TEXT("Attack"))',
    '*CreatureRoot, *CreatureAsset, *CreatureAsset, MzClip, *CreatureAsset, MzClip',
    'InArrivo.Contains(P)', 'P.Replace(TEXT("_Run"), TEXT("_Walk"))',
    'S->GetSkeleton() != GetMesh()->GetSkeletalMeshAsset()->GetSkeleton()', '#if WITH_EDITOR',
    'S->WaitOnExistingCompression(true);', 'if (!S->IsCompressedDataValid()) return;', '#endif',
    'GetMesh()->PlayAnimation(S, bLoop && !bMzMorso); CurAnim = Act;', 'FCString::Strcmp(MzClip, TEXT("Attack2"))',
    'static const TCHAR* GfClipAttacco','EGolaAtk::Imparabile','EGolaAtk::Onda',
    'if (bGrande && GfClipEsiste(F, TEXT("Special"))) return TEXT("Special");',
    'if (bGrande && GfBaseCamazotzBakunawa(F->CreatureAsset) && GfClipEsiste(F, TEXT("Attack2"))) return TEXT("Attack2");',
    'bHeavy ? 2 : 0','(MzS + FMath::Max(0, Atk) + i) % 4','PlayAnim(GfClipAttacco(this, CurAtk, bHeavy)')
Verifica-Ordine $cpp @('void AGolaFoe::Build()', 'CreatureFor(BossName.IsEmpty() ? Def.Name : (bEvolved ? BossName : Def.Name))',
    '/Game/LaGola/Nemici/%s/SK_%s.SK_%s','CreatureRoot = TEXT("/Game/LaGola/Nemici")',
    'CreatureRoot = TEXT("/Game/LaGola/Creatures")','/Game/LaGola/Creatures/%s/SK_%s.SK_%s',
    'else SKf = LoadSK(CreatureAsset);','if (!SKf)', 'MzBase = GfBaseCamazotzBakunawa(CreatureAsset)',
    'MzRiserva = MzBase ? FString(MzBase) : CreatureFor(Def.Name)',
    'if (CreatureAsset != MzRiserva) { CreatureAsset = MzRiserva; SKf = LoadSK(CreatureAsset); }',
    'GetMesh()->SetSkeletalMesh(SK)', 'PlayAnim(TEXT("Idle"), true)', 'if (!bRigged && !bRattoVero)',
    'MzBase = GfBaseCamazotzBakunawa(CreatureAsset)','MzNomeStatico = MzBase ? FString(MzBase)', 'MeshFor(MzNomeStatico)',
    'void AGolaFoe::Evolve(', 'bEvolved = true; BossName = B.EvolvedName', 'Def.Attacks.Add(A)', 'Build();', 'PlayAnim(TEXT("Command")')
Verifica-Ordine $fin @('A->BossName = TEXT("Abel, la voce nel buio")','Onda.Kind = EGolaAtk::Onda',
    'bUltimo ? TEXT("Abel, l''Ultimo Pugnale") : TEXT("Abel, Signore dello Xilabà")','M.Name = TEXT("Abel")','F->InitBoss(B, 101)')
"OK struttura C++ e fonti"

# Nomi, ripieghi e ordine delle clip ricavati dal C++. I pacchetti sono simulati.
$ordine = [regex]::Matches([regex]::Match($cpp,'MzN\[4\] = \{ [^}]+').Value,'TEXT\("(\w+)"\)') | ForEach-Object {$_.Groups[1].Value}
Verifica-Condizione ("$ordine" -eq 'Attack Attack1 Attack2 Attack3') 'ordine delle varianti'
function Risolvi-Modello($nome, [string[]]$presenti) {
    $id = $nomi[$nome]
    $fam = $riserva[$id]
    foreach ($candidato in @($id,$fam) | Select-Object -Unique) {
        foreach ($root in 'Nemici','Creatures') {
            if ("$root/$candidato" -cin $presenti) { return "$root/$candidato" }
        }
    }
    if ("Meshes/SM_$($stat[$fam])" -cin $presenti) { return "Meshes/SM_$($stat[$fam])" }
    return 'geometria'
}
function Risolvi-Colpo($tipo,$i,$clip) {
    if ($tipo -in 'Imparabile','Onda') {
        if ('Special' -cin $clip) { return 'Special' }
        if ('Attack2' -cin $clip) { return 'Attack2' }
    }
    $offset = $i + 2 * [int]($tipo -ne 'Normale')
    foreach ($k in 0..3) {
        $id = $ordine[($offset+$k)%4]
        if ($id -cin $clip) { return $id }
    }
    throw "Nessun attacco per $tipo"
}
$minime = 'Idle','Walk','Run','Attack','Attack2','Hurt','Death'
$forme = @(
    @('Bakunawa','Bakunawa','Bakunawa'), @('Bakunawa Mangialune','Bakunawa_Mangialune','Bakunawa'),
    @('Mangialune','Bakunawa_Mangialune','Bakunawa'), @('Camazotz','Camazotz','Camazotz'),
    @('Camazotz di Xibalba','Camazotz_di_Xibalba','Camazotz'), @('Abel','Camazotz_di_Xibalba','Camazotz'),
    @('Abel, Signore dello Xilabà','Camazotz_di_Xibalba','Camazotz'),
    @('Abel, la voce nel buio','Camazotz_di_Xibalba','Camazotz'),
    @("Abel, l'Ultimo Pugnale",'Camazotz_di_Xibalba','Camazotz')
)
foreach ($riga in $forme) {
    $nome,$id,$fam = $riga
    Verifica-Condizione ($nomi[$nome] -ceq $id -and $riserva[$id] -ceq $fam) "identita $nome"
    $diretto = Risolvi-Modello $nome @("Creatures/$id","Creatures/$fam")
    $fallback = Risolvi-Modello $nome @("Creatures/$fam")
    Verifica-Condizione ($diretto -ceq "Creatures/$id" -and $fallback -ceq "Creatures/$fam") "diretto e riserva $nome"
    Verifica-Condizione ((Risolvi-Modello $nome @("Creatures/$id","Nemici/$id")) -ceq "Nemici/$id") "priorita $nome"
    Verifica-Condizione ((Risolvi-Modello $nome @("Meshes/SM_$fam")) -ceq "Meshes/SM_$fam") "statico $nome"
    Verifica-Condizione ((Risolvi-Modello $nome @()) -ceq 'geometria') "senza pacchetti $nome"
    "$nome | $diretto | base $fallback | SM_$fam | geometria"
}
foreach ($nome in 'Camazotz','Bakunawa','Abel') {
    if ($nome -eq 'Abel') {
        $blocco = $fin.Substring($fin.IndexOf('M.Attacks = { FinAtk'), $fin.IndexOf('B.EvolvedAttacks = M.Attacks')-$fin.IndexOf('M.Attacks = { FinAtk'))
        $attesi = 'Attack Attack Attack Attack2 Attack2'
    } else {
        $blocco = [regex]::Match($gm,'Boss\(TEXT\("' + $nome + '"\).*').Value
        $attesi = 'Attack2 Attack Attack2'
    }
    $tipi = @([regex]::Matches($blocco,'Atk\(EGolaAtk::(\w+)') | ForEach-Object {$_.Groups[1].Value})
    if ($nome -eq 'Abel') { $tipi += 'Onda' }
    $clip = for ($j=0; $j -lt $tipi.Count; $j++) { Risolvi-Colpo $tipi[$j] $j $minime }
    Verifica-Condizione ("$clip" -ceq $attesi) "$nome $tipi -> $clip"
    "$nome | $tipi -> $clip"
}
Verifica-Condizione ((Risolvi-Colpo 'Onda' 0 ($minime + 'Special')) -ceq 'Special') 'priorita Special'
Verifica-Condizione ((Risolvi-Colpo 'Imparabile' 2 @('Attack1')) -ceq 'Attack1') 'ripiego Attack1'
"OK 9 nomi, 45 casi di modello, attacchi del catalogo, Special e Attack1. Prova statica senza caricare asset."
