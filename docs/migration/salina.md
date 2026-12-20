# Il sale vivo delle Cripte

I piani 1–10 usano l'albero di salgemma `N01_albero_A` e la cascata `M01_A` già importati. Se i modelli mancano o le dimensioni sono incompatibili resta il percorso precedente. Gli altri biomi conservano le proprie specie.

## In gioco

- Il tronco blocca il passaggio per 46 cm di raggio. Si radica fra quattro caselle, almeno a 130 cm da ogni linea mediana. Un personaggio di raggio 38 cm conserva 46 cm di margine percorrendo quegli assi. La chioma si alza fino a 6,20 m a cielo aperto e si riduce a 3,58 m al coperto.
- La pianta sceglie i gruppi di asterischi, fino a dieci. Lo spazio libero richiesto esclude le nicchie, i ponti, la prima zona, gli affacci e gli arredi. Si rinuncia alla radice quando mancano spazio o distanza dalle scale. Non si modificano i dati della mappa.
- Portare Acqua entro nove metri fa vibrare l'albero. Durante il preavviso di 1,2 s si può cambiare elemento, ripararsi dietro un muro o allontanarsi oltre dieci metri. Il Vento dona fino al 25% della vita massima una volta per albero entro cinque metri, a vista.
- Una cascata visibile da lontano si colloca tra il quadrato esplorabile e la corona di roccia. La base resta almeno 225 cm da entrambi. Nessuna collisione o sorgente di luce aggiuntiva per il monumento.

## Prove ripetibili

Eseguire `python -B tests/test_salina.py -v` con `GOLA_DATI` rivolto alla cartella delle tre raccolte di sezioni, `GOLA_SORGENTI` alla radice dell'arte con NaturaLuci e Monumenti, `GOLA_CONTENUTI` alla cartella dei pacchetti Eidolon. I controlli delle risorse private vengono omessi in loro assenza.

Compilare separatamente `tests/salina.cpp` in C++17. Passargli sull'ingresso standard l'uscita di `python -B tests/test_salina.py --casi`. Confronta la ricerca in uso con le coordinate previste dal calcolo indipendente. Le 114 piante per otto trasformazioni sono stanze isolate. Non rappresentano la popolazione finale di un piano composto.

In Unreal verificare le righe `[SALINA]`, gli ingombri dal livello del giocatore e la risposta con Vento e Acqua. Percorrere i due assi che affiancano il tronco, cambiare arma durante l'avviso, ripararsi, tornare, scendere al piano seguente e rientrare a Soglia. Controllare anche una stanza coperta e l'assenza di doni o colpi dalle piante del piano precedente.
