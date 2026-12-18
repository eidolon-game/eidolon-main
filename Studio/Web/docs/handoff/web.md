# Prima Discesa · Variante 3D

## Claim · 17 dicembre 2026

- Codex Web segue la variante 3D, il suo collaudo e la pipeline Pages in eidolon-game/eidolon-web. Ramo di lavoro feature/first-descent-3d. Base e ripristino c0d0359971555883ff21614977e101fdbe1686b7, deploy 8641237470.
- Percorsi a carico del lavoro — ultra/, tests/, elenco degli output, .github/workflows/pages.yml, README e questo handoff. Il documento 2D alla radice resta identico, SHA-256 fd0f3c82815266924d65b6ac470063e690fdefedca23ec67541cdd8b51ab1836.
- Dipendenze — WebGL 2 e Three.js locale con licenza MIT. Solo geometrie e materiali originali generati per il browser. Nessun asset delle altre build.
- Verificati rami, PR, workflow e consegne. Nessun conflitto rilevato. Il repository dedicato non ha AGENTS.md. L’ambiente Pages accetta solo main e l’avvio della pubblicazione è manuale.
- Decisione — percorso separato ultra/ con uscita verso basic/. Prima della pubblicazione controllare il gioco completo, i file in uscita e l’assenza di regressioni sulla radice.

## Decisione e dipendenze

