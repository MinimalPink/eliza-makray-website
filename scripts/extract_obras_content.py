"""One-time extraction of the Obras content from the old single-page obras.html into
scripts/obras-content.json (verbatim text, no rewriting). Kept for the record."""
import re, json, html, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / (sys.argv[1] if len(sys.argv) > 1 else 'obras.html')).read_text()
U = lambda s: html.unescape(s).strip()
btn = re.compile(r'<button class="artwork" data-gallery="([^"]+)"[^>]*>\s*<div class="artwork-frame"><img src="([^"]+)" data-full="([^"]+)" width="(\d+)" height="(\d+)"[^>]*alt="([^"]*)"></div>\s*(?:<span class="artwork-cap"><span class="work-title">([^<]*)</span><span class="mono">([^<]*)</span></span>)?\s*</button>', re.S)
def items(chunk):
    return [dict(group=g, thumb=t, full=f, alt=U(a), title=U(ti) if ti else None, meta=U(m) if m else None) for g, t, f, w, h, a, ti, m in btn.findall(chunk)]
tn = src.split('id="tintas-naturais"')[1].split('id="fotografias"')[0]
fo = src.split('id="fotografias"')[1].split('id="audiovisual"')[0]
av = src.split('id="audiovisual"')[1].split('</section>')[0]
series = re.findall(r'<h3 class="series-title"[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>', tn, re.S)
allw = items(tn)
out = {
  'tintas': {
    'lede': U(re.search(r'<p class="lede"[^>]*>(.*?)</p>', tn, re.S).group(1)),
    'series': [
      {'title': U(series[0][0]), 'text': U(series[0][1]), 'works': [w for w in allw if w['group'] == 'musa']},
      {'title': U(series[1][0]), 'text': U(series[1][1]), 'works': [w for w in allw if w['group'] == 'obras']},
    ],
    'expo': {'caption': U(re.search(r'<p class="label mono"[^>]*>(.*?)</p>', tn, re.S).group(1)),
             'images': [w for w in allw if w['group'] == 'terra-fertil-expo']},
  },
  'fotografias': {
    'lede': U(re.search(r'<p class="lede"[^>]*>(.*?)</p>', fo, re.S).group(1)),
    'groups': [{'lines': [U(re.sub('<[^>]+>', '', x)) for x in head.split('<br>')],
                'first_line_is_title': '<strong>' in head,
                'photos': items(row)}
               for head, row in re.findall(r'<h3 class="label"[^>]*>(.*?)</h3>\s*<div class="foto-series-row">(.*?)</div>\s*</div>', fo, re.S)],
  },
  'audiovisual': {
    'videos': [dict(poster=p, width=int(w), height=int(h), src=s, title=U(t), year=U(y), credits=U(c))
               for p, w, h, s, t, y, c in re.findall(r'<video[^>]*poster="([^"]+)" width="(\d+)" height="(\d+)"[^>]*>\s*<source src="([^"]+)"[^>]*>\s*</video>\s*<div><h3>(.*?)</h3><span class="mono">(.*?)</span></div>\s*<div class="mono">(.*?)</div>', av, re.S)],
  },
}
(ROOT / 'scripts' / 'obras-content.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
t = out['tintas']; f = out['fotografias']
print('tintas', [len(s['works']) for s in t['series']], len(t['expo']['images']), 'foto groups', len(f['groups']), 'photos', sum(len(g['photos']) for g in f['groups']), 'videos', len(out['audiovisual']['videos']))
