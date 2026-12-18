# Rapporto di verifica • 17 dicembre 2026 UTC

Game `d4d3aa3631566d8ce981724e986187a8ca17010a`, tools `6bb46045c788cdc771c7b1b8f0ac95415ef723e9`. Due cloni Git locali puliti prima e dopo, Git LFS fsck positivo su entrambi. Debian 13 x86-64, GCC 14.2, Python 3.12.14, Git 2.56.1, LFS 3.6.1, Blender 4.3.2 CPU. PowerShell 7.5.4 Linux in directory locale, archivio verificato contro hashes.sha256 della distribuzione (SHA-256 `1fd7983fe56ca9e6233f126925edb24bf6b6b33e356b69996d925c4db94e2fef`). Le versioni del runtime non costituiscono un profilo di distribuzione. [Comandi di riproduzione](first-descent.md).

| Stato | Percorso | Risultato ed evidenza |
|---|---|---|
| Superato | [init-cloud.sh --verify](evidence-2026-12-17/clean-offline.log) | Struttura, localizzazioni dei dati, Valdris + 21 piani, bundle del piano 1 e del Mine Borer. 22 eseguibili di test C++17 autonomi e 6 test Python. |
| Superato | Interazione e stato | 7 eventi ordinati, 50 rifiuti, 42 contesti di scena e ritorno, 1080 configurazioni di visibilità e cancello. Il retry ripropone uno stato scartato in memoria. Nessuna simulazione del filesystem UE. |
| Superato | Percorsi e import | Volumi dei generatori con inviluppo conservativo 84 × 84 × 192 cm e passo 10 cm. Tutti i punti in superficie raggiungibili. L'anomalia e l'uscita risultano escluse a cancello chiuso e raggiungibili a cancello aperto. L'architrave abbassato interrompe il percorso. Verificate 48 orientazioni × 3 scale per ciascuno dei due gruppi, ambiguità rifiutata. |
| Superato | [PowerShell](evidence-2026-12-17/clean-pwsh.log) | 9 casi con file di prova, accettata la sequenza completa e respinti file assenti, vuoti, lista della sola città, ordine invertito, primo piano omesso, duplicato, percorso errato e salto di piano. Parser PS su cinque file e parser YAML sui due workflow. Nessuna esecuzione remota. |
| Superato con limiti | [Blender, estratti](evidence-2026-12-17/blender.log) · [SHA-256](evidence-2026-12-17/SHA256SUMS) | Record esportati da tools e confrontati col lotto game. Due esecuzioni e confronto byte per byte di cinque GLB, due WAV e manifest. Due WAV anche rigenerati dai sintetizzatori e confrontati con cmp. Riletti i cinque GLB. Sei immagini esaminate. 1519 raggi nel varco aperto. Avviso sui sampler condivisi durante l'esportazione del Crawler da controllare in UE. Cache estensioni Blender non scrivibile, rendering e round trip completati. |
| Bloccato | [Probe Linux](evidence-2026-12-17/clean-ue.log) | --require-ue termina con 1, UE_ROOT non configurato. |
| Bloccato | [Studio Win64](evidence-2026-12-17/clean-studio.log) | -Campaign termina con 1 al controllo del sistema operativo. |
| Bloccato | [Package Arena](evidence-2026-12-17/clean-arena.log) · [Package campagna](evidence-2026-12-17/clean-campaign.log) | -Launch, con e senza -Campaign, termina con 1 per editor e UAT Windows assenti. /opt/UE_5.6 è un percorso di prova inesistente. |
| Non eseguito | Editor, installazione, giocatori | UHT/UBT, automazione UE, generazione umap, import materiali e audio, cook e avvio reale, persistenza su disco, collisione, input, HUD, mix, GPU, prestazioni e console. |

Dalla radice docs eseguire `sha256sum -c production/evidence-2026-12-17/SHA256SUMS` con i repository fratelli nelle revisioni indicate. I log contengono i percorsi temporanei del run originale. I file di prova .umap del test PowerShell/Python contengono segnaposto usa e getta. Non sono asset e non sono nella consegna.

### Lettura dei risultati

I render mostrano il genere di luce e materiali proposto per due punti di interesse. L'illuminazione è stata allestita per Cycles. Il percorso e le pose non sono stati registrati da un giocatore. La qualità verticale, il numero di ore, il completamento della campagna e il budget prestazionale restano da accertare. M1, M2 e rilascio restano aperti.
