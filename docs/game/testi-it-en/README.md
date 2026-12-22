# Eidolon · Testi IT/EN per la revisione

[Coordinamento #91](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7956724289) · [Riserva](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7957191676) · [M1](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7956976943)

Apri **[anteprima.html](anteprima.html)** dalla copia locale in un browser con JavaScript. Il documento contiene testi, grafica e lettori. Non servono server o connessioni. Seleziona un segmento in alto. I JSON di revisione contengono anticipazioni.

Il materiale serve a Regia e Testi. La prova isolata del primo minuto spetta a Brendon sul [candidato di #92](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7947802254) invariato. Questa consegna è indipendente da M1. La campagna ordinaria e la sua ripresa a Valdris hanno criteri separati.

## Lettura

- **03 · C7 → Riven** parte dal secondo mattino, dopo la conferma M. Il cavallino è facoltativo. A 002 della scena 001 premi **Interrompi**. Simula il rientro al sicuro e riprendi con una nuova pressione. Se 002 era incompleta riparte 002. Dopo 002 confermata e i segnali dell’incontro si riprende da 003. A 004 interrotta riparte 004. Solo dopo 006 si leggono le due risposte. Sono le coppie 001–002 e 003–004 della scena 006. Un solo ramo per lettura.
- **02 · E–M** conserva i 76 ID di Gilda, dormitorio e casa Veyr. Il nome del bambino compare al momento previsto. Sono disponibili tre reperti, due risposte e una conferma comune dopo 011 di Elara. La pagina termina lì. Il lettore non avvia automaticamente Riven.
- **03 · B01** riparte dal ritorno a Valdris. Seguono le scene 002, 007, 003, 008 e 004. **Cap. 04** include l’inserto 004 dopo 001. Al piano 90 parla il mostro morente. Il Custode rimane al piano 100.
- Le varianti e gli epiloghi servono al confronto editoriale. Scelta dei requisiti, errori di scrittura e rientro al sicuro sono esempi manuali. Cambiare segmento o ricaricare la pagina azzera la lettura. Non si apre alcuno slot di gioco.

Clic, tocco, frecce e Invio consentono di leggere senza limiti di tempo. E conferma il dialogo. Durante il pericolo con Riven scorri gli avvisi con Invio o un clic. La scheda **Confronta IT / EN e fonti** mostra le due versioni dei testi correnti. Il selettore dei comandi visualizza glifi di riferimento. La dimensione arriva al 200%, con scorrimento verticale per le voci più lunghe.

## Dati e approvazioni

[Catalogo](catalogo.json) · [Manifest](manifest.json) · [Mappa](mappa.json) · [Decisioni di Regia](regia.json) · [Risultati](esiti.json)

Il catalogo contiene 633 ID univoci per lingua. I 26 capitoli e i quattro epiloghi disponibili coprono 84 scene. Le 318 battute conservano ID, italiano e parlante del copione alla base indicata nel manifest. Tra le versioni inglesi delle battute ci sono 310 proposte e otto riusi. Le fonti di un segnale proposto descrivono il contesto. I campi `speaker`, `it` ed `en` conservano i testi integrali. Per la resa in scena rispettare `display_speaker` e `display`, in particolare prima del nome di Noah e per le didascalie condizionali del capitolo 25.

| Campo | Significato |
|---|---|
| `editorial.it`, `editorial.en` | Provenienza per lingua. Copione, testo esistente, riuso o proposta. |
| `approvazioni_esplicite_nuove` | Elenco vuoto. Il riuso di una stringa e l’esito di una prova non conferiscono approvazione editoriale. |
| `decision` | Numeri delle questioni puntuali in regia.json. Le 23 voci isolano 64 ID. Gli altri testi proposti restano da convalidare. |
| `status` | Le voci di riferimento restano distinte dalle proposte. La voce `noah_disappeared` è solo per confronto e non viene mostrata. |
| `reading_order`, `shared`, `stages` | Sequenza e riusi per segmento. 02-E-M conserva la struttura per passaggi. I modelli del lettore incorporano una proiezione controllata dei dati per aprirsi offline. |

Il confronto con [la bozza EN di #173](https://github.com/eidolon-game/eidolon-main/blob/4b3c6d50874061fb05a140f641a3f3011f95e5ed/tests/first_descent/en_review.json) dà 23 battute identiche e nove formulazioni diverse sui 32 ID comuni. Le questioni 22 e 23 elencano gli ID e le due etichette di ruolo da uniformare. La lettura di Sviluppo usa due righe di prototipo dopo M. La sequenza di Regia per C7 mantiene saluto, cammino e scelta. Il catalogo lascia intatte entrambe le fonti.

## Controlli ripetibili

Eseguire da questa cartella nel checkout con il copione di base. Il primo comando richiede solo Python 3.10 o successivo. Gli ultimi due usano Playwright e Chromium già disponibili.

```sh
python3 -B verifica.py
python3 -B verifica.py --browser --segmento 03-Riven
python3 -B verifica.py --browser
```

Il verificatore legge il copione e confronta le impronte delle 30 fonti, la parità IT/EN, le attribuzioni, gli ID delle decisioni e i dati incorporati. La prova browser usa il documento in memoria con rete disattivata. Le dimensioni in esiti.json si riferiscono all’area di lettura, oltre ai 60 pixel del selettore. Il conteggio delle viste comprende lingue, glifi e scale. Il campo `oltre_schermo` conta i testi principali che richiedono scorrimento partendo dall’alto.

**Limiti.** Controllo editoriale senza audio e verifica geometrica nel browser. Su hardware restano da confermare pad e glifi, incluso il comando PlayStation per la dimensione del testo. Nessuna prova con partecipanti. Compilazione, import UE, sessione assistita, minuto umano, ripresa e packaging non eseguiti da Testi. Alla prima evidenza condivisibile di #92 verificare con Qualità se il pericolo, la schivata e l’unica uscita si capiscono dalla camera di Kael senza audio.
