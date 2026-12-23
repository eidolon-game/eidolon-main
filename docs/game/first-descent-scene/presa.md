# Valdris 02 durante il salto di Kael

[Scena #244](https://github.com/eidolon-game/eidolon-main/issues/244) · [Variante #246](https://github.com/eidolon-game/eidolon-main/pull/246) a `85f59d4f70c459d58480673b0439415c10b3e83c` · [Percorso manuale](README.md)

**Rischio di attraversamento del soffitto.** Nella posa F39,5 del salto, con l'aggancio di studio, la spada arriva 223,08 cm sopra la base della capsula. Se il centro della capsula sale oltre quota 172,92 cm dal pavimento, la spada supera il piano a 300 cm. Brendon può misurarlo sulla copia di #244 anche prima di avere il fendente. Import, collisione effettiva e visibilità in UE 5.9.0 restano da accertare. Il controllo si esegue a parte senza cambiare la revisione di gioco.

## Ripetere fuori motore

Linux, Blender 4.3.2 con NumPy incluso, dalla radice di questa bozza. Usare le tre sorgenti pubbliche. Il controllo rifiuta impronte diverse e non salva il file di studio. Non occorre il corpo del personaggio.

~~~sh
set -eu
d=$(mktemp -d)
git fetch --no-tags origin codex/kael-appoggi-01 codex/asset-quality-valdris-02 codex/kael-jump-source-01
git show 24ec85a2254bcd7f85bc2856681aae01ba4c1fd7:ContentSource/KaelContinuity/Grip/studio.blend > "$d/studio.blend"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$d/ValdrisRecruitSword.glb"
git show 2ad887bb0bdf1381e02682185f36e83bc6752758:ContentSource/KaelJump/A_Kael_Jump.glb > "$d/A_Kael_Jump.glb"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python Tools/FirstDescentScene/grip.py -- "$d/studio.blend" "$d" --table
~~~

Senza `--table` si leggono le sole pose principali. Un'uscita a zero indica che i dati e i controlli di calibrazione consentono il calcolo. Leggere a parte il numero di superamenti e le quote. Il codice non avvia Unreal.

## Dalla mano al cuoio

Per [#208](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7988420852) misuro `inversa(Hand.R in posa) × Valdris in posa × traslazione locale di 15 mm su Z`, vettori colonna. La media di B_Presa fra F30 e F80 definisce l'aggancio. Ogni mezzo fotogramma, su B_Presa, B_Vicino e B_Lontano, lo scarto massimo fra le origini è sotto 0,0005 mm su 303 campioni. In B_Interrotto e B_Mancato lo scarto arriva a 145 mm. La verifica distingue il distacco anche a parità di orientamento.

Per i 17 giunti condivisi con [#151](https://github.com/eidolon-game/eidolon-main/issues/150), genitori coincidenti e differenza massima 0,00000125 fra elementi delle matrici di riposo in metri, dopo conversione della scena glTF a Blender. Lo studio ha 47 ossa. Il [destinatario Windows](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7990955781) non ha le dita dello studio. La mano può apparire aperta anche se l'arma è stabile.

Riferimenti in **spazio modello Blender a riposo**. Le colonne X, Y, Z sono versori locali della spada. Gli ultimi due valori su ciascuna riga sono le coordinate in centimetri dei [due riferimenti #115](https://github.com/eidolon-game/eidolon-main/blob/c29429362a13ff53b868429ceea04cbe0a30da2d/ContentSource/ReviewRecruitSword/acceptance.md).

| Asse | X | Y | Z verso punta | Origine presa +15 mm | Tra le ghiere +12 mm |
|---|---:|---:|---:|---:|---:|
| X | 0,047134 | −0,989841 | 0,134141 | −32,8430 | −32,8833 |
| Y | 0,008826 | −0,133874 | −0,990961 | −9,7927 | −9,4955 |
| Z | 0,998849 | 0,047889 | 0,002426 | 79,8769 | 79,8762 |

Per montare `RecruitGrip_R` sulla copia Windows, verificare pivot originale, lunghezza 102,2 cm, scala unitaria e punta lungo +Z della statica. Rilevare separatamente il cambio di assi dal modello Blender al componente Kael (`B`) e dalla spada Blender alla statica (`S`), compresa la conversione di chiralità. Se gli assi sono ortonormali, la rotazione in spazio componente è `B × [X Y Z] × trasposta(S)`, la posizione è `B × presa`. La rotazione risultante deve avere determinante +1. Applicare l'inversa della trasformazione del vero `Hand.R` a riposo in spazio componente per ricavare il socket relativo. Mai copiare la tabella come angoli UE. Se assi, scala o bind non coincidono, fermare l'aggancio e registrare lo scarto.

Il [componente di #246](../../../Source/Eidolon/Private/FirstDescentScene/FirstDescentSceneComponent.cpp) arretra già la statica di 1,5 cm. La differenza fra i riferimenti è 3 mm lungo la lama. Non sommare i due spostamenti. Controllare presa e mano anche in movimento prima di approvare il socket.

## Quota limite e confronto Windows

Per tutte le 21.736 posizioni delle 12 parti, applico la posa di `Hand.R`, l'aggancio e l'arretramento della statica. Il massimo verticale è relativo alla base della capsula. Su un pavimento a quota zero, la soglia per il centro è `300 + 96 − massimo verticale` in cm. Questo limite geometrico è indipendente dalla gravità. Vale per la posa campionata con mesh a −96 cm, dritta e a scala 1.

| Posa della clip | Massimo verticale (cm) | Centro al limite (cm) | Superamento stimato (cm) |
|---|---:|---:|---:|
| F15, stacco | 239,50 | 156,50 | −60,50 |
| F30 | 234,93 | 161,07 | +12,26 |
| F39,5 | 223,08 | 172,92 | +31,08 |
| F45 | 218,67 | 177,33 | +24,29 |
| F76, contatto | 103,86 | 292,14 | −196,14 |
| F81, assorbimento | 156,48 | 239,52 | −143,52 |

La colonna finale è una previsione. Uso [F15–76 in 0,773 s](../../../Source/Eidolon/FirstDescentScene/SceneRules.h), velocità iniziale 500 cm/s, [gravità ipotetica 980 cm/s², margine 108 cm](https://github.com/eidolon-game/eidolon-main/issues/93#issuecomment-7920037910). Al contatto teorico della capsula col soffitto annullo la velocità verticale e simulo la caduta fino al rientro, con atterraggio imposto a F76. Dopo F76 considero l'intero recupero anche se il movimento può interromperlo. Stimo **55 campioni oltre il piano su 163**, da F26 a F53 inclusi. Massimo a circa 0,310 s dallo stacco. Le chiavi sono distanziate di mezzo fotogramma sulla clip a 60 fps. Tempi fisici e campioni renderizzati possono divergere.

1. Brendon, sulla copia di #244, saltare in piano lontano da pareti e architrave. Misurare nello stesso frame posa effettiva della clip, quota del centro rispetto al suolo, piano inferiore del soffitto e massima quota dell'arma trasformata. Registrare prima intersezione e massimo, oppure margine minimo. Ripetere a 30 e 60 fps.
2. Conservare la ripresa dalla camera di Kael con audio. La vista laterale serve alla diagnosi. Controllare il ritorno alla corsa e la mano all'atterraggio. Registrare separatamente il caso vicino al muro. Nessun dato privato su GitHub.
3. Se l'intersezione è confermata con assi e presa corretti, inviare ad Animazione posa, margine mancante e tempi del salto armato. Riesaminare il gesto del braccio lasciando invariati fisica, camera, lama e aggancio. Non ridimensionare l'arma. Una posa corretta va riprovata sulla stessa traiettoria prima di chiudere il difetto.
