# Eidolon · Consegna 08 a integrazione · Continuità della campagna

**Il lotto E raggiunge quattro epiloghi distinti in una prova standalone.** In ogni percorso il sottosistema parte con uno slot vuoto. Il test esegue gli eventi di Prima Discesa e dell'Abisso, poi usa i callback del personaggio e il GameMode del ritorno alla Gilda fino alla scelta finale. La prova usa servizi sostitutivi per le operazioni del motore. La build e il gameplay in Unreal restano da verificare.

## Provenienza e ownership

17 dicembre 2026, ramo locale `feature/08-continuity` in Game e Docs. 08 mantiene il modulo in `Source/Eidolon/Quest/Route` e le relative prove. Responsabile degli innesti e del prologo 00. Toolchain e verifica Win64 di competenza 19. Nessun push, merge, rilascio o intervento su asset, demo web, Arena legacy, file di build o contratti comuni.

| Riferimento | Revisione |
| --- | --- |
| Game cloud, antenato del lotto | `863c0e14770bf5b4361c750bc9a2bda28c209f97` |
| Game A–D, base del delta | `a2acc859a0e3de3af0668a48db86a3005fd67242` |
| Game E, codice e prove | `0098092d98cee303b5b4c8ed3ea3d0937cbbc2a0` |
| Game E, aggiunto solo handoff | `c8daee6842826846724c1dd79b264753ad722a48` |
| Tree Game E ricostruito dalle patch | `468995ecebc0aafb2bdfecb9ecaf561770e33e22` |
| Docs A–D, base del delta | `f6f9acdeec80dd5a9c0f4fc98dd2641a6169c479` |
| Docs E, registrazione locale | `4471b48dc84c96e53648328ad2372db7d07eaa83` |
| Tools cloud, invariato | `fbe3975cad233f2cd7542de212f8f8d72f51c528` |

Cronologie acquisite e riferimenti GitHub privi di Game `d4d3aa3`, Docs `2699969` e Tools `6bb4604`. Il delta rispetto al prologo locale resta da valutare. 57 PR aperte al controllo di fine lotto, nessuna issue in-progress o claim presente nei riferimenti integration/studio. Docs #21 a `f911ee8` è ancora una proposta. Riferimento tecnico UE 5.6. Confermate nella base le correzioni #25 e #27. Si aggiungono prove per lo spawn mancante, lo slot illeggibile e il vincolo di prossimità della campagna. Nessuna modifica alla #28 in Arena.

## Cosa integrare

1. Confrontare la variante locale di Prima Discesa con le ricevute descritte in `docs/handoff/08-continuity.md`. Se i nomi sono diversi, adattare il lettore e le prove alla versione locale. Evitare di aggiungere al salvataggio ricevute dedotte dal numero di capitolo.
2. Applicare il delta 04 solo dopo i moduli A–D. Accetta anche il ramo dei soli moduli `e939bc2` con `git apply --check`. Per l'esecuzione occorrono i sei innesti della precedente patch 02, separati per revisione. Il nuovo delta cambia solo il modulo Route, i test e l'handoff Game.
3. `FEidolonCampaignRoutePort::AcceptsDescent(*Campaign)` è il controllo in lettura disponibile per la partenza da Valdris nel capitolo 4. Il modulo lo usa nelle interazioni dei piani 22–100 e nella verifica del rientro. Nel codice di 00, utilizzare il controllo solo per il percorso di capitolo 4 prima di viaggiare nell'Abisso. Al primo ingresso il piano 1 è implicito, il successivo è il 2. L'obiettivo resta zero fino al Guardiano. Conservare l'ordine Riven, avviso alla Gilda, ingresso. L'innesto in Valdris resta da valutare con 00.
4. Ripetere la prova nella copia di 00 con `python3 -B tests/continuity/run.py`, poi `python3 -B tests/route_packages.py -v`. Il primo comando mostra le impronte dei file compilati dal checkout. Il secondo include verifiche statiche sui punti di chiamata del prologo. Comandi, copertura e percorso manuale completi nell'handoff Game.
5. Chiedere a 19 una prova nativa della serializzazione e del launcher di campagna. La nuova automazione `Eidolon.Campaign.RouteSerialization` crea quattro diramazioni dallo stesso salvataggio in memoria. Verificare che il runner la esegua davvero. I tre WAV originali segnalati da LFS rimangono invariati.

## Evidenze e limiti

- Quattro percorsi completi del modello di progressione, uno per scelta. Per ciascuno 26 capitoli in ordine, 100 piani per struttura, 100 Giganti e 44 battute obbligatorie dal ritorno alla Gilda. Libertà resta bloccata finché Edran, il soccorso agli Eidolon e la verità dell'origine non sono registrati. Le prime due missioni si recuperano dopo Aurelion nella quarta prova.
- 1.981 transazioni riuscite nei quattro percorsi. Ognuna viene prima respinta simulando l'errore di scrittura, quindi ripetuta e riletta, confrontando tutti i 29 campi. Una nuova istanza verifica anche la ripresa dopo i passaggi di capitolo da 4 a 26 e dopo le azioni del 26. L'epilogo ricaricato rimane bloccato sulla scelta originale.
- La suite rileva omissioni di ciascuna delle 25 ricevute di capitolo. Tre regressioni intenzionali in copie temporanee sono state rilevate, dialogo a distanza, omissione del controllo del 17 e scelta forzata del primo epilogo.
- Eseguiti 24 eseguibili C++17, 4 test Python, la nuova prova di continuità e i validatori. Ripetuti con ASan e UBSan i tre eseguibili route e la nuova prova. Applicate le patch 01, 02 e 04 su una copia pulita da `863c0e1`. Tree identico a Game E e percorsi ripetuti con successo.
- Attori, ostacoli, spawn, comandi di viaggio e slot sono simulati. I segnali del prologo e dell'Abisso sono forniti al sottosistema dalla fixture. Mancano le prove fisiche del mondo, dell'input da dispositivo, dei file su disco e di avvio effettivo. Il controllo UE obbligatorio e il generatore reale falliscono con stato 1, PowerShell manca con stato 127. Nessuna dichiarazione di accettazione del milestone.
