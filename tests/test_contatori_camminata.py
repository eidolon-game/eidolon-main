"""LG-SOG-03. Dalla radice del repository:

    python -B tests/test_contatori_camminata.py -v
    python -B tests/test_contatori_camminata.py --log Saved/camminata.txt

Verifica statica degli aggiornamenti e del riepilogo di LaGola. Gli eventi
sono dati in ingresso: non si simulano movimento, fisica o tempi di Unreal.
"""
import argparse
from pathlib import Path
import re
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("Source/LaGola/GolaTest.cpp")
EVENTS = {"A": "ARRIVATO a ", "S": "NON ARRIVO a ", "B": "BLOCCATO DAVVERO verso "}
LIMIT = "Limite di tempo raggiunto, percorso parziale"
SUMMARY = "FINE: tappe raggiunte %d su %d, blocchi %d, saltate %d, pendenti %d"
COUNTER = r"\b(?:Leg|MzSaltate|CBlocchi)\b"
INCREMENT = re.compile(rf"(?:\+\+\s*({COUNTER})|({COUNTER})\s*\+\+)\s*;")


def one(pattern, text):
    matches = list(re.finditer(pattern, text))
    if len(matches) != 1:
        raise ValueError(f"Attesa una corrispondenza per {pattern}, trovate {len(matches)}")
    return matches[0]


def block(text, start):
    """Estrae il blocco delimitato da graffe, incluse eventuali parti annidate."""
    depth = 0
    for token in re.finditer(r'"(?:\\.|[^"\\])*"|[{}]', text[start:]):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:start + token.start()]
    raise ValueError("Blocco C++ incompleto")


def formula(expr, values):
    # Solo contatori e sottrazioni. Nessun eval sul testo C++.
    terms = re.split(r"\s*-\s*", expr.strip())
    if not all(term in values for term in terms):
        raise ValueError(f"Formula non supportata: {expr}")
    return values[terms[0]] - sum(values[t] for t in terms[1:])


class Counters:
    def __init__(self, source):
        source = re.sub(r'/\*.*?\*/|//[^\n]*', '', source, flags=re.S)
        start = one(r'TEXT\(\s*"camminata"\s*\)\s*\)\s*\)\s*\{', source)
        code = " ".join(block(source, start.end() - 1).split())
        one(r"\bLeg\s*=\s*-1\s*[,;]", code)
        self.initial = {}
        for key in ("Leg", "MzSaltate", "CBlocchi"):
            self.initial[key] = int(one(rf"\b{key}\s*=\s*(\d+)\s*[,;]", code)[1])

        # Ogni etichetta individua il proprio ramo senza vincoli sul movimento.
        self.updates = {}
        for event, label in EVENTS.items():
            marker = one(r'CNote\(\s*FString::Printf\(\s*TEXT\(\s*"' + re.escape(label), code)
            body = block(code, code.rindex("{", 0, marker.start()))
            self.updates[event] = [m[1] or m[2] for m in INCREMENT.finditer(body)]
        writes = re.findall(rf"(?:\+\+|--)\s*{COUNTER}|{COUNTER}\s*(?:\+\+|--|[+\-*/]?=(?!=))", code)
        # Tre azzeramenti e il valore sentinella iniziale di Leg.
        if len(writes) != 4 + sum(map(len, self.updates.values())):
            raise ValueError("Scritture sui contatori non riconosciute")

        stop = one(r"if\s*\(Leg\s*>=\s*Tappe\.Num\(\)\s*\|\|\s*PartitaT\s*>\s*MzLimite\)\s*\{", code)
        finish = block(code, stop.end() - 1)
        one(r'if\s*\(Leg\s*<\s*Tappe\.Num\(\)\)\s*CNote\(TEXT\("' + re.escape(LIMIT) + r'"\)\);', finish)
        report = one(r'TEXT\("' + re.escape(SUMMARY) + r'"\)\s*,\s*(.*?)\)\s*\)\s*;', finish)
        self.args = report[1].split(",")

    def replay(self, events, total=6, limit=False):
        values = {**self.initial, "Tappe.Num()": total}
        for event in events:
            if values["Leg"] >= total:
                raise ValueError("Evento dopo la fine del percorso")
            for name in self.updates[event]:
                values[name] += 1
        if (values["Leg"] < total) != limit:
            raise ValueError("Fine percorso e avviso del limite incoerenti")
        # Ordine della riga FINE: raggiunte, totale, blocchi, saltate, pendenti.
        return tuple(formula(expr, values) for expr in self.args)


class TestContatoriCamminata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / SOURCE).read_text(encoding="utf-8-sig")
        cls.counters = Counters(cls.source)

    def test_arrivi_veri(self):
        self.assertEqual(self.counters.replay("AAAAAA"), (6, 6, 0, 0, 0))

    def test_tappa_saltata(self):
        self.assertEqual(self.counters.replay("AASAAA"), (5, 6, 0, 1, 0))

    def test_limite_globale(self):
        self.assertEqual(self.counters.replay("AAAAA", limit=True), (5, 6, 0, 0, 1))

    def test_blocco_e_arrivo(self):
        self.assertEqual(self.counters.replay("AAAAABA"), (6, 6, 1, 0, 0))

    def test_blocco_e_salto(self):
        self.assertEqual(self.counters.replay("AAAAABS"), (5, 6, 1, 1, 0))

    def test_vecchio_bug_rilevato(self):
        # Ripristina solo in memoria il conteggio di Leg come numero di arrivi.
        first_arg = re.escape(SUMMARY) + r'"\s*\)\s*,\s*'
        old, count = re.subn(r"(" + first_arg + r")Leg\s*-\s*MzSaltate\b", r"\g<1>Leg", self.source)
        self.assertEqual(count, 1)
        wrong = Counters(old).replay("AASAAA")
        self.assertEqual(wrong, (6, 6, 0, 1, 0))
        self.assertNotEqual(wrong, self.counters.replay("AASAAA"))


def check_log(path):
    rows = re.findall(r"^\[\s*[\d.]+s\][ \t]+(.+)$", path.read_text(encoding="utf-8-sig"), re.M)
    text = "\n".join(rows)
    total = int(one(r"(?m)^(\d+) tappe, parto da ", text)[1])
    events = [key for row in rows for key, prefix in EVENTS.items() if row.startswith(prefix)]
    limit = LIMIT in rows
    counters = Counters((ROOT / SOURCE).read_text(encoding="utf-8-sig"))
    result = counters.replay(events, total, limit)
    legacy = r"FINE: tappe raggiunte fino alla (\d+) su (\d+), blocchi (\d+)"
    summary = re.escape(SUMMARY).replace("%d", r"(\d+)")
    end = one(r"(?m)^FINE: .+$", text)[0]
    match = re.fullmatch(legacy, end) or re.fullmatch(summary, end)
    if not match or end != rows[-1]:
        raise ValueError(f"Riepilogo assente o non riconosciuto: {end}")
    reported = tuple(map(int, match.groups()))
    if reported != result[:len(reported)]:
        raise ValueError(f"Riepilogo incoerente con gli eventi: {end}, calcolato {result}")
    print("Log verificato:", SUMMARY % result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--log", type=Path)
    options, rest = parser.parse_known_args()
    ROOT = options.root
    if options.log:
        check_log(options.log)
    unittest.main(argv=[sys.argv[0], *rest])
