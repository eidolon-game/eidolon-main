# Collaudo assistito del cuore

Il passo 83 isola i dialoghi e l'epilogo del ramo di Varn. La prova entra direttamente al piano 101, modifica l'onore in memoria, riduce le ondate e si sposta davanti alle interazioni. Il registro marca gli aiuti. Un successo non dimostra l'intera discesa, il combattimento ordinario, la navigazione a piedi o il salvataggio. La verifica di archivio resta separata.

Usare in una copia di collaudo con i modelli di Varn e della camera caricati. Parametri aggiuntivi per una singola esecuzione con foto e senza video

```text
-collaudo -collaudodal=83 -solofinale -novideo -fotovarn
```

Durante il passo i salvataggi automatici sono sospesi. La scena richiede lo slot di collaudo, ripristina le scelte narrative precedenti, gli stati dei personaggi, l'onore, la profondità e l'invulnerabilità. Il resto della sessione rimane di prova. Per evitare qualsiasi sovrapposizione conservare il registro e le immagini di ciascun avvio in una cartella separata.

| Parametri aggiuntivi | Incontro | Vene da aprire | Esito |
|---|---|---|---|
| Nessuno | Assente | 3 | La prossima volta |
| `-provamappa` | Carta accettata | 2 | La prossima volta |
| `-rifiutamappa` | Carta rifiutata | 3 | La prossima volta |
| `-provabevi` | Assente | 3 | Il Tredicesimo Signore |

La scelta Bevi è combinabile con uno dei due percorsi della carta. Le due opzioni della mappa insieme devono fallire. L'incontro parte dalla condizione di Nerys già libera. Verificare a parte la decisione all'Ultima Lanterna. L'offerta di alleanza e il canto restano fuori da questa prova.

Passare il singolo registro a `Tools/verifica_cuore83.py` e poi a `Tools/verifica_foto_varn.py`, aggiungendo `--mappa` al secondo lettore solo per la carta accettata. Usare `--foto` per indicare un'altra cartella delle immagini. Ispezionare ogni fotogramma, compresa la carta in caso di rifiuto. Il controllo della scena di ripiego con `-nocameravarn` richiede il solo lettore delle azioni. La verifica delle immagini deve rifiutare i modelli di ripiego.
