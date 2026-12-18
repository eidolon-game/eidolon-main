# EIDOLON · La Gola

La Gola è il gioco predefinito. Soglia si affaccia sull’Abisso. Le stanze disegnate a mano si ricombinano a ogni ingresso e devono lasciare aperto un percorso verso l’uscita. In La Gola il fratello si chiama Abel. Prima Discesa conserva la storia di Eidolon, la città di Valdris e il fratello Noah. L’[accordo dei proprietari](docs/migration/mappa.md) distingue i due percorsi.

Il progetto Windows usa Unreal Engine 5.9 e i moduli C++ LaGola ed Eidolon. I vecchi nomi tecnici nelle mappe e nei salvataggi servono a mantenere compatibili i riferimenti. La Campagna di Prima Discesa conserva un accesso dedicato e dati separati. La presenza dei due moduli nello stesso processo non dimostra che ogni meccanica sia già attiva nella partita principale.

## Preparazione locale

Servono Visual Studio con C++ e Windows SDK, il motore su D: e la consegna locale autorizzata dei pacchetti Unreal. Il solo clone non contiene la mappa di avvio e i binari artistici privati. Usare un checkout pulito su D: e un indice JSON autorizzato che associa i percorsi relativi alle impronte SHA-256. Conservare l’indice e i file originali fuori dal repository.

```powershell
python -B Tools/ripristina_consegna.py D:/percorso/consegna D:/percorso/indice-locale.json
python -B Tools/ripristina_consegna.py D:/percorso/gola D:/percorso/indice-dati-gola.json --dati-gola
.\Tools\compila.ps1 -Paralleli 2
.\GIOCA.bat
```

Il ripristino rifiuta file in conflitto. L'avvio tramite GIOCA.bat richiede UnrealEditor e carica la mappa Gola. Chiudere la sessione prima di avviare un altro processo Unreal.

## Verifiche da Unreal Engine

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
