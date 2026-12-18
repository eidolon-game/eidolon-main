# Eidolon · Lotto F · Consegna 08 a integrazione

**Al capitolo 17 le battute ora richiedono Riven al punto 2 e Selene al 4.** Nel lotto E bastava premere il tasto di interazione all'uscita 6 per registrare entrambe. Il comportamento è stato riprodotto con il GameMode compilato in una fixture. Nel capitolo 26 l'offerta di Aurelion richiede il punto 4, lo scontro si avvia all'1 e la scelta finale rimane al 6.

## Per 00

1. Integrare la patch 06 sopra Game E. La 07 riguarda solo Docs. Gli innesti sui sei file comuni sono rimasti nella patch 02. Nessun altro cambiamento a prologo, input del personaggio, HUD condiviso, schema 1, manifest narrativo, asset o build.
2. Rigenerare le mappe in una copia di prova pulita. I vecchi TargetPoint con il solo numero non autorizzano le azioni di capitolo. Conservare entrambe le etichette di ogni punto nella scena. La tabella `Source/Eidolon/Quest/Route/EidolonRouteAnchors.inl` è letta da C++ e dal generatore. Il CSV allegato è un'esportazione per revisione.
3. Controllare i punti del 17 e del 26 e ricaricare una copia di un salvataggio precedente. Il ruolo assente, duplicato all'avvio o sul bersaglio sbagliato deve impedire l'azione. La rimozione del bersaglio di combattimento non deve assegnare la vittoria. Provare la correzione della mappa e il riavvio dallo stesso slot. I passi completi sono in `docs/handoff/08-scene-targets.md`.
4. Il modulo riusa ATargetPoint, l'attore nemico di Arena, il registro dei bersagli, la verifica di prossimità e il checkpoint della campagna. I punti sono sostituibili con scene e personaggi finiti mantenendo un TargetPoint autorizzato. Il lavoro di animazione, voce e aspetto rimane ai rispettivi proprietari.

## Versioni al 17 dicembre 2026

Ramo locale Game e Docs `feature/08-scene-targets`. Proprietario 08. Integrazione a 00, collaudo Win64 a 19. Nessuna PR pubblicata o integrata. Nessun aggiornamento ai remoti. Controllati i riferimenti dei tre repository, 57 PR aperte, nessuna issue in-progress o prenotazione su integration/studio. Docs #21 a `f911ee8` rimane una proposta. Base tecnica UE 5.6.

| Oggetto | SHA |
| --- | --- |
| Game E, base | `c8daee6842826846724c1dd79b264753ad722a48` |
| Game F, codice e prove | `0916de959e6062840e42866908ec54ac7172fac0` |
| Game F, aggiunto solo l'handoff | `3b830826a77357aa3192253e2638f831540453db` |
| Tree Game F | `6a7b0e266c1ee2a2ebf035ed3cc1526c8a84cb2d` |
| Docs E, base | `e1503e553726fa038f7b61dd820d7e71485b1a03` |
| Docs F, registrazione di ownership | `06f5ab86cd8c0628308c8dd4574cca486dee8bf8` |
| Tools cloud, invariato | `fbe3975cad233f2cd7542de212f8f8d72f51c528` |

I commit locali di riferimento di Prima Discesa `d4d3aa3`, `2699969` e `6bb4604` restano assenti nelle cronologie disponibili. Il confronto sul bundle di 00 rimane da eseguire. Le dipendenze e la proposta dei sei innesti sono descritte nei due handoff 08 precedenti.

## Prove e limiti

Il delta comprende il modulo `Source/Eidolon/Quest/Route/`, il generatore `scripts/create_route_chapters.py`, i controlli `tests/route_campaign.cpp` e `tests/route_packages.py`, la fixture e il confronto dello stato in `tests/continuity/`. Nuovi tag su attori già presenti. Nessuna dipendenza aggiuntiva da classi o asset artistici.

Passati 24 eseguibili C++17, sei prove Python, i quattro percorsi di continuità e i controlli con ASan e UBSan della campagna. Le quattro partite simulate coprono 833 azioni con bersaglio di capitolo, comprese le ripetizioni. Confrontati i 29 campi di ciascuno dei 1.981 checkpoint con E. Identici. Sono state intercettate tre regressioni introdotte in una copia di scarto, perdita di controllo del ruolo dopo la registrazione, input senza verifica e accredito di Aurelion dopo la perdita del bersaglio.

Il generatore è stato eseguito su un editor simulato. Attori, input da dispositivo, fisica, combattimenti, scritture fisiche e viaggi reali richiedono UE. L'ambiente Linux non dispone di Unreal e PowerShell. Prova obbligatoria UE e generazione reale terminate con stato 1, invocazione PowerShell con stato 127. Nessuna build, partita osservata o verifica dei file di salvataggio UE. Restano i tre WAV della base segnalati da LFS, esclusi dalle patch.
