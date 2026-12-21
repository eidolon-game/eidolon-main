"""Rebuild the eleven dry, positional one-shots for Eidolon • Prima Discesa."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import random
import runpy
import struct
import wave


ROOT = Path(__file__).resolve().parents[4]
OUTPUT = ROOT / "ContentSource/FirstDescentAudio"
M2 = ROOT / "Studio/Tools/audio/m2/render_m2.py"
sketch = runpy.run_path(str(M2))
RATE = 48_000

# ID -> gameplay event, length in milliseconds, peak dBFS.
CUES = {
    "sfx_footstep_stone": ("step", 320, -13),
    "sfx_kael_jump": ("jump", 420, -11),
    "sfx_kael_land": ("land", 560, -7),
    "sfx_kael_dodge": ("dodge", 490, -10),
    "sfx_combat_telegraph": ("windup", 550, -9),
    "sfx_crawler_bite": ("bite", 310, -10),
    "sfx_weapon_sword": ("sword", 450, -11),
    "sfx_combat_hit": ("damage", 350, -7),
    "sfx_combat_parry": ("parry", 480, -8),
    "sfx_gate_open": ("gate_open", 1320, -9),
    "sfx_room_exit": ("exit", 900, -12),
}


def frames(ms):
    return round(ms * RATE / 1000)


class Voice:
    """Mix damped modes and resonant bands. Times are in ms, frequencies in Hz."""

    def __init__(self, cue):
        _, length, self.peak_db = CUES[cue]
        self.mix = [0.] * frames(length)
        self.rng = random.Random("Eidolon/AbyssFloor001/" + cue)
        if cue in sketch["CUES"]:
            # Preserve the M2 gesture at low level, dulling the broadband attack.
            duration, _ = sketch["CUES"][cue]
            filtered = []
            low = 0.
            for x in sketch["render"](cue, duration):
                low += .24 * (x - low)
                filtered.append(low)
            self.add(0, .22, filtered)

    def add(self, start, gain, layer):
        offset = frames(start)
        scale = gain / max(map(abs, layer))
        for i, x in enumerate(layer, offset):
            self.mix[i] += x * scale

    def layer(self, start, length, gain, hz, *, attack=2, decay=60, end=None, q=None):
        """A swept partial, or noise through a constant-peak biquad when Q is set."""
        n = frames(length)
        if q is not None:
            angle = math.tau * hz / RATE
            alpha = math.sin(angle) / (2 * q)
            a = alpha / (1 + alpha)
            b = 2 * math.cos(angle) / (1 + alpha)
            c = (alpha - 1) / (1 + alpha)
            x1 = x2 = y1 = y2 = 0.
        samples = []
        for i in range(n):
            t = i * 1000 / RATE
            if q is None:
                # Integral of a linear pitch sweep.
                freq = hz if end is None else hz + .5 * (end - hz) * t / length
                x = math.sin(math.tau * freq * i / RATE)
            else:
                noise = self.rng.uniform(-1, 1)
                x = a * (noise - x2) + b * y1 + c * y2
                x2, x1, y2, y1 = x1, noise, y1, x
            envelope = min(1., t / attack, (length - t) / min(35, length / 3))
            samples.append(x * envelope * math.exp(-t / decay))
        self.add(start, gain, samples)

    def grit(self, start, count, spread, gain):
        # Sparse stone fragments with shorter, softer bounces.
        for i in range(count):
            at = start + spread * (i + self.rng.random()) / count
            pitch = self.rng.uniform(850, 3900)
            self.layer(at, 43, gain * (1 - .7 * i / count), pitch, q=6, attack=.6, decay=7)

    def encode(self):
        # Remove subsonic content, taper both ends, then set the cue's peak.
        low = 0.
        high = []
        cutoff = 1 - math.exp(-math.tau * 28 / RATE)
        for i, x in enumerate(self.mix):
            low += cutoff * (x - low)
            fade = min(1., i / frames(1), (len(self.mix) - 1 - i) / frames(25))
            high.append(fade * math.tanh(x - low))
        scale = 32768 * 10 ** (self.peak_db / 20) / max(map(abs, high))
        pcm = [round(x * scale) for x in high]
        buf = io.BytesIO()
        with wave.open(buf, "wb") as stream:
            stream.setparams((1, 2, RATE, len(pcm), "NONE", "not compressed"))
            stream.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
        return buf.getvalue(), pcm


def render(cue):
    v = Voice(cue)
    event = CUES[cue][0]
    if event == "step":
        # Heel, flexing leather, toe, loose grains.
        v.layer(0, 130, .53, 146, end=84, decay=23)
        v.layer(3, 92, .37, 790, q=1.2, decay=20)
        v.layer(57, 140, .24, 242, q=1.7, decay=37)
        v.grit(48, 7, 169, .14)
    elif event == "jump":
        v.layer(0, 127, .46, 125, end=189, decay=27)
        v.layer(6, 144, .56, 1030, q=1.6, decay=42)
        v.layer(42, 350, .32, 440, q=.85, attack=86, decay=123)
        v.grit(15, 6, 145, .15)
    elif event == "land":
        # Stagger the boots. Low floor modes linger after the second boot.
        for at, level in [(0, 1), (46, .71)]:
            v.layer(at, 195, .62 * level, 118, end=46, decay=38)
            v.layer(at, 210, .41 * level, 330, q=1.3, decay=39)
            v.layer(at, 96, .29 * level, 2200, q=.93, decay=19)
        v.layer(11, 529, .21, 64, q=4.2, attack=44, decay=165)
        v.grit(35, 18, 372, .18)
    elif event == "dodge":
        # Boot scuff, cloth passing the ear and a low trailing flap.
        v.layer(0, 95, .40, 1740, q=1.5, decay=22)
        v.layer(7, 385, .73, 303, q=1.2, attack=89, decay=150)
        v.layer(40, 255, .33, 838, q=1.5, attack=67, decay=94)
        v.layer(144, 342, .43, 139, q=2.3, attack=37, decay=111)
    elif event == "windup":
        # Chitin clicks accelerate under a narrowing breath before the jaws close.
        v.layer(0, 545, .58, 393, q=2.3, attack=248, decay=580)
        v.layer(52, 460, .36, 1485, q=3.7, attack=292, decay=440)
        for i, at in enumerate((0, 139, 247, 334, 405, 463)):
            v.layer(at, 77, .35 + i * .041, 821 + i * 71, q=8, attack=1, decay=17)
            v.layer(at + 4, 80, .24, 208 + i * 12, end=134, decay=21)
    elif event == "bite":
        # Jaw closure is audible even on a miss. No body impact in this take.
        for at, pitch in [(0, 1560), (12, 2081), (39, 1140)]:
            v.layer(at, 108, .60, pitch, q=7, attack=.7, decay=12)
        v.layer(1, 133, .44, 352, end=179, decay=23)
        v.layer(35, 275, .24, 560, q=1.9, decay=61)
    elif event == "sword":
        v.layer(0, 129, .24, 731, q=2.1, decay=43)
        v.layer(18, 367, .73, 441, q=1.6, attack=126, decay=116)
        v.layer(68, 275, .42, 1216, q=1.9, attack=59, decay=96)
        v.layer(123, 310, .16, 1581, end=1350, attack=31, decay=103)
    elif event == "damage":
        v.layer(0, 242, .76, 129, end=38, decay=39)
        v.layer(1, 111, .55, 818, q=1.2, decay=17)
        v.layer(13, 332, .34, 196, q=2.8, decay=78)
        v.layer(37, 105, .21, 2480, q=1.7, decay=23)
    elif event == "parry":
        v.layer(0, 116, .77, 1021, q=1.1, attack=1, decay=18)
        for pitch, gain in [(536, .28), (875, .18), (1822, .22), (3024, .11)]:
            v.layer(2, 478, gain, pitch, decay=106000 / pitch)
        v.layer(11, 261, .27, 194, q=3, decay=42)
    elif event == "gate_open":
        # Metal latch, grinding tracks, heavy stop.
        v.layer(0, 234, .53, 329, q=4.1, decay=40)
        v.layer(6, 290, .28, 738, decay=62)
        v.layer(71, 991, .44, 113, q=2.5, attack=211, decay=740)
        v.layer(120, 895, .22, 428, q=1.8, attack=352, decay=813)
        v.grit(110, 31, 917, .15)
        v.layer(946, 372, .65, 87, end=59, decay=66)
        v.layer(960, 289, .53, 286, q=1.6, decay=51)
    elif event == "exit":
        # Air from the far side of the threshold, with two fading stone modes.
        v.layer(0, 731, .65, 271, q=2.2, attack=75, decay=229)
        v.layer(3, 891, .34, 109, end=98, attack=35, decay=216)
        v.layer(24, 812, .16, 163, end=160, attack=82, decay=272)
        v.layer(51, 622, .25, 705, q=3, attack=119, decay=170)
    else:
        raise ValueError(f"Unknown event: {event}")
    return v.encode()


def build():
    if RATE != sketch["RATE"]:
        raise ValueError("Incompatible M2 sample rate")
    files = {}
    manifest = {
        "format": "PCM16", "channels": 1, "sample_rate": RATE, "loop": False,
        "rights": "EIDOLON original procedural synthesis. All rights reserved. See COPYRIGHT.md.",
        "generator": Path(__file__).resolve().relative_to(ROOT).as_posix(),
        "m2": M2.relative_to(ROOT).as_posix(),
        "m2_sha256": hashlib.sha256(M2.read_bytes()).hexdigest(),
        "cues": [],
    }
    for cue, (event, length, _) in CUES.items():
        data, pcm = render(cue)
        filename = cue + ".wav"
        files[filename] = data
        manifest["cues"].append({
            "event": event, "id": cue, "file": filename,
            "source": "minute + M2/" + cue if cue in sketch["CUES"] else "minute",
            "duration_ms": length, "frames": len(pcm), "peak_sample": max(map(abs, pcm)),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    files["manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write to a new directory. Default: verify committed files.")
    args = parser.parse_args()
    files = build()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        for name, data in files.items():
            (args.output / name).write_bytes(data)
    else:
        for name, data in files.items():
            if (OUTPUT / name).read_bytes() != data:
                raise SystemExit(f"Render differs from {name}")
    print(f"{len(CUES)} cues, manifest SHA-256 {hashlib.sha256(files['manifest.json']).hexdigest()}")


if __name__ == "__main__":
    main()
