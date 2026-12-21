# Strisciante · primo incontro di Prima Discesa

[Incarico #101](https://github.com/eidolon-game/eidolon-main/issues/101) · [accordo sulla sala #91](https://github.com/eidolon-game/eidolon-main/issues/91) · [verifica in gioco #94](https://github.com/eidolon-game/eidolon-main/issues/94)

**Preparato e misurato fuori motore.** L’importazione, il collegamento al movimento, la resa dalla camera di Kael e il confronto con Rattoppo Cinema restano da verificare in UE 5.9.0.

## Sorgente e riproduzione

[SK_CrawlerMotion.glb](SK_CrawlerMotion.glb) contiene cinque sequenze, gerarchia e matrici inverse di posa delle 22 ossa. Il file compatto conserva gli indici dei nodi e omette la mesh e le immagini. Un visualizzatore che richiede una superficie può mostrare una scena vuota. Il [manifesto](manifest.json) identifica la revisione e le impronte SHA-256 della sorgente e del GLB.

Il [master originale](../FirstDescentRig/rig.json), le cinque animazioni e il generatore sono del progetto Eidolon, con [tutti i diritti riservati](../../COPYRIGHT.md). Nessun contributo grafico esterno. Il master resta invariato, inclusa la clip di 1,8 s con contatto previsto a 0,55 s.

Dalla radice del repository, con Python 3 e senza Unreal, i primi due comandi verificano il candidato in memoria. Il terzo richiede NumPy, verificato con 2.3.5. Solo l’autore del GLB usa `--write` sul generatore per rigenerare il file compatto e il manifesto.

```sh
python3 -B Studio/Tools/scripts/creatures/first_descent_motion.py
python3 -B tests/test_first_descent_motion.py -v
python3 -B tests/test_first_descent_motion.py --geometry
```

Per una prova di import in una cartella separata, `--with-mesh` invia sullo standard output binario una copia completa con mesh, materiali, attacco e le cinque nuove sequenze. Il comando seguente crea un file nuovo nella directory di prova indicata. Eseguirlo dalla radice con una destinazione autorizzata già esistente, esterna al checkout. Su Windows si può usare `python` al posto di `python3`.

```sh
python3 -B -c "import pathlib,subprocess,sys; b=subprocess.check_output([sys.executable,'-B','Studio/Tools/scripts/creatures/first_descent_motion.py','--with-mesh']); pathlib.Path(sys.argv[1]).open('xb').write(b)" /percorso/di/prova/CrawlerReview.glb
```

Copia completa di riferimento su Linux x86-64, Python 3.12.14, 13.121.268 byte, SHA-256 `f82567b32ac5a265a068937b80256060a82cea55a47f7a661d439267f85cf693`. Il percorso di import esistente [accetta una sola sequenza](../../scripts/first_descent_rig.py). Tenere separata questa prova, verificare lo scheletro e mantenere il pacchetto di attacco originale.

## Riproduzione delle clip

Assi glTF in metri, +Y verticale, +Z in avanti. Le sequenze sono sul posto. L’attore applica la traslazione e la rotazione di percorso. Conservare sulla radice animata il movimento locale del torace. Per le formule, `u` va da 0 a 1 nella durata della singola clip.

| Clip | Durata | Spostamento dell’attore dalla posa iniziale |
|---|---:|---|
| CrawlerStart | 16/60 s | 24 u² cm, da fermo a 180 cm/s |
| CrawlerWalk | 16/60 s | 48 u cm, ripetibile a 180 cm/s |
| CrawlerStop | 16/60 s | 24 (2u − u²) cm, fino alla posa neutra |
| CrawlerTurnPos90 | 2 s | +90° attorno a +Y, da fermo a fermo |
| CrawlerTurnNeg90 | 2 s | −90° attorno a +Y, da fermo a fermo |

Per le svolte moltiplicare l’angolo finale per `3,6 u²` fino a 1/6, `1,2 u − 0,1` fino a 5/6 e `1 − 3,6 (1 − u)²` nel tratto finale. Controllare il segno dopo la conversione degli assi. La testa anticipa la rotazione. All’inizio e alla fine delle svolte tutte le zampe tornano in posa neutra.

Il primo gruppo mobile è formato da `foot_1_0`, `foot_-1_1`, `foot_1_2`. Le altre tre zampe sostengono il carico, poi i gruppi si scambiano. A 120 Hz i contatti avvengono ai campioni 15 e 31 nella marcia, 19 e 39 nelle svolte e poi ogni 20 campioni fino a 239, con indice da zero. La fase di doppio appoggio dura 1/60 s. Il suono di un appoggio va sincronizzato al contatto effettivo dopo la conversione.

## Prove sulla sorgente

- I test leggono i valori binari, ricostruiscono le matrici delle ossa dalla gerarchia e interpolano fino a 240 Hz. Per ogni zampa seguono due vertici bassi della mesh su terreno piano. Deriva massima durante un appoggio **0,1248 mm** su una soglia di 0,5 mm. Una prova negativa con 46 cm al posto di 48 cm per ciclo viene respinta.
- La proiezione della radice rimane almeno 71,2 mm dentro il triangolo delle tre caviglie in appoggio. L’escursione verticale della radice nella marcia è 15,86 mm. Sono misure cinematiche. Il baricentro fisico, l’inerzia percepita e la risposta delle articolazioni richiedono la revisione in movimento.
- `--geometry` applica le pose ai 23.829 vertici originali in 581 campioni. In assi locali altezza 65,61–67,72 cm, lunghezza 117,34–122,03 cm. Fra artigli adiacenti dello stesso lato resta un margine lungo Z di almeno 2,04 cm. La verifica riguarda questi artigli e il piano di appoggio.
- Nella proiezione di controllo a 1280 × 720, FOV orizzontale 90°, camera orizzontale a 4 m che segue il centro dell’attore con offset X di 45 cm e quota di 156 cm, l’ingombro varia fra 166 e 192 pixel in larghezza e fra 135 e 160 in altezza. La misura esclude occlusioni, illuminazione, contrasto delle superfici e compressione UE.

In gioco controllare la sequenza continua riposo → partenza → marcia → arresto → svolta → attacco. Annotare velocità e direzione effettive, fotogrammi di contatto, camera e luce. Il [movimento attuale](../../Source/Eidolon/EidolonArenaEnemy.cpp) può arrestarsi al raggiungimento del bersaglio o di un ostacolo senza la rampa qui provata. Una transizione interrotta o una rotazione istantanea richiedono una verifica dedicata. Mantenere invariati collisioni, tempo di attacco ed evento di danno.
