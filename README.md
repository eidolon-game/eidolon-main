# Eidolon

La storia e lo storyboard di **Prima Discesa** sono quelli di Eidolon, con **Valdris e Noah**. La Gola fornisce contributi compatibili e conserva il proprio percorso con Soglia e Abel. Il progetto tecnico `LaGola.uproject` avvia La Gola per impostazione predefinita. I nomi tecnici dei moduli e i dati separati delle due campagne preservano la compatibilità con mappe e salvataggi. Vale l’[accordo sul canone](docs/migration/mappa.md#canone-narrativo-e-stato-tecnico).

Agenti e sotto-agenti iniziano da [AGENTS.md](AGENTS.md). Per il prossimo collaudo consultare la [scheda operativa di Prima Discesa](docs/coordinamento/prima-discesa-operativa.md).

## Come provare l’ultima versione verificata

**[Codice verificato su Windows](https://github.com/eidolon-game/eidolon-main/tree/9e2264bfb41a75fae0e7111890630fccab51d3e8)** · `9e2264bfb41a75fae0e7111890630fccab51d3e8` · **Unreal Engine 5.9.0**. È la revisione del [collaudo mirato del Portatore](https://github.com/eidolon-game/eidolon-main/issues/4#issuecomment-7868171828). Per ripeterlo usare lo SHA indicato, anche se `main` avanza. La [prova con ripresa e Prima Discesa](https://github.com/eidolon-game/eidolon-main/issues/4#issuecomment-7859852919) è documentata separatamente su [`175afeddbc26cd2a82027d4bc359816e9d16e099`](https://github.com/eidolon-game/eidolon-main/tree/175afeddbc26cd2a82027d4bc359816e9d16e099).

**Requisiti.** Windows x64, Visual Studio con C++ e Windows SDK, Python 3, UE 5.9.0, supporto DX12 per il profilo ridotto e deposito artistico autorizzato. Il clone pubblico è incompleto senza le risorse private. Per queste prove serve Unreal. Nessun eseguibile autonomo è attestato.

**Avvio.** Verificare che `git rev-parse HEAD` nella copia pulita restituisca lo SHA scelto. Seguire la [preparazione locale](#preparazione-locale) della stessa revisione. Da PowerShell nella radice, con una sola sessione Unreal alla volta, scegliere il percorso desiderato.

- **Prima Discesa** — Con le mappe già preparate eseguire `.\Tools\prima_discesa.ps1 -Verifica`. Se il controllo riesce, avviare `.\Tools\prima_discesa.ps1 -Ridotta`.
- **La Gola** — Usare `.\GIOCA_LEGGERO.bat` per il menu. Per provare direttamente il creatore nella revisione più recente, seguire il [ripristino del Portatore](docs/migration/portatore.md#ripristino-del-creatore) e lanciare `.\GIOCA_PORTATORE_RIDOTTO.bat` nello slot di prova.

| Stato della prova | [Portatore · #23](https://github.com/eidolon-game/eidolon-main/pull/23) · `9e2264b` | [Integrazione · #21](https://github.com/eidolon-game/eidolon-main/pull/21) · `175afed` |
|---|---|---|
| Compilato | Candidato compilato e provato con lo stesso albero del merge. Ricompilazione dopo il merge non documentata | Sì, entrambe le DLL ricompilate su Windows dopo il merge |
| Avviato in Unreal | Sì, prova ridotta fuori schermo | Sì, Editor e avvio interattivo di La Gola. 18/18 prove Eidolon in entrambe le lingue |
| Giocato | Prova automatica breve. 30 profili, Soglia e piano 1, 744 arredi su 744, 9 immagini controllate | Due tratti assistiti da 45 secondi con invulnerabilità in La Gola. Movimento e registrazione a Valdris |
| Ripreso dal salvataggio | NON ESEGUITO da disco in questa prova. Controllo in memoria | Sì, nuovo processo con due monete in La Gola e ripresa alla Gilda di Valdris al capitolo 2 |
| Pacchettizzato | NON ESEGUITO | NON ESEGUITO |

**Limiti.** Le prove coprono percorsi specifici. Restano fuori la campagna completa e l’avvio senza Editor. Nel giro di Soglia della #21 il ritorno dal castello alla piazza ha superato il tempo disponibile. Consultare il [registro Windows](docs/migration/prove.md), i [limiti del Portatore](docs/migration/portatore.md#esito-e-limiti-del-collaudo) e la [procedura di build ogni due ore, inattiva](docs/coordinamento/guida.md#finestra-di-build-ogni-due-ore).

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
