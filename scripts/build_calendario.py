"""Builds calendario.html (Calendário Musas 2027, pre-sale version) from scripts/calendario-content.json.
Styles: calendario.css, script: calendario.js. Header/footer copied from sobre.html.
Run: python3 scripts/build_calendario.py

To switch the buttons to a real checkout later: set BUY_URL below (and BUY_LABEL), rebuild."""
import json, re, html, pathlib, urllib.parse
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://elizamakray.com'
C = json.loads((ROOT / 'scripts' / 'calendario-content.json').read_text())
V = C['from_videos']; P = V['presale']; D = C['from_pdf']  # her own texts and product facts (PDF)
E = lambda s: html.escape(s or '', quote=True)

# ---- the one place to change when a checkout exists ----
WA_NUMBER = '5548996498711'
WA_TEXT = 'Olá, Eliza! Vim pelo site e quero garantir meu Calendário Musas 2027 na pré-venda.'
BUY_URL = f'https://wa.me/{WA_NUMBER}?text=' + urllib.parse.quote(WA_TEXT)
BUY_LABEL = 'Garantir o meu na pré-venda'
BUY_IS_WHATSAPP = True
# after the pre-sale (from 07.12) the page switches the buttons to this, by itself
AFTER_LABEL = 'Garantir o meu'
AFTER_TEXT = 'Olá, Eliza! Vim pelo site e quero garantir meu Calendário Musas 2027.'
AFTER_URL = f'https://wa.me/{WA_NUMBER}?text=' + urllib.parse.quote(AFTER_TEXT)
PRESALE_LINE = f'Pré-venda {P["from"]} a {P["to"]} · 7% OFF'
PRESALE_NOTE = f'7% OFF na pré-venda online, de {P["from"]} a {P["to"]}. Fale com a Eliza pelo WhatsApp e garanta o seu.'
PLAY = 'Assistir ao vídeo'

# ---- site chrome ----
sobre = (ROOT / 'sobre.html').read_text()
def absolute(s):
    def f(m):
        a, u = m.group(1), m.group(2)
        if re.match(r'(https?:|mailto:|tel:|#|/)', u): return m.group(0)
        u = '/' if u == 'index.html' else '/' + (u[:-5] if u.endswith('.html') else u)
        return f'{a}="{u}"'
    return re.sub(r'(href|src)="([^"]+)"', f, s)
ICONS = absolute('\n'.join(re.findall(r'<link rel="(?:icon|apple-touch-icon|preconnect)"[^>]*>', sobre)))
HEADER = absolute(re.search(r'<header class="site-header">.*?</header>', sobre, re.S).group(0)).replace(' aria-current="page"', '')
HEADER = HEADER.replace('<a href="/calendario">', '<a href="/calendario" aria-current="page">')
assert 'aria-current="page"' in HEADER
FOOTER = absolute(re.search(r'<footer class="site-footer".*?</footer>', sobre, re.S).group(0))

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
WAICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 01-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.6.3-.2.2-.8.8-.8 2s.8 2.3.9 2.5c.1.2 1.6 2.5 4 3.5 1.5.6 2 .7 2.8.6.4-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.5-.3z"/></svg>'
PLAYI = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5l12 7-12 7z"/></svg>'
R = '/assets/calendario/r'

def pic(name, alt, sizes, loading='lazy', priority=False):
    with Image.open(ROOT / f'assets/calendario/r/{name}-1080.webp') as im: W, H = im.size
    pr = ' fetchpriority="high"' if priority else ''
    return (f'<picture><source type="image/avif" srcset="{R}/{name}-540.avif 540w, {R}/{name}-1080.avif 1080w" sizes="{sizes}">'
            f'<img src="{R}/{name}-540.webp" srcset="{R}/{name}-540.webp 540w, {R}/{name}-1080.webp 1080w" sizes="{sizes}" width="{W}" height="{H}" alt="{E(alt)}" loading="{loading}" decoding="async"{pr}></picture>')

def cta(label, light=False, text=None):
    track = 'whatsapp_click' if BUY_IS_WHATSAPP else 'calendar_checkout_click'
    icon = WAICON if BUY_IS_WHATSAPP else ''
    after = f' data-after-label="{E(AFTER_LABEL)}" data-after-href="{E(AFTER_URL)}"' if BUY_IS_WHATSAPP else ''
    return (f'<a class="cal-btn{" cal-btn--light" if light else ""}" href="{E(BUY_URL)}" target="_blank" rel="noopener" data-track="{track}" data-label="calendario_prevenda_{label}"{after}>'
            f'{icon}<span>{text or BUY_LABEL}</span></a>')

