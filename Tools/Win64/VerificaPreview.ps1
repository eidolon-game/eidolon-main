#requires -Version 7.2
<#
    Estrai verifica SHA-256 e contenuto dell'archivio locale e crea una
    directory NUOVA fuori dai checkout. Non esegue alcun file estratto.
    Prova ricontrolla i byte, poi avvia direttamente l'eseguibile Development
    estratto, senza Editor. Richiede la directory delle prove, B2, B3 e Python.
    Con -Riprendi <directory QA> apre un nuovo processo con lo stesso slot.
    Le prove usano solo profili separati e non scrivono dentro la preview.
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
    [Parameter(Mandatory)][string]$Confezione,
    [Parameter(Mandatory)][string]$Sha,
    [Parameter(Mandatory)][string]$ZipSha256,
    [Parameter(Mandatory)][string]$Estrazione,
    [Parameter(Mandatory)][ValidateSet('Estrai','Verifica','Prova')][string]$Azione,
    [string]$Prove,[string]$B2,[string]$B3,[string]$Python,
    [ValidateSet('Gilda','Noah','Rientro','Movimento','Minuto')][string]$Percorso='Noah',
    [string]$Riprendi,[switch]$Serie,[switch]$Gamepad,[switch]$Rilievi,[switch]$MixLocale
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. "$PSScriptRoot\Sessione.ps1"

$source = Resolve-EidolonPath $Confezione
$dest = Resolve-EidolonPath $Estrazione
Assert-EidolonSeparate $source $dest
Assert-EidolonExternal $dest
if ($Azione -ne 'Prova' -and ($Serie -or $Riprendi -or $Gamepad -or $Rilievi -or $MixLocale)) { throw 'Opzioni riservate alla partita' }
if ($MixLocale -and $Percorso -cne 'Minuto') { throw 'Il mix locale richiede Minuto' }
if ($Rilievi -and $Percorso -notin 'Minuto','Movimento') { throw 'I rilievi richiedono Minuto o Movimento' }
if ($Azione -eq 'Prova') {
    $out = Resolve-EidolonPath $Prove
    Assert-EidolonSeparate $source $out
    Assert-EidolonSeparate $dest $out
    Assert-EidolonExternal $out
    if (!(Test-Path -LiteralPath (Resolve-EidolonPath $Python) -PathType Leaf)) { throw 'Interprete non disponibile' }
}
Invoke-EidolonExclusive {
    $receipt = Confirm-EidolonArchive $source $Sha $ZipSha256
    if ($Azione -eq 'Estrai') {
        $index = Expand-EidolonArchive "$source\Eidolon-Win64.zip" $dest $receipt
    } else {
        $index = Confirm-EidolonExtract $dest $receipt
    }
    Write-Host "Win64, $($index.Count) file corrispondenti. SHA $Sha, archivio $ZipSha256"
    if ($Azione -ne 'Prova') { return }
    Invoke-EidolonPlay -Root $dest -Sha $Sha -Out $out -Route $Percorso -Risorse $B2 -Ripresa $B3 -Python $Python -Continue $Riprendi -Digest $ZipSha256 -Serie:$Serie -Gamepad:$Gamepad -Rilievi:$Rilievi -MixLocale:$MixLocale
    $null = Confirm-EidolonExtract $dest $receipt
}