La release Basic verificata ha commit `7849bb8debb80c0ddc45eae5cefd2dbdb07551a1`, [run 50128196726](https://github.com/eidolon-game/eidolon-web/actions/runs/50128196726) e deploy 8641911440. Da questa base il sito mantiene la radice e i soli due ingressi di gioco `basic/` e `ultra/`. Il primo aggiunge il collegamento a Ultra soltanto nel menu. Il secondo rimanda a Basic anche se WebGL 2 manca.

Codex Web cura anche `build.py`, `tools/materials.py`, `SHA256SUMS` e le esclusioni locali. Nessun ramo di terzi o permesso da cambiare. Dipendenza di esecuzione fissata a Three.js 0.180.0 MIT. Integrità npm dell’archivio verificata con SHA-512 `o+qycAMZrh+TsE01GqWUxUIKR1AL0S8pq7zDkYOQw8GqfX8b8VoCKYUoHbhiX5j+7hr8XsuHDVU6+gkQJQKg9w==`.

## Handoff · Candidato Ultra

- Manifesto [SHA256SUMS](../../SHA256SUMS), SHA-256 `ce551dedf6c77a748789dfe65fd3210cc8186ccea30cea772aa2bd01d291867a`. In tutto 16 file e 3.859.458 byte. Ultra occupa 1.827.995 byte inclusa la licenza. Il caricamento normale ne richiede 13, compresi quattro campi di altezza originali da 512 × 512 campioni e i due moduli locali di Three.js.
- Rendering in prima persona. Geometrie in metri, suddivise in gruppi per il ritaglio fuori campo. Materiali con risposta speculare GGX, Fresnel e rugosità, dettagli delle normali da mappe procedurali, ombra direzionale statica da 1024 × 1024 per ambiente, quattro sorgenti locali vicine, ombra di contatto approssimata, nebbia e particelle. I movimenti dello Strisciante e della lama sono procedurali. Le luci locali non proiettano ombre dinamiche.
- Verifica locale con Chromium 156, SwiftShader su quattro CPU virtuali AMD EPYC 9V45. Ingresso pronto in 1,20 s a 1280 × 720, 0,37 s a 390 × 844 con densità 3× e 0,51 s a 844 × 390. Rispettivamente 13,8, 17,0 e 15,4 chiamate di animazione al secondo durante il test. Sono misure su server locale, con touch emulato, senza GPU fisica. La scorrevolezza su Android reale e il comportamento di Safari restano da misurare.
- Partite fino a Noah e riavvio in tutti e tre i formati, pausa, interazione con il varco, colpi, checkpoint dopo il combattimento, luce e ritorno. Verificati anche l’esame della porta, lo scrigno laterale, la sconfitta con recupero, il contesto perso e una mappa assente. Il collegamento di emergenza permette di avviare Basic.
- Eseguire i [comandi di verifica](../../README.md) prima del rilascio e leggere i job verify, publish e live-test nella [cronologia ufficiale](https://github.com/eidolon-game/eidolon-web/actions/workflows/pages.yml). La pubblicazione non parte con i push. Il test finale verifica anche gli URL senza slash e confronta tutti i digest pubblicati.
- Per ripristinare Basic con il percorso dedicato, annullare le tre revisioni Ultra successive a `7849bb8` con un nuovo commit di revert sulla release, ricontrollare il diff contro `7849bb8` ed eseguire il workflow manuale da main. Per il ripristino storico mantenere disponibile `c0d0359971555883ff21614977e101fdbe1686b7`, che precede l’aggiunta dell’ingresso separato. Non riscrivere la cronologia. In caso di conflitto con nuove modifiche, fermare il rilascio e riconciliare il diff.

## QA · Interruzione della grafica

Aggiunta la simulazione `WEBGL_lose_context` dopo il checkpoint delle Catacombe. Al segnale di perdita il ciclo grafico termina, i comandi vengono rilasciati e l’audio viene sospeso. Un avviso HTML riceve il focus sul collegamento a Basic. Il test verifica che Esc non nasconda il messaggio e avvia Basic dal pulsante. Occorre ricominciare la partita in entrambe le versioni. Il test con WebGL disattivato all’avvio resta separato. A 390 × 844 pixel CSS con densità 3× il buffer iniziale misura 378 × 819. La leva e i pulsanti usano pixel CSS indipendenti dal buffer. Le chiamate di animazione osservate in SwiftShader servono solo alla diagnostica della prova automatica.

## Verifica prima del deploy

La [prima esecuzione](https://github.com/eidolon-game/eidolon-web/actions/runs/50133185070) ha terminato tutte le partite Ultra, inclusa la perdita di contesto. Si è fermata durante il combattimento di Basic, prima del caricamento dell’artefatto. Il test attendeva la sconfitta entro 20 secondi mentre il combattimento era ancora in corso. Ora Basic gira in un processo Chrome separato con i parametri standard già usati per la versione stabile. L’attesa tiene conto dei tempi del runner e verifica sia la visibilità sia il titolo della sconfitta. Nessuna modifica ai file del sito o al manifesto.

## Verifica della release pubblica · 18 dicembre 2026

Codex Web ha ricontrollato [Basic 2D](https://eidolon-game.github.io/eidolon-web/basic/) e [Ultra 3D](https://eidolon-game.github.io/eidolon-web/ultra/) sul [commit `b1023cb4aca90becee1352db19318e8d9bce067c`](https://github.com/eidolon-game/eidolon-web/commit/b1023cb4aca90becee1352db19318e8d9bce067c). Resta attivo il [deploy Pages 8642692948](https://github.com/eidolon-game/eidolon-web/actions/runs/50133937659/job/154590263796) del 17 dicembre. Il ramo di lavoro è `feature/first-descent-3d`. Questa verifica interessa soltanto il verbale in `docs/handoff/web.md`, escluso dall’artefatto Pages.

Per il controllo pubblico è stato rieseguito soltanto il [job live-test, tentativo 2](https://github.com/eidolon-game/eidolon-web/actions/runs/50133937659/job/155019127761). Il runner GitHub ha aperto gli indirizzi reali perché la rete locale blocca github.io. Sono stati confrontati tutti i 16 digest con [SHA256SUMS](../../SHA256SUMS) e controllati radice, redirect senza slash e collegamenti reciproci.

| Prova pubblica in Chrome 158 | Basic | Ultra |
| --- | --- | --- |
| 1280 × 720, tastiera e mouse | Finale e riavvio | Finale e riavvio |
| 390 × 844, touch emulato | Finale e riavvio | Finale e riavvio con densità 3× |
| 844 × 390, touch emulato | Finale e riavvio | Finale e riavvio |

Le sei partite si sono concluse senza errori o richieste estranee. Verificano movimento, pausa e ripresa, combattimento, checkpoint e interazione finale. Ultra riprende anche dal checkpoint dopo lo scontro. In assenza di WebGL e dopo la perdita simulata del contesto a partita avviata, il collegamento apre Basic e permette di giocare. Dopo la perdita del contesto occorre ricominciare.

Una prova supplementare su Chromium 156 locale, con la stessa build verificata, ha attivato il ripristino in Basic dopo il secondo nemico. Con R su desktop e dal menu Pausa in entrambi gli orientamenti touch, la salute è tornata a 4 e il cancello è rimasto aperto. Tutte e tre le partite sono proseguite fino al finale e al riavvio. Touch emulato e SwiftShader verificano il comportamento funzionale. Restano da misurare prestazioni su dispositivi fisici e compatibilità di Ultra con Safari.

Nessun difetto riprodotto e nessuna nuova pubblicazione. Per recuperare questa versione con entrambi i giochi usare il contenuto verificato di `b1023cb`. Se si deve ritirare Ultra, la base con Basic e radice è `7849bb8debb80c0ddc45eae5cefd2dbdb07551a1`. Il riferimento per la sola radice storica resta `c0d0359971555883ff21614977e101fdbe1686b7`. Prima di ogni ripristino ricontrollare main e conservare gli aggiornamenti indipendenti. Rieseguire i test del contenuto da ripristinare prima di un eventuale deploy manuale.
