# Prima Discesa · Un incontro nelle Catacombe

[Accordo #91](https://github.com/eidolon-game/eidolon-main/issues/91) · [Gameplay S1 #100](https://github.com/eidolon-game/eidolon-main/issues/100) · [Collaudo Windows #92](https://github.com/eidolon-game/eidolon-main/issues/92)

Questa prova Development usa la sala esistente di `AbyssFloor001`. Il percorso di campagna da Valdris mantiene i due Striscianti, l’anomalia e il ritorno. Il minuto usa stato volatile e un profilo nuovo. Il gioco rifiuta l’incontro con un profilo mancante, malformato o già occupato. Nel percorso Minuto le funzioni di lettura e scrittura della campagna ricevono uno slot vuoto. La verifica di esistenza del profilo resta attiva.

## Prova manuale per il team Windows

Usare una copia di collaudo pulita al commit da verificare. Richiede UE 5.9.0, moduli Development ricompilati, mappe preparate con il rig dello Strisciante e dipendenze autorizzate di Kael sullo stesso scheletro. Seguire il [README](../../README.md#preparazione-locale) e i controlli Windows. Chiudere le altre sessioni. Per una partita manuale con audio eseguire dalla radice in PowerShell.

```powershell
& .\Tools\prima_discesa.ps1 -Verifica
if (-not $?) { throw 'Verifica della campagna fallita' }
$profilo = [guid]::NewGuid().ToString('N')
$progetto = (Resolve-Path .\LaGola.uproject).Path
& 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' $progetto '/Game/Eidolon/Maps/AbyssFloor001' -game -EidolonAuthoredCampaign -EidolonSmokeLog "-EidolonSmokeProfile=$profilo" -EidolonQA=Minuto -EidolonMeasure -windowed -log
```

Il comando presuppone che la copia Windows sia pronta. Registrare SHA, build, profilo, lingua e tipo di input. Tenere privati i file locali. Riprendere dalla camera di gioco, senza aiuto di visibilità, per almeno 60 secondi continui dall’ingresso all’uscita. Il tempo è un criterio di collaudo. Il cancello si apre per la sconfitta dello Strisciante anche se una partita è più breve.

1. Partire da (100, 500) verso +X. Controllare Kael e l’arretramento della camera. Avanzare, premere Spazio / A, atterrare, schivare con Q / B e passare per (500, 500). Durante il salto osservare soffitto, collisione e recupero del controllo.
2. Fermarsi entro 40 cm da (1100, 500). Seguire il [confronto in movimento](../studio/production/handoff/00-prova-movimento.md) di 15 s. Usare lo stick per dosare il passo. Restare fermi 3 s, accelerare fino a 87,2 cm/s in 2 s, camminare fino al secondo 9, svoltare a destra di 90° in 3 s e frenare nel secondo successivo. Fermarsi fino al secondo 15. Il punto (1500, 500) deve essere libero anche durante il passaggio di Kael. Il gioco richiede tempo, avanzamento di almeno 42 cm verso +X e arresto a terra. La traiettoria precisa, gli appoggi, il peso e i materiali richiedono prove separate.
3. Dopo `ready`, osservare la sala e posizionarsi per il combattimento. Premere E / X da fermi a più di 92 cm dal centro della comparsa. Se la collisione impedisce la comparsa, sgombrare il punto e ripetere l’interazione. Non deve apparire una seconda creatura.
4. Affrontare lo Strisciante con attacco leggero (mouse sinistro / RB), pesante (mouse destro / RT), parata (F / LB) e schivata. Verificare che il preavviso preceda il morso e che una schivata riuscita eviti il danno. Controllare la leggibilità della gola e le transizioni in video. Le nuove sorgenti [S2](https://github.com/eidolon-game/eidolon-main/issues/101) e [S3](https://github.com/eidolon-game/eidolon-main/issues/102) richiedono import e collegamento separati.
5. Attraversare il varco aperto passando per (2000, 500) fino a X ≥ 2055 cm, poi tornare indietro e riattraversarlo. Atteso un solo evento di uscita. R / Y riapre la sala dall’inizio anche dopo una sconfitta. Nessun aggiornamento del salvataggio, viaggio automatico o credito missione.

## Riscontro del driver

Il prefisso è `EIDOLON_MINUTE event=<nome> t=<secondi> x=<cm> y=<cm> id=<attore>`. Il tempo parte dall’ingresso a terra. L’ID di `spawn` e `defeat` deve coincidere. Gli altri ID appartengono al giocatore. Controllare `entry`, `jump`, `land`, `dodge`, `checkpoint`, `movement`, `ready`, `spawn`, `defeat`, `exit`. Il passaggio sul checkpoint può cadere prima o durante la schivata. Un salto di posizione o un campione di oltre mezzo secondo durante il confronto produce `movement_reset`. Tornare al segno e ripetere. Con `rejected` controllare profilo, stato iniziale e modello della creatura.

Nel [driver #99](https://github.com/eidolon-game/eidolon-main/pull/99) attendere la fine del confronto, inviare E / X dopo `PD_WAIT_ENCOUNTER` e ripetere a intervalli se il gioco non è ancora pronto. Interrompere i tentativi alla prima comparsa. Il driver governa solo gli input. Confrontare `PD_ENEMY`, `PD_DEFEAT`, `PD_GATE` con i marcatori del gioco. Controllare l'assenza di scritture e di file di salvataggio del profilo. La modalità `Movimento` resta senza nemici. Una cattura con `-NoSound` non verifica l’ascolto.

## Prove senza Unreal

Dalla radice su Linux, con Python 3 e un compilatore C++17.

```sh
set -eu
prove=$(mktemp -d)
c++ -std=c++17 -Wall -Wextra -Werror -pedantic tests/first_descent_minute.cpp -o "$prove/minuto"
"$prove/minuto"
python3 -B tests/test_first_descent_minute.py -v
python3 -B -m unittest discover -s tests -p 'test_first_descent*.py'
python3 -B tests/canone.py
python3 -B tests/riscontro_innesti.py
```

Il primo test campiona le regole a 30, 60 e 120 Hz. Il secondo compila il metodo di aggiornamento e la scelta dello slot con servizi simulati e controlla i collegamenti nei sorgenti. Nessuna di queste prove compila il modulo UE o verifica il pacchetto Windows.