price_html = D['price_line'].replace('R$140', '<strong>R$140</strong>', 1)
H1 = C['h1_html'].replace('<br>UM CICLO', ' UM&nbsp;CICLO', 1).replace('E PRESENÇA', 'E&nbsp;PRESENÇA').replace(' style="color:var(--terracotta);font-style:italic"', '')
facts = [('8ª', 'A oitava edição do calendário Musas'),
         ('12', 'Doze obras criadas especialmente para essa edição'),
         ('À mão', 'Aquarelas naturais e colagem com as plantas secas, em um processo cuidadosamente artesanal de feitio')]  # her words, from the video
S = C['story']; ST = C['steps']; A = C['artist']
PAGES = [('pagina-01', 'Capa do Calendário Musas 2027, por Eliza Makray.', 'Capa'),
         ('pagina-02', 'Página de apresentação do Calendário Musas 2027.', 'Apresentação'),
         ('pagina-03', 'Página sobre a artista e o processo criativo do Calendário Musas 2027.', 'A artista'),
         ('pagina-04', 'Calendário Musas 2027, página de janeiro: uma das musas e o mês.', 'Janeiro'),
         ('pagina-05', 'Calendário Musas 2027, página de fevereiro: uma das musas e o mês.', 'Fevereiro'),
         ('pagina-06', 'Calendário Musas 2027, página de março: uma das musas e o mês.', 'Março'),
         ('pagina-07', 'Calendário Musas 2027, página de abril: uma das musas e o mês.', 'Abril'),
         ('pagina-08', 'Calendário Musas 2027, página de maio: uma das musas e o mês.', 'Maio'),
         ('pagina-09', 'Calendário Musas 2027, página de junho: uma das musas e o mês.', 'Junho'),
         ('pagina-10', 'Calendário Musas 2027, página de julho: uma das musas e o mês.', 'Julho'),
         ('pagina-11', 'Calendário Musas 2027, página de agosto: uma das musas e o mês.', 'Agosto'),
         ('pagina-12', 'Calendário Musas 2027, página de setembro: uma das musas e o mês.', 'Setembro'),
         ('pagina-13', 'Calendário Musas 2027, página de outubro: uma das musas e o mês.', 'Outubro'),
         ('pagina-14', 'Calendário Musas 2027, página de novembro: uma das musas e o mês.', 'Novembro'),
         ('pagina-15', 'Calendário Musas 2027, página de dezembro: uma das musas e o mês.', 'Dezembro')]  # pages of the 2027 calendar (her print PDF)

step_imgs = [(i['src'], i['width'], i['height'], i['alt']) for i in ST['images']] + [(f'{R[1:]}/capa-540.webp', 540, 960, 'Capa do Calendário Musas 2027.')]

body = f'''
<section class="cal-wrap cal-hero">
  <div class="cal-hero-text">
    <div class="cal-top"><span class="cal-eb">Calendário Musas 2027 <i class="cal-badge" data-presale>{PRESALE_LINE}</i></span><h1>{H1}</h1></div>
    <p class="lede">{D['lede']}</p>
    <p class="cal-price">{price_html}</p>
    <div class="cal-actions">{cta('topo')}<a class="cal-link" href="#video" data-play-video>{PLAYI}{PLAY}</a></div>
    <p class="cal-note" data-presale>{PRESALE_NOTE}</p>
  </div>
  <figure class="cal-video" id="video">
    {pic('parede', 'O Calendário Musas 2027 pendurado no ateliê de Eliza Makray.', '(min-width:960px) 430px, 90vw', loading='eager', priority=True)}
    <video preload="none" playsinline src="/assets/calendario/video/calendario-musas-2027.mp4" width="1080" height="1920" aria-label="Vídeo de apresentação do Calendário Musas 2027, por Eliza Makray"></video>
    <button class="cal-play" type="button" aria-label="{PLAY}"><span>{PLAYI}</span><small>{PLAY} · 1 min</small></button>
  </figure>
</section>

<section class="cal-wrap" aria-label="Sobre esta edição">
  <div class="cal-facts">{''.join(f'<div class="cal-fact"><strong>{n}</strong><span>{t}</span></div>' for n, t in facts)}</div>
</section>

<section class="cal-wrap cal-story" aria-labelledby="story-h">
  <div><span class="cal-eb">{S['eyebrow']}</span><h2 id="story-h">{S['title']}</h2>{''.join(f'<p>{t}</p>' for t in D['story'])}</div>
  <figure class="cal-cover">{pic('pigmentos', 'Capa do Calendário Musas 2027, por Eliza Makray: as doze musas em aquarela natural e colagem botânica.', '(min-width:900px) 45vw, 100vw')}</figure>
</section>

<section class="cal-inside" aria-labelledby="inside-h">
  <div class="cal-wrap"><span class="cal-eb">Calendário Musas 2027</span><h2 id="inside-h">Por dentro do calendário</h2></div>
  <div class="cal-shots" tabindex="0" role="group" aria-label="Páginas do Calendário Musas 2027">
''' + ''.join(f'    <figure class="cal-shot"><div>{pic(n, a, "(min-width:760px) 300px, 62vw")}</div><figcaption>{c}</figcaption></figure>\n' for n, a, c in PAGES) + '''  </div>
</section>
'''
body += f'<section class="cal-wrap cal-steps" aria-labelledby="mtp-h"><span class="cal-eb">{ST["eyebrow"]}</span><h2 id="mtp-h">{ST["title"]}</h2><div class="cal-step-grid">'
for it, (src, w, h, alt) in zip(D['steps'], step_imgs):
    body += f'<article class="cal-step"><figure><img src="/{src}" width="{w}" height="{h}" alt="{E(alt)}" loading="lazy" decoding="async"></figure><span>{it["n"]}</span><h3>{it["title"]}</h3>' + ''.join(f'<p>{t}</p>' for t in it['text']) + '</article>'
