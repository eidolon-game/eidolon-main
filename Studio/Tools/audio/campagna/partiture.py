"""Partiture, movimenti di scena e finestre di attenuazione in secondi."""

import numpy as np

import sintesi
from sintesi import (
    SR,
    N,
    at,
    atmosphere,
    drop,
    drum,
    edge,
    effect,
    ensemble,
    export,
    filt,
    landscape,
    norm,
    phrase,
    ramp,
    read,
    rms,
    room,
    setseed,
    space,
    spot,
    strike,
    texture,
    times,
)


def house(d):
    x = read("fucina")
    z = space(d + 1.6)
    for k, s in enumerate([2.68, 3.407, 4.291, 8.35, 9.321, 12.42, 13.234]):
        y = filt(edge(x, 0.013, 0.081), 202, 921)
        at(z, s, y, 8 * (0.78 + 0.19 * np.sin(k * 2)), -0.6)
        at(z, s + 0.021, strike("ferro", 1.31, 0.48), 1.69, -0.5)
    z += room(z, 0.87, 0.014, 2370) * 0.35
    return atmosphere(
        d,
        [(68, 295, 0.6, 0.51), (202, 761, 0.45, 0.79), (927, 3970, 0.11, 0.71)],
        [
            (1.31, "legno", 0.27, 1.31, 1.89),
            (6.48, "sedia", 0.43, 2.1),
            (10.86, "laccio", 0.22, 2.36),
        ],
        0.72,
        [(0.44, 0.4, 2930, 2.03), (5.21, -0.39, 3230, 1.55), (11.3, 0.57, 2670, 1.27)],
        under=z,
    )


def stone(d, rest=False):
    x = read("catacombe")
    bed = norm(filt(x, 46, 418, 2))
    times(12)
    z = (0.45 if rest else 0.84) * bed
    # Usare la pressione del loop originale, lasciando spazio a note e dialoghi.
    if rest:
        return atmosphere(
            d,
            [(83, 387, 0.86, 0.54), (214, 1230, 0.55, 0.72), (1430, 4270, 0.16, 0.48)],
            [(4.31, "ghiaia", -0.36, 0.91), (10.16, "legno", 0.6, 1.24, 0.75)],
            0.87,
            drip=9,
            under=z,
            span=0.43,
        )
    return atmosphere(
        d,
        [(70, 283, 0.71, 0.59), (226, 1086, 0.42, 0.44), (1180, 3840, 0.21, 0.33)],
        [(6.2, "ghiaia", 0.68, 2.17), (13.31, "ghiaia", -0.43, 1.84), (10.66, "onda", -0.58, 0.85)],
        2.58,
        drip=27,
        under=z,
    )


def pressure():
    # M2 music_abyss_catacombs. 4 battute, 80 bpm. Il motivo passa al registro di viola.
    pitches = [38, 41, 40, 45]
    low = []
    pluck = []
    treble = []
    beat = []
    for k, root in enumerate(pitches):
        o = k * 3
        low.append((o, root, 3.29, 0.37))
        treble.append((o + 0.16, root + 19, 2.41, 0.138))
        treble.append((o + 1.54, root + 12, 1.32, 0.154))
        for i, (delta, n, a) in enumerate(
            [
                (0, 0, 0.62),
                (0.752, 12, 0.32),
                (1.134, 7, 0.35),
                (1.893, 0, 0.56),
                (2.259, 7, 0.32),
                (2.644, 12, 0.25),
            ]
        ):
            pluck.append((o + delta, root + n, 0.55, a * 1.6))
        beat.extend([(o, 1.12, 1.59), (o + 0.388, 1.54, 0.41), (o + 1.89, 1.31, 0.92)])
    return ensemble(
        12,
        [("arco", low, -0.12), ("viola", treble, 0.29), ("pizz", pluck, -0.25)],
        1.74,
        True,
        beat,
        [
            (2.6, "cuoio", 0.45, 0.31, 1.55),
            (5.322, "cuoio", -0.44, 0.38, 1.73),
            (10.117, "cuoio", 0.26, 0.42, 1.1),
        ],
    )


def grit():
    # Segnale di prova di ghiaia che scende da una volta. Nessuna specie assegnata.
    z = space(1.48)
    texture(z, 0.043, "ghiaia", -0.15, 0.86, 1.3)
    texture(z, 0.49, "ghiaia", 0.1, 0.71, 0.95)
    at(z, 0.083, strike("roccia", 2.26, 0.19), 0.19, -0.42)
    at(z, 0.278, strike("roccia", 1.674, 0.34), 0.22, 0.09)
    return edge(z.mean(axis=1), 0.006, 0.17)


def blocco_01(out):
    setseed(306)
    piano = edge(read("domestico")[: N(8)], 0.257, 1.754)
    items = [
        ("01_Casa", house(16), -30, True),
        ("02_Saluto", piano, -25, False),
        ("03_Catacombe", stone(18), -28, True),
        ("04_Tensione", pressure(), -23, True),
        ("05_Ghiaia", grit(), -23.7, False),
        ("06_Riparo", stone(16, True), -30.5, True),
        ("07_Cinghia", spot(0.97, [(0.06, "laccio", 0, 1.0, 1.16)]), -25.9, False),
    ]
    E = [
        ("01_Casa", 0, 12, 1, 0.48, 1.57, 0, False),
        ("02_Saluto", 0, 8, -0.4, 0.15, 0.25, 0, False),
        ("03_Catacombe", 10.63, 39.61, 1, 1.6, 2.0, 0, False),
        ("04_Tensione", 21, 33, 1, 0.25, 0.92, 0, False),
        ("05_Ghiaia", 24.45, 25.93, 0, 0.01, 0.03, 0.43, True),
        ("06_Riparo", 37.61, 55, 1, 2.0, 1.4, 0, False),
        ("07_Cinghia", 39.8, 40.77, 0, 0.012, 0.04, -0.2, True),
    ]
    C = [
        (0, "005 - Casa Veyr"),
        (10.63, "001 - Riven al fianco"),
        (21, "001 - Pericolo"),
        (24.45, "Prova di leggibilita"),
        (33, "001 - Ripresa in sicurezza"),
        (37.61, "006 - Riparo"),
        (41, "006 - Scelta A o B"),
    ]
    export(
        out,
        items,
        E,
        55,
        C,
        [
            (0.84, 3.65, 5),
            (5.86, 7.44, 5),
            (12.48, 20.23, 4),
            (24.4, 25.3, 4),
            (33.15, 37.14, 4),
            (41, 52.61, 3),
        ],
    )


def blocco_02(out):
    setseed(3008)
    times(15)
    shelter = atmosphere(
        15,
        [(53, 217, 0.71, 0.36), (294, 973, 0.37, 1.3), (1100, 4970, 0.1, 0.76)],
        [
            (2.86, "ghiaia", -0.51, 1.24),
            (6.37, "legno", 0.45, 1.26, 0.62),
            (12.47, "cuoio", -0.17, 1.4),
        ],
        1.25,
        drip=13,
        under=0.43 * norm(filt(read("catacombe"), 50, 370)),
    )
    common = read("sala")
    new = atmosphere(
        12,
        [(109, 505, 0.84, 0.42), (229, 1130, 0.31, 0.81), (1347, 4580, 0.16, 0.49)],
        [
            (1.74, "legno", -0.66, 1.91, 0.73),
            (4.36, "rame", 0.53, 0.61, 1.44),
            (6.17, "legno", 0.46, 0.96, 1.21),
            (8.25, "cuoio", -0.73, 1.6, 0.9),
            (10.316, "sedia", -0.37, 1.21),
        ],
        1.71,
    )
    common = common + 0.44 * rms(common) * norm(new)
    evening = atmosphere(
        16,
        [(72, 235, 0.73, 0.6), (214, 594, 0.44, 0.47), (751, 2980, 0.11, 0.51)],
        [
            (3.1, "legno", 0.56, 1.25, 1.21),
            (8.56, "cuoio", -0.48, 1.16, 0.83),
            (12.12, "sedia", 0.64, 1.33),
        ],
        0.54,
    )
    score = edge(read("domestico"), 0.24, 1.45)
    # Partire dalla seconda metà del saluto. La risposta di legno si ferma prima della soglia.
    score[: N(3.62)] = 0
    score *= ramp(times(10.75), 3.62, 4.35)[:, None]
    reply = ensemble(
        10.75,
        [
            (
                "corda",
                [
                    (0.02, 52, 1.74, 0.51),
                    (0.77, 59, 1.65, 0.32),
                    (1.54, 67, 1.88, 0.43),
                    (2.31, 64, 1.47, 0.37),
                    (3.1, 60, 1.62, 0.39),
                    (3.93, 55, 1.5, 0.24),
                    (5.15, 53, 1.67, 0.22),
                    (7.78, 48, 1.92, 0.17),
                ],
                -0.26,
            )
        ],
        0.98,
    )
    score += norm(reply) * rms(score) * 0.83
    mats = [
        ("01_Nicchia", shelter, -28, True),
        (
            "02_Soccorso",
            spot(
                1.37,
                [
                    (0.06, "ferro", 0, 0.23, 0.7),
                    (0.2, "cuoio", 0, 0.55),
                    (0.39, "nodo", 0, 0.87, 0.82),
                ],
            ),
            -23,
            False,
        ),
        ("03_Sala", common, -29, True),
        (
            "04_Scudo",
            spot(0.84, [(0.061, "cuoio", 0, 0.72, 0.74), (0.123, "ferro", 0, 0.36, 0.83)]),
            -23,
            False,
        ),
        ("05_Segni", spot(1.07, [(0.044, "carta", 0, 0.71), (0.54, "carta", 0, 0.4)]), -24, False),
        ("06_Casa_Sera", evening, -30, True),
        (
            "07_Legno",
            spot(1.19, [(0.061, "legno", 0, 0.8, 2.4), (0.42, "legno", 0, 0.54, 1.71)]),
            -23,
            False,
        ),
        (
            "08_Spago",
            spot(1.17, [(0.04, "nodo", 0, 0.65, 0.68), (0.47, "legno", 0, 0.24, 1.7)]),
            -23,
            False,
        ),
        ("09_Gioco", score, -24, False),
        (
            "10_Veterano",
            spot(1.28, [(0.065, "sedia", 0, 0.8, 0.82), (0.51, "cuoio", 0, 0.24)]),
            -24,
            False,
        ),
    ]
    E = []

    def add(i, t0, end, volume=0, a=0.01, b=0.034, p=0, probe=True):
        E.append((mats[i - 1][0], t0, end, volume, a, b, p, probe))

    add(1, 0, 10.8, 1, 0.28, 1.1, 0, False)
    add(2, 2.1, 3.47, -2, p=-0.33)
    add(3, 9.7, 21.8, 1, 1.1, 0.94, 0, False)
    add(4, 11.12, 11.96, 0, p=-0.19)
    add(5, 16.3, 17.37, 0, p=0.31)
    add(6, 20.86, 40.86, 1, 0.94, 0.87, 0, False)
    add(7, 22.26, 23.45, -4, p=0.18)
    add(9, 24.2, 34.95, 0, 0.24, 0.63, 0, False)
    add(8, 35.04, 36.21, -4, p=0.12)
    add(3, 40.0, 55.0, 1, 0.86, 0.89, 0, False)
    add(10, 49.29, 50.57, 0, p=-0.44)
    export(
        out,
        mats,
        E,
        55,
        [
            (0, "002 - Riparo"),
            (9.7, "007 - Gilda"),
            (20.86, "003 - Spada"),
            (34, "008 - Aiuto accettato"),
            (40, "004 - Veterani"),
            (49.29, "Uscita del veterano"),
        ],
        [
            (3.61, 8.94, 3),
            (12.2, 15.78, 4),
            (17.51, 20.1, 4),
            (24.4, 28.98, 5),
            (30.29, 34.25, 5),
            (36.5, 39.12, 3),
            (41.1, 48.91, 5),
        ],
    )


def blocco_03(out):
    setseed(490)

    def bed(params, objects, rt, drip=0):
        return atmosphere(12, params, objects, rt, drip=drip)

    # Regno sommerso, sbuffi di aria intrappolata e bolle che si allontanano.
    sea = bed(
        [(55, 183, 0.8, 0.41), (203, 625, 0.5, 0.75), (913, 1750, 0.08, 0.54)],
        [(1.8, "onda", -0.47, 2, 0.75), (5.5, "onda", 0.44, 2.4), (9.05, "onda", 0.04, 2.73)],
        1.9,
        14,
    )
    for k in range(125):
        sec = sintesi.rng.choice([1.13, 4.55, 7.36, 9.3]) + sintesi.rng.random() ** 2 * 1.7
        drop(
            sea,
            sec,
            sintesi.rng.uniform(-0.72, 0.72),
            sintesi.rng.uniform(0.62, 2.84),
            sintesi.rng.uniform(135, 714),
        )
    glass = bed(
        [(124, 403, 0.53, 0.73), (350, 1000, 0.37, 0.52), (1314, 4770, 0.17, 0.36)],
        [
            (1.33, "vetro", -0.63, 1.3, 1.18),
            (3.62, "vetro", 0.3, 1.71, 1.0),
            (7.7, "vetro", -0.16, 2.52, 1.5),
            (8.2, "vetro", 0.18, 1.0, 2.01),
            (10.1, "vetro", 0.56, 1.76, 0.75),
        ],
        2.58,
        5,
    )
    tomb = bed(
        [(48, 171, 0.72, 0.36), (155, 361, 0.42, 0.26), (515, 1783, 0.08, 0.68)],
        [(6.17, "ghiaia", -0.28, 1.8)],
        2.83,
    )
    tomb += (
        norm(
            ensemble(
                12,
                [
                    ("viola", [(0, 43, 6, 0.47), (3.2, 38, 7.5, 0.51), (7.7, 45, 5, 0.3)], 0.1),
                    ("arco", [(2.46, 50, 5.87, 0.24), (8.91, 52, 5.2, 0.23)], -0.21),
                ],
                2.35,
                True,
            )
        )
        * 0.94
    )
    furnace = bed(
        [(46, 222, 0.83, 0.62), (256, 965, 0.59, 1.05), (1750, 4860, 0.26, 0.61)],
        [
            (2.13, "ferro", 0.46, 3.8, 0.72),
            (2.87, "ferro", 0.46, 2.45, 0.716),
            (3.632, "ferro", 0.45, 3.4, 0.74),
            (4.11, "onda", -0.38, 3.45),
            (7.56, "ferro", -0.39, 3.41, 0.63),
            (8.35, "ferro", -0.34, 3.8, 0.717),
            (9.13, "onda", 0.59, 3.45),
        ],
        1.45,
    )
    inverse = bed(
        [(72, 244, 0.54, 0.38), (179, 711, 0.21, 0.65), (864, 1653, 0.18, 0.45)],
        [(4.9, "ferro", 0.24, 0.86, 0.61)],
        2.56,
        4,
    )
    for i, sec in enumerate([1.21, 2.61, 4.21, 6.45, 8.05, 9.16, 10.64]):
        at(
            inverse,
            sec,
            strike("ferro" if i % 2 else "roccia", 0.59 + i * 0.068, 0.91)[::-1],
            2.96,
            (-1) ** i * 0.55,
        )
    mines = bed(
        [(52, 166, 0.61, 0.41), (161, 787, 0.29, 0.49), (965, 3421, 0.09, 0.75)],
        [
            (1.09, "catena", 0.51, 2.2, 0.7),
            (5.21, "ghiaia", -0.63, 3.49),
            (9.71, "ferro", -0.31, 2, 0.76),
        ],
        2.43,
    )
    quiet = bed(
        [(69, 268, 0.51, 0.26), (347, 952, 0.26, 0.48), (1248, 4280, 0.05, 0.31)],
        [(8.3, "ghiaia", 0.61, 0.64)],
        0.46,
    )
    core = bed(
        [(51, 182, 0.76, 0.62), (310, 542, 0.24, 0.28), (811, 2810, 0.136, 0.58)],
        [(6.81, "catena", 0.44, 1.47, 0.74)],
        2.88,
    )
    for k in range(6):
        at(core, k * 1.89 + 0.36, drum(0.81), 3.0, -0.16)
        at(core, k * 1.89 + 0.69, drum(1.35), 1.71, 0.23)
    items = [
        ("01_Catacombe", read("catacombe"), -29, True),
        ("02_Foresta", read("radici"), -26, True),
        ("03_Miniere", mines, -27, True),
        ("04_Sommerso", sea, -27, True),
        ("05_Cristallo", glass, -27, True),
        ("06_Necropoli", tomb, -26, True),
        ("07_Fucine", furnace, -26, True),
        ("08_Inversa", inverse, -27, True),
        ("09_Santuario", quiet, -34, True),
        ("10_Cuore", core, -25, True),
    ]
    for name, key in [
        ("11_Preparazione", "windup"),
        ("12_Carica", "charge"),
        ("13_Impatto", "impact"),
    ]:
        items.append((name, read(key), -20, False))
    E = []
    C = []
    for i in range(10):
        start = i * 7
        E.append(
            (
                items[i][0],
                start,
                start + (7.87 if i != 9 else 7),
                (-2 if i == 2 else 0),
                0.87,
                0.87,
                0,
                False,
            )
        )
        C.append((start, "Piani %02d-%02d - " % (i * 10 + 1, (i + 1) * 10) + items[i][0][3:]))
    for i, s in enumerate([16.47, 16.77, 18.04]):
        name, sound, _, _ = items[10 + i]
        E.append((name, s, s + len(sound) / SR, 0, 0.002, 0.004, 0.22, True))
    C.append((59, "Piano 90 - spazio per la parola"))
    export(out, items, E, 70, sorted(C), [(2.3, 4.6, 3), (58.4, 61.89, 9)])


