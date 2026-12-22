# Prima Discesa · il segnale prima del morso

[Ticket #161](https://github.com/eidolon-game/eidolon-main/issues/161) · [Clip a velocità reale e a ¼](proof/compare.mp4) · [Manifest](manifest.json) · [Impronte](SHA256SUMS)

**Decisione richiesta a Qualità.** Al fotogramma 21, due decimi di secondo prima dell’impatto, si distingue il tessuto sotto ai denti senza dover aspettare l’affondo? Esaminare a dimensione nativa la fascia tra le mandibole, prima in campo e poi nel dettaglio. In B i fasci chiari seguono la tensione, le pieghe profonde trattengono il colore scuro e la parte esposta restituisce la luce a chiazze. L’emissione è spenta. La sagoma è identica.

| Luce e distanza | A · prima | B · dopo |
|---|---|---|
| Campo · diffusa | ![A Campo · diffusa](proof/game_soft_A.png) | ![B Campo · diffusa](proof/game_soft_B.png) |
| Campo · radente | ![A Campo · radente](proof/game_rim_A.png) | ![B Campo · radente](proof/game_rim_B.png) |
| Dettaglio · diffusa | ![A Dettaglio · diffusa](proof/close_soft_A.png) | ![B Dettaglio · diffusa](proof/close_soft_B.png) |
| Dettaglio · radente | ![A Dettaglio · radente](proof/close_rim_A.png) | ![B Dettaglio · radente](proof/close_rim_B.png) |

## Quanto del segnale rimane visibile

| Spostamento di Kael | Preparazione · f21 | Impatto · f33 |
|---|---:|---:|
| −56 cm, viste sopra | 159 / 159 | 82 / 82 |
| 0 cm, asse del morso | 0 / 153 | 0 / 78 |
| +56 cm, lato opposto | 166 / 166 | 86 / 86 |

Campioni visibili sul totale della gola già libero da denti e corpo della creatura. [Raggi su griglia 960 × 540](proof/coverage.json) alle pose 0, 11, 21, 28, 33, 60 e 108. In asse Kael copre il bersaglio in entrambe le versioni. Il criterio di lettura continua resta **aperto**.

| Luce e distanza | A · prima | B · dopo |
|---|---|---|
| In asse · f21 | ![A In asse · f21](proof/centre_A.png) | ![B In asse · f21](proof/centre_B.png) |
| A destra · f21 | ![A A destra · f21](proof/right_A.png) | ![B A destra · f21](proof/right_B.png) |

[Misura locale](proof/contrast.json) a −56 cm, f21. La [maschera geometrica](proof/mask.json) riportata a 1080p fornisce 500 campioni interni e una corona di 425. Sugli RGB del PNG in scala 0–1, la differenza tra le mediane di `R − (G+B)/2` passa da 0,059 a 0,147 in diffusa e da 0,037 a 0,093 in radente. Invece la distanza euclidea fra le mediane RGB scende da 0,266 a 0,244 e da 0,296 a 0,263. Il guadagno riguarda il rosso. Verificare anche la leggibilità con sensibilità ridotta al colore. Questi dati da soli non dimostrano l’efficacia in partita.

## Prova e confini

- A è [il morso originale](../FirstDescentRig/SK_CrawlerStrike.glb) di Eidolon. B è [il GLB della prova](SK_CrawlerThroatStudy.glb). Il solo ID in consegna è `mat_abyss_crawler_throat`. [Sorgente con mappe incluse](SK_CrawlerThroatStudy.blend), [generatore](surface.py) e [diritti](../../COPYRIGHT.md). Tre mappe periodiche da 1024², colore sRGB, ORM lineare con R=1, G rugosità, B=0 e normale tangente +Y. UV e pivot originali, metri, Z alto in Blender, Y alto in glTF. Nessun nuovo collider.
- [Verifica](verify.py) su Blender 4.3.2 Linux. Buffer originale preservato byte per byte, 11 altri slot invariati, 1.440 triangoli dello slot con UV non degeneri e tangenti ricalcolate, 30.032 triangoli totali, 22 ossa. Khronos glTF Validator 2.0.0-dev.3.10 su A e B, zero errori e lo stesso avviso ereditato `NODE_SKINNED_MESH_NON_ROOT` al nodo 22. Controllare la gerarchia all’import.
- Nel ciclo di 1,8 s a 60 Hz sono state confrontate tutte le 109 pose, compresa la chiusura. Scarto massimo dei vertici 0 mm. Sui sei appoggi la deriva XY è 0 mm e la quota minima si discosta dal piano di meno di 0,001 mm. La clip mostra un fotogramma su due, sotto un ritaglio 3× della stessa immagine. L’impatto a 0,55 s cade tra due fotogrammi della clip. La misura include f33. La posa di Kael è fissa. Nessuna prova del contatto con un giocatore in movimento.
- Banco Blender con [sala e grata](../FirstDescent) da main e il solo [Kael pubblico R02 di #88](https://github.com/eidolon-game/eidolon-main/issues/88) in posa Idle, SHA-256 `0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f`. [Licenze del pilota](../../Studio/Tools/pilot/LICENZE.md). Kael compare nei render. Per ripeterli estrarre `pilot/export/Kael.glb` da `eidolon-game/eidolon-tools` a `4b893e2a3794a4bb720dc89da84a5ed3e80f5676`.
- Distanza tra origini 1,40 m, braccio 3,50 m, spalla +45 cm, quota 1,56 m, campo orizzontale 90°. Dettaglio isolato 52 mm. Cycles CPU, AgX Medium High Contrast, esposizione 0, 12 campioni per le quattro coppie, 5 per i due controlli laterali e 3 per la clip. Luci di prova ricostruite in [render.py](render.py).

## Ripetere da questa cartella

Usare una copia di lavoro. Verificare le impronte prima di rigenerare. Blender 4.3.2 per le verifiche, modulo Python bpy 4.3.0 con Cycles e denoise per le viste. Python con NumPy, Pillow e SciPy per le mappe e i calcoli. Per ricostruire da zero, eseguire `python surface.py` e aggiungere `-- --save` alla riga Blender. Il salvataggio produce una nuova impronta del sorgente.

```bash
sha256sum -c SHA256SUMS
blender -b --factory-startup --python-exit-code 1 -P verify.py
frames=$(mktemp -d)
for v in A B; do
    python render.py "$KAEL" still "$v"
    python render.py "$KAEL" clip "$v" "$frames"
done
bash clip.sh "$frames"
python occlusion.py "$KAEL"
python coverage.py "$KAEL"
python contrast.py
```

**Brendon · UE 5.9.0, import e gioco NON ESEGUITI.** Dopo #92 su copia isolata, provare le sole tre texture sullo slot esistente. Disabilitare sRGB su ORM e normale, invertire il verde della normale una sola volta se richiesto dalla pipeline. Controllare mip, riflesso, occlusione in asse e dai due lati prima dell’impatto con la camera del candidato. Allegare SHA, macchina, preset, costo e clip a #161. Mantenere invariato il candidato Windows.
