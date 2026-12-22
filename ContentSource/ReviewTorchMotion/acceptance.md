# Torcia · condizioni di verifica

[Ticket #132](https://github.com/eidolon-game/eidolon-main/issues/132) · [Origine e confronto](README.md) · [Rapporto](proof/checks.json) · [Indice](checkpoint.md)

## Riscontri in Cloud

| Prova | Risultato |
| --- | --- |
| Provenienza | Corpo della funzione e file `art.js` presenti nel bundle del prototipo web a parità di testo. SHA-256 e blob Git nel [manifesto](manifest.json). Il campionatore isola solo `torch()` e la funzione casuale deterministica. Nessun avvio del prototipo. |
| Trasposizione di controllo A | Riscontro numerico sui 76 campioni originali. Corrispondono vertici dei tre triangoli, centro e raggi dell’ovale e centri e raggi delle sei scintille, applicata la scala della prova. Gli aloni Canvas si vedono nel [riferimento 2D](proof/source.png). |
| Integrità GLB | Khronos glTF Validator 2.0.0-dev.3.10, zero errori e avvisi per A e B. Rigenerazione con confronto binario del candidato. Un’animazione per GLB, nessuna camera, luce o armatura esportata. |
| Reimport Blender 4.3.2 | [verify.py](verify.py) confronta vertici deformati, traslazione e scala delle scintille con i canali del GLB in 151 istanti, ogni 1/48 di secondo. Scarto massimo per componente inferiore a 0,000001 nelle unità considerate. Sette azioni dopo l’importazione, una per la fiamma e sei per le scintille. |
| Geometria | La sola fiamma B ha 824 triangoli. Tutti gli spigoli hanno due versi opposti e l’area minima nei campioni è 27,39 mm². I quattro corpi luminosi si sovrappongono intenzionalmente. Profondità minima complessiva 202,84 mm. |
| Movimento | B chiude il ciclo alla chiave 75 con gli stessi vertici, posizioni e scale della chiave 0. Per ciascuno dei 12 ritorni è stato misurato il raggio massimo alle due chiavi e a metà interpolazione. Resta sotto 0,003 mm. Nel passaggio 74 → 75 lo spostamento massimo di un vertice è 38,36 mm. Il 95º percentile dei massimi per fotogramma è 48,62 mm. Il controllo esclude un salto anomalo in questa misura. Non dimostra continuità della velocità. |
| Filmato | Due import indipendenti, pose lette dal GLB, camere fisse e stessa illuminazione. Decodifica di 75 fotogrammi H.264 a 24 fps. La luminosità del centro e quella di una zona del muro si controllano separatamente. |
| Unreal 5.9.0 | **Import NON ESEGUITO.** |
| Prima Discesa | **Riproduzione in gioco NON ESEGUITA.** Nessuna posizione o integrazione proposta come definitiva. |

## Verifica proposta a Brendon

Dopo revisione di Simba, solo se autorizzata e nel rispetto di [#91](https://github.com/eidolon-game/eidolon-main/issues/91) e del playtest in corso. Registrare **PRESO IN CARICO** sullo stesso ticket con il link a **CONSEGNATO**, il commit e lo SHA-256. Simone resta responsabile dell’eventuale integrazione.

1. Verificare le impronte. In un’area isolata controllare unità e pivot. L’origine è il piede del supporto di laboratorio. La fiamma inizia intorno a 1,12 m. Il file contiene solo l’effetto. Le coordinate dell’istanza Canvas non sono una posa nella mappa.
2. Controllare se l’importatore conserva l’animazione dei 12 morph target senza scheletro e i canali di traslazione e scala di sei istanze della stessa mesh. Verificare 0, 14, 74 e 75, poi almeno tre ripetizioni. Se rimane un effetto statico, documentare il limite prima di considerare un adattamento tecnico separato.
3. Verificare alfa in `BLEND`, doppia faccia, canale colore sRGB, forza emissiva `KHR_materials_emissive_strength` pari a 6 e mipmap di `Torch11-heat`. Controllare sovrapposizioni, ordinamento, aloni, scintille durante il riciclo, esposizione automatica, visibilità laterale e leggibilità degli obiettivi. La luce sul muro nel filmato è costante e appartiene al set.
4. Misurare tempo CPU e GPU, memoria delle deformazioni, costo della trasparenza e chiamate di disegno per un’istanza, poi più istanze se previste. Controllare la resa a distanza e con movimento ridotto. Le sette istanze di mesh non predicono le chiamate effettive.
5. Registrare **ESITO** con revisione, ambiente, metodo, prove e difetti. Distinguere import e partita e indicare `NON ESEGUITO` per ogni controllo omesso. [Guida operativa](../../docs/coordinamento/guida.md).
