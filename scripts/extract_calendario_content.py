"""One-time extraction of the existing calendario.html copy into scripts/calendario-content.json
(verbatim; the original page is in git history). Facts from her two videos are added by hand, with their source."""
import re, json, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'calendario.html').read_text()
U = lambda s: s.strip()
def grab(p): return U(re.search(p, src, re.S).group(1))
steps = re.findall(r'<span class="mtp-index mono">(\d+)</span>\s*<h3>(.*?)</h3>\s*<p[^>]*>(.*?)</p>', src, re.S)
imgs = re.findall(r'<div class="mtp-media"><img src="([^"]+)" width="(\d+)" height="(\d+)"[^>]*alt="([^"]*)"', src)
art = re.search(r'aria-labelledby="artist-heading".*?<span class="label eyebrow">(.*?)</span>\s*<h2[^>]*>(.*?)</h2>\s*<p[^>]*>(.*?)</p>\s*<p[^>]*>(.*?)</p>', src, re.S).groups()
out = {
  'h1_html': grab(r'<h1[^>]*>(.*?)</h1>'),
  'lede': grab(r'<div class="product-hero-copy">.*?<p class="lede"[^>]*>(.*?)</p>'),
  'meta_description_old': grab(r'<meta name="description" content="([^"]*)"'),
  'og_description': grab(r'<meta property="og:description" content="([^"]*)"'),
  'product_description': grab(r'"description": "([^"]*)"'),
  'story': {'eyebrow': grab(r'aria-labelledby="story-heading".*?<span[^>]*>(.*?)</span>'),
            'title': grab(r'<h2 id="story-heading"[^>]*>(.*?)</h2>'),
            'text': grab(r'aria-labelledby="story-heading".*?<p class="lede"[^>]*>(.*?)</p>')},
  'steps': {'eyebrow': grab(r'aria-labelledby="mtp-heading".*?<span class="label eyebrow"[^>]*>(.*?)</span>'),
            'title': grab(r'<h2 id="mtp-heading"[^>]*>(.*?)</h2>'),
            'items': [dict(n=n, title=U(t), text=U(p)) for n, t, p in steps],
            'images': [dict(src=s, width=int(w), height=int(h), alt=a) for s, w, h, a in imgs]},
  'artist': dict(eyebrow=U(art[0]), name=U(art[1]), text=[U(art[2]), U(art[3])]),
  'closing_title': grab(r'<section class="calendar-transition".*?<h2[^>]*>(.*?)</h2>'),
  'from_videos': {
    '_source': 'On-screen text in her videos: Calendário Musas.mp4 (intro, 2026-11-30) and calendario musas_2027_prevenda.mp4',
    'year': '2027',
    'edition': 'oitava edição do calendário Musas',
    'works': 'doze obras criadas especialmente para essa edição',
    'technique': 'aquarelas naturais e colagem com as plantas secas, em um processo cuidadosamente artesanal',
    'presale': {'from': '27.11', 'to': '06.12', 'discount': '7% OFF na pré-venda online',
                'tagline': 'Garanta o seu | Compre de artistas independentes', 'ends_iso': '2026-12-07T00:00:00-03:00'},
  },
}
(ROOT / 'scripts' / 'calendario-content.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(out['steps']['items']), len(out['steps']['images']), out['closing_title'][:40])
