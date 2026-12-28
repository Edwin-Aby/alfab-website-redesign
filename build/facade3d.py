"""Renders the 'try it on' building, one picture per material.  Needs: pip install mitsuba numpy pillow
Run:  python3 build/facade3d.py OUTDIR [materials,comma] [width] [samples]"""
import sys, os, json, struct, zlib, tempfile
import numpy as np, mitsuba as mi
import drjit as dr
mi.set_variant("llvm_ad_rgb", "scalar_rgb")   # llvm is about ten times faster, when LLVM is installed
from mitsuba import ScalarTransform4f as T
W, D, BAY, GF, FH, NF, PLINTH, TOP = 16.0, 9.6, 3.2, 4.0, 3.4, 3, .3, 15.2
FRONT = dict(O=(0, 0, 0), U=(1, 0, 0), N=(0, -1, 0), L=W); SIDE = dict(O=(W, 0, 0), U=(0, 1, 0), N=(1, 0, 0), L=D)
def openings(side):
    o = []
    for b in range(3 if side else 5):
        for f in range(NF):
            if (b == 2 if side else b == 0): continue
            z = GF + f * FH; o.append((b * BAY + .4, b * BAY + 2.8, z + .75, z + 2.85, "w"))
    if side: o += [(.4, 2.8, 1.0, 3.1, "w"), (3.6, 6.0, 1.0, 3.1, "w")]
    else: o += [(3.6, 12.4, .02, 3.35, "door"), (13.2, 15.6, 1.0, 3.1, "w")]
    return o
class Mesh:
    def __init__(s): s.v, s.uv, s.f = [], [], []
    def poly(s, pts, uv):
        n = len(s.v); s.v += [tuple(p) for p in pts]; s.uv += uv
        s.f += [(n, n + i, n + i + 1) for i in range(1, len(pts) - 1)]
    def ply(s, path):
        v = np.zeros(len(s.v), dtype=[(k, "<f4") for k in ("x", "y", "z", "u", "v")]); a = np.array(s.v, "f4"); b = np.array(s.uv, "f4")
        v["x"], v["y"], v["z"], v["u"], v["v"] = a[:, 0], a[:, 1], a[:, 2], b[:, 0], b[:, 1]
        f = np.zeros(len(s.f), dtype=[("n", "u1"), ("i", "<i4", 3)]); f["n"] = 3; f["i"] = np.array(s.f)
        with open(path, "wb") as h:
            h.write(f"ply\nformat binary_little_endian 1.0\nelement vertex {len(v)}\nproperty float x\nproperty float y\nproperty float z\nproperty float u\nproperty float v\nelement face {len(f)}\nproperty list uchar int vertex_indices\nend_header\n".encode()); h.write(v.tobytes()); h.write(f.tobytes())
def P(F, u, z, d): return tuple(F["O"][i] + F["U"][i] * u + F["N"][i] * d + (z if i == 2 else 0) for i in range(3))
def box(m, F, u0, u1, z0, z1, d0, d1, uv=(0, 0), T_=4., turn=False):
    t = lambda a, b: (((b if turn else a) + uv[0]) / T_, ((a if turn else b) + uv[1]) / T_)
    q = lambda c: m.poly([P(F, *x) for x in c], [t(x[0] + x[2], x[1]) for x in c])
    q([(u0, z0, d1), (u1, z0, d1), (u1, z1, d1), (u0, z1, d1)])
    q([(u0, z0, d0), (u0, z0, d1), (u0, z1, d1), (u0, z1, d0)]); q([(u1, z0, d1), (u1, z0, d0), (u1, z1, d0), (u1, z1, d1)])
    q([(u0, z1, d1), (u1, z1, d1), (u1, z1, d0), (u0, z1, d0)]); q([(u0, z0, d0), (u1, z0, d0), (u1, z0, d1), (u0, z0, d1)])
