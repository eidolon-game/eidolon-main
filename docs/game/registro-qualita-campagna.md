# Registro Qualità della campagna di Eidolon

**Decisione di integrazione.** Tenere ferme #165 e #175 fino a correzione e riprova sui nuovi SHA, come concordato in [#91](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7956724289). Il primo difetto può impedire il completamento della raccolta nel simulatore. Il secondo può far accettare una ripresa incoerente. Nessuna evidenza di perdita di dati in una partita reale.

[Perimetro documentale #179](https://github.com/eidolon-game/eidolon-main/issues/179) · Base `main` [`adb3f4ba07edd885ff24a4c2e19faa42d2294117`](https://github.com/eidolon-game/eidolon-main/commit/adb3f4ba07edd885ff24a4c2e19faa42d2294117) · [Regia di Prima Discesa](https://github.com/eidolon-game/eidolon-main/blob/b11d418b85cd27a3121c578bbd58a20e4ada7b25/docs/game/prima-discesa-regia-cinque-minuti.md#L123-L138) [`b11d418b85cd27a3121c578bbd58a20e4ada7b25`](https://github.com/eidolon-game/eidolon-main/commit/b11d418b85cd27a3121c578bbd58a20e4ada7b25).

**P0** indica un rischio per progressione, ripresa o scelte irreversibili. **P1** riguarda la leggibilità di gesto, comando e scena. Ogni esito vale per la prova indicata. Le proposte narrative richiedono accordo tra Regia e Sviluppo. Simone cura l’integrazione, coordinata da Simba. A Brendon spettano import, Windows e prove in partita.

**Unreal 5.9.0** · Stato **NON ESEGUITO** per ciascuna verifica di questa revisione, dalla compilazione e dall’import fino ad avvio, partita, ripresa in un nuovo processo e packaging.

## P0 da correggere per primi

### 1. #165 · Il reperto mancante resta bloccato a C6

**FAIL nel simulatore** · [Consegna #164](https://github.com/eidolon-game/eidolon-main/issues/164#issuecomment-7955958676) · [`16536ce479a5db11fcbe704775335427a870a08a`](https://github.com/eidolon-game/eidolon-main/commit/16536ce479a5db11fcbe704775335427a870a08a) · [Scrittura esclusiva del temporaneo](https://github.com/eidolon-game/eidolon-main/blob/16536ce479a5db11fcbe704775335427a870a08a/tests/first_descent/veyr_resume.py#L67-L77).

1. A casa Veyr, dopo l’incontro, partire dal capitolo 2 con cursore 6 e revisione 0. Sono confermati il registro di nascita (L) e il disegno (J). Mancano gli abiti (K).
2. Lasciare un file regolare `.pending` incompleto accanto al dato valido, come dopo un’interruzione prima della sostituzione. Rileggere e confermare la battuta 004 di K per due volte, senza rimuovere il residuo.
3. **Osservato** · Due tentativi su due falliscono. Il dato valido rimane identico e la fase resta `inspect`. Isolando il residuo nella sola prova, il terzo tentativo raggiunge `answer` con tre reperti.

Il [PASS Windows di #164](https://github.com/eidolon-game/eidolon-main/issues/164#issuecomment-7956447964) resta valido. Il [caso esistente](https://github.com/eidolon-game/eidolon-main/blob/16536ce479a5db11fcbe704775335427a870a08a/tests/test_veyr_resume.py#L123-L134) rimuove la directory in conflitto prima del ritentativo. Anche la [prova alla battuta 009](https://github.com/eidolon-game/eidolon-main/issues/164#issuecomment-7956690572) riguarda un passaggio diverso.

**Sviluppo** · Usare un temporaneo univoco per tentativo oppure gestire il residuo solo dopo aver escluso uno scrittore attivo. Preservare il dato valido. **PASS** se la prima ripresa consente di completare solo K senza manutenzione e arrivare alla risposta M. **FAIL** se occorre intervenire sui file o si perde un reperto.

### 2. #175 · La prima lettura può dare un falso positivo

**FAIL nel controllo congiunto** · [Consegna #174](https://github.com/eidolon-game/eidolon-main/issues/174#issuecomment-7956396736) · [`4e0add24d2f0b2bc67d290cbf953da90019a23df`](https://github.com/eidolon-game/eidolon-main/commit/4e0add24d2f0b2bc67d290cbf953da90019a23df) · [Controllo della seconda visita](https://github.com/eidolon-game/eidolon-main/blob/4e0add24d2f0b2bc67d290cbf953da90019a23df/tests/first_descent/rehearse_sequence.py#L58-L82).

Il produttore e il modello di scena effettuano rispettivamente otto e cinque scritture simulate distinte. La prova pubblicata riporta 24 percorsi. Il controllo aggiuntivo isola `home` prima dell’[invio della risposta al C++](https://github.com/eidolon-game/eidolon-main/blob/4e0add24d2f0b2bc67d290cbf953da90019a23df/tests/first_descent/rehearse_sequence.py#L97-L104). Mantiene intatti i dati persistiti. Cambia un solo campo nella riga restituita al riavvio, dopo L → J → K.

| Prima lettura della seconda visita | Atteso | Osservato |
| --- | --- | --- |
| C6 integro, tre reperti | Accettare | PASS, tre identità |
| `revision` da 0 a 1 | Rifiutare | FAIL, tre identità |
| `cursor` da 6 a 5 | Rifiutare | FAIL, tre identità |
| `chapter` da 2 a 3 | Rifiutare | FAIL, tre identità |
| `session` da 2 a 1 | Rifiutare | FAIL, tre identità |
| `target` da `null` a `drawing` | Rifiutare | FAIL, tre identità |
| `after` senza `clothes` | Rifiutare | PASS, reperto mancante rilevato |

**Sviluppo** · Richiedere anche sulla rilettura la terna 2/6/0, una sessione nuova e il bersaglio nullo. Confrontare con il [lettore di #168](https://github.com/eidolon-game/eidolon-main/blob/b7799d4311dfb81a264291a98b04bd02c69de6df/tests/test_noah_riven.py#L30-L43). **PASS** se si accetta il controllo integro, si respingono le sei varianti alterate prima di M e restano validi i percorsi nominali. **FAIL** se ne passa anche una. Le alterazioni sono introdotte da QA. Nessuna prova che il produttore ordinario le generi.

### Riproduzione dei due casi fuori motore

Python 3.12, sola libreria standard. In una cartella di prova vuota salvare i byte originali di [`veyr_resume.py`](https://github.com/eidolon-game/eidolon-main/blob/16536ce479a5db11fcbe704775335427a870a08a/tests/first_descent/veyr_resume.py) e [`rehearse_sequence.py`](https://github.com/eidolon-game/eidolon-main/blob/4e0add24d2f0b2bc67d290cbf953da90019a23df/tests/first_descent/rehearse_sequence.py) ai due SHA sopra. Eseguire il blocco con `python3 -I -B -` dalla stessa cartella, senza ottimizzazioni. Il blocco controlla le impronte delle due sorgenti prima di eseguirle. Per collaudare una correzione verificare prima le nuove impronte con l’autore e aggiornare i riferimenti nella copia di prova.

Il primo caso chiama direttamente le funzioni del simulatore. Il secondo usa processi Python separati per le visite e altera soltanto la risposta in memoria. Sulle revisioni indicate QA ha ottenuto `inspect`, `inspect`, `answer`, poi sei accettazioni e un rifiuto. Il risultato atteso dopo la correzione è una sola accettazione su sette per #175.

```python
import json
import runpy
import subprocess
from contextlib import chdir
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

worker = Path("veyr_resume.py").resolve()
joint = Path("rehearse_sequence.py").resolve()
assert sha256(worker.read_bytes()).hexdigest() == "fe1bbd90b06268b0de0d1e7931a3d531e7aac66fdd44bd47fe821da8dc7e2024"
assert sha256(joint.read_bytes()).hexdigest() == "fcf4945ae498d2c91e43966d71ab6c007f4983731169f12a65fc6d76e6dfe4cf"
v, home = runpy.run_path(str(worker)), runpy.run_path(str(joint))["home"]
snapshot = v["FIXTURE"]
with TemporaryDirectory() as tmp, chdir(tmp):
    scene = dict(phase="met", confirmed=["birth_record", "drawing"])
    good = json.dumps(dict(v["NIGHT"], scene=scene)).encode()
    snapshot.write_bytes(good)
    pending = snapshot.with_suffix(".pending")
    pending.write_bytes(b'{"chapter":2')
    for visit in (1, 2, 3):
        if visit == 3:
            pending.rename("residuo-isolato")
        state = json.loads(snapshot.read_bytes())
        candidate = v["propose"](state, dict(target="clothes", line=4))
        try:
            v["persist"](candidate)
        except FileExistsError:
            assert snapshot.read_bytes() == good
        print(visit, v["read_scene"](json.loads(snapshot.read_bytes()))[0])

run = subprocess.run
ids = [(4, i) for i in range(1, 10)] + [(7, i) for i in (5, 6, 1, 2, 3, 4)]
cases = [{}, {"revision": 1}, {"cursor": 5}, {"chapter": 3},
         {"session": 1}, {"target": "drawing"}, {"after": ["birth_record", "drawing"]}]

def reply(*args, **kwargs):
    result = run(*args, **kwargs)
    if json.loads(kwargs["input"])["session"] == 2:
        row = json.loads(result.stdout)
        row.update(change)
        result.stdout = json.dumps(row)
    return result

for change in cases:
    with TemporaryDirectory() as tmp, patch.object(subprocess, "run", reply):
        (Path(tmp) / snapshot).write_text(json.dumps(v["NIGHT"]), encoding="utf-8")
        try:
            items = home(Path(tmp), worker, "it", ids, "LJK")
        except ValueError as exc:
            print(change, "rifiutata", exc)
        else:
            print(change, "accettata", len(items))
```

## Altri P0 lungo il percorso

Le prove sui comandi isolano i rami indicati con servizi sostitutivi C++17. Contano le richieste, senza presupporre che il motore le esegua.

| Sequenza e fonte | Prova e verdetto | Criterio di riprova e referente |
| --- | --- | --- |
| C4 → C5, [uscita](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L265-L277) e [richiesta](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/EidolonCampaignSubsystem.cpp#L739-L748) | **FAIL sulle richieste.** A C4, uscita raggiungibile, mappa disponibile. Due pressioni complete prima dell’arrivo producono due chiamate a `OpenLevel` e cursore 4. La [tenuta del pulsante di #170](https://github.com/eidolon-game/eidolon-main/blob/277cdec2bf4e04d30d40bcd72910b67506f69583/tests/first_descent/anomaly_return.cpp#L112-L116) è un caso distinto. | **Sviluppo** limita gli invii durante il viaggio e riabilita il comando su errore. **Brendon** verifica una richiesta, un arrivo e un solo C5. FAIL se partono richieste sovrapposte o il ritentativo resta bloccato. |
| C7 prima di Riven, [segnale della base](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L41-L50) e [proposta #178](https://github.com/eidolon-game/eidolon-main/blob/9ae0dbddc3656279569dfc67648ff9a17c39464e/tests/first_descent/veyr_checkpoint.cpp#L3-L25) | **FAIL sulla base, PASS nella proposta** per i [dieci stati sintetici di #177](https://github.com/eidolon-game/eidolon-main/issues/177#issuecomment-7956545926). La base ammette anche revisioni −1, 0, 2 e 99. Il controllo aggiuntivo richiede 1. | **Sviluppo** distingue la validità dello stato dai [riferimenti della scena](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L143-L154). **Brendon** verifica nel nuovo processo dello stesso profilo [lettura 3/7/1 e poi Valdris con `meet_riven`](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Studio/Tools/scripts/check_campaign_resume.py#L96-L105) prima di un comando. FAIL se manca una riga, riappare la rivelazione o si ripete la scrittura. |
| Dopo Riven, [ritorno a Valdris](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L283-L317) | **FAIL sul guasto simulato.** Conversazione salvata, uscita in portata, mappa assente. Due interazioni in IT ed EN, zero viaggi e nessun avviso. Ripristinando la mappa parte una richiesta senza riscrivere il dialogo. | **Sviluppo e UI** segnalano il mancato viaggio e consentono di riprovare. PASS con avviso, recupero e una sola conversazione. FAIL se il comando resta muto. |
| Capitoli 3 e 6, [missioni](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Data/Quests/campaign_quests.json) | **Decisioni aperte.** Dopo Riven [la Gilda](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L211-L225) può chiudere il secondo giorno col solo avvertimento. [Copione 3](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/narrative/screenplay/act-01/chapter-03.md#L38) e `mq_03` elencano requisiti diversi. Al 6 [il diario resta opzionale](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L256-L285) mentre il [copione](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/narrative/screenplay/act-03/chapter-06.md#L19) lo include nel completamento. | **Regia e Quest** concordano gli incontri obbligatori e il recupero del diario. PASS se dopo il riavvio è disponibile la prima azione mancante. FAIL se si salta una tappa richiesta o un’attività facoltativa impedisce di partire. |
| Capitoli 22–26, [ritrovamento e Scala](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L234-L244) | **PASS di ordine nella sorgente.** Scomparsa, passaggio, ritrovamento, due chiavi e salita. [Libertà](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/EidolonCampaignSubsystem.cpp#L902-L906) richiede insieme `lost_memories`, `eidolon_aid` e `origin_truth`. | **Quest e Brendon** riaprono prima e dopo ciascuna chiave e tolgono un requisito per volta sui profili di prova. FAIL per salto, duplicazione o quarto esito indebito. PASS se ripresa e opzioni coincidono col profilo. |
| Capitolo 26, [selettore](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Quest/Route/EidolonCampaignRouteInput.h#L10-L18) e [invio](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Quest/Route/EidolonCampaignRouteGameMode.cpp#L140-L173) | **Rischio di scelta involontaria.** Quattro esiti già offerti, comandi 0–4, in/fuori portata e modalità memoria sì/no. Su 80 combinazioni, 76 rifiuti corretti e 4 invii alla prima pressione valida. Il [copione](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/narrative/screenplay/act-10/chapter-26.md#L16) chiede conferma esplicita. | **Regia e UI** distinguono scelta e conferma e mostrano le [direzioni del pad](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/EidolonCharacter.cpp#L306-L313). PASS con esito intenzionale, senza scadenza, e un solo epilogo alla riapertura. FAIL se un input esplorativo decide il finale. |

## P1 e copertura del registro

- **Guida e dialogo.** A quota e visibilità uguali il [punto di Riven](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/scripts/create_first_descent_floor.py#L207-L216) è 200 cm oltre il checkpoint. Nella prova di distanza a Y 500, X 519 è fuori portata e X 520 raggiunge il limite di 180 cm. Dopo la conferma la [frase resta disponibile](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/EidolonAbyssFloorGameMode.cpp#L372-L378) mentre la guida indica l’uscita. UI e Regia verificano che si trovi Riven senza aiuti e che il testo si chiuda alla conferma riuscita. FAIL se la battuta segue Kael fuori dallo scambio.
- **Testi IT/EN.** In [#173](https://github.com/eidolon-game/eidolon-main/blob/4b3c6d50874061fb05a140f641a3f3011f95e5ed/tests/first_descent/readthrough.py#L76-L88), K → J → L, scelta A e poi R ripresentano la sola conferma finale. Testi deve chiarire se si aspetta o si cambia risposta. In [capitolo 8](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/docs/studio/narrative/screenplay/act-04/chapter-08.md#L11) distinguere Valdris dalle sei mete nuove. FAIL se la guida suggerisce una settima visita o un ripensamento impossibile.
- **Incontro.** [#161](https://github.com/eidolon-game/eidolon-main/blob/755873120f6fdd9b9dc0e99b820ae4203d9f722d/ContentSource/CampaignThroat/proof/coverage.json) a [`755873120f6fdd9b9dc0e99b820ae4203d9f722d`](https://github.com/eidolon-game/eidolon-main/commit/755873120f6fdd9b9dc0e99b820ae4203d9f722d). I fotogrammi Blender mostrano più rilievo di lato. A f21, 0,20 s prima dell’urto, in asse Kael copre 153 campioni su 153. **FAIL in asse nello studio.** Manca una seconda luce appaiata a destra. Regia e Asset 3D verificano che posa e mandibole anticipino il colpo anche in muto, a velocità reale e senza affidarsi solo al rosso.
- **Oggetti.** [Giocattolo #172](https://github.com/eidolon-game/eidolon-main/blob/ffd68ec3e8cd93b8a9ac2a75150da78755594b50/ContentSource/CampaignNoahSword/proof/contact.json) a [`ffd68ec3e8cd93b8a9ac2a75150da78755594b50`](https://github.com/eidolon-game/eidolon-main/commit/ffd68ec3e8cd93b8a9ac2a75150da78755594b50) e [sigillo #176](https://github.com/eidolon-game/eidolon-main/blob/c2f5deace90b9306838c44e3a729d01d48894eda/ContentSource/CampaignAegis/proof/contact.json) a [`c2f5deace90b9306838c44e3a729d01d48894eda`](https://github.com/eidolon-game/eidolon-main/commit/c2f5deace90b9306838c44e3a729d01d48894eda). **PASS statico** per legatura e pagine nelle due luci. Regia e Asset 3D controllano continuità del profilo, dita e riflessi durante la consegna. FAIL se la presa cambia forma, lo spago attraversa le dita o il riflesso cancella le pagine. [Abiti #157](https://github.com/eidolon-game/eidolon-main/issues/157#issuecomment-7954357851) a [`2fa51ea76011c099fe934593db1f88f5d0778bcd`](https://github.com/eidolon-game/eidolon-main/commit/2fa51ea76011c099fe934593db1f88f5d0778bcd) invariati, senza nuova prova visiva.
- **Capitoli 4–26.** **PASS strutturale.** Confrontare ID, atto e titolo italiano delle 23 [schede di campagna](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Content/Eidolon/Data/campaign.json) con le missioni principali. Espandere le [azioni specifiche](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Quest/Route/EidolonCampaignRoute.h#L184-L277) includendo alternative e finali, escludendo uscite ricorrenti e prove generate della Scala. Cercare una sola [stazione](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Quest/Route/EidolonRouteAnchors.inl) per ID e capitolo, incluso il capitolo 0 condiviso, con [guida](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/Quest/Route/EidolonCampaignRouteText.h#L122-L151) o comando dedicato. Riscontro su 50 azioni, 44 battute ordinarie e 2 interazioni facoltative di Edran, con interlocutori e testi IT/EN. Quest corregge ID ambigui o destinazioni mancanti. La presenza in mappa resta da verificare.

## Revisioni di supporto e ripresa del collaudo

| Prova | Commit esaminato | Limite |
| --- | --- | --- |
| [#170, anomalia e ritorno](https://github.com/eidolon-game/eidolon-main/blob/277cdec2bf4e04d30d40bcd72910b67506f69583/tests/first_descent/anomaly_return.cpp#L134-L180) | [`277cdec2bf4e04d30d40bcd72910b67506f69583`](https://github.com/eidolon-game/eidolon-main/commit/277cdec2bf4e04d30d40bcd72910b67506f69583) | Servizi sostitutivi. Verificare in partita la fine del recupero prima di accettare la conferma. |
| [#163, Gilda](https://github.com/eidolon-game/eidolon-main/blob/d3ad86cf6ecc87d900eeefef5af6ac2191a80b51/tests/first_descent/guild_report.cpp#L38-L77) | [`d3ad86cf6ecc87d900eeefef5af6ac2191a80b51`](https://github.com/eidolon-game/eidolon-main/commit/d3ad86cf6ecc87d900eeefef5af6ac2191a80b51) | PASS di coerenza per 5 + 2 + 5 battute e consenso al riposo. La [base](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L347-L350) punta ancora al dormitorio. |
| [#168, risposta e Riven](https://github.com/eidolon-game/eidolon-main/blob/b7799d4311dfb81a264291a98b04bd02c69de6df/tests/first_descent/noah_riven.cpp#L37-L48) | [`b7799d4311dfb81a264291a98b04bd02c69de6df`](https://github.com/eidolon-game/eidolon-main/commit/b7799d4311dfb81a264291a98b04bd02c69de6df) | PASS nel modello per incontro, tre identità distinte e 009 o 010 prima di 011. La [base](https://github.com/eidolon-game/eidolon-main/blob/adb3f4ba07edd885ff24a4c2e19faa42d2294117/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L273-L302) rivela Noah alla porta. |
| [#173, lettura](https://github.com/eidolon-game/eidolon-main/blob/4b3c6d50874061fb05a140f641a3f3011f95e5ed/tests/first_descent/readthrough.py#L48-L88) | [`4b3c6d50874061fb05a140f641a3f3011f95e5ed`](https://github.com/eidolon-game/eidolon-main/commit/4b3c6d50874061fb05a140f641a3f3011f95e5ed) | Prova testuale senza salvataggio, traduzione in revisione. |
| [#178, segnale C7](https://github.com/eidolon-game/eidolon-main/blob/9ae0dbddc3656279569dfc67648ff9a17c39464e/tests/first_descent/veyr_checkpoint.cpp#L5-L8) | [`9ae0dbddc3656279569dfc67648ff9a17c39464e`](https://github.com/eidolon-game/eidolon-main/commit/9ae0dbddc3656279569dfc67648ff9a17c39464e) | Condizione proposta solo nella prova. Nessuna migrazione di salvataggi. |

**Prossimo controllo.** Sui nuovi SHA riprovare prima i due P0 iniziali, poi la sequenza congiunta fino a `meet_riven` e separatamente il colloquio. Registrare su ciascun ticket esistente revisione, esito e limite. Nessun via libera implicito all’integrazione.

Per la sala [Brendon ha confermato il confronto A/B](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7956244873). Usare la stessa camera di gioco, risoluzione, grafica, luce, campo visivo, percorso e comandi. Cambiare una sola variante. Riportare build, SHA, primo scarto e, se disponibile, intervallo in ms tra fotogrammi, separato dal tempo GPU. Per Riven servono ancora versioni confrontabili del ritorno del controllo, della direzione e del primo scambio. In assenza di riprese equivalenti e tempi misurati, confronto giocabile e costo restano **NON ESEGUITI**.
