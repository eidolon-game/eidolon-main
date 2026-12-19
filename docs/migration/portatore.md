# Il Portatore e la grafica di Soglia

L'ambito di questo ciclo è La Gola a Soglia e nei 100 piani. Per gli ambienti si usa Cenere. Le altre quattro direzioni artistiche rimangono archiviate. Le sei specie giocabili e i cinque profili per specie del Portatore restano selezionabili.

## Ripristino del creatore

Partire dal progetto già ripristinato come descritto nel [README](../../README.md), con lo scheletro originale del giocatore. Serve la cartella di produzione privata Soglia_3D/Protagonista. Conservare FBX, Corna, Gioielli, Inventario.json e Dati/Tessuti.js con i percorsi originali. I ritratti e i GLB in posa fissa sono riferimenti. In gioco corpo, vesti e capelli sono animati. Non pubblicare file riservati nel repository.

Su Windows eseguire le operazioni in sequenza con Unreal chiuso. L'importatore usa la copia corrente del progetto. Per una prima installazione la destinazione Content/LaGola/Protagonista deve essere vuota. Una ripetizione riusa le mesh e le texture esistenti e aggiorna i materiali generati. Per una revisione delle sorgenti usare una nuova copia di collaudo.

```powershell
.\Tools\compila.ps1 -Paralleli 2
.\Tools\importa_portatore.ps1 -Originali 'D:\EidolonBuild\Soglia_3D\Protagonista'
.\Tools\prova_leggera.ps1 -Modo '-provaatelier' -RHI '-dx12' -Extra '-GolaLeggera -RenderOffscreen -novideo' -Log 'prova_atelier.log'
```

Se il PC ha poco margine, aggiungere `-MemoriaRidotta` alla prova precedente oppure avviare [GIOCA_PORTATORE_RIDOTTO.bat](../../GIOCA_PORTATORE_RIDOTTO.bat), equivalente a `.\Tools\gioca_leggero.ps1 -Atelier -MemoriaRidotta`. Questa opzione usa due core, limita il budget delle texture a 128 MB e carica texture meno dettagliate. Senza l'opzione restano tre core e 192 MB. Il limite di arresto della prova automatica resta invariato.

Per una sessione interattiva usare il percorso Nuova partita oppure [GIOCA_PORTATORE.bat](../../GIOCA_PORTATORE.bat), equivalente a `.\Tools\gioca_leggero.ps1 -Atelier`. Il collegamento diretto del creatore usa lo slot di prova. Il comando automatico apre i 30 profili e controlla la serializzazione in memoria. I log contengono il marcatore `[PROVA_ATELIER]` e gli scatti sono nella cartella Saved/Foto. Controllare anche in movimento il contatto fra vesti, fibbia e accessori, in particolare agli estremi dei cursori. Le cinque cinture si adattano alla sezione del vestito nell'editor. Fuori dall'editor il codice usa una stima del girovita.

| Comando | Funzione |
|---|---|
| Q / E o dorsali | Cambia scheda |
| Frecce o croce | Seleziona un campo e modifica il valore |
| Maiusc o grilletto sinistro | Regolazione fine |
| Z / C o levetta destra | Ruota |
| V o clic della levetta destra | Alterna figura e volto |
| F / R | Ripristina profilo o genera una proposta |
| Invio o A | Seleziona la conferma e poi entra in partita |

## Esito e limiti del collaudo

Nella prova leggera da Unreal con Cenere, i 30 profili hanno superato la verifica delle parti, dei pesi di deformazione e del salvataggio in memoria. Dopo la conferma il gioco ha raggiunto Soglia e il piano 1. In questa generazione sono state registrate 800 istanze di arredo su 800 richieste. La misurazione del processo ha riportato un picco di 3.073 MiB. Si tratta di una prova breve, senza audio e fuori schermo. La memoria di una partita interattiva può variare.

Al secondo avvio con la cache pronta le vesti erano colorate già nel primo scatto. La combinazione delle stanze era diversa e il piano 1 aveva 759 istanze su 759 richieste. Durante la compilazione dei materiali del corpo o delle vesti il creatore mostra un avviso nel riquadro di anteprima e lascia i comandi disponibili. Il controllo automatico dei ritratti attende fino a due minuti per la compilazione prima di segnalare un errore.

