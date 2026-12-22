"""Sintesi originale e montaggio PCM per gli studi di campagna. Un blocco per processo."""

import io
import json
import re
import struct
import subprocess
import wave

import numpy as np
from scipy import signal as sig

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
    if len(y) < N(0.4):
        y = np.pad(y, ((0, N(0.4) - len(y)), (0, 0)))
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


def chunk(tag, body):
    return tag + struct.pack("<I", len(body)) + body + (b"\0" if len(body) % 2 else b"")


def writewave(path, pcm, cues, loop=None):
    # Marker RIFF e loop smpl. Nel file l'ultimo frame smpl è incluso.
    ch = 1 if pcm.ndim == 1 else 2
    fmt = chunk(b"fmt ", struct.pack("<HHIIHH", 1, ch, SR, 2 * ch * SR, 2 * ch, 16))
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
        assert f.getparams()[:4] == (ch, 2, SR, len(pcm))
        assert f.readframes(len(pcm)) == pcm.tobytes()


materiali = {}


def read(name):
    with wave.open(io.BytesIO(materiali[name]), "rb") as f:
        assert f.getframerate() == SR and f.getsampwidth() == 2
        y = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float) / 32768
        return y.reshape(-1, 2) if f.getnchannels() == 2 else y


def setseed(seed):
    global rng
    rng = np.random.default_rng(seed)


def edge(y, attack=0.015, release=0.16):
    t = np.arange(len(y)) / SR
    a = ramp(t, 0, attack) * ramp(t, t[-1], t[-1] - release)
    return y * a[:, None] if y.ndim == 2 else y * a


def smoothcycle(y, d):
    y = period(y, d)
    return mark(y, d, 0, 0.2)


def strike(kind, tune=1, d=1):
    t = times(d)
    f, a, decay = {
        "rame": (
            [317, 796, 1301, 1865, 2513, 3954],
            [0.12, 0.4, 0.7, 0.13, 0.22, 0.07],
            [0.055, 0.23, 0.27, 0.15, 0.19, 0.09],
        ),
        "ferro": (
            [201, 459, 910, 1567, 2254, 3030],
            [0.28, 0.6, 0.35, 0.29, 0.26, 0.18],
            [0.054, 0.144, 0.103, 0.08, 0.063, 0.05],
        ),
        "vetro": ([491, 1308, 2525, 4057], [0.55, 0.63, 0.24, 0.14], [0.36, 0.51, 0.3, 0.2]),
        "roccia": (
            [104, 182, 386, 721, 919, 1697],
            [0.53, 0.61, 0.41, 0.13, 0.35, 0.24],
            [0.16, 0.093, 0.058, 0.068, 0.035, 0.02],
        ),
        "cuoio": (
            [99, 143, 232, 314, 530],
            [0.81, 0.58, 0.47, 0.23, 0.13],
            [0.165, 0.09, 0.062, 0.025, 0.02],
        ),
        "campana": (
            [178, 364, 442, 558, 708, 944, 1272, 1879],
            [0.35, 0.2, 0.39, 0.2, 0.68, 0.23, 0.23, 0.12],
            [1.16, 1.3, 1.1, 0.97, 0.86, 0.54, 0.39, 0.26],
        ),
    }[kind]
    z = modes(t, f, a, decay, tune)
    return edge(z + 0.32 * grain(t, 409, 5900) * np.exp(-159 * t), 0.0014, min(0.18, d / 4))


