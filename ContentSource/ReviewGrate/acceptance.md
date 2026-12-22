# Verifiche per Brendon · grata delle Catacombe

**Stato alla consegna** — UE 5.9.0, import, profilo GPU, partita, ripresa e packaging Win64 **NON ESEGUITI**. Sono disponibili un confronto di studio in Blender e i [controlli geometrici](proof/checks.json). Il pacchetto di Prima Discesa rimane invariato.

## Presa in carico

Sul [ticket #118](https://github.com/eidolon-game/eidolon-main/issues/118) collegare il commento **CONSEGNATO** ed eseguire il passaggio **PRESO IN CARICO** solo sul commit e sul file effettivamente verificati. A Brendon spettano le prove Unreal su host autorizzato, in una finestra compatibile con [#91](https://github.com/eidolon-game/eidolon-main/issues/91), #92 e il playtest. Simone è l’unico referente dell’eventuale integrazione dei sorgenti della bozza.

| File nel checkout della consegna | Byte | SHA-256 |
| --- | ---: | --- |
| `ContentSource/FirstDescent/SM_Descent_Grate.glb` | 2 397 884 | `cd8f83982d2592721c794fac2ab4603b1603217142f86e2ce85c06e3d97c58a7` |
| `ContentSource/ReviewGrate/Grate.glb` | 1 610 232 | `a2d328945b67a79a4fa8a822221ce0033e55862e1d5337d35754625e7e1e4838` |

I nomi interni del nodo coincidono. Usare percorsi di import distinti in una copia isolata. Evitare sovrascritture, modifiche del manifest ufficiale e modifiche alle mappe condivise.

## Confronto in UE 5.9.0

1. Registrare versione, build, impostazioni Interchange, hardware, risoluzione e qualità. Conservare avvisi e riferimenti ai pacchetti. Controllare una sola mesh statica, la base degli assi, il pivot e gli estremi dopo la [conversione del progetto](../../scripts/first_descent_art.py#L25-L51). Limiti attesi del manifest in cm da (−3,9, −74,5, 0,15) a (14,0, 74,5, 239,85). Le sbarre sono a interasse 17,3 cm.
2. Controllare i due slot `Grate bronze` e `Grate iron`. Sulla variante moltiplicare il colore di base decodificato da sRGB per il colore lineare dei vertici `COLOR_0`. Verificare UV0 ripetute, normali tangenti e mappe lineari con rugosità in G e metallo in B. Controllare import delle tangenti e confronto con eventuale ricostruzione. Sul master il validatore segnala 126 tangenti nulle. Sulla variante verificare sfarfallio, bordi e variazioni delle mipmap durante il movimento.
3. Controllare il [posizionamento](../../scripts/create_first_descent_floor.py#L164-L196) in `AbyssFloor001`. L’involucro e `abyss_001_grate` condividono l’origine di riferimento a X 2000 e Y 500 cm e la rotazione di 180°. La grata visiva mantiene `Movable` e `NoCollision`. Verificare la base delle nove sbarre contro le fughe delle lastre. L’impronta di studio entra di 1,5 mm nella parte piana. Nessuna regolazione di quota in questa bozza.
4. A parità di scena, camera, esposizione e illuminazione, acquisire le due versioni nella vista dell’incontro, nell’avvicinamento reale di Kael e di tre quarti. Verificare che il bronzo distingua il rinforzo con luce calda e che il controluce freddo indichi l’uscita. Controllare anche il retro e gli angoli estremi della camera. Ripetere in esposizione automatica con gli attori e gli effetti reali. Annotare eventuali letture errate dei fissaggi come pulsanti o bersagli.
5. Confrontare LOD, sezioni, chiamate di disegno, memoria residente e tempo GPU su più passaggi a cache calda. La variante riduce byte e texel, aumenta triangoli e vertici ed esige il colore ai vertici. Valutare il costo reale e registrare i limiti prima di proporre un’adozione.

## Controllo in partita separato

Su una versione di prova autorizzata e identificata da SHA, verificare il [tratto isolato di #103](https://github.com/eidolon-game/eidolon-main/blob/6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3/docs/game/first-descent-minute.md). Il volume nativo `abyss_001_combat_gate` e la mesh visiva hanno compiti distinti. Controllare che il volume fermi Kael quando la grata è visibile. All’apertura il [codice di #103](https://github.com/eidolon-game/eidolon-main/blob/6a0b4661dd3b0ffec83df8d58b7fb9d2a214a0e3/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L339-L352) nasconde la grata e disattiva la collisione del volume. Verificare assenza di residui o ombre, attraversamento continuo fino a X ≥ 2055 cm e un solo evento di uscita dopo un solo Strisciante. Lasciare invariati progressione e salvataggi della campagna. Per la campagna ordinaria vale il percorso distinto a due avversari.

Riferirsi alle [prove di percorso e camera](../../docs/studio/art/first-descent-targets.md) e al [collaudo della sala #97](https://github.com/eidolon-game/eidolon-main/pull/97). Separare **ESITO** di import, resa, costo e partita. Scrivere **NON ESEGUITO** per le prove omesse. **RICEVUTO** spetta a Simone dopo il riscontro di Brendon. Nessun merge richiesto.
