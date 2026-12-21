"""Varn, il continente addormentato. Genera gli quattordici pezzi della posa in GolaVarn.cpp.

Eseguibile con Python 3.10+ o con quello di Blender. Nessun accesso di rete.
Le misure sono in metri. Davanti è -Y, il dorso delle mani è +Z in posa locale.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau
from pathlib import Path

from varn_pietra import Stone, Z, add, sub, mul, spot, grain


def ruin(m, p, radius, height, broken=False):
    """Campanile a cuspide dei tempi precedenti alla fondazione di Soglia."""
    x, y, z = p
    r, h = radius, height
    m.form("Torre", [(x, y, z+dz*h, r*k, r*k) for dz, k in
            ((-.18, 1.15), (.02, 1.05), (.43, .83), (.78, .8), (.82, 1.), (.86, .98))],
           8, sharp=.35, rough=.047)
    m.form("Basalto", [(x, y, z+h*dz, r*k, r*k) for dz, k in
            ((.62, .83), (.64, .93), (.67, .93), (.69, .81))], 8, sharp=.31)
    for d in (-1, 1):
        m.tube("Ombra", [(x+d*.31*r, y-.83*r, z+h*dz) for dz in (.38, .52, .57)],
               [(.14*r, .13*r), (.14*r, .14*r), (.025*r, .03*r)], 6, sharp=.25)
    if broken:
        for i in range(3):
            m.spur("Torre", (x+(i-1)*r*.58, y, z+h*.77), (x+(i-.75)*r*.58, y-.2*r, z+h*(1+.11*i)),
                   r*.33)
    else:
        m.spur("Carbone", (x, y, z+h*.81), (x+.26*r, y-.31*r, z+1.35*h), r*1.04, n=8)
        m.spur("Bronzo", (x+.18*r, y-.26*r, z+1.29*h), (x+.24*r, y-.3*r, z+1.46*h), r*.12)


def fissure(m, path, width=.18):
    """La vena di calore ha una gola più larga di roccia vetrificata."""
    m.tube("Carbone", path, width*1.72, 6, rough=.14)
    m.tube("Vena", [add(p, (0, -width*1.19, 0)) for p in path],
           [width*(.23 if i in (0, len(path)-1) else 1.) for i in range(len(path))], 6, rough=.11)


def rib(m, side, i, pivot=(0, 0, 0)):
    h = 68.-6.3*i
    w = (24.4, 27.1, 27.25, 26.4, 25.25, 23.3)[i]
    front = (21.5, 23.6, 23.5, 21.8, 20.95, 19.8)[i]
    y = (2.45, 1.85, 1.3, .7, .45, .05, -.13, -.28)
    x = (.081, .255, .495, .73, .935, 1.018, .91, .61)
    z = (.0, -1.6, -2.35, -1.7, .55, 3.6, 6.1, 7.1)
    path = [sub((side*w*x[j], -front*(.97, 1., .966, .804, .49, .08, -.36, -.62)[j],
                 h+z[j]+.105*y[j]*side), pivot) for j in range(len(x))]
    m.tube("Torre" if i >= 4 else "Osso", path,
           [(1.2, 1.08), (2.27, 1.97), (2.53, 2.5), (2.5, 2.42),
            (2.12, 2.71), (2.21, 2.37), (1.81, 1.88), (.52, .58)], 13,
           axis=Z, sharp=.69, rough=.066, tile=5.1)
    m.tube("Sale" if i < 3 else "Osso",
           [add(path[j], (side*d, e, 1.13)) for j, (d, e) in
            enumerate(((.04, -.38), (0., -1.5), (1., -1.85), (1.2, -1.54), (1.73, -.76), (1.65, -.3)))],
           [.12, .43, .71, .66, .35, .08], 6, rough=.1)
    if i in (1, 2, 4):
        for j in (2, 3):
            p = add(path[j], (side*.72, -1.2, -.69))
            m.spur("Osso", p, add(p, (side*.76, -1.33, -2.3-(i+j)%3*.69)), .84)
    if i == 2:
        for v in (.25, .6):
            p = spot(path[2], path[3], v)
            m.tube("Bronzo", [add(p, (-side*.52, -.11, 0)), add(p, (side*.55, .1, 0))],
                   [(2.86, 2.89), (2.79, 2.89)], 12, axis=Z, rough=.041)
    if i != 4:
        j = (1, 3, 2)[i%3]
        p = add(path[j], (side*.37, -2.02 if j < 3 else -1.32, .03))
        m.tube("Basalto", [add(p, (side*.86, .11, 1.8)), add(p, (side*.24, -.35, .29)),
               add(p, (side*.52, -.39, -.14)), add(p, (-side*.36, .12, -1.72))],
               [.067, .163, .134, .05], 5, rough=.18)


RIB_PIVOT = (12., -22., 53.)


def body():
    m = Stone("VarnBusto")
    rows = [(-21, 28., 23., 3.), (-3., 25., 21., 3.), (11., 20., 16., 1.), (21., 21., 16.8, .2),
            (33., 22.8, 19., .5), (45., 24., 20., .6), (54., 26., 22., 1.1),
            (62., 26., 23., 1.7), (69., 27., 21.2, 1.65), (73., 28., 19.5, 1.85),
            (77., 24., 16.9, 2.1), (80., 17., 13.6, 2.), (84., 12., 11., .65),
            (92., 11.6, 10.1, -.4), (97., 10.9, 9.84, -1.5)]
    m.form("Basalto", [(0., dy, z, x, y) for z, x, y, dy in rows], 38, rough=.04, tile=7.)
    m.form("Carbone", [(0., y, z, x, r) for z, x, r, y in
           ((32., 2.5, 2., -16.), (44., 5.3, 3.8, -18.2), (60., 6.8, 4.7, -20.),
            (69., 5.2, 4.8, -19.), (74., 3.1, 2.4, -15.1))], 18, rough=.057)
    for s in (-1, 1):
        for i in range(6):
            if (s, i) != (1, 2):
                rib(m, s, i)
        # Innesti di scisto sullo sterno. La terza costola ricade verso l'esterno.
        for i in range(6):
            h = 68.-6.3*i
            f = (21.5,23.6,23.5,21.8,20.95,19.8)[i]
            m.spur("Basalto", (s*1.35,-f+1.6,h+1.96), (s*4.86,-f-1.42,h-2.67),
                   1.45, lean=(s*.28, -.66, .38), n=7)
            m.spur("Torre", (s*2.35,-f+.72,h+1.8), (s*3.47,-f-2.21,h-.53),
                   .8, n=5)
        for j in range(3):
            m.tube("Carbone" if j == 1 else "Torre",
                   [(s*(6.+j*2.4), -15.1, 69.), (s*(4.+j*1.76), -14.6+j, 77.3),
                    (s*(2.44+j*2.12), -12.73+j*.63, 83.6), (s*(3.28+j*1.8), -12., 92.4)],
                   [.86, 1.55, 1.73, 1.2], 8, rough=.072, faceted=True)
        for i in range(4):
            y = -14.1+i*3.1
            x = s*(29.+2.07*i)
            h = 76.8+.74*i
            m.spur("Basalto" if i%2 else "Torre", (x-2.*s, y+1., h+.47), (x+3.99*s, y-2., h-5.8),
                   2.84, n=7)
        m.tube("Vena", [(s*x, y, z) for x, y, z in
               ((.32, -19., 34.), (1.3, -22., 45.), (2.15, -24., 52.), (.9, -24.8, 58.),
                (2.4, -23.9, 65.), (1.2, -22.8, 70.), (1.5, -17.9, 73.))],
               [.09, .47, .24, .69, .38, .55, .06], 8)
        m.tube("Torre", [(s*x, y, h) for x, y, h in
               ((3., -15., 71.), (9., -18., 72.5), (20., -16.3, 73.7), (26., -13., 76.),
                (32., -6.8, 76.6), (33., .8, 70.))],
               [1.24, 3.33, 3.65, 4.35, 4.1, 2.8], 12, axis=Z, rough=.091, sharp=.59)
        m.tube("Osso", [(s*x, y, h) for x, y, h in
               ((4., -13., 70.), (13.7, -10., 78.), (11.4, -3.2, 87.), (10., .71, 95.))],
               [1.72, 3.01, 2.34, 1.1], 12, rough=.074, sharp=.68)
        m.bulb("Basalto", (s*28., -.2, 71.), (13.4, 13., 11.34), 21, 11, rough=.059)
        for i in range(5):
            x = s*(16.9+3.45*i)
            z = 78.9+3.66*sin(.83*i)
            m.spur("Torre", (x, 3., z-7.6), (x+s*(1.9+i*.65), 4.37, z+5.25+3.2*sin(7.*i+s)),
                   3.97, lean=(s*.35, 1.1, 0), n=8)
        for i in range(4):
            ruin(m, (s*(18.7+4.33*i), 1.24+2.01*sin(4*i+s), 81.+1.78*sin(i)), 1.43+.4*sin(i+s),
                 6.7+2.97*cos(4.76*i+s), (i+s)%3 == 0)
        for i in range(7):
            p = (s*(8+2.37*i), -14.47+.86*i, 9.+1.86*i)
            m.tube("Torre" if i%2 else "Basalto", [p, add(p, (-s*1.8, -2.5, 8.52)),
                   add(p, (s*1.2, -3.7, 16.)), add(p, (s*2.15, -.5, 25.))],
                   [2.41, 3.21, 2.98, 1.83], 9, rough=.118)
    for j in range(8):
        y = -17.1-3.1*sin(j*.46)
        m.form("Torre", [(0., y+.4, 7.+3.8*j, 5.31, 1.07),
                         (0., y, 10.+3.8*j, 5., 2.68), (0., y+.7, 12.73+3.8*j, 1.78, 1.03)],
               10, sharp=.59, rough=.079)
    m.tube("Bronzo", [(0, -22.59, 49.3), (0, -25., 55.8), (0, -25.62, 61.5),
                       (0, -24.1, 66.61), (0, -21.4, 74.4)], [.31, .75, .68, 1.03, .15], 8)
    return m


def loose_rib():
    m = Stone("VarnCostola")
    rib(m, 1, 2, RIB_PIVOT)
    return m


def diadem(m, s):
    """Una cinta urbana spezzata. La frattura sale sopra l'occhio sinistro."""
    path = [(s*x, y, z) for x, y, z in
            ((.04, -17.9, 26.9), (4.4, -17.6, 27.1), (10.4, -15.36, 28.5),
             (14.17, -11.2, 30.1), (17., -4., 30.9), (16., 3., 29.5), (11., 9.6, 29.))]
    m.tube("Bronzo", path, [(1.4, .44), (1.07, .48), (1.36, .51), (1.17, .49),
                            (1.36, .51), (1.1, .49), (.88, .22)], 10, axis=Z, sharp=.35)
    m.tube("Verderame", [add(p, (s*.19, -.19, .23)) for p in path], .39, 8)
    for i in range(1, 5):
        x, y, z = path[i]
        m.bulb("Bronzo", (x+s*.22, y-.5, z), (.52, .43, .52), 8, 4)
        m.spur("Osso" if i != 2 else "Sale", (x*.89, y+.68, z-1.6),
               (x*1.17, y+1.89, z+5.+1.68*i+3.1*cos(s+i*1.6)), 2.46, n=7)
    for j in range(3):
        x, y, z = path[j+1]
        m.spur("Bronzo", (x*.99, y-.12, z+.51), (x, y-.43, z+3.5+cos(s*4+j)*2.1), .34)


