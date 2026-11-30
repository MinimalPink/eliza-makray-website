"""Responsive AVIF + WebP sizes for the Obras galleries (from the existing full-size WebP).
Output: assets/<folder>/r/<name>-<width>.(avif|webp). Never upscales. Skips files that exist."""
import json, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
WIDTHS = [600, 1000, 1600]
def sizes_for(w): return [x for x in WIDTHS if x < w] + [w] if w <= WIDTHS[-1] else WIDTHS
def variants(rel):
    src = ROOT / rel
    with Image.open(src) as im:
        W, H = im.size
        out = []
        for w in sizes_for(W):
            h = round(H * w / W)
            base = src.parent / 'r' / f'{src.stem}-{w}'
            base.parent.mkdir(exist_ok=True)
            img = None
            for ext, kw in (('avif', dict(quality=52, speed=6)), ('webp', dict(quality=80, method=6))):
                p = base.with_suffix('.' + ext)
                if not p.exists():
                    img = img or im.convert('RGB').resize((w, h), Image.LANCZOS)
                    img.save(p, **kw)
            out.append(w)
        return W, H, out
if __name__ == '__main__':
    d = json.loads((ROOT / 'scripts' / 'obras-content.json').read_text())
    paths = [w['full'] for s in d['tintas']['series'] for w in s['works']] + [w['full'] for w in d['tintas']['expo']['images']]
    paths += [p['full'] for g in d['fotografias']['groups'] for p in g['photos']]
    manifest = {}
    for p in paths:
        manifest[p] = variants(p)
    (ROOT / 'scripts' / 'obras-images.json').write_text(json.dumps(manifest, indent=0))
    print(len(manifest), 'images')