def texture(dst, sec, style, p=0.0, amp=1.0, pitch=1.0):
    if style == "carta":
        rub(dst, sec, 0.51, p, 0.19 * amp, 660, 6450, 37)
        for i in range(18):
            rub(
                dst,
                sec + rng.uniform(0.09, 0.45),
                rng.uniform(0.014, 0.073),
                p,
                0.115 * amp,
                1680,
                7510,
                59,
            )
        at(dst, sec + 0.39, wood(times(0.21), 2.3), amp * 0.251, p)
    elif style == "laccio":
        rub(dst, sec, 0.38, p, 0.139 * amp, 286, 2210, 23)
        creak(dst, sec + 0.19, 0.155, p, amp * 0.27, 299 * pitch)
        at(dst, sec + 0.377, wood(times(0.25), 1.48), amp * 0.32, p)
        at(dst, sec + 0.41, strike("ferro", 1.64, 0.35), amp * 0.133, p)
        rub(dst, sec + 0.405, 0.197, p, 0.114 * amp, 712, 3620, 41)
    elif style == "nodo":
        for k in range(3):
            rub(dst, sec + 0.132 * k, 0.178, p, 0.175 * amp, 537, 3350, 63)
        creak(dst, sec + 0.15, 0.28, p, amp * 0.52, 440 * pitch)
        at(dst, sec + 0.49, wood(times(0.31), 2.8), amp * 0.67, p)
    elif style == "sedia":
        creak(dst, sec, 0.608, p, 0.84 * amp, 179 * pitch)
        rub(dst, sec + 0.09, 0.66, p, 0.18 * amp, 116, 860, 34)
        at(dst, sec + 0.55, wood(times(0.49), 0.86), 0.5 * amp, p)
    elif style == "legno":
        at(dst, sec, wood(times(0.49), pitch), amp, p)
        at(dst, sec + 0.069, wood(times(0.32), 1.36 * pitch), 0.4 * amp, p)
    elif style == "ghiaia":
        for j in range(28):
            s = rng.uniform(0, 0.84)
            u = times(0.12)
            hit = rng.uniform(490, 1990) * pitch
            z = (
                (grain(u, 310, 4910) * 0.62 + np.sin(TAU * hit * u) * 0.43)
                * np.exp(-u * rng.uniform(57, 163))
                * ramp(u, 0, 0.0007)
            )
            at(
                dst,
                sec + s,
                z,
                0.47 * amp * (1.0 - s) * rng.uniform(0.21, 1.0),
                p + rng.uniform(-0.18, 0.18),
            )
        rub(dst, sec, 0.57, p, 0.202 * amp, 344, 3960, 51)
    elif style == "catena":
        for i in range(8):
            pos = sec + i * 0.043 + rng.uniform(0, 0.023)
            at(
                dst,
                pos,
                strike("ferro", pitch * rng.uniform(0.89, 1.81), 0.41),
                amp * rng.uniform(0.19, 0.62),
                p,
            )
        rub(dst, sec, 0.39, p, 0.15 * amp, 761, 3381, 23)
    elif style == "sgancio":
        rub(dst, sec, 0.24, p, 0.16 * amp, 1210, 6760, 58)
        at(dst, sec + 0.183, strike("ferro", pitch, 0.5), 0.82 * amp, p)
        at(dst, sec + 0.247, wood(times(0.32), 1.35), 0.52 * amp, p)
    elif style == "onda":
        rub(dst, sec, 1.97, p, 0.49 * amp, 73, 239, 8)
        rub(dst, sec + 0.39, 1.48, p, 0.169 * amp, 270, 3210, 19)
        rub(dst, sec + 0.92, 1.21, p, 0.071 * amp, 1820, 5900, 25)
    else:
        at(dst, sec, strike(style, pitch, 3.8 if style == "campana" else 1.26), amp, p)


