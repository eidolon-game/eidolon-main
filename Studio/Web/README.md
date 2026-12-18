# EIDOLON · Prima Discesa

**Prototipo web** per un giocatore. È la prima missione di Kael Veyr per la Gilda dell’Egida. Ritrova la via per Valdris e scopri chi ti aspetta alla porta.

- [Basic · 2D](https://eidolon-game.github.io/eidolon-web/basic) — Attraversa le Catacombe e affronta due Striscianti. Italiano e inglese. Il menu iniziale permette di passare a Ultra.
- [Ultra · 3D](https://eidolon-game.github.io/eidolon-web/ultra) — In prima persona, dalla strada di casa Veyr al varco. Scendi, sconfiggi lo Strisciante, entra nella luce azzurra e raggiungi la scala. Puoi esaminare la porta di casa e cercare l’unguento nello scrigno. Testi in italiano.
- [Ingresso storico](https://eidolon-game.github.io/eidolon-web/) — Il documento 2D autonomo originale. Conserva gli stessi contenuti anche quando viene aperto come file locale.

## Comandi

| Azione | Tastiera e mouse | Touch |
| --- | --- | --- |
| Muoviti | WASD o frecce | Leva sinistra |
| Guarda intorno in Ultra | Trascina oppure ruota con J e L | Trascina sulla scena |
| Colpisci | Tieni premuto Spazio o fai clic sinistro | Tieni premuto Colpisci |
| Schiva | Maiusc, Q o clic destro | Schiva |
| Interagisci | E | Pulsante dorato |
| Pausa e comandi | Esc | Pausa |
| Riprendi dal checkpoint | R | Menu pausa |

In Ultra guarda la creatura e attacca da vicino. Quando alza le zampe, spostati di lato o schiva. Dopo la luce, segui il rombo dorato verso la scala. Il menu di pausa permette anche di tornare al titolo. I progressi restano in memoria durante la partita. Ricaricare o cambiare versione ricomincia dal titolo.

## Requisiti e accessibilità

Usa un browser recente con JavaScript, Pointer Events e dialoghi HTML. Basic richiede Canvas 2D e WebP. Ultra richiede WebGL 2, moduli JavaScript e HTTP(S). Il tasto **Basic 2D** rimane disponibile durante il gioco. In caso di WebGL assente, perdita del contesto o errore di caricamento compare una schermata per scegliere Basic o riprovare. Se il contesto grafico si interrompe durante la partita, Ultra si ferma. Per tornare a giocare bisogna ricominciare. Il checkpoint in memoria non sopravvive al riavvio.

L’audio sintetico è facoltativo. Le istruzioni, i dialoghi e gli avvisi di attacco sono visivi. Il movimento ridotto segue le preferenze del sistema e si regola da Comandi o Pausa. Riduce l’oscillazione della visuale e gli effetti ambientali. Il gioco richiede la vista e azioni a tempo. Mancano navigazione assistita per persone non vedenti, supporto controller e salvataggio persistente.

Ultra parte in modalità Leggera sui dispositivi touch. Il tasto Alta o Leggera cambia la qualità nel menu iniziale. Il limite di rendering passa da circa 1,65 milioni di pixel a 310 mila in modalità Leggera e può scendere a 145 mila su dispositivi lenti. Se la risposta ai comandi resta lenta, usa Basic. Su telefono puoi ruotare lo schermo e riprendere il movimento dalla leva. Le prestazioni dipendono dal dispositivo e dal driver grafico.

## Esecuzione e verifiche

Servono Python 3.12 e Node.js per la verifica statica. Esegui i comandi dalla radice in un checkout pulito. La cartella di destinazione deve essere nuova.

~~~sh
python3 build.py
(cd _site && sha256sum --check ../SHA256SUMS)
python3 -m http.server 4173 --bind 127.0.0.1 --directory _site
~~~

Apri [Basic locale](http://127.0.0.1:4173/basic/) o [Ultra locale](http://127.0.0.1:4173/ultra/). Il gioco funziona senza backend, account, telemetria o CDN. Per i test usa Chrome o Chromium installato e un ambiente Python isolato. I pacchetti binari dei test sono fissati per Linux x86-64.

~~~sh
python3 -m pip install --only-binary=:all: --require-hashes -r tests/requirements.txt
python3 tests/play.py _site
python3 tests/play.py https://eidolon-game.github.io/eidolon-web/
~~~

Il test locale avvia il proprio server sotto il prefisso di progetto. Il test pubblico verifica i byte della release attesa, inclusa la licenza, prima delle partite. Entrambi usano Chrome. I test di Ultra usano SwiftShader e quelli di Basic un processo separato con le impostazioni standard. L’emulazione touch usa due contatti tramite il protocollo del browser. Le misure di frequenza rappresentano le chiamate di animazione osservate durante il percorso, inclusa la ripresa dal checkpoint.

## Distribuzione e diritti

Il [workflow](.github/workflows/pages.yml) verifica le pull request. Solo **Actions → Prima Discesa → Run workflow → main** autorizza il job di pubblicazione. La build crea la radice intatta e una copia Basic con il solo collegamento nel menu, quindi aggiunge i 14 file Ultra ammessi. Il sito esclude test, strumenti e documenti di lavoro. Dopo ogni modifica controlla il diff di `python3 build.py --print` rispetto a [SHA256SUMS](SHA256SUMS) prima di aggiornare il manifesto. Il test sul sito pubblico è successivo al deploy. Vedi [handoff e ripristino](docs/handoff/web.md).

© 2026 titolari dei diritti di EIDOLON. Tutti i diritti riservati per i contenuti originali. Immagini Basic realizzate per l’estratto con OpenAI ImageGen. Ultra usa geometrie, animazioni, shader, effetti e audio originali costruiti nel codice. Le mappe di altezza vengono da [tools/materials.py](tools/materials.py), con seme 115, NumPy 2.3.5 e SciPy 1.17.0. Il generatore è facoltativo e rimane fuori dal sito. Nessun asset della build Unreal.

I moduli locali `three.module.min.js` e `three.core.min.js` provengono da `three@0.180.0` e conservano la [licenza MIT](ultra/three-license.txt). Gli strumenti di prova e le azioni GitHub mantengono le rispettive licenze e restano fuori dall’artefatto.
