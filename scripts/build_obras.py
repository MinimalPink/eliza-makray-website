"""Builds the Obras pages from scripts/obras-content.json:
   obras.html (hub), obras/tintas-naturais.html, obras/fotografias.html, obras/audiovisual.html
Run:  python3 scripts/build_obras_images.py && python3 scripts/build_obras.py
Header and footer are taken from sobre.html so they stay identical to the rest of the site."""
import json, re, html, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://elizamakray.com'
C = json.loads((ROOT / 'scripts' / 'obras-content.json').read_text())
IMG = json.loads((ROOT / 'scripts' / 'obras-images.json').read_text())
E = lambda s: html.escape(s or '', quote=True)


# ---------------------------------------------------------------- chrome
def chrome():
    src = (ROOT / 'sobre.html').read_text()
    head_icons = '\n'.join(re.findall(r'<link rel="(?:icon|apple-touch-icon|preconnect)"[^>]*>', src))
    header = re.search(r'<header class="site-header">.*?</header>', src, re.S).group(0)
    footer = re.search(r'<footer class="site-footer".*?</footer>', src, re.S).group(0)

    def absolute(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r'(https?:|mailto:|tel:|#|/)', url):
            return m.group(0)
        if url == 'index.html':
            url = '/'
        elif url.endswith('.html'):
            url = '/' + url[:-5]
        else:
            url = '/' + url
        return f'{attr}="{url}"'
    fix = lambda s: re.sub(r'(href|src)="([^"]+)"', absolute, s)
    header = fix(header).replace(' aria-current="page"', '')
    header = header.replace('<a href="/obras">', '<a href="/obras" aria-current="page">')
    return fix(head_icons), header, fix(footer)

ICONS, HEADER, FOOTER = chrome()
assert 'aria-current="page"' in HEADER


# ---------------------------------------------------------------- helpers
def stem(p):
    p = pathlib.PurePosixPath(p)
    return f'{p.parent}/r/{p.stem}'

def picture(full, alt, sizes, loading='lazy', cls='', style='', priority=False):
    W, H, widths = IMG[full]
    s = stem(full)
    av = ', '.join(f'/{s}-{w}.avif {w}w' for w in widths)
    wb = ', '.join(f'/{s}-{w}.webp {w}w' for w in widths)
    mid = widths[min(1, len(widths) - 1)]
    pr = ' fetchpriority="high"' if priority else ''
    return (f'<picture><source type="image/avif" srcset="{av}" sizes="{sizes}"><source type="image/webp" srcset="{wb}" sizes="{sizes}">'
            f'<img src="/{s}-{mid}.webp" width="{W}" height="{H}" alt="{E(alt)}" loading="{loading}" decoding="async"{pr}'
            + (f' class="{cls}"' if cls else '') + (f' style="{style}"' if style else '') + '></picture>')

def poster_pic(v, sizes, alt='', loading='lazy', style=''):
    name = v['poster'].split('/')[-1].replace('-poster.webp', '')
    with Image.open(ROOT / f'assets/audiovisual/r/{name}-poster.webp') as im:
        W, H = im.size
    return (f'<picture><source type="image/avif" srcset="/assets/audiovisual/r/{name}-poster.avif"><img src="/assets/audiovisual/r/{name}-poster.webp" '
            f'width="{W}" height="{H}" alt="{E(alt)}" loading="{loading}" decoding="async"' + (f' style="{style}"' if style else '') + '></picture>')

def split_meta(meta):
    parts = [p.strip() for p in meta.split(' · ')]
    return parts[0], ' · '.join(parts[1:])

SVG = {
    'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>',
    'l': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>',
    'r': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>',
}

# category labels are the site's existing wording (old obras.html eyebrows, home page index)
CATS = [
    dict(slug='tintas-naturais', name='Tintas Naturais', n='01', eyebrow='01 · Pintura & desenho',
         desc=C['tintas']['lede'], cover='assets/obras/obra-02.webp',
         cover_alt=C['tintas']['series'][1]['works'][1]['alt']),
    dict(slug='fotografias', name='Fotografias', n='02', eyebrow='02 · Performance & corpo',
         desc=C['fotografias']['lede'], cover='assets/fotografias/foto-01.webp',
         cover_alt=C['fotografias']['groups'][0]['photos'][0]['alt']),
    dict(slug='audiovisual', name='Audiovisual', n='03', eyebrow='03 · Vídeo & performance',
         desc='Rituais gravados em diferentes paisagens.', cover=None, cover_alt=''),
]
RAVEN = C['audiovisual']['videos'][0]

OPTCHA = next(v for v in C['audiovisual']['videos'] if v['src'].endswith('optcha.mp4'))  # same still the home page uses for Audiovisual

