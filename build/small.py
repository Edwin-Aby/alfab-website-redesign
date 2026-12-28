"""Makes the lighter phone copies of the photos (assets/*/s/) and the building pictures.  Run after adding photos:  python3 build/small.py
Building pictures: python3 build/small.py FOLDER_WITH_RENDERS"""
import sys, os
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from products import BRANDS, EXTRAS
def cut(src, dst, aspect, size, at=.5):
    "Centre-crop to the shape the phone layout shows, then shrink. Never enlarges."
    i = Image.open(f"{ROOT}/{src}.webp").convert("RGB"); w, h = i.size
    if aspect: nw, nh = min(w, round(h * aspect)), min(h, round(w / aspect)); x = round((w - nw) * at); i = i.crop((x, (h - nh) // 2, x + nw, (h - nh) // 2 + nh))
    if i.width > size: i = i.resize((size, round(i.height * size / i.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(f"{ROOT}/{dst}"), exist_ok=True); i.save(f"{ROOT}/{dst}.webp", "WEBP", quality=78, method=6); return i.width * i.height * 4, w * h * 4
if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "tower":   # the Creations tower: one shared crop, AVIF for newer phones and WebP for the rest
        K = "frame steel done night".split(); I = [Image.open(f"{sys.argv[2]}/{k}.png") for k in K]; W, H = I[0].size; b = [i.getchannel("A").point(lambda v: 255 * (v > 6)).getbbox() for i in I]
        b = (min(x[0] for x in b) - 2, min(x[1] for x in b) - 2, max(x[2] for x in b) + 2, min(H, max(x[3] for x in b) + 2)); os.makedirs(f"{ROOT}/tower/s", exist_ok=True)
        for k, i in zip(K, I):
            i = i.crop(b)
            for w, d, q in ((i.width, "", 52), (520, "s/", 41)):
                j = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); j.save(f"{ROOT}/tower/{d}{k}.avif", quality=q, speed=2); j.save(f"{ROOT}/tower/{d}{k}.webp", quality=q + 20, method=6, alpha_quality=70)
        print("place at  left %.3f%%  top %.3f%%  width %.3f%%  height %.3f%%" % (b[0] / W * 100, b[1] / H * 100, (b[2] - b[0]) / W * 100, (b[3] - b[1]) / H * 100))
    elif len(sys.argv) > 1:
        K = "acp-silver acp-red acp-white hpl zinc solid clay slate cem wpc".split(); d = sys.argv[1]; os.makedirs(f"{ROOT}/facade/s", exist_ok=True)
        for k in ["bare"] + K:
            i = Image.open(f"{d}/{k}.png").convert("RGB"); i.paste(i.crop((906, 320, 936, 380)), (930, 320)); i.save(f"{ROOT}/facade/{k}.webp", "WEBP", quality=76, method=6); i.resize((720, round(720 * i.height / i.width)), Image.LANCZOS).save(f"{ROOT}/facade/s/{k}.webp", "WEBP", quality=74, method=6)
        s = Image.new("RGB", (1920, 144))
        for n, k in enumerate(K): s.paste(Image.open(f"{d}/sw-{k}.png").convert("RGB").crop((60, 0, 240, 135)).resize((192, 144), Image.LANCZOS), (n * 192, 0))
        s.save(f"{ROOT}/facade/swatches.webp", "WEBP", quality=80, method=6)
    else:
        from build import SHOTS
        t = [cut(f"products/{b[0]}-1", f"products/s/{b[0]}-1", 1, 370) for b in BRANDS + EXTRAS]
        t += [cut("products/acp-1", "products/s/acp-w", 16 / 9.4, 760), cut("products/acp-3", "products/s/acp-3", None, 460), cut("products/acp-2", "products/s/acp-2", None, 340), cut("products/welcare-1", "products/s/welcare-w", 4 / 3, 760)]
        t += [cut(f"products/page-{n}", f"products/s/page-{n}", None, 350) for n in (1, 2, 3, 4)] + [cut(f"photos/archive-{n}", f"photos/s/archive-{n}", None, 2268) for n in (1, 2)]
        t += [cut("photos/dusk", "photos/s/dusk-hero", .62, 800, .73)]
        i = Image.open(f"{ROOT}/photos/office.webp"); os.makedirs(f"{ROOT}/photos/s", exist_ok=True); i.resize((720, round(720 * i.height / i.width)), Image.LANCZOS).save(f"{ROOT}/photos/s/office.webp", "WEBP", quality=80, method=6)
        t += [cut(f"photos/{x[0]}", f"photos/s/{x[0]}", None if x[4] > x[3] else 1.75, 1000 if x[4] <= x[3] else 560) for x in SHOTS]
        print("decoded size of these photos: %.1f MB on phones, was %.1f MB" % (sum(a for a, _ in t) / 1048576, sum(b for _, b in t) / 1048576))
