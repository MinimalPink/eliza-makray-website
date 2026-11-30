"""1200x630 share images for the Obras pages: plain crops of her own images, no text."""
import pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
def crop(src, w=1200, h=630, focus=(.5, .4)):
    im = Image.open(ROOT / src).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - w) * focus[0]); y = round((im.height - h) * focus[1])
    return im.crop((x, y, x + w, y + h))
out = ROOT / 'assets/social'
crop('assets/obras/obra-02.webp', focus=(.5, .3)).save(out / 'og-obras-tintas-naturais.jpg', quality=84, optimize=True, progressive=True)
crop('assets/fotografias/foto-01.webp', focus=(.5, .45)).save(out / 'og-obras-fotografias.jpg', quality=84, optimize=True, progressive=True)
crop('assets/audiovisual/r/raven-poster.webp', focus=(.5, .5)).save(out / 'og-obras-audiovisual.jpg', quality=84, optimize=True, progressive=True)
tri = Image.new('RGB', (1200, 630), (20, 18, 15))
for i, (src, f) in enumerate([('assets/obras/obra-02.webp', (.5, .3)), ('assets/fotografias/foto-01.webp', (.5, .45)), ('assets/audiovisual/r/raven-poster.webp', (.62, .5))]):
    tri.paste(crop(src, 396, 630, f), (i * 402, 0))
tri.save(out / 'og-obras.jpg', quality=84, optimize=True, progressive=True)
print('ok')
