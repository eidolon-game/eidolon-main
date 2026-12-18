"""Procedural PBR placeholder textures for La Gola (albedo + normal + roughness), 1024px, tileable.
Each set also writes a .prompt.txt with the AI prompt to regenerate it in high quality later."""
import numpy as np, os, json
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "..", "Content_Raw", "Textures")
os.makedirs(OUT, exist_ok=True)
N = 1024
rng = np.random.default_rng(7)

def fbm(n, octaves=6, persistence=0.5, scale=4.0, seed=0):
    """tileable fractal noise via periodic value noise"""
    r = np.random.default_rng(seed); total = np.zeros((n, n)); amp = 1.0; freq = scale; norm = 0
    for o in range(octaves):
        f = int(max(2, round(freq))); grid = r.random((f, f))
        # bilinear upsample tileable
        gx = np.linspace(0, f, n, endpoint=False); x0 = np.floor(gx).astype(int); tx = gx - x0; x1 = (x0 + 1) % f
        g = grid[np.ix_(x0, x0)] * np.outer(1 - tx, 1 - tx) + grid[np.ix_(x1, x0)] * np.outer(tx, 1 - tx) + grid[np.ix_(x0, x1)] * np.outer(1 - tx, tx) + grid[np.ix_(x1, x1)] * np.outer(tx, tx)
        # smoothstep
        total += amp * g; norm += amp; amp *= persistence; freq *= 2
    t = total / norm; return (t - t.min()) / (t.max() - t.min() + 1e-9)

def voronoi(n, cells=12, seed=0):
    r = np.random.default_rng(seed); pts = r.random((cells * cells, 2))
    ys, xs = np.mgrid[0:n, 0:n] / n; d1 = np.full((n, n), 9.0); d2 = np.full((n, n), 9.0)
    for p in pts:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                d = np.hypot(xs - (p[0] + ox), ys - (p[1] + oy)); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
    return d1, d2

def normal_from_height(h, strength=6.0):
    gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
    nx = -gx * strength; ny = -gy * strength; nz = np.ones_like(h); l = np.sqrt(nx*nx + ny*ny + nz*nz)
    return np.stack([(nx/l + 1) / 2, (ny/l + 1) / 2, nz/l], -1)