def eye(m, s):
    # La cavità e l'arcata rimangono in rilievo anche con esposizione notturna.
    m.bulb("Carbone", (s*8.95, -14.91, 20.25), (6.2, 3.19, 4.65), 20, 10, rough=.049)
    m.bulb("Ombra", (s*8.35, -16.9, 20.24), (5.16, 1.84, 3.32), 20, 9)
    m.bulb("Vena", (s*8.05, -17.68, 20.05), (3.68, 1.68, 2.08), 24, 11, rough=.008)
    m.bulb("Occhio", (s*7.81, -19.08, 19.98), (1.62, .91, 1.68), 21, 12, rough=.004)
    m.bulb("Ombra", (s*7.82, -19.86, 19.98), (.51, .23, 1.56), 14, 8, rough=.0)
    for k in range(29):
        th = tau*k/29
        x, z = cos(th), sin(th)
        p = (s*(7.81+.57*x), -19.93, 19.98+.82*z)
        q = (s*(7.81+1.55*x), -19.31, 19.98+1.58*z)
        mat = "Fiamma" if k%4 == 1 else "Vena"
        m.tube(mat, [p, add(spot(p, q, .53), (.04, -.22, .026)), q],
               [.022, .051+.018*sin(3*k), .013], 5)
    m.bulb("Fiamma", (s*7.19, -19.87, 20.59), (.21, .17, .18), 9, 5, rough=.0)
    for j in range(2):
        m.tube("Carbone" if j == 0 else "Torre", [(s*x, y+.1*j, z-.47*j) for x, y, z in
               ((3.91, -18.14, 19.55), (6.59, -19.19, 18.42), (9.67, -18.97, 18.47),
                (11.41, -18.1, 19.72), (13.57, -15.42, 21.63))],
               [.23, .42, .39, .31, .19], 8, rough=.057)
    m.tube("Torre", [(s*x, y, z) for x, y, z in
           ((2.64, -18., 22.06), (4.62, -19.32, 21.02), (6.95, -19.77, 21.58),
            (9.61, -19.31, 22.42), (11.46, -18.28, 22.86), (14.63, -15.68, 23.61))],
           [1.32, .64, .77, .97, .87, .4], 9, rough=.047, sharp=.65)
    m.tube("Carbone", [(s*x, y, z) for x, y, z in
           ((2.5, -17.3, 21.), (6.01, -18.6, 21.63), (10.7, -17.74, 22.87), (15.5, -12.02, 23.89))],
           [1.32, .94, 1.05, 2.4], 10, rough=.044)
    ridge = [(s*x, y, z) for x, y, z in
             ((1., -15.8, 24.9), (3.7, -18.3, 23.1), (8.4, -17.83, 24.27),
              (12.29, -15.16, 25.11), (16.71, -9.93, 26.21), (18.2, -2.13, 26.33))]
    m.tube("Osso", ridge, [1.68, 2.31, 2.4, 2.51, 2.42, .84], 12, rough=.076, sharp=.62)
    m.tube("Sale", [add(p, (s*.15, -1.84, -.32)) for p in ridge[:5]],
           [.3, .65, .56, .8, .21], 7, rough=.073)
    for k in range(7):
        a = spot(ridge[1+k//3], ridge[2+k//3], (k%3)*.33)
        m.spur("Torre" if (k+s)%3 else "Osso", add(a, (0., -.8, -.3)),
               add(a, (s*(1.9+.41*cos(k)), -1.58, 2.34+1.35*sin(k+s))), 1.1-.05*k, n=6)
    cheek = [(s*x, y, z) for x, y, z in
             ((3.85, -16.21, 17.68), (7.59, -17.44, 16.97), (11.52, -15.9, 17.4),
              (15.51, -12.8, 19.5), (16.93, -7.31, 21.13))]
    m.tube("Torre", cheek, [.65, 1.2, 1.45, 2.21, 2.1], 12, rough=.078)
    m.tube("Sale", [add(p, (s*.12, -.87, .31)) for p in cheek], [.16, .37, .39, .54, .12], 7)
    fissure(m, [(s*x, y, z) for x, y, z in ((9.4, -18.6, 17.52), (9., -18.9, 16.1),
            (10.6, -18.62, 14.19), (9.94, -18.48, 12.62), (10.66, -17.31, 11.61))], .11)


def head():
    m = Stone("VarnTesta")
    m.form("Basalto", [(0., y, z, a, b) for z, y, a, b in
           ((-2., 4.1, 7.3, 7.3), (3., 3.6, 11.1, 10.1), (9., 2.2, 14.6, 12.2),
            (13.7, .61, 15.6, 15.29), (18., .4, 16.6, 16.01), (24., -.2, 17., 16.43),
            (28.2, .5, 16.82, 16.85), (33., 2., 14.37, 14.5), (36.2, 2.42, 10.67, 10.4),
            (38., 2.57, 5.36, 5.7), (38.44, 2.86, 1.59, 2.6))], 34, rough=.034, tile=5.)
    # La gola arretra dietro i denti anche a mandibola aperta.
    m.bulb("Ombra", (0., -10.21, 6.73), (11.05, 5.86, 7.52), 27, 11)
    m.bulb("Carbone", (0., -14.4, 5.35), (7.78, 2.5, 5.), 24, 8)
    m.bulb("Ombra", (0., -15.7, 5.92), (6.18, 1.82, 4.06), 24, 8)
    upper = [(-12., -10.5, 11.63), (-9.8, -15.6, 11.68), (-5.8, -18.5, 12.32),
             (0., -19.1, 12.41), (5.8, -18.5, 12.32), (9.8, -15.6, 11.68), (12., -10.5, 11.63)]
    m.tube("Osso", upper, [2.77, 2.27, 2.44, 2.51, 2.21, 2.35, 2.72], 14,
           axis=Z, rough=.056, sharp=.57)
    m.tube("Carbone", [add(p, (0, -.54, -1.36)) for p in upper], [1.61, 1.47, 1.23, 1.36, 1.35, 1.4, 1.5], 10)
    for j in range(14):
        t = (j-6.5)/6.7
        a, b = 11.22*t, -19.52+5.04*t*t+1.46*t**6
        depth = 2.17 + .53*sin(j*4.8)+(2.26 if j in (2, 11) else 0.)
        m.spur("Sale" if j%4 else "Osso", (a, b, 11.8+.41*sin(4*j)),
               (a*.96+.22*sin(j), b-.78, 10.52-depth), .89, lean=(.09, -.12, .12), n=7)
    for s in (-1, 1):
        m.tube("Vena", [(s*x, y, z) for x, y, z in
               ((2.2, -15.64, 1.3), (4.85, -16.3, 3.04), (5.56, -16.55, 5.16),
                (4., -16.48, 7.97), (2., -16., 9.41))], [.17, .31, .54, .41, .11], 8)
        m.tube("Torre", [(s*x, y, z) for x, y, z in
               ((9.13, -17., 11.25), (12.31, -14.88, 14.83), (15., -11.64, 16.82),
                (16.3, -6.2, 17.38), (15.12, 1., 12.4))], [1.84, 2.96, 3.08, 3., 2.35], 12, rough=.086, sharp=.66)
        for k in range(4):
            x = s*(12.+k*1.51)
            y = -14.+2.13*k
            m.spur("Osso" if (k+s)%3 else "Torre", (x, y, 16.+.8*k), (x+s*(1.71+k*.24), y-1.28, 8.86-1.42*k),
                   1.73+.16*k, lean=(.54*s, -.27, .33), n=8)
        for j in range(7):
            p = (s*(3.38+j*.91), -19.96+.36*j, 13.24+.44*cos(j))
            m.spur("Osso" if j%2 else "Torre", p,
                   add(p, (s*(.23+.085*j), -1.33, -1.45-.34*sin(j))), .66, n=6)
        m.tube("Torre", [(s*x, y, z) for x, y, z in
               ((14.33, 1.44, 15.), (17.52, 1., 20.), (18.4, 1.83, 23.1),
                (20.36, 6.73, 28.1), (21.5, 9.44, 31.52))],
               [2.2, 2.7, 3.1, 2.16, .3], 8, sharp=.6)
        for i in range(3):
            m.spur("Torre", (s*(15.03+.31*i), 3.3+1.92*i, 18.), (s*(17.59+i), 8.2+i*2.15, 3.78+1.38*i),
                   2.53, n=9)
        eye(m, s)
        diadem(m, s)
        ruin(m, (s*9.39, .88, 34.6), 2.08, 5.1 if s < 0 else 8.2, s < 0)
    # La fenditura sulla radice del naso risale fino alla corona.
    m.form("Torre", [(0., y, z, a, b) for z, y, a, b in
           ((12.71, -19., .73, 1.33), (13.55, -19.55, 3.28, 2.09), (14.87, -19.65, 3.64, 3.31),
            (16.21, -19.36, 2.73, 3.03), (20.7, -17.4, 2., 2.47), (25.31, -16.64, 2.87, 2.75),
            (28.8, -16.2, 1.36, 1.19))], 12, sharp=.74, rough=.057)
    for s in (-1, 1):
        m.bulb("Carbone", (s*2.14, -21.36, 14.03), (1.04, .62, .68), 10, 5)
    fissure(m, [(.37, -19.28, 23.77), (.89, -19.5, 25.69), (-.61, -18.68, 28.21),
                (-.1, -17.15, 30.55), (-1.84, -15.13, 33.25), (-1.4, -12., 35.6)], .21)
    for i in range(8):
        x = i*2.72-9.31
        y = -4.-3.5*cos(x*.21)
        m.spur("Torre" if i%2 else "Osso", (x, y, 31.), (x*1.26, y+1.34, 37.5+4.4*cos(2*i+1.4)),
               2.31, n=7)
    return m


def jaw():
    m = Stone("VarnMandibola")
    p = [(x, y, z) for x, y, z in
         ((-12., 1., .2), (-12., -5., -2.), (-10., -11.43, -4.11), (-6., -15., -5.3),
          (0., -16.1, -5.71), (6., -15., -5.3), (10., -11.43, -4.11), (12., -5., -2.), (12., 1., .2))]
    m.tube("Torre", p, [2.4, 2.83, 2.76, 2.85, 3.03, 2.85, 2.76, 2.83, 2.4], 16, axis=Z,
           sharp=.64, rough=.071)
    m.tube("Carbone", [add(a, (0., .66, 1.34)) for a in p], 1.33, 10, axis=Z)
    m.bulb("Ombra", (0., -9.9, -4.6), (9.71, 6.69, 1.64), 20, 7)
    for j in range(12):
        t = (j-5.5)/5.8
        a, b = 10.17*t, -15.58+3.21*t*t+1.35*t**6
        h = -4.38+1.41*t*t
        m.spur("Osso" if j%3 else "Sale", (a, b, h), (a*1.05, b-1.07, h+2.63+.54*cos(4.16*j)),
               .91, n=7)
    for i in range(15):
        f = (i-7)/7
        x, y = 10.86*f, -17.55+5.2*f*f
        l = 4.58+5.44*(1-abs(f))+1.36*sin(4.75*i)
        m.spur(("Torre", "Osso", "Sale", "Torre")[i%4], (x, y, -4.11+f*f), (x*1.1, y+1.65, -5.12-l),
               1.33 if i%2 else 1.72, lean=(.17, -.76, -.25), n=8)
    m.tube("Bronzo", [(-4.3, -18.39, -5.63), (-2.15, -19.32, -6.07), (.0, -19.66, -6.61),
                      (2.15, -19.32, -6.07), (4.3, -18.39, -5.63)], [.23, .4, .54, .4, .23], 7)
    return m


def arm(s):
    m = Stone("VarnOmero" + ("D" if s > 0 else "S"))
    m.tube("Basalto", [(s*x, -d, z) for x, d, z in
           ((0, -7, 0), (0, 0, 0), (1.2, 8, .8), (.86, 15, 1.04), (0, 25, .48),
            (-.88, 32, -.21), (-.38, 42, .1), (0, 52, 0), (0, 57, 0))],
           [(6., 6.), (11.4, 10.8), (12., 11.9), (10.3, 10.4), (9., 9.5), (9.1, 8.67),
            (7.2, 7.1), (8.44, 8.22), (4.8, 4.)], 22, rough=.064, tile=6.)
    m.tube("Torre", [(.51*s, -6., 3.2), (1.67*s, -17.11, 6.62), (1.34*s, -29., 6.43),
                     (1.13*s, -39.4, 5.26), (-.4*s, -49., 2.67)],
           [(6., 3.), (6.2, 5.21), (6.67, 5.), (4.37, 3.84), (1.83, 1.33)], 14, rough=.077)
    for i in range(5):
        d = 2.2+i*4.43
        m.spur("Osso" if i%2 else "Torre", (s*5.31, -d, 6.1), (s*(12.42+1.67*sin(i+2*s)), 3.-d, 14.9-i*.97),
               3.37-.27*i, n=8)
    for j in range(3):
        m.tube("Osso" if j == 2 else "Torre",
               [(s*(6.-j*4.), -17., 4.12), (s*(7.51-5.3*j), -28., 6.89),
                (s*(6.61-5.35*j), -35.1, 5.87), (s*(5.2-4.1*j), -43.9, 3.5),
                (s*(5.87-4.18*j), -51., .98)], [1., 1.85, 1.67, 1.45, .62], 8, rough=.081)
    fissure(m, [(-7.*s, -10., 8.8), (-7.81*s, -14., 7.8), (-7.05*s, -17., 7.9),
                (-8.17*s, -26., 6.24), (-7.14*s, -31., 6.86)], .26)
    m.bulb("Torre", (0., -52., 0.), (8.42, 8.51, 8.36), 17, 8, rough=.062)
    return m


def forearm(s):
    m = Stone("VarnAvambraccio" + ("D" if s > 0 else "S"))
    m.tube("Basalto", [(0., -d, z) for d, z in
           ((-4., .1), (0, 0), (9., 1.47), (18., 1.14), (26., .89), (36., .12),
            (46., 0.), (55., 0.), (61., 0.), (64., -.2))],
           [(6.1, 5.6), (8.31, 7.32), (10.78, 9.63), (10.52, 9.09), (9.83, 9.3), (8.24, 7.28),
            (7., 6.21), (6.45, 5.38), (6.23, 5.36), (4.2, 4.48)], 22, rough=.053, tile=5.)
    for j in (-1, 0, 1):
        m.tube("Torre", [(x*s*j, -d, z-1.42*abs(j)) for x, d, z in
               ((5., 1.7, 5.13), (6.91, 13., 8.83), (6.91, 22., 8.14),
                (5.79, 32., 7.39), (4.78, 43., 5.21), (4., 49., 4.24))],
               [1.71, 3.16, 3.25, 2.64, 1.89, .97], 11, rough=.087, sharp=.65)
        for k in range(3):
            start = (s*j*6.43, -9.-k*9.41, 5.79)
            m.spur("Osso" if k != 1 else "Torre", start,
                   add(start, (s*j*(5.2-k*.86), 6.54, 8.23-k*1.72+sin((k+j+s)*3))),
                   2.43-.13*k, n=8)
    # Tre fasce superstiti del vincolo di bronzo.
    for i, d in enumerate((46., 49., 54.)):
        width = 1.27 if i != 1 else 2.61
        r = 8.65-.57*i
        m.tube("Bronzo" if i != 1 else "Verderame", [(0., -d+width, .1), (0., -d, .1),
               (0., -d-width, .1)], [(r*.97, r*.82), (r*1.05, r*.9), (r*.97, r*.82)],
               20, rough=.024)
    for j in range(11):
        a = tau*j/11.
        m.bulb("Bronzo", (8.07*cos(a), -49.21, 6.99*sin(a)), (.73, .79, .73), 7, 4)
        if j%2 == 0:
            normal = (cos(a), 0., sin(a))
            p = (7.41*cos(a), -44.62, 6.39*sin(a))
            m.spur("Bronzo", p, add(p, add(mul(normal, 2.5), (0., 4.65+j*.17, 0.))), 1.02, n=6)
    for i in range(4):
        x = (i-1.5)*2.8
        m.tube("Osso", [(x, -55., 2.55), (x*.92, -59., 4.56), (x*1.06, -62., 2.76)],
               [.66, .97, .35], 7)
    return m


def palm(s):
    m = Stone("VarnMano" + ("D" if s > 0 else "S"))
    m.tube("Basalto", [(0., -d, z) for d, z in ((-3., 0.), (1., 0.), (5., .14), (10., .11),
           (13.7, -.21), (16.1, -.62))], [(5.44, 4.14), (6.47, 5.24), (8.12, 5.18),
           (10.32, 4.69), (10.13, 3.96), (8.81, 2.91)], 21, rough=.061)
    for j in range(4):
        x = s*(j-1.5)*5.
        m.tube("Torre", [(x*.52, .9, 3.31), (x*.75, -6., 4.34), (x*.92, -11.2, 3.29),
               (x, -14.21, 1.59)], [.57, 1.17, 1.68, 2.16], 9, rough=.071)
        m.bulb("Torre", (x, -14., .04), (2.91, 3.1, 3.14), 11, 6, rough=.108)
    if s < 0:
        fingers(m, s, (0., -14., 0.))
        thumb(m, s, (-s*6.3, -4.5, -.8))
    return m


def fingers(m, s, pivot):
    for j in range(4):
        x = s*(j-1.5)*5.
        l = (15.83, 18.17, 16.1, 12.26)[j]
        delta = (j-1.5)*s*1.2
        k = (.96, 1., .94, .82)[j]
        spread = .77 if s < 0 else 1.46
        curl = .63 if s > 0 else .96
        p = [add(pivot, (x+dx*delta*spread, -d*l, -z*curl)) for dx, d, z in
             ((0., -.056, 0.), (.1, .2, .5), (.39, .468, 1.14), (.73, .726, 2.55),
              (.99, .912, 4.14), (1.02, .989, 5.71))]
        m.tube("Basalto", p, [r*k for r in (2.27, 2.44, 2.16, 1.91, 1.78, 1.35)],
               11, rough=.074, sharp=.69)
        for i in range(3):
            a, b = p[i+1], p[i+2]
            h = k*(2.02-.21*i)
            m.tube("Torre", [add(a, (0., 0., h*.59)), add(spot(a, b, .59), (0., 0., h*.8)),
                   add(b, (0., 0., h*.67))], [(h*.86, .73), (h*.98, 1.33), (h*.63, .67)],
                   8, rough=.082)
        m.spur("Osso" if j%2 else "Sale", add(p[-2], (0., 0., .98)),
               add(p[-1], (s*.19, -1.37, -2.13)), 1.41*k, lean=(0., -.7, .23), n=8)


def thumb(m, s, pivot):
    p = [add(pivot, (-s*x, -d, z)) for x, d, z in
         ((-.73, -.76, -.1), (3.77, .23, -1.07), (6.14, 2.3, -2.68), (8.09, 6.97, -3.58),
          (7.82, 10.67, -4.38), (6.8, 13.41, -4.4))]
    m.tube("Basalto", p, [3.39, 3.56, 3.11, 2.62, 2.18, 1.48], 12, rough=.063, axis=Z)
    m.tube("Torre", [add(a, (0., 0., 1.71)) for a in p], [.52, 1.96, 2., 1.82, 1.22, .35], 9)
    m.spur("Osso", add(p[-2], (0., 0., 1.11)), add(p[-1], (s*1.71, -1.86, -.46)), 1.61, n=7)


def knuckles():
    m = Stone("VarnDitaD")
    fingers(m, 1, (0., 0., 0.))
    return m


def first_digit():
    m = Stone("VarnPolliceD")
    thumb(m, 1, (0., 0., 0.))
    return m


def blades():
    m = Stone("VarnPugnali")
    for j in (-1, 0, 1):
        p = (.54*j, .33*j*j, -.23*j*j)
        m.tube("Carbone", [add(p, (0., .19, 0.)), p, add(p, (j*.04, -.11, 0.)),
               add(p, (.21*j, -.84, 0.))], [.029, .031, (.131, .04), (.013, .011)], 6, rough=.011)
        m.tube("Bronzo", [add(p, (-.17, .01, 0.)), p, add(p, (.17, .01, 0.))],
               [.013, .053, .013], 7)
        m.tube("Vena", [add(p, (0., .16, .025)), add(p, (j*.04, -.17, .042)), add(p, (.21*j, -.79, .01))],
               [.014, .022, .006], 6)
    return m


def abel():
    m = Stone("VarnAbel")
    # L'affioramento di roccia ancora la figura alla spalla, controvento.
    m.form("Torre", [(.2, 1.24, -4.4, 3.38, 2.82), (0., .51, -1.6, 2.63, 2.22),
                     (0., .16, -.32, 1.42, 1.49), (0., 0., 0., 1.14, 1.07)], 10, rough=.091)
    for s in (-1, 1):
        y = -.14*s
        m.bulb("Carbone", (s*.215, y-.11, .073), (.104, .224, .085), 10, 5)
        m.tube("Carbone", [(s*.215, y, .076), (s*.207, y+.01, .37), (s*.193, y-.12, .58),
               (s*.131, .0, .96)], [.081, .115, .121, .147], 10)
        m.tube("Bronzo", [(s*.208, y, .34), (s*.206, y-.012, .4)], .12, 8)
    m.form("Carbone", [(0., 0., .69, .29, .21), (0., .0, .97, .233, .181), (0., 0., 1.08, .206, .174),
            (0., -.035, 1.43, .288, .229), (0., -.042, 1.56, .314, .193), (0., -.08, 1.71, .144, .151)],
           14, rough=.023)
    m.form("Veste", [(-.72, .64, .19, .39, .29), (-.46, .52, .33, .587, .24),
            (-.17, .351, .96, .417, .2), (0., .156, 1.47, .362, .181),
            (0., -.019, 1.62, .359, .216), (0., -.014, 1.706, .17, .175)], 13, rough=.09)
    m.form("Bronzo", [(0., -.019, 1.034, .247, .206), (0., -.014, 1.099, .242, .209)], 14)
    m.form("Veste", [(0., -.027, 1.61, .219, .215), (0., -.087, 1.78, .199, .254),
            (0., -.083, 1.946, .169, .203), (0., .07, 2.069, .044, .049)], 15)
    m.bulb("Ombra", (0., -.296, 1.801), (.143, .075, .162), 14, 8)
    for s in (-1, 1):
        m.tube("Bronzo", [(s*.142, -.296, 1.671), (s*.159, -.31, 1.818), (s*.054, -.342, 1.95),
               (0., -.363, 1.969)], [.019, .027, .024, .012], 7)
        m.bulb("Vena", (s*.059, -.368, 1.827), (.032, .017, .014), 8, 4)
        m.spur("Bronzo", (s*.167, -.18, 1.85), (s*.315, .019, 2.165), .042, n=6)
        m.bulb("Bronzo", (s*.293, -.041, 1.523), (.166, .21, .122), 10, 5)
        for k in range(3):
            m.tube("Bronzo", [(s*.06, -.242, 1.11+.079*k), (s*.166, -.216, 1.18+.08*k),
                   (s*.218, -.117, 1.249+.093*k)], [.018, .023, .008], 6)
    for arm_path in (((.293, -.064, 1.513), (.389, -.358, 1.441), (.368, -.6, 1.58), (.31, -.724, 1.57)),
                     ((-.293, -.064, 1.524), (-.56, .014, 1.33), (-.554, .049, 1.093), (-.53, .0, .957))):
        m.tube("Carbone", arm_path, [.125, .096, .073, .058], 11)
        m.tube("Bronzo", [spot(arm_path[1], arm_path[2], .33), arm_path[2]], [.096, .078], 9)
        m.bulb("Torre", arm_path[-1], (.066, .085, .071), 10, 5)
    m.spur("Bronzo", (-.53, -.018, .972), (-.68, -.75, .472), .059, n=5)
    return m


def parts():
    yield body()
    yield head()
    yield jaw()
    yield loose_rib()
    for side in (-1, 1):
        yield arm(side)
        yield forearm(side)
        yield palm(side)
    yield knuckles()
    yield first_digit()
    yield abel()
    yield blades()


def build(destination):
    directory = Path(destination)/"OggettiDungeon"/"Cenere"
    directory.mkdir(exist_ok=True, parents=True)
    grain_maps = grain()
    total = 0
    for model in parts():
        data = model.export(grain_maps)
        path = directory/(model.name+".glb")
        # Conserva i file già consegnati, anche in caso di lavorazioni successive.
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError(f"Esiste una resa diversa di {path.name}. Scegli una cartella nuova.")
        if not path.exists():
            with path.open("xb") as file:
                file.write(data)
        triangles = sum(len(p[3])//3 for p in model.parts.values())
        total += triangles
        print(f"{model.name:20} {triangles:7} triangoli {len(data):8} byte {sha256(data).hexdigest()[:16]}")
    print(f"Varn, {total} triangoli")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destinazione", type=Path, help="Cartella Arte per importa_arte.ps1")
    build(parser.parse_args().destinazione)