def minus(r, ops, pad=.05):
    out = [r]
    for a0, a1, b0, b1, _ in ops:
        a0 -= pad; a1 += pad; b0 -= pad; b1 += pad; nxt = []
        for u0, u1, z0, z1 in out:
            if a1 <= u0 or a0 >= u1 or b1 <= z0 or b0 >= z1: nxt.append((u0, u1, z0, z1)); continue
            if z0 < b0: nxt.append((u0, u1, z0, b0))
            if z1 > b1: nxt.append((u0, u1, b1, z1))
            y0, y1 = max(z0, b0), min(z1, b1)
            if u0 < a0: nxt.append((u0, a0, y0, y1))
            if u1 > a1: nxt.append((a1, u1, y0, y1))
        out = nxt
    return [r for r in out if r[1] - r[0] > .015 and r[3] - r[2] > .015]
ROWS = [PLINTH, 2.15] + [GF + i * FH / 2 for i in range(NF * 2 + 1)] + [TOP]
def rows(k):
    r = []
    for a, b in zip(ROWS, ROWS[1:]): n = max(1, round((b - a) / (FH / 2) * k)); r += [a + (b - a) * i / n for i in range(n)]
    return r + [TOP]
# ---- textures
R = np.random.default_rng(11)
def noise(h, w, sy, sx):
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None, :]; f = np.exp(-((fy * sy) ** 2 + (fx * sx) ** 2) * 6); f[0, 0] = 0
    n = np.fft.ifft2(np.fft.fft2(R.standard_normal((h, w))) * f).real; return n / (n.std() * 2.2)
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
def tex(c, v):  # colours are given as seen on screen, so convert to linear light
    a = (hx(c)[None, None] * (1 + v[..., None])).clip(0, 1); a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    return dict(type="bitmap", bitmap=mi.Bitmap(a.astype("f4")), raw=True)
def wood(h=1024, w=1024):
    x = np.arange(w)[None] + noise(h, w, 500, 60) * 16
    return np.sin(x / 9 + noise(h, w, 600, 90) * 5) * .05 + np.sin(x / 3.1) * .025 + noise(h, w, 260, 2) * .07 + noise(h, w, 300, 60) * .07
