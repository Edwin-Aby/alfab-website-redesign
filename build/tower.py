"""Renders the building that goes up on the Creations page: frame, steel, done (day), night.  Same needs as facade3d.py
Run:  python3 build/tower.py OUTDIR [frame,steel,done,night] [width] [samples]     then:  python3 build/small.py tower OUTDIR"""
import sys, os, json, tempfile
import numpy as np
from facade3d import mi, dr, T, Mesh, P, box, minus, noise, tex, wood, two, paint, flat, hx, sky, R
W, D, B, FH, N, T0 = 16., 9.6, 3.2, 3.2, 10, 1.0      # five bays by three, ten floors, standing on a low plinth
FR = dict(O=(0, 0, 0), U=(1, 0, 0), N=(0, -1, 0), L=W); SI = dict(O=(W, 0, 0), U=(0, 1, 0), N=(1, 0, 0), L=D)
TOP = T0 + N * FH; Z = lambda f: T0 + f * FH
CAM = np.array((47., -72., 7.)); AIM = np.array((6.4, 0., 7.)); FOV = 31.6; ASP = 340 / 320; HZ = .815
def proj(p):
    f = AIM - CAM; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); v = np.array(p, float) - CAM; k = 1 / (2 * np.tan(np.radians(FOV / 2)))
    return ((.5 + v @ r / (v @ f) * k) * 320, (HZ * ASP - v[2] / (v @ f) * k) * 320)
def balcony(side, b, f): return f > 0 and ((side == 0 and b in (1, 3)) or (side == 1 and b == 1))
def frame():
    c, core = Mesh(), Mesh(); F0 = dict(O=(0, 0, 0), U=(1, 0, 0), N=(0, -1, 0))
    for f in range(N + 1):
        z = Z(f); box(c, F0, -.12, W + .12, z - .34, z, -D - .12, .12, T_=5, uv=(f * 1.7, f))
    for i in range(6):
        for j in range(4):
            x, y = min(max(i * B, .24), W - .24), min(max(j * B, .24), D - .24)
            box(c, F0, x - .24, x + .24, T0, TOP, -y - .24, -y + .24, T_=5)
    box(core, F0, 6.2, 9.8, T0, TOP + 2.3, -7.2, -3.4, T_=5)
    v = noise(512, 512, 30, 30) * .07 + noise(512, 512, 2, 2) * .03
    return [(c, paint(tex("#b3b1ab", v), .92, spec=.12)), (core, paint(tex("#a19f99", v), .95, spec=.1))]
def beam(m, a, b, r):
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    q = [[e + (u * i + w * j) * r for i, j in c] for e in (a, b)]
    for i in range(4): j = (i + 1) % 4; m.poly([q[0][i], q[0][j], q[1][j], q[1][i]], [(0, 0)] * 4)
    m.poly(q[0], [(0, 0)] * 4); m.poly(q[1], [(0, 0)] * 4)
