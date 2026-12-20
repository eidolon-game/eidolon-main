# Il campo della Gilda

Nelle Cripte il riparo chiuso dei Discensori ha tela verde scuro, cuciture chiare,
un rammendo, attrezzi appesi e il doppio gancio della discesa su cuoio.
Le erbe sono un cespo fiorito, il minerale una vena cristallina col ferro nel
basalto e le ossa i resti di un animale cornuto. I contorni servono a distinguere
le risorse anche a colori attenuati.

## Preparazione

```powershell
python -B Tools/Blender/accampamento_gilda.py <cartella-di-lavoro>
$env:GOLA_CAMPO = '<cartella-di-lavoro>'
python -B tests/test_campo_gilda.py -v
```

I quattro file sono nella sottocartella `OggettiDungeon/Cenere`. Il generatore
accetta una destinazione nuova oppure rigenera lo stesso contenuto senza
sovrascrivere. L'importazione dei quattro nomi è selettiva e separata.
Conservare il pivot, la scala in metri, gli slot e le immagini dei GLB.
Il caricatore cerca `/Game/Eidolon/Oggetti/<nome>/SM_<nome>`.

| Nome | Uso | Triangoli | Altezza sul suolo |
|---|---|---:|---:|
| CampoGilda | Tenda di rifornimento chiusa | 12 616 | 219,5 cm |
| CampoErbe | erbe | 2 154 | 54,9 cm |
| CampoVena | minerale | 1 658 | 54,9 cm |
| CampoOssa | ossa | 2 460 | 34,85 cm |

## Collegamento al piano

Il costruttore applica la rotazione al segnalino da 300 × 220 × 220 cm,
a quota +110. Passa lo stesso angolo assoluto a
`bool GolaTendaGilda(AActor* Radice, float Yaw)`. La chiusura guarda verso
−Y locale. Il figlio eredita la rotazione una volta sola e ignora la scala
del genitore. Il modello non apre un passaggio attraverso il telo.

Chiamare `bool GolaRisorsaCenere(AActor* Radice, const TCHAR* Tipo)`
con il segnalino originale a quota +30 e il tipo breve della tabella.
Il figlio segue il proprietario. Raccogliere o liberare il piano rimuove
anche la parte visibile, senza nuovi attori da gestire. Le rocce entrano
leggermente nel terreno. In caso di errore il segnalino resta visibile.

## Prova in gioco

1. Controllare nel registro `[CAMPO]` angolo, radice e appoggio. Confrontare
   lo stesso campo frontalmente e di fianco, verificare gli angoli e il percorso
   fra pietra, cassa, fuoco e corridoio. Verificare che un cambio di piano
   rimuova il campo senza lasciare parti sospese.
2. Avvicinarsi alle tre risorse, verificare testo, ricompensa e scomparsa alla
   raccolta. Ripassare alla stessa distanza e verificare che la ricompensa venga
   assegnata una sola volta.
3. Girare la visuale dallo stesso punto, tornare nell'area da fuori campo e
   verificare che gli oggetti ancora disponibili restino a terra.