def cover(cat, sizes, video=None, **kw):
    if cat['cover']:
        return picture(cat['cover'], kw.pop('alt', cat['cover_alt']), sizes, **kw)
    return poster_pic(video or RAVEN, sizes, alt=kw.get('alt', ''), loading=kw.get('loading', 'lazy'), style=kw.get('style', ''))

# Share texts (titles/descriptions). Hub keeps the existing approved ones.
META = {
    'hub': ('Obras — Tintas Naturais, Fotografias e Audiovisual | Eliza Makray',
            'Acervo de Eliza Makray: pinturas e aquarelas com pigmentos naturais, série fotográfica sobre corpo e performance e trabalhos audiovisuais — arte, natureza e territorialidade.'),
    'tintas-naturais': ('Tintas Naturais: séries Musas e Terra Fértil | Eliza Makray', C['tintas']['lede']),
    'fotografias': ('Fotografias: corpo, performance e paisagem | Eliza Makray',
                    'Estudos sobre corpo, performance e paisagem: séries fotográficas de Eliza Makray, de 2015 a 2026, com os créditos de cada série.'),
    'audiovisual': ('Audiovisual: vídeo e performance | Eliza Makray',
                    'Rituais gravados em diferentes paisagens: ' + ', '.join(v['title'] for v in C['audiovisual']['videos']) + '.'),
}

PERSON = {'@type': 'Person', 'name': 'Eliza Makray', 'url': SITE + '/'}

def page(path, key, body, jsonld, og_image, cls='', head_extra=''):
    title, desc = META[key]
    url = SITE + ('/obras' if key == 'hub' else f'/obras/{key}')
    ld = '\n'.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in jsonld)
    h = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title.replace(' | ', ' — '))}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}/{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title.replace(' | ', ' — '))}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{SITE}/{og_image}">
{ICONS}
{head_extra}<script>document.documentElement.classList.add("js")</script>
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/obras.css">
{ld}
</head>
<body{f' class="{cls}"' if cls else ''}>
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>

{HEADER}

<main id="conteudo">
{body}
</main>

{FOOTER}

