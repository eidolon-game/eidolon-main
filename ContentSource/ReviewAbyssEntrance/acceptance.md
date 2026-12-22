# Imbocco dell’Abisso · prove e responsabilità

[Ticket #130](https://github.com/eidolon-game/eidolon-main/issues/130) · [Galleria](README.md) · [Misure](proof/checks.json) · [Indice e sequenza di import](checkpoint.md)

## Controlli sulla copia di studio

| Controllo | Esito osservato |
| --- | --- |
| Provenienza | Impronta del master identica al [manifesto di Prima Discesa](../FirstDescent/manifest.json). Il generatore riproduce il candidato byte per byte. |
| File | Khronos glTF Validator 2.0.0-dev.3.10. Zero errori e zero avvisi su entrambi i GLB. |
| Integrità | Per le 83 parti conservate coincidono posizione, normale, UV e tangente espanse per vertice di triangolo e per slot. Stessi limiti, nodo e tre materiali di rivestimento. Stessi byte delle tre immagini di pietra. |
| Nuove parti | Il controllo per posizione trova due lati orientati in versi opposti su ciascuno dei 4.179 spigoli. Volumi con segno positivo, normali e tangenti unitarie, orientamento UV coerente. |
| Reimport in Blender 4.3.2 | Le 213 parti toccano il piano di base entro 16 mm o sono collegate a esso attraverso altri pezzi. Il test usa le intersezioni fra superfici, inclusi gli innesti voluti. Nessuna auto-intersezione rilevata fra triangoli non adiacenti dello stesso pezzo. |
| Soglia | Su entrambe le copie, tutti i 7.912 raggi frontali della griglia interna alla facciata incontrano una superficie. Altri 32 raggi fra le aste misurano la profondità del fondo. Le nove aste si innestano nel telaio. Le basi dei quattro merli passano da 10 mm sopra la cornice a 17 mm al suo interno. |
| Unreal 5.9.0 | **Import NON ESEGUITO.** |
| Prima Discesa | **Riproduzione in gioco NON ESEGUITA.** Nessun esito su navigazione, leggibilità con attori o prestazioni. |

## Punto di contatto da controllare

Nello [script di Valdris](../../scripts/create_valdris_prologue.py#L21-L27) il volume `abyss_facade` ha centro X a 1.530 cm e larghezza su X di 240 cm. Il fronte nominale è quindi a 1.410 cm. Con la [posa prevista](../../scripts/create_valdris_prologue.py#L108-L113) a 1.450 cm e 180°, il fronte delle aste è a 1.444,2 cm, arretrato di **34,2 cm sia prima che dopo**. Le mensole arrivano a 1.408 cm, 2 cm oltre il volume. Sono stime ricavate dallo script e dai vertici, da verificare sull’istanza effettiva. La cavità è cieca e la facciata resta statica. Non cambia il volume o la destinazione del giocatore. Lo scarto fino a circa 17 cm segnalato per #129 riguarda invece la cinta.

## Passaggio a Brendon

Precedenza a [#91](https://github.com/eidolon-game/eidolon-main/issues/91), [#92](https://github.com/eidolon-game/eidolon-main/issues/92) e al playtest. Dopo la revisione, per la prova autorizzata, registrare **PRESO IN CARICO** sul ticket con link alla consegna, SHA e impronta. Simone resta l’unico responsabile dell’eventuale integrazione.

1. Verificare le impronte in una copia della bozza. Importare solo `Descent.glb` in una cartella separata con Court, Hall e Veyr originali e una sola facciata visibile. La [procedura di produzione](../../scripts/first_descent_art.py#L26-L59) controlla i master. Lasciare intatti manifesti e risorse in uso.
2. Verificare metro, pivot, rotazione e sei slot glTF. Isolare le immagini `Entrance10-*` e le istanze dei materiali dai master e da #121. Controllare colore sRGB, normali tangenti, G e B lineari per rugosità e metallicità, ripetizione UV, riflessi e mipmap. Cercare sfarfallio e perdita del bordo delle aste sotto le luci reali.
3. Con gli attori, controllare l’avvicinamento alla soglia, lo scarto dal volume, la camera, il comando di interazione e l’effettiva direzione al rientro. Verificare che il vano cieco non suggerisca un passaggio libero. Non modificare i volumi per questa prova.
4. A macchina, percorso e impostazioni costanti registrare sezioni e chiamate effettive, vertici, memoria e streaming delle immagini, tempi CPU e GPU. Il minor peso del GLB non quantifica il costo in gioco.

Riportare **ESITO** con revisione, ambiente, metodo, valori, prove e difetti, separando import e partita. Per le verifiche assenti usare `NON ESEGUITO`. [Guida operativa](../../docs/coordinamento/guida.md).
