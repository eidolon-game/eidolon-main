# Il suolo di Soglia

Nel lotto locale mancava il prato del kit originale. La città ripiegava su una terra a macchie circolari e il selciato finiva con un taglio diritto. La nuova coppia di materiali usa lo stesso riferimento in metri per i due lati di ogni raccordo.

La base è terra sassosa con ciuffi di prato rado, più fitti oltre le mura. Sui sentieri bassi il calpestio scurisce la terra. Sulle strade principali compaiono pietre di selciato consumate. Il margine si interrompe anche dove un edificio, l'orlo o lo stagno spezzano la strada. Gli anelli interi non hanno una cucitura colorata sul primo punto.

Rimangono invariati geometria, navigazione, collisioni e punti di ingresso. Le variazioni del terreno sono calcolate alla creazione della mesh. Il suolo usa quattro campioni di texture e le vie sei. Il costo in gioco va misurato sul PC di destinazione.

## Preparazione locale

I sei originali privati devono trovarsi nella sottocartella `Tex` di `Content_Raw`. Servono le coppie colore e normale di `PHforestground04`, `PHrockyterrain02` e `PavingStones070`. L'importatore controlla tutte le impronte prima di creare asset. Il vecchio selciato viene riusato. Non vengono sovrascritti pacchetti preesistenti.

1. Per i controlli fuori da Unreal, impostare `GOLA_ORIGINALI` sulla radice degli originali e lanciare `python -B tests/test_suolo_cenere.py`. Senza la variabile resta esclusa la prova del lotto privato.
2. Compilare il modulo LaGola e attendere che il PC sia libero nel turno di progetto. Usare `Tools/prepara_suolo_cenere.ps1 -Originali $env:GOLA_ORIGINALI`. Un import unico con altri oggetti può chiamare `prepare` da `Content/Python/gola_suolo_cenere.py` nello stesso comando Python di Unreal.
3. Controllare nel log `[SUOLO_CENERE] PASS 6 texture, 2 materiali`. L'importazione va distinta dalla verifica visiva.
4. Avviare il gioco di prova, rientrare a Soglia e cercare `[TERRENO] Cenere superficie=M_SuoloCenere vie=M_VieCenere` e `[STRADE] selciato=M_VieCenere terra=M_VieCenere`. La presenza di entrambi i materiali abilita il raccordo. Con un lotto incompleto resta il comportamento precedente. Il kit completo di materiali preesistente mantiene la precedenza.
5. Confrontare `atelier_30.png` dopo la compilazione degli shader e una ripresa lungo i vicoli. Controllare i bordi davanti alle case, l'assenza di scacchi e dischi, la continuità del cerchio dei mercati e le transizioni ai piedi dei monti. Ripetere la camminata con gli stessi parametri. Per il confronto con l'aspetto precedente usare `gola.SuoloCenere 0` prima di rigenerare Soglia.
