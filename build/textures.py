"""Draws the seamless material textures used in the 'try it on' room.  Run:  python3 build/textures.py"""
import numpy as np, os
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "room")
R = np.random.default_rng(7)
def noise(h, w, sy, sx, p=1.0):
    "Seamless noise; larger sy/sx stretch it down/across. Range about -1..1"
    fy, fx = np.fft.fftfreq(h)[:, None] * h, np.fft.fftfreq(w)[None, :] * w
    f = np.exp(-((fy * sy / h) ** 2 + (fx * sx / w) ** 2) * p)
    f[0, 0] = 0
    n = np.fft.ifft2(np.fft.fft2(R.standard_normal((h, w))) * f).real
    return n / (n.std() * 2.2)
def col(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def tint(base, v): return base[None, None] * (1 + v[..., None]) if base.ndim == 1 else base * (1 + v[..., None])
def save(a, n, q=74):
    Image.fromarray(a.clip(0, 255).astype("uint8")).save(f"{OUT}/{n}.webp", "WEBP", quality=q, method=6)
def grain(h, w, k=1.0):
    "Wood grain running down the image"
    warp = noise(h, w, 220, 26) * 7
    x = np.arange(w)[None, :] + warp
    rings = np.sin(x / 5.2 + noise(h, w, 260, 40) * 4) * .5 + np.sin(x / 1.9) * .25
    return k * (rings * .07 + noise(h, w, 90, 1.2) * .07 + noise(h, w, 160, 30) * .07)
def boards(h, w, n, c, joint=2, dark=.45, spread=.09, ends=True):
    a = tint(col(c), grain(h, w)); bw = w // n
    for i in range(n):
        s = slice(i * bw, (i + 1) * bw)
        off = int(R.integers(0, h)); a[:, s] = np.roll(a[:, s], off, 0)
        if ends:
            cut = int((i * .37 % 1) * h)
            m = np.ones(h) * (1 + R.uniform(-spread, spread)); m2 = 1 + R.uniform(-spread, spread)
            m[:cut] = m2; a[:, s] *= m[:, None, None]; a[cut:cut + joint, s] *= dark; a[0:joint, s] *= dark; a[:, s] = np.roll(a[:, s], int(R.integers(0, h)), 0)
        else: a[:, s] *= 1 + R.uniform(-spread, spread)
        a[:, i * bw:i * bw + joint] *= dark; a[:, i * bw + joint:i * bw + joint + 2] *= 1.08
    return a

# 1. Clay tile: soft layered stone in large staggered pieces
h, w = 512, 1024
a = tint(col("#c9b29b"), noise(h, w, 7, 150) * .10 + noise(h, w, 2, 26) * .05 + noise(h, w, 1, 1) * .035 + noise(h, w, 60, 60) * .05)
pits = noise(h, w, 2.2, 9); a *= np.where(pits > .95, .84, 1)[..., None]
for r in range(2):
    y = slice(r * 256, r * 256 + 256)
    for c in range(2):
        x0 = c * 512 + r * 256; xs = np.arange(x0, x0 + 512) % w
        a[y][:, xs] = a[y][:, xs]
        blk = a[y]; blk[:, xs] *= 1 + R.uniform(-.06, .06); a[y] = blk
        for k, v in ((0, .6), (1, .6), (2, .82), (3, 1.08)): a[y, (x0 + k) % w] *= v
    for k, v in ((0, .6), (1, .6), (2, .82), (3, 1.08)): a[r * 256 + k] *= v
save(a, "clay")
# 2. PVC slats for walls
h, w = 768, 384; n = 12; s = w // n
a = tint(col("#b98a5e"), grain(h, w, .9)); u = (np.arange(w) % s) / s
prof = np.where(u < .22, .22 + u * .5, np.sin(np.clip((u - .22) / .78, 0, 1) * np.pi).clip(0) ** .35 * .32 + .74)
a *= prof[None, :, None]; save(a, "vox-wall")
# 3. PVC ceiling boards and 4. herringbone floor
save(boards(768, 512, 5, "#d3ad84", 3, .55, .05, False), "vox-ceiling")
L, B = 256, 64; S = L * 2; a = np.zeros((S, S, 3)); g = tint(col("#a9794c"), grain(S, S, 1.0)); gt = tint(col("#a9794c"), grain(S, S, 1.0).T)
yy, xx = np.mgrid[0:S, 0:S]; bx, by = xx // B, yy // B; m = L // B
k = (bx - by) % (2 * m); hor = k < m
n8 = S // B; idv = np.where(hor, by * 31 + ((bx - k) % n8) * 7, 400 + bx * 17 + ((by - (2 * m - 1 - k)) % n8) * 13)
tone = 1 + ((np.sin(idv * 12.9898) * 43758.5453) % 1 - .5) * .24
a = np.where(hor[..., None], gt, g) * tone[..., None]
along = np.where(hor, k * B + xx % B, (2 * m - 1 - k) * B + yy % B); across = np.where(hor, yy % B, xx % B)
edge = (across < 2) | (along < 2); a[edge] *= .5; a[(across == 2) | (along == 2)] *= 1.1
save(a, "vox-floor")
# 5. PET felt: quarter-circle relief, as in the brochure
h = w = 768; T = 192; felt = noise(h, w, 1, 1) * .05 + noise(h, w, 9, 1.5) * .05 + noise(h, w, 1.5, 9) * .05
v = np.zeros((h, w)); sh = np.ones((h, w)); tones = [.0, -.13, .11, -.22]
for r in range(4):
    for c in range(4):
        o = int(R.integers(0, 4)); b = R.permutation(4); yy, xx = np.mgrid[0:T, 0:T].astype(float)
        cy, cx = (0 if o < 2 else T), (0 if o % 2 == 0 else T); d = np.hypot(yy - cy, xx - cx)
        t = np.where(d < T * .98, tones[b[0]], tones[b[1]]); e = np.ones((T, T)); rim = d - T * .98
        e = np.where((rim > 0) & (rim < 13), .72 + rim / 13 * .28, e); e = np.where((rim < 0) & (rim > -4), 1.13, e)
        e[:3] *= .7; e[:, :3] *= .7
        v[r * T:(r + 1) * T, c * T:(c + 1) * T] = t; sh[r * T:(r + 1) * T, c * T:(c + 1) * T] = e
save(tint(col("#98a3a4"), v + felt) * sh[..., None], "pet-wall")
# 6. PET baffles across the ceiling: hanging fins with shadow between
h, w = 192, 256; a = tint(col("#dfe0db"), noise(h, w, 1, 1) * .02); y = np.arange(h) % 64
fin = y < 20; f = tint(col("#7f9150"), noise(h, w, 1, 1) * .05 + noise(h, w, 2, 12) * .05)
a = np.where(fin[:, None, None], f * np.where(y < 4, .62, 1.04)[:, None, None], a * np.clip(.5 + (y - 20) / 30, .5, 1)[:, None, None]); save(a, "pet-ceiling")
# 7. Carpet tile, laid quarter-turn
h = w = 512; T = 256; st = noise(h, w, 24, 1.3); st2 = noise(h, w, 1.3, 24); fine = noise(h, w, .7, .7)
m = ((np.arange(h)[:, None] // T + np.arange(w)[None, :] // T) % 2) == 0
hue = np.where(np.where(m, noise(h, w, 34, 5), noise(h, w, 5, 34))[..., None] > .55, col("#4f9a9c")[None, None], col("#5d6e70")[None, None])
a = tint(hue, np.where(m, st, st2) * .13 + fine * .15 + np.where(m, .05, -.05)); a[::T] *= .8; a[:, ::T] *= .8
save(a, "carpet", 62)
# 8. WPC deck boards with fine grooves
h, w = 768, 480; a = boards(h, w, 4, "#8d603f", 6, .25, .08); u = np.arange(w) % 120
a *= np.where((u > 10) & (u < 114) & (u % 9 < 2), .74, 1)[None, :, None]; save(a, "wpc")
print({f: os.path.getsize(f"{OUT}/{f}") // 1024 for f in sorted(os.listdir(OUT))})
