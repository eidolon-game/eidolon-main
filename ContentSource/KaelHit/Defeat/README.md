# Kael e Strisciante · sconfitta sul morso

[Camera di combattimento simulata](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Scena](studio.blend) · [Controlli](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** su quattro ingressi preparati. La posa in cui Kael cede sulle gambe e il rientro visivo dello Strisciante sono proposte. La sconfitta del giocatore è immediata. Nel [codice di riferimento](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L536-L543) il movimento è disabilitato e la guardia termina. Il Tick del nemico ritorna senza iniziare un altro preavviso. Nessuna caduta fisica, arma lasciata a terra o attesa aggiunta prima della sconfitta. La ripresa da checkpoint è da provare in Unreal.

![Contatto, cedimento e arresto](proof/contact.jpg)

## Quattro ingressi, un solo impatto a F97

| Caso | Distanza e angolo | Velocità al morso | Salute e difesa | Dente–stivale | Deriva suola massima |
|---|---|---:|---|---:|---:|
| Guardia | 140 cm, 0° | 0 | 3, F e 12 stamina | 0,019 mm | 0,0024 mm |
| Esaurita | 125 cm, 0° | 0 | 12, F e 11,99 stamina | 0,019 mm | 0,0023 mm |
| Passo | 117 cm, +12° | 49,21 cm/s | 12, senza guardia | 0,187 mm | 0,0076 mm |
| Opposto | 123 cm, −16° | 56,24 cm/s | 12, senza guardia | 0,240 mm | 0,0083 mm |

A arresta il corpo sul fotogramma del danno. B conserva lo stesso ingresso e ferma subito il centro. Il peso passa dalle anche alle ginocchia, il busto si piega e il capo termina il gesto dopo il petto. La mano segue la caduta del gomito senza staccarsi dall'impugnatura #115. Il bacino scende di 277 mm e il capo di 340–343 mm. Dopo F152 la posa è ferma. Lo Strisciante conclude il rientro visivo su una curva preparata. Non riceve nuovi dati sulla posizione del bersaglio.

### Correzione del passo a +12°

1. Per l'azione [Moving](../Moving/README.md) Kael continuava a muoversi dopo il danno. Nella variante A con arresto il controllo interno aggiunto rileva 38 istanti di incrocio della testa con una o entrambe le zampe anteriori, 46 coppie istante e zampa. Il problema della stessa azione originale resta documentato separatamente dal contatto col giocatore.
2. Il controllo intermedio Mix combina il cedimento B con quel rientro del mostro. F116,5–123 contiene 27 istanti con incroci sul giocatore, 59 conteggi sommando i diversi strati. In A la posa congelata non ha questo secondo contatto.
3. B anticipa il ritiro del torace fino a 81 mm e risolve nuovamente le sei zampe rispetto alle impronte. Ruota il piano delle ginocchia anteriori e compensa sul piede. Zero istanti con incrocio su entrambe le verifiche di B. A fine sequenza la separazione fra parti inferiori e mostro lungo il corridoio supera 19 cm nei quattro casi.

### Misure e limiti

- A 480 Hz, 194 posizioni delle suole di R02 entro 2 mm dal piano. Tetto di regressione 0,01 mm in XY come in Moving, quota minima ammessa −0,03 mm per includere l'errore della rotazione interpolata fra chiavi. Per ogni zampa 24 vertici a 240 Hz, deriva ammessa entro mezzo millimetro pari alla fascia di appoggio. Almeno tre zampe a terra, deriva massima 0,00052 mm.
- A 240 Hz dal colpo le rotazioni di Kael cambiano al massimo di 1,173° per campione e la punta teorica a 91 cm di 18,56 mm. Limiti di 1,3° e 20 mm, circa un arco di 1,26° a tale raggio. Per il rientro del nemico si conserva l'inviluppo della raccolta rapida di Moving sotto 7° per campione. Il massimo misurato dopo il colpo è 3,97° arrotondato per eccesso. Riscontro della presa entro 0,005 mm e delle matrici tra scena snella e completa entro 0,000005 per coefficiente, oltre l'errore numerico atteso.
- BVH fra i triangoli del mostro e gli strati inferiori di Kael selezionati a F97 sotto i 55 cm. Base 60 Hz, 240 Hz fra F88 e F132, 480 Hz fra F88 e F102, 1.056 vertici dei denti entro la soglia già usata di 0,31 mm per il punto più vicino. Mandibole e testa contro le sei zampe a 240 Hz e a 480 Hz fra F80 e F102. Arma contro mostro a 240 Hz. Arma contro corpo e dita e coppie selezionate fra mani e indumenti da F64 a F156 a 120 Hz. Nessun incrocio rilevato nei campioni B di queste coppie. Restano fuori l'orlo iniziale del pilota, le altre coppie interne e gli intervalli fra campioni.
- 48 prove isolate C++ a 30, 60 e 120 Hz. Stamina controllata al tick del danno, risoluzione letale, sopravvivenza con 0,01 salute, immunità e copertura. Il test usa la distanza al colpo. L'arrivo laterale si misura in Blender. Verificati difesa, movimento disabilitato, rifiuto di F, Q, leggero, pesante e ulteriore danno, assenza di riarmo per due secondi dopo la sconfitta.
- Filmati da F65 a F171, 30 fps, 1× e ⅓× per ripetizione. Simulazione della camera #246 a 235 cm dietro, 160 cm di lato, quota 156 cm, inclinazione −10°, 90° orizzontali. Dettaglio da due lati dopo il morso.

**Sviluppo e Brendon** devono decidere se mantenere visibile il cedimento prima della schermata terminale e consentire il rientro estetico del nemico a logica ferma. Verificare in UE 5.9.0 su copia separata a 30 e 60 fps la stessa sequenza, l'assenza di un altro attacco e il ripristino di corpo, comandi e guardia al checkpoint. Nessun export.

## Ripetere

In studio.blend scegliere una riga, per esempio Passo. Assegnare B_Passo a Kael, Centro_Passo a Passo, Mira_Passo a Bersaglio e Morso_Passo a CrawlerRig. Per A scegliere A_Passo e Prima_Passo. Solo Passo cambia anche la traccia del nemico. Per Mix usare B_Passo e Prima_Passo. Il generatore crea anche Arresto_R02.blend con la pelle del pilota.

Eseguire in una copia di #236 con W assoluta ed esterna, il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
base=e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon
git show "$base/EidolonCharacter.cpp" > "$W/Character.cpp"
git show "$base/EidolonMeleeReach.h" > "$W/Reach.h"
git show "$base/EidolonArenaEnemy.cpp" > "$W/Enemy.cpp"
path=3d7f705c9d3d2cfd87dd54d02805b5ccd5c76f56:ContentSource/KaelContinuity
mkdir -p "$W/k/UpperBody" "$W/k/Armed" "$W/k/Heavy"
for file in motion.py UpperBody/motion.py UpperBody/verify.py Armed/glb.py Armed/build.py Armed/verify.py Armed/studio.blend Heavy/studio.blend Heavy/build.py Heavy/review.py Heavy/verify.py
do
    git show "$path/$file" > "$W/k/$file"
done
git show "$path/review.py" > "$W/stage.py"
git show 28d3706785a8804af66744230894e4f8f6a8044f:ContentSource/KaelHit/Reach/studio.blend > "$W/Reach.blend"
git show 85f59d4f70c459d58480673b0439415c10b3e83c:ContentSource/FirstDescentRig/SK_CrawlerStrike.glb > "$W/Crawler.glb"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/ValdrisRecruitSword.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
mkdir -p "$W/prior"
for file in build.py verify.py
do
    git show d00147a54f52bc85f66838d048b7ebc14744c804:ContentSource/CrawlerWarning/Counter/"$file" > "$W/prior/$file"
done
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in --cache --exchange --mixed --skin --gait --assemble
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- "$run" "$W"
done
python -B review.py "$W"
~~~
