# EIDOLON · La Gola

La Gola è il gioco predefinito. Soglia si affaccia sull’Abisso. Le stanze disegnate a mano si ricombinano a ogni ingresso e devono lasciare aperto un percorso verso l’uscita. In La Gola il fratello si chiama Abel. Prima Discesa conserva la storia di Eidolon, la città di Valdris e il fratello Noah. L’[accordo dei proprietari](docs/migration/mappa.md) distingue i due percorsi.

Il progetto Windows usa Unreal Engine 5.9 e i moduli C++ LaGola ed Eidolon. I vecchi nomi tecnici nelle mappe e nei salvataggi servono a mantenere compatibili i riferimenti. La Campagna di Prima Discesa conserva un accesso dedicato e dati separati. La presenza dei due moduli nello stesso processo non dimostra che ogni meccanica sia già attiva nella partita principale.

## Un progetto, due percorsi

Aprire soltanto `LaGola.uproject`. Entrambi i moduli sono compilati da `LaGolaEditor`. Per modificare i file usare la copia su `eidolon-main`. La [mappa](docs/migration/mappa.md) e il [registro per percorso](docs/migration/file.tsv) consentono di risalire al contributo originale.

| Sorgente | Percorsi integrati | Dove lavorare |
|---|---:|---|
| eidolon-game | 450 | Source/Eidolon, Content/Eidolon, ContentSource, scripts, tests e docs/game |
| eidolon-docs | 221 | docs/studio e tests/boundary_rejections.cpp |
| eidolon-tools | 432 | Studio/Tools |
| gola | 534 | Source/LaGola, Config, Tools, Eidolon, Content/Python, Content_Raw e docs/gola |
| eidolon-web | 4 | Studio/Web per i riferimenti. Il deploy resta alla fonte |

Le 1.641 destinazioni sono contate una volta ciascuna. Le versioni storiche dello stesso percorso si consultano per SHA. I nuovi strumenti e i registri creati durante l'unione si aggiungono al conteggio.

## Il Portatore

Per il creatore del personaggio, lo stile Cenere e lo scambio dei lotti grafici con Simo consultare la [guida grafica](docs/migration/portatore.md). I sorgenti grafici privati sono necessari anche per ricostruire il creatore.

## Preparazione locale

Servono Visual Studio con C++ e Windows SDK, Python 3 e Unreal Engine in `D:\UE_5.9`. Il clone pubblico da solo non contiene i binari artistici privati. Su D usare una copia pulita, separata dal deposito autorizzato. Il comando seguente legge quattro indici con impronte note. Controlla tutte le sorgenti e i conflitti prima di iniziare. Su un conflitto fermarsi e conservare la copia precedente. Un'interruzione durante la scrittura può lasciare file parziali.

```powershell
$deposito = 'D:\percorso\ConsegnaPrivata'
python -B Tools/ripristina_unione.py $deposito
if ($LASTEXITCODE) { throw 'Ripristino incompleto' }
python -B Tools/ripristina_unione.py $deposito --verifica
if ($LASTEXITCODE) { throw 'Risorse da controllare' }
.\Tools\compila.ps1 -Paralleli 1
```

I 2.873 file comprendono il lotto della Gola, i tre dati di gioco, le comparse e Kael con i materiali corretti. Audio, superfici aggiuntive e mappe di Prima Discesa sono operazioni separate. Con il gioco chiuso si possono preparare in sequenza. Per gli originali audio e superfici servono anche il relativo indice e la cartella privata LaGola/Content_Raw.

```powershell
$originali = Join-Path $deposito 'LaGola\Content_Raw'
$indice = Join-Path $deposito 'indice-originali-gola.json'
.\Tools\prepara_soglia.ps1
.\Tools\prepara_superfici.ps1 -Originali $originali -Indice $indice -Importa
.\Tools\prepara_audio.ps1 -Originali $originali -Indice $indice -Importa -Ridotta
.\Tools\prima_discesa.ps1 -Prepara -Ridotta -ConAnimazioneCrawler
.\Tools\prima_discesa.ps1 -Verifica
```

- **La Gola** si avvia da `GIOCA.bat` o `GIOCA_LEGGERO.bat`. Per saltare il menu in prova usare `GIOCA_SALTA_MENU.bat`, che usa lo slot LaGola_collaudo.
- **Prima Discesa** si avvia da `.\Tools\prima_discesa.ps1 -Ridotta` dopo aver preparato le mappe. Usare solo `-Verifica` per ricontrollare quelle esistenti senza rigenerarle.