### Ripristino delle stele

Dopo aver verificato le impronte del lotto originale, lavorare nella copia di gioco a motore chiuso. Conservare il lotto intatto nel deposito privato. Se il gruppo Oggetti è già stato importato con la procedura precedente, copiare la cartella `Content/Eidolon/Oggetti/Sale_nero` in un backup locale separato. Eseguire `.\Tools\importa_arte.ps1 -Gruppi Oggetti`. Per una nuova importazione l'operazione fa già parte della preparazione del gruppo.

L'importatore abilita l'uso delle istanze sulle stele, controlla il materiale di ogni sezione e riusa i modelli presenti. Nel lotto provato cambiano le impronte dei tre materiali Laiton2, Fer2 e Flamme. La geometria e le quattro texture restano identiche. Il log deve riportare `Sale_nero ISM verificato per 3 slot`.

Per `-provaatelier` lo script verifica anche le due destinazioni, le istanze effettivamente create, l'assenza degli avvisi di ripiego delle stele e nove nuovi scatti. Guardare le immagini per giudicare la resa. Il collaudo non copre il caricamento da disco dopo il riavvio né la percorrenza di tutti i piani con questo personaggio.

Per riparare gli abbinamenti fra mesh già importate e materiali già generati, eseguire `Tools/importa_portatore.ps1` con `-Originali` e `-Ricollega`. La procedura controlla anche i riferimenti nei pacchetti salvati.

## Scambio degli asset con Simo

Usare la [discussione di coordinamento](https://github.com/eidolon-game/eidolon-main/issues/4#issuecomment-7865595520) e gli allegati di una release di consegna dedicata nel solo eidolon-main. Il repository è pubblico. Pubblicare soltanto asset autorizzati alla diffusione. Per materiale riservato controllare i diritti di tutti i collaboratori con accesso alla bozza e lasciare la consegna in bozza. In caso di dubbio trattenere i file alla fonte. Non inserire nella discussione pubblica informazioni riservate, percorsi locali o credenziali.

1. Il mittente conserva gli originali. Per ogni lotto indica versione, ID numerico dell'allegato GitHub, nome, elenco, provenienza, permessi, numero esatto di byte e SHA-256 dello ZIP. Usare ZIP stored o deflate sotto 2 GiB e dividere i lotti più grandi. Non inviare più stili dello stesso elemento.
2. Il ricevente confronta i metadati con la consegna e scarica l'ID concordato con il comando seguente. Per bozze autorizzate il programma supporta la variabile d'ambiente GH_TOKEN, se già configurata con accesso di lettura. Non passare credenziali sulla riga di comando. Se lo ZIP è già su D si può usare `Tools/ricevi_grafica.py` con il percorso come primo argomento e le stesse opzioni.
3. Il deposito contiene una sottocartella per impronta con pacchetto.zip e ricevuta numerata. Il controllo legge i contenuti in streaming senza estrarli né eseguirli. Verifica impronta e dimensione dell'archivio, CRC, percorsi e duplicati e calcola le impronte dei singoli file. Controllare l'elenco rispetto alle opere richieste e verificare la copia prima di confermare. Un archivio integro richiede comunque l'esame della provenienza e la prova separata in Unreal.
4. Comunicare al mittente ID, nome, versione, dimensione, SHA-256 e contenuti confermati. Indicare distintamente il risultato del collaudo. Solo dopo una conferma positiva il mittente può rimuovere quel singolo allegato temporaneo. Nessuno script cancella risorse GitHub. La cronologia dei repository e le release del gioco restano intatte.

```powershell
python -B Tools/scarica_grafica.py --asset-id $idAllegato --sha256 $impronta --bytes $dimensione --deposito 'D:\EidolonBuild\ConsegnaPrivata\ScambiGrafica'
python -B -m unittest discover -s tests -p '*_grafica.py'
```

Per il lotto storico vedere i [42 file verificati](modelli.tsv), che comprendono 34 GLB e 8 FBX corrispondenti. Questi elementi sono già presenti in locale. Non rimuoverli dallo storico. Il [registro di Kael](risorse-pilota.md) descrive il recupero separato delle animazioni. Per il sorgente completo del Portatore resta necessaria la consegna grafica privata.
