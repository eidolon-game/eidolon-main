# La presa di Varn

Nella fotografia 07 della prima sequenza completata il campanile era davanti alle dita. La ricostruzione delle proiezioni sulla geometria originale ha mostrato anche un passaggio attraverso i tetti della piazza.

## Modifiche

Le due viste della mano guardano dal lato orientale. Per la stretta la camera percorre quattro metri lungo X, due lungo Y e due in discesa in 1,4 secondi. Il fuoco segue le dita. In un formato più largo di 16:9 si apre l'angolo orizzontale per preservare l'altezza del fotogramma. All'emersione il polso prende come riferimento il colmo più alto della parte di piazza sotto la mano. È escluso il Tempio, oltre il limite di estensione delle dita.

Il chiamante usa `void GolaVarnPrepara(AGolaGameMode* GM)` all'ingresso del Fondo, subito dopo aver impostato la prima fase. La normale ripresa inizia da lì. Se il caricamento salta direttamente ai comandi a tempo, l'anticipo riguarda i soli cinque modelli interni. I modelli disponibili si richiedono in modo asincrono, senza aspettare tutti i materiali della città. La richiesta vive nel timer legato al GameMode. Il timer termina all'ingresso nella camera del cuore, all'interruzione o alla distruzione del proprietario. Il montaggio delle parti continua a verificare misure e materiali. La fase, i tempi di risposta, i danni e le scelte rimangono competenza del finale.

## Riscontro

- Eseguire `tests/test_varn_cenere.py` e `tests/test_varn_presa.py` con Python. Le prove facoltative dei modelli leggono `GOLA_VARN_ARTE` con la cartella OggettiDungeon e `GOLA_SORGENTI` con FisicaSoglia. Il controllo dei vertici confronta la proiezione della mano e del Tempio in 29 istanti, incluso quello dello scatto. La sagoma della Locanda dà il colmo di riferimento del banco di prova.
- Compilare e avviare `tests/varn_cenere.cpp` in C++17 per usare le formule del gioco a diversi ritmi e frequenze. Il caso con la Locanda controlla cinque punti anche durante la chiusura delle dita.
- Ripetere il finale assistito con `-collaudo -solofinale -fotovarn -osserva`. In una partita dal Fondo verificare `[VARN_MAT]` con 19 modelli caricati, nessuna assenza e zero in preparazione prima della prima apparizione. Cercare `[VARN_PRESA]` per le quote e i raggi dei gesti 0 e 3. Un gesto completato in meno di 0,31 s può precedere il campione. Una traccia visiva intercetta le collisioni e non tutti i tetti disegnati. Controllare perciò le foto 04 e 07 oltre al contatore. Controllare i materiali delle altre immagini e il rilascio del gruppo al termine. Annotare separatamente primo avvio, ripetizione a caldo e possibili materiali mancanti.
