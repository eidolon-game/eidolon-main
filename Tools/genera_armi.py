# -*- coding: utf-8 -*-
"""
genera_armi.py - CATALOGO DELLE ARMI di La Gola (dati, niente codice del gioco).

Regole di Brendon (Docs/DECISIONI_DUNGEON_E_ARMI.md, Eredita/richieste_per_claude_code.md punti 12-13):
  - 15 categorie x 8 elementi; per ognuna 10 armi di partenza (le "linee").
  - Albero che alterna 2 diramazioni e 1 evoluzione: 10 -> 20 -> 20 -> 40 -> 40 -> 80 ...
    Con --livelli 4: 90 forme per categoria/elemento = 10.800 forme (+ 1.080 della linea 0).  Con --livelli 5: 130 = 15.600.
  - Ogni forma esiste BENEDETTA (Sacro) e MALEDETTA (Vuoto): x2.
  - Senza Sacro o Vuoto un'arma non evolve: ogni ramo chiede una soglia di Sacro (benedetta) o Vuoto (maledetta).
  - Diramazioni: ramo A "piu' danno", ramo B "altro" (velocita', vampirismo, ammazza-categoria, magia, difesa...).
  - Gli scudi evolvono come le armi (blocco "scudi", a parte dalle 10.800).
  - 1 arma base per categoria (statistiche piu' basse del gioco, non vendibile), con 8 rami di evoluzione
    (uno per elemento, verso la LINEA 0 di quell'elemento: la linea dell'arma base, che ne tiene il nome): l'elemento portato avanti con le gemme decide il ramo.
  - Profilo elementale (8 nov pomeriggio): in ogni arma domina l'elemento della linea; ~meta' delle armi ha 1 elemento,
    ~un terzo 2, il resto 3-4 con la forza divisa. La somma dei punti elementali e' la stessa a parita' di livello/potenza.
    Le soglie dei rami chiedono gli elementi del profilo del figlio (in proporzione) + Sacro/Vuoto della natura.
  - Sacro maledetta = "reliquia maledetta", Vuoto benedetta = "reliquia benedetta" (campo 'etichetta').

Deterministico: stesso seed + stessi parametri = stesso file, byte per byte.

Uso (Python di Unreal, su D:):
  "D:\\Epic Games\\UE_5.8\\Engine\\Binaries\\ThirdParty\\Python3\\Win64\\python.exe" -I D:\\LaGola\\Tools\\genera_armi.py
      [--livelli 4] [--seed 20261108] [--senza-scudi] [--campione 200]
      [--albero SPA FU 1 B]   -> stampa in markdown l'albero di una linea (codice categoria, elemento, linea, natura B/M)
"""
import argparse
import csv
import io
import json
import math
import os
import random
import sys
import zlib

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
OUT_DIR = os.path.join(RADICE, "Content_Raw", "Dati")
SEED_DEFAULT = 20261108

# ----------------------------------------------------------------------------- elementi e famiglie
ELEMENTI = ["Fuoco", "Gelo", "Tuono", "Vento", "Sacro", "Vuoto", "Acqua", "Erba"]   # ordine di EGolaElem
EL_COD = ["FU", "GE", "TU", "VE", "SA", "VU", "AC", "ER"]
SA, VU = 4, 5
FAMIGLIE = ["Bestia", "NonMorto", "Spirito", "Demone", "Drago", "Errante"]          # ordine di EGolaFam / Anti[6]
BERSAGLI_NUOVI = ["Padrone", "Scheletro"]                                            # Anti[6], Anti[7] da aggiungere
# famiglia che ogni elemento colpisce meglio (da BersaglioFamiglia): piccolo "anti" innato
EL_FAM = {0: "Bestia", 1: "Drago", 2: "Spirito", 3: "Spirito", 4: "NonMorto", 5: "Errante", 6: "Demone", 7: "NonMorto"}

# ----------------------------------------------------------------------------- categorie (ordine di EGolaArmaTipo)
# att/res/mag = moltiplicatori sulla curva; vel = velocita' di base (0..99); el = moltiplicatore elementale
CATEGORIE = [
    dict(tipo="Spada", cod="SPA", nome="spada", mani=1, scudo=True, magia=True, att=1.00, res=1.00, vel=50, mag=0.60, el=1.00, whp=40, portata=1.0,
         nota="Equilibrata. Con lo scudo o con la magia nell'altra mano."),
    dict(tipo="Spadone", cod="SPD", nome="spadone", mani=2, scudo=False, magia=False, att=1.45, res=1.25, vel=28, mag=0.30, el=1.00, whp=60, portata=1.5,
         nota="Due mani: molti piu' danni e portata, ma scoperto e lento."),
    dict(tipo="Ascia", cod="ASC", nome="ascia", mani=2, scudo=False, magia=False, att=1.40, res=1.05, vel=34, mag=0.30, el=0.95, whp=50, portata=1.3,
         nota="Due mani: colpi pesanti, sanguinamento facile."),
    dict(tipo="Mazza", cod="MAZ", nome="mazza", mani=1, scudo=True, magia=True, att=1.05, res=1.35, vel=32, mag=0.45, el=0.90, whp=55, portata=1.0,
         nota="Una mano: fa barcollare, spezza le ossa (non morti e scheletri)."),
    dict(tipo="Lancia", cod="LAN", nome="lancia", mani=2, scudo=False, magia=False, att=1.20, res=0.95, vel=45, mag=0.40, el=1.00, whp=45, portata=1.8,
         nota="Due mani: la portata piu' lunga del corpo a corpo."),
    dict(tipo="Pugnali", cod="PUG", nome="pugnali", mani=1, scudo=False, magia=True, att=0.70, res=0.70, vel=72, mag=0.50, el=1.00, whp=30, portata=0.6,
         nota="Rapidissimi, critici e furti; l'altra mano resta libera per la magia."),
    dict(tipo="Arco", cod="ARC", nome="arco", mani=2, scudo=False, magia=False, att=1.00, res=0.80, vel=52, mag=0.50, el=1.05, whp=38, portata=25.0,
         nota="Niente parry: in cambio +15% rotolate (schivata) e +10% corsa. Frecce limitate; faretra magica infinita solo dall'albero delle abilita'."),
    dict(tipo="Balestra", cod="BAL", nome="balestra", mani=2, scudo=False, magia=False, att=1.30, res=1.10, vel=26, mag=0.35, el=1.00, whp=50, portata=30.0,
         nota="Lenta da ricaricare, colpo pesante. Dardi limitati; faretra magica dall'albero delle abilita'."),
    dict(tipo="Bastone", cod="BAS", nome="bastone", mani=2, scudo=False, magia=False, att=0.55, res=0.90, vel=42, mag=1.60, el=1.35, whp=38, portata=1.4,
         nota="Due mani ma e' esso stesso la magia: la statistica Magia conta piu' dell'Attacco."),
    dict(tipo="Pistola", cod="PIS", nome="pistola", mani=1, scudo=False, magia=True, att=0.95, res=0.80, vel=60, mag=0.80, el=1.00, whp=40, portata=20.0,
         nota="Pistola magica a pietra (fonte fissa). 6 colpi. Proiettili limitati; infiniti solo con le rune di mana dell'albero delle abilita'. Mano libera: magia."),
    dict(tipo="PistolaPesante", cod="PPE", nome="pistola pesante", mani=2, scudo=False, magia=False, att=1.65, res=1.10, vel=20, mag=0.50, el=1.05, whp=55, portata=15.0,
         nota="Due mani, 2 colpi e ricarica lunga: il colpo singolo piu' forte del gioco."),
    dict(tipo="DoppiePistole", cod="DPI", nome="doppie pistole", mani=2, scudo=False, magia=False, att=0.80, res=0.70, vel=78, mag=0.60, el=0.95, whp=36, portata=18.0,
         nota="Una per mano, 12 colpi: lo stile piu' veloce del gioco."),
    dict(tipo="LamaLunga", cod="LAL", nome="lama lunga", mani=1, scudo=True, magia=True, att=1.12, res=0.95, vel=44, mag=0.70, el=1.00, whp=45, portata=1.3,
         nota="Piu' lunga di una spada, a una mano."),
    dict(tipo="SpadaCorta", cod="SPC", nome="spada corta", mani=1, scudo=True, magia=True, att=0.80, res=1.05, vel=66, mag=0.60, el=1.00, whp=36, portata=0.8,
         nota="Corta e veloce: con lo scudo e' la difesa delle guardie."),
    dict(tipo="DoppieLame", cod="DLA", nome="doppie lame", mani=2, scudo=False, magia=False, att=0.88, res=0.75, vel=74, mag=0.50, el=1.00, whp=36, portata=0.9,
         nota="Una lama per mano: colpi rapidi, niente scudo."),
]
SCUDO = dict(tipo="Scudo", cod="SCU", nome="scudo", mani=1, scudo=False, magia=False, att=0.35, res=1.90, vel=30, mag=0.40, el=0.80, whp=70, portata=0.8,
             nota="Evolve come le armi. Piu' forte dello scudo magico a parita' di investimento (regola di Brendon).")

