# I cieli degli strati

Sui piani aperti la Gola usa il panorama e l'effetto specifici dello strato. Soglia e i piani chiusi conservano il comportamento precedente. Se il materiale, la sfera o la foto dello strato mancano, il gioco lascia visibile l'atmosfera di Unreal. Il registro indica la risorsa assente con `[CIELI]`. In questo modo un piano non resta con il cielo nero o con il panorama del piano precedente.

## Fonti e uso della memoria

I dieci panorami sono le fotografie equirettangolari già scelte per il progetto, distribuite da [Poly Haven sotto CC0](https://polyhaven.com/license). I nomi e le impronte delle consegne provengono dal [catalogo di Poly Haven](https://polyhaven.com/our-api). Il repository contiene il catalogo e i sorgenti. I JPEG restano fuori da Git.

| Piani | Ambiente | Originale |
| --- | --- | --- |
| 1–10 | Cripte di Sale | [kloofendal misty morning puresky](https://polyhaven.com/a/kloofendal_misty_morning_puresky) |
| 11–20 | Bosco Rovesciato | [qwantani late afternoon puresky](https://polyhaven.com/a/qwantani_late_afternoon_puresky) |
| 21–30 | Lago degli Annegati | [kloofendal overcast puresky](https://polyhaven.com/a/kloofendal_overcast_puresky) |
| 31–40 | Caldera Bianca | [qwantani night puresky](https://polyhaven.com/a/qwantani_night_puresky) |
| 41–50 | Mare Sepolto | [kloppenheim 02 puresky](https://polyhaven.com/a/kloppenheim_02_puresky) |
| 51–60 | Selva di Pietra Viva | [wasteland clouds puresky](https://polyhaven.com/a/wasteland_clouds_puresky) |
| 61–70 | Sole Nero | [qwantani moonrise puresky](https://polyhaven.com/a/qwantani_moonrise_puresky) |
| 71–80 | Rovescio del Tempo | [the sky is on fire](https://polyhaven.com/a/the_sky_is_on_fire) |
| 81–90 | Ventre | [industrial sunset 02 puresky](https://polyhaven.com/a/industrial_sunset_02_puresky) |
| 91–100 | Bocca | [qwantani dusk 2 puresky](https://polyhaven.com/a/qwantani_dusk_2_puresky) |

L'importazione legge le foto una per volta e limita la dimensione delle nuove texture in gioco a 4096 pixel sul lato maggiore. Non impone la permanenza in memoria di tutti e dieci gli strati. I file originali restano a 8192 × 4096. Il consumo effettivo va verificato durante il passaggio da uno strato all'altro.

## Preparazione e controlli

1. Impostare `GOLA_CIELI` su una cartella dedicata in D. Eseguire `Tools/cieli_scarica.ps1 -Cartella $env:GOLA_CIELI` per reperire e verificare i file mancanti. Aggiungere `-SoloLocale` per controllarli senza rete. Se un file preesistente è diverso, viene conservato e il controllo si ferma.
2. Eseguire `python -B tests/test_cieli_gola.py` con Python 3.11 o successivo. Impostare anche `GOLA_DXC` sul compilatore DirectX per verificare il codice HLSL del nodo, fuori dal motore.
3. Nel turno di importazione eseguire `Content/Python/gola_cieli.py` con il comando Python di Unreal. Per condividere lo stesso avvio con altri materiali si può chiamare `runpy.run_path(str(root / "Content/Python/gola_cieli.py"))["prepare"](cartella)`. Il materiale esistente viene conservato. Cercare `[CIELI] PASS 10 cieli` e verificare l'assenza di errori di compilazione degli shader.
4. Sulla build provare la discesa da Soglia al primo piano, un piano chiuso, il cambio di strato e il ritorno in città. Verificare foto, cielo, direzione del sole, riflessi, tempi del fotogramma e memoria. Il controllo HLSL isolato non copre il grafo di Unreal né la resa finale.
