# Prima Discesa · La porta di casa Veyr

**Studio 08 in Blender** · [Ticket #126](https://github.com/eidolon-game/eidolon-main/issues/126) · [Avvicinamento affiancato, 2 s](proof/return.mp4) · [GLB](Veyr.glb) · [Misure](proof/checks.json) · [Prova da fare in Unreal](acceptance.md)

La facciata è già a Valdris vicino al [punto di partenza](../../scripts/create_valdris_prologue.py#L15-L25). Durante il ritorno, nel tratto **H, da 3 min 25 s a 3 min 45 s** della [proposta di regia #111](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md), il giocatore deve ritrovare la porta dalla piazza e seguire la maniglia. È un tempo di progetto. L'apertura citata nella proposta non esiste come clip nel master. Questo studio riguarda il battente chiuso.

## Confronto sul GLB reimportato

Ogni coppia usa stessa posa, scala, inquadratura, esposizione e luci. Aprire i PNG per vedere il dettaglio. La facciata è quella originale, con panca vuota nello stato precedente alla rivelazione.

| Master | Studio 08 |
| --- | --- |
| [![Piazza nel master](proof/square_before.png)](proof/square_before.png) | [![Piazza con il nuovo battente](proof/square_after.png)](proof/square_after.png) |
| [![Rientro nel master](proof/return_before.png)](proof/return_before.png) | [![Rientro verso la presa in bronzo](proof/return_after.png)](proof/return_after.png) |
| [![Tavole del master sotto l’arco](proof/leaf_before.png)](proof/leaf_before.png) | [![Raccordo del battente sotto l’arco](proof/leaf_after.png)](proof/leaf_after.png) |
| [![Presa originale a blocchi](proof/ring_before.png)](proof/ring_before.png) | [![Presa continua e piastra fissata](proof/ring_after.png)](proof/ring_after.png) |

### Cosa cambia

1. **Presa.** Nel [master](../FirstDescent/SM_Descent_Veyr.glb) dodici blocchetti disegnano un cerchio interrotto. La piastra rimane staccata dal legno di 18,5 mm. Ora un solo anello passa nella sede superiore. La parte bassa, dove si appoggia la mano, è più piena e lucidata. La piastra entra di 6 mm nel legno. Centro della presa invariato a (0,463 · 1,075 · 0,252) m negli assi glTF.
2. **Profilo.** Le sommità delle otto assi formavano gradini. Sei tavole tagliavano la pietra. Ora ciascuna segue l’arco con quattro tratti e uno smusso di legno. Le estremità rimangono 10 mm all’interno del raggio nominale di 728 mm. Il test sulle superfici reali reimportate non rileva intersezioni con la facciata restante. Fibre verticali deviate attorno ai nodi, ombreggiatura sotto il ferro e deposito alla base distinguono il battente dalle persiane.
3. **Bandelle.** Alle barre rettangolari con smussi di pietra subentrano due bandelle rastremate con cerniera, terminale a punta e bordo brunito. Rimangono i dieci chiodi, alle quote del [sorgente](../../Studio/Tools/environment/build_first_descent.py#L120-L165). I piccoli ribattini sulla piastra della presa sono nuovi.

[Diagnosi registrata prima della modifica](https://github.com/eidolon-game/eidolon-main/issues/126#issuecomment-7936506870). Le forme restano stilizzate. In primissimo piano si distinguono ancora le facce del manicotto e dei chiodi. La sede ingloba la parte alta dell’anello per dare continuità visiva alla ferramenta statica. Non è articolata.

## Lettura in avvicinamento

La vista dalla piazza riprende camera e tre luci della [prova Veyr](../../Studio/Tools/environment/review_first_descent.py#L86-L101), a circa 6,2 m dalla presa. Per il rientro ho riportato in pianta lo scarto tra [facciata](../../scripts/create_valdris_prologue.py#L108-L113) e `veyr_reveal_door`. La camera di studio è a (2,50 · −2,80 · 1,63) m in Blender, a circa 3,3 m dalla presa. Altezza, ottica e puntamento sono scelte di studio. Le altre due viste isolano profilo e ferramenta. La [clip](proof/return.mp4) affianca i due GLB fermi durante lo stesso movimento della camera, 48 fotogrammi a 24 fps.

| Vista | Diametro proiettato sulla linea centrale | Differenza di luma prima | Dopo |
| --- | ---: | ---: | ---: |
| Piazza | 33,88 px | 53,40 | 93,26 |
| Rientro | 43,00 px | 83,81 | 93,97 |
| Frontale | 41,08 px | 62,78 | 91,85 |
| Presa | 345,53 px | 70,23 | 96,00 |

[Metodo](verify.py) · Su ciascun PNG, proiezione dello stesso arco inferiore da 215° a 325° ai raggi di 97 mm e 50 mm. Si sottrae la mediana della luma interna da quella della presa, su pixel distinti, scala 0–255. È una misura locale del contrasto in questa luce. Le superfici visibili attraverso l’anello, incluse le ombre, incidono sul risultato. La prova con giocatori rimane aperta.

## Costo e provenienza

| Voce | Master | Studio 08 | Variazione |
| --- | ---: | ---: | ---: |
| Triangoli del battente | 1.980 | 2.432 | +452 |
| Triangoli dell’intera facciata | 14.340 | 14.792 | +3,15% |
| Vertici indicizzati glTF | 27.200 | 28.164 | +964 |
| Primitive / materiali | 9 / 9 | 9 / 9 | 0 |
| Immagini / texel di base | 12 / 3.145.728 | 12 / 3.145.728 | 0 |
| GLB in byte | 5.010.228 | 4.068.184 | −942.044 |

[Manifest originale](../FirstDescent/manifest.json) · [Manifest di studio](manifest.json) · [Impronte](SHA256SUMS) · [Checkpoint](checkpoint.md)

[build.py](build.py) controlla l’impronta del master, riconosce i 33 solidi originali per posizione e riassembla la copia completa. [door.py](door.py) genera il battente e sei mappe procedurali. La ferramenta usa tre immagini 512 × 512. Il legno privilegia il colore 512 × 1024, con normali e rugosità/metallicità 256 × 512. I nuovi colori usano JPEG, le altre mappe PNG. Si riusano i due slot già esclusivi della porta. Peso compresso e memoria in gioco sono misure diverse.

Restano identici i dati espansi per vertice dei 12.360 triangoli esterni al battente, sette materiali, sei immagini, nodo, ingombro e scena glTF. Il controllo include posizioni, normali, UV e tangenti. Gli strumenti di lettura GLB, profilatura e verifica riprendono il [precedente studio originale della Gilda](https://github.com/eidolon-game/eidolon-main/tree/fb97d0805950ce320ae9d89e30029aa21f6d7930/ContentSource/ReviewGuildStandard). Nessun elemento della Gilda viene inserito nel modello.

## Riproduzione fuori motore

Dalla radice del checkout contenente la bozza, con Bash, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, Blender 4.3.2, FFmpeg e ffprobe 7.1.5 e DejaVu Sans Bold. Il [set](render.py) usa Cycles CPU, AgX, 32 campioni per i PNG e 8 per la clip. Generare in una directory nuova.

```bash
set -e
d=ContentSource/ReviewVeyrDoor
src=ContentSource/FirstDescent/SM_Descent_Veyr.glb
out=$(mktemp -d)
(cd "$d" && sha256sum -c SHA256SUMS)
python -B "$d/build.py" "$out/Veyr.glb"
cmp "$out/Veyr.glb" "$d/Veyr.glb"
python -B "$d/verify.py" "$out/Veyr.glb" "$out/checks.json" "$d/proof"
cmp "$out/checks.json" "$d/proof/checks.json"
render_veyr_study() {
    blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P "$d/render.py" -- "$@"
}
for label in before after
do
    asset="$src"
    if [ "$label" = after ]; then asset="$out/Veyr.glb"; fi
    render_veyr_study "$asset" "$out/proof" "$label" still
    render_veyr_study "$asset" "$out/frames" "$label" film
done
render_veyr_study encode "$out/frames" "$out/proof"
python -B "$d/verify.py" "$out/Veyr.glb" "$out/rebuilt.json" "$out/proof"
```

I metadati dei PNG, il rumore di campionamento e la compressione video possono variare con l’ambiente. Verificare separatamente i file consegnati e le nuove riprese. Nessun accesso a Unreal o alla scena condivisa.