def blocco_04(out):
    setseed(70304)
    items = []
    items.append(
        (
            "01_Vano",
            landscape(
                14,
                "aria",
                (45, 171, 184, 761, 2700, 0.14),
                [(1.9, "ferro", -0.63, 1.58, 0.73), (7.22, "onda", 0.54, 1.7)],
                2.52,
                11,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "02_Custode",
            phrase(
                15,
                [
                    (
                        "arco",
                        -0.33,
                        0.01,
                        0.75,
                        0.73,
                        "38 38 41 38 33 33 40 38 43 43 41 40 38 38 45 38 37 37 40 37",
                    ),
                    (
                        "corno",
                        0.24,
                        0.15,
                        1.5,
                        0.51,
                        "50+57/2 - 48+55 46+53 43+50/2 - 50+57 53+60 49+56/2 -",
                    ),
                    (
                        "teso",
                        0.36,
                        0.41,
                        0.75,
                        0.22,
                        "62 65 64 69 60 58 57 53 55 58 62 60 57 62 65 64 61 64 69 73",
                    ),
                ],
                [
                    (0.0, 1.0, 0.99),
                    (1.125, 1.0, 0.44),
                    (1.5, 1.11, 0.77),
                    (1.875, 1.22, 0.99),
                    (3.0, 1.22, 0.88),
                    (4.125, 1.22, 0.44),
                    (4.875, 1.11, 0.77),
                    (6.0, 1.11, 0.88),
                    (6.75, 1.0, 0.55),
                    (7.5, 1.22, 0.77),
                    (8.625, 1.22, 0.33),
                    (9.0, 1.0, 0.99),
                    (10.125, 1.0, 0.77),
                    (10.5, 1.11, 0.99),
                    (10.875, 1.22, 0.55),
                    (12.0, 1.22, 0.88),
                    (13.125, 1.22, 0.44),
                    (13.5, 1.0, 0.66),
                    (14.25, 1.22, 0.55),
                    (14.625, 1.0, 0.33),
                ],
                [],
                2.2,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "03_Avviso_catena",
            effect(
                "oggetto",
                1.27,
                [(0.06, "catena", 0, 0.76, 0.61), (0.51, "ferro", 0, 0.48, 1.38)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "04_Avviso_alzata",
            effect(
                "vento",
                1.54,
                [(0.025, "roccia", 0, 0.35, 0.72), (0.61, "catena", 0, 0.48, 1.13)],
                0.68,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "05_Avviso_radiale",
            effect(
                "cuore", 1.63, [(0.08, "rame", 0, 0.67, 0.67), (0.39, "rame", 0, 0.35, 0.91)], 1.31
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "06_Cardine",
            effect(
                "oggetto",
                1.7,
                [
                    (0.03, "sedia", 0, 0.77, 0.53),
                    (0.689, "ferro", 0, 0.43, 0.57),
                    (0.761, "cuoio", 0, 0.63, 0.74),
                ],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "07_Studio",
            landscape(
                12,
                "aria",
                (73, 272, 264, 876, 3860, 0.12),
                [(3.6, "legno", 0.43, 1.31, 0.84)],
                0.92,
                0,
                [],
                "",
            ),
            -31,
            True,
        )
    )
    items.append(
        (
            "08_Sigillo_Egida",
            effect(
                "oggetto",
                1.44,
                [(0.045, "legno", 0, 0.64, 1.13), (0.082, "rame", 0, 0.49, 1.17)],
                1.0,
            ),
            -22,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Vano", 0, 25.8, 0, 0.45, 0.67, 0, False),
            ("02_Custode", 3.2, 18.2, 0, 0.45, 0.67, 0, False),
            ("03_Avviso_catena", 4.76, 6.03, 0, 0.011, 0.035, -0.3, True),
            ("04_Avviso_alzata", 9.31, 10.85, 0, 0.011, 0.035, 0.19, True),
            ("05_Avviso_radiale", 14.2, 15.83, 0, 0.011, 0.035, 0, True),
            ("06_Cardine", 20.64, 22.34, 0, 0.011, 0.035, -0.17, True),
            ("07_Studio", 25, 41, 0, 0.45, 0.67, 0, False),
            ("08_Sigillo_Egida", 28.63, 30.07, 0, 0.011, 0.035, 0, True),
        ],
        41,
        [
            (0, "4.2 - Arena"),
            (3.2, "4.2 - Scontro"),
            (19, "4.2 - Porta bloccata"),
            (25, "4.3 - Aldren"),
            (34, "4.3 - Ultima domanda"),
        ],
        [
            (4.69, 5.75, 6),
            (9.27, 10.57, 6),
            (14.16, 15.59, 6),
            (21.97, 24.6, 4),
            (25.8, 28.22, 3),
            (30.21, 40.0, 4),
        ],
    )


def blocco_05(out):
    setseed(70305)
    items = []
    items.append(
        (
            "01_Pianura",
            landscape(
                14,
                "foglie",
                (89, 488, 508, 1725, 5960, 0.23),
                [(5.73, "onda", -0.66, 1.6)],
                1.3,
                0,
                [(2.51, 0.64, 2170, 2.1), (8.03, -0.57, 2810, 1.44)],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "02_Orizzonte",
            phrase(
                8.9,
                [
                    ("fiato", 0.22, 0.13, 0.71, 0.67, "62 65 64/2 - 69/2 - 67 64 62/3"),
                    ("viola", -0.24, 0, 2.12, 0.51, "50+57 53+60 48+55 50+57"),
                    ("arpa", -0.06, 0.24, 0.71, 0.54, "50 57 62 53 60 65 48 55 64 50 57 62"),
                ],
                [],
                [],
                2.23,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "03_Erba_piegata",
            landscape(
                10,
                "foglie",
                (63, 320, 308, 1056, 4180, 0.2),
                [(1.81, "onda", 0.5, 2.47), (6.48, "ghiaia", -0.48, 1.72)],
                0.85,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "04_Caccia",
            phrase(
                8.7,
                [
                    ("arco", -0.15, 0, 0.72, 0.69, "38 38 41 36 36 40 34 34 41 33 33 40"),
                    ("corno", 0.24, 0.39, 1.44, 0.36, "50/2 - 48/2 - 45/2 -"),
                ],
                [
                    (0.0, 0.82, 0.99),
                    (0.72, 1.0004, 0.66),
                    (1.8, 1.0004, 0.77),
                    (2.16, 0.82, 0.88),
                    (2.88, 1.0004, 0.55),
                    (3.96, 1.0004, 0.33),
                    (4.32, 0.82, 0.99),
                    (5.76, 0.9102, 0.55),
                    (6.84, 0.9102, 0.77),
                    (7.2, 1.0004, 0.99),
                    (7.92, 0.9102, 0.55),
                ],
                [],
                1.61,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "05_Appoggio",
            effect(
                "massa", 1.89, [(0.16, "ghiaia", 0, 0.68), (0.44, "roccia", 0, 0.74, 0.67)], 0.82
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "06_Gabbia",
            effect(
                "oggetto",
                1.32,
                [(0.04, "catena", 0, 0.53, 0.9), (0.54, "sgancio", 0, 0.86, 1.33)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "07_Brace",
            landscape(
                15.9,
                "fuoco",
                (73, 272, 264, 876, 3860, 0.12),
                [(8.46, "sedia", -0.44, 1.26)],
                0.73,
                0,
                [],
                "",
            ),
            -30.6,
            True,
        )
    )
    items.append(
        (
            "08_Intervallo",
            phrase(
                5.88,
                [
                    ("pizz", -0.22, 0.18, 0.78, 0.45, "50 57 - 53 52 - 45"),
                    ("viola", 0.25, 0, 1.56, 0.36, "62 - 60 57"),
                ],
                [],
                [],
                1.61,
                False,
            ),
            -27,
            False,
        )
    )
    items.append(
        (
            "09_Nomi",
            effect("oggetto", 1.29, [(0.08, "carta", 0, 0.61), (0.59, "carta", 0, 0.74)], 1.0),
            -22,
            False,
        )
    )
    items.append(
        (
            "10_Consegna",
            effect(
                "oggetto",
                1.07,
                [(0.02, "cuoio", 0, 0.79, 0.78), (0.33, "laccio", 0, 0.47, 0.86)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "11_Bastione",
            landscape(
                9,
                "aria",
                (87, 386, 352, 1720, 3860, 0.14),
                [(3.7, "onda", -0.42, 1.78)],
                1.48,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "12_Sigillo_Orizzonte",
            effect(
                "oggetto",
                1.93,
                [
                    (0.07, "rame", 0, 0.47, 1.17),
                    (0.397, "rame", 0, 0.42, 1.75),
                    (0.489, "cuoio", 0, 0.47, 0.91),
                ],
                1.0,
            ),
            -22,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Pianura", 0, 14, 0, 0.45, 0.67, 0, False),
            ("01_Pianura", 37, 51, 0, 0.45, 0.67, 0, False),
            ("02_Orizzonte", 0.8, 9.7, 0, 0.45, 0.67, 0, False),
            ("03_Erba_piegata", 12.9, 22.9, 0, 0.45, 0.67, 0, False),
            ("04_Caccia", 10, 18.7, 0, 0.45, 0.67, 0, False),
            ("05_Appoggio", 12.67, 14.56, 0, 0.011, 0.035, -0.25, True),
            ("06_Gabbia", 19.66, 20.98, 0, 0.011, 0.035, 0.34, True),
            ("07_Brace", 22, 37.9, 0, 0.45, 0.67, 0, False),
            ("08_Intervallo", 26, 31.88, 0, 0.45, 0.67, 0, False),
            ("09_Nomi", 29.41, 30.7, 0, 0.011, 0.035, 0.22, True),
            ("10_Consegna", 35.34, 36.41, 3, 0.011, 0.035, 0, True),
            ("11_Bastione", 43, 52, 0, 0.45, 0.67, 0, False),
            ("12_Sigillo_Orizzonte", 46.29, 48.22, 0, 0.011, 0.035, 0, True),
        ],
        52,
        [
            (0, "5.1 - Primo orizzonte"),
            (10, "5.2 - Gigante"),
            (18.5, "5.2 - Cattura"),
            (22, "6.1 - Edran"),
            (28, "6.2 - Nomi"),
            (32, "6.3 - Congedo"),
            (37, "7.1 - Cento"),
            (43, "7.2 - Lucien"),
        ],
        [
            (2.8, 6.52, 6),
            (12.62, 13.89, 7),
            (23, 25.9, 4),
            (27.3, 29.0, 6),
            (29.35, 30.7, 2),
            (32.4, 34.8, 4),
            (38, 41.55, 3),
            (43.24, 46.13, 5),
            (48.15, 51.58, 4),
        ],
    )


def blocco_06(out):
    setseed(70306)
    items = []
    items.append(
        (
            "01_Crocevia",
            landscape(
                13,
                "piazza",
                (64, 295, 312, 971, 4700, 0.16),
                [(3.12, "legno", 0.42, 1.64), (6.34, "cuoio", 0.57, 1.11)],
                0.78,
                0,
                [(7.6, -0.54, 3060, 1.3)],
                "",
            ),
            -31,
            True,
        )
    )
    items.append(
        (
            "02_Finimenti",
            effect(
                "oggetto",
                1.73,
                [
                    (0.04, "laccio", 0, 0.49, 1.12),
                    (0.63, "legno", 0, 0.41, 0.77),
                    (0.82, "rame", 0, 0.11, 1.53),
                ],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "03_Valdris",
            phrase(
                6.31,
                [
                    ("fiato", 0.13, 0.06, 0.75, 0.66, "62 65 64 69/2 - 67 64 62"),
                    (
                        "corda",
                        -0.28,
                        0,
                        0.375,
                        0.41,
                        "50 57 62 57 53 60 65 60 48 55 60 55 50 57 62 -",
                    ),
                ],
                [],
                [(0.92, "ferro", -0.53, 0.14, 0.83), (3.16, "ferro", -0.54, 0.12, 0.87)],
                0.88,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "04_Ignareth",
            phrase(
                6.31,
                [
                    ("corno", 0.13, 0.06, 0.75, 0.66, "50 53 50 56/2 - 57 53 50"),
                    (
                        "pizz",
                        -0.28,
                        0,
                        0.375,
                        0.41,
                        "38 45 50 38 41 48 53 41 44 51 56 44 45 52 57 45",
                    ),
                ],
                [
                    (0.0, 1.44, 0.77),
                    (1.125, 1.44, 0.44),
                    (2.25, 1.44, 0.77),
                    (3.0, 1.7568, 0.66),
                    (4.125, 1.7568, 0.44),
                    (5.25, 1.7568, 0.55),
                ],
                [
                    (0.07, "ferro", -0.22, 0.38, 0.82),
                    (0.85, "rame", 0.28, 0.27, 0.87),
                    (2.31, "ferro", -0.17, 0.36, 1.22),
                    (4.19, "ferro", 0.3, 0.44, 0.61),
                ],
                1.41,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "05_Thalassar",
            phrase(
                6.31,
                [
                    ("viola", 0.13, 0.06, 0.75, 0.66, "62/2 - 69 67 64/2 - 67 69"),
                    (
                        "arpa",
                        -0.28,
                        0,
                        0.375,
                        0.41,
                        "38 45 53 57 40 47 55 59 41 48 57 60 43 50 59 62",
                    ),
                ],
                [],
                [(2.91, "onda", -0.43, 0.31, 0.8)],
                2.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "06_Nordheim",
            phrase(
                6.31,
                [
                    ("vetro", 0.13, 0.06, 0.75, 0.66, "74/2 - - 69 72/2 - - 65"),
                    ("viola", -0.28, 0, 0.375, 0.41, "50/5 - - - - - 45/4 - - - 48/5 - - - - -"),
                ],
                [],
                [],
                2.76,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "07_Solkar",
            phrase(
                6.31,
                [
                    ("ancia", 0.13, 0.06, 0.75, 0.66, "57 58 61/2 - 64 65 61 57"),
                    (
                        "corda",
                        -0.28,
                        0,
                        0.375,
                        0.41,
                        "45 52 - 57 46 - 53 58 45 52 - 61 52 49 46 45",
                    ),
                ],
                [
                    (0.0, 1.44, 0.99),
                    (1.125, 1.44, 0.55),
                    (1.5, 1.5984, 0.33),
                    (2.625, 1.5984, 0.66),
                    (3.0, 1.7568, 0.77),
                    (4.125, 1.7568, 0.44),
                    (4.5, 1.44, 0.33),
                    (5.25, 1.7568, 0.66),
                    (5.625, 1.44, 0.44),
                ],
                [(0.36, "cuoio", -0.42, 0.36, 1.43), (2.63, "cuoio", 0.36, 0.41, 1.07)],
                0.56,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "08_Elyndor",
            phrase(
                6.31,
                [
                    ("arpa", 0.13, 0.06, 0.75, 0.66, "67 71 69 64 62/2 - 64 67"),
                    ("fiato", -0.28, 0, 0.375, 0.41, "55/4 - - - 59/4 - - - 57/4 - - - 52/4 - - -"),
                ],
                [],
                [(1.56, "legno", 0.3, 0.11, 1.54), (3.06, "legno", -0.3, 0.12, 1.23)],
                1.13,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "09_Aureth",
            phrase(
                6.31,
                [
                    ("corno", 0.13, 0.06, 0.75, 0.66, "50+57 50 53+60 53 52+59 52 45+52/2 -"),
                    (
                        "arco",
                        -0.28,
                        0,
                        0.375,
                        0.41,
                        "38 45 38 45 41 48 41 48 40 47 40 47 33 40 33 40",
                    ),
                ],
                [
                    (0.0, 1.44, 0.77),
                    (1.125, 1.44, 0.44),
                    (2.25, 1.44, 0.77),
                    (3.0, 1.7568, 0.66),
                    (4.125, 1.7568, 0.44),
                    (5.25, 1.7568, 0.55),
                ],
                [],
                1.91,
                False,
            ),
            -23,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Crocevia", 0, 49, 0, 0.45, 0.67, 0, False),
            ("02_Finimenti", 1.31, 3.04, 0, 0.011, 0.035, 0.32, True),
            ("03_Valdris", 4.0, 10.31, 0, 0.08, 0.44, 0, False),
            ("04_Ignareth", 10.32, 16.63, 0, 0.08, 0.44, 0, False),
            ("05_Thalassar", 16.64, 22.95, 0, 0.08, 0.44, 0, False),
            ("06_Nordheim", 22.96, 29.27, 0, 0.08, 0.44, 0, False),
            ("07_Solkar", 29.28, 35.59, 0, 0.08, 0.44, 0, False),
            ("08_Elyndor", 35.6, 41.91, 0, 0.08, 0.44, 0, False),
            ("09_Aureth", 41.92, 48.23, 0, 0.08, 0.44, 0, False),
        ],
        49,
        [
            (0, "8.1 - Convoglio"),
            (4.0, "8.2 - Valdris"),
            (10.32, "8.2 - Ignareth"),
            (16.64, "8.2 - Thalassar"),
            (22.96, "8.2 - Nordheim"),
            (29.28, "8.2 - Solkar"),
            (35.6, "8.2 - Elyndor"),
            (41.92, "8.2 - Aureth"),
        ],
        [(2.34, 3.8, 4)],
    )


def blocco_07(out):
    setseed(70307)
    items = []
    items.append(
        (
            "01_Mura",
            landscape(
                11,
                "aria",
                (63, 320, 308, 1056, 4180, 0.2),
                [(2.73, "ghiaia", -0.51, 2.4), (7.13, "roccia", 0.46, 2.73, 0.72)],
                1.58,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "02_Richiamo",
            effect(
                "oggetto",
                3.8,
                [(0.03, "campana", 0, 0.49, 1.28), (0.78, "campana", 0, 0.42, 1.31)],
                1.0,
            ),
            -21,
            False,
        )
    )
    items.append(
        (
            "03_Titano",
            phrase(
                11.38,
                [
                    ("corno", -0.21, 0, 1.28, 0.6, "38+45/2 - 36+43/2 - 34+41 34+41 33 33 33"),
                    (
                        "teso",
                        0.36,
                        0.18,
                        0.64,
                        0.31,
                        "50 50 50 50 48 48 48 48 46 46 53 53 45 45 52 52 57",
                    ),
                ],
                [
                    (0.0, 0.82, 0.99),
                    (2.56, 1.0004, 0.88),
                    (5.12, 0.9102, 0.99),
                    (6.4, 1.0004, 0.77),
                    (7.68, 0.82, 0.99),
                    (8.64, 0.82, 0.55),
                    (9.6, 0.82, 0.77),
                    (9.92, 0.9102, 0.99),
                    (10.56, 0.82, 0.55),
                ],
                [],
                1.61,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "04_Terreno",
            effect(
                "massa",
                2.71,
                [
                    (0.19, "roccia", 0, 0.74, 0.72),
                    (0.63, "ghiaia", 0, 0.51, 0.77),
                    (0.91, "onda", 0, 0.26),
                ],
                0.61,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "05_Distacco",
            effect(
                "massa",
                1.78,
                [
                    (0.15, "ghiaia", 0, 0.74),
                    (0.61, "roccia", 0, 0.93, 1.22),
                    (0.69, "cuoio", 0, 0.76),
                ],
                1.16,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "06_Presa",
            effect(
                "oggetto", 1.47, [(0.064, "sgancio", 0, 0.41, 0.81), (0.45, "catena", 0, 0.52)], 1.0
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "07_Travi",
            effect(
                "oggetto",
                1.64,
                [(0.05, "legno", 0, 0.67, 0.67), (0.81, "legno", 0, 0.47, 0.87)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "08_Vento_identico",
            landscape(9, "foglie", (89, 488, 508, 1725, 5960, 0.23), [], 0.93, 0, [], ""),
            -28,
            True,
        )
    )
    items.append(
        (
            "09_Vareth",
            phrase(
                7.63,
                [
                    ("corda", 0.19, 0.1, 0.765, 0.68, "62 65 64 - - 62 65 - -"),
                    ("viola", -0.24, 0, 1.53, 0.39, "50+57 53+60 - 48+55 -"),
                ],
                [],
                [],
                2.76,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "10_Pietre",
            effect(
                "oggetto",
                1.3,
                [(0.043, "ghiaia", 0, 0.75, 1.5), (0.54, "legno", 0, 0.19, 0.57)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "11_Tenda",
            landscape(
                7.2,
                "aria",
                (73, 272, 264, 876, 3860, 0.12),
                [(2.24, "onda", -0.61, 0.78)],
                0.59,
                0,
                [],
                "",
            ),
            -32,
            True,
        )
    )
    items.append(
        (
            "12_Assenza",
            effect(
                "oggetto",
                1.63,
                [(0.07, "carta", 0, 0.47), (0.47, "carta", 0, 0.31), (0.91, "cuoio", 0, 0.17)],
                1.0,
            ),
            -22,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Mura", 0, 21.5, 0, 0.45, 0.67, 0, False),
            ("02_Richiamo", 0.35, 4.15, 0, 0.011, 0.035, 0, True),
            ("03_Titano", 1.8, 13.18, 0, 0.45, 0.67, 0, False),
            ("04_Terreno", 4.68, 7.39, 0, 0.011, 0.035, -0.16, True),
            ("05_Distacco", 8.4, 10.18, 0, 0.011, 0.035, 0.31, True),
            ("06_Presa", 12.22, 13.69, 0, 0.011, 0.035, 0, True),
            ("07_Travi", 15.17, 16.81, 0, 0.011, 0.035, -0.37, True),
            ("08_Vento_identico", 21, 30, 0, 0.45, 0.67, 0, False),
            ("08_Vento_identico", 36, 45, 0, 0.45, 0.67, 0, False),
            ("09_Vareth", 21, 28.63, 0, 0.45, 0.67, 0, False),
            ("10_Pietre", 24.64, 25.94, 0, 0.011, 0.035, -0.52, True),
            ("11_Tenda", 29.6, 36.8, 0, 0.45, 0.67, 0, False),
            ("12_Assenza", 32.3, 33.93, 0, 0.011, 0.035, 0, True),
        ],
        45,
        [
            (0, "9.1 - Convocazione"),
            (8, "9.1 - Giganti emergenti"),
            (14, "9.2 - Campo"),
            (21, "10.1 - Scorta"),
            (30, "10.2 - Registro"),
            (36, "10.3 - Stessa prospettiva"),
        ],
        [
            (0.3, 2.88, 5),
            (4.59, 6.61, 6),
            (8.38, 9.83, 6),
            (12.21, 13.21, 5),
            (16.93, 19.86, 3),
            (24.58, 25.89, 6),
            (26.1, 29, 6),
            (33.94, 35.6, 4),
            (39, 44, 4),
        ],
    )


def blocco_08(out):
    setseed(70308)
    items = []
    items.append(
        (
            "01_Quota",
            landscape(
                14,
                "aria",
                (72, 322, 368, 1750, 5990, 0.31),
                [(1.18, "vetro", -0.38, 0.79, 1.3), (2.12, "vetro", -0.41, 0.61, 1.25)],
                1.96,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "02_Strappo",
            effect("frattura", 3.83, [(0.05, "ghiaia", 0, 0.21), (0.39, "onda", 0, 0.44)], 0.81),
            -21,
            False,
        )
    )
    items.append(
        ("03_Caduta", effect("massa", 1.95, [(0.19, "ghiaia", 0, 0.36)], 0.58), -22, False)
    )
    items.append(
        (
            "04_Verbale",
            effect("oggetto", 1.08, [(0.12, "carta", 0, 0.31), (0.26, "cuoio", 0, 0.17)], 1.0),
            -22,
            False,
        )
    )
    items.append(
        (
            "05_Archivio_verde",
            landscape(
                14,
                "foglie",
                (73, 272, 264, 876, 3860, 0.12),
                [(2.92, "legno", 0.31, 0.84, 1.29)],
                1.23,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "06_Nomi",
            phrase(
                6.37,
                [
                    ("arpa", -0.17, 0.04, 0.79, 0.69, "67 71 69 64 62 64 67"),
                    ("fiato", 0.34, 0.4, 1.6, 0.38, "55/2 - 52/2 -"),
                ],
                [],
                [],
                1.61,
                False,
            ),
            -25,
            False,
        )
    )
    items.append(
        (
            "07_Cronache",
            effect(
                "oggetto",
                1.84,
                [(0.03, "carta", 0, 0.45), (0.74, "carta", 0, 0.31), (0.98, "legno", 0, 0.11, 2.1)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "08_Riservato",
            landscape(
                14.2,
                "aria",
                (64, 233, 260, 516, 2980, 0.099),
                [(6.76, "cuoio", 0.68, 1.93, 0.77)],
                1.95,
                0,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        (
            "09_Chiavistello",
            effect("oggetto", 0.91, [(0.031, "sgancio", 0, 0.41, 0.83)], 1.0),
            -22,
            False,
        )
    )
    items.append(
        (
            "10_Volti",
            phrase(
                6.79,
                [
                    ("corno", 0.14, 0.1, 1.51, 0.49, "50+57 53+60 52+59 45+52"),
                    ("arco", -0.33, 0.41, 0.751, 0.42, "38 45 41 48 40 47 33/2 -"),
                ],
                [],
                [],
                1.61,
                False,
            ),
            -25,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Quota", 0, 14, 0, 0.45, 0.67, 0, False),
            ("02_Strappo", 3.04, 6.87, 0, 0.011, 0.035, 0, True),
            ("03_Caduta", 6.9, 8.85, 0, 0.011, 0.035, 0, True),
            ("04_Verbale", 11.77, 12.85, 0, 0.011, 0.035, 0, True),
            ("05_Archivio_verde", 13.6, 27.6, 0, 0.45, 0.67, 0, False),
            ("06_Nomi", 14.21, 20.58, 0, 0.45, 0.67, 0, False),
            ("07_Cronache", 23.52, 25.36, 0, 0.011, 0.035, 0, True),
            ("08_Riservato", 26.8, 41.0, 0, 0.45, 0.67, 0, False),
            ("09_Chiavistello", 29.14, 30.05, 0, 0.011, 0.035, 0.34, True),
            ("10_Volti", 34.21, 41.0, 0, 0.45, 0.67, 0, False),
        ],
        41,
        [
            (0, "11.1 - Osservatorio"),
            (9, "11.2 - Rientro"),
            (14, "12.1 - Elyndor"),
            (21, "12.2 - Cronache"),
            (27, "13.1 - Aureth"),
            (33, "13.2 - Ritratti"),
        ],
        [
            (0.15, 2.76, 3),
            (9.61, 11.38, 4),
            (15, 19.94, 5),
            (21, 23.22, 5),
            (30.39, 32.89, 4),
            (34.96, 39.46, 6),
        ],
    )


def blocco_09(out):
    setseed(70309)
    items = []
    items.append(
        (
            "01_Testimoni",
            landscape(
                7,
                "aria",
                (73, 272, 264, 876, 3860, 0.12),
                [(2.34, "cuoio", -0.41, 1.71, 0.89)],
                1.26,
                0,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        (
            "02_Prova",
            effect(
                "oggetto", 1.37, [(0.09, "carta", 0, 0.42), (0.58, "legno", 0, 0.21, 0.76)], 1.0
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "03_Sette",
            phrase(
                8.29,
                [
                    (
                        "arco",
                        -0.33,
                        0.01,
                        0.51,
                        0.5,
                        "38 45 50 53 40 47 52 55 41 48 53 57 43 50 55 59",
                    ),
                    ("corno", 0.24, 0.15, 1.02, 0.37, "50/2 - 52/2 - 53/2 - 55/2 -"),
                    ("arpa", 0.13, 0.53, 1.02, 0.47, "65 64 67 65 69 67 71"),
                ],
                [],
                [(1.05, "ferro", -0.4, 0.26, 0.81), (4.1, "ferro", 0.3, 0.19, 1.12)],
                2.31,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "04_Contenimento",
            landscape(
                6.99,
                "aria",
                (45, 171, 184, 761, 2700, 0.14),
                [(1.36, "onda", -0.43, 1.89)],
                2.1,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "05_Anomalia_Cuore",
            effect(
                "cuore", 2.39, [(0.07, "ferro", 0, 0.28, 0.49), (0.41, "rame", 0, 0.29, 0.58)], 0.87
            ),
            -20,
            False,
        )
    )
    items.append(
        (
            "06_Resistenza",
            phrase(
                5.84,
                [
                    ("viola", 0.12, 0.1, 0.79, 0.64, "50 53 52 - 57/2 -"),
                    ("arpa", -0.36, 0.09, 1.58, 0.41, "38 40 -"),
                ],
                [],
                [],
                1.61,
                False,
            ),
            -25,
            False,
        )
    )
    items.append(
        (
            "07_Frutta",
            landscape(
                7.36,
                "piazza",
                (89, 488, 508, 1725, 5960, 0.23),
                [(1.45, "legno", 0.72, 1.31, 1.17)],
                0.81,
                0,
                [(2.92, -0.55, 3470, 1.24)],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "08_Frutto",
            effect(
                "tessuto",
                0.84,
                [(0.02, "legno", 0, 0.26, 2.14), (0.21, "cuoio", 0, 0.28, 2.26)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "09_Registro",
            effect(
                "oggetto", 1.47, [(0.047, "cuoio", 0, 0.41, 0.91), (0.38, "carta", 0, 0.28)], 1.0
            ),
            -22,
            False,
        )
    )
    items.append(
        ("10_Rievocazione", effect("massa", 1.65, [(0.24, "ghiaia", 0, 0.41)], 0.64), -22.2, False)
    )
    items.append(
        (
            "11_Coperte",
            landscape(
                9.29,
                "aria",
                (73, 272, 264, 876, 3860, 0.12),
                [(6.73, "sedia", -0.37, 0.71)],
                0.47,
                0,
                [],
                "",
            ),
            -32,
            True,
        )
    )
    items.append(
        ("12_Intimita", edge(read("domestico")[N(4.75) : N(10.5)], 0.18, 0.87), -26, False)
    )
    items.append(
        ("13_Coperta", effect("tessuto", 1.38, [(0.33, "cuoio", 0, 0.05, 0.79)], 1.0), -25, False)
    )
    export(
        out,
        items,
        [
            ("01_Testimoni", 0, 7, 0, 0.45, 0.67, 0, False),
            ("01_Testimoni", 20, 27, 0, 0.45, 0.67, 0, False),
            ("01_Testimoni", 33, 40, 0, 0.45, 0.67, 0, False),
            ("02_Prova", 1.33, 2.7, 0, 0.011, 0.035, 0, True),
            ("03_Sette", 6, 14.29, 0, 0.45, 0.67, 0, False),
            ("04_Contenimento", 13.72, 20.71, 0, 0.45, 0.67, 0, False),
            ("05_Anomalia_Cuore", 15.17, 17.56, 0, 0.011, 0.035, 0, True),
            ("06_Resistenza", 20.06, 25.9, 0, 0.45, 0.67, 0, False),
            ("07_Frutta", 26, 33.36, 0, 0.45, 0.67, 0, False),
            ("08_Frutto", 30.41, 31.25, 0, 0.011, 0.035, 0.27, True),
            ("09_Registro", 34.17, 35.64, 0, 0.011, 0.035, 0, True),
            ("10_Rievocazione", 36.29, 37.94, 0, 0.011, 0.035, 0, True),
            ("11_Coperte", 39.71, 49.0, 0, 0.45, 0.67, 0, False),
            ("12_Intimita", 40.02, 45.77, 0, 0.45, 0.67, 0, False),
            ("13_Coperta", 46.11, 47.49, 0, 0.011, 0.035, 0, True),
        ],
        49,
        [
            (0, "14.1 - Testimonianza"),
            (6, "14.2 - Furto"),
            (14, "15.1 - Camera"),
            (20, "15.2 - Eidolon"),
            (26, "16.1 - Mercato"),
            (33, "16.2 - Registri"),
            (40, "16.3 - Racconto"),
        ],
        [
            (2.84, 5.64, 5),
            (7, 12.83, 6),
            (17.65, 19.77, 3),
            (20.51, 25.44, 6),
            (26.53, 30.11, 4),
            (38, 39.99, 3),
            (41.97, 45.83, 6),
        ],
    )


def blocco_10(out):
    setseed(70310)
    items = []
    items.append(
        (
            "01_Compagni",
            phrase(
                13.7,
                [("arco", -0.35, 0, 1.5, 0.51, "38 45 41 48 40 47 45/2 - 38")],
                [],
                [],
                1.61,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "02_Risposta_alta",
            phrase(
                11.86,
                [("fiato", 0.34, 0.73, 0.75, 0.51, "69 72 71/2 - 65 64 62/2 - 64 65 69 67 65 64")],
                [],
                [],
                1.61,
                False,
            ),
            -29,
            False,
        )
    )
    items.append(
        (
            "03_Risposta_media",
            phrase(
                7.86,
                [("corda", 0.19, 0.47, 0.51, 0.44, "50 57 62 53 60 65 52 59 64 57 64 69 60 57")],
                [],
                [],
                1.61,
                False,
            ),
            -30,
            False,
        )
    )
    items.append(
        (
            "04_Fuori_tenda",
            landscape(
                17,
                "fuoco",
                (63, 320, 308, 1056, 4180, 0.2),
                [(2.4, "legno", 0.53, 1.14), (12.48, "cuoio", -0.57, 0.74)],
                0.87,
                0,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        ("05_Cintura", effect("oggetto", 1.24, [(0.06, "laccio", 0, 0.38, 0.97)], 1.0), -22, False)
    )
    items.append(
        (
            "06_Mappa",
            effect(
                "oggetto", 1.26, [(0.07, "carta", 0, 0.19), (0.54, "legno", 0, 0.21, 1.76)], 1.0
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "07_Aria_alta",
            landscape(
                8,
                "aria",
                (89, 488, 508, 1725, 5960, 0.23),
                [(1.2, "onda", -0.66, 1.87)],
                2.52,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        ("08_Discesa", effect("frattura", 3.54, [(0.46, "onda", 0, 0.36)], 0.64), -22, False)
    )
    items.append(
        (
            "09_Divisione",
            phrase(
                7.1,
                [
                    ("arco", -0.22, 0.02, 1.7, 0.58, "38 - - -"),
                    ("corda", 0.21, 1.83, 0.81, 0.62, "50 57 53 52"),
                    ("arpa", 0.18, 4.2, 0.39, 0.45, "62 69 65 64 69 74"),
                ],
                [(0, 0.74, 0.88), (1.83, 1.08, 0.68), (2.64, 1.34, 0.41)],
                [],
                1.61,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "10_Riemersione",
            landscape(
                14.35,
                "foglie",
                (63, 320, 308, 1056, 4180, 0.2),
                [(2.04, "onda", 0.59, 1.43), (4.16, "ghiaia", -0.43, 1.65)],
                1.35,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "11_Pietrisco",
            effect("oggetto", 1.27, [(0.045, "ghiaia", 0, 0.61, 1.5)], 1.0),
            -22,
            False,
        )
    )
    items.append(
        (
            "12_Riconoscere",
            phrase(
                5.9,
                [
                    ("corda", 0.2, 0.1, 0.765, 0.52, "62 65 64 - - 62 -"),
                    ("viola", -0.24, 0, 1.53, 0.39, "50+57 53+60 -"),
                ],
                [],
                [],
                1.61,
                False,
            ),
            -25,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Compagni", 0, 13.7, 0, 0.45, 0.67, 0, False),
            ("02_Risposta_alta", 0, 11.86, 0, 0.45, 0.67, 0, False),
            ("03_Risposta_media", 0, 7.86, 0, 0.45, 0.67, 0, False),
            ("04_Fuori_tenda", 7.4, 24.4, 0, 0.45, 0.67, 0, False),
            ("05_Cintura", 14.42, 15.66, 0, 0.011, 0.035, -0.21, True),
            ("06_Mappa", 19.66, 20.92, 0, 0.011, 0.035, 0.32, True),
            ("07_Aria_alta", 23.9, 31.9, 0, 0.45, 0.67, 0, False),
            ("08_Discesa", 25.3, 28.84, 0, 0.011, 0.035, 0, True),
            ("09_Divisione", 31, 38.1, 0, 0.45, 0.67, 0, False),
            ("10_Riemersione", 37.65, 52.0, 0, 0.45, 0.67, 0, False),
            ("11_Pietrisco", 44.3, 45.57, 0, 0.011, 0.035, -0.41, True),
            ("12_Riconoscere", 46.1, 52.0, 0, 0.45, 0.67, 0, False),
        ],
        52,
        [
            (0, "17.1 - Assemblea"),
            (8, "17.2 - Campo"),
            (14, "17.3 - Riven presente"),
            (19, "17.4 - Tavolo"),
            (24, "18.1 - Discesa pacifica"),
            (31, "18.2 - Ciclo"),
            (38, "19.1 - Frammenti"),
            (44, "19.2 - Riconoscimento"),
        ],
        [
            (0.18, 6.84, 7),
            (8.2, 12.7, 6),
            (15.8, 18.6, 4),
            (20.99, 23.34, 4),
            (29.1, 30.81, 5),
            (31.94, 36.98, 6),
            (46.65, 51.57, 6),
        ],
    )


def blocco_11(out):
    setseed(70311)
    items = []
    items.append(
        (
            "01_Attraversamento",
            effect(
                "frattura", 3.8, [(0.05, "onda", 0, 0.19), (0.95, "vetro", 0, 0.17, 0.62)], 0.59
            ),
            -24,
            False,
        )
    )
    items.append(
        (
            "02_Limite",
            landscape(
                15.4,
                "aria",
                (58, 167, 245, 814, 1930, 0.118),
                [(4.14, "legno", 0.67, 1.56, 1.23), (11.11, "vetro", -0.51, 0.94, 0.9)],
                2.79,
                11,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        (
            "03_Frammenti",
            phrase(
                9.71,
                [
                    ("corda", 0.35, 0.25, 0.731, 0.45, "62 65 - - 69 - 62 - 65 64 - -"),
                    ("vetro", -0.34, 0, 1.45, 0.32, "50/2 - 48 - 57/2 -"),
                    ("arpa", 0.05, 0.37, 0.721, 0.22, "50 - - 60 57 - 50 - 45 - 52"),
                ],
                [],
                [],
                3.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "04_Elara",
            landscape(
                14.5,
                "aria",
                (73, 272, 264, 876, 3860, 0.12),
                [(6.71, "sedia", -0.52, 0.81, 0.94)],
                0.84,
                0,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        (
            "05_Abbraccio",
            effect("tessuto", 1.72, [(0.16, "cuoio", 0, 0.042, 0.86)], 1.0),
            -25,
            False,
        )
    )
    items.append(
        (
            "06_Soglia",
            phrase(
                5.51, [("viola", -0.19, 0, 0.936, 0.43, "50 53 52/2 - 57")], [], [], 1.61, False
            ),
            -26,
            False,
        )
    )
    items.append(
        (
            "07_Ripostiglio",
            landscape(
                9.63,
                "aria",
                (148, 343, 378, 728, 2393, 0.103),
                [(6.13, "cuoio", 0.27, 1.22)],
                0.43,
                0,
                [],
                "",
            ),
            -32,
            True,
        )
    )
    items.append(
        (
            "08_Riordino",
            effect(
                "oggetto",
                1.5,
                [(0.09, "sedia", 0, 0.37, 0.91), (0.44, "legno", 0, 0.14, 0.67)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "09_Citta_deserta",
            landscape(13, "aria", (64, 295, 341, 1221, 3290, 0.13), [], 2.36, 0, [], ""),
            -31,
            True,
        )
    )
    items.append(
        ("10_Stoffa", effect("tessuto", 1.41, [(0.07, "cuoio", 0, 0.045, 1.34)], 1.0), -25, False)
    )
    items.append(
        (
            "11_Ti_cercavo",
            phrase(
                14.47,
                [
                    (
                        "piano",
                        0.071,
                        0,
                        0.84,
                        0.59,
                        "69/2 - 72 71/2 - 76/3 - - 74 71 69/3 - - 67/3 - -",
                    ),
                    (
                        "piano",
                        -0.16,
                        0.07,
                        0.84,
                        0.32,
                        "53+60/3 - - 55+62/2 - 48+55/3 - - 52+59/2 - 50+57/3 - - 48+55/3",
                    ),
                    ("viola", -0.26, 4.56, 2.52, 0.11, "52 55 53 52"),
                ],
                [],
                [],
                1.39,
                False,
            ),
            -23,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Attraversamento", 0.24, 4.04, 0, 0.011, 0.035, 0, True),
            ("02_Limite", 0, 15.4, 0, 0.45, 0.67, 0, False),
            ("03_Frammenti", 5, 14.71, 0, 0.45, 0.67, 0, False),
            ("04_Elara", 14.7, 29.2, 0, 0.45, 0.67, 0, False),
            ("05_Abbraccio", 16.43, 18.15, 0, 0.011, 0.035, 0, True),
            ("06_Soglia", 23.25, 28.76, 0, 0.45, 0.67, 0, False),
            ("07_Ripostiglio", 29, 38.63, 0, 0.45, 0.67, 0, False),
            ("08_Riordino", 30.31, 31.81, 0, 0.011, 0.035, -0.3, True),
            ("09_Citta_deserta", 38, 63, 0, 0.45, 0.67, 0, False),
            ("10_Stoffa", 43.58, 44.99, 0, 0.011, 0.035, 0, True),
            ("11_Ti_cercavo", 48, 62.47, 0, 0.45, 0.67, 0, False),
        ],
        63,
        [
            (0, "20.1 - Varco"),
            (6, "20.2 - Frammenti"),
            (15, "21.1 - Casa di Elara"),
            (23, "21.2 - Soglia"),
            (29, "22.1 - Ripostiglio"),
            (38, "22.2 - Valdris deserta"),
            (48, "22.2 - Dopo il richiamo"),
            (56, "22.3 - Racconto"),
        ],
        [
            (6.57, 9.24, 5),
            (17.96, 22.17, 3),
            (23.43, 27.54, 5),
            (32, 37.19, 3),
            (45.11, 47.91, 7),
            (49.74, 53.42, 6),
            (55.36, 61.78, 6),
        ],
    )


def blocco_12(out):
    setseed(70312)
    items = []
    items.append(
        (
            "01_Serrature",
            landscape(
                8.52,
                "aria",
                (45, 171, 184, 761, 2700, 0.14),
                [(4.51, "onda", 0.61, 1.71)],
                2.14,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "02_Chiave",
            effect(
                "oggetto",
                1.17,
                [(0.07, "ferro", 0, 0.26, 1.13), (0.36, "sgancio", 0, 0.31, 1.41)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "03_Dischi",
            effect(
                "vento",
                2.52,
                [
                    (0.05, "catena", 0, 0.41, 0.69),
                    (0.46, "roccia", 0, 0.47, 0.74),
                    (0.89, "cuoio", 0, 0.52),
                ],
                0.57,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "04_Pozzo_luce",
            landscape(
                12.41,
                "aria",
                (86, 246, 341, 1077, 3720, 0.148),
                [(4.39, "vetro", 0.5, 0.51, 0.74)],
                2.52,
                0,
                [],
                "",
            ),
            -32,
            True,
        )
    )
    items.append(
        (
            "05_Tempo",
            phrase(
                6.36,
                [
                    ("pizz", 0.21, 0.03, 0.48, 0.52, "50 57 52 53 50 57 52 53 62 69 64 65"),
                    ("viola", -0.3, 0, 0.48, 0.36, "38/3 - - 45/3 - - 40/3 - - 41/3 - -"),
                ],
                [(0.0, 1.18, 0.55), (1.92, 1.3098, 0.66), (3.84, 1.4396, 0.77)],
                [],
                2.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "06_Memoria",
            phrase(
                6.36,
                [
                    ("arpa", 0.21, 0.03, 0.48, 0.52, "62 69 64 65 - 69 64 65 - - 64 65"),
                    ("viola", -0.3, 0, 0.48, 0.36, "50/4 - - - 45/4 - - - 52/4 - - -"),
                ],
                [],
                [],
                2.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "07_Vita",
            phrase(
                6.36,
                [
                    ("fiato", 0.21, 0.03, 0.694, 0.52, "62 64 65 69 72 69 74/2 -"),
                    ("viola", -0.3, 0, 0.694, 0.36, "50/2 - 53/2 - 57/2 - 60/2 -"),
                ],
                [],
                [],
                2.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "08_Morte",
            phrase(
                6.36,
                [
                    ("corda", 0.21, 0.03, 0.691, 0.52, "62/3 - - 69/2 - 64 65 -"),
                    ("viola", -0.3, 0, 0.691, 0.36, "38/3 - - 45/2 - 40 41 -"),
                ],
                [],
                [],
                0.61,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "09_Materia",
            phrase(
                6.36,
                [
                    ("teso", 0.21, 0.03, 0.668, 0.52, "50 57 52 53 62 69 64 65"),
                    ("arco", -0.3, 0, 0.668, 0.36, "38 45 40 41 50 57 52 53"),
                ],
                [],
                [
                    (0.28, "legno", 0.27, 0.28, 1.0),
                    (1.62, "ferro", -0.31, 0.26, 0.81),
                    (4.13, "vetro", 0.32, 0.19, 0.68),
                ],
                2.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "10_Volonta",
            phrase(
                6.36,
                [
                    ("ancia", 0.21, 0.03, 0.559, 0.52, "62 - 69 64 - 65 69 - 74 -"),
                    ("viola", -0.3, 0, 0.559, 0.36, "50/2 - 52 53 57 - 50 52 53/2 -"),
                ],
                [],
                [],
                2.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "11_Destino",
            phrase(
                6.36,
                [
                    ("vetro", 0.21, 0.03, 0.731, 0.52, "62/2 - 69/2 - 64/2 - 65/2 -"),
                    ("viola", -0.3, 0, 0.731, 0.36, "38+45/2 - 45+52/2 - 40+47/2 - 41+48/2 -"),
                ],
                [],
                [],
                2.1,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "12_Rotazione",
            effect(
                "vento",
                1.26,
                [(0.09, "ferro", 0, 0.44, 1.36), (0.48, "ferro", 0, 0.26, 1.56)],
                1.15,
            ),
            -21,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Serrature", 0, 8.52, 0, 0.45, 0.67, 0, False),
            ("02_Chiave", 1.64, 2.81, 0, 0.011, 0.035, 0, True),
            ("03_Dischi", 4.01, 6.53, 0, 0.011, 0.035, 0, True),
            ("04_Pozzo_luce", 7.46, 52.86, 0, 0.45, 0.67, 0, False),
            ("05_Tempo", 8.0, 14.36, 0, 0.09, 0.49, 0, False),
            ("06_Memoria", 14.4, 20.76, 0, 0.09, 0.49, 0, False),
            ("07_Vita", 20.8, 27.16, 0, 0.09, 0.49, 0, False),
            ("08_Morte", 27.200000000000003, 33.56, 0, 0.09, 0.49, 0, False),
            ("09_Materia", 33.6, 39.96, 0, 0.09, 0.49, 0, False),
            ("10_Volonta", 40.0, 46.36, 0, 0.09, 0.49, 0, False),
            ("11_Destino", 46.400000000000006, 52.76, 0, 0.09, 0.49, 0, False),
            ("12_Rotazione", 10.21, 11.47, 0, 0.011, 0.035, 0.31, True),
            ("12_Rotazione", 36.86, 38.12, 0, 0.011, 0.035, 0.31, True),
        ],
        53,
        [
            (0, "23.1 - Archivio dei fondatori"),
            (8.0, "23.2 - Tempo"),
            (14.4, "23.2 - Memoria"),
            (20.8, "23.2 - Vita"),
            (27.2, "23.2 - Morte"),
            (33.6, "23.2 - Materia"),
            (40.0, "23.2 - Volonta"),
            (46.4, "23.2 - Destino"),
        ],
        [(2.91, 3.8, 4), (10.16, 11.44, 7), (36.81, 38.17, 7)],
    )


def blocco_13(out):
    setseed(70313)
    items = []
    items.append(
        (
            "01_Quota_chiara",
            landscape(
                13,
                "aria",
                (88, 311, 442, 822, 3740, 0.11),
                [(4.21, "vetro", -0.38, 0.46, 1.8)],
                3.11,
                0,
                [],
                "",
            ),
            -32,
            True,
        )
    )
    items.append(
        (
            "02_Elyria",
            phrase(
                10.32,
                [
                    ("fiato", -0.28, 0.12, 2.38, 0.29, "62+69 65+72 64+71 69+76"),
                    ("vetro", 0.3, 0.46, 2.38, 0.29, "74 72 71 69"),
                    ("viola", 0.08, 0, 2.42, 0.51, "50 53 52 45"),
                ],
                [],
                [],
                3.12,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        ("03_Proiezione", effect("vetro", 2.25, [(0.05, "vetro", 0, 0.19, 0.61)], 0.77), -23, False)
    )
    items.append(
        (
            "04_Intervallo",
            phrase(
                8.52,
                [
                    ("viola", -0.31, 0, 2.62, 0.49, "38+45 40+47 43+50"),
                    ("arpa", 0.22, 0.44, 1.31, 0.45, "62 69 64 71 67 74"),
                ],
                [],
                [],
                2.69,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "05_Fronti",
            landscape(
                13.35,
                "aria",
                (89, 488, 508, 1725, 5960, 0.23),
                [(3.72, "onda", -0.66, 1.85), (7.13, "ghiaia", 0.47, 1.91)],
                1.91,
                0,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        ("06_Cielo", effect("frattura", 3.54, [(0.43, "ghiaia", 0, 0.51, 1.5)], 1.22), -22, False)
    )
    items.append(
        (
            "07_Convocazione",
            effect(
                "oggetto",
                3.6,
                [(0.03, "campana", 0, 0.44, 1.27), (0.63, "campana", 0, 0.36, 1.31)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "08_Pressione",
            phrase(
                15.2,
                [
                    (
                        "arco",
                        -0.33,
                        0,
                        0.625,
                        0.56,
                        "38 45 38 45 36 43 36 43 34 41 34 41 33 40 33 40 43 50 43 50 40 47 40 47",
                    ),
                    (
                        "corno",
                        0.17,
                        0.21,
                        1.25,
                        0.42,
                        "50+57/2 - 48+55/2 - 46+53/2 - 45+52/2 - 55+62/2 - 52+59/2 -",
                    ),
                ],
                [
                    (0.0, 0.84, 0.99),
                    (1.875, 0.84, 0.44),
                    (2.5, 0.9324, 0.77),
                    (3.75, 0.84, 0.88),
                    (5.0, 1.0248, 0.99),
                    (5.625, 0.84, 0.44),
                    (7.5, 0.84, 0.88),
                    (8.75, 1.0248, 0.77),
                    (10.0, 0.9324, 0.88),
                    (11.875, 0.9324, 0.44),
                    (12.5, 1.0248, 0.77),
                    (14.375, 1.0248, 0.33),
                ],
                [],
                1.61,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "09_Onda",
            effect(
                "vento", 1.87, [(0.16, "rame", 0, 0.17, 0.91), (0.61, "ferro", 0, 0.21, 0.78)], 0.83
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "10_Tregua",
            landscape(9, "aria", (95, 340, 330, 761, 2781, 0.19), [], 1.37, 0, [], ""),
            -32,
            True,
        )
    )
    export(
        out,
        items,
        [
            ("01_Quota_chiara", 0, 19.51, 0, 0.45, 0.67, 0, False),
            ("02_Elyria", 0, 10.32, 0, 0.45, 0.67, 0, False),
            ("03_Proiezione", 4.24, 6.49, 0, 0.011, 0.035, 0, True),
            ("04_Intervallo", 10.19, 18.71, 0, 0.45, 0.67, 0, False),
            ("05_Fronti", 18.73, 39.73, 0, 0.45, 0.67, 0, False),
            ("06_Cielo", 19.06, 22.6, 0, 0.011, 0.035, -0.31, True),
            ("07_Convocazione", 23.12, 26.72, 0, 0.011, 0.035, 0.32, True),
            ("08_Pressione", 21.46, 36.66, 0, 0.45, 0.67, 0, False),
            ("09_Onda", 31.6, 33.47, 0, 0.011, 0.035, 0, True),
            ("10_Tregua", 36.0, 45.0, 0, 0.45, 0.67, 0, False),
        ],
        45,
        [
            (0, "24.1 - Elyria"),
            (10, "24.2 - Origine"),
            (19, "25.1 - Fratture"),
            (30, "25.2 - Confronto"),
            (36, "25.2 - Possibile trattativa"),
        ],
        [
            (0.91, 4.06, 7),
            (4.2, 6.51, 7),
            (6.72, 9.81, 6),
            (11.3, 17.92, 6),
            (23.05, 26.67, 7),
            (26.87, 29.7, 6),
            (31.54, 33.72, 7),
            (37.36, 44.38, 4),
        ],
    )


def blocco_14(out):
    setseed(70314)
    items = []
    items.append(
        (
            "01_Origine",
            landscape(12, "aria", (55, 236, 300, 791, 2120, 0.11), [], 2.3, 0, [], ""),
            -32,
            True,
        )
    )
    items.append(
        (
            "02_Risposta",
            phrase(
                5.25,
                [
                    ("viola", -0.28, 0.12, 1.08, 0.51, "50 53 52 57"),
                    ("teso", 0.36, 0.1, 0.54, 0.27, "38 45 38 45 38 45 38 45"),
                ],
                [],
                [],
                1.61,
                False,
            ),
            -25,
            False,
        )
    )
    items.append(
        (
            "03_Ordine",
            phrase(
                30,
                [
                    (
                        "arco",
                        -0.33,
                        0,
                        0.375,
                        0.63,
                        "38 45 38 46 38 45 41 40 38 45 38 46 38 45 41 40 38 45 38 46 38 45 41 40 34 41 34 43 34 41 46 45 34 41 34 43 34 41 46 45 36 43 36 45 36 43 48 46 36 43 36 45 36 43 48 46 33 40 33 41 33 40 45 43 33 40 33 41 33 40 45 43 38 45 38 46 38 45 41 40",
                    ),
                    (
                        "teso",
                        0.29,
                        0,
                        0.1875,
                        0.29,
                        "- 62 - 69 62 - 70 69 - 62 - 69 65 - 64 - - 62 - 69 62 - 70 69 - 62 - 69 65 - 64 - - 62 - 69 62 - 70 69 - 62 - 69 65 - 64 - - 58 - 65 58 - 67 65 - 58 - 65 70 - 69 - - 58 - 65 58 - 67 65 - 58 - 65 70 - 69 - - 60 - 67 60 - 69 67 - 60 - 67 72 - 70 - - 60 - 67 60 - 69 67 - 60 - 67 72 - 70 - - 57 - 64 57 - 65 64 - 57 - 64 69 - 67 - - 57 - 64 57 - 65 64 - 57 - 64 69 - 67 - - 62 - 69 62 - 70 69 - 62 - 69 65 - 64 -",
                    ),
                    (
                        "corno",
                        0.09,
                        0.12,
                        1.5,
                        0.51,
                        "50+57/2 - 53 52 57/2 - 46+53/2 - 50+57 53 48+55/2 - 52 55 45+52/2 - 49 52 50+57/2 -",
                    ),
                ],
                [
                    (0.0, 0.89, 0.99),
                    (1.125, 0.89, 0.77),
                    (1.875, 1.0858, 0.66),
                    (3.0, 1.0858, 0.88),
                    (3.75, 0.9879000000000001, 0.77),
                    (4.875, 0.9879000000000001, 0.66),
                    (5.625, 0.89, 0.44),
                    (6.0, 0.9879000000000001, 0.99),
                    (7.125, 0.9879000000000001, 0.77),
                    (7.875, 0.89, 0.66),
                    (9.0, 0.89, 0.88),
                    (9.75, 1.0858, 0.77),
                    (10.875, 1.0858, 0.66),
                    (11.625, 0.9879000000000001, 0.44),
                    (12.0, 1.0858, 0.99),
                    (13.125, 1.0858, 0.77),
                    (13.875, 0.9879000000000001, 0.66),
                    (15.0, 0.9879000000000001, 0.88),
                    (15.75, 0.89, 0.77),
                    (16.875, 0.89, 0.66),
                    (17.625, 1.0858, 0.44),
                    (18.0, 0.89, 0.99),
                    (19.125, 0.89, 0.77),
                    (19.875, 1.0858, 0.66),
                    (21.0, 1.0858, 0.88),
                    (21.75, 0.9879000000000001, 0.77),
                    (22.875, 0.9879000000000001, 0.66),
                    (23.625, 0.89, 0.44),
                    (24.0, 0.9879000000000001, 0.99),
                    (25.125, 0.9879000000000001, 0.77),
                    (25.875, 0.89, 0.66),
                    (27.0, 0.89, 0.88),
                    (27.75, 1.0858, 0.77),
                    (28.875, 1.0858, 0.66),
                    (29.625, 0.9879000000000001, 0.44),
                ],
                [],
                1.96,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "04_Casa",
            landscape(
                6.53,
                "fuoco",
                (73, 272, 264, 876, 3860, 0.12),
                [(3.12, "legno", 0.31, 1.79)],
                0.58,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "05_Abisso",
            landscape(6.53, "aria", (45, 171, 184, 761, 2700, 0.14), [], 2.38, 6, [], "catacombe"),
            -28,
            True,
        )
    )
    items.append(
        (
            "06_Vareth",
            landscape(
                6.53,
                "aria",
                (72, 256, 426, 1512, 5720, 0.176),
                [(2.04, "campana", -0.51, 0.57, 1.14)],
                2.64,
                0,
                [],
                "",
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "07_Mura",
            landscape(
                6.53,
                "aria",
                (89, 488, 508, 1725, 5960, 0.23),
                [(1.49, "catena", 0.53, 1.46, 0.57)],
                0.76,
                0,
                [],
                "",
            ),
            -27,
            True,
        )
    )
    items.append(
        (
            "08_Oblio",
            landscape(6.36, "aria", (44, 163, 187, 538, 1222, 0.084), [], 2.93, 0, [], ""),
            -31,
            True,
        )
    )
    items.append(
        (
            "09_Reticolo",
            effect(
                "oggetto", 1.33, [(0.06, "ferro", 0, 0.28, 1.65), (0.3, "rame", 0, 0.38, 1.83)], 1.0
            ),
            -21,
            False,
        )
    )
    items.append(
        ("10_Traslazione", effect("vento", 1.11, [(0.12, "onda", 0, 0.42, 0.71)], 0.48), -24, False)
    )
    items.append(
        (
            "11_Attesa",
            phrase(
                5.1,
                [("fiato", -0.18, 0, 3.8, 0.26, "57+64"), ("viola", 0.31, 0, 4, 0.43, "50+57")],
                [],
                [],
                2.6,
                False,
            ),
            -26,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Origine", 0, 12, 0, 0.45, 0.67, 0, False),
            ("01_Origine", 40, 52, 0, 0.45, 0.67, 0, False),
            ("02_Risposta", 4.53, 9.78, 0, 0.45, 0.67, 0, False),
            ("03_Ordine", 10, 40, 0, 0.45, 0.67, 0, False),
            ("04_Casa", 9.77, 16.3, 0, 0.45, 0.67, 0, False),
            ("05_Abisso", 15.74, 22.27, 0, 0.45, 0.67, 0, False),
            ("06_Vareth", 21.74, 28.27, 0, 0.45, 0.67, 0, False),
            ("07_Mura", 27.74, 34.27, 0, 0.45, 0.67, 0, False),
            ("08_Oblio", 33.74, 40.1, 0, 0.45, 0.67, 0, False),
            ("09_Reticolo", 11.28, 12.61, 0, 0.011, 0.035, 0.24, True),
            ("09_Reticolo", 19.12, 20.45, 0, 0.011, 0.035, 0.24, True),
            ("09_Reticolo", 26.02, 27.35, 0, 0.011, 0.035, 0.24, True),
            ("09_Reticolo", 36.73, 38.06, 0, 0.011, 0.035, 0.24, True),
            ("10_Traslazione", 15.29, 16.4, 0, 0.011, 0.035, -0.31, True),
            ("10_Traslazione", 21.29, 22.4, 0, 0.011, 0.035, -0.31, True),
            ("10_Traslazione", 27.29, 28.4, 0, 0.011, 0.035, -0.31, True),
            ("10_Traslazione", 33.29, 34.4, 0, 0.011, 0.035, -0.31, True),
            ("11_Attesa", 40.03, 45.13, 0, 0.45, 0.67, 0, False),
        ],
        52,
        [
            (0, "26.1 - Offerta e risposta"),
            (10, "26.2 - Casa"),
            (16, "26.2 - Abisso"),
            (22, "26.2 - Vareth"),
            (28, "26.2 - Mura di Valdris"),
            (34, "26.2 - Oblio"),
            (40, "26.3 - Fine del reticolo"),
            (46, "26.3 - Scelta libera"),
        ],
        [
            (0.76, 4.14, 3),
            (4.62, 9.24, 6),
            (11.22, 12.63, 6),
            (15.2, 16.46, 7),
            (19.06, 20.54, 6),
            (21.2, 22.46, 7),
            (22.55, 25.9, 7),
            (25.96, 27.17, 6),
            (27.2, 28.46, 7),
            (28.69, 33.06, 7),
            (33.2, 34.46, 7),
            (36.62, 38.13, 6),
            (40.71, 45.68, 6),
        ],
    )


def blocco_15(out):
    setseed(70315)
    items = []
    items.append(
        (
            "01_Chiusura",
            effect(
                "vetro",
                2.38,
                [(0.06, "vetro", 0, 0.28, 0.66), (0.45, "legno", 0, 0.09, 0.59)],
                0.59,
            ),
            -24,
            False,
        )
    )
    items.append(
        (
            "02_Sala",
            landscape(10.64, "aria", (63, 208, 331, 872, 3414, 0.126), [], 2.78, 0, [], ""),
            -31,
            True,
        )
    )
    items.append(
        (
            "03_Custode",
            phrase(
                17.92,
                [
                    ("viola", -0.24, 0.08, 1.32, 0.56, "50 53 52 57/2 - 50 53 52 57 50 53 52/2 -"),
                    (
                        "arpa",
                        0.34,
                        0.27,
                        0.66,
                        0.29,
                        "62 - 65 64 - - 69 - - - 62 - 65 - 64 - 69 - 62 - 65 - 64 -",
                    ),
                    ("teso", 0.09, 8.52, 0.66, 0.25, "38 - 45 - 38 45 38 45 38 45 38 45 40"),
                ],
                [],
                [],
                2.77,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "04_Atlanti",
            effect(
                "oggetto",
                2.13,
                [(0.09, "carta", 0, 0.53), (0.71, "carta", 0, 0.39), (1.2, "legno", 0, 0.24, 0.68)],
                1.0,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "05_Altra_casa",
            landscape(
                7,
                "aria",
                (73, 272, 264, 876, 3860, 0.12),
                [(3.63, "legno", -0.64, 0.52, 1.28)],
                0.68,
                0,
                [],
                "",
            ),
            -32,
            True,
        )
    )
    items.append(
        ("06_Manica", effect("tessuto", 1.27, [(0.14, "cuoio", 0, 0.051, 0.77)], 1.0), -25, False)
    )
    items.append(
        (
            "07_Porta",
            effect(
                "oggetto",
                1.78,
                [
                    (0.036, "ferro", 0, 0.11, 1.45),
                    (0.16, "legno", 0, 0.34, 0.84),
                    (0.27, "sedia", 0, 0.52, 1.44),
                    (0.99, "legno", 0, 0.41, 0.69),
                ],
                1.0,
            ),
            -23,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Chiusura", 0.17, 2.55, 0, 0.011, 0.035, 0, True),
            ("02_Sala", 0, 19.47, 0, 0.45, 0.67, 0, False),
            ("03_Custode", 1.45, 19.37, 0, 0.45, 0.67, 0, False),
            ("04_Atlanti", 10.22, 12.35, 0, 0.011, 0.035, 0.31, True),
            ("05_Altra_casa", 19, 26, 0, 0.45, 0.67, 0, False),
            ("06_Manica", 20.04, 21.31, 0, 0.011, 0.035, 0, True),
            ("07_Porta", 26.14, 27.92, 0, 0.011, 0.035, 0, True),
        ],
        30,
        [
            (0, "F1.1 - Chiusura"),
            (10, "F1.2 - Due mappe"),
            (19, "F1.3 - Alla soglia"),
            (26, "F1.3 - Nero"),
        ],
        [(0.15, 2.57, 6), (2.65, 8.97, 7), (10.16, 12.38, 7), (12.47, 18.42, 7), (22.06, 25.72, 4)],
    )


def blocco_16(out):
    setseed(70316)
    items = []
    items.append(
        (
            "01_Restituire",
            phrase(
                7.53,
                [
                    ("viola", -0.16, 0.06, 1.64, 0.52, "50 53 52 45"),
                    ("corda", 0.34, 0.12, 1.64, 0.27, "57+62 57+60 55+59 52+57"),
                    ("fiato", 0.36, 2.5, 2.4, 0.15, "53 52"),
                ],
                [],
                [],
                2.1,
                False,
            ),
            -24,
            False,
        )
    )
    items.append(
        ("02_Mano", effect("tessuto", 1.24, [(0.05, "cuoio", 0, 0.026, 0.81)], 1.0), -25, False)
    )
    items.append(
        (
            "03_Tavola",
            landscape(
                17,
                "fuoco",
                (73, 272, 264, 876, 3860, 0.12),
                [
                    (1.36, "legno", -0.63, 0.47, 0.86),
                    (2.27, "rame", -0.36, 0.12, 1.58),
                    (4.34, "legno", 0.32, 0.61, 1.48),
                ],
                0.72,
                0,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        (
            "04_Bicchiere",
            effect(
                "oggetto",
                1.44,
                [(0.068, "vetro", 0, 0.055, 1.86), (0.13, "legno", 0, 0.34, 1.52)],
                1.0,
            ),
            -26,
            False,
        )
    )
    items.append(
        (
            "05_Sedersi",
            effect(
                "oggetto",
                1.54,
                [(0.07, "sedia", 0, 0.31, 0.83), (0.78, "cuoio", 0, 0.14, 0.76)],
                1.0,
            ),
            -24,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Restituire", 0, 7.53, 0, 0.45, 0.67, 0, False),
            ("02_Mano", 1.12, 2.36, 0, 0.011, 0.035, 0, True),
            ("03_Tavola", 8, 25, 0, 0.45, 1.89, 0, False),
            ("04_Bicchiere", 10.26, 11.7, 0, 0.011, 0.035, 0.32, True),
            ("05_Sedersi", 14.26, 15.8, 0, 0.011, 0.035, 0, True),
        ],
        29,
        [
            (0, "F2.1 - Mano aperta"),
            (8, "F2.2 - Cena"),
            (14, "F2.2 - Sedersi"),
            (25, "F2.2 - Titoli in silenzio"),
        ],
        [(0.95, 2.49, 8), (2.61, 6.83, 6), (11.94, 14.18, 4), (16.12, 21.72, 4)],
    )


def blocco_17(out):
    setseed(70317)
    items = []
    items.append(
        (
            "01_Sala_pubblica",
            landscape(
                12.41,
                "aria",
                (88, 287, 493, 1521, 5270, 0.18),
                [(3.12, "legno", 0.58, 1.43), (7.36, "sedia", -0.57, 0.81)],
                1.83,
                0,
                [],
                "",
            ),
            -30,
            True,
        )
    )
    items.append(
        (
            "02_Dichiarazione",
            phrase(
                20.44,
                [
                    (
                        "corno",
                        -0.29,
                        0.1,
                        1.5,
                        0.32,
                        "50+57 53+60 52+59 57+64 55+62/2 - 52+59 50+57",
                    ),
                    (
                        "pizz",
                        0.21,
                        0.06,
                        0.75,
                        0.32,
                        "38 - 45 38 41 - 48 - 40 47 - 52 45 - 52 - 38 - - 45 - - 38 - - 45",
                    ),
                    ("piano", -0.11, 12.43, 0.79, 0.43, "69 72 71/2 - 76/2 - 74 69/2 -"),
                ],
                [
                    (0.0, 0.87, 0.55),
                    (2.25, 0.87, 0.33),
                    (3.75, 1.0614, 0.44),
                    (6.0, 1.0614, 0.55),
                    (8.25, 1.0614, 0.33),
                    (9.75, 0.9657000000000001, 0.44),
                    (12.0, 0.9657000000000001, 0.33),
                    (14.25, 0.9657000000000001, 0.22),
                    (16.5, 0.9657000000000001, 0.33),
                    (18.75, 0.9657000000000001, 0.22),
                ],
                [],
                1.61,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "03_Consegna",
            effect(
                "oggetto",
                1.46,
                [(0.05, "legno", 0, 0.23, 0.74), (0.22, "rame", 0, 0.17, 0.91)],
                1.0,
            ),
            -22,
            False,
        )
    )
    items.append(
        (
            "04_Soglia",
            landscape(
                9.58,
                "aria",
                (63, 320, 308, 1056, 4180, 0.2),
                [(5.17, "legno", -0.48, 1.23)],
                1.23,
                0,
                [],
                "piazza",
            ),
            -31,
            True,
        )
    )
    items.append(
        (
            "05_Squadra",
            effect(
                "oggetto",
                2.52,
                [
                    (0.05, "catena", 0, 0.11, 0.73),
                    (0.49, "cuoio", 0, 0.13),
                    (0.91, "catena", 0, 0.086, 0.78),
                    (1.27, "cuoio", 0, 0.11),
                    (1.57, "ferro", 0, 0.06, 0.73),
                ],
                1.0,
            ),
            -26,
            False,
        )
    )
    items.append(
        (
            "06_Ufficio",
            landscape(9.4, "aria", (73, 272, 264, 876, 3860, 0.12), [], 0.84, 0, [], "sala"),
            -31,
            True,
        )
    )
    items.append(
        (
            "07_Registro",
            effect(
                "oggetto",
                1.71,
                [
                    (0.078, "legno", 0, 0.19, 0.91),
                    (0.27, "carta", 0, 0.23),
                    (0.76, "carta", 0, 0.18),
                ],
                1.0,
            ),
            -24,
            False,
        )
    )
    items.append(
        (
            "08_Campana",
            effect("oggetto", 3.54, [(0.075, "campana", 0, 0.51, 0.73)], 1.0),
            -23,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Sala_pubblica", 0, 12.41, 0, 0.45, 0.67, 0, False),
            ("02_Dichiarazione", 0, 20.44, 0, 0.45, 0.67, 0, False),
            ("03_Consegna", 0.4, 1.86, 0, 0.011, 0.035, 0, True),
            ("04_Soglia", 11.63, 21.21, 0, 0.45, 0.67, 0, False),
            ("05_Squadra", 17.96, 20.48, 0, 0.011, 0.035, -0.52, True),
            ("06_Ufficio", 20.89, 30.29, 0, 0.45, 0.67, 0, False),
            ("07_Registro", 23.11, 24.82, 0, 0.011, 0.035, 0.23, True),
            ("08_Campana", 28.93, 32.47, 0, 0.011, 0.035, -0.18, True),
            ("08_Campana", 32.42, 35.96, 0, 0.011, 0.035, -0.18, True),
        ],
        36,
        [
            (0, "F3.1 - Aureth"),
            (12, "F3.2 - Soglia di Valdris"),
            (21, "F3.3 - Registro aperto"),
            (30, "F3.3 - Titoli"),
        ],
        [
            (0.3, 1.92, 6),
            (2.12, 11.38, 7),
            (13.56, 17.74, 7),
            (17.92, 20.57, 6),
            (21.04, 22.94, 3),
            (24.98, 28.76, 6),
        ],
    )


def blocco_18(out):
    setseed(70318)
    items = []
    items.append(
        (
            "01_Origine",
            landscape(
                11.45,
                "aria",
                (72, 336, 298, 1284, 3792, 0.15),
                [(6.71, "vetro", -0.31, 0.27, 1.54)],
                2.06,
                0,
                [],
                "",
            ),
            -31,
            True,
        )
    )
    items.append(
        (
            "02_Rilascio",
            effect(
                "oggetto",
                1.92,
                [
                    (0.05, "vetro", 0, 0.09, 0.81),
                    (0.29, "rame", 0, 0.11, 1.61),
                    (0.54, "vetro", 0, 0.06, 1.28),
                ],
                1.0,
            ),
            -25,
            False,
        )
    )
    items.append(
        (
            "03_Due_vie",
            phrase(
                10.69,
                [
                    ("arpa", -0.47, 0.21, 1.2, 0.37, "50 57 62 65 64 69 57 62"),
                    ("corda", 0.47, 0.86, 1.2, 0.39, "62 65 64 60 59 64 69 62"),
                ],
                [],
                [],
                2.28,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "04_Cortile",
            landscape(
                14.31,
                "fuoco",
                (63, 320, 308, 1056, 4180, 0.2),
                [
                    (1.58, "legno", 0.41, 1.67, 0.88),
                    (2.19, "rame", 0.54, 0.51, 1.38),
                    (4.34, "cuoio", 0.52, 1.12),
                    (5.14, "legno", 0.54, 0.89, 0.76),
                ],
                0.92,
                0,
                [],
                "",
            ),
            -29,
            True,
        )
    )
    items.append(("05_Fucina", edge(read("fucina"), 0.013, 0.081), -24, False))
    items.append(
        ("06_Incontro", effect("tessuto", 1.39, [(0.1, "cuoio", 0, 0.061, 1.18)], 1.0), -25, False)
    )
    items.append(
        (
            "07_Volo",
            landscape(
                16.98,
                "foglie",
                (94, 546, 571, 1863, 6128, 0.16),
                [],
                1.07,
                0,
                [(1.46, 0.45, 2400, 2.29), (4.83, -0.53, 2510, 1.67)],
                "",
            ),
            -31,
            True,
        )
    )
    items.append(
        (
            "08_Oltre_le_mura",
            phrase(
                16.74,
                [
                    (
                        "viola",
                        -0.34,
                        0.06,
                        0.88,
                        0.51,
                        "50 53 52 57/2 - 55 53 52 50/2 - 53 55 57/2 - 50/4",
                    ),
                    ("piano", 0.28, 1.8, 0.88, 0.54, "69 72 71 76/2 - 74 72 71 69/2 - 65 64 62/4"),
                    ("fiato", -0.12, 6.99, 1.76, 0.18, "62+69 60+65 64+69 62+69/3"),
                    (
                        "arpa",
                        0.46,
                        0.23,
                        0.44,
                        0.18,
                        "38 45 50 53 40 47 52 55 41 48 53 57 43 50 55 59 38 45 50 53 41 48 53 57 45 52 57 64 38 45 50 57 62",
                    ),
                ],
                [],
                [],
                2.57,
                False,
            ),
            -23,
            False,
        )
    )
    export(
        out,
        items,
        [
            ("01_Origine", 0, 11.45, 0, 0.45, 0.67, 0, False),
            ("02_Rilascio", 0.18, 2.1, 0, 0.011, 0.035, 0, True),
            ("03_Due_vie", 0.21, 10.9, 0, 0.45, 0.67, 0, False),
            ("04_Cortile", 10.63, 24.94, 0, 0.45, 0.67, 0, False),
            ("05_Fucina", 11.23, 11.74, 0, 0.011, 0.035, -0.54, True),
            ("05_Fucina", 12.07, 12.58, 0, 0.011, 0.035, -0.54, True),
            ("05_Fucina", 13.71, 14.22, 0, 0.011, 0.035, -0.54, True),
            ("06_Incontro", 16.12, 17.51, 0, 0.011, 0.035, 0, True),
            ("07_Volo", 23.02, 40.0, 0, 0.45, 3, 0, False),
            ("08_Oltre_le_mura", 23.26, 40.0, 0, 0.45, 2.23, 0, False),
        ],
        40,
        [
            (0, "F4.1 - Passaggi stabili"),
            (11, "F4.2 - Anni dopo"),
            (18, "F4.2 - Domanda e risposta"),
            (24, "F4.2 - Oltre le mura"),
        ],
        [(0.11, 2.17, 7), (2.34, 10.41, 7), (17.88, 23.18, 4)],
    )


def blocco_19(out):
    setseed(70319)
    items = []
    items.append(
        (
            "01_Mercato",
            landscape(
                8.3,
                "piazza",
                (63, 320, 308, 1056, 4180, 0.2),
                [(2.29, "legno", 0.38, 1.73), (5.76, "cuoio", -0.41, 1.64)],
                1.27,
                0,
                [],
                "piazza",
            ),
            -29,
            True,
        )
    )
    items.append(
        (
            "02_Valdris",
            phrase(
                7.8,
                [
                    (
                        "ancia",
                        -0.27,
                        0.34,
                        0.375,
                        0.29,
                        "- 62 65 64 69/2 - 67 65 64 62 60 57 60/2 - 62/3 - -",
                    ),
                    ("pizz", 0.24, 0.08, 0.75, 0.32, "50 57 53 60 48 55 50 45 50"),
                    ("arpa", 0.42, 0.09, 0.75, 0.22, "62 65 69 72 64 67 62 57 62"),
                ],
                [],
                [],
                1.41,
                False,
            ),
            -23,
            False,
        )
    )
    items.append(("03_Battuta", edge(read("fucina"), 0.013, 0.081), -24, False))
    items.append(
        (
            "04_Cucina",
            landscape(
                10.36,
                "fuoco",
                (73, 272, 264, 876, 3860, 0.12),
                [(3.72, "legno", -0.46, 0.87, 0.93)],
                0.58,
                0,
                [],
                "",
            ),
            -31,
            True,
        )
    )
    items.append(
        (
            "05_Quattro",
            effect(
                "oggetto",
                2.7,
                [
                    (0.06, "legno", 0, 0.19, 1.37),
                    (0.54, "rame", 0, 0.023, 1.96),
                    (1.04, "legno", 0, 0.16, 1.75),
                    (1.62, "vetro", 0, 0.019, 1.85),
                ],
                1.0,
            ),
            -25,
            False,
        )
    )
    items.append(
        (
            "06_Manico",
            effect(
                "oggetto",
                1.07,
                [(0.09, "cuoio", 0, 0.12, 0.87), (0.21, "legno", 0, 0.31, 0.8)],
                1.0,
            ),
            -25,
            False,
        )
    )
    items.append(("07_Darius", effect("segno", 0.5, [], 0.8), -26, False))
    items.append(("08_Elara", effect("segno", 0.5, [], 0.95), -26, False))
    items.append(("09_Lyra", effect("segno", 0.5, [], 1.07), -26, False))
    items.append(
        (
            "10_Distacco",
            phrase(2.61, [("viola", -0.18, 0, 1.04, 0.45, "50 53")], [], [], 1.61, False),
            -25,
            False,
        )
    )
    items.append(
        ("11_Stendardo", effect("tessuto", 1.72, [(0.09, "legno", 0, 0.29, 0.71)], 1.0), -22, False)
    )
    items.append(
        (
            "12_Banco",
            landscape(9.16, "aria", (73, 272, 264, 876, 3860, 0.12), [], 1.66, 0, [], "sala"),
            -30,
            True,
        )
    )
    items.append(
        (
            "13_Timbro",
            effect(
                "oggetto",
                1.14,
                [(0.05, "legno", 0, 0.35, 0.76), (0.16, "legno", 0, 0.07, 1.29)],
                1.0,
            ),
            -23,
            False,
        )
    )
    items.append(
        (
            "14_Dotazione",
            effect(
                "oggetto",
                1.57,
                [
                    (0.1, "cuoio", 0, 0.18),
                    (0.4, "catena", 0, 0.13, 0.74),
                    (0.65, "legno", 0, 0.22, 0.93),
                ],
                1.0,
            ),
            -24,
            False,
        )
    )
    items.append(
        (
            "15_Nicchia",
            landscape(
                12.5,
                "aria",
                (45, 171, 184, 761, 2700, 0.14),
                [(3.77, "onda", -0.6, 0.81)],
                2.41,
                13,
                [],
                "catacombe",
            ),
            -29,
            True,
        )
    )
    items.append(
        (
            "16_Fughe",
            phrase(
                8.48,
                [
                    ("viola", -0.25, 0.25, 1.8, 0.4, "38 41 40 45"),
                    ("goccia", 0.38, 0.26, 1.8, 0.23, "62 - 64 -"),
                ],
                [],
                [],
                2.57,
                False,
            ),
            -25,
            False,
        )
    )
    items.append(("17_Impulso", read("impulso"), -26, False))
    export(
        out,
        items,
        [
            ("01_Mercato", 0, 8.3, 0, 0.45, 0.67, 0, False),
            ("01_Mercato", 25, 33.3, 0, 0.45, 0.67, 0, False),
            ("02_Valdris", 0, 7.8, 0, 0.45, 0.67, 0, False),
            ("02_Valdris", 25, 32.8, 0, 0.45, 0.67, 0, False),
            ("03_Battuta", 1.58, 2.09, 0, 0.011, 0.035, -0.33, True),
            ("03_Battuta", 2.33, 2.84, 0, 0.011, 0.035, -0.33, True),
            ("03_Battuta", 3.83, 4.34, 0, 0.011, 0.035, -0.33, True),
            ("04_Cucina", 7.81, 25.12, 0, 0.45, 0.67, 0, False),
            ("05_Quattro", 8.62, 11.32, 0, 0.011, 0.035, 0, True),
            ("06_Manico", 15.17, 16.24, 0, 0.011, 0.035, 0.31, True),
            ("07_Darius", 17.72, 18.22, 0, 0.005, 0.031, 0, True),
            ("08_Elara", 20.49, 20.99, 0, 0.005, 0.031, 0, True),
            ("09_Lyra", 23.24, 23.74, 0, 0.005, 0.031, 0, True),
            ("10_Distacco", 23.75, 26.36, 0, 0.45, 0.67, 0, False),
            ("11_Stendardo", 26.03, 27.75, 0, 0.011, 0.035, 0.26, True),
            ("12_Banco", 32.65, 41.81, 0, 0.45, 0.67, 0, False),
            ("13_Timbro", 37.83, 38.97, 0, 0.011, 0.035, 0, True),
            ("14_Dotazione", 39.4, 40.97, 0, 0.011, 0.035, -0.24, True),
            ("15_Nicchia", 42, 67, 0, 0.45, 0.67, 0, False),
            ("16_Fughe", 42, 50.48, 0, 0.45, 0.67, 0, False),
            ("17_Impulso", 49.38, 50.58, 0, 0.011, 0.035, 0, True),
        ],
        67,
        [
            (0, "1.1 - Alba"),
            (8, "1.2 - Quattro coperti"),
            (15, "1.4 - Darius, Elara, Lyra"),
            (25, "1.3 - Bando"),
            (33, "2.1 - Registrazione"),
            (42, "2.2 - Ellissi sul primo minuto - A"),
            (47, "2.2 - B - appoggio"),
            (51, "2.2 - Spazio per la didascalia"),
            (54, "2.2 - Recupero"),
            (58, "2.2 - Seconda pressione"),
            (61, "2.2 - C - arco"),
        ],
        [
            (1.48, 4.41, 7),
            (4.5, 7.77, 7),
            (11.41, 14.61, 4),
            (16.21, 17.69, 4),
            (18.33, 20.44, 4),
            (21.03, 23.14, 4),
            (25.93, 27.87, 7),
            (28, 32.64, 7),
            (33.59, 37.57, 4),
            (47.01, 50.86, 8),
            (49.25, 50.72, 12),
            (50.99, 54, 13),
            (54.42, 57.65, 4),
        ],
    )


def blocco_20(out):
    setseed(70320)
    items = []
    items.append(("01_Pioggia", read("pioggia"), -27, True))
    items.append(
        (
            "02_Cinghia",
            effect(
                "oggetto",
                1.56,
                [
                    (0.09, "cuoio", 0, 0.19),
                    (0.41, "ferro", 0, 0.048, 1.28),
                    (0.46, "legno", 0, 0.36, 0.78),
                ],
                1.0,
            ),
            -24,
            False,
        )
    )
    items.append(
        (
            "03_Brocca",
            effect(
                "oggetto",
                1.31,
                [
                    (0.08, "legno", 0, 0.22, 1.1),
                    (0.12, "vetro", 0, 0.067, 1.15),
                    (0.39, "onda", 0, 0.14),
                ],
                1.0,
            ),
            -25,
            False,
        )
    )
    items.append(
        (
            "04_Mattino",
            landscape(
                16,
                "aria",
                (73, 272, 264, 876, 3860, 0.12),
                [(2.29, "legno", -0.57, 0.63, 0.94), (12.47, "cuoio", -0.41, 0.46, 0.91)],
                0.74,
                0,
                [(0.83, 0.6, 2320, 0.68)],
                "",
            ),
            -32,
            True,
        )
    )
    items.append(("05_Battente", read("porta"), -24, False))
    items.append(("06_Incontro", read("visibile"), -23, False))
    items.append(
        (
            "07_Corsa_abbraccio",
            effect(
                "tessuto",
                2.52,
                [
                    (0.05, "cuoio", 0, 0.06, 1.49),
                    (0.31, "cuoio", 0, 0.066, 1.36),
                    (0.55, "cuoio", 0, 0.072, 1.16),
                    (0.76, "cuoio", 0, 0.093, 1.29),
                ],
                1.0,
            ),
            -25,
            False,
        )
    )
    items.append(
        (
            "08_Disegno",
            effect(
                "oggetto", 1.19, [(0.09, "carta", 0, 0.21), (0.63, "legno", 0, 0.04, 1.64)], 1.0
            ),
            -25,
            False,
        )
    )
    items.append(
        ("09_Manica", effect("tessuto", 1.58, [(0.09, "cuoio", 0, 0.041, 1.73)], 1.0), -25, False)
    )
    items.append(
        (
            "10_Registro",
            effect(
                "oggetto",
                1.8,
                [
                    (0.04, "legno", 0, 0.27, 0.68),
                    (0.18, "cuoio", 0, 0.14, 0.87),
                    (0.58, "carta", 0, 0.17),
                    (0.97, "legno", 0, 0.081, 0.79),
                ],
                1.0,
            ),
            -25,
            False,
        )
    )
    items.append(("11_Riscontro", effect("segno", 0.57, [], 0.84), -26, False))
    export(
        out,
        items,
        [
            ("01_Pioggia", 0, 12, 0, 0.45, 1.84, 0, False),
            ("02_Cinghia", 1.57, 3.13, 0, 0.011, 0.035, -0.3, True),
            ("03_Brocca", 5.31, 6.62, 0, 0.011, 0.035, 0.34, True),
            ("04_Mattino", 12, 64, 0, 0.45, 0.67, 0, False),
            ("05_Battente", 14.24, 16.02, 0, 0.011, 0.035, -0.28, True),
            ("06_Incontro", 18, 36, 0, 0.005, 0.06, 0, False),
            ("07_Corsa_abbraccio", 19.74, 22.26, -6.5, 0.011, 0.035, 0.19, True),
            ("08_Disegno", 38.36, 39.55, 0, 0.011, 0.035, -0.29, True),
            ("09_Manica", 44.36, 45.94, 0, 0.011, 0.035, 0.26, True),
            ("10_Registro", 50.36, 52.16, 0, 0.011, 0.035, 0, True),
            ("11_Riscontro", 43.03, 43.6, 0, 0.005, 0.04, 0, True),
            ("11_Riscontro", 49.03, 49.6, 0, 0.005, 0.04, 0, True),
            ("11_Riscontro", 55.03, 55.6, 0, 0.005, 0.04, 0, True),
        ],
        64,
        [
            (0, "2.3 - F - cinghia"),
            (5, "2.6 - G - brocca e riposo"),
            (12, "2.4 - H - casa pronta"),
            (14, "2.4 - I - apertura"),
            (18, "2.4 - I - visibile"),
            (38, "2.7 - J - disegno"),
            (44, "2.7 - K - manica"),
            (50, "2.7 - L - registro"),
            (56, "2.7 - M - domanda e risposta"),
        ],
        [
            (1.51, 3.2, 5),
            (3.36, 4.97, 4),
            (5.27, 6.69, 5),
            (6.93, 10.43, 4),
            (17.96, 19.65, 7),
            (19.69, 22.29, 7),
            (22.51, 34.41, 6),
            (39.69, 42.84, 4),
            (46, 48.91, 4),
            (52.42, 54.86, 4),
            (56.41, 63.74, 4),
        ],
    )


def blocco_21(out):
    setseed(70321)
    items = []
    items.append(
        (
            "01_Catacombe",
            phrase(
                64,
                [
                    (
                        "viola",
                        -0.26,
                        0,
                        2,
                        0.52,
                        "38 41 40 45 38/2 - 36 41 38 41 40 43 45/2 - 43 40 41/2 - 38 36 34 41 40 36 38/2 - 45/2 - 41 40 38/2 -",
                    ),
                    (
                        "goccia",
                        0.38,
                        0.46,
                        2,
                        0.21,
                        "62 - 64 69 - 57 - 53 50 - 57 - 60 - 55 - 62 - - 57 53 - 52 - 50 - 53 52 - - 45 -",
                    ),
                ],
                [],
                [
                    (3.11, "roccia", 0.43, 0.107, 0.84),
                    (20.11, "roccia", 0.43, 0.107, 0.84),
                    (39.11, "roccia", 0.43, 0.107, 0.84),
                    (50.11, "roccia", 0.43, 0.107, 0.84),
                ],
                2.92,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "02_Foresta",
            phrase(
                64,
                [
                    (
                        "corda",
                        0.19,
                        0.32,
                        1,
                        0.43,
                        "57 - 60 59 - 52 - 57 53 - 55 - 52 50 - - 57 60 - 64 62 60 57 - 55 53 52 - 57 - 55 - 53 - 57 - 55 52 50 45 - 48 - 50 53 50 52 - 57 - 55 53 - 48 52 - 50 - 45 48 - - 50 -",
                    ),
                    (
                        "fiato",
                        -0.26,
                        0.83,
                        4,
                        0.27,
                        "50 53 52 48 50 52 45 48 46 45 41 45 50 48 46 45",
                    ),
                ],
                [],
                [
                    (2.18, "sedia", -0.44, 0.17, 1.1),
                    (17.18, "sedia", -0.44, 0.17, 1.1),
                    (28.18, "sedia", -0.44, 0.17, 1.1),
                    (47.18, "sedia", -0.44, 0.17, 1.1),
                ],
                1.37,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "03_Miniere",
            phrase(
                64,
                [
                    (
                        "arco",
                        -0.15,
                        0.08,
                        4,
                        0.42,
                        "38+45 40+47 41+48 38+45 34+41 36+43 38+45 33+40 38+45 37+44 36+43 35+42 34+41 36+43 38+45 40+47",
                    ),
                    (
                        "teso",
                        0.36,
                        0.41,
                        2,
                        0.25,
                        "50 - 57 53 52 - 48 50 46 - 48 - 50 - 45 - 50 - 49 44 48 43 47 42 46 - 48 - 50 45 52 -",
                    ),
                ],
                [],
                [
                    (1.16, "ferro", 0.29, 0.058, 0.58),
                    (13.16, "ferro", 0.29, 0.058, 0.58),
                    (28.16, "ferro", 0.29, 0.058, 0.58),
                    (43.16, "ferro", 0.29, 0.058, 0.58),
                ],
                2.58,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "04_Sommerso",
            phrase(
                64,
                [
                    (
                        "fiato",
                        0.34,
                        0.1,
                        2,
                        0.39,
                        "45 50 48/2 - 43 48 45/2 - 41 45 43/2 - 40 43 41/2 - 38 41 40 45 36 40 38 43 34 38 36 41 33 36 41 40",
                    ),
                    (
                        "arpa",
                        -0.26,
                        0.04,
                        4,
                        0.38,
                        "50+57 48+55 48+55 45+52 41+48 43+50 40+47 41+48 38+45 40+47 36+43 38+45 34+41 36+43 33+40 40+47",
                    ),
                ],
                [
                    (0, 0.68, 0.77),
                    (3, 0.68, 0.44),
                    (4, 0.7548000000000001, 0.66),
                    (8, 0.8296, 0.77),
                    (11, 0.8296, 0.44),
                    (12, 0.68, 0.66),
                    (16, 0.7548000000000001, 0.77),
                    (19, 0.7548000000000001, 0.44),
                    (20, 0.8296, 0.66),
                    (24, 0.68, 0.77),
                    (27, 0.68, 0.44),
                    (28, 0.7548000000000001, 0.66),
                    (32, 0.8296, 0.77),
                    (35, 0.8296, 0.44),
                    (36, 0.68, 0.66),
                    (40, 0.7548000000000001, 0.77),
                    (43, 0.7548000000000001, 0.44),
                    (44, 0.8296, 0.66),
                    (48, 0.68, 0.77),
                    (51, 0.68, 0.44),
                    (52, 0.7548000000000001, 0.66),
                    (56, 0.8296, 0.77),
                    (59, 0.8296, 0.44),
                    (60, 0.68, 0.66),
                ],
                [],
                2.36,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "05_Cristallo",
            phrase(
                64,
                [
                    (
                        "vetro",
                        0.42,
                        0.09,
                        2,
                        0.36,
                        "69 64 65/2 - 62 - 57 60 57 53 55 - 52 - 50 - 62 - 65 64 60 62 59 57 55 - 53 - 52 - 45 -",
                    ),
                    (
                        "corda",
                        -0.37,
                        0.57,
                        1,
                        0.37,
                        "50 57 - 64 - - 53 60 48 - 55 - 45 - - 52 50 57 - 64 - - 53 60 48 - 55 - 45 - - 52 43 50 - 57 - - 45 52 41 - 48 - 40 - 47 - 38 - 45 - 41 48 40 47 38 - 33 40 38 - - - ",
                    ),
                ],
                [],
                [],
                2.81,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "06_Necropoli",
            phrase(
                64,
                [
                    (
                        "viola",
                        -0.32,
                        0.17,
                        4,
                        0.45,
                        "43 41 38/2 - 40 38 36 33 41 40 38 36 34 33 36 38",
                    ),
                    (
                        "arco",
                        0.31,
                        1.3,
                        2,
                        0.26,
                        "50 - 48 46 45/2 - 50/2 - 47 - 45 41 40 - 45/2 - 48/2 - 47 - 45/2 - 43 41 41 40 38 40 43 - 41 40",
                    ),
                ],
                [],
                [],
                3.04,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "07_Fucine",
            phrase(
                64,
                [
                    (
                        "pizz",
                        0.26,
                        0.07,
                        0.5,
                        0.49,
                        "38 - 45 38 - - 41 - 40 - - 45 38 - 40 - 36 - 43 36 - - 40 - 38 - - 43 36 - 38 - 38 - 45 38 - - 41 - 40 - - 45 38 - 40 - 36 - 43 36 - - 40 - 38 - - 43 36 - 38 - 34 - 41 34 - - 38 - 36 - - 41 34 - 36 - 33 - 40 33 - - 36 - 34 - - 40 33 - 36 - 34 - 41 34 - - 38 - 36 - - 41 34 - 36 - 33 - 40 33 - - 36 - 34 - - 40 33 - 36 - ",
                    ),
                    ("corno", -0.29, 0.38, 4, 0.25, "50 53 52 - 50 45 48 - 46 41 45 - 41 40 38 -"),
                ],
                [
                    (0.0, 0.73, 0.66),
                    (1.5, 0.73, 0.44),
                    (3.0, 0.73, 0.77),
                    (4.0, 0.8906, 0.66),
                    (6.0, 0.73, 0.44),
                    (8.0, 0.8103, 0.66),
                    (9.5, 0.8103, 0.44),
                    (11.0, 0.8103, 0.77),
                    (12.0, 0.73, 0.66),
                    (14.0, 0.8103, 0.44),
                    (16.0, 0.8906, 0.66),
                    (17.5, 0.8906, 0.44),
                    (19.0, 0.8906, 0.77),
                    (20.0, 0.8103, 0.66),
                    (22.0, 0.8906, 0.44),
                    (24.0, 0.73, 0.66),
                    (25.5, 0.73, 0.44),
                    (27.0, 0.73, 0.77),
                    (28.0, 0.8906, 0.66),
                    (30.0, 0.73, 0.44),
                    (32.0, 0.8103, 0.66),
                    (33.5, 0.8103, 0.44),
                    (35.0, 0.8103, 0.77),
                    (36.0, 0.73, 0.66),
                    (38.0, 0.8103, 0.44),
                    (40.0, 0.8906, 0.66),
                    (41.5, 0.8906, 0.44),
                    (43.0, 0.8906, 0.77),
                    (44.0, 0.8103, 0.66),
                    (46.0, 0.8906, 0.44),
                    (48.0, 0.73, 0.66),
                    (49.5, 0.73, 0.44),
                    (51.0, 0.73, 0.77),
                    (52.0, 0.8906, 0.66),
                    (54.0, 0.73, 0.44),
                    (56.0, 0.8103, 0.66),
                    (57.5, 0.8103, 0.44),
                    (59.0, 0.8103, 0.77),
                    (60.0, 0.73, 0.66),
                    (62.0, 0.8103, 0.44),
                ],
                [
                    (0.08, "ferro", -0.31, 0.042, 0.7),
                    (2.08, "ferro", -0.31, 0.042, 0.84),
                    (4.08, "ferro", -0.31, 0.042, 0.7),
                    (6.08, "ferro", -0.31, 0.042, 0.84),
                    (8.08, "ferro", -0.31, 0.042, 0.7),
                    (12.08, "ferro", -0.31, 0.042, 0.7),
                    (14.08, "ferro", -0.31, 0.042, 0.84),
                    (16.08, "ferro", -0.31, 0.042, 0.7),
                    (18.08, "ferro", -0.31, 0.042, 0.84),
                    (20.08, "ferro", -0.31, 0.042, 0.7),
                    (22.08, "ferro", -0.31, 0.042, 0.84),
                    (24.08, "ferro", -0.31, 0.042, 0.7),
                    (28.08, "ferro", -0.31, 0.042, 0.7),
                    (30.08, "ferro", -0.31, 0.042, 0.84),
                    (32.08, "ferro", -0.31, 0.042, 0.7),
                    (34.08, "ferro", -0.31, 0.042, 0.84),
                    (36.08, "ferro", -0.31, 0.042, 0.7),
                    (38.08, "ferro", -0.31, 0.042, 0.84),
                    (40.08, "ferro", -0.31, 0.042, 0.7),
                    (44.08, "ferro", -0.31, 0.042, 0.7),
                    (46.08, "ferro", -0.31, 0.042, 0.84),
                    (48.08, "ferro", -0.31, 0.042, 0.7),
                    (50.08, "ferro", -0.31, 0.042, 0.84),
                    (52.08, "ferro", -0.31, 0.042, 0.7),
                    (54.08, "ferro", -0.31, 0.042, 0.84),
                    (56.08, "ferro", -0.31, 0.042, 0.7),
                    (60.08, "ferro", -0.31, 0.042, 0.7),
                    (62.08, "ferro", -0.31, 0.042, 0.84),
                ],
                1.04,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "08_Inversa",
            phrase(
                64,
                [
                    (
                        "arpa",
                        -0.34,
                        0.06,
                        1,
                        0.47,
                        "45 40 - 41 38 - - 36 43 38 - 40 36 - - 34 41 36 - 38 34 - - 33 40 36 - 38 33 - - - 45 40 - 41 38 - - 36 43 38 - 40 36 - - 34 41 36 - 38 34 - - 33 40 36 - 38 33 - - - ",
                    ),
                    (
                        "pizz",
                        0.38,
                        0.14,
                        0.5,
                        0.41,
                        "- - 57 52 - - 53 - 50 - 48 - - 53 50 - - - 55 50 - - 52 - 48 - 46 - - 52 48 - - - 53 48 - - 50 - 46 - 45 - - 50 46 - - - 52 48 - - 50 - 45 - 46 - - 50 45 - - - 57 52 - - 53 - 50 - 48 - - 53 50 - - - 55 50 - - 52 - 48 - 46 - - 52 48 - - - 53 48 - - 50 - 46 - 45 - - 50 46 - - - 52 48 - - 50 - 45 - 46 - - 50 45 - ",
                    ),
                ],
                [
                    (1.0, 1.0492, 0.33),
                    (1.5, 0.86, 0.77),
                    (2.5, 1.0492, 0.44),
                    (4.0, 1.0492, 0.66),
                    (6.0, 0.86, 0.44),
                    (7.0, 1.0492, 0.88),
                    (9.0, 0.86, 0.33),
                    (9.5, 0.9546000000000001, 0.77),
                    (10.5, 0.86, 0.44),
                    (12.0, 0.86, 0.66),
                    (14.0, 0.9546000000000001, 0.44),
                    (15.0, 0.86, 0.88),
                    (17.0, 0.9546000000000001, 0.33),
                    (17.5, 1.0492, 0.77),
                    (18.5, 0.9546000000000001, 0.44),
                    (20.0, 0.9546000000000001, 0.66),
                    (22.0, 1.0492, 0.44),
                    (23.0, 0.9546000000000001, 0.88),
                    (25.0, 1.0492, 0.33),
                    (25.5, 0.86, 0.77),
                    (26.5, 1.0492, 0.44),
                    (28.0, 1.0492, 0.66),
                    (30.0, 0.86, 0.44),
                    (31.0, 1.0492, 0.88),
                    (33.0, 0.86, 0.33),
                    (33.5, 0.9546000000000001, 0.77),
                    (34.5, 0.86, 0.44),
                    (36.0, 0.86, 0.66),
                    (38.0, 0.9546000000000001, 0.44),
                    (39.0, 0.86, 0.88),
                    (41.0, 0.9546000000000001, 0.33),
                    (41.5, 1.0492, 0.77),
                    (42.5, 0.9546000000000001, 0.44),
                    (44.0, 0.9546000000000001, 0.66),
                    (46.0, 1.0492, 0.44),
                    (47.0, 0.9546000000000001, 0.88),
                    (49.0, 1.0492, 0.33),
                    (49.5, 0.86, 0.77),
                    (50.5, 1.0492, 0.44),
                    (52.0, 1.0492, 0.66),
                    (54.0, 0.86, 0.44),
                    (55.0, 1.0492, 0.88),
                    (57.0, 0.86, 0.33),
                    (57.5, 0.9546000000000001, 0.77),
                    (58.5, 0.86, 0.44),
                    (60.0, 0.86, 0.66),
                    (62.0, 0.9546000000000001, 0.44),
                    (63.0, 0.86, 0.88),
                ],
                [],
                1.83,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(
        (
            "09_Santuario",
            phrase(
                64,
                [
                    (
                        "fiato",
                        -0.31,
                        0.57,
                        2,
                        0.27,
                        "50/2 - - - - - 45 - - - 48/2 - - - - - 41/2 - - - 40 - - - - 38/2 - - - - - -",
                    ),
                    ("viola", 0.37, 2.1, 4, 0.1, "45 - - 40 - - - - 38 - - - 33 - - -"),
                ],
                [],
                [],
                2.96,
                True,
            ),
            -28,
            True,
        )
    )
    items.append(
        (
            "10_Cuore",
            phrase(
                64,
                [
                    (
                        "arco",
                        -0.28,
                        0.12,
                        2,
                        0.52,
                        "38 41 40 45 36 40 38 43 34 38 36 41 33 36 34 40 38 41 40 45 36 40 38 43 34 38 36 41 33 36 34 33",
                    ),
                    (
                        "corno",
                        0.27,
                        0.16,
                        4,
                        0.36,
                        "45/2 - 43/2 - 41/2 - 40/2 - 38 41 36 40 34 38 33/2 -",
                    ),
                ],
                [
                    (0, 0.63, 0.77),
                    (1, 0.6993, 0.44),
                    (4, 0.6993, 0.55),
                    (5, 0.7686, 0.44),
                    (8, 0.7686, 0.77),
                    (9, 0.63, 0.44),
                    (12, 0.63, 0.55),
                    (13, 0.6993, 0.44),
                    (16, 0.6993, 0.77),
                    (17, 0.7686, 0.44),
                    (20, 0.7686, 0.55),
                    (21, 0.63, 0.44),
                    (24, 0.63, 0.77),
                    (25, 0.6993, 0.44),
                    (28, 0.6993, 0.55),
                    (29, 0.7686, 0.44),
                    (32, 0.7686, 0.77),
                    (33, 0.63, 0.44),
                    (36, 0.63, 0.55),
                    (37, 0.6993, 0.44),
                    (40, 0.6993, 0.77),
                    (41, 0.7686, 0.44),
                    (44, 0.7686, 0.55),
                    (45, 0.63, 0.44),
                    (48, 0.63, 0.77),
                    (49, 0.6993, 0.44),
                    (52, 0.6993, 0.55),
                    (53, 0.7686, 0.44),
                    (56, 0.7686, 0.77),
                    (57, 0.63, 0.44),
                    (60, 0.63, 0.55),
                    (61, 0.6993, 0.44),
                ],
                [],
                1.57,
                True,
            ),
            -23,
            True,
        )
    )
    items.append(("11_Prova_miniere", read("windup"), -21, False))
    export(
        out,
        items,
        [
            ("01_Catacombe", 0, 8.43, 0, 0.25, 0.55, 0, False),
            ("02_Foresta", 8, 16.43, 0, 0.25, 0.55, 0, False),
            ("03_Miniere", 16, 24.43, 0, 0.25, 0.55, 0, False),
            ("04_Sommerso", 24, 32.43, 0, 0.25, 0.55, 0, False),
            ("05_Cristallo", 32, 40.43, 0, 0.25, 0.55, 0, False),
            ("06_Necropoli", 40, 48.43, 0, 0.25, 0.55, 0, False),
            ("07_Fucine", 48, 56.43, 0, 0.25, 0.55, 0, False),
            ("08_Inversa", 56, 64.43, 0, 0.25, 0.55, 0, False),
            ("09_Santuario", 64, 69.16, 0, 0.25, 0.55, 0, False),
            ("10_Cuore", 72, 80, 0, 0.25, 0.55, 0, False),
            ("11_Prova_miniere", 19.06, 19.36, 0, 0.003, 0.018, 0, True),
        ],
        80,
        [
            (0, "4.1 - Catacombe"),
            (8, "4.1 - Foresta"),
            (16, "4.1 - Miniere"),
            (24, "4.1 - Sommerso"),
            (32, "4.1 - Cristallo"),
            (40, "4.1 - Necropoli"),
            (48, "4.1 - Fucine"),
            (56, "4.1 - Inversa"),
            (64, "4.1 - Santuario"),
            (69.2, "4.1 - Prima della parola"),
            (72, "4.1 - Cuore"),
        ],
        [(18.94, 19.5, 10), (68.01, 70.99, 10)],
    )


BLOCCHI = {
    "01": blocco_01,
    "02": blocco_02,
    "03": blocco_03,
    "04": blocco_04,
    "05": blocco_05,
    "06": blocco_06,
    "07": blocco_07,
    "08": blocco_08,
    "09": blocco_09,
    "10": blocco_10,
    "11": blocco_11,
    "12": blocco_12,
    "13": blocco_13,
    "14": blocco_14,
    "15": blocco_15,
    "16": blocco_16,
    "17": blocco_17,
    "18": blocco_18,
    "19": blocco_19,
    "20": blocco_20,
    "21": blocco_21,
}
