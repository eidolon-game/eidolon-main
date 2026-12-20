# Le tre righe sono emesse di seguito nella stessa chiamata e sul game thread.
function Get-StatoRipresaFinale {
    param([string[]]$Righe,[int]$Turno)
    $finale="\[ARCHIVIO_FINALE\] salvato=LaGola_QA_$Turno byte=([1-9]\d*)$"
    if (@($Righe -match '\[ARCHIVIO_FINALE\]').Count -ne 1 -or
        @($Righe -match '\[RIPRESA\]').Count -ne 1) {throw 'Scrittura finale assente o ambigua'}
    for ($i=0; $i -lt $Righe.Count-2; $i++) {
        if ($Righe[$i] -notmatch $finale) {continue}
        $byte=$Matches[1]
        if ($Righe[$i+1] -notmatch "\[ARCHIVIO_TEST\] salvato=LaGola_QA_$Turno byte=$byte$") {break}
        if ($Righe[$i+2] -notmatch "\[RIPRESA\] id=$Turno scrittura (monete=\d+ livello=\d+ profondo=\d+ checkpoint=\d+)$") {break}
        return $Matches[1]
    }
    throw 'Conferma finale e stato di chiusura incoerenti'
}

function Test-RipresaInLettura {
    param([string[]]$Righe,[int]$Turno,[string]$Stato)
    if ($Righe -match '\[ARCHIVIO_(TEST|FINALE)\]') {throw 'Riscrittura in sessione di sola lettura'}
    if (@($Righe -match '\[RIPRESA\]').Count -ne 1 -or
        @($Righe -match "\[RIPRESA\] id=$Turno letto=1 $([regex]::Escape($Stato)) verifica=1$").Count -ne 1) {
        throw 'Stato alla ripresa diverso dalla chiusura'
    }
}
