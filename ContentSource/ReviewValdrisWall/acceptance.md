# Cinta di Valdris · prove e responsabilità

[Ticket #128](https://github.com/eidolon-game/eidolon-main/issues/128) · [Galleria](README.md) · [Misure](proof/checks.json) · [Sequenza d’importazione proposta](checkpoint.md)

## Verifiche esterne

| Controllo | Esito e limiti |
| --- | --- |
| Master e candidato | Khronos glTF Validator 2.0.0-dev.3.10, zero errori e zero avvisi su entrambi i file. Il generatore riproduce il candidato byte per byte. |
| Perimetro | Dopo saldatura logica per posizione, 21.192 spigoli della nuova cinta con due facce di verso opposto. Verificate normali, tangenti e orientamento UV. Nessun triangolo attraversa due fasce dell’atlante. |
| Reimport Blender 4.3.2 | Il controllo ritrova tutte le 652 parti della cinta a quota di base o connesse mediante intersezione di superfici. Zero auto-intersezioni rilevate fra triangoli non adiacenti di uno stesso pezzo. I conci si innestano nella parete di fondo. Si tratta di un controllo visivo di montaggio. |
| Copertura | Con le stesse quattro camere, campionamento 160 × 90 per ripresa nel set completo. L’area coperta dagli edifici rimane invariata alla risoluzione del test. Le superfici provengono dai GLB statici di origine. |
| Geometria della piazza | Identici i dati espansi delle 45.360 facce triangolari esterne all'intervento, i tre slot originali, le immagini incorporate di origine, il nodo e i limiti complessivi. |
| Unreal 5.9.0 | **Import NON ESEGUITO.** |
| Prima Discesa | **Prova in gioco NON ESEGUITA.** Nessuna conclusione su prestazioni o collisioni. |

## Passaggio proposto a Brendon

Precedenza a [#91](https://github.com/eidolon-game/eidolon-main/issues/91), [#92](https://github.com/eidolon-game/eidolon-main/issues/92) e al playtest. Dopo la revisione, registrare **PRESO IN CARICO** sullo stesso ticket con link alla consegna, commit e impronta. Simone resta responsabile dell’eventuale integrazione.

1. Verificare le impronte nel checkout della bozza. Usare il GLB completo in uno spazio di prova separato, a parità di nodo, unità e orientamento. Evitare il doppio pavimento. La [ricetta di import attuale](../../scripts/first_descent_art.py#L26-L59) controlla digest, conteggi e manifesto del master. Non sostituire direttamente il file in uso.
2. Controllare quattro sezioni glTF e associazione dei tre slot originali. Sul materiale `Court09 curtain wall` controllare sRGB del colore, normale tangente e canali lineari G per rugosità e B per metallicità. Il campionamento in U si ripete. Verificare la tenuta delle fasce nelle mipmap, da vicino e in distanza. Le mappe della piazza e delle Catacombe hanno omonimie documentate nel [confronto preventivo](proof/imports.json).
3. Con i modelli attuali e poi in prove distinte con #123 e #127, confrontare il tragitto dall’imbocco verso il banco e il ritorno a casa. Verificare la direzione effettiva di arrivo, la scala con gli attori e la lettura della Gilda. Controllare che le arcate cieche non suggeriscano un’uscita e non coprano obiettivi o prompt. Verificare anche luce radente, notte e transizione al mattino se disponibili.
4. Controllare ai lati e agli angoli la distanza tra muro visivo e volumi esistenti. Sui cinque livelli campionati la parete è fra 47 e 219 mm dall’asse verso la piazza. Il bordo del volume nominale è a 220 mm. Nelle rientranze il contatto può quindi risultare anticipato fino a circa 17 cm. Cercare distacchi, compenetrazioni, tremolio o ritagli della camera. Non cambiare i volumi per questo studio.
5. A impostazioni, percorso e macchina costanti, misurare sezioni effettive, chiamate di disegno, costo dei vertici, streaming delle texture, memoria residente e tempi CPU/GPU. I triangoli risparmiati non compensano automaticamente il materiale aggiuntivo.

Registrare **ESITO** con ambiente, revisione, metodo, prove e difetti, distinguendo import e riproduzione. Per ogni verifica omessa dichiarare `NON ESEGUITO`. [Guida di coordinamento](../../docs/coordinamento/guida.md).
