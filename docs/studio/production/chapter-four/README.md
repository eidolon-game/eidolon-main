# 00 → 08 · Ingresso capitolo 4, contratto V1

**17 dicembre 2026 · Variante locale di confronto.** Produttore di Valdris eseguito in C++17 con servizi UE sostitutivi. Consumatore di test esplicito. Nessuna modifica al prologo, al sottosistema, allo schema o al kit. La vista è utilizzata solo dalla prova standalone. [Fixture V1 per 08](fixtures-v1.md) · [Log](standalone.log) · [Manifest di staging](../staging-manifest.json) · [Conflitti degli innesti](../qa-entry/conflicts-08.md).

| Riferimento | Valore |
|---|---|
| Ramo Game e Docs | `feature/00-chapter-four-handoff`, locale, nessuna PR |
| Game di partenza nel kit | `d2def393a8f7d454c7a48b74ae0f8ed603577fb2` |
| Game con adattatore e prova | `f2190c8a54635818d9300ecf69d335cb79e87910` |
| Tree atteso del solo delta applicato alla base | `fc440fa9fbaa27f9f4726c291e6c016595d43f03` |
| Tools del kit, invariato | `17c09447a56646c309cd2638013fc2a72e224a1f` |
| Docs del kit e base documentale successiva | `89afc19ce14ee7b82293925e8e65c6200d4b0d85` → `18999e8222eb9b9e0d2d36cb770e954c32929816` |

## Punto di consegna

In Game, `Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp`, metodo `Interact`, la conferma di Riven e la vicinanza alla Gilda consentono di ascoltare l'avvertimento. L'interazione successiva chiama `FinishSecondDay()` alla riga 191 della base. Il controllo di prossimità e l'avvertimento appartengono al prologo. L'avvertimento è transitorio. Dopo un riavvio da capitolo 3 va ascoltato di nuovo.

In `Source/Eidolon/EidolonCampaignSubsystem.cpp`, righe 790–808, il produttore valida thread, salvataggio, ricevute, slot e mappa. Duplica lo stato, aggiunge `chapter_3_resolved`, imposta capitolo 4 e conteggio zero. Solo dopo il successo di `WriteCheckpoint` pubblica la copia. Un errore lascia attivo il capitolo 3. La ricevuta persistente blocca un secondo completamento.

Il nuovo header `Source/Eidolon/Integration/EidolonChapterFourHandoff.h` espone `EidolonChapterFourHandoff::Read(*Campaign, 1)`. Leggere sul game thread solo dopo la conferma della scrittura o di una ricarica riuscita. Un caricamento fallito può lasciare attivo uno stato precedente. Non usarlo come conferma del nuovo slot.

- La vista per valore contiene versione del contratto, checkpoint di percorso, obiettivo richiesto, piano effettivo, destinazione e revisione attesa. La versione del contratto è indipendente dallo schema di salvataggio.
- V1 richiede capitolo 4, cursore 7, ricevute dei primi due capitoli, Riven e chiusura del terzo, nessun finale, obiettivo `dungeon` a 0 su 1. Il piano authored grezzo 0 implicito o 1 esplicito produce piano effettivo 1, prossimo 2, revisione 1. `RealityRevision` e `AbyssFloor` dell'Arena restano separati.
- La vista non trasporta una seconda copia mutabile del salvataggio. L'autorità resta la medesima istanza del sottosistema. Una rilettura non scrive, non remunera e non viaggia. Una versione sconosciuta o uno stato incompatibile dà vista assente. Non utilizzare V1 come filtro sui piani successivi.

## Riprodurre su una copia dedicata

Usare il checkout Game di confronto indicato sopra oppure una copia pulita del Game del kit. Nel secondo caso, da Game e in Bash, puntare PATCH al file locale ricevuto tramite canale autorizzato. La patch contiene solo il nuovo header, tre file di prova e `docs/handoff/00.md`. Non applicarla direttamente sul ramo di 08.

