# Riscontro Cloud per #244

Linux x86_64, Python 3, GCC 14.2, C++17. Prove sul ramo dedicato da #103. Per ripetere da root usare un clone con le revisioni Git indicate nella [preparazione](README.md) e un percorso temporaneo nuovo.

~~~sh
set -eu
d=$(mktemp -d)
for source in tests/first_descent_scene/rules.cpp tests/first_descent_minute.cpp tests/crawler_review.cpp
do
  g++ -std=c++17 -Wall -Wextra -Werror -pedantic -ISource/Eidolon "$source" -o "$d/prova"
  "$d/prova"
done
python3 -B tests/first_descent_scene/test_events.py
python3 -B -m unittest discover -s tests -p 'test_first_descent*.py'
python3 -B tests/canone.py
python3 -B tests/riscontro_innesti.py
python3 -B scripts/create_first_descent_floor.py --validate
python3 -B scripts/first_descent_art.py
python3 -B Tools/FirstDescentScene/sources.py --out "$d/fonti"
sha256sum -c docs/game/first-descent-scene/SHA256SUMS
~~~

| Prova | Risultato osservato e limite |
|---|---|
| Regole della variante | A 30/60/120/240 Hz passano anticipo, contatto, colpo a vuoto, interruzione, frame lungo, salto corto e lungo, recupero, reazione e ingombro del battente. Due traiettorie centrali a 400/650 cm/s, interruzione nell’approccio da 100 cm e rischio al perno. Test matematico senza collisioni UE. |
| Camera | In pianta, bersaglio a 105 cm, visuale libera sull’asse e braccio nominale. Distanza minima del raggio dal centro di Kael da 10,33 a 44,71 cm, solo 2,71 cm oltre il raggio della capsula. Nessuna prova del primo frame a parete, della sagoma animata o della spada. |
| Base e audio | Minuto #103 a 30/60/120 Hz e 654 campioni del tempo dello Strisciante. Anche il test C++ di #154 sulla sua copia a 8d7800e ha superato i contatti, il combattimento e l’uscita a 30/60/120 Hz. Identità del suo header verificata. |
| Python | 3 test di registri sintetici, 9 preesistenti di Prima Discesa, 3 di canone e 6 di integrazione superati. Il lettore rifiuta, fra gli altri, danno senza contatto, clip mancanti, uscita doppia e salute finale incoerente. |
| Risorse | 52 celle, un varco, 8 GLB e 2 suoni della base. Verificati GLB #115 e #151 e gli 11 WAV #105. Estrazione in directory temporanea riuscita, secondo uso della stessa directory rifiutato. |

Le prove C++ compilano le regole portabili. Il componente UE, il lanciatore PowerShell e i pacchetti locali richiedono Windows. Import, compilazione del modulo, montaggio, gioco umano, contatto a schermo, luci, ascolto, prestazioni e confronto con Rattoppo restano da accertare. Nessun risultato sintetico chiude la scena.
