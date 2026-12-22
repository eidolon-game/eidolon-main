# Verifica del battente di casa Veyr

[Ticket #126](https://github.com/eidolon-game/eidolon-main/issues/126) · [Confronti](README.md) · [Misure](proof/checks.json) · [Provenienza](manifest.json)

## Stato alla consegna

| Controllo | Esito | Limite |
| --- | --- | --- |
| GLB | Due generazioni identiche. Il candidato supera Khronos glTF Validator 2.0.0-dev.3.10 senza errori o avvisi. | Il master riporta 30 errori `ACCESSOR_VECTOR3_NON_UNIT` sulle tangenti delle primitive 0 e 2. Il confronto degli attributi esterni è indipendente dal validatore. |
| Geometria | 3.648 spigoli del battente condivisi ciascuno da due facce con versi opposti, dopo saldatura per posizione nel controllo. Normali, tangenti e orientamento UV verificati. | Dati del GLB, nessuna cottura UE. |
| Reimport in Blender 4.3.2 | Tutti i 36 elementi sono collegati alle tavole per contatto fra superfici. Nessuna intersezione rilevata fra battente e facciata residua. | La ferramenta entra intenzionalmente nei supporti. La prova geometrica non convalida collisioni o cinematismi. |
| Lettura | Quattro coppie di PNG e 48 fotogrammi affiancati nello stesso set, senza attori. | La camera si sposta. Porta e maniglia sono fisse, come nel GLB di origine. |
| Import Unreal 5.9.0 | **NON ESEGUITO** | Da verificare su host autorizzato. |
| Riproduzione in gioco | **NON ESEGUITO** | Nessuna conclusione su prestazioni, input o continuità della scena. |

## Passaggio a Brendon

Quando compatibile con [#91](https://github.com/eidolon-game/eidolon-main/issues/91), [#92](https://github.com/eidolon-game/eidolon-main/issues/92) e il playtest, seguire la [guida di coordinamento](../../docs/coordinamento/guida.md). La prima azione di Brendon è **PRESO IN CARICO** in risposta alla consegna sul ticket #126, citando lo stesso commit e SHA-256. Simone mantiene la responsabilità dell’eventuale integrazione.

1. Controllare `SHA256SUMS` nel checkout della bozza. Importare separatamente il candidato e il master in un contesto di prova autorizzato. Il candidato contiene l’intera facciata. Evitare di sovrapporre le due copie o di sostituire il pacchetto in uso.
2. Controllare origine, orientamento, scala, silhouette sotto l’arco e allineamento di panca e persiane. I due slot esclusivi del battente cambiano funzione. A indice glTF 2 si trova `Veyr door Fittings`, a 4 `Veyr door Oak`. Evitare associazioni automatiche al vecchio bronzo o ferro. Verificare colore sRGB, normali e canali lineari G per rugosità e B per metallicità.
3. Con camera e attori effettivi, confrontare partenza, commiato e rientro verso `veyr_reveal_door`. Cercare sfarfallio del bordo, riflessi bruciati, perdita della presa in ombra, contaminazione delle fasce di metallo nelle mipmap, ripetizione o sfocatura del legno. Il legno usa colore 512 × 1024 e due mappe 256 × 512.
4. Controllare che la porta chiusa non alteri ostacoli, prompt, portata e lettura della panca prima e dopo la rivelazione. Registrare eventuali occlusioni o incongruenze. Il GLB ha una sola mesh statica, priva di perno separato o clip di apertura. L’eventuale apertura della [regia proposta](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md) richiede una decisione distinta.
5. Confrontare a parità di macchina, percorso e impostazioni sezioni e chiamate di disegno, memoria texture e geometria, tempi CPU e GPU. Il peso in byte del GLB non misura il costo in gioco.

Riportare **ESITO** con ambiente, revisione, misure, prove e difetti ripetibili. Separare sempre import e gioco, usando `NON ESEGUITO` per le prove omesse. In attesa della revisione di Simba la consegna resta in bozza.