```bash
set -eu
test "$(git rev-parse HEAD)" = d2def393a8f7d454c7a48b74ae0f8ed603577fb2
test -z "$(git status --porcelain)"
echo "b85bca25cd5f25ef747ac4e1bf04a009c6ca5314d62c19581248f150b0ec129c  $PATCH" | sha256sum -c -
git apply --check --index "$PATCH"
git apply --index "$PATCH"
test "$(git write-tree)" = fc440fa9fbaa27f9f4726c291e6c016595d43f03
```

Da Game, Python 3.10+ e GCC C++17 su Linux. DOCS indica la radice del checkout Docs contenente il fascicolo QA c588057. Lasciare attivi gli assert.

```bash
set -eu
python3 -B scripts/verify_portable.py
out=$(mktemp -d)
c++ -std=c++17 -Wall -Wextra -Werror -pedantic -I Source/Eidolon "$DOCS/production/qa-entry/boundary_rejections.cpp" -o "$out/boundary"
"$out/boundary"
ENTRY_SANITIZE=1 python3 -B tests/test_chapter_four_handoff.py -v
ENTRY_MUTATIONS=1 python3 -B tests/test_chapter_four_handoff.py -v
```

La suite riusa `tests/campaign_route.cpp`, i test Python di percorso e i quattro rifiuti QA. La prova aggiuntiva in `tests/test_chapter_four_handoff.py` estrae i corpi completi dal checkout in una directory temporanea, incluse le funzioni di conferma, scrittura, lettura e interazione. Se cambiano firme o impaginazione, rivedere l'estrazione. Compila con gli header veri del sottosistema e del salvataggio e i dati degli obiettivi del candidato. `tests/chapter_four/services.h` sostituisce oggetti del motore, prossimità, mappe, livello, storage in memoria e servizi UE. `tests/chapter_four/entry.cpp` contiene le verifiche e il consumatore sostitutivo.

Esito su GCC 14.2.0 e Python 3.12.14. Passati 16 test Python e 26 suite C++17 della pipeline, i quattro rifiuti QA e la nuova prova con ASan e UBSan. Rifiuto di scrittura e ripresa confrontano tutti i 29 campi dichiarati. Il tentativo successivo produce una sola conferma. Una nuova istanza ricarica in memoria e richiede una volta AbyssFloor002 dopo la simulazione della mappa mancante. Individuati tre guasti deliberati solo in copie temporanee, pubblicazione anticipata, perdita di oro e doppia scrittura.

## Confronto richiesto alla chat Campagna

1. Fornire in un canale autorizzato il codice effettivo di Route con basi, tree, digest, test e sei innesti distinti. La consegna E indica Game `0098092` per il codice testato e `c8daee6` per l'handoff. F e authoring hanno riferimenti separati nel manifest. I dati dei 23 capitoli non sostituiscono il salvataggio o il manifest di cook.
2. Dopo revisione degli innesti sulla copia separata, confrontare la vista con il controllo in sola lettura `AcceptsDescent` citato da 08. Verificare prima firma e condizioni sull'implementazione disponibile. Usare la stessa istanza sul ramo di ingresso del capitolo 4 in Valdris, prima del viaggio. Conservare `Plan`, la rivalidazione `Resolve` e il controllo del pacchetto. Verificare il caso implicito, quello esplicito, la ripresa e il rifiuto di uno stato incoerente. Un disaccordo va riportato senza forzare avanzamenti. Mantenere a zero il credito dell'obiettivo fino al Guardiano.
3. Restituire SHA e risultati sullo stesso checkout di `tests/continuity/run.py` e `tests/route_packages.py -v` quando disponibili. Restano in attesa il confronto col codice 08, la serializzazione UE, il caricamento da disco in un secondo processo e il playtest su host autorizzato a costo zero. Nessun invio effettuato.
