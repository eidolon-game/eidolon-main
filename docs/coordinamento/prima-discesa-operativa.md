# Eidolon · Prima Discesa: scheda del prossimo collaudo

Aggiornata il 26 dicembre 2026. Un punto d’ingresso, non un nuovo canone né una seconda coda. Valdris e Noah restano il percorso Eidolon. La Gola / Soglia e Abel rimane separata. Il progetto tecnico `LaGola.uproject` non cambia nome o impostazioni.

## Riferimenti: non interscambiare

| Riferimento | Verificato | Non verificato |
| --- | --- | --- |
| Baseline Win64 #92, candidato locale `4bdeba63709d7b52081ec76d3ef17914f84208bc`, albero `9a55162b674132837187d281c33031205952220d` | [Unreal 5.9.0, percorso assistito di 81,627 secondi](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7990197986); ripresa assistita del prologo in sessione distinta | Completamento manuale, ascolto integrale, resa visiva finale, avvio da pacchetto. Il minuto isolato non attesta il salvataggio persistente |
| Preview dei sorgenti, `codex/eidolon-preview-integrata` a `e99cb82b59bc14a30250f8c1a18ce4c5254b8806` | [Consegna](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7958902922) e [confronto Windows strutturale](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7991755903) | Non sostituisce la baseline #92 né è una build giocabile |
| Scena manuale #244, [consegna](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7991134869) | Contratti e verifiche fuori motore su revisioni nominate nel ticket | Conferma SHA/sorgenti importati, percorso dall’ingresso al varco, combattimento e resa dalla camera. Non promuovere i sorgenti di queste prove sulla base storica |
| Anteprima autonoma | [Target Game separato #243](https://github.com/eidolon-game/eidolon-main/issues/243) | Compilazione del candidato, packaging, estrazione e avvio dalla cartella pulita; la ripresa da disco è una prova separata |

## Ordine e verifica manuale

1. **Congelare una copia per #244.** Brendon indica SHA esatto/salvataggio di prova, impronte degli ingressi, UE 5.9.0, configurazione grafica e strumenti. Riconciliare la [compatibilità di socket mano/piedi #250](https://github.com/eidolon-game/eidolon-main/issues/250) senza modificare o sovrascrivere #92 e preview.
2. **Giocare con la camera del giocatore.** Ingresso, presa spada, cammino, svolta, salto/atterraggio, schivata, attacco, morso dello Strisciante, reazione e attraversamento del varco. Registrare un passaggio continuo a mano, esito e frame-time osservato. Verificare appoggi, stacco, impugnatura e coordinamento di busto, collo, bacino e fianchi di Kael; nel morso tenere leggibili preavviso, contatto e recupero senza confondere clip e danno. [Camera/contatto #241](https://github.com/eidolon-game/eidolon-main/issues/241) e [luci/articolazioni #242](https://github.com/eidolon-game/eidolon-main/issues/242) restano controlli specifici. Ripetere la manovra critica sullo stesso candidato dopo ogni correzione.
3. **Controllare luce, colori e audio sullo stesso giro.** Verificare leggibilità di Kael/Strisciante in luce e ombra, timpi dei segnali sonori e indicazioni leggibili anche con audio spento. Controllare sottotitoli IT/EN dove previsti. Un confronto di qualità artistica non si deduce da un import e non autorizza qui una revisione luci parallela.
4. **Solo separatamente, pacchetto Windows.** Dopo i gate previsti e la disponibilità del target Game: build, cook, packaging, impronte dei file, estrazione locale pulita, avvio senza Editor, prova manuale e verifica da nuovo processo sui salvataggi dello scenario che prevede persistenza. Non presentare una prova in Editor come ZIP funzionante.

## Responsabilità e checkpoint

Simone: sorgenti fuori motore, verifica delle identità, integrazione documentale e presa in carico dei difetti sorgente comprovati. Brendon: copia Unreal, import, compilazione, prova manuale, cattura e packaging. Una responsabilità e un ticket per rilievo; il coordinamento resta sul [#91](https://github.com/eidolon-game/eidolon-main/issues/91), i risultati sui ticket pertinenti. Checkpoint sul ramo riservato a incrementi riprendibili: SHA, pass/fail/bloccato/non eseguito, prova e prossimo passo; non aspettare la fine di un intero ciclo per salvare lavoro utile. Non aprire un nuovo filone di produzione, non distribuire risorse private e non promuovere un candidato solo perché una correzione isolata passa.