def steel(done):
    s, g, gl = Mesh(), Mesh(), Mesh()
    for F, side in ((FR, 0), (SI, 1)):
        n = round(F["L"] / B)
        for b in range(n):
            u = b * B
            for f in range(N):
                z = Z(f)
                if balcony(side, b, f):
                    d = 1.25
                    box(s, F, u + .12, u + B - .12, z - .3, z - .06, 0, d)                       # balcony tray
                    for q in ((u + .12, u + B - .12, z + 1.0, z + 1.1, d - .09, d), (u + .12, u + .2, z + 1.0, z + 1.1, 0, d), (u + B - .2, u + B - .12, z + 1.0, z + 1.1, 0, d)): box(s, F, *q)
                    for x in np.linspace(u + .16, u + B - .16, 5 if done else 9): box(s, F, x - .035, x + .035, z - .1, z + 1.05, d - .08, d - .01)
                    if done:
                        gl.poly([P(F, u + .16, z - .02, d - .04), P(F, u + B - .16, z - .02, d - .04), P(F, u + B - .16, z + 1, d - .04), P(F, u + .16, z + 1, d - .04)], [(0, 0)] * 4)
                elif not done:
                    for x in (u + .8, u + 1.6, u + 2.4): box(g, F, x - .05, x + .05, z, z + FH - .34, -.02, .1)   # sub-frame for the cladding
                    box(g, F, u + .2, u + B - .2, z + 1.0, z + 1.1, -.02, .1)
        if not done:
            for b in ([0, n - 1] if side == 0 else [0, 2]):
                for f in range(0, N, 2):
                    a, c = (b * B + .2, Z(f)), ((b + 1) * B - .2, Z(f + 2) - .3)
                    beam(s, P(F, *a, .2), P(F, *c, .2), .11); beam(s, P(F, c[0], a[1], .2), P(F, a[0], c[1], .2), .11)
    # roof frame and entrance canopy
    y0, y1 = -.9, D + .9; h = lambda x: TOP + 2.2 + (x + 1) * .085
    for y in (y0 + 1, D / 2, y1 - 1):
        beam(s, (-1.3, y, h(-1.3)), (W + 1.3, y, h(W + 1.3)), .15)
        xs = [.4, 4.2, 8., 11.8, 15.6]
        for i, x in enumerate(xs): beam(s, (x, y, TOP), (x, y, h(x)), .11)
        for a, b in zip(xs, xs[1:]): beam(s, (a, y, TOP), ((a + b) / 2, y, h((a + b) / 2)), .08); beam(s, ((a + b) / 2, y, h((a + b) / 2)), (b, y, TOP), .08)
    for x in np.linspace(-1.2, W + 1.2, 9): beam(s, (x, y0, h(x) + .2), (x, y1, h(x) + .2), .08)
    if done: s.poly([(-1.4, y0, h(-1.4) + .34), (W + 1.4, y0, h(W + 1.4) + .34), (W + 1.4, y1, h(W + 1.4) + .34), (-1.4, y1, h(-1.4) + .34)], [(0, 0)] * 4)
    box(s, FR, 5.6, 10.4, T0 + 2.75, T0 + 3.0, 0, 3.4)
    for x in (5.8, 10.2): box(s, FR, x - .09, x + .09, .5, T0 + 2.75, 3.1, 3.28)
    return [(s, paint(flat("#9c4419"), .42, .1)), (g, paint(flat("#c3c8ca"), .35, .7))] + ([(gl, two(dict(type="principled", base_color=flat("#9fb6bd"), roughness=.15, specular=.8)))] if done else [])
def room(seed, kind):
    "A lit room seen through the window: back wall, curtains, a lamp, furniture"
    r = np.random.default_rng(seed); h, w = 96, 128; y, x = np.mgrid[0:h, 0:w] / np.array((h, w))[:, None, None]
    warm = np.array(((1., .47, .14), (1., .55, .20), (1., .42, .11), (.96, .62, .30))[kind % 4]); lx, ly = r.uniform(.25, .75), r.uniform(.18, .4)
    l = .42 + .95 * np.exp(-(((x - lx) * 1.4) ** 2 + (y - ly) ** 2) / .05) + .16 * (y < .1); a = l[..., None] * warm
    a[(y > .86)] *= .5; fx = r.uniform(.12, .5); a[(y > .66) & (x > fx) & (x < fx + .38)] = np.array((.20, .09, .05)) * 1.2     # floor, sofa
    px = r.uniform(.55, .8); a[(y > .3) & (y < .52) & (x > px) & (x < px + .14)] *= .45                                         # picture
    cw = r.uniform(.1, .26); cur = (x < cw) | (x > 1 - cw * r.uniform(.3, 1)); a[cur] = a[cur] * (.62 + .22 * np.sin(x[cur] * 150))[..., None]
    return a
