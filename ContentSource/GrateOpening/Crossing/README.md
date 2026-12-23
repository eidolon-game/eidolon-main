# Varco · sprint di Kael e apertura breve

[Camera di studio](proof/game.mp4) · [Passaggio ravvicinato](proof/close.mp4) · [Pose](proof/contact.jpg) · [Controlli](proof/checks.json) · [Ticket #213](https://github.com/eidolon-game/eidolon-main/issues/213)

Con Kael R02 già a 650 cm/s a 3,50 m dal centro, la B di #214 attraversa il corpo tra F54,75 e F70. Qui compare in A. In B la grata si sgancia in 3 frame, apre in 37, batte a F64 e conserva il ritorno smorzato. Il polso, gli stivali e gli abiti sono quelli della B di #230. I filmati seguono il tratto di sprint costante F105–165 di #230, qui F24–84 a 60 Hz. Le due metà usano lo stesso moto e gli stessi triangoli in una scena di studio a luce semplificata. Il file [studio.blend](studio.blend) conserva anche la fine dell'assestamento. La copia locale Passaggio_R02.blend ricostruisce il tratto in coppia.

A 240 Hz fra F46 e F77 si osservano 60 istanti con incrocio in A e zero in B su 17 mesh deformate. Margine minimo di B tra rettangolo del battente e capsula di raggio 42 cm di 96,2 mm. Errore XY del perno inferiore a 0,001 mm, soglia 0,01 mm per l'interpolazione lineare dell'arco. Nessun incrocio con la pietra dopo lo sgancio. La base da chiusa entra già nel pavimento come in #214. Ultima intersezione rilevata a F25,25. Picco della rotazione breve 204,37°/s, da valutare in rapporto al peso visivo della grata.

## Limiti della prova

Su 54 traiettorie di riferimento, 14 consentono l'apertura precedente, 11 ulteriori consentono la breve. Nelle altre 29 conservare come confronto la scomparsa istantanea della preview. La soglia è lo spostamento massimo relativo fra due campioni distanti mezzo passo di misura, più 2 mm di margine numerico. È prudenziale per queste traiettorie rettilinee. Lo scarto fra 14 e 15 nella prova precedente viene dal margine richiesto. Le traiettorie a 850 cm/s sono prove di ingombro a velocità costante, non la fisica di Q. Ripasso, frenata e deviazione a destra lasciano luce nella simulazione aggiuntiva. Una deviazione verso il perno entra nel volume.

Questa scelta si basa sulla traiettoria nota a posteriori. In gioco una deviazione può invalidarla. Sviluppo deve decidere evento, perno, interruzione e ripristino senza rallentare il personaggio. Non applicare incondizionatamente la curva breve. Nessuna modifica alle collisioni. Stato verificato in Blender limitato alla simulazione. Esportazione, import UE e partita non eseguiti.

## Riproduzione

Usare una copia di lavoro, Blender 4.3.2 con NumPy, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. W è una cartella assoluta esterna con [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore. Rispettare le licenze del pilota e i diritti del progetto. Verificare le impronte prima di rigenerare, la serializzazione di Blender può variare.

~~~bash
sha256sum -c SHA256SUMS
git show 6032bc5afb3110bbb481b1d32c3c51f688285a91:ContentSource/KaelSprint/Sprint.blend > "$W/Sprint.blend"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:ContentSource/ReviewGrate/Grate.glb > "$W/Grate.glb"
cp ../../FirstDescent/SM_Descent_Catacombs.glb "$W/Shell.glb"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
~~~
