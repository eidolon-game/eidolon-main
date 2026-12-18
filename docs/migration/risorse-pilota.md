# Risorse della Gola e di Prima Discesa

Controllo del 18 dicembre 2026 su Windows. Base comune [c9c0f41](https://github.com/eidolon-game/eidolon-main/tree/c9c0f411686c8f8e4931cb9db8f4378897ef9cd6), Unreal Engine 5.9.0. Questa revisione aggiunge strumenti e prove di conservazione. Il codice di gioco, le mappe e i salvataggi rimangono invariati.

## Kael

I due GLB rigenerati sono identici alle impronte registrate da Simone. Restano nella consegna privata. Il contenitore ZIP d’origine rimane non verificato.

| File | SHA-256 | Clip |
| --- | --- | --- |
| Kael.glb | `0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f` | Idle, Walk |
| Kael_Guild15.glb | `a1864c9eab12b86b7e7527bb5c2640a2c3d2b55a87d7dd822955a8c965b231d2` | 8 |
| Kael_Guild15_Fit.glb | `2225dd9454c879133f364a24a4d8cc270a4782c055d372a63872a720b4f876c7` | 8 |

Per ripetere il recupero usare una copia privata del [pilota Tools](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) alla revisione indicata, su un volume con spazio per i modelli. Conservare COPYRIGHT.md, LICENZE.md e i documenti dei dati CC0. Estrarre i blob senza conversioni di fine riga. Verificare che la directory di esportazione R03 sia vuota. Usare Python 3.13 con NumPy 2.3.5 e SciPy 1.17.0, come in requirements.txt, senza disattivare le asserzioni. In una prima prova con NumPy 2.3.4 e SciPy 1.18.1 le sei clip aggiunte avevano impronte diverse e quella copia è stata esclusa.

Dalla radice della copia Tools, con il modello sorgente in `pilot/export/Kael.glb`, eseguire i comandi nell’ordine indicato. Arrestarsi al primo errore. Conservare i JSON del checkpoint per il confronto indipendente. Se la generazione ha scritto rapporti, usare una seconda copia incontaminata del pilota per il controllo finale inserendovi solo i due GLB generati.

~~~powershell
python -B pilot/r03/src/action.py
python -B pilot/r03/src/fit_detail.py
python -B pilot/r03/src/verify.py --check
~~~

Con la seconda copia abbiamo confrontato la geometria, la gerarchia e i dati animati con 21 rapporti JSON originali. PASS per entrambi i modelli. La traiettoria Guild15 misura 5,39999 m su 721 campioni in 15 secondi. I dati delle riprese, degli appoggi e dei tessuti sono quelli di Simone. Il controllo non equivale a una nuova ripresa in Unreal.

Da eidolon-main eseguire `python -B Tools/verifica_kael.py CARTELLA_GLB` sui due file. Il controllo verifica anche le impronte delle singole sequenze contro [il riferimento indipendente](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/r03/proof/independent/clip_hash_a1864c9e.json). PASS per Idle, Walk, Guild15, Start, Stride, TurnLeft90, Approach e Brake su entrambi i modelli, con 17 articolazioni. L’importazione, il movimento e la visibilità del personaggio in Prima Discesa richiedono ancora una prova in gioco.

## Kit di revisione

Da eidolon-main usare `python -B Tools/verifica_kit.py COPIA_GIT_TOOLS`. Serve una copia Git con i due commit, anche bare. La lettura avviene direttamente dagli oggetti Git.

| Commit di eidolon-tools | Indice SHA-256 | Riscontro |
| --- | --- | --- |
| [d9d1237](https://github.com/eidolon-game/eidolon-tools/tree/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/previews/review_visual) | SHA256SUMS · `6998eef515d0940f34219ef87457055f434fb1d4f694a90d6cae98a89f3f100c` | PASS per 366 file di 24 gruppi, 420.841.742 byte. Solo README.md fuori elenco oltre all’indice. |
| [4b893e2](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) | CHECKPOINT.sha256 · `16bdedbf04ff254e774f724e244a272ef9205ad226dfe8f0cb1dbe0704b6b4ba` | PASS per 139 file, 255.971.030 byte. |

I 14 file pubblici di R12 sono inclusi nella prima verifica. Il [passaggio di consegne](https://github.com/eidolon-game/eidolon-tools/blob/d9d1237f2f1f16bcac4c658a4134f08762f03a9d/docs/handoff/review-checkpoint-embers.md) distingue il braciere del kit dalla risorsa preesistente. Lo ZIP privato e la scena di posizionamento restano non verificati. La variante da valutare resta separata dal modello usato in gioco. Per ripetere le prove su dati alterati o troncati eseguire `python -B tests/risorse_pilota.py`.

## Ripristino della Gola

La consegna privata Ripristino-c9c0f411686c comprende 2.713 file per 2.157.358.720 byte. PASS dopo copia in una cartella vuota e confronto con la copia di collaudo. Conservare a parte i 2.339 originali grezzi. Gli indici del ripristino sono distinti da quelli precedenti perché includono gli ultimi pacchetti degli effetti.

| Indice | File | SHA-256 |
| --- | --- | --- |
| pacchetti.json | 2.710 | `d04d174b4a76896503d924bacf5540c8c1be1de9f9c13a1ad1048e4eaf083915` |
| dati-gola.json | 3 | `09f430044e11c3591069f7b700d2497dae75e717a9c772abd77fc1ca0bfa069f` |

Per recuperare le risorse usare un nuovo checkout della base indicata, con Unreal chiuso. Confrontare prima gli indici con queste impronte. Dalla radice del checkout eseguire i due comandi puntando alla consegna privata.

~~~powershell
python -B Tools/ripristina_consegna.py CONSEGNA/Risorse CONSEGNA/pacchetti.json
python -B Tools/ripristina_consegna.py CONSEGNA/Risorse CONSEGNA/dati-gola.json --dati-gola
~~~

Per tornare indietro riprendere il checkout precedente e conservare separatamente il tentativo. Per annullare gli strumenti e i documenti usare il revert del merge relativo su un ramo di revisione. Nessun pacchetto privato è incluso nella PR.
