$ErrorActionPreference='Stop'
. "$PSScriptRoot/../Tools/riscontro_ripresa.ps1"
function Assert-Rifiutato([scriptblock]$Azione) {
    try { & $Azione } catch { return }
    throw 'Prova negativa accettata'
}
$dati='monete=4 livello=1 profondo=1 checkpoint=1'
$prima=@('Log [ARCHIVIO_TEST] salvato=LaGola_QA_7 byte=29',
         'Log [ARCHIVIO_FINALE] salvato=LaGola_QA_7 byte=53',
         'Log [ARCHIVIO_TEST] salvato=LaGola_QA_7 byte=53',
         "Log [RIPRESA] id=7 scrittura $dati")
$lettura="Log [RIPRESA] id=7 letto=1 $dati verifica=1"
$stato=Get-StatoRipresaFinale $prima 7
if ($stato -cne $dati) {throw 'Impossibile leggere lo stato'}
Test-RipresaInLettura @($lettura) 7 $stato
Assert-Rifiutato {Get-StatoRipresaFinale $prima[0,3] 7}
Assert-Rifiutato {Get-StatoRipresaFinale $prima[0,1,3] 7}
Assert-Rifiutato {Get-StatoRipresaFinale $prima[0,1,0,3] 7}
Assert-Rifiutato {Get-StatoRipresaFinale $prima 8}
Assert-Rifiutato {Get-StatoRipresaFinale ($prima+$prima) 7}
Assert-Rifiutato {Test-RipresaInLettura @($lettura,$prima[0]) 7 $stato}
Assert-Rifiutato {Test-RipresaInLettura @($lettura,$lettura) 7 $stato}
foreach ($campo in 'monete','livello','profondo','checkpoint') {
    Assert-Rifiutato { Test-RipresaInLettura @($lettura.Replace("$campo=","$campo=9")) 7 $stato }
}
'PASS 2 positivi, 11 negativi'