body += '</div></section>'
body += ('<section class="cal-wrap cal-info" aria-labelledby="info-h"><div><span class="cal-eb">Calendário Musas 2027</span>'
         f'<h2 id="info-h">{D["info_title"]}</h2>{cta("ficha")}</div><dl>'
         + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in D['info']) + '</dl></section>')
closing = C['closing_title'].replace('<br>', ' ')
body += f'''
<section class="cal-wrap cal-artist" aria-labelledby="art-h">
  <figure><img src="/assets/portraits/artist-portrait-01.webp" width="1100" height="1650" alt="Retrato de Eliza Makray segurando flores." loading="lazy" decoding="async"></figure>
  <div><span class="cal-eb">{A['eyebrow']}</span><h2 id="art-h">{A['name']}</h2><p>{D['artist']}</p><a class="cal-link" href="/sobre">Conhecer a trajetória completa {ARROW}</a></div>
</section>
<section class="cal-final" aria-labelledby="fin-h"><div class="cal-wrap cal-final-in">
  <div style="display:grid;gap:1.4rem;justify-items:start"><span class="cal-eb" style="color:rgba(241,234,223,.75)" data-presale>{PRESALE_LINE}</span><h2 id="fin-h">{closing}</h2><p class="cal-price cal-price--light">{price_html}</p>{cta('final', light=True)}<p class="cal-note" data-presale>{PRESALE_NOTE}</p><p class="cal-note">Compre de artistas independentes.</p></div>
  <div class="cal-final-media" data-presale><video muted loop playsinline preload="none" data-src="/assets/calendario/video/calendario-musas-2027-prevenda.mp4" poster="{R}/prevenda-poster.webp" width="1080" height="1350" aria-label="Calendário Musas 2027: pré-lançamento começou, {P['from']} a {P['to']}, 7% OFF na pré-venda online"></video></div>
</div></section>
<div class="cal-bar"><b>Calendário Musas 2027<small>R$140 + R$25 de envio</small></b>{cta('barra', text='Garantir o meu')}</div>
'''

desc = D['lede'] + ' ' + D['price_line'] + '.'
title = 'Calendário Musas 2027 — Eliza Makray'
ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': 'Calendário Musas 2027',
      'description': D['lede'], 'image': f'{SITE}/assets/calendario/r/capa-1080.webp',
      'brand': {'@type': 'Person', 'name': 'Eliza Makray'},
      'offers': {'@type': 'Offer', 'price': '140.00', 'priceCurrency': 'BRL', 'url': f'{SITE}/calendario',
                 'shippingDetails': {'@type': 'OfferShippingDetails', 'shippingRate': {'@type': 'MonetaryAmount', 'value': '25.00', 'currency': 'BRL'},
                                     'shippingDestination': {'@type': 'DefinedRegion', 'addressCountry': 'BR'}}}}
page = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}/calendario">
<meta property="og:type" content="product">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{E(C['og_description'])}">
<meta property="og:image" content="{SITE}/assets/social/og-calendario-2027.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{SITE}/calendario">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{E(C['og_description'])}">
<meta name="twitter:image" content="{SITE}/assets/social/og-calendario-2027.jpg">
{ICONS}
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/calendario.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body data-presale-ends="{P['ends_iso']}">
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>

{HEADER}

<main id="conteudo" data-page="calendario">
{body}
</main>

{FOOTER}

<script src="/script.js" defer></script>
<script src="/calendario.js" defer></script>
</body>
</html>
'''
(ROOT / 'calendario.html').write_text(page)
# share image: crop of the real cover frame from her video
im = Image.open(ROOT / 'assets/calendario/r/capa-1080.webp').convert('RGB')
s = 1200 / im.width; im = im.resize((1200, round(im.height * s)), Image.LANCZOS)
y = round((im.height - 630) * .42); im.crop((0, y, 1200, y + 630)).save(ROOT / 'assets/social/og-calendario-2027.jpg', quality=84, optimize=True, progressive=True)
print('built calendario.html')
