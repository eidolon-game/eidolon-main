# La cappella dell’ultimo vespro

I primi dieci piani usano i simboli A e L delle stanze disegnate a mano. Il generatore crea tre arredi originali in stile Cenere. Le superfici sono generate da codice, senza pacchetti esterni. Le luci della scena restano quelle esistenti. La fiamma sul drappo ha sette raggi, uno per ciascuno dei Sette Ceri.

| Modello | Misure in cm | Triangoli | Utilizzo |
|---|---|---|---|
| AltareCenere | 168 × 90 × 110 | 2.728 | A, mensa, legno e drappo |
| CeroCenere | 8,51 × 8,49 × 23,5 | 584 | Tre per mensa, senza collisioni |
| LumeCenere | 81,4 × 43 × 175 | 3.156 | L, ferro brunito e ottone con tre candele |

## Generazione e verifica senza Unreal

Aprire PowerShell nella radice di eidolon-main su D. Scegliere una destinazione nuova per ogni lotto. Il parametro finale per l’anteprima è facoltativo. La prova in Blender riapre ciascun GLB e verifica la quota di base, le UV, i materiali e i triangoli. Il secondo controllo funziona con il solo Python standard e verifica anche la posizione dei ceri.

```powershell
$lotto = Join-Path $PWD ("Saved\Cappella_" + (Get-Date -Format yyyyMMdd_HHmmss))
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Path "$lotto\Temp" -Force).FullName
& 'D:\SteamLibrary\steamapps\common\Blender\blender.exe' -b --factory-startup -t 1 --python-exit-code 1 --python Tools/Blender/cappella_cenere.py -- $lotto --anteprima
if ($LASTEXITCODE) { throw 'Generazione o reimportazione incompleta' }
python -B Tools/Blender/verifica_cappella.py $lotto
if ($LASTEXITCODE) { throw 'Verifica GLB fallita' }
```

Il lotto contiene `OggettiDungeon/Cenere` con i tre GLB, il riepilogo `cappella.json` e, se richiesta, la tavola `Cappella.png`. I file grafici rimangono locali.

## Verifica in gioco

Utilizzare la copia completa, con la mappa La Gola e gli altri asset ripristinati. Eseguire ogni operazione a motore chiuso, con memoria disponibile. Per la prima importazione usare destinazioni libere. L’importatore riusa eventuali modelli già presenti. Un lotto nuovo va quindi confrontato in una copia separata.

```powershell
.\Tools\compila.ps1 -Paralleli 1
if ($LASTEXITCODE) { throw 'Compilazione fallita' }
.\Tools\importa_arte.ps1 -Arte $lotto -Gruppi Oggetti
if ($LASTEXITCODE) { throw 'Importazione fallita' }
```

Controllare i tre asset in `/Game/Eidolon/Oggetti` e il messaggio `FINE 3 modelli, 0 errori`. Nel registro del gioco cercare `[CAPPELLA]`. La stanza iniziale di `Content_Raw/Dati/mano_cripte.txt` ha due A e quattro L. Se compare, deve contribuire con due altari, sei ceri separati e quattro lumi. Il registro somma tutte le stanze del piano. Un piano senza questi simboli non prova la posa. Verificare a vista il contatto col pavimento, la rotazione dei ceri con la mensa e il passaggio fra gli arredi. Se mancano i nuovi modelli, il gioco conserva i ripieghi precedenti per altare e lume.

Per centrare le fotografie sui gruppi di altari e lumi, dopo aver conservato le eventuali foto di zona precedenti, usare il comando seguente.

```powershell
.\Tools\prova_leggera.ps1 -Modo '-foto' -RHI '-dx12' -MemoriaRidotta -Extra '-GolaLeggera -RenderOffscreen -novideo -fotozonapiano=1 -fotozona=A,0,550;L,0,680' -Log 'foto_cappella.log'
```

Le tre foto del gruppo A si chiamano `zona1_1.png` fino a `zona1_3.png`. Quelle del gruppo L usano il prefisso `zona2`. Se il piano casuale non contiene il gruppo, la camera punta al centro del piano. In tal caso scartare gli scatti di quel gruppo.