def atmosphere(d, params, stuff=(), rt=1.0, birds=(), drip=0, under=None, span=0.8):
    t = times(d + 1.6)
    y = space(d + 1.6)
    for i, (lo, hi, a, speed) in enumerate(params):
        y += a * air(t, lo, hi, 0.72 if i == 0 else 0.31) * (1 + 0.4 * flow(t, speed))[:, None]
    y = norm(y)
    if under is not None:
        z = under
        if z.ndim == 1:
            z = np.column_stack([z, z])
        y += np.tile(z, (len(y) // len(z) + 1, 1))[: len(y)]
    detail = space(d + 1.6)
    for event in stuff:
        texture(detail, *event)
    for i, (sec, p, f, v) in enumerate(birds):
        bird(detail, sec, p, f, CALL if i % 2 == 0 else REPLY, v)
    for j in range(drip):
        sec = rng.uniform(0.35, d + 0.54)
        p = rng.uniform(-span, span)
        drop(detail, sec, p, rng.uniform(1.2, 4.7), rng.uniform(650, 1940))
        if rng.random() < 0.42:
            drop(detail, sec + 0.074, p, 1.09, rng.uniform(1170, 2250))
    y += detail + 0.43 * room(detail, rt, 0.012, 3870)
    return smoothcycle(filt(y, 39, 11320), d)


def acoustic_tone(note, kind, d, v=1.0):
    f = 440 * 2 ** ((note - 69) / 12)
    t = times(d)
    u = t / d
    k = rng.uniform(0, TAU)
    if kind in ("pizz", "arpa", "corda", "goccia"):
        y = np.zeros_like(t)
        b = {"pizz": 0.00021, "arpa": 0.00028, "corda": 0.00015, "goccia": 0.0016}[kind]
        dec = {"pizz": 0.21, "arpa": 0.87, "corda": 0.49, "goccia": 0.59}[kind]
        for j in range(1, 10):
            a = 1.0 / j**1.19
            if kind == "goccia":
                a = a * (1 if j in (1, 3) else 0.16)
            y += (
                a
                * np.sin(TAU * f * j * np.sqrt(1 + b * j * j) * t + rng.uniform(-0.14, 0.14))
                * np.exp(-t * (0.82 + 0.24 * j) / dec)
            )
        y += 0.12 * grain(t, 1700, 4200) * np.exp(-130 * t)
        return edge(y, 0.0049, min(d * 0.21, 0.19)) * v
    # Arco, ancia e fiato. La velocità e la pressione variano separatamente.
    amp, att, trem = {
        "arco": ([1, 0.63, 0.43, 0.21, 0.23, 0.11, 0.08, 0.055, 0.07], 0.22, 0.0038),
        "viola": ([0.93, 0.36, 0.25, 0.19, 0.095, 0.064, 0.043], 0.32, 0.0044),
        "fiato": ([1, 0.18, 0.09, 0.035, 0.029], 0.098, 0.003),
        "ancia": ([1, 0.062, 0.39, 0.025, 0.176, 0.02, 0.058], 0.132, 0.0025),
        "corno": ([1, 0.51, 0.39, 0.229, 0.163, 0.1], 0.21, 0.002),
        "vetro": ([1, 0.12, 0.19, 0.02, 0.013], 0.53, 0.0018),
        "teso": ([1, 0.84, 0.42, 0.32, 0.19, 0.125, 0.11, 0.073], 0.048, 0.0021),
    }[kind]
    vib = ramp(t, 0, 0.39) * np.sin(k + TAU * rng.uniform(4.5, 5.6) * t + 0.15 * np.sin(8 * t))
    phi = TAU * f * np.cumsum(1 + trem * (vib + 0.64 * flow(t, 3.3)) + rng.normal(0, 0.0006)) / SR
    a = ramp(t, 0, min(att, d * 0.32)) * ramp(t, d - 1 / SR, d - min(0.43, d * 0.38))
    a *= (0.87 + 0.13 * flow(t, 2.7)) * (1 - 0.18 * u)
    y = np.zeros_like(t)
    for i, x in enumerate(amp, 1):
        gain = a ** (1.0 + 0.083 * i)
        y += x * gain * np.sin(phi * i + rng.uniform(0, TAU) + np.sin(k + i * t * 0.72) * 0.12)
    y += 0.046 * grain(t, 604, 4310) * a
    return y * v


def drum(pitch=1.0):
    t = times(0.85)
    y = np.sin(TAU * pitch * (64 * t + 0.96 * (1 - np.exp(-43 * t)))) * np.exp(-5.4 * t)
    y += 0.44 * strike("cuoio", pitch, 0.85) + 0.082 * grain(t, 125, 1790) * np.exp(-52 * t)
    return edge(y, 0.002, 0.095)


def ensemble(d, parts, rt=1.62, loop=False, beat=(), gestures=()):
    extra = min(d, 4.0) if loop else 0
    dry = space(d + extra)

    def place(pos, z, amp, p):
        at(dry, pos, z, amp, p)
        if loop and pos < extra:
            at(dry, pos + d, z, amp, p)

    for kind, events, p in parts:
        for pos, note, dur, vel in events:
            z = tone(note, kind, dur)
            place(pos, z, vel, p)
    for pos, f, vel in beat:
        place(pos, drum(f), vel, 0.0)
    for pos, style, pan, v, f in gestures:
        z = space(3.92)
        texture(z, 0, style, pan, v, f)
        place(pos, z, 1.0, 0.0)
    dry = filt(dry, 38, 9450)
    y = dry + 0.32 * room(dry, rt, 0.019, 4950)
    return smoothcycle(y, d) if loop else edge(y, 0.01, 0.48)


def spot(d, events):
    x = space(d)
    for e in events:
        texture(x, *e)
    return edge(filt(x.mean(axis=1), 59, 10700), 0.005, 0.059)


def export(out, items, order, dur, cues, dialogue):
    # items = nome, audio, livello obiettivo, ciclo
    out.mkdir(parents=True, exist_ok=False)
    y = {}
    for i, (name, signal, goal, loop) in enumerate(items, 1):
        shape = signal if signal.ndim == 2 else np.column_stack([signal, signal]) * 0.7071
        g = goal - monitor(shape)
        g = min(g, -3.3 - 20 * np.log10(abs(signal).max()))
        pcm = quantize(signal * db(g), 4000 + i)
        if not loop:
            pcm[[0, -1]] = 0
        y[name] = pcm.astype(float) / 32768
        writewave(out / (name + ".wav"), pcm, [(0, name)], (0, len(pcm) / SR) if loop else None)
    # La partitura di riferimento è asincrona. Le battute non sono sintetizzate.
    mix = space(dur)
    critical = []
    for name, start, end, gain, attack, release, p, check in order:
        clip = y[name]
        count = N(end) - N(start)
        if count > len(clip):
            assert next(z[3] for z in items if z[0] == name)
            clip = np.concatenate([clip] * (1 + count // len(clip)))
        x = clip[:count]
        t = np.arange(len(x)) / SR + start
        curve = ramp(t, start, start + attack) * ramp(t, t[-1], t[-1] - release)
        if not check:
            for a, b, v in dialogue:
                if a < end and b > start:
                    curve *= 1 - (1 - db(-v)) * ramp(t, a - 0.08, a) * ramp(t, b + 0.4, b)
        z = x * (curve * db(gain))[:, None] if x.ndim == 2 else x * (curve * db(gain))
        if check:
            hold = space(end - start)
            at(hold, 0, z, 1.0, p)
            critical.append((name, start, hold))
        at(mix, start, z, 1.0, p)
    gain = min(-23.6 - monitor(mix), -3.5 - 20 * np.log10(abs(mix).max()))
    scale = db(gain)
    mix = quantize(mix * scale, 5001)
    writewave(out / "00_Ascolto.wav", mix, cues)
    metrics = []
    for name, pos, ref in critical:
        x = ref * scale
        residual = mix[N(pos) : N(pos) + len(x)].astype(float) / 32768 - x
        vals = []
        for mono in (False, True):
            sig1 = x.mean(axis=1) if mono else x
            back = residual.mean(axis=1) if mono else residual
            useful = filt(sig1, 350, 4600, 3)
            other = filt(back, 350, 4600, 3)
            windows = np.arange(0, len(x) - N(0.12), N(0.015))
            if len(windows) == 0:
                continue
            groups = np.array([rms(useful[s : s + N(0.12)]) for s in windows])
            w = windows[groups.argmax()]
            margin = 20 * np.log10(groups.max() / max(1e-10, rms(other[w : w + N(0.12)])))
            vals.append(
                dict(
                    ascolto="mono" if mono else "stereo",
                    inizio_s=round(pos + w / SR, 4),
                    margine_dB=round(float(margin), 2),
                )
            )
        metrics.append(dict(segnale=name, attacco_s=pos, finestre=vals))
    (out / "mix.json").write_text(
        json.dumps(
            dict(
                guadagno_master_dB=round(gain, 6),
                ordine=order,
                colonne=[
                    "file",
                    "inizio_s",
                    "fine_esclusa_s",
                    "dB",
                    "attacco_s",
                    "rilascio_s",
                    "pan_mono",
                    "misura_segnale",
                ],
                finestre_dialogo_s_dB=dialogue,
                marcatori=cues,
                misure=metrics,
            ),
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def landscape(d, kind, mat, events, echo, water, aviary, origin):
    # La stampa include i ritorni della stanza. Nessuna risposta all'impulso esterna.
    lo, hi, b1, b2, c, brightness = mat
    z = None
    if origin:
        z = read(origin)
        if z.ndim == 1:
            z = np.column_stack([z, z])
        z = norm(z) * 0.86
    a = atmosphere(
        d,
        [(lo, hi, 0.72, 0.44), (b1, b2, 0.44, 0.75), (b2 + 60, c, brightness, 1.27)],
        events,
        echo,
        birds=aviary,
        drip=water,
        under=z,
    )
    times(d)
    if kind == "fuoco":
        for k in range(236):
            p = rng.uniform(0.19, d - 0.26)
            u = times(0.081)
            x = rng.uniform(230, 2600)
            h = grain(u, 590, 5670) * np.exp(-u * rng.uniform(74, 203)) + 0.45 * modes(
                u, [x, x * 1.82], [1, 0.65], [0.016, 0.005]
            )
            at(
                a,
                p,
                edge(h, 0.00052, 0.01),
                0.61 + 2.31 * rng.random() ** 3,
                rng.uniform(-0.57, 0.14),
            )
    if kind == "foglie":
        for j in range(106):
            rub(
                a,
                rng.uniform(0.01, d - 0.43),
                rng.uniform(0.09, 0.38),
                rng.uniform(-0.89, 0.89),
                rng.uniform(0.063, 0.241),
                1810,
                7900,
                31,
            )
    if kind == "piazza":
        for j in range(48):
            at(
                a,
                rng.uniform(0.01, d - 0.57),
                wood(times(0.41), rng.uniform(1.13, 2.4)),
                rng.uniform(0.18, 0.69),
                rng.uniform(-0.79, 0.79),
            )
    if kind == "mare":
        for sec in np.arange(0.1, d - 2.37, 3.8):
            texture(a, sec, "onda", rng.uniform(-0.5, 0.5), 4.6)
            rub(a, sec + 0.67, 1.69, rng.uniform(-0.7, 0.7), 0.67, 1662, 7610, 26)
    return a


def effect(kind, d, parts, pitch):
    t = times(d)
    a = space(d)
    for x in parts:
        texture(a, *x)
    if kind == "vento":
        u = t / d
        freq = pitch * 127 * (1 + 4.4 * u**3)
        tone0 = np.sin(TAU * np.cumsum(freq) / SR)
        z = 0.57 * grain(t, 110, 400) + 0.29 * grain(t, 630, 3410) + 0.33 * tone0
        at(a, 0, z * np.sin(PI * u) ** 1.43, 0.68)
    if kind == "frattura":
        for i in range(8):
            u = t / d
            freq = (
                pitch
                * rng.uniform(110, 510)
                * (
                    1
                    + rng.uniform(-0.26, 0.68) * np.sin(PI * u * rng.uniform(0.5, 1.3)) ** 2
                    + 0.026 * flow(t, 13)
                )
            )
            z = np.sin(TAU * np.cumsum(freq) / SR) * np.sin(PI * u) ** 0.91
            at(a, 0, z, 0.025)
        at(
            a,
            0,
            (0.070 * grain(t, 83, 731) + 0.023 * grain(t, 610, 5620)) * np.sin(PI * u) ** 0.71,
            0.96,
        )
        for k in range(18):
            rub(
                a,
                rng.uniform(0.1, d * 0.71),
                rng.uniform(0.051, 0.29),
                0,
                rng.uniform(0.07, 0.22),
                126,
                4277,
                46,
            )
    if kind == "massa":
        for k in range(2):
            at(a, 0.063 + k * 0.073, drum(pitch * (0.73 + 0.54 * k)), 0.95 - 0.4 * k)
        rub(a, 0.032, d * 0.77, 0, 0.24, 41, 194, 16)
    if kind == "cuore":
        for u, g in [(0, 0.75), (0.3, 0.48), (1.54, 0.72)]:
            if d > u + 0.13:
                at(a, u + 0.01, drum(pitch * (1.38 if g < 0.5 else 1.0)), g)
    if kind == "tessuto":
        rub(a, 0.043, d * 0.46, 0, 0.14, 278, 2930, 12)
        rub(a, d * 0.31, d * 0.58, 0, 0.094, 620, 5112, 22)
    if kind == "vetro":
        for j in range(14):
            at(
                a,
                rng.uniform(0.01, d * 0.64),
                strike("vetro", rng.uniform(0.73, 1.24) * pitch, 0.47),
                rng.uniform(0.03, 0.38),
            )
    if kind == "segno":
        for i, f in enumerate([368, 552]):
            at(
                a,
                0.025 + i * 0.085,
                modes(
                    times(0.34),
                    [f * pitch, f * pitch * 2.013, f * pitch * 3.07],
                    [0.5, 0.2, 0.11],
                    [0.096, 0.062, 0.032],
                ),
                0.49,
            )
    return edge(filt(a.mean(axis=1), 38, 11980), 0.006, min(0.097, d / 5))


def phrase(d, voices, drums, beats, rt, loop):
    layers = []
    for k, (style, p, offset, unit, gain, seq) in enumerate(voices):
        steps = []
        for i, word in enumerate(seq.split()):
            if word == "-":
                continue
            bits = word.split("/")
            tones = bits[0].split("+")
            mult = float(bits[1]) if len(bits) > 1 else 1.0
            loud = float(bits[2]) if len(bits) > 2 else 1.0
            for j, n in enumerate(tones):
                pos = max(0, offset + unit * i + rng.uniform(-0.011, 0.011) + j * 0.018)
                if pos > d - 0.04:
                    continue
                duration = unit * mult
                if style in ("arpa", "corda", "goccia"):
                    duration = max(1.53, duration)
                if style in ("arco", "fiato", "ancia", "viola", "corno", "vetro"):
                    duration *= 1.13
                steps.append(
                    (
                        pos,
                        int(n),
                        duration,
                        loud * gain * rng.uniform(0.86, 1.08) / (len(tones) ** 0.5),
                    )
                )
        layers.append((style, steps, p))
    return ensemble(d, layers, rt, loop, drums, beats)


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


def tone(note, kind, d, v=1.0):
    if kind == "piano":
        return felt(note, min(v, 0.78), d)
    return acoustic_tone(note, kind, d, v)