def two(b): return dict(type="twosided", bsdf=b)
def paint(t, rough=.4, metal=0., spec=.5, coat=0.): return two(dict(type="principled", base_color=t, roughness=rough, metallic=metal, specular=spec, clearcoat=coat, clearcoat_gloss=.9))
flat = lambda c: tex(c, np.zeros((2, 2)))
def build(key):
    "Returns [(mesh, bsdf)] of the cladding"
    rng = np.random.default_rng(5); K = 5; ms = [Mesh() for _ in range(K)]; extra = Mesh(); bs = None; ex = None
    for F, ops in ((FRONT, openings(0)), (SIDE, openings(1))):
        L = F["L"]; corner = -.0
        def put(u0, u1, z0, z1, gap, d, k=None, jit=0., T_=4., turn=False, d0=0.):
            k = int(rng.integers(K)) if k is None else k; uv = tuple(rng.uniform(0, 8, 2)); d += rng.uniform(-jit, jit)
            for a in minus((max(u0, 0) + gap / 2, min(u1, L) - gap / 2, z0 + gap / 2, z1 - gap / 2), ops): box(ms[k], F, *a, d0, d, uv, T_, turn)
        if key.startswith("acp"):
            for a, b in zip(ROWS, ROWS[1:]):
                for i in range(round(L / 1.6)): put(i * 1.6, (i + 1) * 1.6, a, b, .045, .08)
        elif key == "hpl":
            r = rows(2)
            for j, (a, b) in enumerate(zip(r, r[1:])):
                u = -.8 * (j % 2)
                while u < L: put(u, u + 1.6, a, b, .03, .07, turn=True); u += 1.6
        elif key == "zinc":
            n = round(L / .4571)
            for i in range(n):
                put(i * L / n, (i + 1) * L / n, PLINTH, TOP, 0, .05, T_=6)
                for a in minus((i * L / n - .022, i * L / n + .022, PLINTH, TOP), ops): box(extra, F, *a, 0, .12)
            ex = paint(flat("#59636a"), .45, .5)
        elif key == "solid":
            r = rows(2)
            for j, (a, b) in enumerate(zip(r, r[1:])):
                for i in range(round(L / .8)):
                    u0, u1 = i * .8, i * .8 + .8; pcs = minus((u0 + .01, u1 - .01, a + .01, b - .01), ops); k = int(rng.integers(K))
                    for (p0, p1, q0, q1) in pcs:
                        if abs((p1 - p0) - .78) > .02 or (q1 - q0) < .3: box(ms[k], F, p0, p1, q0, q1, 0, .05); continue
                        cu, cz = [(.3, .3), (.7, .3), (.3, .7), (.7, .7)][(i * 3 + j * 5 + (i * j) % 3) % 4]; ap = (p0 + (p1 - p0) * cu, q0 + (q1 - q0) * cz, .27)
                        c = [(p0, q0, .05), (p1, q0, .05), (p1, q1, .05), (p0, q1, .05)]
                        for x in range(4): ms[k].poly([P(F, *c[x]), P(F, *c[(x + 1) % 4]), P(F, *ap)], [(0, 0), (1, 0), (.5, 1)])
        elif key == "clay":
            r = rows(11)
            for j, (a, b) in enumerate(zip(r, r[1:])):
                u = -.24 * (j % 2)
                while u < L: put(u, u + .48, a, b, .024, .06, jit=.012, T_=3); u += .48
        elif key == "slate":
            r = [PLINTH]
            while r[-1] < TOP - .5: r.append(r[-1] + rng.choice([.24, .34, .46]))
            r[-1] = TOP
            for a, b in zip(r, r[1:]):
                u = -rng.uniform(0, .6)
                while u < L: w = rng.uniform(.55, 1.35); put(u, u + w, a, b, .018, .08, jit=.028, T_=3); u += w
        elif key == "cem":
            for a, b in zip(ROWS, ROWS[1:]):
                for i in range(round(L / 1.6)):
                    put(i * 1.6, i * 1.6 + 1.6, a, b, .035, .06)
                    for x in (.12, .8, 1.48):
                        for z in (a + .13, b - .13):
                            for q in minus((i * 1.6 + x - .025, i * 1.6 + x + .025, z - .025, z + .025), ops, .1): box(extra, F, *q, .06, .075)
            ex = paint(flat("#77736b"), .4, .6)
        elif key == "wpc":
            n = round(L / .2)
            for a, b in zip([PLINTH] + [GF + i * FH for i in range(NF)] , [GF + i * FH for i in range(NF)] + [TOP]):
                for i in range(n): put(i * L / n, (i + 1) * L / n, a, b, .05, .1)
    tones = np.linspace(-.13, .13, K); S = lambda *a: noise(1024, 1024, *a)
    mk = lambda c, v, sp, **k: [paint(tex(c, v + t * sp), **k) for t in tones]
    if key == "acp-silver": bs = mk("#c3c9cd", S(3, 300) * .012, .22, rough=.32, metal=.55)
    if key == "acp-red": bs = mk("#b3200f", S(80, 80) * .01, .16, rough=.28, coat=.6)
    if key == "acp-white": bs = mk("#f1f2f1", S(80, 80) * .008, .1, rough=.35, coat=.3)
    if key == "hpl": bs = mk("#94613c", wood(), 1.25, rough=.5)
    if key == "zinc": bs = mk("#707b82", S(90, 60) * .06 + S(6, 6) * .03, .45, rough=.5, metal=.35)
    if key == "solid": bs = mk("#d3d8da", S(1, 200) * .03, .5, rough=.42, metal=.6)
    if key == "clay": bs = mk("#9c5a45", S(3, 14) * .16 + S(40, 40) * .08, 1.5, rough=.95, spec=.15)
    if key == "slate": bs = mk("#5f696d", S(5, 40) * .2 + S(60, 60) * .16 + S(2, 3) * .07, 1.9, rough=.7, spec=.3)
    if key == "cem": bs = mk("#bcb8ae", S(60, 60) * .06 + S(2, 2) * .045, .45, rough=.9, spec=.15)
    if key == "wpc": bs = mk("#8a5835", wood(), 1.3, rough=.7, spec=.25)
    out = [(m, b) for m, b in zip(ms, bs or []) if m.f]
    return out + ([(extra, ex)] if extra.f else [])