Chiudere sempre una sessione Unreal prima di aprirne un'altra.

## Verifiche da Unreal Engine

La [procedura di collaudo](docs/migration/mappa.md#verifiche-locali-a-memoria-ridotta) elenca le prove di fluidità, audio e ripresa delle due campagne.

```powershell
python -B scripts/create_authored_campaign_maps.py --validate
python -B tests/route_packages.py
.\tests\test_campaign_cook.ps1
.\Tools\prova_ripresa.ps1
```

La prova di ripresa usa due processi e uno slot dedicato. La consegna attuale si avvia da Unreal Engine su richiesta di Brendon. Il packaging è fuori dal collaudo corrente. Nello script opzionale Package-Windows.ps1 per la Campagna estesa il parametro `-Campaign` richiede una cartella di uscita nuova, genera le mappe in Unreal e controlla il manifesto prima del cook. `-Arena` aggiunge la vecchia arena di prova. Il registro delle prove specifica quali percorsi sono stati effettivamente verificati.

## Consegne e recupero

- [Inventario e materiali esterni](docs/migration/inventario.md)
- [Mappa dei contributi, limiti e procedura di ripristino](docs/migration/mappa.md)
- [Prove eseguite su Windows](docs/migration/prove.md)

Le cartelle docs/game, docs/studio e docs/gola raccolgono testi storici con decisioni e percorsi dei rispettivi repository. Per la configurazione corrente fare riferimento a questa pagina e al registro della migrazione. La pubblicazione delle demo [Basic](https://eidolon-game.github.io/eidolon-web/basic) e [Ultra](https://eidolon-game.github.io/eidolon-web/ultra) resta in eidolon-web.


## Abitanti e oggetti originali

Per ricreare gli abitanti e gli oggetti aggiuntivi, in una copia con la consegna locale già ripristinata, indicare in GOLA_ORIGINALI la cartella Content_Raw originale autorizzata. Impostare GOLA_IMPORTA_SOGLIA solo nel processo di importazione. I pacchetti vengono salvati nella cartella Content del progetto di collaudo e restano fuori da Git. Verificare nel registro la riga GOLA_RIG di fine importazione.

```powershell
$env:GOLA_ORIGINALI = 'D:\percorso\gola\Content_Raw'
$env:GOLA_IMPORTA_SOGLIA = '1'
try {
    & 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' "$PWD\LaGola.uproject" -run=pythonscript "-script=$PWD\Eidolon\Strumenti\importa_giocatore.py" -nullrhi -NoShaderCompile -NoPythonPipInstall -NoLiveCoding -nop4 -unattended -nosplash -nopause -nosound -AssetGatherAll=false
} finally {
    $env:GOLA_IMPORTA_SOGLIA = $null
}
```

## Superfici di Soglia e scia delle armi

Per ricreare questi pacchetti locali servono le texture originali della Gola e il plugin Python di Unreal. Il selciato usa la coppia PavingStones070 di Tex. La terra usa colore e normale di T_Terra_Piazza in Textures. Il terzo script abilita le istanze nel solo materiale M_VFX_Additivo. Conservare una copia privata del pacchetto prima di aggiornarlo. A gioco chiuso, da PowerShell nella cartella del progetto, eseguire un comando alla volta.

```powershell
$env:GOLA_ORIGINALI = 'D:\percorso\consegna\Content_Raw'
$ue = 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
foreach ($file in 'gola_strade_locali.py', 'gola_vfx_additivo.py', 'gola_vfx_istanze.py') {
    & $ue "$PWD\LaGola.uproject" -run=pythonscript "-script=$PWD\Content\Python\$file" -dx12 -AllowCommandletRendering -RenderOffscreen -NoLiveCoding -NoPythonPipInstall -nop4 -unattended -nosound -AssetGatherAll=false
    if ($LASTEXITCODE) { throw "Importazione fallita per $file" }
}
```

Per ripetere il controllo visivo usare Tools/prova_arte.ps1. I risultati restano in Saved/Foto. La [copia privata delle sorgenti](docs/migration/inventario.md#originali-della-gola-conservati-fuori-da-git) va mantenuta separata dal repository.