# Teste del nome: una per livello (L1..L6), disgiunte tra categorie. (parola, genere, numero)
TESTE = {
    "SPA": [("Spada", "f", "s"), ("Brando", "m", "s"), ("Ferro", "m", "s"), ("Gladio", "m", "s"), ("Acciaro", "m", "s"), ("Fiamberga", "f", "s")],
    "SPD": [("Spadone", "m", "s"), ("Montante", "m", "s"), ("Falcione", "m", "s"), ("Spaccaossa", "m", "s"), ("Colosso", "m", "s"), ("Titano", "m", "s")],
    "ASC": [("Ascia", "f", "s"), ("Accetta", "f", "s"), ("Scure", "f", "s"), ("Bipenne", "f", "s"), ("Mannaia", "f", "s"), ("Bardica", "f", "s")],
    "MAZ": [("Mazza", "f", "s"), ("Clava", "f", "s"), ("Martello", "m", "s"), ("Maglio", "m", "s"), ("Flagello", "m", "s"), ("Mazzafrusto", "m", "s")],
    "LAN": [("Lancia", "f", "s"), ("Picca", "f", "s"), ("Asta", "f", "s"), ("Partigiana", "f", "s"), ("Alabarda", "f", "s"), ("Tridente", "m", "s")],
    "PUG": [("Pugnali", "m", "p"), ("Coltelli", "m", "p"), ("Stiletti", "m", "p"), ("Misericordie", "f", "p"), ("Pungiglioni", "m", "p"), ("Unghie", "f", "p")],
    "ARC": [("Arco", "m", "s"), ("Corno", "m", "s"), ("Falco", "m", "s"), ("Arpa", "f", "s"), ("Ala", "f", "s"), ("Volo", "m", "s")],
    "BAL": [("Balestra", "f", "s"), ("Arbalesta", "f", "s"), ("Balestrone", "m", "s"), ("Scorpione", "m", "s"), ("Martinetto", "m", "s"), ("Tormento", "m", "s")],
    "BAS": [("Bastone", "m", "s"), ("Bordone", "m", "s"), ("Verga", "f", "s"), ("Ferula", "f", "s"), ("Pastorale", "m", "s"), ("Scettro", "m", "s")],
    "PIS": [("Pistola", "f", "s"), ("Terzetta", "f", "s"), ("Rivoltella", "f", "s"), ("Canna", "f", "s"), ("Sputafuoco", "m", "s"), ("Vipera", "f", "s")],
    "PPE": [("Archibugio", "m", "s"), ("Trombone", "m", "s"), ("Spingarda", "f", "s"), ("Colubrina", "f", "s"), ("Bombarda", "f", "s"), ("Petriera", "f", "s")],
    "DPI": [("Gemelle", "f", "p"), ("Sorelle", "f", "p"), ("Comari", "f", "p"), ("Gazze", "f", "p"), ("Furie", "f", "p"), ("Arpie", "f", "p")],
    "LAL": [("Spadalunga", "f", "s"), ("Stocco", "m", "s"), ("Striscia", "f", "s"), ("Spina", "f", "s"), ("Fuso", "m", "s"), ("Ago", "m", "s")],
    "SPC": [("Daga", "f", "s"), ("Storta", "f", "s"), ("Squarcina", "f", "s"), ("Cinquedea", "f", "s"), ("Coltellaccio", "m", "s"), ("Spadino", "m", "s")],
    "DLA": [("Lame", "f", "p"), ("Zanne", "f", "p"), ("Falci", "f", "p"), ("Mezzelune", "f", "p"), ("Forbici", "f", "p"), ("Ali", "f", "p")],
    "SCU": [("Scudo", "m", "s"), ("Brocchiero", "m", "s"), ("Rotella", "f", "s"), ("Targa", "f", "s"), ("Pavese", "m", "s"), ("Egida", "f", "s")],
}
ROMANI = ["", "", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

# Cuore del nome: 10 per elemento (una per linea). (parola, genere)
CUORI = [
    [("Brace", "f"), ("Rogo", "m"), ("Vampa", "f"), ("Pira", "f"), ("Fornace", "f"), ("Tizzone", "m"), ("Falò", "m"), ("Forgia", "f"), ("Incendio", "m"), ("Lava", "f")],
    [("Brina", "f"), ("Gelo", "m"), ("Ghiaccio", "m"), ("Inverno", "m"), ("Tormenta", "f"), ("Valanga", "f"), ("Galaverna", "f"), ("Neve", "f"), ("Ghiacciaio", "m"), ("Stalattite", "f")],
    [("Tuono", "m"), ("Fulmine", "m"), ("Saetta", "f"), ("Lampo", "m"), ("Temporale", "m"), ("Folgore", "f"), ("Nembo", "m"), ("Tempesta", "f"), ("Scintilla", "f"), ("Rombo", "m")],
    [("Vento", "m"), ("Bora", "f"), ("Scirocco", "m"), ("Libeccio", "m"), ("Raffica", "f"), ("Turbine", "m"), ("Tramontana", "f"), ("Maestrale", "m"), ("Soffio", "m"), ("Uragano", "m")],
    [("Campana", "f"), ("Cero", "m"), ("Altare", "m"), ("Reliquia", "f"), ("Salmo", "m"), ("Aureola", "f"), ("Vigilia", "f"), ("Incenso", "m"), ("Martire", "m"), ("Vespro", "m")],
    [("Abisso", "m"), ("Baratro", "m"), ("Eclissi", "f"), ("Silenzio", "m"), ("Oblio", "m"), ("Tenebra", "f"), ("Voragine", "f"), ("Nulla", "m"), ("Ombra", "f"), ("Lutto", "m")],
    [("Marea", "f"), ("Gorgo", "m"), ("Fonte", "f"), ("Pioggia", "f"), ("Palude", "f"), ("Annegato", "m"), ("Risacca", "f"), ("Torrente", "m"), ("Diluvio", "m"), ("Naufragio", "m")],
    [("Rovo", "m"), ("Radice", "f"), ("Edera", "f"), ("Muschio", "m"), ("Linfa", "f"), ("Quercia", "f"), ("Cardo", "m"), ("Ortica", "f"), ("Mandragora", "f"), ("Felce", "f")],
]
# Una riga di leggenda per ogni cuore ("l'arma" e' sempre il soggetto: va bene per tutte le categorie)
LEGGENDE = [
    ["Resta calda anche nell'acqua.", "Fatta col legno dei roghi di Soglia.", "Si accende da sola quando sente paura.", "Sa di resina e di ultimi saluti.",
     "Temprata nella fornace che non si spegne da cent'anni.", "Lascia segni neri su tutto quello che tocca.", "I Discensori se la passavano attorno al fuoco, prima di scendere.",
     "Il fabbro che l'ha battuta non ha piu' le mani.", "Un quartiere brucio' perche' qualcuno la lascio' accesa.", "Viene dal fondo, dove la roccia scorre."],
    ["Al mattino e' coperta di brina, anche d'estate.", "Chi la impugna a lungo smette di sentire le dita.", "Non si scioglie: ricorda l'inverno in cui e' nata.",
     "Trovata nella mano di un esploratore congelato.", "Fischia come il vento sulle creste.", "Pesa come la neve che seppelli' un villaggio intero.",
     "Coperta di aghi di ghiaccio sottili come capelli.", "Non lascia sangue sulla neve: lo gela prima.", "Scavata nel ghiacciaio che scende nella Gola.",
     "Staccata dal soffitto delle grotte piu' fredde."],
    ["Rimbomba a ogni colpo, come un temporale lontano.", "Fatta col ferro di un campanile colpito dal fulmine.", "Fa rizzare i capelli a chi le sta vicino.",
     "Per un istante, a ogni colpo, si vede tutto.", "Prima dei temporali vibra da sola.", "Sa di aria bruciata.", "Le nuvole basse la seguono.",
     "Forgiata durante la tempesta dei Sette Giorni.", "Scintille azzurre le corrono addosso.", "Il rombo arriva dopo il colpo, mai prima."],
    ["Leggera come se non ci fosse.", "Taglia come la bora d'inverno.", "Porta un caldo umido che stanca.", "Sa di sale e di naufragi.",
     "Colpisce a ondate, senza preavviso.", "Gira nella mano come un mulinello.", "Fredda e asciutta, non perdona.", "Spazza via la polvere e chi la solleva.",
     "Un sussurro, poi il colpo.", "Nessuno l'ha mai tenuta ferma a lungo."],
    ["Suona una volta sola per ogni anima che libera.", "Una goccia di cera non si scioglie mai sull'impugnatura.", "Staccata da un altare della Fiamma Vigile.",
     "Dentro c'e' un osso di santo.", "Incisa con un salmo che nessuno sa piu' leggere.", "Un cerchio di luce le gira attorno, al buio.",
     "Vegliata per una notte intera dai chierici.", "Profuma d'incenso anche nel sangue.", "Apparteneva a una martire della Fiamma.", "Al tramonto diventa rossa."],
    ["Guardarla troppo a lungo da' le vertigini.", "Raccolta sull'orlo della Gola, dove finisce la luce.", "Getta ombra anche al buio.",
     "Non fa rumore, neanche quando colpisce.", "Chi la usa dimentica i nomi dei morti.", "La luce delle torce si piega attorno a lei.",
     "Sembra piu' pesante verso il basso.", "A volte la mano la cerca e non la trova.", "La sua ombra si muove in ritardo.", "Avvolta in un nastro nero che non si toglie."],
    ["Si fa piu' pesante quando sale la marea.", "Gocciola sempre, anche all'asciutto.", "Lavata nella fonte del Borgo Basso.", "Dove passa comincia a piovere.",
     "Puzza di fango e di cose annegate.", "Tirata su dal Lago degli Annegati, con la mano che la stringeva.", "Torna sempre indietro, come l'onda.",
     "Scorre nella mano, difficile da fermare.", "Racconta di un diluvio che nessuno ricorda.", "Viene da una nave che non ha mai visto il mare."],
    ["Le spine le ricrescono ogni notte.", "Le radici le avvolgono l'impugnatura.", "L'edera la stringe come un abbraccio.", "Morbida di muschio, dura sotto.",
     "Trasuda una linfa amara.", "Ricavata da una quercia che parlava.", "Punge chi la impugna male.", "Brucia la pelle a chi la tocca.",
     "Urla piano quando la sfoderi.", "Dove la pianti in terra cresce la felce."],
]
LEGGENDE_SCUDO = ["Annerito dal fuoco, ma intero.", "La brina non se ne va mai dal bordo.", "I fulmini lo cercano e ci muoiono sopra.", "Il vento ci si spezza contro.",
                  "Porta il segno della Fiamma Vigile.", "Chi ci si ripara sente un freddo che non e' freddo.", "Gocciola sempre, anche all'asciutto.", "Ci crescono sopra muschio e spine."]

# Aggettivi di natura per il cuore (maschile singolare; si accordano)
NAT_B = ["Votivo", "Santo", "Pio", "Benedetto", "Lucente", "Consacrato", "Puro", "Vigile", "Pietoso", "Mondo"]
NAT_M = ["Empio", "Nero", "Marcio", "Maledetto", "Rinnegato", "Profanato", "Torvo", "Infame", "Dannato", "Sordo"]
NAT_B_VUOTO = ["Redento", "Placato", "Sigillato", "Perdonato", "Assolto", "Vegliato", "Consolato", "Quieto", "Riscattato", "Benedetto"]   # Vuoto benedetto
NAT_M_SACRO = ["Profanato", "Rinnegato", "Spergiuro", "Sconsacrato", "Tradito", "Infranto", "Corrotto", "Spento", "Caduto", "Maledetto"]  # Sacro maledetto
NAT_LINEE_B = ["Benedetta dal prete di Soglia.", "Porta il segno della Fiamma Vigile.", "Calda come una candela accesa.", "Al suo passaggio i cani smettono di abbaiare."]
NAT_LINEE_M = ["Il pentacolo l'ha inghiottita e risputata nera.", "Di notte sussurra.", "Pesa di piu' quando hai paura.", "Sull'impugnatura c'e' l'impronta di una mano piccola."]
# Reliquie: arma Sacra maledetta ("reliquia maledetta") e arma del Vuoto benedetta ("reliquia benedetta")
NAT_LINEE_RELIQUIA_M = ["Reliquia maledetta: il santo che c'era dentro ora prega al contrario.", "Reliquia maledetta: la sua luce si e' fatta nera, ma brucia ancora i morti.",
                        "Reliquia maledetta: profanata sul pentacolo, ricorda ancora le preghiere."]
NAT_LINEE_RELIQUIA_B = ["Reliquia benedetta: il buio che porta dentro ha smesso di avere fame.", "Reliquia benedetta: il prete l'ha vegliata tre notti, e l'abisso si e' quietato.",
                        "Reliquia benedetta: il Vuoto c'e' ancora, ma obbedisce."]

def accorda(agg, g, n="s"):
    """Accorda un aggettivo dato al maschile singolare."""
    if agg.endswith("io") and agg != "Pio":   # Marcio -> Marcia, Marci, Marce ; Sanguinario -> Sanguinaria, Sanguinari, Sanguinarie
        fp = agg[:-2] + "e" if (agg.endswith("cio") or agg.endswith("gio")) else agg[:-1] + "e"
        return {("m", "s"): agg, ("f", "s"): agg[:-1] + "a", ("m", "p"): agg[:-1], ("f", "p"): fp}[(g, n)]
    if agg.endswith("o"):
        rad = agg[:-1]
        if agg.endswith("go") or agg.endswith("co"):
            return {("m", "s"): agg, ("f", "s"): rad + "a", ("m", "p"): rad + "hi", ("f", "p"): rad + "he"}[(g, n)]
        return {("m", "s"): agg, ("f", "s"): rad + "a", ("m", "p"): rad + "i", ("f", "p"): rad + "e"}[(g, n)]
    if agg.endswith("tore"):
        rad = agg[:-4]
        return {("m", "s"): agg, ("f", "s"): rad + "trice", ("m", "p"): rad + "tori", ("f", "p"): rad + "trici"}[(g, n)]
    if agg.endswith("ista") or agg.endswith("ida"):
        rad = agg[:-1]
        return {("m", "s"): agg, ("f", "s"): agg, ("m", "p"): rad + "i", ("f", "p"): rad + "e"}[(g, n)]
    if agg.endswith("e"):
        return agg if n == "s" else agg[:-1] + "i"
    return agg   # invariabile (Ammazzadraghi, Scacciaspiriti)

VOCALI = "AEIOUÀÈÉÌÒÙaeiou"
def prep_di(parola, g, n="s"):
    p0 = parola[0]
    if n == "p":
        if g == "f": return "delle " + parola
        return ("degli " if (p0 in VOCALI or parola[:2].lower() in ("sc", "sp", "st", "gn", "ps", "z")) else "dei ") + parola
    if p0 in VOCALI: return "dell'" + parola
    if g == "m" and (parola[0].lower() == "z" or parola[:2].lower() in ("sc", "sp", "st", "sb", "sf", "sl", "sm", "sn", "sq", "sv", "gn", "ps")):
        return "dello " + parola
    return ("del " if g == "m" else "della ") + parola

def articolo(parola, g, n="s"):
    return prep_di(parola, g, n).replace("dell'", "l'").replace("dello ", "lo ").replace("della ", "la ").replace("del ", "il ").replace("delle ", "le ").replace("degli ", "gli ").replace("dei ", "i ")

# ----------------------------------------------------------------------------- archetipi dei rami
# gruppo "danno" = ramo A (piu' danno), "altro" = ramo B (velocita', effetti, ammazza-categoria, vampirismo...)
# mod: moltiplicatori sulle statistiche; req: statistica su cui pesa la soglia del ramo
ARCHETIPI = {
    # --- danno
    "furia":      dict(agg="Affamato",  gruppo="danno", mod=dict(att=1.22, vel=0.92), req="att", nomi=["Fame", "Furia", "Massacro"], gola="",
                       desc="Ha fame, e non di pane."),
    "crudele":    dict(agg="Crudele",   gruppo="danno", mod=dict(att=1.08, vel=1.04), req="att+vel", nomi=["Occhio Crudele", "Punto Debole", "Colpo di Grazia"], gola="Critico",
                       desc="Cerca il punto debole da sola."),
    "tremendo":   dict(agg="Tremendo",  gruppo="danno", mod=dict(att=1.15, res=1.05, vel=0.90), req="att+res", nomi=["Colpo Pesante", "Frana", "Terremoto"], gola="",
                       desc="Chi la prende in pieno non si rialza in fretta."),
    "lacerante":  dict(agg="Lacerante", gruppo="danno", mod=dict(att=1.10), req="att", nomi=["Ferita Aperta", "Emorragia", "Mille Tagli"], gola="",
                       desc="Le ferite che apre non si chiudono."),
    "elem":       dict(agg=None,        gruppo="danno", mod=dict(att=1.05, el=1.35), req="el", nomi=["Cuore di {e}", "Anima di {e}", "Signore di {e}"], gola="",
                       desc="Il suo elemento e' piu' forte che in qualunque altra."),
    # --- altro
    "lesto":      dict(agg="Lesto",     gruppo="altro", mod=dict(att=0.96, vel=1.22), req="vel", nomi=["Mano Lesta", "Lampo", "Attimo"], gola="",
                       desc="Colpisce prima che tu l'abbia deciso."),
    "vita":       dict(agg="Sanguinario", gruppo="altro", mod=dict(att=1.02), req="nat", nomi=["Sorso", "Sete di Sangue", "Banchetto"], gola="AssorbiVita",
                       desc="Beve dal taglio e ti restituisce un sorso."),
    "mana":       dict(agg="Avido",     gruppo="altro", mod=dict(mag=1.15), req="mag", nomi=["Bevimagia", "Sete Arcana", "Divoramagia"], gola="AssorbiMagia",
                       desc="Succhia la magia come midollo."),
    "vigore":     dict(agg="Instancabile", gruppo="altro", mod=dict(res=1.08), req="res", nomi=["Fiato Rubato", "Secondo Respiro", "Vigore Altrui"], gola="",
                       desc="Ti ridà il fiato che toglie agli altri."),
    "c_bestie":   dict(agg="Cacciatore", gruppo="altro", mod={}, req="anti", bers="Bestia", nomi=["Caccia", "Battuta", "Sterminio"], gola="",
                       desc="Le bestie la fiutano e scappano."),
    "c_nonmorti": dict(agg="Seppellitore", gruppo="altro", mod={}, req="anti", bers="NonMorto", nomi=["Requie", "Sepoltura", "Ultimo Rito"], gola="",
                       desc="I morti la sentono arrivare."),
    "c_scheletri": dict(agg="Ossifrago", gruppo="altro", mod={}, req="anti", bers="Scheletro", nomi=["Spezzaossa", "Polvere d'Ossa", "Ossario"], gola="",
                       desc="Fatta per le ossa che camminano."),
    "c_spiriti":  dict(agg="Scacciaspiriti", gruppo="altro", mod={}, req="anti", bers="Spirito", nomi=["Scongiuro", "Esilio", "Congedo"], gola="",
                       desc="Taglia anche quello che non ha corpo."),
    "c_demoni":   dict(agg="Esorcista", gruppo="altro", mod={}, req="anti", bers="Demone", nomi=["Esorcismo", "Bando", "Cacciata"], gola="",
                       desc="I demoni ne pronunciano il nome a bassa voce."),
    "c_draghi":   dict(agg="Ammazzadraghi", gruppo="altro", mod={}, req="anti", bers="Drago", nomi=["Squama Rotta", "Caduta del Drago", "Fine della Stirpe"], gola="",
                       desc="I draghi giovani la temono per istinto."),
    "c_erranti":  dict(agg="Liberatore", gruppo="altro", mod={}, req="anti", bers="Errante", nomi=["Commiato", "Riposo", "Liberazione"], gola="",
                       desc="Riporta giu' chi non riesce a morire."),
    "c_padroni":  dict(agg="Regicida",  gruppo="altro", mod=dict(att=1.03), req="anti", bers="Padrone", nomi=["Sfida", "Regicidio", "Trono Vuoto"], gola="",
                       desc="Fatta per i padroni della Gola, non per i loro servi."),
    "ferreo":     dict(agg="Ferreo",    gruppo="altro", mod=dict(res=1.35, whp=1.30), req="res", nomi=["Tempra", "Spine di Ferro", "Muraglia"], gola="Spine",
                       desc="Non si piega e non si spezza."),
    "arcano":     dict(agg="Arcano",    gruppo="altro", mod=dict(mag=1.35, el=1.10), req="mag", nomi=["Runa", "Sigillo Arcano", "Canto Arcano"], gola="",
                       desc="Le rune si accendono quando la magia e' vicina."),
    "ladro":      dict(agg="Ladro",     gruppo="altro", mod=dict(vel=1.08), req="vel", nomi=["Mano Svelta", "Borseggio", "Rapina"], gola="Furto",
                       desc="Ogni tanto ti mette qualcosa in tasca."),
    "sapiente":   dict(agg="Sapiente",  gruppo="altro", mod=dict(mag=1.10), req="mag", nomi=["Memoria", "Apprendistato", "Maestria"], gola="AbsSu",
                       desc="Impara da ogni nemico che uccide."),
    "velenoso":   dict(agg="Velenoso",  gruppo="altro", mod=dict(att=1.03), req="erba", nomi=["Veleno", "Cicuta", "Morte Lenta"], gola="Veleno",
                       desc="Il taglio e' piccolo. Il resto lo fa il veleno."),
    "tenace":     dict(agg="Tenace",    gruppo="altro", mod=dict(res=1.15, whp=1.15), req="res", nomi=["Tenacia", "Radici Profonde", "Non Ancora"], gola="Rigenerazione",
                       desc="Ti tiene in piedi quando dovresti cadere."),
}
AGG_ELEM = ["Rovente", "Gelido", "Tonante", "Ululante", "Radioso", "Abissale", "Profondo", "Selvaggio"]
# Linea 0 = la linea dell'arma base: l'elemento sta nel nome con AGG_ELEM; il ramo "elemento potenziato" usa questi
AGG_ELEM_FORTE = ["Ardente", "Algido", "Fragoroso", "Sibilante", "Fulgido", "Tenebroso", "Fluente", "Rigoglioso"]
# Nome dell'arma base diviso in testa (con genere e numero) e coda: la linea 0 tiene la coda a tutti i livelli
BASE_NOME = {"SPA": ("Lama", "f", "s", "del Discensore"), "SPD": ("Spadone", "m", "s", "di Cava"), "ASC": ("Accetta", "f", "s", "del Boscaiolo"),
             "MAZ": ("Mazza", "f", "s", "dell'Ossario"), "LAN": ("Lancia", "f", "s", "del Guado"), "PUG": ("Pugnali", "m", "p", "del Vicolo"),
             "ARC": ("Arco", "m", "s", "di Frassino"), "BAL": ("Balestra", "f", "s", "della Vigilanza"), "BAS": ("Bastone", "m", "s", "dell'Erborista"),
             "PIS": ("Pistola", "f", "s", "del Ponte"), "PPE": ("Archibugio", "m", "s", "del Bastione"), "DPI": ("Gemelle", "f", "p", "del Vicolo"),
             "LAL": ("Lama Lunga", "f", "s", "del Pellegrino"), "SPC": ("Spada Corta", "f", "s", "del Guardiano"), "DLA": ("Lame", "f", "p", "Gemelle"),
             "SCU": ("Scudo", "m", "s", "di Tavole")}
LEGGENDE_BASE = ["L'arma con cui hai cominciato: ora, dove la stringi, il ferro e' caldo.", "L'arma con cui hai cominciato: la brina le si posa addosso e non va via.",
                 "L'arma con cui hai cominciato: prima dei temporali ti formicola la mano.", "L'arma con cui hai cominciato: e' diventata leggera come un respiro.",
                 "L'arma con cui hai cominciato: qualcuno ci ha inciso sopra una preghiera.", "L'arma con cui hai cominciato: la sua ombra ora e' un po' piu' lunga.",
                 "L'arma con cui hai cominciato: gocciola, anche quando non piove.", "L'arma con cui hai cominciato: tra le giunture spunta il muschio."]
# Archetipi ammessi per gli scudi (gli altri non hanno senso su uno scudo)
ARCH_SCUDO = {"furia", "tremendo", "lacerante", "elem", "lesto", "vita", "mana", "vigore", "c_bestie", "c_nonmorti", "c_scheletri", "c_spiriti",
              "c_demoni", "c_draghi", "c_erranti", "c_padroni", "ferreo", "sapiente", "tenace"}

# Affinita' (peso x) per categoria ed elemento
AFF_CAT = {
    "SPA": dict(crudele=1.5, furia=1.3, c_padroni=1.3), "SPD": dict(furia=2.0, tremendo=2.0, c_draghi=1.5, ferreo=1.3), "ASC": dict(lacerante=2.5, furia=1.6, c_bestie=1.8, vita=1.4),
    "MAZ": dict(tremendo=2.5, c_scheletri=2.5, c_nonmorti=1.8, ferreo=1.4), "LAN": dict(crudele=1.5, c_draghi=2.0, lesto=1.4, c_bestie=1.4),
    "PUG": dict(lesto=2.0, velenoso=2.5, ladro=2.5, crudele=2.0, lacerante=1.5), "ARC": dict(lesto=2.0, c_bestie=2.0, crudele=1.6, c_spiriti=1.4, velenoso=1.4),
    "BAL": dict(tremendo=1.6, c_padroni=2.0, c_draghi=1.6, crudele=1.5), "BAS": dict(arcano=3.0, mana=2.5, elem=2.0, sapiente=2.0, c_spiriti=1.5),
    "PIS": dict(elem=1.6, crudele=1.6, arcano=1.6, lesto=1.4), "PPE": dict(tremendo=2.5, furia=1.8, c_padroni=2.0, c_draghi=1.5),
    "DPI": dict(lesto=2.5, crudele=1.8, ladro=1.6, vigore=1.3), "LAL": dict(crudele=1.6, elem=1.4, c_demoni=1.4, lesto=1.3),
    "SPC": dict(ferreo=2.0, tenace=1.8, lesto=1.6, ladro=1.3), "DLA": dict(lesto=2.0, lacerante=2.0, vigore=1.6, crudele=1.6),
    "SCU": dict(ferreo=2.5, tenace=2.0, vigore=1.8, tremendo=1.5),
}
AFF_EL = {
    0: dict(elem=1.6, furia=1.4, c_bestie=1.4), 1: dict(elem=1.4, tremendo=1.3, c_draghi=1.6), 2: dict(elem=1.5, crudele=1.3, c_spiriti=1.3),
    3: dict(lesto=1.8, ladro=1.3, c_spiriti=1.5), 4: dict(c_nonmorti=2.5, c_demoni=2.0, c_scheletri=1.8, tenace=1.6, sapiente=1.3, vita=0.3),
    5: dict(vita=2.2, mana=1.8, c_erranti=2.2, lacerante=1.4, ladro=1.2, tenace=0.4), 6: dict(vigore=1.6, mana=1.3, c_demoni=1.6),
    7: dict(velenoso=2.5, tenace=1.6, vita=1.3, c_nonmorti=1.4),
}

# ----------------------------------------------------------------------------- abilita'
# Testi: {p} probabilita' %, {v} valore, {d} durata s, {b} bersaglio, {e} elemento
ABILITA = {
    # innate dell'elemento (tutte le armi)
    "ustione":       dict(testo="{p}% di incendiare: {v} danni di Fuoco al secondo per {d} s"),
    "congelamento":  dict(testo="{p}% di gelare: il nemico rallenta del {v}% per {d} s"),
    "catena":        dict(testo="{p}% che il fulmine salti su altri {v} nemici vicini"),
    "raffica":       dict(testo="{p}% di respingere il nemico di {v} m e sbilanciarlo per {d} s"),
    "purificazione": dict(testo="{p}% di un lampo di luce: {v} danni di Sacro in piu', doppi ai non morti"),
    "disperazione":  dict(testo="{p}% di spezzare il morale: il nemico fa il {v}% di danni in meno per {d} s"),
    "annegamento":   dict(testo="{p}% di inzuppare: il nemico perde {v} di stamina e non para per {d} s"),
    "radici":        dict(testo="{p}% di bloccare il nemico con le radici per {d} s ({v} danni d'Erba al secondo)"),
    # scudi: innata dell'elemento
    "res_elem":      dict(testo="-{v}% danni di {e} subiti; chi colpisce lo scudo prende {p} danni di {e}"),
    # rami
    "furia":         dict(testo="+{v}% danni fisici", scudo="+{v}% danni della carica di scudo"),
    "crudele":       dict(testo="+{v}% probabilita' di critico; i critici fanno x{d}", gola="Critico"),
    "tremendo":      dict(testo="+{v}% barcollamento: i nemici si fermano piu' spesso", scudo="la parata fa barcollare chi colpisce (+{v}%)"),
    "lacerante":     dict(testo="{p}% di far sanguinare: {v} danni al secondo per {d} s", scudo="chi colpisce lo scudo sanguina: {v} al secondo per {d} s"),
    "elem":          dict(testo="+{v}% danni di {e}", scudo="+{v}% resistenza a {e}"),
    "lesto":         dict(testo="+{v}% velocita' d'attacco", scudo="la parata e' pronta il {v}% prima"),
    "vita":          dict(testo="assorbe il {v}% dei danni inflitti come vita", scudo="il {v}% dei danni parati ti torna in vita", gola="AssorbiVita"),
    "mana":          dict(testo="assorbe il {v}% dei danni inflitti come mana", scudo="il {v}% dei danni parati ti torna in mana", gola="AssorbiMagia"),
    "vigore":        dict(testo="assorbe il {v}% dei danni inflitti come vigore (stamina)", scudo="parare costa il {v}% di stamina in meno"),
    "caccia":        dict(testo="+{v}% danni contro {b}", scudo="-{v}% danni subiti da {b}"),
    "ferreo":        dict(testo="si consuma il {v}% piu' piano; chi ti colpisce in mischia prende il {p}% dei danni (spine)", scudo="+{v}% parata; spine {p}%", gola="Spine"),
    "arcano":        dict(testo="+{v}% potenza delle magie (dell'altra mano o del bastone)"),
    "ladro":         dict(testo="{p}% a colpo di rubare monete o un oggetto", gola="Furto"),
    "sapiente":      dict(testo="+{v}% ABS dalle uccisioni", scudo="+{v}% ABS dalle uccisioni", gola="AbsSu"),
    "velenoso":      dict(testo="{p}% di avvelenare: {v} danni al secondo per {d} s", gola="Veleno"),
    "tenace":        dict(testo="rigenera {v} vita ogni 5 s", scudo="rigenera {v} vita ogni 5 s", gola="Rigenerazione"),
    "ultimo":        dict(testo="una volta per piano, un colpo mortale ti lascia a {v} vita", gola="UltimoRespiro"),
    # doti della linea
    "eco":           dict(testo="{p}% che il colpo si ripeta a meta' forza un attimo dopo"),
    "presagio":      dict(testo="+{v}% danni al primo colpo su un nemico che non ti ha visto"),
    "collera":       dict(testo="+{v}% danni quando hai meno di meta' vita"),
    "finitore":      dict(testo="+{v}% danni ai nemici sotto il 30% di vita"),
    "passo":         dict(testo="+{v}% velocita' di corsa con l'arma in mano"),
    "guardia":       dict(testo="-{v}% danni subiti mentre attacchi"),
    "fortuna":       dict(testo="+{v}% bottino dai nemici uccisi"),
    "memoria":       dict(testo="si consuma il {v}% piu' piano (WHP)"),
    "carica":        dict(testo="la barra della mossa speciale si riempie il {v}% piu' in fretta"),
    "sete":          dict(testo="ogni uccisione ti toglie {v} di sete"),
    "fiato":         dict(testo="+{v}% recupero della stamina"),
    "lume":          dict(testo="fa luce attorno a te nel buio (raggio {v} m)"),
    # natura
    "grazia":        dict(testo="(benedetta) ogni uccisione ti cura di {v} vita"),
    "voto":          dict(testo="(benedetta) -{v}% danni di Vuoto subiti; +{v}% danni a chi porta il Vuoto"),
    "fame":          dict(testo="(maledetta) +{v}% danni, ma ogni uccisione fa salire la disperazione di {d}"),
    "patto":         dict(testo="(maledetta) sotto meta' vita +{v}% danni di Vuoto e il {p}% delle uccisioni ti ridà mana"),
}
INNATA = ["ustione", "congelamento", "catena", "raffica", "purificazione", "disperazione", "annegamento", "radici"]
NOMI_INNATA = [
    ["Scintilla", "Scottatura", "Ustione", "Vampata", "Rogo", "Incenerimento"],
    ["Brivido", "Brina", "Morso del Gelo", "Assideramento", "Inverno Eterno", "Cuore di Ghiaccio"],
    ["Scossa", "Saetta", "Catena di Lampi", "Folgore", "Ira del Cielo", "Giudizio del Tuono"],
    ["Spinta", "Folata", "Raffica", "Turbine", "Uragano", "Respiro del Cielo"],
    ["Lume", "Bagliore", "Luce Votiva", "Rivelazione", "Giudizio", "Aurora"],
    ["Sussurro", "Sconforto", "Disperazione", "Abbandono", "Oblio", "Notte Senza Fine"],
    ["Spruzzo", "Onda", "Risacca", "Gorgo", "Mareggiata", "Abisso Marino"],
    ["Spina", "Rovo", "Radici", "Stretta del Bosco", "Foresta Viva", "Abbraccio della Terra"],
]
DOTI = {  # tipo: (nome, base, per_pe, per_liv, cap, campo)
    "eco": ("Eco", 4, 0.06, 2, 25, "p"), "presagio": ("Presagio", 20, 0.4, 8, 120, "v"), "collera": ("Collera", 8, 0.15, 4, 45, "v"),
    "finitore": ("Ultimo Taglio", 10, 0.18, 5, 55, "v"), "passo": ("Passo", 3, 0.05, 2, 15, "v"), "guardia": ("Guardia", 4, 0.08, 3, 25, "v"),
    "fortuna": ("Fortuna", 5, 0.12, 4, 40, "v"), "memoria": ("Memoria", 10, 0.2, 6, 60, "v"), "carica": ("Carica", 8, 0.15, 5, 50, "v"),
    "sete": ("Sete", 2, 0.05, 1, 12, "v"), "fiato": ("Fiato", 5, 0.1, 3, 30, "v"), "lume": ("Lume", 3, 0.03, 1, 8, "v"),
}
DOTI_SCUDO = ["guardia", "memoria", "fiato", "lume", "passo", "fortuna", "carica", "collera"]

# ----------------------------------------------------------------------------- linee: piano di comparsa e dove si trovano
PIANI_LINEA = [1, 5, 10, 18, 27, 37, 48, 60, 73, 86]
DOVE_LINEA = ["negozio di Soglia", "negozio di Soglia", "negozio di Soglia", "avamposto 20,5", "avamposto 20,5",
              "avamposto 40,5", "avamposto 40,5", "avamposto 60,5", "avamposto 80,5", "solo forzieri e padroni"]
# ----------------------------------------------------------------------------- profilo elementale
# In ogni arma un elemento DOMINA (quello della linea). Il "budget" di punti elementali T e' lo stesso per tutte le armi
# dello stesso livello/potenza: un'arma a 1 elemento lo mette tutto li', una a 2 lo divide 60/40, una a 3 o 4 lo divide
# ancora di piu' (il dominante resta sempre il piu' alto). Sacro/Vuoto della natura (natv) e' un asse a parte.
QUOTE = {1: [1.0], 2: [0.60, 0.40], 3: [0.45, 0.30, 0.25], 4: [0.40, 0.22, 0.20, 0.18]}
P_PROFILO = [(1, 0.45), (2, 0.38), (3, 0.11), (4, 0.06)]   # estrazione (i rami "elem" spingono verso 1, "arcano" verso 3+)

def pool_secondari(ei):
    return [e for e in range(8) if e not in (ei, SA, VU)]

def estrai_n(r):
    return scegli_pesato(r, [n for n, _ in P_PROFILO], [p for _, p in P_PROFILO])

def componi_profilo(r, ei, n, secs, preferito=None):
    """[ei, sec1, sec2...] lungo n: tiene i secondari ereditati, aggiunge il preferito della linea, poi a caso."""
    secs = [e for e in secs if e != ei][:n - 1]
    pool = pool_secondari(ei)
    if len(secs) < n - 1 and preferito is not None and preferito not in secs and preferito in pool:
        secs.append(preferito)
    while len(secs) < n - 1:
        secs.append(r.choice([e for e in pool if e not in secs]))
    return [ei] + secs

def profilo_figlio(cat, ei, linea, path, k, lettera, par_prof, preferito):
    """Profilo del figlio di una diramazione: lo decide il ramo preso."""
    r = rng_di("prof", cat["cod"], ei, linea, path)
    n_par = len(par_prof)
    secs = list(par_prof[1:])
    if k == "elem":                       # elemento potenziato: tutto sull'elemento della linea
        n = 1
    elif k == "arcano":                   # arcano: la forza si apre su piu' elementi
        n = min(4, max(3, n_par + 1))
    elif r.random() < (0.6 if lettera == "A" else 0.4):
        n = n_par
    else:
        n = estrai_n(r)
    if k == "velenoso" and ei != 7:       # veleno: l'Erba entra (o sale) tra i secondari
        n = max(n, 2)
        secs = [7] + [e for e in secs if e != 7]
    elif lettera == "B" and n >= 2 and secs and r.random() < 0.5:
        # il ramo B cambia il secondo elemento: le gemme del giocatore decidono il ramo
        nuovo = r.choice([e for e in pool_secondari(ei) if e not in secs])
        secs = [nuovo] + secs[1:]
    return componi_profilo(r, ei, n, secs, preferito)

PE_PER_LIVELLO = 6        # ogni livello di evoluzione vale ~6 piani di potenza
PIANI_PER_LIVELLO = 8     # piano minimo suggerito per le forme evolute (forzieri rari)

def rng_di(*chiavi):
    s = "|".join(str(k) for k in chiavi)
    return random.Random(zlib.crc32(s.encode("utf-8")) ^ ARGS_SEED[0])
ARGS_SEED = [SEED_DEFAULT]

def curva(pe):
    """Curva di potenza: 10 a pe 0, ~70 a pe 50, ~140 a pe 100."""
    return 10.0 + 1.1 * pe + 0.002 * pe * pe

def r1(x):
    return int(round(x))

def arrot10(x):
    return int(round(x / 10.0)) * 10

def scegli_pesato(rng, opzioni, pesi):
    tot = sum(pesi)
    x = rng.random() * tot
    for o, p in zip(opzioni, pesi):
        x -= p
        if x <= 0:
            return o
    return opzioni[-1]

# ----------------------------------------------------------------------------- generazione di una linea
def struttura_livelli(n):
    """Numero di forme per livello in una linea: 1,2,2,4,4,8..."""
    out, k = [], 1
    for L in range(1, n + 1):
        if L >= 2 and L % 2 == 0:
            k *= 2
        out.append(k)
    return out

def pesi_archetipi(cat, ei, gruppo, escludi, scudo):
    ops, pesi = [], []
    for k, a in ARCHETIPI.items():
        if a["gruppo"] != gruppo or k in escludi:
            continue
        if scudo and k not in ARCH_SCUDO:
            continue
        if k == "velenoso" and ei == 7:   # Erba: il veleno e' gia' l'innata -> meno probabile
            w = 0.6
        else:
            w = 1.0
        w *= AFF_CAT.get(cat["cod"], {}).get(k, 1.0) * AFF_EL.get(ei, {}).get(k, 1.0)
        ops.append(k); pesi.append(w)
    return ops, pesi

def genera_linea(cat, ei, linea, nliv, scudo=False):
    """Ritorna la lista delle forme (dict) di una linea, in ordine di livello."""
    rng = rng_di(cat["cod"], ei, linea)
    # carattere della linea
    skew = dict(att=1 + rng.uniform(-0.08, 0.08), res=1 + rng.uniform(-0.10, 0.10), vel=1 + rng.uniform(-0.06, 0.06), mag=1 + rng.uniform(-0.15, 0.15))
    sec = None
    if rng.random() < 0.35:
        sec = rng.choice([e for e in range(8) if e not in (ei, SA, VU)])
    pool_doti = DOTI_SCUDO if scudo else list(DOTI.keys())
    dote = pool_doti[(zlib.crc32(("%s%d%d" % (cat["cod"], ei, linea)).encode()) + linea) % len(pool_doti)]
    piano0 = 0 if linea == 0 else PIANI_LINEA[linea - 1]   # linea 0: parte dall'arma base (potenza del piano 0)

    # profilo elementale della linea (rng a parte: archetipi e nomi restano quelli di prima)
    rp = rng_di("prof", cat["cod"], ei, linea, "")
    preferito = sec if sec is not None else rp.choice(pool_secondari(ei))
    prof0 = componi_profilo(rp, ei, estrai_n(rp), [], preferito)

    forme = []
    livello_prec = [dict(path="", arch=[], forma=None)]
    for L in range(1, nliv + 1):
        nuovi = []
        if L == 1:
            nuovi = [dict(path="", arch=[], padre=None, prof=prof0)]
        elif L % 2 == 0:   # diramazione: ogni forma si divide in A (danno) e B (altro)
            usati = set()
            for par in livello_prec:
                for lettera, gruppo in (("A", "danno"), ("B", "altro")):
                    esc = set(usati) | set(par["arch"][-1:])
                    ops, pesi = pesi_archetipi(cat, ei, gruppo, esc, scudo)
                    if not ops:   # pool esaurito (livelli molto alti): ammette ripetizioni, il nome resta unico grazie al numerale
                        ops, pesi = pesi_archetipi(cat, ei, gruppo, set(par["arch"][-1:]), scudo)
                    k = scegli_pesato(rng, ops, pesi)
                    usati.add(k)
                    pth = par["path"] + lettera
                    nuovi.append(dict(path=pth, arch=par["arch"] + [k], padre=par["forma"],
                                      prof=profilo_figlio(cat, ei, linea, pth, k, lettera, par["prof"], preferito)))
        else:              # evoluzione singola: stesso ramo, piu' forte
            for par in livello_prec:
                nuovi.append(dict(path=par["path"], arch=list(par["arch"]), padre=par["forma"], prof=list(par["prof"])))
        for n in nuovi:
            f = crea_forma(cat, ei, linea, L, n["path"], n["arch"], n["padre"], skew, n["prof"], dote, piano0, scudo, nliv)
            n["forma"] = f
            forme.append(f)
        livello_prec = nuovi
    return forme

def id_forma(cat, ei, linea, L, path):
    return "%s-%s-%02d-%d%s" % (cat["cod"], EL_COD[ei], linea, L, path)

def crea_forma(cat, ei, linea, L, path, arch, padre, skew, prof, dote, piano0, scudo, nliv):
    pe = piano0 + PE_PER_LIVELLO * (L - 1)
    # moltiplicatori dei rami: l'ultimo pieno, i precedenti attenuati (esponente 0.5)
    mod = dict(att=1.0, res=1.0, vel=1.0, mag=1.0, el=1.0, whp=1.0)
    for i, k in enumerate(arch):
        esp = 1.0 if i == len(arch) - 1 else 0.5
        for s, m in ARCHETIPI[k]["mod"].items():
            mod[s] *= m ** esp
    c = curva(pe)
    att = c * cat["att"] * skew["att"] * mod["att"]
    res = c * 0.9 * cat["res"] * skew["res"] * mod["res"]
    vel = min(99.0, (cat["vel"] + 0.12 * pe) * skew["vel"] * mod["vel"])
    mag = c * 0.7 * cat["mag"] * skew["mag"] * mod["mag"]
    elv = min(99.0, (4 + 0.55 * pe + 3 * (L - 1)) * cat["el"] * mod["el"])   # budget T di punti elementali
    quote = QUOTE[len(prof)]
    el = {}
    for e, q in zip(prof, quote):
        if e in (SA, VU):          # il dominante Sacro/Vuoto delle linee Sacro e Vuoto vive in natv
            continue
        el[ELEMENTI[e]] = max(1, r1(elv * q))
    if ei not in (SA, VU) and len(el) > 1:   # con budget piccoli l'arrotondamento puo' pareggiare: il dominante resta davanti
        altri = max(v for k, v in el.items() if k != ELEMENTI[ei])
        if el[ELEMENTI[ei]] <= altri:
            el[ELEMENTI[ei]] = altri + 1
    # natura: L1 = 3 (incerta, cambia con le pietre), poi cresce
    nat = 3.0 if L == 1 else 4 + 0.22 * pe + 4 * (L - 1)
    # nelle categorie Sacro e Vuoto elemento e natura coincidono: si sommano attenuati (altrimenti 99 gia' a meta' gioco)
    natv = min(99, r1(0.75 * elv * quote[0] + 0.6 * nat if ei in (SA, VU) else nat))
    # anti
    anti = {}
    fam = EL_FAM[ei]
    anti[fam] = r1(2 + 0.1 * pe)
    if cat["cod"] == "MAZ":
        anti["Scheletro"] = anti.get("Scheletro", 0) + r1(3 + 0.08 * pe)
    for i, k in enumerate(arch):
        b = ARCHETIPI[k].get("bers")
        if b:
            val = 10 + 0.35 * pe + 5 * (L - 1)
            if i < len(arch) - 1:
                val *= 0.5
            anti[b] = min(99, anti.get(b, 0) + r1(val))
    whp = cat["whp"] * (1 + 0.012 * pe) * mod["whp"] + 2 * (L - 1)
    slot = min(5, 2 + (1 if linea >= 6 else 0) + L // 2)
    prezzo = arrot10((150 + 55 * pe ** 1.45) * (1 + 0.15 * (L - 1)) * (0.8 if scudo else 1.0))
    f = dict(
        id=id_forma(cat, ei, linea, L, path), tipo=cat["tipo"], el=ELEMENTI[ei], linea=linea, liv=L, ramo=path or "-",
        padre=padre["id"] if padre else None, arch=list(arch), pe=pe,
        piano=max(1, min(100, piano0 + PIANI_PER_LIVELLO * (L - 1))),
        dove=("evoluzione dell'arma base" if linea == 0 else
              (DOVE_LINEA[linea - 1] if L == 1 else ("forzieri rari" if L <= 3 else "solo evoluzione"))),
        whp=r1(whp), slot=slot, prezzo=prezzo,
        v=dict(att=r1(att), res=r1(res), vel=r1(vel), mag=r1(mag), el=el, anti={k: v for k, v in anti.items() if v > 0}),
        natv=natv,
        dom=ELEMENTI[ei], prof={ELEMENTI[e]: q for e, q in zip(prof, quote)}, pel=r1(elv),
    )
    if linea == 0:
        f["vendibile"] = False      # come l'arma base da cui nasce
    if scudo:
        par = min(0.92, 0.45 + 0.004 * pe + (0.08 if "ferreo" in arch else 0) + 0.01 * (L - 1))
        f["parata"] = round(par, 2)
    # abilita' condivise dalle due versioni
    f["ab"] = abilita_forma(cat, ei, linea, L, arch, pe, dote, scudo)
    f["_figli"] = []
    if padre:
        padre["_figli"].append(f)
    return f

def abil(t, n, **kw):
    d = dict(t=t, n=n)
    for k, v in kw.items():
        if v is not None:
            d[k] = v
    return d

def abilita_forma(cat, ei, linea, L, arch, pe, dote, scudo):
    ab = []
    tier = min(5, (L - 1) + (1 if pe >= 50 else 0))
    cuore, g = CUORI[ei][max(0, linea - 1)]
    # 1) innata dell'elemento
    p = min(40, r1(6 + 0.12 * pe + 2 * (L - 1)))
    if scudo:
        ab.append(abil("res_elem", "Scudo di " + ELEMENTI[ei], v=min(60, r1(10 + 0.3 * pe + 3 * L)), p=r1(2 + 0.2 * pe), e=ELEMENTI[ei]))
    else:
        t = INNATA[ei]
        n = NOMI_INNATA[ei][tier]
        if t == "ustione":
            ab.append(abil(t, n, p=p, v=r1(1 + 0.25 * pe), d=3 + L // 2))
        elif t == "congelamento":
            ab.append(abil(t, n, p=p, v=min(60, r1(15 + 0.2 * pe + 2 * L)), d=2 + L // 2))
        elif t == "catena":
            ab.append(abil(t, n, p=p, v=min(4, 1 + L // 2)))
        elif t == "raffica":
            ab.append(abil(t, n, p=p, v=round(2 + 0.03 * pe, 1), d=1 + L // 3))
        elif t == "purificazione":
            ab.append(abil(t, n, p=p, v=r1(3 + 0.3 * pe)))
        elif t == "disperazione":
            ab.append(abil(t, n, p=p, v=min(40, r1(8 + 0.15 * pe + 2 * L)), d=3 + L // 2))
        elif t == "annegamento":
            ab.append(abil(t, n, p=p, v=r1(10 + 0.3 * pe), d=2 + L // 2))
        elif t == "radici":
            ab.append(abil(t, n, p=p, v=r1(1 + 0.2 * pe), d=round(1 + 0.25 * L, 1)))
    # 2) dote della linea
    nome, base, per_pe, per_l, cap, campo = DOTI[dote]
    val = min(cap, r1(base + per_pe * pe + per_l * (L - 1)))
    ab.append(abil(dote, nome + " " + (BASE_NOME[cat["cod"]][3] if linea == 0 else prep_di(cuore, g)), **{campo: val}))
    # 3) rami (uno per diramazione attraversata, il piu' recente e' il piu' forte)
    for i, k in enumerate(arch):
        a = ARCHETIPI[k]
        liv_ramo = 2 + 2 * i                       # livello in cui e' nato il ramo
        cresc = (L - liv_ramo)                     # quante evoluzioni dopo
        stadio = min(2, i)
        nome = a["nomi"][stadio].replace("{e}", ELEMENTI[ei])
        s = 1.0 + 0.25 * cresc + 0.006 * pe
        if k == "furia":       ab.append(abil(k, nome, v=r1(8 * s)))
        elif k == "crudele":   ab.append(abil(k, nome, v=r1(5 * s), d=round(1.5 + 0.1 * (i + cresc), 1)))
        elif k == "tremendo":  ab.append(abil(k, nome, v=r1(12 * s)))
        elif k == "lacerante": ab.append(abil(k, nome, p=min(40, r1(10 * s)), v=r1(1 + 0.2 * pe), d=4))
        elif k == "elem":      ab.append(abil(k, nome, v=r1(10 * s), e=ELEMENTI[ei]))
        elif k == "lesto":     ab.append(abil(k, nome, v=r1(6 * s)))
        elif k in ("vita", "mana", "vigore"): ab.append(abil(k, nome, v=round(min(12.0, 2.0 * s + 0.5 * i), 1)))
        elif k.startswith("c_"):
            b = a["bers"]
            bt = dict(Bestia="le bestie", NonMorto="i non morti", Scheletro="gli scheletri", Spirito="gli spiriti", Demone="i demoni", Drago="i draghi",
                      Errante="gli erranti", Padrone="i padroni (boss)")[b]
            ab.append(abil("caccia", nome + " " + {"Bestia": "delle Bestie", "NonMorto": "dei Morti", "Scheletro": "", "Spirito": "degli Spiriti", "Demone": "dei Demoni",
                                                  "Drago": "", "Errante": "degli Erranti", "Padrone": ""}[b], v=r1(15 * s), b=bt))
            ab[-1]["n"] = ab[-1]["n"].strip()
        elif k == "ferreo":    ab.append(abil(k, nome, v=r1(15 * s), p=r1(5 * s)))
        elif k == "arcano":    ab.append(abil(k, nome, v=r1(10 * s)))
        elif k == "ladro":     ab.append(abil(k, nome, p=min(25, r1(4 * s))))
        elif k == "sapiente":  ab.append(abil(k, nome, v=r1(15 * s)))
        elif k == "velenoso":  ab.append(abil(k, nome, p=min(45, r1(12 * s)), v=r1(1 + 0.2 * pe), d=5))
        elif k == "tenace":
            ab.append(abil(k, nome, v=r1(1 + 0.04 * pe + cresc)))
            if L >= 4 and i >= 1:
                ab.append(abil("ultimo", "Ultimo Respiro", v=r1(10 + 0.2 * pe)))
    return ab

# ----------------------------------------------------------------------------- versioni (benedetta / maledetta), nomi, rami
def nome_forma(cat, ei, linea, L, arch, natura, base_nomi=None):
    teste = TESTE[cat["cod"]]
    testa, g, n = teste[(L - 1) % len(teste)]
    num = ROMANI[(L - 1) // len(teste) + 1] if L > len(teste) else ""
    if natura == "B":
        lista = NAT_B_VUOTO if ei == VU else NAT_B
    else:
        lista = NAT_M_SACRO if ei == SA else NAT_M
    if linea == 0:
        # linea dell'arma base: "Lama del Discensore Rovente Votiva", poi "Brando Affamato del Discensore Rovente Votivo"...
        bt, bg, bn, coda = BASE_NOME[cat["cod"]]
        if L == 1:
            testa, g, n = bt, bg, bn
        parti = [testa]
        if arch:
            k = arch[-1]
            parti.append(accorda(AGG_ELEM_FORTE[ei] if k == "elem" else ARCHETIPI[k]["agg"], g, n))
        parti.append(coda)
        parti.append(accorda(AGG_ELEM[ei], g, n))
        parti.append(accorda(lista[(ei * 3 + 7) % 10], g, n))
        if num:
            parti.append(num)
        return " ".join(parti)
    parti = [testa]
    if arch:
        k = arch[-1]
        agg = AGG_ELEM[ei] if k == "elem" else ARCHETIPI[k]["agg"]
        parti.append(accorda(agg, g, n))
    cuore, gc = CUORI[ei][linea - 1]
    j = (linea - 1 + ei * 3) % 10
    parti.append(prep_di(cuore, gc))
    parti.append(accorda(lista[j], gc))
    if num:
        parti.append(num)
    return " ".join(parti)

def desc_forma(cat, ei, linea, L, arch, natura, scudo):
    r = rng_di("desc", cat["cod"], ei, linea, L, "".join(arch), natura)
    if linea == 0:
        frasi = [LEGGENDE_BASE[ei].replace("L'arma", "Lo scudo") if scudo else LEGGENDE_BASE[ei]]
    elif scudo:
        frasi = [LEGGENDE_SCUDO[ei]]
    else:
        frasi = [LEGGENDE[ei][linea - 1]]
    if arch:
        frasi.append(ARCHETIPI[arch[-1]]["desc"])
    if ei == SA and natura == "M":
        frasi.append(r.choice(NAT_LINEE_RELIQUIA_M))
    elif ei == VU and natura == "B":
        frasi.append(r.choice(NAT_LINEE_RELIQUIA_B))
    elif L >= 2 or r.random() < 0.3:
        frasi.append(r.choice(NAT_LINEE_B if natura == "B" else NAT_LINEE_M))
    return " ".join(frasi)

def abilita_natura(L, pe, natura):
    out = []
    if L < 2:
        return out
    if natura == "B":
        out.append(abil("grazia", "Grazia", v=r1(2 + 0.15 * pe + L)))
        if L >= 4:
            out.append(abil("voto", "Voto", v=r1(8 + 0.1 * pe)))
    else:
        out.append(abil("fame", "Fame", v=r1(5 + 0.05 * pe + L), d=2))
        if L >= 4:
            out.append(abil("patto", "Patto di Sangue", v=r1(10 + 0.1 * pe), p=r1(10 + 0.1 * pe)))
    return out

NAT_EL = {"B": "Sacro", "M": "Vuoto"}

def soglie_ramo(par, fig, natura, ei):
    """Requisiti per passare da par a fig (come FGolaRamo::Soglie). 0/assente = nessun requisito."""
    L = par["liv"]
    pv, s = par["v"], {}
    nuovo = fig["arch"][-1] if (fig["liv"] % 2 == 0 and fig["arch"]) else None
    gruppo = ARCHETIPI[nuovo]["gruppo"] if nuovo else "danno"
    req = ARCHETIPI[nuovo]["req"] if nuovo else "att"
    el_s = {}
    # attacco: pieno per il ramo "danno" e per l'evoluzione singola, ridotto per i rami "altro"
    if gruppo == "danno":
        s["att"] = r1(pv["att"] + max(6, 0.22 * pv["att"] + 3))
    else:
        s["att"] = r1(pv["att"] + max(3, 0.10 * pv["att"]))
    if "vel" in req:
        s["vel"] = min(99, r1(pv["vel"] + 5))
    if req.startswith("res") or "res" in req:
        s["res"] = r1(pv["res"] + max(6, 0.22 * pv["res"]))
    if req == "mag":
        s["mag"] = r1(pv["mag"] + max(6, 0.25 * pv["mag"]))
    if req == "anti":
        b = ARCHETIPI[nuovo]["bers"]
        s["anti"] = {b: min(99, r1(pv["anti"].get(b, 0) + 6 + 4 * L))}
    # elementi del profilo del figlio: il dominante pieno, gli altri in proporzione alla loro quota.
    # E' qui che le gemme decidono il ramo: chi porta avanti l'elemento secondario del ramo B apre il ramo B.
    inc = (10 if req == "el" else 6) + 2 * L
    q_dom = max(fig["prof"].values())
    for nome_e, q in fig["prof"].items():
        if nome_e in ("Sacro", "Vuoto"):   # dominante delle linee Sacro/Vuoto: va nella soglia di natura
            continue
        cur = pv["el"].get(nome_e, 0)
        el_s[nome_e] = min(99, r1(cur + inc * q / q_dom))
    if req == "erba":
        el_s["Erba"] = max(el_s.get("Erba", 0), min(99, r1(pv["el"].get("Erba", 0) + 4 + 2 * L)))
    # natura: senza Sacro (o Vuoto) non si evolve
    nat_req = par["natv"] + (3 if L == 1 else 4 + 2 * L) + (4 if req == "nat" else 0)
    if ei in (SA, VU):
        nat_req += (10 if req == "el" else 2 * L)
    el_s[NAT_EL[natura]] = min(99, r1(nat_req))
    s["el"] = el_s
    return s

def etichetta(ei, natura, scudo=False):
    """Etichetta per menu, inventario e negozi. Le armi Sacre maledette e del Vuoto benedette sono reliquie."""
    if ei == SA and natura == "M":
        return "reliquia maledetta"
    if ei == VU and natura == "B":
        return "reliquia benedetta"
    if scudo:
        return "scudo benedetto" if natura == "B" else "scudo maledetto"
    return "arma benedetta" if natura == "B" else "arma maledetta"

def versione(f, cat, natura, scudo):
    ei = ELEMENTI.index(f["el"])
    return dict(
        id=f["id"] + "-" + natura,
        etichetta=etichetta(ei, natura, scudo),
        nome=nome_forma(cat, ei, f["linea"], f["liv"], f["arch"], natura),
        desc=desc_forma(cat, ei, f["linea"], f["liv"], f["arch"], natura, scudo),
        ab=abilita_natura(f["liv"], f["pe"], natura),
        rami=[dict(verso=fg["id"] + "-" + natura, soglie=soglie_ramo(f, fg, natura, ei)) for fg in f["_figli"]],
    )

# ----------------------------------------------------------------------------- armi base (1 per categoria, le piu' deboli)
NOMI_BASE = {"SPA": "Lama del Discensore", "SPD": "Spadone di Cava", "ASC": "Accetta del Boscaiolo", "MAZ": "Mazza dell'Ossario", "LAN": "Lancia del Guado",
             "PUG": "Pugnali del Vicolo", "ARC": "Arco di Frassino", "BAL": "Balestra della Vigilanza", "BAS": "Bastone dell'Erborista", "PIS": "Pistola del Ponte",
             "PPE": "Archibugio del Bastione", "DPI": "Gemelle del Vicolo", "LAL": "Lama Lunga del Pellegrino", "SPC": "Spada Corta del Guardiano",
             "DLA": "Lame Gemelle", "SCU": "Scudo di Tavole"}
DESC_BASE = {"SPA": "La spada con cui scendono tutti. Non si perde mai.", "SCU": "Quattro tavole e una maniglia. Meglio di niente."}

def soglie_base(v, f1, ei, nat):
    """Soglie dall'arma base alla prima forma (linea 0, livello 1) dell'elemento ei.
    L'arma base non ha elementi: quello che il giocatore porta avanti con le gemme decide il ramo."""
    el = {}
    q_dom = max(f1["prof"].values())
    for nome_e, q in f1["prof"].items():
        if nome_e in ("Sacro", "Vuoto"):
            continue
        el[nome_e] = max(2, r1(4 * q / q_dom))          # dominante 4, secondari 2-3
    if ei == SA:      # Sacro: benedetta = Sacro forte; reliquia maledetta = Vuoto forte ma con un po' di Sacro
        el.update({"Sacro": 6} if nat == "B" else {"Vuoto": 6, "Sacro": 3})
    elif ei == VU:    # Vuoto: maledetta = Vuoto forte; reliquia benedetta = Sacro forte ma con un po' di Vuoto
        el.update({"Vuoto": 6} if nat == "M" else {"Sacro": 6, "Vuoto": 3})
    else:
        el[NAT_EL[nat]] = 3
    return dict(att=v["att"] + 4, el=el)

def arma_base(cat, prime, scudo=False):
    """prime: {indice elemento: forma linea 0 livello 1}. Otto rami (uno per elemento) x 2 nature."""
    c = curva(0) * 0.85
    v = dict(att=max(1, r1(c * cat["att"])), res=max(1, r1(c * 0.9 * cat["res"])), vel=r1(cat["vel"] * 0.95), mag=max(1, r1(c * 0.7 * cat["mag"])), el={}, anti={})
    rami = []
    for ei in range(8):
        f1 = prime[ei]
        for nat in ("B", "M"):
            rami.append(dict(verso=f1["id"] + "-" + nat, ramo=ELEMENTI[ei], natura=nat, etichetta=etichetta(ei, nat, scudo),
                             soglie=soglie_base(v, f1, ei, nat)))
    d = dict(id=cat["cod"] + "-BASE", nome=NOMI_BASE[cat["cod"]], etichetta="arma base", tipo=cat["tipo"], liv=0, whp=r1(cat["whp"] * 0.9), slot=2, prezzo=0, vendibile=False,
             iniziale=True, v=v, natv=0, desc=DESC_BASE.get(cat["cod"], "L'arma con cui hai cominciato. Non vale niente, e non si vende."),
             ab=[], rami=rami)
    if scudo:
        d["parata"] = 0.40
        d["etichetta"] = "scudo base"
    return d

# ----------------------------------------------------------------------------- testo leggibile di un'abilita'
def testo_abil(a, scudo=False):
    t = ABILITA[a["t"]]
    modello = t.get("scudo") if scudo and t.get("scudo") else t["testo"]
    s = modello
    for k in ("p", "v", "d", "b", "e"):
        if k in a:
            s = s.replace("{" + k + "}", str(a[k]))
    return "%s: %s" % (a["n"], s)

def testo_soglie(s):
    parti = []
    for k, nome in (("att", "Attacco"), ("res", "Resistenza"), ("vel", "Velocita'"), ("mag", "Magia")):
        if s.get(k):
            parti.append("%s %d" % (nome, s[k]))
    for k, v in s.get("el", {}).items():
        parti.append("%s %d" % (k, v))
    for k, v in s.get("anti", {}).items():
        parti.append("anti-%s %d" % (k, v))
    return ", ".join(parti)

# ----------------------------------------------------------------------------- main
def genera(nliv, con_scudi=True):
    armi, scudi = [], []
    for cat in CATEGORIE:
        for ei in range(8):
            for linea in range(0, 11):       # linea 0 = la linea dell'arma base
                armi.extend(genera_linea(cat, ei, linea, nliv))
    if con_scudi:
        for ei in range(8):
            for linea in range(0, 11):
                scudi.extend(genera_linea(SCUDO, ei, linea, nliv, scudo=True))
    cat_di = {c["tipo"]: c for c in CATEGORIE + [SCUDO]}
    for lista, sc in ((armi, False), (scudi, True)):
        for f in lista:
            cat = cat_di[f["tipo"]]
            f["B"] = versione(f, cat, "B", sc)
            f["M"] = versione(f, cat, "M", sc)
    for lista in (armi, scudi):
        for f in lista:
            f.pop("_figli", None)
    def prime(lista, cod):
        return {ei: next(f for f in lista if f["id"] == id_forma(dict(cod=cod), ei, 0, 1, "")) for ei in range(8)}
    base = [arma_base(c, prime(armi, c["cod"])) for c in CATEGORIE] + ([arma_base(SCUDO, prime(scudi, "SCU"), scudo=True)] if con_scudi else [])
    return armi, scudi, base

def controlla(armi, scudi, base):
    visti = {}
    dup = []
    for f in armi + scudi:
        for nat in ("B", "M"):
            n = f[nat]["nome"]
            if n in visti:
                dup.append((n, visti[n], f[nat]["id"]))
            visti[n] = f[nat]["id"]
    for b in base:
        if b["nome"] in visti:
            dup.append((b["nome"], visti[b["nome"]], b["id"]))
        visti[b["nome"]] = b["id"]
    ids = [f["id"] for f in armi + scudi]
    assert len(ids) == len(set(ids)), "id doppi"
    # il dominante deve superare ogni altro elemento (natura a parte, salvo le linee Sacro/Vuoto dove e' natv)
    for f in armi + scudi:
        dom_v = f["natv"] if f["dom"] in ("Sacro", "Vuoto") else f["v"]["el"][f["dom"]]
        altri = [v for k, v in f["v"]["el"].items() if k != f["dom"]]
        assert all(dom_v > x for x in altri), "dominante non dominante: " + f["id"]
    for b in base:
        assert len({r["ramo"] for r in b["rami"]}) == 8, "arma base senza 8 rami: " + b["id"]
    return dup

def statistiche(armi):
    """Distribuzione dei profili e somma media dei punti elementali per livello (bilanciamento)."""
    righe = []
    tot = len(armi)
    cont = {}
    for f in armi:
        n = len(f["prof"])
        cont[n] = cont.get(n, 0) + 1
    righe.append("profili: " + ", ".join("%d el. %d (%.0f%%)" % (n, c, 100.0 * c / tot) for n, c in sorted(cont.items())))
    for L in sorted({f["liv"] for f in armi}):
        per = {}
        for f in armi:
            if f["liv"] != L or f["dom"] in ("Sacro", "Vuoto"):
                continue
            per.setdefault(min(3, len(f["prof"])), []).append(sum(f["v"]["el"].values()))
        righe.append("liv %d, somma media punti elementali: " % L + ", ".join(
            "%s %.1f" % ({1: "1 el.", 2: "2 el.", 3: "3+ el."}[k], sum(v) / len(v)) for k, v in sorted(per.items())))
    return righe

def albero_md(armi, cod, el, linea, natura):
    sel = [f for f in armi if f["id"].startswith("%s-%s-%02d-" % (cod, el, linea))]
    if not sel:
        return "(linea non trovata)"
    sc = cod == "SCU"
    per_id = {f["id"]: f for f in sel}
    righe = []
    def riga(f, rientro):
        v = f["v"]
        ver = f[natura]
        els = ", ".join("%s %d" % kv for kv in v["el"].items())
        natn = "Sacro" if natura == "B" else "Vuoto"
        antis = ", ".join("anti-%s %d" % kv for kv in v["anti"].items())
        righe.append("%s- **%s** (`%s`, %s, liv. %d%s) — Att %d · Res %d · Vel %d · Mag %d · %s%s %d%s · WHP %d · slot %d · %d monete · piano %d (%s)"
                     % ("  " * rientro, ver["nome"], ver["id"], ver["etichetta"], f["liv"], (", ramo " + f["ramo"]) if f["ramo"] != "-" else "", v["att"], v["res"], v["vel"], v["mag"],
                        (els + " · ") if els else "", natn, f["natv"], (" · " + antis) if antis else "", f["whp"], f["slot"], f["prezzo"], f["piano"], f["dove"]))
        if sc and "parata" in f:
            righe.append("%s  - parata %d%%" % ("  " * rientro, int(f["parata"] * 100)))
        righe.append("%s  - _%s_" % ("  " * rientro, ver["desc"]))
        for a in f["ab"] + ver["ab"]:
            righe.append("%s  - %s" % ("  " * rientro, testo_abil(a, sc)))
        for r in ver["rami"]:
            righe.append("%s  - ⟶ evolve in %s se: %s" % ("  " * rientro, per_id[r["verso"][:-2]][natura]["nome"], testo_soglie(r["soglie"])))
        for r in ver["rami"]:
            riga(per_id[r["verso"][:-2]], rientro + 1)
    riga(sel[0], 0)
    return "\n".join(righe)

def testo_profilo(f):
    n = len(f["prof"])
    return "domina %s, %s" % (f["dom"], "1 elemento" if n == 1 else ("2 elementi" if n == 2 else "%d elementi (forza divisa)" % n))

def base_md(armi, base, cod):
    """L'arma base di una categoria con i suoi 8 rami (uno per elemento, ognuno in due nature)."""
    b = next((x for x in base if x["id"] == cod + "-BASE"), None)
    if not b:
        return "(arma base non trovata)"
    per_id = {f["id"]: f for f in armi}
    v = b["v"]
    righe = ["- **%s** (`%s`, %s) — Att %d · Res %d · Vel %d · Mag %d · nessun elemento · WHP %d · slot %d · non si vende"
             % (b["nome"], b["id"], b["etichetta"], v["att"], v["res"], v["vel"], v["mag"], b["whp"], b["slot"]),
             "  - _%s_" % b["desc"]]
    for ei in range(8):
        righe.append("  - **Ramo %s**" % ELEMENTI[ei])
        for r in b["rami"]:
            if r["ramo"] != ELEMENTI[ei]:
                continue
            f = per_id[r["verso"][:-2]]
            ver = f[r["natura"]]
            els = ", ".join("%s %d" % kv for kv in f["v"]["el"].items())
            natn = NAT_EL[r["natura"]]
            righe.append("    - ⟶ **%s** (`%s`, %s) se: %s — Att %d · %s%s %d · %s"
                         % (ver["nome"], ver["id"], ver["etichetta"], testo_soglie(r["soglie"]), f["v"]["att"], (els + " · ") if els else "", natn, f["natv"], testo_profilo(f)))
    return "\n".join(righe)

def scrivi_csv(path, armi, scudi, base, n_campione):
    # campione: due alberi completi (entrambe le nature) + scelta stratificata deterministica
    r = random.Random(ARGS_SEED[0] + 7)
    scelte = []
    for pref in ("SPA-FU-01-", "BAS-VU-07-"):
        for f in armi:
            if f["id"].startswith(pref):
                scelte.append((f, "B")); scelte.append((f, "M"))
    resto = [f for f in armi + scudi if not any(f is s[0] for s in scelte)]
    # una per categoria x livello almeno, poi a caso
    gruppi = {}
    for f in resto:
        gruppi.setdefault((f["tipo"], f["liv"]), []).append(f)
    for k in sorted(gruppi):
        if len(scelte) >= n_campione:
            break
        f = r.choice(gruppi[k]); scelte.append((f, r.choice("BM")))
    while len(scelte) < n_campione:
        f = r.choice(resto); scelte.append((f, r.choice("BM")))
    per_id = {f["id"]: f for f in armi + scudi}
    with io.open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["id", "nome", "natura", "categoria", "elemento", "linea", "livello", "ramo", "attacco", "resistenza", "velocita", "magia",
                    "elementi", "sacro_o_vuoto", "anti", "parata", "whp", "slot", "prezzo", "piano_min", "dove", "abilita", "evolve_in", "descrizione"])
        for b in base:
            w.writerow([b["id"], b["nome"], "neutra", b["tipo"], "-", 0, 0, "-", b["v"]["att"], b["v"]["res"], b["v"]["vel"], b["v"]["mag"], "", 0, "",
                        b.get("parata", ""), b["whp"], b["slot"], 0, 1, "arma iniziale (non vendibile)", "",
                        " | ".join("%s %s (%s)" % (r_["ramo"], r_["verso"], testo_soglie(r_["soglie"])) for r_ in b["rami"]), b["desc"]])
        for f, nat in scelte:
            ver = f[nat]
            sc = f["tipo"] == "Scudo"
            w.writerow([ver["id"], ver["nome"], ver["etichetta"], f["tipo"], f["el"], f["linea"], f["liv"], f["ramo"],
                        f["v"]["att"], f["v"]["res"], f["v"]["vel"], f["v"]["mag"],
                        ", ".join("%s %d" % kv for kv in f["v"]["el"].items()), ("Sacro " if nat == "B" else "Vuoto ") + str(f["natv"]),
                        ", ".join("%s %d" % kv for kv in f["v"]["anti"].items()), f.get("parata", ""), f["whp"], f["slot"], f["prezzo"], f["piano"], f["dove"],
                        " | ".join(testo_abil(a, sc) for a in f["ab"] + ver["ab"]),
                        " | ".join("%s (%s)" % (per_id[r_["verso"][:-2]][nat]["nome"], testo_soglie(r_["soglie"])) for r_ in ver["rami"]),
                        ver["desc"]])
    return len(scelte) + len(base)

def main():
    ap = argparse.ArgumentParser(description="Genera il catalogo delle armi di La Gola")
    ap.add_argument("--livelli", type=int, default=4, help="livelli dell'albero (4 = 10.800 forme, 5 = 15.600)")
    ap.add_argument("--seed", type=int, default=SEED_DEFAULT)
    ap.add_argument("--senza-scudi", action="store_true")
    ap.add_argument("--campione", type=int, default=200)
    ap.add_argument("--albero", nargs=4, metavar=("COD", "EL", "LINEA", "NAT"))
    ap.add_argument("--base", metavar="COD", help="stampa in markdown l'arma base di una categoria con i suoi 8 rami")
    ap.add_argument("--out", default=OUT_DIR)
    a = ap.parse_args()
    ARGS_SEED[0] = a.seed
    if a.livelli < 1 or a.livelli > 12:
        sys.exit("livelli fuori misura")
    armi, scudi, base = genera(a.livelli, not a.senza_scudi)
    dup = controlla(armi, scudi, base)
    if a.base:
        sys.stdout.reconfigure(encoding="utf-8")
        print(base_md(scudi if a.base == "SCU" else armi, base, a.base))
        return
    if a.albero:
        cod, el, linea, nat = a.albero
        sys.stdout.reconfigure(encoding="utf-8")
        print(albero_md(scudi if cod == "SCU" else armi, cod, el, int(linea), nat))
        return
    os.makedirs(a.out, exist_ok=True)
    per_liv = struttura_livelli(a.livelli)
    cat_info = []
    for c in CATEGORIE + [SCUDO]:
        d = {k: c[k] for k in ("tipo", "cod", "nome", "mani", "scudo", "magia", "portata", "nota")}
        d["profilo"] = {k: c[k] for k in ("att", "res", "vel", "mag", "el", "whp")}
        cat_info.append(d)
    cat_info[6].update(parry=False, bonus_schivata=0.15, bonus_corsa=0.10, munizioni="frecce", infinite_con="faretra magica (albero delle abilita')")
    cat_info[7].update(munizioni="dardi", infinite_con="faretra magica (albero delle abilita')")
    cat_info[9].update(colpi=6, munizioni="proiettili", infinite_con="rune di mana (albero delle abilita')", fonte="pietra magica fissa")
    cat_info[10].update(colpi=2, ricarica="lunga", munizioni="proiettili", infinite_con="rune di mana (albero delle abilita')", fonte="pietra magica fissa")
    cat_info[11].update(colpi=12, munizioni="proiettili", infinite_con="rune di mana (albero delle abilita')", fonte="pietra magica fissa")
    doc = dict(
        versione=2, seed=a.seed, livelli=a.livelli, forme_per_livello=per_liv, forme_per_linea=sum(per_liv),
        conteggi=dict(armi_forme=len(armi), armi_versioni=2 * len(armi), scudi_forme=len(scudi), scudi_versioni=2 * len(scudi), armi_base=len(base)),
        elementi=ELEMENTI, famiglie=FAMIGLIE + BERSAGLI_NUOVI, categorie=cat_info,
        abilita={k: {kk: vv for kk, vv in v.items()} for k, v in ABILITA.items()},
        note=("Ogni forma ha due versioni: B (benedetta, il valore natv e' Sacro) e M (maledetta, natv e' Vuoto). "
              "Statistiche e abilita' 'ab' sono comuni; B/M hanno nome, descrizione, abilita' di natura e rami propri. "
              "Soglie dei rami come FGolaRamo: valore minimo richiesto, assente = nessun requisito. "
              "Anti 'Padrone' e 'Scheletro' sono nuovi (Anti[6], Anti[7]). "
              "Profilo elementale: 'dom' = elemento dominante (quello della linea), 'prof' = quote del budget 'pel' per elemento "
              "(1 elemento 100%, 2 elementi 60/40, 3 elementi 45/30/25, 4 elementi 40/22/20/18); nelle linee Sacro/Vuoto la quota "
              "dominante e' dentro natv. 'etichetta' = arma benedetta / arma maledetta / reliquia maledetta (Sacro maledetta) / "
              "reliquia benedetta (Vuoto benedetta). Arma base: 16 rami (8 elementi x 2 nature), campi 'ramo' (elemento) e 'natura'."),
        armi_base=base, armi=armi, scudi=scudi,
    )
    pj = os.path.join(a.out, "armi.json")
    with io.open(pj, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
    pc = os.path.join(a.out, "armi_campione.csv")
    nrighe = scrivi_csv(pc, armi, scudi, base, a.campione)
    print("livelli %d -> forme per linea %s = %d" % (a.livelli, per_liv, sum(per_liv)))
    print("armi: %d forme, %d versioni | scudi: %d forme, %d versioni | base: %d" % (len(armi), 2 * len(armi), len(scudi), 2 * len(scudi), len(base)))
    for riga_s in statistiche(armi):
        print(riga_s)
    print("nomi doppi: %d" % len(dup))
    for d in dup[:20]:
        print("  DOPPIO:", d)
    print("json: %s (%.1f MB)" % (pj, os.path.getsize(pj) / 1e6))
    print("csv:  %s (%d righe)" % (pc, nrighe))

if __name__ == "__main__":
    main()