def surroundings():
    rng = np.random.default_rng(3); s = []
    wall, frame, glass, blind, trim = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
    for F, ops in ((FRONT, openings(0)), (SIDE, openings(1))):
        for a in minus((0, F["L"], 0, TOP), ops, 0): box(wall, F, *a, -.35, 0, T_=2.4)
        box(trim, F, -.12, F["L"] + .12, TOP, TOP + .16, -.4, .16)
        for a in minus((0, F["L"], 0, PLINTH), ops): box(trim, F, *a, 0, .05)
        for u0, u1, z0, z1, k in ops:
            w = .07
            for q in ((u0 - .05, u0 + w, z0 - .05, z1 + .05), (u1 - w, u1 + .05, z0 - .05, z1 + .05), (u0, u1, z1 - w, z1 + .05), (u0, u1, z0 - .05, z0 + w)): box(frame, F, *q, -.3, .13)
            cuts = np.linspace(u0, u1, 6)[1:-1] if k == "door" else [u0 + (u1 - u0) * .36]
            for c in cuts: box(frame, F, c - .035, c + .035, z0, z1, -.27, -.14)
            if k == "door": box(frame, F, u0, u1, 2.5, 2.57, -.27, -.14)
            zc = z1 - (z1 - z0) * (rng.choice([0, 0, 0, .3, .5]) if k == "w" else 0); q = lambda m, a, b: m.poly([P(F, u0, a, -.22), P(F, u1, a, -.22), P(F, u1, b, -.22), P(F, u0, b, -.22)], [(0, 0)] * 4)
            q(glass, z0, zc)
            if zc < z1: q(blind, zc, z1)   # a blind, part drawn, behind the glass
    roof = Mesh(); roof.poly([(0, 0, TOP - .4), (W, 0, TOP - .4), (W, D, TOP - .4), (0, D, TOP - .4)], [(0, 0)] * 4)
    canopy = Mesh(); box(canopy, FRONT, 4.6, 11.4, 3.42, 3.64, 0, 2.6)
    for u in (4.9, 11.1): box(canopy, FRONT, u - .06, u + .06, 0, 3.42, 2.3, 2.42)
    v = noise(512, 512, 40, 40) * .05 + noise(512, 512, 2, 2) * .03; b = np.zeros((512, 512))
    for r in range(8): b[r * 64:r * 64 + 3] = -.22; b[r * 64:(r + 1) * 64, ((r % 2) * 64 + np.arange(4)[:, None] * 128 + np.arange(3)).ravel() % 512] = -.22
    conc = paint(tex("#a8a59e", v + b), .95, spec=.1)
    s += [(wall, conc), (roof, paint(flat("#8a8d8d"))), (trim, paint(flat("#34393c"), .45)), (frame, paint(flat("#2b3033"), .35, .3)), (canopy, paint(flat("#2b3033"), .35, .3)),
          (blind, two(dict(type="plastic", diffuse_reflectance=flat("#8f979a"), int_ior=1.9))), (glass, two(dict(type="plastic", diffuse_reflectance=flat("#1d2b33"), int_ior=2.3)))]
    # ground: paving, a lawn strip and the road
    def quad(x0, x1, y0, y1, z, t): m = Mesh(); m.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(x0 / t, y0 / t), (x1 / t, y0 / t), (x1 / t, y1 / t), (x0 / t, y1 / t)]); return m
    g = np.zeros((1024, 1024)); g[::128] = g[1::128] = g[2::128] = -.16; g[:, ::128] = g[:, 1::128] = g[:, 2::128] = -.16
    g += np.kron(R.uniform(-.05, .05, (8, 8)), np.ones((128, 128))) + noise(1024, 1024, 2, 2) * .02
    s.append((quad(-60, 80, -9.5, 60, 0, 9.6), paint(tex("#8f8b84", g), .9, spec=.15)))
    s.append((quad(-60, 90, -60, -9.8, -.12, 8), paint(tex("#6b6d6e", noise(512, 512, 1, 1) * .07), .95, spec=.1)))
    k = Mesh(); box(k, FRONT, -60, 90, -.15, .04, 9.5, 9.8); s.append((k, paint(flat("#b5b2ab"), .9)))
    # planting
    leaf, leaf2, palm, trunk, pot = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
    def leaves(m, c, r, n, sz):
        d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = np.array(c) + d * np.array(r) * rng.uniform(.55, 1, (n, 1)) ** .5
        a = rng.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; q = np.cross(a, d + rng.normal(size=(n, 3)) * .6); q /= np.linalg.norm(q, axis=1)[:, None]
        for x, i, j in zip(p, a * sz, q * sz * .55): m.poly([x - i, x + j, x + i, x - j], [(0, 0)] * 4)
    def planter(x0, x1, y): box(pot, dict(O=(0, y, 0), U=(1, 0, 0), N=(0, -1, 0)), x0, x1, 0, .5, -.45, .45); [leaves(leaf if i % 2 else leaf2, (x, y, .8), (.5, .5, .5), 420, .13) for i, x in enumerate(np.arange(x0 + .3, x1, .5))]
    planter(.3, 3.1, -.95); planter(12.9, 15.7, -.95)
    F2 = dict(O=(W + 1.0, 0, 0), U=(0, 1, 0), N=(1, 0, 0)); box(pot, F2, .3, 9.3, 0, .5, -.45, .45)
    for i, y in enumerate(np.arange(.6, 9.2, .55)): leaves(leaf if i % 2 else leaf2, (W + 1.0, y, .8), (.5, .5, .55), 380, .13)
    def coco(x, y, h, lean, seed):
        r = np.random.default_rng(seed); pts = [np.array((x + lean * (t ** 2), y, h * t)) for t in np.linspace(0, 1, 15)]
        for i, (a, b_) in enumerate(zip(pts, pts[1:])):
            ra, rb = .2 - .008 * i + (.12 if i == 0 else 0), .185 - .008 * i; ang = np.linspace(0, 2 * np.pi, 9)
            for p, q in zip(ang, ang[1:]): trunk.poly([a + ra * np.array((np.cos(p), np.sin(p), 0)), a + ra * np.array((np.cos(q), np.sin(q), 0)), b_ + rb * np.array((np.cos(q), np.sin(q), 0)), b_ + rb * np.array((np.cos(p), np.sin(p), 0))], [(0, 0)] * 4)
        top = pts[-1]
        for i in range(20):
            az = i * 2.399 + r.uniform(-.15, .15); up = r.uniform(-.15, 1.15); ln = r.uniform(2.7, 3.4); dr = np.array((np.cos(az), np.sin(az), 0)); sd = np.array((-dr[1], dr[0], 0)); N_ = 26
            c = [top + dr * ln * t * np.cos(up * .7) + np.array((0, 0, ln * (np.sin(up) * t - 1.05 * t * t))) for t in np.linspace(0, 1, N_)]
            for j in range(1, N_ - 1):
                t = j / N_; l = .75 * np.sin(np.pi * min(1, t * .85 + .16)) ** .7; f = c[j + 1] - c[j]; f /= np.linalg.norm(f)
                for sg in (1, -1): e = sd * sg * l * .8 + f * l * .5 + np.array((0, 0, -l * r.uniform(.25, .55))); palm.poly([c[j] - f * .05, c[j] + f * .05, c[j] + e], [(0, 0)] * 3)
            for a, b_ in zip(c, c[1:]): palm.poly([a - sd * .03, a + sd * .03, b_ + sd * .02, b_ - sd * .02], [(0, 0)] * 4)
        for i in range(6): s.append(("sphere", tuple(top + np.array((np.cos(i) * .26, np.sin(i) * .26, -.28))), .16, paint(flat("#6f7a35"), .6)))
    coco(-2.2, 1.5, 10.6, .7, 1); coco(-4.6, 7, 13.5, -.9, 2); coco(19.5, 13, 12.5, .8, 4);
    for x, y in ((-9, 14), (-14, 18), (21, 24), (28, 22), (34, 30)): [leaves(leaf if i % 2 else leaf2, (x + rng.uniform(-2, 2), y, 2.6 + rng.uniform(0, 2.4)), (2.4, 2, 2), 1500, .3) for i in range(5)]
    for i in range(64):   # the tree line behind
        x = -75 + i * 3.1; [leaves(leaf if (i + j) % 3 else leaf2, (x + rng.uniform(-2, 2), 66 + rng.uniform(-5, 9), 2 + j * 2.1 + rng.uniform(-.6, .9)), (3.1, 2.4, 2.2), 420, .55) for j in range(int(rng.integers(2, 5)))]
    tr = lambda c: two(dict(type="diffuse", reflectance=flat(c)))
    s += [(leaf, tr("#5f8238")), (leaf2, tr("#48702f")), (palm, tr("#6b8b36")), (trunk, tr("#8d8071")), (pot, paint(flat("#d9d6cf"), .8))]
    # people, as plain scale figures
    def person(x, y, c, sc=1.):
        z = lambda v: v * sc; m = paint(flat(c), .8); L_ = lambda a, b, r: s.append(("cyl", a, b, r, m))
        s.append(("sphere", (x, y, z(1.6)), .115 * sc, paint(flat("#8a5f45"), .7))); s.append(("ell", (x, y, z(1.17)), (.165 * sc, .1 * sc, .36 * sc), m))
        for g_ in (-1, 1): L_((x + g_ * .16 * sc, y + g_ * .14, 0), (x + g_ * .07 * sc, y, z(.95)), .07 * sc); L_((x + g_ * .22 * sc, y - g_ * .1, z(.8)), (x + g_ * .18 * sc, y, z(1.38)), .045 * sc)
    person(8.6, -3.6, "#f2f0ea"); person(9.35, -3.9, "#a4271a", .94); person(13.6, -5.6, "#2f3a40"); person(1.6, -4.6, "#d9b24c", .97)
    return s