<script src="/script.js" defer></script>
<script src="/obras.js" defer></script>
</body>
</html>
'''
    (ROOT / path).parent.mkdir(exist_ok=True)
    (ROOT / path).write_text(h)

def crumbs(cat=None):
    items = [{'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': SITE + '/'},
             {'@type': 'ListItem', 'position': 2, 'name': 'Obras', 'item': SITE + '/obras'}]
    if cat:
        items.append({'@type': 'ListItem', 'position': 3, 'name': cat['name'], 'item': f"{SITE}/obras/{cat['slug']}"})
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items}

def g_hero(cat, with_cover=True):
    txt = (f'<div class="g-hero-text r"><span class="ob-label"><a href="/obras">Obras</a> &nbsp;/&nbsp; {E(cat["eyebrow"])}</span>'
           f'<h1 class="display">{cat["name"]}</h1>' + (f'<p class="g-lede">{E(cat["desc"])}</p>' if cat['slug'] != 'audiovisual' else '') + '</div>')
    if not with_cover:
        return f'<div class="ob-wrap g-hero g-hero--text">{txt}</div>'
    return (f'<div class="ob-wrap g-hero">{txt}<figure class="g-cover ri" style="view-transition-name:cover-{cat["slug"]}">'
            + cover(cat, '(min-width:900px) 52vw, 100vw', loading='eager', priority=True) + '</figure></div>')

def next_block(k):
    prev, nxt = CATS[(k - 1) % 3], CATS[(k + 1) % 3]
    def card(c, kind, label, sizes):
        return (f'<a class="nc nc--{kind}" href="/obras/{c["slug"]}">' + cover(c, sizes, video=OPTCHA, alt='') +
                f'<span class="nc-in"><span class="nc-l">{label} · {E(c["eyebrow"])}</span><strong>{c["name"]}</strong>'
                f'<span class="nc-cta">Ver acervo {SVG["arrow"]}</span></span></a>')
    return ('<nav class="ob-wrap next-cat" aria-label="Outras categorias"><div class="nc-grid">'
            + card(nxt, 'next', 'Próxima', '(min-width:900px) 64vw, 100vw')
            + card(prev, 'prev', 'Anterior', '(min-width:900px) 34vw, 100vw')
            + '</div></nav>')

def work_btn(w, series, sizes, style='', cls=''):
    title = w.get('title')
    meta = w.get('meta')
    cap = ''
    if title:
        year, rest = split_meta(meta)
        cap = f'<span class="w-cap"><span class="w-t">{E(title)}</span><span class="w-y">{E(year)}</span><span class="w-m">{E(rest)}</span></span>'
    data = f' data-full="/{w["full"]}" data-s="{E(series)}" data-t="{E(title)}" data-m="{E(meta or w.get("cap") or w["alt"])}"'
    label = f'Ampliar: {title or w["alt"]}'
    return (f'<button type="button" class="w r{(" " + cls) if cls else ""}"{data} aria-label="{E(label)}"' + (f' style="{style}"' if style else '') + '>'
            f'<span class="w-img">{picture(w["full"], w["alt"], sizes)}</span>{cap}</button>')

def year_of(s):
    m = re.search(r'(19|20)\d\d', s or '')
    return m.group(0) if m else None


# ================================================================= HUB
hub = ('<div class="ob-wrap hub-hero"><div class="r"><span class="ob-label eyebrow">Acervo</span><h1 class="display">Obras</h1></div>'
       '<ol class="hub-index r">' + ''.join(f'<li><a href="/obras/{c["slug"]}"><span>{c["n"]}</span>{c["name"]}</a></li>' for c in CATS) + '</ol></div>'
       '<div class="ob-wrap panels">')
for i, c in enumerate(CATS):
    hub += (f'<a class="panel ri" href="/obras/{c["slug"]}" style="view-transition-name:cover-{c["slug"]}">'
            + cover(c, '(min-width:900px) 50vw, 100vw', alt='', loading='eager' if i == 0 else 'lazy') +
            f'<span class="panel-in"><span class="panel-n">{E(c["eyebrow"])}</span><h2>{c["name"]}</h2><p>{E(c["desc"])}</p>'
            f'<span class="panel-cta">Ver acervo {SVG["arrow"]}</span></span></a>')
hub += '</div>'
REDIRECT = ('<script>(function(){var m={"#tintas-naturais":"/obras/tintas-naturais","#tn-heading":"/obras/tintas-naturais",'
            '"#fotografias":"/obras/fotografias","#foto-heading":"/obras/fotografias","#audiovisual":"/obras/audiovisual","#av-heading":"/obras/audiovisual"};'
            'var t=m[location.hash];if(t)location.replace(t);})();</script>\n')
page('obras.html', 'hub', hub, [crumbs(), {
    '@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Obras', 'url': SITE + '/obras', 'inLanguage': 'pt-BR',
    'author': PERSON, 'hasPart': [{'@type': 'CollectionPage', 'name': c['name'], 'url': f"{SITE}/obras/{c['slug']}"} for c in CATS]}],
    'assets/social/og-obras.jpg', head_extra=REDIRECT)


# ================================================================= TINTAS
T = C['tintas']; cat = CATS[0]
b = g_hero(cat)
musas, terra = T['series']
cols = ['', '']
for k, w in enumerate(musas['works']):
    cols[k % 2] += work_btn(w, musas['title'], '(min-width:1000px) 30vw, (min-width:600px) 48vw, 100vw', style=f'order:{k}')
b += (f'<section class="ob-wrap chapter" aria-labelledby="s-musas"><div class="chapter-text r"><span class="ob-label">Série · 01</span>'
      f'<h2 id="s-musas">{E(musas["title"])}</h2><p>{E(musas["text"])}</p></div>'
      f'<div class="duo"><div class="col">{cols[0]}</div><div class="col">{cols[1]}</div></div></section>')
expo = T['expo']
b += (f'<section class="ob-wrap chapter" aria-labelledby="s-terra"><div class="chapter-text r"><span class="ob-label">Série · 02</span>'
      f'<h2 id="s-terra">{E(terra["title"])}</h2><p>{E(terra["text"])}</p></div><div>'
      '<div class="wall">' + ''.join(work_btn(w, terra['title'], '(min-width:760px) 50vw, 100vw') for w in terra['works']) + '</div>'
      '<div class="expo">' + ''.join(work_btn(dict(w, cap=expo['caption']), terra['title'], '(min-width:1000px) 30vw, 50vw') for w in expo['images'])
      + f'<p class="ob-label expo-cap">{E(expo["caption"])}</p></div></div></section>')
b += next_block(0)
arts = []
for s in T['series']:
    for w in s['works']:
        year, rest = split_meta(w['meta'])
        arts.append({'@type': 'VisualArtwork', 'name': w['title'], 'dateCreated': year, 'artMedium': rest,
                     'image': f"{SITE}/{w['full']}", 'creator': PERSON, 'isPartOf': {'@type': 'CreativeWorkSeries', 'name': s['title']}})
page('obras/tintas-naturais.html', 'tintas-naturais', b, [crumbs(cat), {
    '@context': 'https://schema.org', '@type': 'ImageGallery', 'name': 'Tintas Naturais', 'url': f"{SITE}/obras/tintas-naturais",
    'description': T['lede'], 'inLanguage': 'pt-BR', 'author': PERSON, 'hasPart': arts}], 'assets/social/og-obras-tintas-naturais.jpg')


# ================================================================= FOTOGRAFIAS
F = C['fotografias']; cat = CATS[1]
b = g_hero(cat)
G = F['groups']
photos_ld = []
for gi, g in enumerate(G):
    lines = g['lines']
    if g['first_line_is_title']:
        title, rest = lines[0], lines[1:]
    elif len(lines) == 1 and ' · ' in lines[0]:
        title, r_ = lines[0].split(' · ', 1); rest = [r_]
    else:
        title, rest = None, lines
    full_cap = ' · '.join(lines)
    items = ''
    for p in g['photos']:
        W, H, _ = IMG[p['full']]
        r = W / H
        items += work_btn(dict(p, cap=full_cap), '', f'(min-width:900px) {r * 66:.0f}vh, {r * 58:.0f}vh')
        photos_ld.append({'@type': 'Photograph', 'name': title or full_cap, 'caption': p['alt'], 'image': f"{SITE}/{p['full']}", 'description': full_cap,
                          **({'dateCreated': year_of(full_cap)} if year_of(full_cap) else {})})
    sid = f's{gi + 1}'
    head = f'<h2 id="{sid}">{E(title)}</h2>' if title else ''
    lab = f' aria-labelledby="{sid}"' if title else f' aria-label="{E(full_cap)}"'
    b += (f'<section class="strip-sec"{lab}><div class="ob-wrap strip-head r"><div><span class="ob-label">Série · {gi + 1:02d} / {len(G):02d}</span>'
          f'{head}<p class="strip-cred">{"<br>".join(E(x) for x in rest)}</p></div>'
          f'<div class="strip-ctrl"><button type="button" class="ob-btn" data-strip-prev aria-label="Anterior">{SVG["l"]}</button>'
          f'<button type="button" class="ob-btn" data-strip-next aria-label="Próxima">{SVG["r"]}</button></div></div>'
          f'<div class="strip" tabindex="0" role="group" aria-label="Fotografias: {E(title or full_cap)}">{items}</div></section>')
b += next_block(1)
page('obras/fotografias.html', 'fotografias', b, [crumbs(cat), {
    '@context': 'https://schema.org', '@type': 'ImageGallery', 'name': 'Fotografias', 'url': f"{SITE}/obras/fotografias",
    'description': F['lede'], 'inLanguage': 'pt-BR', 'author': PERSON, 'hasPart': photos_ld}], 'assets/social/og-obras-fotografias.jpg')


# ================================================================= AUDIOVISUAL
V = C['audiovisual']['videos']; cat = CATS[2]
b = g_hero(cat, with_cover=False) + '<div class="ob-wrap feed">'
for n, v in enumerate(V):
    o = 'v' if v['height'] > v['width'] else 'h'
    name = v['poster'].split('/')[-1].replace('-poster.webp', '')
    b += (f'<figure class="reel {o} r" aria-labelledby="v{n + 1}"><div class="reel-media">'
          f'<video controls muted loop playsinline preload="none" poster="/assets/audiovisual/r/{name}-poster.webp" src="/{v["src"]}" '
          f'width="{v["width"]}" height="{v["height"]}" aria-label="{E(v["title"])}, {E(v["year"])}"></video>'
          '<div class="reel-ui" hidden><button type="button" class="ob-btn reel-toggle" aria-label="Reproduzir"></button>'
          '<button type="button" class="ob-btn reel-sound" aria-pressed="false" aria-label="Som"></button></div><span class="reel-bar" aria-hidden="true"><i></i></span></div>'
          f'<figcaption><span class="reel-n">{n + 1:02d} / {len(V):02d}</span><h2 id="v{n + 1}">{E(v["title"])}</h2><span class="y">{E(v["year"])}</span>'
          f'<p class="cr">{E(v["credits"])}</p></figcaption></figure>')
b += '</div>' + next_block(2)
page('obras/audiovisual.html', 'audiovisual', b, [crumbs(cat), {
    '@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Audiovisual', 'url': f"{SITE}/obras/audiovisual", 'inLanguage': 'pt-BR',
    'author': PERSON, 'hasPart': [{'@type': 'CreativeWork', 'name': v['title'], 'creditText': v['credits'],
                                   **({'dateCreated': year_of(v['year'])} if year_of(v['year']) else {})} for v in V]}],
    'assets/social/og-obras-audiovisual.jpg', cls='av-page')
print('built 4 pages')
