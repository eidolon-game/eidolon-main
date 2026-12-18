# Resoconto della notte 12 → 13 novembre

## In breve
- **Soglia va a 60 fps** (prima ~40): le ombre le fanno solo le 3 luci più vicine (erano 63 su 77). Interni a 57-60, dungeon 50-60.
- **Grafica**: materiali fotografici veri (colore + rilievo + rugosità) su strade, muri, pavimenti e pareti del dungeon; 77 modelli fotografici Poly Haven (33 uniti dai pezzi); le Cripte di Sale col kit di pietra "Crypt"; caverne 11-70 rivestite di massi; Soglia con vegetazione cupa (erba secca, ortiche, ceppi, tronchi morti: 1370 piante) e arredo davanti alle case (286 pezzi).
- **Interni più grandi e abitati**: Gilda 22x16 m, Locanda 20x15, Tempio 18x17 (alto 9 m); avventori seduti che bevono e mangiano, Ghorza alla Locanda, Capitano Dorn alla Gilda, Sela dall'erborista, fedeli al Tempio, l'apprendista di Brannock. Si può parlare con tutti.
- **La Casa del Peccato è un locale**: palco con tre pali e ballerine (vestite), 10 stanzini privati con tenda e divanetto, bancone, colonne dorate attorno al centro libero (~20x18 m) per uno scontro con un padrone. Velluto scuro, legno scuro, luci rosse e viola.
- **Porte vere** sugli edifici in cui si entra.
- **La Gola in città è una voragine vera**: prima era un disco nero piatto a filo del terreno. Ora il terreno ha un buco tondo, una parete di roccia scende a pozzo per 45 m, quattro anelli di massi a gradoni spariscono nel buio e dal fondo sale un bagliore rosso debolissimo (si vede di notte). Foto `08b_gola_dall_orlo`. Il fondo è ancora un po' grigio sotto il cielo e la parete al sole è chiara: da rifinire con la nebbia quando faremo la grafica vera.
- **Dungeon**: braci della Selva scurite, piani chiusi un po' più luminosi (le Cripte di più); `-fotopiano=N` per fotografare un bioma.
- **Effetti**: colpi, sangue, morti, parate, ferite e magie per gli 8 elementi (scossa della camera e mini-pausa sui critici).
- **NPC nuovi (MakeHuman)**: 6 corpi umani realistici e vestiti da medioevo (tunica o tonaca), alti 143-178 cm, ognuno con 105 regolazioni del viso (naso, labbra, mento, zigomi, occhi...): la base per le "teste componibili". Importati in Unreal, non ancora nel gioco (serve collegare le animazioni).
- **Bug**: NPC che sparivano girando la camera; torce che saltavano; avvio bloccato dalla finestra nascosta di ZenServer; sentinella degli stati anomali (registra e ti rimette in salvo) senza più falsi allarmi.
- **MetaHuman**: attivato nel progetto; i dati di base (5,75 GB) si stavano scaricando dal launcher.

## Cosa resta / prossimi passi
- Collegare i corpi MakeHuman alle animazioni (retarget) e usarli per folla e interni, con i volti da seme.
- **Build cotta** (gioco finale senza editor): provata, ma con 16 GB la cottura esaurisce la RAM a ~2500 pacchetti su 9900 (l'ho fermata prima del blocco, più volte). Servono più RAM o una strategia diversa (cuocere a pezzi per cartella, oppure meno pacchetti). Configurazione pronta in DefaultGame.ini.
- **Animazioni dei corpi nuovi**: catene di retarget giuste (9 su 9), ma la creazione delle animazioni si ferma con "scheletro di destinazione non trovato": da guardare con l'editor aperto.
- Megascans per gli edifici di Soglia (serve il launcher) e un goblin vero al posto del segnaposto.
- LOD delle mesh statiche (lo script per le creature ha funzionato: tutte le creature hanno 3 livelli; per le statiche il commandlet non ha l'API giusta).
- Collaudo: 126 prove su 127; l'unica fallita era la bacheca della Gilda coperta da una delle persone nuove (spostata).
- Il tuo bug "non riesco a uscire dal villaggio interno": dimmi dove resti bloccato.
