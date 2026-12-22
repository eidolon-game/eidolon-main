"""Dopo il varco. Ricetta originale per i passaggi D–I della regia #111."""

import hashlib
import importlib.util
import io
import json
import re
import struct
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy import signal as sig
from scipy.io import wavfile

SR = 48000
PI = np.pi
TAU = 2 * PI
N = lambda s: round(s * SR)
times = lambda s: np.arange(N(s)) / SR
db = lambda d: 10 ** (d / 20)


def rms(y):
    return np.sqrt(np.mean(y**2))


def norm(x):
    return x / (rms(x) + 1e-14)


def ramp(t, a, b):
    return 0.5 - 0.5 * np.cos(PI * np.clip((t - a) / (b - a), 0, 1))


def env(t, x, y):
    return np.interp(t, x, y)


def space(s):
    return np.zeros((N(s), 2))


def at(dest, pos, y, gain=1.0, p=0.0):
    # Panoramica a potenza costante per le sorgenti mono.
    i = N(pos)
    m = min(len(dest) - i, len(y))
    if m <= 0:
        return
    if y.ndim == 1:
        a = (1 + p) * PI / 4
        dest[i : i + m, 0] += gain * y[:m] * np.cos(a)
        dest[i : i + m, 1] += gain * y[:m] * np.sin(a)
    else:
        dest[i : i + m] += gain * y[:m]


def filt(x, lo=0, hi=0, order=2):
    if lo and hi:
        b, k = [lo, hi], "bandpass"
    elif hi:
        b, k = hi, "lowpass"
    else:
        b, k = lo, "highpass"
    return sig.sosfilt(sig.butter(order, b, btype=k, fs=SR, output="sos"), x, axis=0)


def grain(t, lo, hi, order=2):
    return norm(filt(rng.standard_normal(len(t)), lo, hi, order))


def air(t, lo, hi, coh=0.5):
    q = np.column_stack([grain(t, lo, hi) for _ in range(2)])
    return np.sqrt(1 - coh) * q + np.sqrt(coh) * grain(t, lo, hi)[:, None]


def flow(t, rate):
    # Oscillazione non periodica per aria e tessuti
    z = np.arange(0, t[-1] + 1 / rate, 1 / rate)
    y = rng.uniform(-1, 1, len(z))
    v = t * rate
    i = np.minimum(v.astype(int), len(z) - 2)
    return y[i] + (y[i + 1] - y[i]) * ramp(v - i, 0, 1)


def room(x, rt, delay, hi, spread=0.55):
    # Riflessioni di pareti e coda diffusa, assorbimento più veloce in alto
    t = times(rt + delay + 0.08)
    u = np.maximum(0, t - delay)
    result = []
    mono = x.mean(axis=1)
    for k in range(2):
        h = 0.96 * grain(t, 95, hi) * np.exp(-11.8 * u / rt) + 0.58 * grain(t, 90, 1600) * np.exp(
            -7.3 * u / rt
        )
        h *= ramp(t, delay, delay + 0.022)
        h /= np.linalg.norm(h)
        for i, v in enumerate([0.43, 0.34, 0.29, 0.26, 0.18, 0.12]):
            ix = N(delay + rt * (i * 0.006 + rng.uniform(0.0003, 0.0057)))
            h[ix] += v * rng.choice([-1, 1])
        h = filt(h, 85, hi, 2)
        result.append(sig.oaconvolve(spread * mono + (1 - spread) * x[:, k], h)[: len(x)])
    return np.column_stack(result)


def period(x, secs):
    # La testa usa la continuazione della coda, poi sfuma nel segnale principale.
    m = N(secs)
    j = len(x) - m
    a = (PI * 0.5 * ramp(np.arange(j), 0, j - 1))[:, None]
    y = x[:m].copy()
    y[:j] = x[m:] * np.cos(a) + x[:j] * np.sin(a)
    return y


def modes(t, freqs, amplitudes, taus, detune=1.0):
    z = np.zeros(len(t))
    for f, a, tau in zip(freqs, amplitudes, taus):
        z += a * np.exp(-t / tau) * np.sin(TAU * f * detune * t + rng.uniform(-PI, PI))
    return z * ramp(t, 0, 0.0007) * ramp(t, t[-1], t[-1] * 0.83)


