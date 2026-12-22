# Valdris · il Sigillo dell’Egida

[Aldren porge il sigillo a Kael](../../docs/studio/narrative/screenplay/act-02/chapter-04.md#L18-L25) nell’ufficio del Maestro. Serve ad accedere oltre la prima cinta. L’identificatore di equipaggiamento corrisponde a [`prop.sigil.aegis`](../../Content/Eidolon/Equipment/registry.json#L1301-L1318) e il riferimento narrativo è [`aegis_seal`](../../docs/studio/narrative/lore/dossiers.json#L71-L75).

**Domanda a Qualità.** Dalla distanza di uno scambio tra due persone, si riconoscono lo scudo e il registro aperto? Guardare la piega centrale, il bordo della pagina che prende luce e la separazione fra ottone e smalto. La prova in radente serve a individuare i riflessi che possono cancellare quel segno. Il retro lascia cieco il centro dello scudo. Nessuna iscrizione o anticipazione del secondo sigillo.

**A** è [il prototipo ottagonale originale](https://github.com/eidolon-game/eidolon-game/blob/453294297bfd646a831ae6365e98e3a8ca62c1d4/Content/Eidolon/Equipment/Prototypes/equipment_prop_sigil_aegis.obj) del reparto Eidolon, in metri e con diritti riservati dichiarati nell’OBJ e nel registro. Blob Git `a33263f4196dc0468bd3b91577e19b6bd275f310` verificato sul [riferimento di migrazione](../../docs/migration/file.tsv#L829), SHA-256 `364bb6f61ae06432a77048e37cbff928497fd51543e26f6729f5dce3fce81663`. [Riapertura in GLB](proof/blockout.glb) senza aggiunte di colore o materiali. Il generatore legge direttamente le coordinate XYZ originali.

**B** conserva l’ottagono. Lo [scudo civico e il registro del pilota](../../Studio/Tools/pilot/src/common.py#L11-L40) guidano il disegno del rilievo. La fusione è in bronzo con patina, i bordi lucidati in ottone, il fondo in smalto scuro e le pagine in lega chiara. Si tratta di scelte di superficie per la prova. Campo proposto a 50 mm a 89 cm dal pivot. Dettaglio a 59 mm a 22 cm. Verificare con Regia la distanza effettiva.

[Ticket #176](https://github.com/eidolon-game/eidolon-main/issues/176) · [Sorgente](SM_AegisSeal.blend) · [Export](SM_AegisSeal.glb) · [Collisione separata](UCX_SM_AegisSeal.glb) · [Manifest](manifest.json) · [SHA-256](SHA256SUMS)

ID `equipment_prop_sigil_aegis`. Team Simone / Eidolon, [diritti riservati](../../COPYRIGHT.md). Modello e superfici originali. Per rigenerare tenere accanto la cartella [CampaignNoahSword](../CampaignNoahSword) della stessa PR. Condivide gli strumenti di costruzione, verifica e illuminazione.

| Luce e distanza | A · prima | B · dopo |
|---|---|---|
| Campo · diffusa | ![A Campo · diffusa](proof/game_soft_A.png) | ![B Campo · diffusa](proof/game_soft_B.png) |
| Campo · radente | ![A Campo · radente](proof/game_rim_A.png) | ![B Campo · radente](proof/game_rim_B.png) |
| Dettaglio · diffusa | ![A Dettaglio · diffusa](proof/close_soft_A.png) | ![B Dettaglio · diffusa](proof/close_soft_B.png) |
| Dettaglio · radente | ![A Dettaglio · radente](proof/close_rim_A.png) | ![B Dettaglio · radente](proof/close_rim_B.png) |

**Rotazione di controllo di B** · [retro in diffusa](proof/back_soft_B.png) e [retro in radente](proof/back_rim_B.png).

Coppie ricavate dagli export riaperti in Cycles CPU con 12 campioni, AgX Medium High Contrast ed esposizione 0. Stessa trasformazione, sfondo, luci e focale per A e B. Campo 1600 × 900 e dettaglio 1280 × 960. Il banco isola l’oggetto dal resto della scena.

Metri, Blender +Z alto e fronte −Y, glTF +Y alto. Una UV con ripetizione per i materiali. Ogni famiglia ha colore sRGB, ORM lineare (occlusione neutra, rugosità, metallo) e normale tangente +Y. Nessuna emissione. Controllo Blender 4.3.2 Linux su parti chiuse, volumi, orientamento, aree UV, tangenti, trasformazioni, PNG incorporati, convessità dei volumi di selezione e confronto esatto di coordinate e numero di triangoli dopo reimport. Un solo livello di dettaglio. Le prestazioni in scena sono da misurare.

## Misure e limiti

- [Controllo meccanico](proof/contact.json) sulle tre riaperture. Prototipo, GLB e volume di selezione occupano da −40 a +40 mm in X e Z e da −12,5 a +12,5 mm in Y in Blender. Pivot al centro dello spessore. Un volume ottagonale convesso indipendente. Nessun aggancio assegnato.
- 117 parti editabili, 12.024 triangoli, quattro famiglie di mappe a 512². Il test di intersezione fra le superfici verifica che tutte le parti del rilievo siano connesse al corpo. Le fasce e gli inserti sono incassati intenzionalmente. Khronos glTF Validator 2.0.0-dev.3.10 su A, B e volume, zero errori e zero avvisi.
- Il banco statico non verifica l’occultamento da parte delle dita di Aldren e Kael, l’orientamento al rilascio o la persistenza dell’acquisizione. Nessuna modifica a salvataggi, equipaggiamento o progressione.

## Ripetere su copia

```bash
sha256sum -c SHA256SUMS
blender -b --factory-startup --python-exit-code 1 -P build.py -- --check
blender -b --factory-startup --python-exit-code 1 -P fit.py
python portrait.py A
python portrait.py B
```

Per ricostruire usare `python patina.py` con NumPy, Pillow e SciPy, poi la prima riga Blender sostituendo `--check` con il percorso dell’OBJ alla revisione indicata. Per i render usare Python con bpy 4.3.0 e denoise. Un nuovo salvataggio del sorgente cambia le impronte.

**Brendon · import UE 5.9.0 e partita NON ESEGUITI.** Dopo #92 su copia verificare lo spessore di 25 mm e il pivot. Durante il passaggio controllare che le dita restino sul bordo e il libro si legga in luce mista ai mip della scena. Allegare SHA, macchina, preset, costo e viste a #176.
