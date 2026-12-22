# Valdris · gli stendardi della Gilda

**Studio 06 di Prima Discesa, in attesa della revisione di Simba.** La [ricetta della facciata](../../Studio/Tools/environment/valdris_court.py#L33-L40) ripete un solo stendardo rigido, in legno cremisi e ottone, ai lati della porta principale. Il triangolo esiste già. L’obiettivo è riconoscere la Gilda dalla piazza e poter leggere il segno da vicino, lungo il rientro a Valdris.

[Ticket #122](https://github.com/eidolon-game/eidolon-main/issues/122) · [diagnosi iniziale](https://github.com/eidolon-game/eidolon-main/issues/122#issuecomment-7935635959) · [GLB di studio](Hall.glb) · [video affiancato di 2 s](proof/approach.mp4) · [misure](proof/checks.json) · [checkpoint](checkpoint.md) · [prova UE da fare](acceptance.md)

## Dal primo sguardo al dettaglio

Aprire ciascun PNG per la risoluzione originale. Entrambe le colonne provengono da GLB reimportati separatamente in Blender 4.3.2. Le distanze indicano la distanza fra camera e punto di mira. La camera è l’unico elemento mobile nel filmato.

| Master di Prima Discesa | Studio 06 |
| --- | --- |
| ![Piazza, gli stendardi originali](proof/square_before.png) | ![Piazza, la coppia in cremisi e ottone](proof/square_after.png) |
| Piazza · 10,95 m · 26 mm | Il cremisi si distingue dal rovere della porta. |
| ![Ingresso originale della Gilda](proof/guild_before.png) | ![Ingresso con i nuovi bordi e sostegni](proof/guild_after.png) |
| Ingresso · 3,67 m · 27 mm | La cornice chiude il campo e lascia libero l’arco. |
| ![Tavola originale a destra](proof/near_before.png) | ![Tavola con barra, collari e bordo profilato](proof/near_after.png) |
| Tre quarti · 2,53 m · 18 mm | I collari legano il pannello alla barra. |
| ![Incrocio nero sulla punta originale](proof/joint_before.png) | ![Vertice raccordato e battuta inferiore](proof/joint_after.png) |
| Vertice · 1,13 m · 27 mm | Il rilievo continuo sostituisce le due aste che si incrociavano. |

## Tre riscontri

1. **Colore.** Il master ripete larghe bande chiare. La revisione riserva alle tavole due porzioni diverse dello stesso atlante, con vena verticale, pochi nodi, leggera usura al bordo e al piede. La vena del legno chiaro segue i lati del triangolo. Sul PNG della piazza la distanza cromatica ΔE76 fra campo rosso e porta cresce da 18,87 a 30,40. All’ingresso passa da 16,97 a 28,31. [verify.py](verify.py) proietta sulla tavola sinistra e su una doga della porta due rettangoli alle stesse quote. Confronta le mediane sRGB convertite in Lab D65. Le coordinate sono nei [risultati](proof/checks.json). È una misura locale in queste luci, senza soglia di accettazione in gioco.
2. **Punta e bordi.** Nel master le aste attraversano il vertice lasciando un rombo nero e 672 triangoli dei due stendardi usano `Hall ashlar`. [standard.py](standard.py) costruisce una sezione continua, con fondo a contatto del pannello, spigolo chiaro, battuta e tre perni. Gli smussi ora seguono i materiali delle parti. Tutte le superfici dello stendardo usano il solo slot esistente `Hall wood crimson`.
3. **Sostegno.** Le barre originali toccano la facciata ai lati ma rimangono 3,5 mm sopra le tavole. Le aste partono 11 mm davanti al legno. Nel candidato i soli elementi che entrano nella muratura sono i quattro attacchi, per 6,63–9,92 mm misurati al centro. Dopo il reimport, per ciascun lato tutte le 24 parti sono connesse agli attacchi tramite contatti fra triangoli. Sono previsti incastri tra pezzi distinti. Il controllo BVH non trova autointersezioni fra facce non adiacenti nel singolo pezzo. Nessun calcolo di collisioni del gioco.

## Costo dell’intera facciata

| Dato glTF | Master | Studio | Differenza |
| --- | ---: | ---: | ---: |
| Triangoli dei due stendardi | 840 | 2 224 | +1 384 |
| Triangoli totali | 21 240 | 22 624 | +6,52% |
| Vertici negli accessori | 39 147 | 42 748 | +3 601 |
| Primitive / materiali | 10 / 10 | 10 / 10 | 0 / 0 |
| Immagini incorporate | 12 | 15 | +3 |
| Byte GLB | 5 626 248 | 6 125 736 | +499 488 (+8,88%) |

La coppia costa 692 triangoli in più per lato. La base 512² JPEG e le due PNG 256² per normale e rugosità/metallo aggiungono 393 216 texel prima delle mipmap. A titolo indicativo sono 1,5 MiB a quattro byte per texel senza compressione. Formato residente, streaming, sezioni e costo GPU restano da misurare in UE. Il margine minimo fra UV e fine della propria fascia è di 5,075 pixel sulla base e circa 2,54 sulle mappe piccole. La coordinata verticale arriva a 1,891 pixel dal bordo della base, nella stessa fascia. Controllare i riflessi e le contaminazioni tra materiali alle mipmap lontane.

## Provenienza e limiti

[build.py](build.py) parte dai byte verificati del [master](../FirstDescent/SM_Descent_Hall.glb) e conserva i 120 triangoli delle due tavole nelle posizioni originali. I 20 400 triangoli rimanenti fuori dal modulo hanno le stesse posizioni, normali, UV0 e tangenti, verificate espandendo gli indici. Invariati nodo, ingombro totale, nove altri materiali e dodici immagini preesistenti. Il [manifest dello studio](manifest.json) distingue le sorgenti dalle prove. Il pacchetto ufficiale non cambia.

[render.py](render.py) riprende trasformazioni, cinque luci e due camere dal [set della corte](../../Studio/Tools/environment/review_first_descent.py#L60-L84), con `Court` e `Descent` originali. Stessa posa, scala, camera, esposizione zero, AgX Medium High Contrast e seme 702 per ogni coppia. Cycles CPU, 32 campioni massimi per PNG, 8 per fotogramma, senza riduzione del rumore. Il cielo nero, la trama delle pietre e la grana della clip restano visibili. Nessun attore nel set. Verifica Khronos glTF Validator 2.0.0-dev.3.10 su entrambi i GLB con zero errori e zero avvisi. **Import UE e partita NON ESEGUITI.**

## Ripetere in una copia della consegna

Dalla radice, con Bash, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2, FFmpeg e ffprobe 7.1.5, DejaVu Sans Bold. Usare lo stesso ambiente per la riproduzione esatta dei byte. Le librerie di compressione e il dispositivo possono cambiare il risultato.

```bash
set -e
d=ContentSource/ReviewGuildStandard
src=ContentSource/FirstDescent/SM_Descent_Hall.glb
tmp=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python -B "$d/build.py" "$tmp/Hall.glb"
cmp "$d/Hall.glb" "$tmp/Hall.glb"
python -B "$d/verify.py" "$d/Hall.glb" "$tmp/checks.json" "$d/proof"
cmp "$tmp/checks.json" "$d/proof/checks.json"
```

Per ricreare anche i confronti nella stessa sessione, senza scrivere nel checkout, usare i comandi seguenti.

```bash
render_guild_study() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
render_guild_study "$src" "$tmp/stills" before still
render_guild_study "$tmp/Hall.glb" "$tmp/stills" after still
render_guild_study "$src" "$tmp/frames" before film
render_guild_study "$tmp/Hall.glb" "$tmp/frames" after film
render_guild_study encode "$tmp/frames" "$tmp/stills"
python -B "$d/verify.py" "$tmp/Hall.glb" "$tmp/replay.json" "$tmp/stills"
```