def save(name, albedo, height, rough, prompt, nstrength=6.0):
    if os.path.exists(f"{OUT}/T_{name}_R.png") and os.path.exists(f"{OUT}/T_{name}.prompt.txt"): print("skip", name); return
    rough = np.broadcast_to(np.asarray(rough, dtype=float), height.shape)
    Image.fromarray((np.clip(albedo, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/T_{name}_D.png")
    Image.fromarray((normal_from_height(height, nstrength) * 255).astype(np.uint8)).save(f"{OUT}/T_{name}_N.png")
    Image.fromarray((np.clip(rough, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/T_{name}_R.png")
    with open(f"{OUT}/T_{name}.prompt.txt", "w") as f: f.write(prompt)
    print("ok", name)

def tint(h, c0, c1): return np.stack([c0[i] + (c1[i] - c0[i]) * h for i in range(3)], -1)

# 1. Pietra di Soglia (city stone)
d1, d2 = voronoi(N, 9, 1); mortar = np.clip((d2 - d1) * 14, 0, 1); grain = fbm(N, 7, 0.55, 6, 11)
h = mortar * 0.85 + grain * 0.15; alb = tint(grain, (0.36, 0.33, 0.29), (0.55, 0.52, 0.47)) * (0.55 + 0.45 * mortar[..., None])
save("Pietra_Soglia", alb, h, 0.75 + 0.2 * (1 - mortar), "seamless PBR texture, weathered medieval grey sandstone block wall, dark mortar, moss in cracks, 4k, albedo/normal/roughness", 8)

# 2. Sale delle Cripte (salt crust)
g = fbm(N, 8, 0.6, 5, 2); crack = np.clip(1 - np.abs(fbm(N, 5, 0.5, 3, 3) - 0.5) * 12, 0, 1)
h = g * 0.7 + crack * 0.3; alb = tint(g, (0.72, 0.7, 0.64), (0.92, 0.9, 0.84)) * (1 - 0.35 * crack[..., None])
save("Sale_Cripte", alb, h, 0.6 + 0.3 * g, "seamless PBR texture, crystalline salt crust cave wall, pale grey-white, thin dark cracks, subtle sparkle, damp, 4k", 5)

# 3. Osso (bone floor for Gashadokuro lair)
d1b, d2b = voronoi(N, 20, 4); shards = np.clip((d2b - d1b) * 22, 0, 1); bg = fbm(N, 6, 0.5, 8, 5)
h = shards * 0.6 + bg * 0.4; alb = tint(bg, (0.62, 0.58, 0.46), (0.86, 0.82, 0.68)) * (0.5 + 0.5 * shards[..., None])
save("Ossario", alb, h, 0.55 + 0.3 * bg, "seamless PBR texture, floor of packed yellowed human bones and skulls, dusty, dark gaps, 4k", 7)

# 4. Corteccia rovesciata (upside-down forest bark)
ys = np.linspace(0, 1, N)[:, None]; stripes = (np.sin(ys * 2 * np.pi * 28 + fbm(N, 5, 0.5, 4, 8) * 6) + 1) / 2
bark = fbm(N, 7, 0.55, 9, 9); h = stripes * 0.5 + bark * 0.5
alb = tint(bark, (0.07, 0.1, 0.06), (0.2, 0.27, 0.14)) * (0.6 + 0.4 * stripes[..., None])
save("Corteccia_Rovesciata", alb, h, 0.85 - 0.15 * bark, "seamless PBR texture, dark mossy tree bark with bioluminescent green veins, deep ridges, dark fantasy, 4k", 9)

# 5. Roccia bagnata (Lago delle Campane)
r = fbm(N, 8, 0.6, 4, 12); wet = fbm(N, 4, 0.5, 2, 13)
alb = tint(r, (0.05, 0.08, 0.11), (0.18, 0.24, 0.3)) * (0.7 + 0.3 * wet[..., None])
save("Roccia_Bagnata", alb, r, 0.25 + 0.4 * (1 - wet), "seamless PBR texture, wet dark blue-grey slate rock, water sheen, algae, cave lake shore, 4k", 6)

# 6. Terra della piazza
t = fbm(N, 7, 0.55, 7, 20); pebbles = np.clip((voronoi(N, 30, 21)[0] < 0.012).astype(float), 0, 1)
h = t * 0.8 + pebbles * 0.2; alb = tint(t, (0.22, 0.19, 0.15), (0.4, 0.35, 0.27)) * (1 - 0.3 * pebbles[..., None])
save("Terra_Piazza", alb, h, 0.9, "seamless PBR texture, packed dirt town square with scattered pebbles and straw, medieval, muddy edges, 4k", 5)

# 7. Legno (case)
yv = np.linspace(0, 1, N)[None, :]; planks = ((yv * 6) % 1 < 0.95).astype(float); grainw = fbm(N, 6, 0.6, 12, 30)
h = planks * 0.6 + grainw * 0.4; alb = tint(grainw, (0.28, 0.17, 0.09), (0.45, 0.3, 0.16)) * (0.5 + 0.5 * planks[..., None])
save("Legno_Case", alb, h, 0.7, "seamless PBR texture, old dark oak wooden planks, weathered, nail heads, medieval house, 4k", 6)

# 8. Ghiaccio della Caldera Bianca (criovulcano)
ice = fbm(N, 8, 0.65, 3, 40); frac = np.clip(1 - np.abs(fbm(N, 4, 0.5, 5, 41) - 0.5) * 18, 0, 1)
alb = tint(ice, (0.6, 0.78, 0.92), (0.85, 0.95, 1.0)) * (1 - 0.5 * frac[..., None])
save("Ghiaccio_Caldera", alb, ice * 0.7 + frac * 0.3, 0.15 + 0.2 * ice, "seamless PBR texture, blue glacial ice with deep fractures, frozen lava texture, cryovolcano, 4k", 5)


# 9. Carne (La Bocca, Il Ventre)
g = fbm(N, 7, 0.6, 5, 21); veins = np.clip(1 - np.abs(fbm(N, 5, 0.5, 4, 22) - 0.5) * 16, 0, 1); d1c, d2c = voronoi(N, 14, 23); pores = np.clip(d1c * 9, 0, 1)
h = g * 0.5 + (1 - pores) * 0.3 + veins * 0.2; alb = tint(g, (0.42, 0.14, 0.16), (0.68, 0.3, 0.3)) * (1 - 0.3 * veins[..., None]) + np.stack([veins * 0.1, np.zeros_like(veins), veins * 0.2], -1)
save("Carne", alb, h, 0.25 + 0.2 * g, "seamless PBR texture, wet raw flesh wall, pulsing veins, dark red tissue, glistening, organic cave, 4k", 7)

# 10. Legno marcio (argano, travi)
grain = fbm(N, 8, 0.65, 12, 31); ring = np.abs(np.sin((np.mgrid[0:N, 0:N][1] / N * 40 + fbm(N, 4, 0.5, 2, 32) * 6))); rot = fbm(N, 5, 0.5, 3, 33) ** 2
h = grain * 0.5 + ring * 0.3 - rot * 0.3; alb = tint(ring, (0.2, 0.14, 0.09), (0.36, 0.27, 0.17)) * (1 - 0.6 * rot[..., None]) + np.stack([np.zeros_like(rot), rot * 0.12, rot * 0.05], -1)
save("Legno_Marcio", alb, h, 0.7 + 0.25 * rot, "seamless PBR texture, rotten dark oak planks, green mould patches, splintered, damp, medieval, 4k", 6)

# 11. Cristallo (gravità rotta, Caldera)
d1x, d2x = voronoi(N, 7, 41); facets = np.clip((d2x - d1x) * 6, 0, 1); shine = fbm(N, 4, 0.5, 6, 42)
h = facets * 0.8 + shine * 0.2; alb = tint(facets, (0.55, 0.7, 0.95), (0.85, 0.95, 1.0)) * (0.6 + 0.4 * shine[..., None])
save("Cristallo", alb, h, 0.08 + 0.15 * (1 - facets), "seamless PBR texture, faceted pale blue crystal surface, translucent, inner glow, sharp edges, 4k", 9)

# 12. Scaglie (bestie, salamandre, draghi)
d1s, d2s = voronoi(N, 24, 51); scale = np.clip((d2s - d1s) * 18, 0, 1); dome = np.clip(1 - d1s * 14, 0, 1)
h = dome * 0.8 + scale * 0.2; alb = tint(dome, (0.14, 0.2, 0.14), (0.36, 0.45, 0.3)) * (0.5 + 0.5 * scale[..., None])
save("Scaglie", alb, h, 0.35 + 0.3 * (1 - dome), "seamless PBR texture, reptile scales, dark green-brown, overlapping, slightly wet, creature skin, 4k", 8)

# 13. Pelliccia (barghest, lupi, cavalcature)
strands = fbm(N, 9, 0.7, 30, 61); dirn = np.abs(np.sin(np.mgrid[0:N, 0:N][0] / N * 300 + strands * 20)); clumps = fbm(N, 4, 0.5, 4, 62)
h = dirn * 0.6 + strands * 0.4; alb = tint(clumps, (0.12, 0.09, 0.07), (0.3, 0.24, 0.18)) * (0.6 + 0.4 * dirn[..., None])
save("Pelliccia", alb, h, 0.8, "seamless PBR texture, dark matted animal fur, wet, clumped strands, wolf-like, 4k", 4)

# 14. Pelle (NPC, personaggio)
pore = fbm(N, 8, 0.6, 20, 71); blotch = fbm(N, 4, 0.5, 3, 72)
h = pore; alb = tint(blotch, (0.7, 0.52, 0.42), (0.82, 0.64, 0.54)) * (0.92 + 0.08 * pore[..., None])
save("Pelle", alb, h, 0.45 + 0.15 * pore, "seamless PBR texture, human skin, pores, subtle freckles, neutral tone, 4k", 2)

# 15. Ferro battuto (armi, argano, guardie)
scratch = np.abs(np.sin(np.mgrid[0:N, 0:N][1] / N * 500 + fbm(N, 3, 0.5, 2, 81) * 12)) ** 8; rust = fbm(N, 5, 0.5, 3, 82) ** 3; hammer = voronoi(N, 10, 83)[0]
h = (1 - hammer * 8).clip(0, 1) * 0.6 + scratch * 0.2 - rust * 0.2; alb = tint(rust, (0.3, 0.3, 0.32), (0.45, 0.25, 0.15))
save("Ferro_Battuto", alb, h, 0.35 + 0.5 * rust, "seamless PBR texture, hammered dark iron, scratches, rust spots, forge metal, 4k", 5)

json.dump({"generator": "gen_textures.py", "resolution": N, "note": "placeholder procedural; regenerate with AI (prompts in *.prompt.txt) on a 24GB GPU"}, open(f"{OUT}/manifest.json", "w"), indent=2)