def skin(night):
    rng = np.random.default_rng(8); K = 4; ms = [Mesh() for _ in range(K)]; white, trim, sof = Mesh(), Mesh(), Mesh(); dark, blind = Mesh(), Mesh(); lit = [Mesh() for _ in range(12)]
    tone = lambda side, b, f: int((b * 7 + (f // 2) * 5 + side * 3 + (f % 3 == 0)) % K)
    for F, side in ((FR, 0), (SI, 1)):
        for b in range(round(F["L"] / B)):
            u = b * B
            for f in range(N):
                z = Z(f); z1 = z + FH; bal = balcony(side, b, f); centre = side == 0 and b == 2; door = side == 0 and f == 0 and b in (2,); shop = f == 0
                o = (u + .3, u + B - .3, z + .06, z + 2.75, 0) if bal or door or shop else (u + .62, u + B - .62, z + .85, z + 2.6, 0)
                back = -.55 if bal else -.18; m = white if centre else ms[tone(side, b, f)]
                for r in minus((u, u + B, z - .34 if f else z, z1 - .34 if f < N - 1 else z1), [o], 0):
                    c0, c1 = r[0], r[1]
                    for p, q in ((c0, (c0 + c1) / 2), ((c0 + c1) / 2, c1)) if c1 - c0 > 2 else ((c0, c1),): box(m, F, p + .015, q - .015, r[2] + .015, r[3] - .015, 0, .2, uv=tuple(rng.uniform(0, 5, 2)), T_=4)
                w = .08
                for q in ((o[0] - .04, o[0] + w, o[2], o[3]), (o[1] - w, o[1] + .04, o[2], o[3]), (o[0], o[1], o[3] - w, o[3] + .04), (o[0], o[1], o[2] - .04, o[2] + w)): box(trim, F, *q, back - .05, .25)
                for x in ([.34, .67] if bal or shop else [.5]): x = o[0] + (o[1] - o[0]) * x; box(trim, F, x - .035, x + .035, o[2], o[3], back - .03, back + .06)
                k = int(rng.integers(0, 10)); on = night and (k < 7 or shop); d = back
                quad = lambda m, a, c: m.poly([P(F, o[0], a, d), P(F, o[1], a, d), P(F, o[1], c, d), P(F, o[0], c, d)], [(0, 0), (1, 0), (1, 1), (0, 1)])
                cut = o[3] - (o[3] - o[2]) * (.4 if k in (2, 5) and not shop else 0)
                quad(lit[int(rng.integers(12))] if on else dark, o[2], cut)
                if cut < o[3]: quad(blind, cut, o[3])
    v = noise(512, 512, 50, 50) * .02; out = [(m, paint(tex(c, v), .38, coat=.25)) for m, c in zip(ms, ("#a5481a", "#bb6331", "#8a3b14", "#ae5122"))]
    gl = two(dict(type="plastic", diffuse_reflectance=flat("#24343c"), int_ior=2.2)); out += [(white, paint(tex("#ece7e1", v), .4, coat=.2)), (trim, paint(flat("#2f2a28"), .4, .3)), (dark, gl), (blind, two(dict(type="diffuse", reflectance=flat("#b9b2a6"))))]
    for i, m in enumerate(lit):
        if m.f: out.append((m, two(dict(type="diffuse", reflectance=flat("#000000"))), dict(type="area", radiance=dict(type="bitmap", bitmap=mi.Bitmap((room(i, i) * .95).astype("f4")), raw=True))))
    return out
def ground(stage, night):
    s = []; F0 = dict(O=(0, 0, 0), U=(1, 0, 0), N=(0, -1, 0)); base, pl = Mesh(), Mesh(); g = np.zeros((512, 512)); g[::64] = g[1::64] = -.15; g[:, ::64] = g[:, 1::64] = -.15; g += noise(512, 512, 3, 3) * .03
    box(base, F0, -7.5, 21, -.6, 0, -11, 7.5, T_=9.6); s.append((base, paint(tex("#a39c92", g if stage > 1 else noise(512, 512, 12, 12) * .09), .92, spec=.12)))
    box(pl, F0, -.5, W + .5, 0, T0 - .34, -D - .5, .5, T_=5); [box(pl, F0, 5.8 - i * .1, 10.2 + i * .1, 0, T0 - .2 * i, 0, .8 + i * .4, T_=5) for i in range(5)]; s.append((pl, paint(tex("#8f8a82", noise(512, 512, 10, 10) * .05), .9)))
    rng = np.random.default_rng(3); leaf, leaf2, palm, trunk, pot = (Mesh() for _ in range(5))
    def leaves(m, c, r, n, sz):
        d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = np.array(c) + d * np.array(r) * rng.uniform(.55, 1, (n, 1)) ** .5
        a = rng.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; q = np.cross(a, d + rng.normal(size=(n, 3)) * .6); q /= np.linalg.norm(q, axis=1)[:, None]
        for x, i, j in zip(p, a * sz, q * sz * .55): m.poly([x - i, x + j, x + i, x - j], [(0, 0)] * 4)
    def coco(x, y, h, lean, seed):
        r = np.random.default_rng(seed); pts = [np.array((x + lean * t * t, y, h * t)) for t in np.linspace(0, 1, 15)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])): beam(trunk, a, b, .19 - .006 * i)
        for i in range(20):
            az = i * 2.399 + r.uniform(-.15, .15); up = r.uniform(-.15, 1.15); ln = r.uniform(2.9, 3.6); q = np.array((np.cos(az), np.sin(az), 0)); sd = np.array((-q[1], q[0], 0)); n = 22
            c = [pts[-1] + q * ln * t * np.cos(up * .7) + np.array((0, 0, ln * (np.sin(up) * t - 1.05 * t * t))) for t in np.linspace(0, 1, n)]
            for j in range(1, n - 1):
                l = .8 * np.sin(np.pi * min(1, j / n * .85 + .16)) ** .7; f = c[j + 1] - c[j]; f /= np.linalg.norm(f)
                for sg in (1, -1): palm.poly([c[j] - f * .08, c[j] + f * .08, c[j] + sd * sg * l * .8 + f * l * .5 + np.array((0, 0, -l * r.uniform(.25, .55)))], [(0, 0)] * 3)
    if stage > 1:
        coco(-3.6, -3, 8.6, .5, 1); coco(-5.2, 4, 10.6, -.6, 2); coco(19.8, 2.5, 9.4, .5, 4)
        for x0, x1 in ((.2, 4.6), (11.4, 15.8)):
            box(pot, F0, x0, x1, 0, .55, 1.2, 2.2); [leaves(leaf if i % 2 else leaf2, (x, -1.7, 1.), (.55, .55, .6), 260, .17) for i, x in enumerate(np.arange(x0 + .4, x1, .55))]
        for i, y in enumerate(np.arange(.6, 9.2, .7)): leaves(leaf if i % 2 else leaf2, (W + 1.8, y, .7), (.6, .55, .7), 260, .17)
        tr = lambda c: two(dict(type="diffuse", reflectance=flat(c))); s += [(leaf, tr("#5f8238")), (leaf2, tr("#48702f")), (palm, tr("#6b8b36")), (trunk, tr("#8d8071")), (pot, paint(flat("#d9d6cf"), .8))]
    def person(x, y, c, vest=None):
        m = paint(flat(c), .8); s.append(("sphere", (x, y, 1.78), .17, paint(flat(vest or "#7a523b"), .6))); s.append(("ell", (x, y, 1.2), (.24, .17, .46), m))
        for q in (-1, 1): s.append(("cyl", (x + q * .13, y + q * .12, 0), (x + q * .08, y, 1.), .1, paint(flat("#38424a"), .8)))
    if stage > 1: person(3., -5.4, "#f2f0ea"); person(3.9, -5.6, "#a4271a"); person(13.6, -5.8, "#d9b24c")
    else:
        person(-2.4, -5., "#e08a1c", "#f2c230"); person(12.8, -5.6, "#e08a1c", "#f4f4f0"); pile, bars = Mesh(), Mesh()     # the crew, blocks and rebar
        for i in range(3): box(pile, F0, -5.8, -3.6, i * .42, i * .42 + .38, 3.4, 4.8)
        for i in range(9): beam(bars, (14.6 + i * .16, -4.4 + i * .1, .12), (20. + i * .16, -2.4 + i * .1, .12), .06)
        s += [(pile, paint(flat("#a9a6a0"), .9)), (bars, paint(flat("#7f4a2c"), .6, .4))]
    if night: s += [("lamp", (x, -3.4, T0 + 2.2), .16) for x in (6.6, 8., 9.4)] + [("lamp", (x, -4.8, .5), .12) for x in (-1, 2.4, 13.4, 17.4)]
    return s
def scene(key, w, spp, hide=True):
    stage = dict(frame=0, steel=1, done=2, night=3)[key]; night = stage == 3; d = tempfile.mkdtemp(); sc = dict(type="scene", integrator=dict(type="path", max_depth=6, hide_emitters=hide))
    it = frame() + ground(stage, night) + (steel(stage > 1) if stage else []) + (skin(night) if stage > 1 else [])
    for i, x in enumerate(it):
        k = f"m{i}"
        if isinstance(x[0], Mesh):
            if not x[0].f: continue
            x[0].ply(f"{d}/{i}.ply"); sc[k] = dict(type="ply", filename=f"{d}/{i}.ply", face_normals=True, bsdf=x[1])
            if len(x) > 2: sc[k]["em"] = x[2]
        elif x[0] == "sphere": sc[k] = dict(type="sphere", center=list(map(float, x[1])), radius=x[2], bsdf=x[3])
        elif x[0] == "lamp": sc[k] = dict(type="point", position=list(map(float, x[1])), intensity=dict(type="rgb", value=[c * x[2] * 26 for c in (1., .62, .3)]))
        elif x[0] == "ell": sc[k] = dict(type="sphere", to_world=T().translate(list(x[1])).scale(list(x[2])), bsdf=x[3])
        else: sc[k] = dict(type="cylinder", p0=list(map(float, x[1])), p1=list(map(float, x[2])), radius=x[3], bsdf=x[4])
    if night:
        el = np.linspace(np.pi / 2, -np.pi / 2, 256)[:, None, None]; t = np.clip(np.sin(el), 0, 1) ** .5; a = np.array((.75, .40, .30)) * (1 - t) + np.array((.16, .20, .42)) * t; sc["env"] = dict(type="envmap", bitmap=mi.Bitmap(np.repeat(a, 512, 1).astype("f4")), scale=.8, to_world=T().rotate([1, 0, 0], 90))
    else:
        sc["env"] = dict(type="envmap", bitmap=sky(), scale=.85, to_world=T().rotate([0, 0, 1], 200).rotate([1, 0, 0], 90)); sc["sun"] = dict(type="directional", direction=[.58, .62, -.66], irradiance=dict(type="rgb", value=[3.5, 3.0, 2.4]))
    h = round(w * ASP); H = round(h * HZ * 2)
    sc["cam"] = dict(type="perspective", fov=FOV, fov_axis="x", to_world=T().look_at(origin=list(CAM), target=list(AIM), up=[0, 0, 1]), sampler=dict(type="independent", sample_count=spp),
        film=dict(type="hdrfilm", width=w, height=H, crop_offset_x=0, crop_offset_y=0, crop_width=w, crop_height=h, pixel_format="rgba", rfilter=dict(type="gaussian")))
    return mi.load_dict(sc)
def develop(a):
    from PIL import Image
    al = a[..., 3:].clip(0, 1); a = a[..., :3] / np.maximum(al, .02); a = np.minimum(a, 6) * .78; a = a * (2.51 * a + .03) / (a * (2.43 * a + .59) + .14)
    a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055); g = a.mean(-1, keepdims=True); a = (g + (a - g) * .95) * (al > .02)
    return Image.fromarray((np.concatenate((a, al), -1).clip(0, 1) * 255 + .5).astype("u1"), "RGBA")
