# Riuso dei modelli e compilazione incrementale

Verifica in sola lettura per il [ticket #204](https://github.com/eidolon-game/eidolon-main/issues/204). Responsabile delle misure Windows, team Brendon. Simone integra dopo revisione. Per effettuare il controllo basta Python 3 con la libreria standard e gli otto GLB pubblici della base `adb3f4ba07edd885ff24a4c2e19faa42d2294117`.

## Ripetere la misura

Dalla radice del checkout eseguire i due comandi seguenti. I test sintetici usano una cartella temporanea. Sull’host Windows indicare prima una cartella temporanea autorizzata su D.

```powershell
python -B -I -S tests/test_qa_win64_riuso_kit.py -v
python -B -I -S scripts/qa_win64/riuso_kit.py
```

Per confrontare una ripresa di compilazione su Windows, aggiungere al secondo comando `--prima <azioni.json iniziale> --dopo <azioni.json successivo>`. Le due esportazioni di UnrealBuildTool devono riguardare lo stesso checkout, revisione, target e configurazione in due cartelle di esecuzione distinte. Nella prima cartella conservare le ricevute `PassoN.process.json` corrispondenti agli ID originari. Per individuare le intestazioni più incluse si può indicare anche solo `--dipendenze <cartella del modulo Eidolon>`, con i file `*.dep.json` prodotti da MSVC nel giro interessato. Usare una directory pulita da compilazioni estranee.

## Cosa viene misurato

| Prova | Risultato sul riferimento | Utilizzo |
| --- | --- | --- |
| Otto GLB di Prima Discesa | 62 immagini incorporate, 23 sequenze di byte distinte | Individuare i dati comuni prima di produrre varianti |
| Archivio in RAM senza compressione | 48.318.464 byte originali, 36.012.458 inclusi indice e metadati | 12.306.006 byte in meno, 25,469% sul campione. Tutti gli originali ricostruiti byte per byte |
| Facciate sintetiche su due file | 6 moduli, 30 facciate differenti, 240 posizioni | Sostituire una finestra lascia 29 facciate invariate. Una revisione del modello di finestra singola interessa invece 85 posizioni su 30 facciate |
| Ripresa dell’Editor su Windows in [#92](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7959189636) | 180 azioni iniziali, 170 nel piano successivo, 10 assenti con ricevuta positiva nel primo giro | Queste 10 azioni erano durate 168,487 secondi in serie, di cui 119,043 per l’intestazione precompilata |
| Inclusioni C++ dello stesso giro | 90 unità del modulo. 41 includono `EidolonArenaEnemy.h`, 40 `EidolonCharacter.h` e 40 `EidolonProbeMotion.h` | Le dipendenze si sovrappongono. Individuare modifiche circoscritte prima di cambiare interfacce comuni |

Il riscontro dei due piani proviene dal candidato locale di #92 a `4bdeba63709d7b52081ec76d3ef17914f84208bc`. L’esportazione UBT è terminata con codice 6 in chiusura. Le singole azioni MSVC e i metadati sono stati verificati separatamente. La misura riguarda i tempi del primo giro. Per quantificare il guadagno servono prove ripetute con e senza riuso a condizioni equivalenti.

## Come usare il risultato

1. Prima di importare un modello, controllare impronta, licenza e impostazioni. Per condividere una texture verificare anche spazio colore, compressione, normal map e uso del canale alpha. Il controllo GLB confronta solo i byte incorporati. Non sostituisce file sorgente e non scrive un pacchetto da distribuire.
2. Far riferimento a moduli statici e materiali comuni dove compatibili. Tenere separata la parte mobile delle porte e gli oggetti interattivi. La griglia da 3 × 3,2 metri serve per l’esempio di dati. Non certifica collisioni, resa visiva, consumi video o tempi di disegno.
3. Per una regolazione frequente preferire, quando possibile, dati di gioco o una sola unità di implementazione. Far decidere le ricompilazioni a UnrealBuildTool. Mantenere separati Editor, Gioco e confezionamento pulito. Per un confronto misurare stesso target, stessa modifica, tempi totali e memoria libera separando cache fredda e calda.
4. Per il confronto delle azioni il controllo usa i prodotti, le versioni e i comandi comuni indipendentemente dagli ID rinumerati. Gli argomenti di scrittura dei metadati possono variare tra sessioni. Legge i comandi come testo e non li esegue. Ricevute mancanti, fallite o interrotte restano fuori dai secondi conteggiati. L’analisi non convalida i binari e non autorizza mai a saltare operazioni di build.

L’impronta SHA-256 dell’archivio di misura è `7232dce903fab8f54e5334e93602c928a83ee996468652dd26130a7d454a7cda`. Se cambia il campione pubblico, rivedere il manifesto, la misura e il test di riferimento nello stesso ticket prima di aggiornare le attese.