def sky():
    global R; R = np.random.default_rng(21); h, w = 1024, 2048; el = np.linspace(np.pi / 2, -np.pi / 2, h)[:, None]; t = np.clip(np.sin(el), 0, 1); hz, zn = np.array((.80, .89, .97)), np.array((.15, .40, .82))
    a = hz + (zn - hz) * (t[..., None] ** .55); a = np.repeat(a, w, 1); n = noise(h, w, 60, 200) * .6 + noise(h, w, 20, 70) * .35 + noise(h, w, 7, 20) * .12
    c = np.clip((n - .2) * 1.5, 0, 1) * np.clip(t * 5, 0, 1) * np.clip(1.3 - t, 0, 1); a = a * (1 - c[..., None] * .8) + c[..., None] * .8 * np.array((1, 1, 1))
    sil = .02 + .012 * noise(1, w, 1, 5)[0] + .016 * noise(1, w, 1, 16)[0] + .02 * noise(1, w, 1, 90)[0]; a = np.where((np.sin(el) < sil[None])[..., None], np.array((.24, .33, .26)), a)
    return mi.Bitmap((a * 1.0).astype("f4"))
# ---- camera: level, so upright lines stay upright; the picture is a crop of a taller film
CAM = np.array((25.5, -29.0, 3.3)); AIM = np.array((8.6, 0.0, 3.3)); FOV = 39.; ASP = .86; HZ = .735   # HZ: where the horizon sits, from the top
def basis(): f = AIM - CAM; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); return f, r, np.cross(r, f)
def proj(p):
    f, r, u = basis(); v = np.array(p) - CAM; k = 1 / (2 * np.tan(np.radians(FOV / 2))); return (.5 + v @ r / (v @ f) * k, (HZ * ASP - v @ u / (v @ f) * k) / ASP)