def lines():
    "Where things sit in the picture (320 x 340 units): the top edge of each floor, and the crane, drawn through the same camera"
    lv = [[proj(p) for p in ((-.12, -.12, z), (W + .12, -.12, z), (W + .12, D + .12, z))] for z in [Z(f) for f in range(N + 1)] + [TOP + 4.6]]
    X, Y, w, J, E = -5., 4.6, .95, 43., 22.5; pt = lambda *p: "%.1f %.1f" % proj(p); L = lambda *ps: "M" + "L".join(pt(*q) for q in ps); near, far, zig, jib = "", "", "", ""
    c = [(X - w, Y - w), (X + w, Y - w), (X + w, Y + w), (X - w, Y + w)]
    near = L((*c[0], 0), (*c[0], J)) + L((*c[1], 0), (*c[1], J)) + L((*c[2], 0), (*c[2], J)); far = L((*c[3], 0), (*c[3], J)); zs = np.linspace(0, J, 21)
    zig = L(*[(*c[i % 2], z) for i, z in enumerate(zs)]); far += L(*[(*c[1 + i % 2], z) for i, z in enumerate(zs)])
    xs = np.linspace(X + w, E, 15); jib = L((X - 9, Y - w, J), (E, Y - w, J)) + L((X, Y, J + 2.1), (E - 1, Y, J + 1.5)); far += L((X - 9, Y + w, J), (E, Y + w, J))
    zig += "M" + "L".join(pt(x, Y - w if i % 2 == 0 else Y, J if i % 2 == 0 else J + 2.1 - .6 * (x - X) / (E - X)) for i, x in enumerate(xs))
    tie = L((X, Y, J), (X, Y, J + 6)) + L((X, Y, J + 6), (E - 8, Y, J + 1.7)) + L((X, Y, J + 6), (X - 8, Y, J))
    q = lambda x0, x1, z0, z1, y: L((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)) + "Z"
    return dict(floors=[[[round(float(v), 1) for v in q_] for q_ in l] for l in lv], far=far, near=near + jib, zig=zig, tie=tie, weight=q(X - 8.8, X - 6, J - 2.2, J + .3, Y - w), cab=q(X + w, X + w + 1.9, J - 2.3, J - .2, Y - w), rail=[[round(float(v), 1) for v in proj((x, Y - w, J))] for x in (X + 5, 20.)], m=round(float(proj((8, Y, J))[0] - proj((7, Y, J))[0]), 2))
if __name__ == "__main__":
    out = sys.argv[1]; keys = sys.argv[2].split(",") if len(sys.argv) > 2 else ["frame", "steel", "done", "night"]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 1100; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 128; os.makedirs(out, exist_ok=True)
    json.dump(lines(), open(f"{out}/lines.json", "w"))
    for k in keys:
        sc = scene("done" if k == "night" else k, w, spp); n = max(1, spp // 32); a = sum(np.array(mi.render(sc, spp=32, seed=i)) for i in range(n)) / n
        if k == "night":   # lit windows only show with emitters visible, which also shows the sky: colours from this pass, outline from the day building
            sc = scene(k, w, spp, False); al = a[..., 3:].clip(0, 1); a = np.concatenate((sum(np.array(mi.render(sc, spp=32, seed=i)) for i in range(n))[..., :3] / n, al), -1)
            sky_ = np.stack([np.mean(row[m[:, 0] < .01, :3], 0) for row, m in zip(a, al)]); a[..., :3] = np.maximum(a[..., :3] - (1 - al) * sky_[:, None], 0)   # take the sky back out of the soft edges
        develop(a).save(f"{out}/{k}.png"); print(k, flush=True)