def mark(y, length, begin, region=0.025):
    # Sceglie una coppia di campioni presso lo zero stereo, senza spegnere l'ambiente.
    n = int(length * SR)
    a = y[begin : begin + n]
    k = N(region)
    z = np.abs(a[:k]).max(axis=1) + np.abs(np.roll(a, 1, axis=0)[:k]).max(axis=1)
    return np.roll(a, -int(np.argmin(z)), axis=0)


def m2_assets(directory):
    base = Path(directory)
    source = base / "render_m2.py"
    evidence = json.loads((base / "evidence.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(source.read_bytes()).hexdigest() == evidence["source_sha256"]
    if (
        hashlib.sha256(source.read_bytes()).hexdigest()
        != "8cba8febf7e84176bea6554f61e9f0105cc54f418aa062123bd091b0d44a1203"
    ):
        raise ValueError("Revisione del generatore M2 diversa da quella del manifest")
    spec = importlib.util.spec_from_file_location("m2", source)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    samples = {}
    for name in ["sfx_amb_forge", "sfx_weather_rain", "music_noah"]:
        row = next(x for x in evidence["assets"] if x["id"] == name)
        x = np.asarray(m.render(name, m.CUES[name][0]), dtype="<i2")
        w = io.BytesIO()
        wavfile.write(w, SR, x)
        assert hashlib.sha256(w.getvalue()).hexdigest() == row["sha256"]
        samples[name] = x.astype(float) / 32768
    return samples, m.MOTIFS["music_noah"]


def bird(dst, pos, pan, f, pattern, vol):
    # Piazzale. Frasi brevi irregolari, con inflessioni continue.
    for sec, d, up, mid, down, amp in pattern:
        t = times(d)
        u = t / d
        hz = (
            f
            * ((1 - u) ** 2 * up + 2 * u * (1 - u) * mid + u * u * down)
            * (1 + 0.008 * np.sin(124 * t))
        )
        phase = TAU * np.cumsum(hz) / SR
        y = np.sin(phase) + 0.12 * np.sin(phase * 2) + 0.028 * grain(t, 2400, 6400)
        y *= np.sin(PI * u) ** 1.37 * (0.88 + 0.12 * np.sin(171 * t))
        at(dst, pos + sec, y, vol * amp, pan)


CALL = [
    (0, 0.134, 0.82, 1.3, 1.06, 1),
    (0.178, 0.069, 1.01, 1.28, 0.88, 0.71),
    (0.278, 0.125, 1.2, 1.19, 0.73, 0.75),
]
REPLY = [(0, 0.09, 0.93, 0.84, 1.14, 0.77), (0.17, 0.18, 1.22, 1.09, 0.75, 1)]


def forge(dst, seq, pan):
    x = assets["sfx_amb_forge"]
    for i, (pos, vel) in enumerate(seq):
        t = times(1.35)
        # Sono riutilizzati colpi interni. Il primo ha una dissolvenza nella ricetta M2.
        start = N(2 + 2 * (i % 3))
        cut = x[start : start + len(t)]
        direct = np.interp(t * rng.uniform(0.87, 1.1), t, cut)
        ring = modes(
            t,
            [314, 862, 1257, 1832, 2545, 3194, 4732, 5777],
            [0.37, 0.44, 0.28, 0.62, 0.48, 0.25, 0.32, 0.16],
            [0.038, 0.104, 0.082, 0.128, 0.141, 0.09, 0.075, 0.05],
            rng.uniform(0.995, 1.005),
        )
        rasp = grain(t, 480, 8100) * np.exp(-92 * t) + 0.59 * grain(t, 179, 1280) * np.exp(-45 * t)
        z = 0.245 * direct + 0.131 * ring + 0.166 * rasp
        z = filt(z * ramp(t, 0, 0.0009) * ramp(t, 0.74, 0.34), 190, 5100)
        at(dst, pos, z, vel * 0.80, pan + rng.uniform(-0.035, 0.035))


def wood(t, size=1.0):
    y = modes(
        t,
        [106, 173, 227, 406, 610, 929, 1425, 2577],
        [0.77, 0.82, 0.6, 0.35, 0.21, 0.23, 0.09, 0.06],
        [0.066, 0.084, 0.085, 0.045, 0.056, 0.031, 0.024, 0.021],
        size,
    )
    return y + 0.35 * grain(t, 290, 3200) * np.exp(-48 * t) * ramp(t, 0, 0.001)


def rub(dst, pos, d, pan, amp, lo, hi, speed=32):
    t = times(d)
    z = grain(t, lo, hi) * (1 + 0.66 * flow(t, speed) + 0.18 * flow(t, 178))
    z *= np.sin(PI * t / d) ** 1.5
    at(dst, pos, z, amp, pan)


def creak(dst, pos, d, p, gain, f):
    t = times(d)
    u = t / d
    v = flow(t, 7)
    freq = f * (0.86 + 0.25 * np.sin(u * 4.2) + 0.12 * v + 0.012 * flow(t, 83))
    phase = TAU * np.cumsum(freq) / SR
    y = (
        0.46 * np.sin(phase)
        + 0.29 * np.sin(phase * 2 + 0.4)
        + 0.14 * np.sin(3 * phase)
        + 0.11 * np.sin(4 * phase)
    )
    y = y * (0.52 + 0.48 * flow(t, 66)) + 0.21 * grain(t, 148, 1210)
    y *= np.sin(PI * u) ** 1.7 * (1 + 0.42 * flow(t, 17))
    at(dst, pos, y, gain, p)
    for j in range(18):
        a = rng.uniform(0.07, 0.96)
        at(
            dst,
            pos + d * a,
            wood(times(0.14), rng.uniform(0.75, 1.4)),
            gain * 0.083 * np.sin(PI * a),
            p,
        )


def valdris():
    global rng
    rng = np.random.default_rng(4117)
    t = times(24)
    street = space(24)
    # Aria sotto le arcate, più aperta nella direzione dello stendardo
    street += 0.014 * air(t, 62, 325, 0.74) * (1 + 0.25 * flow(t, 0.5)[:, None])
    street += 0.009 * air(t, 235, 1090, 0.32) * (1 + 0.44 * flow(t, 0.58)[:, None])
    street += 0.005 * air(t, 865, 4800, 0.21) * (1 + 0.38 * flow(t, 0.69)[:, None])
    for pos, d, p in [(0.1, 2.25, 0.68), (3.86, 1.53, 0.81), (7.22, 1.47, 0.56)]:
        rub(street, pos, d, p, 0.0085, 360, 4850, 13)
        for offset in [0.17, 0.44, 0.95, 1.1]:
            rub(street, pos + offset, rng.uniform(0.11, 0.29), p, 0.015, 110, 740, 23)
    court = space(24)
    forge(
        court,
        [
            (1.36, 0.65),
            (2.01, 0.50),
            (2.34, 0.26),
            (4.15, 0.54),
            (4.84, 0.46),
            (6.31, 0.45),
            (7.07, 0.39),
            (7.43, 0.17),
            (9.42, 0.39),
            (10.09, 0.32),
        ],
        -0.47,
    )
    bird(court, 0.44, 0.32, 2830, CALL, 0.045)
    bird(court, 2.78, -0.14, 3180, REPLY, 0.034)
    bird(court, 3.55, 0.46, 2950, CALL[:2], 0.039)
    bird(court, 6.53, 0.52, 2770, REPLY, 0.036)
    bird(court, 8.52, -0.65, 3340, CALL, 0.026)
    # Ruote sul selciato, asse che si muove dal centro a destra
    roll = space(24)
    u = times(6.6)
    movement = np.sin(PI * u / 6.6) ** 1.8
    z = (
        (0.016 * grain(u, 63, 222) + 0.008 * grain(u, 475, 1850))
        * (1 + 0.72 * flow(u, 26))
        * movement
    )
    a = PI / 4 * (0.48 + u / 5)
    at(roll, 2.17, z[:, None] * np.column_stack([np.cos(a), np.sin(a)]))
    for j in range(93):
        o = rng.uniform(0.28, 6.35)
        at(
            roll,
            2.17 + o,
            wood(times(0.35), rng.uniform(0.6, 1.12)),
            0.047 * movement[N(o)] * rng.random() ** 1.5,
            -0.49 + o * 0.19,
        )
    for k in range(4):
        creak(roll, 3.39 + k * 1.14, 0.38, -0.24 + 0.22 * k, 0.044, 371 + k * 9)
    street += roll + court + 0.48 * room(court + roll, 1.65, 0.042, 5050)
    # Durante l'avvicinamento al banco si chiudono prima gli acuti, poi la piazza.
    street = (
        street * ramp(t, 9.98, 7.44)[:, None]
        + 0.59 * filt(street, 80, 900) * ramp(t, 7.44, 9.98)[:, None]
    )
    street *= (ramp(t, 0, 0.56) * ramp(t, 11.67, 8.82))[:, None]
    # Sala della Gilda. Fondo periodico di 12 secondi, senza raddoppiare il rapporto.
    u = times(14)
    hall = (
        0.0124 * air(u, 74, 275, 0.72)
        + 0.0074 * air(u, 229, 910, 0.47)
        + 0.003 * air(u, 995, 3440, 0.22)
    )
    hall *= (1 + 0.21 * flow(u, 0.48))[:, None]
    distant = space(14)
    forge(distant, [(2.66, 0.35), (3.38, 0.26), (8.48, 0.24), (9.26, 0.15)], -0.63)
    distant = filt(distant, 150, 1290, 2)
    rub(distant, 5.45, 1.33, 0.66, 0.012, 105, 1100, 15)
    for a, p in [(6.33, 0.59), (6.52, 0.62), (11.18, -0.21)]:
        at(distant, a, wood(times(0.55), rng.uniform(0.7, 1)), 0.029, p)
    creak(distant, 9.82, 0.81, -0.43, 0.028, 219)
    # Brevi tratti di penna, con pause asimmetriche
    pen = space(14)
    for start in [4.57, 8.15, 10.94]:
        for j in range(int(rng.integers(3, 8))):
            d = rng.uniform(0.041, 0.183)
            p = -0.23 + j * 0.034
            rub(pen, start, d, p, rng.uniform(0.004, 0.012), 1620, 5250, 72)
            rub(pen, start, d * 0.78, p, 0.004, 580, 1720, 88)
            at(pen, start, wood(times(0.08), 3.7), rng.uniform(0.002, 0.006), p)
            start += d + rng.uniform(0.014, 0.073)
    hall += pen + 0.18 * room(pen, 0.72, 0.01, 3880)
    hall += 0.44 * distant + 0.61 * room(distant, 1.91, 0.021, 2630)
    bed = mark(period(hall, 12), 12, 0, 0.11)
    interior = np.tile(bed, (2, 1)) * ramp(t, 6.84, 10.22)[:, None]
    # Il registro si posa, si apre la pagina. Il gesto non rientra nel loop.
    close = space(24)
    at(close, 9.87, wood(times(0.55), 0.89), 0.078, -0.055)
    at(close, 9.915, wood(times(0.5), 1.69), 0.026, 0.03)
    rub(close, 9.64, 0.49, -0.13, 0.018, 310, 3410)
    rub(close, 10.46, 0.56, 0.12, 0.013, 1320, 6040, 28)
    rub(close, 10.71, 0.19, -0.09, 0.016, 490, 4020, 86)
    for j in range(28):
        rub(
            close,
            rng.uniform(10.49, 10.95),
            rng.uniform(0.009, 0.058),
            rng.uniform(-0.24, 0.21),
            0.008,
            1860,
            7400,
            73,
        )
    close = (close + 0.38 * room(close, 1.03, 0.013, 4600)) * ramp(t, 11.97, 11.6)[:, None]
    return street + interior + close


def roof_air(t):
    # Finestre di pioggia M2 parzialmente sovrapposte, tempi diversi su ciascun canale.
    x = assets["sfx_weather_rain"][N(0.025) : -N(0.025)]
    y = np.zeros(len(t) + N(9))
    k = 0
    while k < len(t):
        stretch = rng.uniform(0.72, 1.04)
        length = N(rng.uniform(3.54, 5.63))
        start = rng.uniform(0, len(x) - length * stretch - 1)
        a = np.arange(length)
        y[k : k + length] += np.interp(start + stretch * a, np.arange(len(x)), x) * np.sin(
            PI * (a + 0.5) / length
        )
        k += length // 2
    return norm(y[: len(t)])


def patter(t, f, rate, decay):
    # Impulsi delle gocce su coppi, davanzale e vetri, con densità e dimensione distinte.
    u = times(0.07)
    out = np.zeros(len(t))
    for j in range(7):
        h = f * rng.uniform(0.67, 1.6)
        ir = (
            0.54 * grain(u, h * 0.44, min(h * 1.95, 18500))
            + 0.67 * np.sin(TAU * h * u)
            + 0.31 * np.sin(TAU * h * 1.64 * u)
        )
        ir *= np.exp(-u / (decay * rng.uniform(0.55, 1.5))) * ramp(u, 0, 0.00031)
        s = np.zeros(len(t))
        idx = rng.integers(0, len(t), size=round((len(t) / SR) * rate / 7))
        s[idx] = rng.random(len(idx)) ** 2.5
        out += sig.oaconvolve(s, ir)[: len(t)]
    return norm(out)


def drop(x, pos, p, amp, pitch, wooden=False):
    u = times(0.106)
    if wooden:
        a = modes(
            u,
            [376, 736, 1130, 1871, 3281],
            [0.5, 0.38, 0.28, 0.16, 0.09],
            [0.023, 0.018, 0.012, 0.014, 0.006],
            pitch / 900,
        )
        a += 0.29 * grain(u, 435, 4940) * np.exp(-u / 0.005)
    else:
        phase = TAU * pitch * (u + 0.48 * (u - 0.006 * (1 - np.exp(-u / 0.006))))
        a = 0.72 * np.sin(phase) * np.exp(-u / 0.007) + 0.15 * np.sin(phase * 1.88) * np.exp(
            -u / 0.005
        )
        a += 0.37 * grain(u, 870, 6770) * np.exp(-u / 0.008)
    at(x, pos, a * ramp(u, 0, 0.0003) * ramp(u, 0.105, 0.072), amp, p)


def dormitorio():
    global rng
    rng = np.random.default_rng(55006)
    t = times(33)
    beds = np.column_stack([roof_air(t) for i in range(2)])
    beds += 0.75 * roof_air(t)[:, None]
    roof = 0.009 * norm(filt(beds, 355, 3130, 2)) + 0.0037 * norm(filt(beds, 1640, 6350))
    wind = 0.0071 * air(t, 94, 511, 0.68) + 0.0035 * air(t, 61, 156, 0.85)
    # Aumenti graduali lungo il tetto, stanza più asciutta a destra.
    gust = env(
        t,
        [0, 3.8, 7.8, 11.5, 15, 19.5, 22, 25.8, 29, 33],
        [0.93, 0.88, 1.18, 0.83, 0.68, 1.12, 1.04, 0.81, 0.9, 0.93],
    )
    gust = gust + 0.088 * flow(t, 0.94) + 0.04 * flow(t, 3.6)
    roof *= gust[:, None] * np.array([1.05, 0.94])
    wind *= (1 + 0.32 * flow(t, 0.44))[:, None]
    field = space(33)
    for k in range(2):
        field[:, k] = (
            0.0042 * patter(t, 3760, 1380, 0.0029)
            + 0.0055 * patter(t, 1430, 330, 0.0044)
            + 0.0048 * patter(t, 490, 65, 0.0079)
            + 0.0035 * patter(t, 2530, 49, 0.0032)
        )
    field = filt(field, 160, 7700)
    field *= ((gust**1.4)[:, None]) * np.array([1.13, 0.91])
    near = space(33)
    for j in range(375):
        sec = rng.uniform(0, 32.77)
        p = rng.choice([-0.61, 0.46], p=[0.65, 0.35]) + rng.uniform(-0.27, 0.28)
        a = 0.047 * rng.uniform(0.18, 1.0) ** 1.5 * gust[N(sec)]
        drop(near, sec, p, a, rng.uniform(670, 1420), True)
        if rng.random() < 0.54:
            drop(near, sec + rng.uniform(0.013, 0.054), p - 0.04, a * 0.43, rng.uniform(1220, 3100))
    for start, count in [
        (1.26, 3),
        (4.36, 2),
        (7.81, 5),
        (12.48, 2),
        (16.78, 4),
        (20.3, 2),
        (23.94, 3),
        (28.51, 2),
        (30.86, 3),
    ]:
        for i in range(count):
            drop(
                near,
                start,
                -0.48 + rng.uniform(-0.16, 0.19),
                rng.uniform(0.045, 0.099),
                rng.uniform(710, 1760),
            )
            drop(near, start + 0.033, -0.44, 0.029, rng.uniform(1700, 2600))
            start += rng.uniform(0.085, 0.42)
    for q in range(97):
        sec = rng.uniform(0, 32.8)
        t0 = times(0.135)
        glass = modes(
            t0,
            [640, 1690, 3110, 4960],
            [0.4, 0.51, 0.28, 0.08],
            [0.012, 0.013, 0.012, 0.008],
            rng.uniform(0.77, 1.23),
        )
        at(near, sec, glass, rng.uniform(0.007, 0.034), rng.uniform(-0.82, -0.21))
    furniture = space(33)
    # Dentro la camerata si muovono il legno del letto e la stoffa.
    for sec, d, p, v in [(3.54, 0.87, 0.4, 0.7), (13.28, 1.21, 0.32, 1), (24.14, 0.91, 0.61, 0.8)]:
        rub(furniture, sec - 0.28, d, p, 0.011 * v, 188, 2340, 12)
        creak(furniture, sec, d * 0.65, p, 0.061 * v, rng.uniform(169, 230))
        at(furniture, sec + d * 0.5, wood(times(0.55), 0.91), 0.046 * v, p)
        rub(furniture, sec + d * 0.47, 0.55, p, 0.012 * v, 380, 3870, 13)
    # Riverbero corto del legno, pioggia oltre l'apertura
    mic = wind + roof + field + near + furniture
    mic += 0.31 * room(field + near + furniture, 0.68, 0.009, 3840)
    mic = filt(mic, 48, 11600)
    return mark(period(mic, 30), 30, 0, 0.185)


def felt(midi, vel, length):
    # Corde leggermente scordate, percussione morbida e smorzamento parziale.
    t = times(length + 0.67)
    f = 440 * 2 ** ((midi - 69) / 12)
    out = np.zeros(len(t))
    B = 0.00013 + 0.000065 * (f / 305) ** 1.92
    phase = rng.uniform(-0.5, 0.5, 16)
    hammer = rng.uniform(0.124, 0.143)
    offsets = [-1.11, 0, 1.42] if midi > 52 else [-0.84, 0.98]
    hmax = min(15, int(5500 / f))
    for k in range(1, hmax + 1):
        fq = k * f * np.sqrt((1 + B * k * k) / (1 + B))
        # La posizione del martelletto lascia meno energia ad alcune parziali.
        amp = np.sin(PI * k * hammer) / np.sin(PI * hammer) / k**1.18
        amp *= np.exp(-(k - 1) * (0.18 + 0.19 * (1 - vel) + 0.18 * (f / 510)))
        amp *= rng.uniform(0.81, 1.15)
        if k == 1 and f < 210:
            amp *= 0.77
        if k == 3:
            amp *= 0.86
        a1 = 0.85 * (256 / f) ** 0.45 / (0.64 + 0.29 * k)
        a2 = 2.14 * (235 / f) ** 0.4 / (0.69 + 0.22 * k)
        amplitude = 0.65 * np.exp(-t / a1) + 0.35 * np.exp(-t / a2)
        amplitude *= 1 + 0.28 * np.exp(-t / 0.074) * k**0.77
        ph = TAU * fq * (t + 0.000068 * (1 - np.exp(-21 * t)))
        partial = np.zeros(len(t))
        for o in offsets:
            detune = 2 ** ((o * (1 + 0.065 * k) + rng.uniform(-0.2, 0.2)) / 1200)
            partial += np.sin(ph * detune + phase[k] + rng.uniform(-0.17, 0.17))
        out += (amp / len(offsets)) * amplitude * partial
    out *= ramp(t, 0, 0.0125 - 0.006 * vel) * np.exp(-np.maximum(t - length, 0) * 12)
    # Feltro del martelletto contro le corde, risonanza della tavola e fine corsa del tasto
    u = times(0.29)
    h = 0.11 * grain(u, 380, 2470) * np.exp(-55 * u) + 0.17 * grain(u, 93, 430) * np.exp(-39 * u)
    h += 0.218 * modes(
        u,
        [95, 162, 291, 431, 1272],
        [0.86, 0.55, 0.42, 0.18, 0.09],
        [0.04, 0.026, 0.023, 0.02, 0.012],
        rng.uniform(0.93, 1.04),
    )
    h += 0.075 * wood(u, rng.uniform(0.88, 1.09)) * ramp(u, 0, 0.019)
    out[: len(u)] += h * ramp(u, 0, 0.0013)
    release = wood(u, rng.uniform(0.8, 0.98)) * 0.012 + 0.011 * grain(u, 380, 1740) * np.exp(
        -48 * u
    )
    out[N(length) : N(length) + len(u)] += release * ramp(u, 0, 0.002)
    return out * vel * ramp(t, t[-1], t[-1] - 0.14)


def noah():
    global rng
    rng = np.random.default_rng(2004)
    t = times(18)
    dry = space(18)
    # Arco della frase, con un solo ingresso del disegno preso da music_noah.
    line = [
        (0, motif[0], 0.532, 1.42),
        (0.839, motif[1], 0.624, 1.07),
        (1.618, motif[2], 0.54, 1.37),
        (2.766, motif[3], 0.568, 1.57),
        (4.453, 74, 0.48, 0.86),
        (5.268, 71, 0.394, 0.69),
        (6.168, 69, 0.555, 1.57),
        (7.648, 65, 0.41, 1.07),
        (8.366, 64, 0.324, 1.23),
        (9.125, 67, 0.421, 1.27),
        (10.239, 64, 0.33, 0.79),
        (10.73, 62, 0.279, 1.49),
        (12.163, 69, 0.434, 1.12),
        (13.031, 67, 0.334, 2.77),
    ]
    inner = [
        (0.772, 53, 0.409, 1.04),
        (0.813, 60, 0.212, 0.87),
        (1.57, 55, 0.335, 1.27),
        (1.66, 62, 0.237, 1.28),
        (2.938, 48, 0.473, 2.88),
        (3.344, 55, 0.272, 2.34),
        (3.83, 64, 0.287, 2.1),
        (5.277, 55, 0.20, 0.64),
        (6.09, 50, 0.417, 2.73),
        (6.497, 57, 0.256, 2.33),
        (6.893, 60, 0.18, 1.85),
        (7.693, 53, 0.184, 1.05),
        (9.015, 52, 0.373, 1.47),
        (9.08, 60, 0.307, 1.57),
        (10.629, 53, 0.37, 2.74),
        (11.095, 60, 0.222, 2.11),
        (11.473, 65, 0.208, 1.86),
        (12.093, 60, 0.226, 1.36),
        (13.759, 48, 0.318, 2.58),
        (13.859, 55, 0.198, 1.96),
        (14.218, 64, 0.258, 1.91),
    ]
    for pos, midi, v, length in sorted(line + inner):
        y = felt(midi, v, length)
        p = np.clip((midi - 64) * 0.009, -0.18, 0.13)
        at(dry, pos, y, 1.0, p)
    # Risposta breve della cassa e dell'ambiente domestico.
    dry = filt(dry, 44, 8900)
    board = room(dry, 0.37, 0.0028, 2230, 0.14)
    diffuse = room(dry, 1.38, 0.014, 4860)
    reflections = 0.104 * board + 0.182 * diffuse
    piano = dry + reflections
    # Bilanciamento in ascolto ravvicinato
    piano /= np.sqrt(np.mean(piano**2, axis=0))
    piano = 0.85 * piano + 0.15 * piano.mean(axis=1)[:, None]
    return piano * ramp(t, 18 - 1 / SR, 16.33)[:, None]


def monitor(y):
    # Misura integrata sull'uscita in virgola mobile. Si applica poi solo un guadagno costante.
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-f",
        "f32le",
        "-ar",
        str(SR),
        "-ac",
        "2",
        "-i",
        "-",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(
        cmd, input=y.astype("<f4").tobytes(), capture_output=True, check=True
    ).stderr.decode()
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", log).group(1))


def quantize(y, seed, goal=None):
    if goal is not None:
        y = y * db(goal - monitor(y))
    noise = np.random.default_rng(seed)
    q = y * 32768
    q += (noise.random(q.shape) - noise.random(q.shape)) * (np.abs(q) > 1.0e-6)
    assert np.abs(q).max() < 32767
    return np.rint(q).astype("<i2")


def sequence(city, rain, piano):
    global rng
    rng = np.random.default_rng(6254)
    t = times(72)
    mix = space(72)
    # D/E verso F. Dissolvenza a potenza costante, senza ripetere i due gesti al banco.
    angle = ramp(t, 22, 24) * PI * 0.5
    mix[: N(24)] = city / 32768 * np.cos(angle[: N(24), None])
    v = t[N(22) : N(52)]
    mix[N(22) : N(52)] += (
        rain / 32768 * (np.sin(angle[N(22) : N(52)]) * ramp(v, 52, 49.94))[:, None]
    )
    # H. Un intervallo al mattino tra la notte e la prima visione. Nessun suono del tema.
    u = times(3)
    still = 0.0028 * air(u, 91, 380, 0.73) + 0.0015 * air(u, 462, 1720, 0.38)
    bird(still, 1.39, -0.47, 2520, REPLY, 0.0055)
    still *= (ramp(u, 0, 0.98) * ramp(u, 2.978, 2.23))[:, None]
    at(mix, 51, still)
    out = quantize(mix, 1255)
    assert not np.any(out[N(54) :])
    # I. Dal primo fotogramma con Noah visibile fino alla coda, identico al WAV isolato.
    out[N(54) :] = piano
    return out


def chunk(tag, body):
    return tag + struct.pack("<I", len(body)) + body + (b"\0" if len(body) % 2 else b"")


def writewave(path, pcm, cues, loop=None):
    # Marker RIFF e loop smpl. Nel file l'ultimo frame smpl è incluso.
    fmt = chunk(b"fmt ", struct.pack("<HHIIHH", 1, 2, SR, 4 * SR, 4, 16))
    data = chunk(b"data", pcm.tobytes())
    points = struct.pack("<I", len(cues))
    labels = b"adtl"
    for i, (sec, title) in enumerate(cues, 1):
        points += struct.pack("<II4sIII", i, N(sec), b"data", 0, 0, N(sec))
        labels += chunk(b"labl", struct.pack("<I", i) + title.encode("ascii") + b"\0")
    meta = chunk(b"cue ", points) + chunk(b"LIST", labels)
    if loop:
        beg, end = loop
        mark_id = 1 + next(i for i, v in enumerate(cues) if v[0] == beg)
        meta += chunk(
            b"smpl",
            struct.pack(
                "<15I",
                0,
                0,
                round(1e9 / SR),
                60,
                0,
                0,
                0,
                1,
                0,
                mark_id,
                0,
                N(beg),
                N(end) - 1,
                0,
                0,
            ),
        )
    path.write_bytes(chunk(b"RIFF", b"WAVE" + fmt + data + meta))
    with wave.open(str(path), "rb") as f:
        assert f.getparams()[:4] == (2, 2, SR, len(pcm))
        assert f.readframes(len(pcm)) == pcm.tobytes()


def render(m2, outdir):
    global assets, motif
    outdir.mkdir(parents=True, exist_ok=False)
    assets, motif = m2_assets(m2)
    city = quantize(valdris(), 4651, -25.5)
    rain = quantize(dormitorio(), 4652, -26.5)
    piano = quantize(noah(), 4653, -23.0)
    writewave(
        outdir / "01_Valdris_Gilda.wav",
        city,
        [(0, "D - Piazza di Valdris"), (9.87, "Banco - Registro"), (12, "E - Rapporto in Gilda")],
        (12, 24),
    )
    writewave(
        outdir / "02_Dormitorio_Pioggia.wav",
        rain,
        [(0, "F - Pioggia sul tetto"), (15, "G - Cuccetta")],
        (0, 30),
    )
    writewave(outdir / "03_Noah.wav", piano, [(0, "I - Noah visibile")])
    writewave(
        outdir / "00_Dopo_il_varco.wav",
        sequence(city, rain, piano),
        [
            (0, "D - Piazza di Valdris"),
            (12, "E - Rapporto in Gilda"),
            (22, "F - Pioggia sul tetto"),
            (37, "G - Cuccetta"),
            (52, "H - Mattino"),
            (54, "I - Noah visibile"),
        ],
    )
