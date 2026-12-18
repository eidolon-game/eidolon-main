# Asset gratuiti da prendere — La Gola

Ricerca del 12 novembre 2026 (solo web, niente login né acquisti). Completa `Docs\ASSET_FAB.md`: quello che è **già in libreria** (Dark Ruins, Old Mine, Soul: Cave, Medieval Village Megascans Sample, Goddess Temple, Game Animation Sample, Underground Tunnel, Free Flame VFX, Human Skeleton, rocce varie…) qui non lo ripeto, salvo quando serve per il contesto.

Scheda grafica di riferimento: **GTX 1660 Ti 6 GB, DX11, niente Nanite/Lumen in gioco** → servono mesh con LOD, texture 2K, niente asset "solo Nanite" (Megaplants, scene "Nanite Displacement").

Legenda priorità: **1** = prendere subito · **2** = utile presto · **3** = scorta / da valutare.

---

## 0. Licenze in breve

| Fonte | Licenza | Uso commerciale nel gioco | Note |
|---|---|---|---|
| **Quixel Megascans su Fab** | Licenza Standard di Fab (Epic) | Sì | Dal **5 nov 2026** Epic ha annunciato tutta la libreria (~23.000 asset: ~8.000 modelli 3D, ~11.000 superfici) **gratis per sempre**; i listini Fab vanno a 0 € entro il **12 nov 2026** (oggi). Ora anche "Allows usage with AI: Yes". Chi aveva comprato Megascans dal 1/1/2025 viene rimborsato in credito Epic. Fonti: [CG Channel](https://www.cgchannel.com/?p=179945), [80.lv](https://80.lv/articles/entire-quixel-megascans-library-now-available-for-free/), [Creative Bloq](https://creativebloq.com/news/the-worlds-biggest-library-of-scanned-assets-for-3d-artists-is-now-free-and-it-seems-that-this-time-its-for-good). Pagina venditore: https://www.fab.com/sellers/Quixel%20Megascans |
| Contenuti Epic gratuiti (Paragon, Infinity Blade, Game Animation Sample, MetaHuman) | Licenza Epic/Fab, **solo per giochi Unreal** | Sì (in UE) | Paragon: vietato usare il marchio "PARAGON" per il gioco. |
| Altri listini Fab gratuiti | Standard Fab (o CC-BY se indicato) | Sì | CC-BY = citare l'autore nei crediti. |
| Poly Haven, ambientCG, Quaternius, Kenney | **CC0** | Sì, senza obbligo di citazione | |
| game-icons.net | CC-BY 3.0 | Sì, citando gli autori | |
| Sketchfab | Varia per modello | Solo CC0 / CC-BY (NO "NonCommercial") | Controllare modello per modello. |
| Mixamo (Adobe) | Royalty-free, serve account Adobe gratuito | Sì, anche giochi commerciali | Vietato ridistribuire/vendere i file come asset a sé. |
| Freesound | Per suono (CC0, CC-BY, CC-BY-NC) | Solo CC0 / CC-BY | Filtrare per licenza. |
| Sonniss GDC Bundle | Royalty-free | Sì, senza citazione | Vietato usarli per addestrare IA. |

**Come importare i Megascans per la 1660 Ti**: nel plugin Fab dell'editor (o scaricando il formato "Unreal Engine") scegliere qualità **Medium (2K)**, **Nanite disattivato** (le mesh Megascans hanno la catena di LOD), e niente mappe Displacement. Le superfici 4K/8K si possono ridurre con `MaxTextureSize 2048` sul gruppo di texture.

**Avvertenza**: i "Megascans claimati" con *Claim All* non compaiono uno per uno nella libreria Fab: si trovano sulla pagina venditore Quixel filtrando "my assets" ([supporto Fab](https://support.fab.com/s/article/I-claimed-Megascans-using-the-Claim-All-button-but-I-can-t-find-my-assets-in-my-Fab-Library-Where-are-they?language=en_US)). Alcuni listini trovati dalla ricerca mostravano ancora 0,99 $ (dato vecchio): ricontrollare il prezzo prima.

---

## 1. Borgo (Soglia: case, piazze, mercato, mura, campagna)

| Pri | Asset | Link | Licenza | Perché | Dimensione |
|---|---|---|---|---|---|
| 1 | **Collezione Megascans "Medieval Village"** — moduli: *Medieval Modular Wall* (muro intonaco + legno 2×2 m con finestra), *Medieval Gable* (timpano in scandole, 4,5 m) e gli altri pezzi della stessa serie (porte, tetti, travi, scale) | https://www.fab.com/listings/896c5dee-7f27-4d68-b589-306597898883 · https://www.fab.com/listings/67a6acb8-d4c7-4342-b0ad-dbdedbb64d40 · (la scena completa, già in libreria: https://www.fab.com/listings/2e11a225-a6ea-4781-a3e1-fe975b461894) | Standard Fab | Sono i pezzi veri con cui Quixel ha fatto il villaggio del sample: case a graticcio e intonaco iperrealistiche, modulari, con LOD | pochi MB l'uno a 2K |
| 1 | **Serie Megascans "Historic Medieval Farm"** — carri, cassapanche, abbeveratoi, attrezzi del fienile (es. *Historic Medieval Farm Chest Wood L 01*, *Historic Medieval Farm Trough Wood 02*) | https://www.fab.com/listings/d488ede6-0fde-415a-b7ae-372a2afc59ad · https://www.fab.com/listings/991f4e05-d4de-4b0c-8e8b-ecd21e3344fd | Standard Fab | Arredo di strade, stalle, mercato e campi fuori città | piccoli |
| 1 | **Serie Megascans "Historic Medieval Church Ruin"** — lastre di pavimento, conci di muro, colonne | es. https://www.fab.com/listings/25aa65b9-edf1-4bd2-abf3-799cd202fae0 | Standard Fab | Tempio della Fiamma Vigile, cimitero, rovine attorno alla Gola; serve anche alle cripte | piccoli |
| 1 | Superfici Megascans per il borgo: acciottolato (cerca "Cobblestone", "Medieval Cobblestone"), coppi/tegole ("Roof Tiles", "Clay Roof"), intonaco ("Plaster"), legno vecchio (*Old Damaged Wood* https://www.fab.com/listings/3ced280f-679d-48e3-9334-855c24496fb7), *Mossy Stone Wall* https://www.fab.com/listings/3521c3c0-34fe-4be9-a96a-48d0e1563ead | https://www.fab.com/sellers/Quixel%20Megascans?listing_types=material | Standard Fab | Materiali tileabili per piazze, tetti e mura: sostituiscono i nostri materiali procedurali | 2K ≈ 20-40 MB l'una |
| 2 | **Megascans "Bazaar"** (bancarelle, tendoni, merci) | https://www.fab.com/listings/ccde8d34-48fc-4876-b1cd-1658af34ffbb | Standard Fab | Mercato alimentare e Mercato Nero (verificare che lo stile non sia troppo mediorientale) | — |
| 2 | Megascans "Wooden Stool", "Wooden Chest", "Wooden Storage Box", "Wooden Bowl" | https://www.fab.com/listings/b599a025-5b2b-4256-8b96-d2a89219a223 · https://www.fab.com/listings/4cf92adb-af73-45ef-8303-31caa3308123 · https://www.fab.com/listings/4416dbdb-247a-446c-bef8-695b8dd20ccb | Standard Fab | Arredo di botteghe, bancarelle, interni | piccoli |
| 2 | **ElderBoom Hollow – Massive Medieval Village Environment** (karaman): 19 case modulari, chiesa con interno, lago, montagne, centinaia di piante | https://www.fab.com/listings/e12de9d5-be28-40df-a387-42ae6f84e05c | Standard Fab (gratis, pare permanente; **IA non ammessa**) | Tanti edifici pronti, LOD "dove serve" | **~12 GB** scompattato (pesante: scaricare con il PC libero) |
| 3 | Infinity Blade: Grass Lands / Fire Lands / Ice Lands (Epic, gratis dal 2015) | cerca su https://www.fab.com/search?q=Infinity%20Blade | Epic, solo UE | Castello, mura, fortezza: stile fantasy più "gioco" che fotografico, ma con LOD e leggero | 1-3 GB l'uno |

Scartati per lo stile o il prezzo: "Medieval Village" di Marco Maria Rossi (era gratis solo fino al 30/12/2025, ora 27 €, stilizzato), kit Hivemind (a pagamento), kit low poly.

---

## 2. Interni (locanda, Gilda, botteghe, case)

| Pri | Asset | Link | Licenza | Perché | Dimensione |
|---|---|---|---|---|---|
| 1 | **Megascans "Medieval Banquet"** — 77 asset: tavole imbandite, pane, carni arrosto, calici, piatti | https://www.fab.com/listings/d422ac6c-ce50-4273-8d4a-2ac594a3a2b2 | Standard Fab | Locanda, Velluto, sala dei banchetti al castello; texture da 1K a 8K (prendere 2K) | — |
| 1 | Poly Haven (CC0): `WoodenTable_01/02/03`, `dining_table`, `WoodenChair_01`, `folding_wooden_stool`, `Shelf_01`, `GothicCabinet_01`, `GothicCommode_01`, `Barrel_01/02/03`, `Lantern_01`, `brass_candleholders`, `Chandelier_01`, `cross_pein_hammer`, `antique_estoc` | https://polyhaven.com/models (scaricabili col nostro `Tools\Arte2D\polyhaven_scarica.py`) | CC0 | Mobili e luci realistici, texture a scelta 1K/2K, nessun obbligo | 5-50 MB l'uno |
| 2 | Megascans "Banquet Wooden Chalice", "Wooden Cup", "Old Wooden Pot", "Wooden Jar" | https://www.fab.com/listings/b634666f-114a-46f0-894e-d90dd2339851 · https://www.fab.com/listings/9f6a6010-be9f-4118-99ce-378255d2ab80 · https://www.fab.com/listings/77b5589f-5ad7-4a9f-89f1-9f7d1290d14a | Standard Fab | Bancone della locanda, cucine, Erborista | piccoli |
| 3 | Megascans "Medieval Tools" e "Castle Ruins" (vecchio Marketplace, **non migrati su Fab**: solo dal Vault del Launcher se già posseduti) | https://www.unrealengine.com/marketplace/en-US/slug/megascans-castle-ruins | Epic | Fucina del fabbro, quartiere del castello | 4K/8K |

Mancano scansioni Megascans di candele e boccali: per ora candelieri di Poly Haven + fiamma VFX.

---

## 3. Natura (campagna fuori Soglia, giardini, cimitero, Bosco Rovesciato)

| Pri | Asset | Link | Licenza | Perché | Dimensione |
|---|---|---|---|---|---|
| 1 | Rocce e terreni Megascans: *Mossy Rocks* https://www.fab.com/listings/b19acfad-4ee1-4c1c-b38d-c001f025268d, *Mossy Rock Cliff* https://www.fab.com/listings/1615470c-5c90-4bdb-93b8-8c9369056523, *Nordic Beach Rock Formation* https://www.fab.com/listings/6a4ee255-9aa7-467e-a93c-a99b06d45409, *Mossy Ground* https://www.fab.com/listings/841455da-9ef2-4e6b-b1cb-e250e0f27c62 | vedi link | Standard Fab | Orlo della Gola, campi, pareti di roccia: fotoscansioni con LOD | pochi MB a 2K |
| 1 | *Fallen Tree* (radici, muschio) https://www.fab.com/listings/33ccbff9-d927-4899-8ac2-07e5d7b82202 · *Tree Debris* https://www.fab.com/listings/3bf21924-a093-42d8-8ba6-cd9f3ad45c5c | vedi link | Standard Fab | Sottobosco, Bosco Rovesciato (tronchi capovolti) | piccoli |
| 2 | Alberi Megascans "classici" con LOD (vecchio pacchetto **Megascans Trees: European Beech**, 17 alberi, materiale con stagioni e vento) | https://api.unrealengine.com/marketplace/en-US/product/megascans-trees-european-beech-early-access | Epic, solo UE | Alberi iperrealistici **non-Nanite** per la campagna: da verificare se è su Fab | — |
| 2 | Poly Haven (CC0): `fir_tree_01`, `fir_sapling`, `dead_tree_trunk`, `dead_tree_trunk_02`, `dry_branches_medium_01`, `fern_02`, `dandelion_01`, `boulder_01`, `bark_debris_01` | https://polyhaven.com/models | CC0 | Abeti, tronchi morti, felci per giardini e cimitero | — |
| 3 | **Megaplants** (European Beech, Dead Pine…) | https://www.fab.com/search?q=quixel+megaplants | Standard Fab | **Solo Nanite Foliage sperimentale**: NON adatte alla 1660 Ti. Scorta per la GPU futura | grandi |
| 3 | ambientCG (CC0): erba, terra, foglie secche ("Grass", "Ground", "Leaves") | https://ambientcg.com | CC0 | Materiali del terreno, alternativa a Poly Haven | 2K ≈ 10-30 MB |

---

## 4. Dungeon, per bioma

| Bioma | Pri | Asset | Link | Licenza | Note |
|---|---|---|---|---|---|
| Tutti | 1 | Rocce di caverna e pareti Megascans: *Icelandic Mossy Rock Formation*, *Cracked Rock*, *Chiseled Rock* | https://www.fab.com/listings/2e8acbe5-1428-4af8-87e2-e54fdac74bd2 · https://www.fab.com/listings/114295b2-950f-4822-9868-f4403ee43d11 · https://www.fab.com/listings/ffcc37c6-26bc-4817-8e26-4e3ef192636d | Standard Fab | Sostituiscono le texture Poly Haven delle pareti (`TexMatFor`) |
| **Cripte del Sale (1-10)** | 1 | Serie "Historic Medieval Church Ruin" (lastre, conci) + *Animal Bones Set 02*, *Skull*, *Animal Skull* | https://www.fab.com/listings/7245f228-7b82-4c70-bccb-4667bff6e5ef · https://www.fab.com/listings/8438ab55-9425-4905-9c2c-6a70b42f81d5 · https://www.fab.com/listings/03398a8c-ba96-4e39-9ccf-e4f175b40405 | Standard Fab | Ossa vere scansionate; per i teschi umani c'è già *Human Skeleton* (CC-BY) in libreria |
| Cripte del Sale | 2 | Sale: nessuna scansione Megascans "salt" trovata → usare *Sand*/*Sand Debris* sbiancate o le superfici "Salt" di ambientCG; cristalli da fare in Blender | https://www.fab.com/listings/a92b22ce-ae5b-4ce8-a240-de7daccff200 · https://ambientcg.com | Standard Fab / CC0 | — |
| **Bosco Rovesciato (11-20)** | 1 | *Fallen Tree*, *Tree Debris*, radici + *Mossy Ground* | (sopra, Natura) | Standard Fab | Montare capovolti sul soffitto |
| **Lago degli Annegati (21-30)** | 2 | *Mossy Stone Wall* (umido, alghe) https://www.fab.com/listings/c6fe222d-a4b8-4245-8059-69b698cb48ec, *Nordic Beach Rock Formation*, *Broken Wood Pieces* https://www.fab.com/listings/fa926f59-0019-4029-917b-f6ecaea435da | vedi link | Standard Fab | Relitti di legno veri non trovati: assemblarli dai pezzi di legno rotto |
| **Caldera Bianca (31-40)** | 1 | *Volcanic Ground* https://www.fab.com/listings/450e3beb-8185-4525-9fbe-9776ddefde45, *Icelandic Lava Rock* https://www.fab.com/listings/d626b0c4-4eeb-4026-aa99-421976c6de73, *Icelandic Lava Rocks* https://www.fab.com/listings/76009b32-0018-43a2-8b8d-9cd7232c2cce, *Icelandic Lava Outcrop* https://www.fab.com/listings/750b0be4-f026-480a-b88f-60d1bf15aee6, *Volcanic Dolerite Rock* https://www.fab.com/listings/80578d77-d2c4-402f-8dc9-97266d05236c, serie "Tundra Icelandic Ground Sulfur" | vedi link | Standard Fab | Insieme alla Lava Tube KHS già in libreria |
| **Mare Sepolto (41-50)** | 2 | *Rusty Boat Hull* (scafo arrugginito, muschio) https://www.fab.com/listings/da93fed6-8313-49a0-beda-7dd195a9abab, *Coast rocks* Poly Haven (`coast_rocks_01…05`, `coastal_cliff_01/02/04`) | vedi link | Standard Fab / CC0 | Scafo in metallo: come superficie per relitti |
| **Pietra che Respira (51-60)** | 2 | *Icelandic Rock Formation* https://www.fab.com/listings/cf97a5a9-3a57-462c-ac10-f481ff09add3, *Icelandic Rocky Ground* https://www.fab.com/listings/199a5e31-b048-490e-8169-c02c942a504e | vedi link | Standard Fab | Il "respiro" lo fa il materiale (World Position Offset) |
| **Sole Nero (61-70)** | 3 | Basalti scuri (*Volcanic Dolerite Rock*) + rovine della Church Ruin | — | Standard Fab | Velluto al 69: Medieval Banquet |
| **Tempo Spezzato / Cenere (71-80)** | 1 | Megascans *Ash* (superficie cenere) https://www.fab.com/listings/c8978e52-72ff-43ff-8315-be9529979784 + rovine bruciate | vedi link | Standard Fab | — |
| **Ventre / Carne (81-90)** e **Bocca (91-100)** | 3 | Nessuna scansione adatta: materiali da fare (pelle bagnata, denti) partendo dalle superfici organiche Megascans ("Meat", "Fat", "Bone") — da cercare | https://www.fab.com/sellers/Quixel%20Megascans?listing_types=material | Standard Fab | Tenere lontani dal "porno-horror": niente gore esplicito |
| Corridoi | 3 | **Underground Tunnel** (già in libreria, gratis fino al **17 nov**) | https://www.fab.com/listings/6c9e3f18-0b5e-4240-9aea-eecb515175c1 | Standard Fab | Industriale: buono solo per pietre e luci di riferimento |

---

## 5. Effetti (Niagara)

| Pri | Asset | Link | Licenza | Note |
|---|---|---|---|---|
| 1 | **Infinity Blade: Effects** (Epic): fuoco, fumo, fulmini, magia | cerca su https://www.fab.com/search?q=Infinity%20Blade | Epic, solo UE | Cascade (vecchio sistema particelle) ma leggerissimo; utile subito per Fuoco/Tuono/Sacro |
| 1 | **[18] Free Spells Niagara** (UrtanoVFX): 18 incantesimi, colore e dimensione regolabili (fuoco, fulmine, rune, cerchi, cura) | https://www.fab.com/listings/967b7892-d46c-4d75-8121-33418a6899ce | Standard Fab, gratis | Stile un po' stilizzato: ricolorare per gli 8 elementi |
| 2 | **Free Magic Niagara** | https://www.fab.com/listings/d0fe50c4-6ebe-40d5-b78a-56960832f49e | Standard Fab, gratis | Da valutare |
| 2 | **Basic VFX Pack (Free)** — 15+ effetti d'azione | https://www.fab.com/listings/75698e52-edfc-4f76-a86c-b4f26fcf5a29 | Standard Fab, gratis | Impatti, scintille |
| 2 | **Free Niagara Pack** (estratto di pacchetti a pagamento, uso libero) | https://www.fab.com/listings/cc942f1c-1766-446a-bee2-3baabf95a71e | Standard Fab, gratis | Da valutare |
| — | Già in libreria: Free Flame VFX, Perfect Fire VFX, Free Torch Fire, Free Magma Material | — | — | — |

Sangue: nessun pacchetto Niagara di sangue gratuito trovato (i buoni sono a pagamento, es. "NIAGARA: Blood VFX Pack"). Si può fare in casa con le texture di Kenney/OpenGameArt CC0.

---

## 6. Animazioni

| Pri | Asset | Link | Licenza | Note |
|---|---|---|---|---|
| — | **Game Animation Sample** (Epic, 500+ animazioni, Motion Matching) | già in libreria | Epic, solo UE | Locomozione di base del giocatore e dei PNG |
| 1 | **Paragon: Kwang** (spadaccino: modello, animazioni con spada a due mani, skin, FX, Animation Blueprint) e gli altri eroi Paragon da mischia: **Greystone** (cavaliere, spadone), **Terra** (spada e scudo), **Countess**, **Serath**, **Aurora** | https://www.fab.com/listings/f4c67e92-b976-4b5b-ab9f-4c25b010f6f3 · altri: https://www.fab.com/search?q=Paragon | Epic, solo UE; vietato il marchio PARAGON | Le migliori animazioni di combattimento gratuite (attacchi, schivate, reazioni, morti); retarget su Manny |
| 1 | **Mixamo** (Adobe): centinaia di animazioni (spada, magia, sedersi, lavorare, bere, parlare, morire) | https://www.mixamo.com | Gratis, royalty-free anche per giochi commerciali; vietato ridistribuire i file grezzi; serve un **account Adobe gratuito** (lo crea Brendon) | Retarget con IK Retargeter; senza root motion di default ("In Place") |
| 2 | **MoCap Online Free Animation Pack** — 20 clip: idle, camminate varie, conversazione, paura, morte, accovacciato | https://www.fab.com/listings/64c53af0-dcb7-4483-9d65-5cbc84bd9a93 | Standard Fab, gratis permanente | PNG del borgo; retarget per Manny incluso |
| 2 | **FREE Sword + Animation** (Klippies) | https://www.fab.com/listings/32408edf-a782-41e8-8002-208ba200347d | Standard Fab, gratis | Piccolo, da provare |
| 3 | "MC Village Life Animation Pack" (310+ animazioni medievali: sedersi, parlare, lavorare) | https://www.fab.com/listings/409592b5-f8f8-4be0-b921-e6e9f3cc63dd | a pagamento (l'autore regala spesso animazioni) | Tenere d'occhio per offerte |

---

## 7. Personaggi e mostri

| Pri | Asset | Link | Licenza | Note |
|---|---|---|---|---|
| 1 | **Infinity Blade: Adversaries** (mostri, golem, cavalieri corrotti) e **Infinity Blade: Warriors** (armature, eroi) + **Infinity Blade: Weapons** (centinaia di armi) | https://www.fab.com/search?q=Infinity%20Blade | Epic, solo UE | Stile dark fantasy, LOD inclusi, leggerissimi: padroni e catalogo armi |
| 1 | **Paragon**: Greystone, Kwang, Terra, Sevarog (padrone), Grux, Khaimera, Rampage (bestie), Narbash | https://www.fab.com/search?q=Paragon | Epic, solo UE | Corpi AAA già rigged e animati; texture 4K da ridurre a 2K |
| 2 | **MetaHuman** (Epic) per i PNG di Soglia | https://www.unrealengine.com/metahuman | Gratis per progetti UE | Iperrealistici; sulla 1660 Ti usare LOD 3-5 e pochi alla volta |
| 3 | Quaternius (CC0): già usati come mostri provvisori | https://quaternius.com | CC0 | **Stile low poly**: non combacia con l'iperrealismo, solo segnaposto |
| 3 | Sketchfab CC0 — **Wirtualne Muzea Małopolski** (scansioni CC0 di armature, sculture, oggetti medievali) | https://sketchfab.com/WirtualneMuzeaMalopolski · info: https://cgpress.org/archives/virtual-museums-of-malopolska-makes-1000-model-public-domain.html | CC0 (alcuni CC-BY) | Armature e reliquie vere per la Gilda e il tempio; mesh pesanti: ridurre in Blender |
| 3 | Sketchfab, ricerca con filtro licenza CC0 / CC-BY: "medieval", "armor", "tombstone" | https://sketchfab.com/search?features=downloadable&licenses=7c23a1ba438d4306920229c12afcb5f9&q=medieval&type=models | CC0 | Esempio: *Early medieval tombstone Niederdollendorf* (verificare licenza) https://sketchfab.com/3d-models/early-medieval-tombstone-niederdollendorf-82af8f4e7b994b768ada5792b0349bad |

Mancato: *Armored Stone Golem – Dark Fantasy Boss* era gratis solo fino al 3 nov 2026 (se non è stato preso, ora è a pagamento).

---

## 8. Interfaccia e icone

| Pri | Asset | Link | Licenza | Note |
|---|---|---|---|---|
| 1 | **game-icons.net** — oltre 4.000 icone fantasy (armi, pozioni, gemme, elementi, abilità) in SVG | https://game-icons.net | CC-BY 3.0 (citare gli autori) | Risolve subito le "sigle" nella bottega di Maud; colorabili e ombreggiabili in Blender/Python |
| 2 | Kenney UI (cornici, barre, pulsanti) | https://kenney.nl/assets?q=ui | CC0 | Stile pulito: solo come base da invecchiare |

---

## 9. Suoni

| Pri | Asset | Link | Licenza | Note |
|---|---|---|---|---|
| 1 | **Sonniss GDC Game Audio Bundle** (anni 2015-2026, decine di GB; 2026: 347 file, 7,5 GB WAV) | https://sonniss.com/gameaudiogdc | Royalty-free, uso commerciale senza citazione; vietato addestrare IA | Ambienti, folle, armi, magia, mostri: la miglior scorta gratuita |
| 1 | **Free Realistic Sword Sound Effects Pack** (Modern Monkey Studios): 30 suoni (fendenti, sguainare, affilare, sibili) | https://www.fab.com/listings/041c5773-f40e-4ae6-bb8b-8a3f36b20c27 | gratis, uso commerciale, non rivendibile da solo | Combattimento |
| 2 | **Freesound** con filtro **CC0**: cercare "medieval market", "tavern ambience", "church bell", "crowd murmur", "cave drip", "fire crackle", "wind chasm", "chains" | https://freesound.org/search/?f=license:%22Creative+Commons+0%22 | CC0 (evitare CC-BY-NC) | Ambienti per le sei piazze e per i biomi |
| 2 | Kenney audio: *RPG Audio*, *Impact Sounds*, *Interface Sounds* | https://kenney.nl/assets/category:Audio | CC0 | Passi, monete, porte, menu |
| 2 | Infinity Blade / Paragon: suoni inclusi nei pacchetti (armi, mostri, voci di sforzo) | (pacchetti sopra) | Epic, solo UE | — |
| 3 | OpenGameArt — musica e suoni (filtrare CC0) | https://opengameart.org/art-search-advanced?field_art_type_tid%5B%5D=13&field_art_licenses_tid%5B%5D=4 | misto: solo CC0/CC-BY | Qualità variabile |

---

## 10. Top 20 da prendere, in ordine

1. **Megascans "Medieval Village"** — moduli muro/timpano/tetto (Medieval Modular Wall, Medieval Gable e serie) → case di Soglia.
2. **Superfici Megascans del borgo**: acciottolato, coppi, intonaco, *Old Damaged Wood*, *Mossy Stone Wall* (2K).
3. **Megascans "Medieval Banquet"** → locanda, castello, Velluto.
4. **Serie Megascans "Historic Medieval Church Ruin"** → tempio, cimitero, Cripte del Sale.
5. **Serie Megascans "Historic Medieval Farm"** → carri, casse, abbeveratoi, campagna.
6. **Paragon: Kwang + Greystone + Terra** → animazioni di spada e scudo.
7. **Infinity Blade: Adversaries + Warriors + Weapons** → mostri, padroni, armi.
8. **game-icons.net** → icone del negozio e dell'inventario.
9. **Megascans vulcanici** (*Volcanic Ground*, *Icelandic Lava Rock/Rocks/Outcrop*) → Caldera Bianca.
10. **Megascans ossa** (*Animal Bones Set 02*, *Skull*) → Cripte.
11. **Megascans rocce muschiose e formazioni** (*Mossy Rocks*, *Mossy Rock Cliff*, *Icelandic Mossy Rock Formation*) → orlo della Gola e pareti.
12. **Sonniss GDC Bundle 2026** → ambienti e combattimento.
13. **Free Realistic Sword Sound Effects Pack**.
14. **Mixamo** (account Adobe di Brendon) → sedersi, lavorare, magia, PNG.
15. **Poly Haven mobili e luci** (tavoli, sedie, `Shelf_01`, `Lantern_01`, `Chandelier_01`, barili).
16. **[18] Free Spells Niagara** + **Infinity Blade: Effects** → incantesimi degli 8 elementi.
17. **MoCap Online Free Animation Pack** → PNG del borgo.
18. **Megascans *Fallen Tree* / *Tree Debris* + *Ash*** → Bosco Rovesciato e Cenere.
19. **Freesound CC0** → ambienti delle piazze e dei biomi.
20. **ElderBoom Hollow** (12 GB) → edifici e piante di scorta, quando il disco e la RAM lo permettono.

Da NON prendere ora per la 1660 Ti: Megaplants (solo Nanite), scene con Nanite Displacement, texture 8K.
