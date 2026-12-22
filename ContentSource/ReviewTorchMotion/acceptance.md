# Torcia · condizioni di verifica

[Ticket #132](https://github.com/eidolon-game/eidolon-main/issues/132) · [Origine e confronto](README.md) · [Rapporto](proof/checks.json) · [Indice](checkpoint.md)

## Riscontri in Cloud

| Prova | Risultato |
| --- | --- |
| Provenienza | Corpo della funzione e file `art.js` presenti nel bundle del prototipo web a parità di testo. SHA-256 e blob Git nel [manifesto](manifest.json). Il campionatore isola solo `torch()` e la funzione casuale deterministica. Nessun avvio del prototipo. |
| Riferimento | GLB B della [prima consegna](https://github.com/eidolon-game/eidolon-main/blob/e3d8e358db1bd331599458f4845b0dbbb5770b8c/ContentSource/ReviewTorchMotion/README.md) con SHA-256 bloccato in [verify.py](verify.py). C rigenerato da [build.py](build.py) e confrontato byte per byte. [Misure di entrambe le versioni](proof/checks.json). |
| Integrità glTF | Khronos glTF Validator 2.0.0-dev.3.10, zero errori e zero avvisi per B e C. Un solo materiale, un’immagine e una clip per GLB. Nessuna camera, luce o armatura esportata. |
| Reimport Blender 4.3.2 | Controllati i vertici deformati, la traslazione e la scala delle scintille e in C anche i vertici dei nuclei, contro i canali nel GLB ogni 1/48 s, 151 istanti per file. Scarto massimo per componente inferiore a 0,000001 nelle rispettive unità. Collegamenti di alfa e colore emissivo presenti. Forze emissive 6 in B e 4 in C. Sette azioni Blender in B, tredici in C. |
| Movimento | In entrambi i GLB tutte le curve hanno valori identici alle chiavi 0 e 75. Nell’ultimo passo di C il massimo spostamento di un vertice della fiamma è 71,7 mm contro 79,2 mm al 95º percentile dei passi. Le misure includono il bordo invisibile. La chiusura in posizione lascia da valutare la continuità della velocità. |
| Scintille | Dodici ritorni per ciclo. Alla chiave prima e dopo ogni ritorno e a metà interpolazione la scala lineare massima di C equivale a meno di 0,005 mm per unità locale. Il raggio relativo del nucleo scende fino allo 0,4%. Le dimensioni del supporto trasparente includono margini invisibili. |
| Filmato | H.264, 1.248 × 920, 75 fotogrammi, 24 fps. Sei riquadri fissi da 416², etichette esterne. Tutte le 75 transizioni, compreso il raccordo, variano di oltre 18 livelli di luminanza in almeno tre pixel della zona fiamma in ogni riquadro. La stessa misura media sul muro resta sotto 0,001 livelli. [Criterio di lettura della sagoma](README.md#forma-e-movimento). |
| Unreal 5.9.0 e partita | **NON ESEGUITI.** Nessuna collocazione o integrazione nella mappa. |

## Verifica proposta a Brendon

Dopo revisione di Simba, solo se autorizzata e nel rispetto di [#91](https://github.com/eidolon-game/eidolon-main/issues/91) e del playtest in corso. Registrare **PRESO IN CARICO** sullo stesso ticket con il link a **CONSEGNATO**, il commit e lo SHA-256. Simone resta responsabile dell’eventuale integrazione.

1. Verificare le impronte. In un’area isolata controllare unità e pivot. L’origine è il piede del supporto di laboratorio. La fiamma inizia intorno a 1,12 m. Il file contiene solo l’effetto. Le coordinate dell’istanza Canvas non sono una posa nella mappa.
2. Importare in cartelle separate. B e C condividono nomi con dati diversi. Controllare i dodici morph target della fiamma senza scheletro, i sei nodi con traslazione e scala e la deformazione indipendente di ogni nucleo. Cercare azioni sovrascritte, deformazioni perse o segni di ritorno visibile alle chiavi 0, 14, 74 e 75 e su almeno tre cicli.
3. Verificare `BLEND`, doppia faccia, alfa lineare, colore sRGB, mipmap e compressione di `Torch11-heat`. La stessa immagine RGBA alimenta colore emissivo e alfa di base. L’RGB di base ha fattore zero. Se `KHR_materials_emissive_strength` viene ignorata, l’emissione può risultare molto più debole. Verificare il fattore 4, l’esposizione automatica e il comportamento con le luci reali. Il muro illuminato del set dipende dalla luce fissa.
4. Confrontare fronte, lati e retro a 1,25, 2,45 e 4,50 m anche con attori e sfondi chiari. Cercare bordi netti, salti di ordinamento fra superfici curve, giunzioni con il supporto, contaminazioni fra zone dell’atlante ai mip bassi e scomparsa delle scintille. Controllare la leggibilità con movimento ridotto. Misurare tempo CPU e GPU, memoria, chiamate di disegno e costo dei pixel ridisegnati per trasparenza, per una e più istanze se previste.
5. Registrare **ESITO** con revisione, ambiente, metodo, prove e difetti. Distinguere import e partita e indicare `NON ESEGUITO` per ogni controllo omesso. [Guida operativa](../../docs/coordinamento/guida.md).


## Limite del prototipo e passaggio nativo

Il GLB è un **fallback**. In primo piano restano visibili alcune pieghe e l’incrocio ripetuto dei filamenti. L’atlante segue la deformazione delle superfici, il disegno torna identico ogni 3,125 s e il decadimento della luce delle scintille è simulato dalla riduzione dell’area brillante. Il materiale non anima la potenza per particella. Nessuna simulazione volumetrica o equivalenza con Niagara dimostrata.

Se al cambio di angolo si leggono i piani, si perde il moto o il costo supera il budget di scena, conservare C come riferimento visivo. Per un effetto nativo separato servirebbero emissione e opacità per età della particella, variazioni di fase fra istanze, erosione della parte alta nel materiale, dissolvenza sulla profondità ai contatti, gestione delle distanze e misura dell’overdraw. Ripetere lo stesso confronto con catture dal motore dopo l’autorizzazione. Nessun sistema nativo creato qui.