def scene(key, w, spp, close=False):
    d = tempfile.mkdtemp(); sc = dict(type="scene", integrator=dict(type="path", max_depth=6))
    items = surroundings() + (build(key) if key != "bare" else [])
    for i, it in enumerate(items):
        if isinstance(it[0], Mesh):
            if not it[0].f: continue
            p = f"{d}/{i}.ply"; it[0].ply(p); sc[f"m{i}"] = dict(type="ply", filename=p, face_normals=True, bsdf=it[1])
        elif it[0] == "sphere": sc[f"m{i}"] = dict(type="sphere", center=list(map(float, it[1])), radius=it[2], bsdf=it[3])
        elif it[0] == "ell": sc[f"m{i}"] = dict(type="sphere", to_world=T().translate(list(it[1])).scale(list(it[2])), bsdf=it[3])
        else: sc[f"m{i}"] = dict(type="cylinder", p0=list(map(float, it[1])), p1=list(map(float, it[2])), radius=it[3], bsdf=it[4])
    sc["env"] = dict(type="envmap", bitmap=sky(), scale=.85, to_world=T().rotate([0, 0, 1], 200).rotate([1, 0, 0], 90))
    sc["sun"] = dict(type="directional", direction=[.58, .62, -.66], irradiance=dict(type="rgb", value=[3.5, 3.0, 2.4]))
    h = round(w * ASP)
    if close:
        film = dict(type="hdrfilm", width=w, height=round(w * .75), rfilter=dict(type="gaussian"))
        sc["cam"] = dict(type="perspective", fov=22, to_world=T().look_at(origin=[2.9, -6.4, 7.4], target=[1.62, 0, 7.4], up=[0, 0, 1]), film=film, sampler=dict(type="independent", sample_count=spp))
    else:
        H = round(h * max(HZ, 1 - HZ) * 2); off = 0 if HZ >= .5 else H - h
        film = dict(type="hdrfilm", width=w, height=H, crop_offset_x=0, crop_offset_y=off, crop_width=w, crop_height=h, rfilter=dict(type="gaussian"))
        sc["cam"] = dict(type="perspective", fov=FOV, fov_axis="x", to_world=T().look_at(origin=list(map(float, CAM)), target=list(map(float, AIM)), up=[0, 0, 1]), film=film, sampler=dict(type="independent", sample_count=spp))
    return mi.load_dict(sc)
def develop(img):
    from PIL import Image
    a = np.array(img)[..., :3]; a = np.minimum(a, 6) * .78; a = a * (2.51 * a + .03) / (a * (2.43 * a + .59) + .14)
    a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055); g = a.mean(-1, keepdims=True); a = g + (a - g) * .93
    return Image.fromarray((a.clip(0, 1) * 255 + .5).astype("u1"))
KEYS = "bare acp-silver acp-red acp-white hpl zinc solid clay slate cem wpc".split()
if __name__ == "__main__":
    out = sys.argv[1]; keys = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "all" else KEYS; w = int(sys.argv[3]) if len(sys.argv) > 3 else 960; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 144; close = len(sys.argv) > 5
    os.makedirs(out, exist_ok=True)
    for k in keys:
        sc = scene(k, w, spp, close); n = max(1, spp // 32); im = sum(np.array(mi.render(sc, spp=32, seed=i))[..., :3] for i in range(n)) / n
        develop(im).save(f"{out}/{'sw-' if close else ''}{k}.png"); print(k, flush=True)
