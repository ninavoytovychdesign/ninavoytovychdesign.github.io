# Nina's prototype edits (ua/lab-clean.html, Nov 2026) applied to the live site in EN / UA / IT.
import json
import os
import re
import html as html_mod
import focus3 as FOCUS3

# The same site folder gen2.py writes to; SITE_OUT keeps the two in step.
def _site_root(parent):
  """In the repository the pages sit beside build/; on the work machine they sit in site/."""
  return parent if os.path.exists(os.path.join(parent, 'assets/css/site.css')) else os.path.join(parent, 'site')
SITE = os.environ.get('SITE_OUT') or _site_root(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# How wide each image is actually drawn at 390, 768 and 1440, measured in a browser over every
# built page. Rebuild with tools/measure-images.py whenever a layout changes the picture sizes.
try:
  IMG_W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img-widths.json')))
except Exception:
  IMG_W = {}
VARIANTS = (800, 1200, 1600)
# Which narrower copies exist for the pictures the case prototypes build in script, and how
# wide those are drawn. Rebuild with tools/make-variants.py, which writes this file too.
try:
  PROTO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proto-images.json')))
except Exception:
  PROTO = {}

def proto_srcset(rel, s):
  """The prototypes create their <img> elements in script, so the build cannot reach them.
  It hands them the widths instead, and imgset() sets srcset before the src."""
  if not rel.startswith('work/'): return s
  slug = rel[5:-5]
  d = PROTO.get(slug)
  if not d or '</head>' not in s: return s
  boot = ('<script>window.IMGV=' + json.dumps(d['v'], separators=(',', ':')) +
          ';window.IMGSIZES="' + d['s'] + '";'
          'window.imgset=function(e,b,n,q){var v=(window.IMGV||{})[n];if(!v)return;var a=[],i;'
          'for(i=1;i<v.length;i++)a.push(b+n+"-"+v[i]+".webp"+q+" "+v[i]+"w");'
          'a.push(b+n+".webp"+q+" "+v[0]+"w");e.sizes=window.IMGSIZES;e.srcset=a.join(", ")};</script>')
  return s.replace('</head>', boot + '</head>', 1)



def metric_len(s):
  """One pattern for the figures in every case: the digits are always the same size, and a
  word that comes with them («mo», «problems», «px») is set small beside them instead of
  dragging the whole value down to fit. Without this the same block was a different size in
  every case, which is what it looked like."""
  def one(m):
    attrs, inner = m.group(1), m.group(2)
    text = re.sub(r'<[^>]+>', '', inner).strip()
    # the value is left alone when there is nothing to split, or when it has already been
    # split before – the <b> is returned on its own, because the caller writes the wrapper
    keep = '<b' + attrs + '>' + inner + '</b>'
    if not text or '<' in inner: return keep
    v = re.match(r'^([\d\s.,:+%→–—-]*\d[\d\s.,:+%→–—-]*?)\s*([^\d\s][^\d]*)?$', text)
    if not v: return keep
    num, unit = v.group(1).strip(), (v.group(2) or '').strip()
    if unit in ('%', '+'):          # a sign belongs to the figure, a word does not
      num, unit = num + unit, ''
    body = num + ('<i>' + unit + '</i>' if unit else '')
    return '<b' + attrs + '>' + body + '</b>'
  return re.sub(r'<div class="metric"><b([^>]*)>(.*?)</b>', lambda m: '<div class="metric">' + one(m), s)


def chart_role(s):
  """role="img" is not allowed on a figure, and on the state diagrams it also hid the
  buttons inside them from a screen reader. Both keep their description, with a role that
  fits: figure for the chart, group for a diagram you can operate. Attributes only — adding
  an element here shifts the nth-child selectors the case layout is built on."""
  s = re.sub(r'(<figure class="bchart"[^>]*?)\srole="img"', r'\1', s)
  s = re.sub(r'(<div[^>]*class="dgm[^"]*"[^>]*?)\srole="img"', r'\1 role="group"', s)
  return s


def srcset(rel, s, lang):
  """A phone was downloading the desktop file: 1680 to 3360 px wide, up to 2.9 MB a page.
  Each <img> gets the narrower copies that exist beside it, and a sizes built from the
  widths the picture is really drawn at, so the browser can pick one."""
  url_dir = os.path.dirname(('' if lang == 'en' else lang + '/') + rel)
  def one(m):
    tag, src = m.group(0), m.group(1)
    if 'srcset=' in tag: return tag
    path, _, q = src.partition('?')
    if not path.endswith('.webp'): return tag
    key = os.path.normpath(os.path.join(url_dir, path)).replace(os.sep, '/')
    for pre in ('ua/', 'it/'):
      if key.startswith(pre): key = key[len(pre):]
    disk = os.path.join(SITE, key)
    if not os.path.exists(disk): return tag
    try:
      from PIL import Image
      w0 = Image.open(disk).size[0]
    except Exception:
      return tag
    base = path[:-5]
    parts = []
    for t in VARIANTS:
      if t >= w0 * 0.95: continue
      if not os.path.exists(os.path.join(SITE, key[:-5] + f'-{t}.webp')): continue
      parts.append(f'{base}-{t}.webp' + (f'?{q}' if q else '') + f' {t}w')
    if not parts: return tag
    parts.append(src + f' {w0}w')
    drawn = IMG_W.get(key)
    if drawn:
      a, b, c = (int(drawn.get(k, 0)) for k in ('390', '768', '1440'))
      sizes = f'(max-width:767px) {a}px, (max-width:1279px) {b}px, {c}px'
    else:
      sizes = '(max-width:767px) 100vw, (max-width:1279px) 92vw, 1200px'
    head = tag[:-1].rstrip()
    if head.endswith('/'): head = head[:-1].rstrip()   # BeautifulSoup writes some of these self-closing
    return head + f' srcset="{", ".join(parts)}" sizes="{sizes}">'
  return re.sub(r'<img[^>]+src="([^"]+)"[^>]*>', one, s)

HITS = {}
def _r(s, old, new, key, regex=False, count=0):
  n = len(re.findall(old, s, flags=re.S)) if regex else s.count(old)
  HITS[key] = HITS.get(key, 0) + n
  return re.sub(old, new, s, count=count, flags=re.S) if regex else s.replace(old, new)

T = {
 'en': dict(
   statement='Clear interfaces for complex tasks',
   record='Building products, growing a community, sharing knowledge',
   cta=('Collaboration', 'Open to team roles and project work.'),
   label=('Work', 'Case studies'),
   comments=' · 40 comments',
   stream=('November 2026 · recording for a donation to the Azov fundraiser', 'Recording for a donation to Azov'),
   reply=' · I reply within a day', write=' Write to me.',
   tlink=('All recommendations on LinkedIn', 'Read on LinkedIn'),
   ok=('Kharkiv’s city app, redesigned with one other designer. ', 'Kharkiv’s city app. '),
   ts=(', then the unlock flow and trip settings', ''),
   more=('Read more', 'Show less'),
   extra_all=[], extra=[]),
 'ua': dict(
   statement='Зрозумілі інтерфейси для складних задач',
   record='Створюю продукти, розвиваю спільноту, ділюся знаннями',
   cta=('Співпраця', 'Відкрита до пропозицій у команду та проєктної співпраці.'),
   label=('Роботи', 'Кейси'),
   comments=' · 40 коментарів',
   stream=('Листопад 2026 · запис за донат на збір для «Азову»', 'Запис за донат на «Азов»'),
   reply=' · відповідаю протягом дня', write=' Напишіть мені.',
   tlink=('Усі рекомендації в LinkedIn', 'Читати в LinkedIn'),
   ok=('Міський застосунок Харкова, редизайн разом з іще однією дизайнеркою. ', 'Міський застосунок Харкова. '),
   ts=(', далі – розблокування трипу й налаштування', ''),
   more=('Читати повністю', 'Згорнути'),
   extra_all=[('станів processing, failed і timeout', 'станів обробки, помилки й таймауту')],
   extra=[
     ('Працюю з FinTech, HealthTech і CivicTech', 'Працюю з фінансами, здоровʼям і міськими сервісами'),
     ('Магістерка з дизайну', 'Магістр з дизайну'),
     ('UX/UI Designer · моя учениця', 'UX/UI-дизайнерка · моя учениця'),
     ('UI/UX Designer · моя учениця', 'UI/UX-дизайнерка · моя учениця'),
     ('Technical Project Manager в Involve.software', 'Технічний проджект-менеджер в Involve.software'),
     (' · переклад</span>', '</span>'),
     ('<p class="title">Processing, failed, timeout.</p>', '<p class="title">Обробка, помилка, таймаут.</p>'),
   ],
   svg=['Обробка', 'Успіх', 'Помилка', 'Таймаут', 'фон', 'поверхня', 'текст', 'акцент'],
   chips=['Світла', 'Темна', 'Контраст 130%', 'Темна, контраст 160%']),
 'it': dict(
   statement='Interfacce chiare per compiti complessi',
   record='Creo prodotti, faccio crescere una community, condivido conoscenze',
   cta=('Collaborazione', 'Disponibile per ruoli in team e collaborazioni su progetto.'),
   label=('Lavori', 'Casi studio'),
   comments=' · 40 commenti',
   stream=('Novembre 2026 · registrazione con una donazione alla raccolta per l’«Azov»', 'Registrazione con una donazione per l’«Azov»'),
   reply=' · rispondo entro un giorno', write=' Scrivimi.',
   tlink=('Tutte le raccomandazioni su LinkedIn', 'Leggi su LinkedIn'),
   ok=('L’app della città di Kharkiv, ridisegnata con un’altra designer. ', 'L’app della città di Kharkiv. '),
   ts=None,
   more=('Leggi di più', 'Mostra meno'),
   extra_all=[('agli stati processing, failed e timeout', 'agli stati di elaborazione, errore e timeout')],
   extra=[
     ('<span>Product designer presso</span> <span>Involve.software</span>', '<span>Product designer,</span> <span>Involve.software</span>'),
     ('<span>Laurea magistrale in Design,</span> <span>Accademia d’Arte di Leopoli</span>', '<span>Magistrale in Design,</span> <span>LNAM, Leopoli</span>'),
     ('<p class="title">Processing, failed, timeout.</p>', '<p class="title">In corso, errore, timeout.</p>'),
   ],
   svg=['In corso', 'Riuscito', 'Errore', 'Timeout', 'sfondo', 'superficie', 'testo', 'accento'],
   chips=['Chiaro', 'Scuro', 'Contrasto 130%', 'Scuro, contrasto 160%']),
}

SVG_EN = ['Processing', 'Success', 'Failed', 'Timeout', 'bg', 'surface', 'text', 'accent']
CHIP_EN = ['Light', 'Dark', 'HC 130%', 'Dark HC 160%']

def everywhere(s, lang):
  t = T[lang]
  for a, b in t.get('extra_all', []): s = _r(s, a, b, 'x:' + a[:24])
  s = _r(s, t['ok'][0], t['ok'][1], 'ok')
  if t['ts']: s = _r(s, t['ts'][0], t['ts'][1], 'ts')
  # the same closing CTA on every page – home and cases
  s = _r(s, t['reply'], '', 'reply')
  s = _r(s, t['write'] + '</h2>', '</h2>', 'write')
  s = _r(s, r'(<p class="foot-status"><i aria-hidden="true"></i>)[^<]*</p>', r'\g<1>' + t['cta'][0] + '</p>', 'cta-label', regex=True)
  s = _r(s, r'(<h2 class="h64 foot-h">)[^<]*</h2>', r'\g<1>' + t['cta'][1] + '</h2>', 'cta-h', regex=True)
  s = _r(s, r'<p class="foot-now".*?</p>\s*', '', 'foot-now', regex=True)
  return s

def reorder(s):
  # Selected work right after the hero; About and the publications move below Focus
  m = re.search(r'\n<section[^>]*class="about wrap"[^>]*>.*?</section>\n', s, re.S)
  if not m: return s
  about = m.group(0); s = s[:m.start()] + '\n' + s[m.end():]
  k = re.search(r'</section>\n(?=\n?<section[^>]*class="proof wrap")', s)
  if not k: return s
  return s[:k.end()] + about.lstrip('\n') + s[k.end():]

# Variant B (Nov 2026): the publications move out of About and sit after Track record,
# so About + the numbers read as one thought and publications lead into the testimonials.
# Live since 17 Nov 2026.
PUBS_AFTER = True

# Nov 2026: About and Track record become one section — the bio and the numbers behind it
# are the same thought, and the heading names the trajectory that spans both.
ABOUT_H = {
  'en': 'From my own business to digital products',
  'ua': 'Від власного бізнесу до цифрових продуктів',
  'it': 'Dalla mia attività ai prodotti digitali',
}

def merge_record(s, lang):
  m = re.search(r'\n?<section[^>]*id="record".*?</section>\n?', s, re.S)
  if not m: return s
  rec = m.group(0); s = s[:m.start()] + s[m.end():]
  # keep the counters and the community band, drop the heading the section no longer needs
  body = re.search(r'</h2>\s*(.*?)\s*</div>\s*</div>\s*</section>', rec, re.S)
  if not body: return s
  body = body.group(1)
  a = re.search(r'<section[^>]*id="about".*?</section>', s, re.S)
  if not a: return s
  sec = a.group(0)
  # the counters keep their own .proof wrapper — putting that class on the section itself
  # leaked the Track record type and borders onto the facts grid
  body = '<div class="proof">' + body + '</div>'
  sec = sec.replace('aria-labelledby="about-h"', 'aria-labelledby="about-h2"')
  sec = re.sub(r'<p class="h64 statement reveal">[^<]*</p>',
               f'<h2 class="h64 statement reveal" id="about-h2">{ABOUT_H[lang]}</h2>', sec, count=1)
  sec = re.sub(r'(\s*)</div>\s*</div>\s*</section>$', r'\n' + body.replace('\\', '\\\\') + r'\n    </div>\n  </div>\n</section>', sec, count=1)
  return s[:a.start()] + sec + s[a.end():]

# The band's call to action — new copy, awaiting Nina's wording.
CLUB_CTA = {'en': 'To the club', 'ua': 'До клубу', 'it': 'Al club'}
# both halves of the band break into two lines, like the counters above it
CLUB_BRK = {
  'en': {'Founder of Product Design Club': 'Founder of|Product Design Club',
         'community members': 'community|members'},
  'ua': {'Засновниця Product Design Club': 'Засновниця|Product Design Club',
         'учасників спільноти': 'учасників|спільноти'},
  'it': {'Fondatrice di Product Design Club': 'Fondatrice di|Product Design Club',
         'membri della community': 'membri della|community'},
}

# Working title for the publications section — awaiting Nina's wording.
PUBS_H = {
  'en': 'On interfaces, AI and portfolios',
  'ua': 'Про інтерфейси, AI і портфоліо',
  'it': 'Su interfacce, AI e portfolio',
}

# Every item title breaks into two lines at a point chosen for sense, so the list has one
# pattern instead of each title wrapping wherever it runs out of room. Desktop only —
# narrower columns wrap these on their own.
PUBS_BRK = {
  'en': {
    'Why a beautiful interface doesn’t relieve user tension':
      'Why a beautiful interface|doesn’t relieve user tension',
    'I tested GitHub Integration in Figma Make: the AI read the repository but invented a new designer':
      'I tested GitHub Integration in Figma Make:|the AI read the repository but invented a new designer',
    'How to improve a design portfolio – real reviews':
      'How to improve a design portfolio|– real reviews'},
  'ua': {
    'Чому красивий інтерфейс не знімає напругу користувача':
      'Чому красивий інтерфейс|не знімає напругу користувача',
    'Тестувала GitHub Integration у Figma Make: AI прочитав репозиторій, але вигадав нового дизайнера':
      'Тестувала GitHub Integration у Figma Make:|AI прочитав репозиторій, але вигадав нового дизайнера',
    'Як покращити портфоліо дизайнера – розбір реальних робіт':
      'Як покращити портфоліо дизайнера|– розбір реальних робіт'},
  'it': {
    'Perché un’interfaccia bella non toglie la tensione all’utente':
      'Perché un’interfaccia bella|non toglie la tensione all’utente',
    'Ho provato la GitHub Integration in Figma Make: l’AI ha letto il repository ma ha inventato un nuovo designer':
      'Ho provato la GitHub Integration in Figma Make:|l’AI ha letto il repository ma ha inventato un nuovo designer',
    'Come migliorare un portfolio di design – analisi di lavori reali':
      'Come migliorare un portfolio di design|– analisi di lavori reali'},
}

def break_pub_titles(pubs, lang):
  def one(m):
    head, title, tail = m.group(1), m.group(2), m.group(3)
    plain = html_mod.unescape(title)
    br = PUBS_BRK[lang].get(plain)
    if not br: return m.group(0)
    a, _, b = br.partition('|')
    return head + html_mod.escape(a, quote=False) + ' <br class="wbr">' + html_mod.escape(b, quote=False) + tail
  return re.sub(r'(class="pub-t"[^>]*>)([^<]+)(</(?:span|a)>)', one, pubs)

def move_pubs(s, lang):
  if not PUBS_AFTER: return s
  m = re.search(r'\s*<div class="pubs reveal" data-notr(?:="")?>.*?</ol></div>', s, re.S)
  if not m: return s
  pubs = m.group(0).strip(); s = s[:m.start()] + s[m.end():]
  # anchored on About, which now carries the counters too (see merge_record)
  # the Italian pass re-serialises the markup without the trailing newline, so it is optional
  k = re.search(r'<section[^>]*id="about".*?</section>\n?', s, re.S)
  if not k: return s
  lab = ''
  if True:
    # the block's own key moves into the label column, like About
    kk = re.search(r'<span class="pubs-k">([^<]*)</span>', pubs)
    if kk:
      lab = kk.group(1)
      pubs = pubs[:kk.start()] + pubs[kk.end():]
  pubs = break_pub_titles(pubs, lang)
  # label, title and the link to DOU share one row, the same head the case section uses
  link = ''
  hh = re.search(r'<div class="pubs-h">(.*?)</div>', pubs, re.S)
  if hh:
    link = hh.group(1)
    pubs = pubs[:hh.start()] + pubs[hh.end():]
  # the section needs a heading of its own: the key in the label column is not one,
  # which left this the only section on the page without a title
  sec = ('\n<section class="pubs-sec wrap" id="pubs" aria-labelledby="pubs-h2">\n'
         '  <div class="work-head">'
         '<span class="label">' + lab + '</span>'
         f'<h2 class="h64" id="pubs-h2">{PUBS_H[lang]}</h2>'
         + link + '</div>\n  ' + pubs + '\n</section>\n')
  return s[:k.end()] + sec + s[k.end():]

def home(s, lang):
  t = T[lang]
  s = reorder(s)
  for a, b in t['extra']: s = _r(s, a, b, 'x:' + a[:24])
  # hero: one paragraph instead of lead + sub
  s = _r(s, r'(<p class="lead">)([^<]*?)\.?</p>\s*<p class="sub">([^<]*)</p>', r'\1\2. \3</p>', 'lead', regex=True, count=1)
  s = _r(s, r'<p class="radar-key">[^<]*</p>\s*', '', 'radar-key', regex=True)
  s = _r(s, '<span class="body">', '<span class="body" hidden>', 'hero-body')
  s = _r(s, r'(<p class="h64 statement reveal">).*?</p>', r'\g<1>' + t['statement'] + '</p>', 'statement', regex=True, count=1)
  s = _r(s, t['comments'], '', 'comments')
  s = _r(s, t['stream'][0], t['stream'][1], 'stream')
  s = _r(s, r'<span class="label">' + t['label'][0] + r'</span>(\s*<h2 class="h64" id="work-h">)', '<span class="label">' + t['label'][1] + r'</span>\1', 'label', regex=True)
  if 'svg' in t:
    for a, b in zip(SVG_EN, t['svg']): s = _r(s, r'(<text x="\d+(?:\.\d+)?" y="[\d.]+">)' + re.escape(a) + '</text>', r'\g<1>' + b + '</text>', 'svg:' + a, regex=True)
    for a, b in zip(CHIP_EN, t['chips']): s = _r(s, r'(data-hit="\d">)' + re.escape(a) + '</li>', r'\g<1>' + b + '</li>', 'chip:' + a, regex=True)
  s = _r(s, 'class="h64" id="focus-h"', 'class="h64 sr-only" id="focus-h"', 'focus-h')
  s = _r(s, r'(id="record-h">).*?</h2>', r'\g<1>' + t['record'] + '</h2>', 'record', regex=True, count=1)
  s = _r(s, t['tlink'][0], t['tlink'][1], 'tlink')
  # second testimonial: same «read more» clamp as the first one
  def clamp(m):
    tag, inner = m.group(1), m.group(2)
    tag = tag.replace('<blockquote', '<blockquote class="t-clamp" id="t-vd"', 1)
    btn = (f'<button type="button" class="t-toggle tlink" aria-expanded="false" aria-controls="t-vd" '
           f'data-more="{t["more"][0]}" data-less="{t["more"][1]}" hidden>{t["more"][0]}</button>')
    return f'{tag}<div class="t-body">{inner}</div></blockquote>\n      {btn}'
  s = _r(s, r'(<blockquote(?![^>]*t-clamp)[^>]*cite="https://www\.linkedin\.com/in/nina-voytovych/details/recommendations/"[^>]*>)(.*?)</blockquote>', clamp, 'clamp', regex=True, count=1)
  return s


# --- round 4–7: header (all pages) and first screen (home) ---
def _lead(lang):
  """The hero line is two sentences; the break between them shows only on a wide screen,
  so it lives here and not in the text the editor writes."""
  return _T(lang, 'hero', 'lead_1') + '<br class="lead-br"> ' + _T(lang, 'hero', 'lead_2')

def _T(lang, group, key):
  """A user-editable string from the content file of that language."""
  import json, os
  d = os.path.dirname(os.path.abspath(__file__))
  return json.load(open(os.path.join(d, 'content', lang + '.json'), encoding='utf-8'))['text'][group][key]

H = {
 'en': dict(cv=_T('en', 'ui', 'cv'), cvlabel=_T('en', 'ui', 'cvlabel'), lang='Language: ', code='EN', cta=_T('en', 'ui', 'cta'), view=_T('en', 'ui', 'view'), open=_T('en', 'ui', 'open'),
   lead=_lead('en'), mob=[]),
 'ua': dict(cv=_T('uk', 'ui', 'cv'), cvlabel=_T('uk', 'ui', 'cvlabel'), lang='Мова: ', code='UA', cta=_T('uk', 'ui', 'cta'), view=_T('uk', 'ui', 'view'), open=_T('uk', 'ui', 'open'),
   lead=_lead('uk'),
   mob=[(' · Mobile · ', ' · Мобільний · '), (' · Web · ', ' · Веб · ')]),
 'it': dict(cv=_T('it', 'ui', 'cv'), cvlabel=_T('it', 'ui', 'cvlabel'), lang='Lingua: ', code='IT', cta=_T('it', 'ui', 'cta'), view=_T('it', 'ui', 'view'), open=_T('it', 'ui', 'open'),
   lead=_lead('it'), mob=[]),
}
LANG_NAMES = [('en', 'English'), ('uk', 'Українська'), ('it', 'Italiano')]

# The published CV PDF still carries the old email and the github.io URL,
# so its links are off the site until it is re-exported. Set True to bring them back.
SHOW_CV = True

def header(s, lang, home):
  h = H[lang]
  m = re.search(r'(<nav[^>]*class="nav-pill"[^>]*>)(<a class="wordmark"[^>]*>[^<]*</a>)(<span class="nav-links">.*?</span>)<span class="nav-end">(.*?)</span>(?=<button)', s, flags=re.S)
  HITS['hdr'] = HITS.get('hdr', 0) + (1 if m else 0)
  if not m: return s
  nav_open, wordmark, links, end = m.groups()
  cvm = re.search(r'href="([^"]*assets/cv/Nina_Voytovych_CV_Product_Designer_(?:EN|UA|IT)\.pdf)"', s)
  cv_href = cvm.group(1) if cvm else '#'
  items = ''
  for code, name in LANG_NAMES:
    a = re.search(r'<a[^>]*hreflang="' + code + r'"[^>]*>', end)
    hm = re.search(r'href="([^"]*)"', a.group(0)) if a else None
    cur = ' aria-current="true"' if (a and 'aria-current' in a.group(0)) else ''
    if hm:
      items += f'<li><a hreflang="{code}" lang="{code}"{cur} href="{hm.group(1)}">{name}</a></li>'
    else:
      # the language already shown: not a link, so it no longer points at an #top
      # anchor that only the home page has
      items += f'<li><span class="lang-cur" lang="{code}" aria-current="true">{name}</span></li>'
  # the CV button offers all three language files, so a reader on one language
  # page can still take the CV in another
  cv_base, cv_file = cv_href.rsplit('/', 1)
  cv_items = ''
  for code in ('EN', 'UA', 'IT'):
    fn = 'Nina_Voytovych_CV_Product_Designer_%s.pdf' % code
    cur_attr = ' aria-current="true"' if fn == cv_file else ''
    cv_items += ('<li><a href="%s/%s" download%s><span>%s</span>'
                 '<svg class="ico-dl" viewBox="0 0 16 16" aria-hidden="true">'
                 '<path d="M8 2v8M4.5 6.5 8 10l3.5-3.5M2.5 13h11"/></svg></a></li>'
                 % (cv_base, fn, cur_attr, code))
  dl_ico = ('<svg class="ico-dl" viewBox="0 0 16 16" aria-hidden="true">'
            '<path d="M8 2v8M4.5 6.5 8 10l3.5-3.5M2.5 13h11"/></svg>')
  cv = ('<div class="cv-dd"><button type="button" class="nav-cv cv-btn" aria-haspopup="true"'
        ' aria-expanded="false" aria-controls="cv-menu" aria-label="%s">CV%s</button>'
        '<ul class="lang-menu cv-menu" id="cv-menu" role="list" hidden>%s</ul></div>'
        % (h['cv'], dl_ico, cv_items)) if SHOW_CV else ''
  dd = (f'<div class="lang-dd"><button type="button" class="lang-btn" aria-haspopup="true" aria-expanded="false" aria-controls="lang-menu">'
        f'<span class="sr-only">{h["lang"]}</span>{h["code"]}<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 6 8 10.5 12.5 6"/></svg></button>'
        f'<ul class="lang-menu" id="lang-menu" role="list" hidden>{items}</ul></div>')
  cta = f'<a class="btn nav-cta" href="#contact"{" data-nav=\"contact\"" if home else ""} data-modal="contact">{h["cta"]}</a>'
  pill = f'{nav_open}{links}{wordmark}<span class="nav-end">{cv}{dd}{cta}</span>'
  return s[:m.start()] + pill + s[m.end():]

def first_screen(s, lang):
  h = H[lang]
  # the 3D button stays in the filter row, where it reads as one control with the domains
  m = re.search(r'<button[^>]*class="rf-3d"[^>]*>.*?</button>', s, flags=re.S)
  HITS['view-tg'] = HITS.get('view-tg', 0) + (1 if m else 0)
  if m:
    btn = re.sub(r'<span class="s">[^<]*</span>', '<span class="s">' + h['open'] + '</span>', m.group(0), count=1)
    s = s[:m.start()] + btn + s[m.end():]
  s = _r(s, r'(<p class="lead">)[^<]*(</p>)', r'\g<1>' + h['lead'] + r'\2', 'lead2', regex=True, count=1)
  s = _r(s, r'\s*<div class="hero-cta">.*?</div>', '', 'hero-cta', regex=True, count=1)
  s = _r(s, r'(<span class="title">)(?=[^<]*</span>\s*<span class="body")', r'\g<1><i class="cdot" aria-hidden="true"></i>', 'cdot', regex=True, count=1)
  for a, b in h['mob']:
    s = _r(s, r'(data-meta="[^"]*)' + re.escape(a), r'\g<1>' + b, 'mob', regex=True)
    s = _r(s, r'(<span class="meta">[^<]*)' + re.escape(a), r'\g<1>' + b, 'mob', regex=True)
  return s


# --- track record: five rows, number first, ascending; the last (community) row is lime ---
BOT = 'https://t.me/productdesignclub_bot'  # Product Design Club bot (from Nina's Notion portfolio page)
REC = {
 'en': dict(st='Designing, connecting, sharing knowledge', rows=[
   ('5','mobile apps','FinTech, HealthTech, CivicTech, Outdoor'),
   ('10','years running my own brand','N.I.N.A.Design, 2013⁠–⁠2024'),
   ('32','commercial websites','From first concepts to developer handoff'),
   ('100+','hours of mentoring','8 designers, one-to-one'),
   ('800+','community members','Founder of Product Design Club')]),
 'ua': dict(st='Проєктую, об’єдную, ділюся знаннями', rows=[
   ('5','мобільних застосунків','FinTech, HealthTech, CivicTech, Outdoor'),
   ('10','років власного бренду','N.I.N.A.Design, 2013⁠–⁠2024'),
   ('32','комерційні сайти','Від концептів до розробки'),
   ('100+','годин менторства','8 дизайнерів, індивідуально'),
   ('800+','учасників спільноти','Засновниця Product Design Club')]),
 'it': dict(st='Progetto, unisco, condivido conoscenze', rows=[
   ('5','app mobile','FinTech, HealthTech, CivicTech, Outdoor'),
   ('10','anni del mio brand','N.I.N.A.Design, 2013⁠–⁠2024'),
   ('32','siti commerciali','Dai primi concept all’handoff'),
   ('100+','ore di mentoring','8 designer, uno a uno'),
   ('800+','membri della community','Fondatrice di Product Design Club')]),
}
def record(s, lang):
  r = REC[lang]
  s = _r(s, r'(<h2 class="h64 reveal" id="record-h">)[^<]*(</h2>)', r'\g<1>' + r['st'] + r'\2', 'rec-h', regex=True, count=1)
  # Live since 17 Nov 2026: four numbers side by side, community lifted into its own band.
  mode = 'h'

  # One wrapping pattern per language: inside a language every title breaks the same way,
  # instead of each column wrapping wherever it happens to run out of room.
  # All three go to two lines: at 224 the Italian titles no longer all fit on one.
  # The break only applies to the four-column layout — below that the columns are wide enough.
  BRK = {
    'en': {'mobile apps': 'mobile|apps',
           'years running my own brand': 'years running|my own brand',
           'commercial websites': 'commercial|websites',
           'hours of mentoring': 'hours|of mentoring'},
    'ua': {'мобільних застосунків': 'мобільних|застосунків',
           'років власного бренду': 'років власного|бренду',
           'комерційні сайти': 'комерційні|сайти',
           'годин менторства': 'годин|менторства'},
    'it': {'app mobile': 'app|mobile',
           'anni del mio brand': 'anni del|mio brand',
           'siti commerciali': 'siti|commerciali',
           'ore di mentoring': 'ore di|mentoring'},
  }[lang]

  # The captions under the numbers also go to two lines, so the row reads as one block
  # rather than three stacked pairs and one single line.
  SUB_BRK = {
    'en': {'8 designers, one-to-one': '8 designers,|one-to-one'},
    'ua': {'8 дизайнерів, індивідуально': '8 дизайнерів,|індивідуально'},
    'it': {'8 designer, uno a uno': '8 designer,|uno a uno'},
  }[lang]

  def linked(text):
    # the arrow stays glued to the last word, so it never wraps onto a line of its own
    head, _, tail = text.rpartition(' ')
    tail = f'<span class="nw">{tail}<span class="arrow" aria-hidden="true">↗</span></span>'
    return f'<a href="{BOT}" target="_blank" rel="noopener">{head + " " if head else ""}{tail}</a>'

  rows = list(r['rows'])
  if mode == 'h':
    # the brand years lead, under the photo and in step with the heading's «from my own
    # business…»; a gap follows, then the three product numbers — the same column pattern
    # the facts grid above uses
    brand = next((i for i, x in enumerate(rows) if x[0] == '10'), None)
    if brand is not None:
      rows.insert(0, rows.pop(brand))
  club = rows.pop() if mode in ('split', 'h') else None
  lis = ''
  n = len(rows)
  for i, (num, what, sub) in enumerate(rows):
    last = club is None and i == n - 1
    if last and BOT:
      sub = linked(sub)
    if mode == 'h':
      # the space stays in the markup, so the words don't glue together where the break is hidden
      what = BRK.get(what, what).replace('|', ' <br class="wbr">')
      sub = SUB_BRK.get(sub, sub).replace('|', ' <br class="wbr">')
    lis += f'<li class="reveal{" hi" if last else ""}"><span class="num">{num}</span><p class="what">{what}</p><p class="sub">{sub}</p></li>\n'
  cls = 'rows cols4' if mode == 'h' else 'rows'
  block = '<ul class="' + cls + '">\n' + lis + '</ul>'
  if club:
    num, what, sub = club
    # the band leads with the club, not with the figure: the name first, the number on the
    # third column like the counters above it, the link alone in the fifth
    # no whitespace before the band: a text node here renders as a line box,
    # which is what kept it off the rule above
    brk = lambda t: CLUB_BRK[lang].get(t, t).replace('|', ' <br class="wbr">')
    sub, what = brk(sub), brk(what)
    cta = CLUB_CTA[lang]
    link = (f'<a class="club-cta tlink" href="{BOT}" target="_blank" rel="noopener">{cta}'
            f'<span class="arrow" aria-hidden="true">↗</span></a>') if BOT else ''
    block += (f'<div class="club reveal"><p class="club-lead">{sub}</p>'
              f'<p class="club-stat"><span class="num">{num}</span></p>'
              f'<p class="club-what"><span class="what">{what}</span></p>{link}</div>')
  s = _r(s, r'<ul>\s*<li class="reveal"><p class="h40">.*?</ul>', block, 'rec-rows', regex=True, count=1)
  return s

def focus_live(s, lang):
  # Focus round 2 (Nov 2026): living scenes instead of the small schemes; markup from focus3, engine in focus.js
  s = FOCUS3.apply(s, lang)
  s, n = re.subn(r'(<section(?=[^>]*id="focus")[^>]*class=")focus"', r'\1focus fz3"', s, count=1)
  assert n == 1
  return s

# ── No one- or two-character word is left at the end of a line ──────────
# A short preposition or number hanging at a line end is the one thing Nina
# checks first in Ukrainian text, and the same rule reads fine in English and
# Italian. The space after such a word becomes a no-break space, with a cap on
# the chain so a run of short words ("so it was a") cannot grow into a block
# too wide to wrap.
NB_PUNCT = '\u00ab\u00bb"\u201e\u201c\u201d\'()[]{}\u2018\u2019\u2039\u203a'
NB_RUN = 14   # characters of short words that may be tied into one group

NB_UNITS = set('%\u00b0\u20ac$\u20b4\u2030')

NB_TAIL = NB_PUNCT + ',.;:!?\u2026'

def _nb_short(w):
  w = w.strip(NB_PUNCT).rstrip(NB_TAIL)
  if not w or len(w) > 2: return False
  return all(c.isalnum() for c in w) or all(c in NB_UNITS for c in w)

def _nb_text(t):
  if not t.strip(): return t
  parts = re.split(r'(\s+)', t)
  out = []
  run = 0                      # short words already tied to the word that follows
  for i, part in enumerate(parts):
    if i % 2 == 0:
      out.append(part); continue
    prev = parts[i - 1]
    nxt = parts[i + 1] if i + 1 < len(parts) else ''
    # the short word hangs before the gap, or a unit hangs after a figure («6–8 px»)
    bind = _nb_short(prev) or (prev[-1:].isdigit() and _nb_short(nxt))
    if nxt.strip() and bind and run + len(prev) + 1 <= NB_RUN:
      out.append('\u00a0'); run += len(prev) + 1
    else:
      out.append(part); run = 0
  return ''.join(out)

def nbsp(s):
  parts = re.split(r'(<script[\s\S]*?</script>|<style[\s\S]*?</style>|<title[\s\S]*?</title>|<[^>]*>)', s)
  for i in range(0, len(parts), 2):
    parts[i] = _nb_text(parts[i])
  return ''.join(parts)

def apply(rel, s, lang):
  s = everywhere(s, lang)
  if rel == 'index.html': s = home(s, lang); s = first_screen(s, lang); s = record(s, lang); s = merge_record(s, lang); s = move_pubs(s, lang); s = focus_live(s, lang)
  s = header(s, lang, rel == 'index.html')
  s = srcset(rel, s, lang)
  s = proto_srcset(rel, s)
  s = chart_role(s)
  s = metric_len(s)
  s = nbsp(s)
  return s

def report(lang):
  need = ['rec-h', 'rec-rows', 'hdr', 'view-tg', 'lead2', 'hero-cta', 'cdot', 'lead', 'radar-key', 'hero-body', 'statement', 'comments', 'stream', 'label', 'focus-h', 'record', 'tlink', 'reply', 'write', 'foot-now', 'clamp', 'ok', 'cta-label', 'cta-h']
  if T[lang]['ts']: need.append('ts')
  need += [k for k in HITS if k.startswith(('x:', 'svg:', 'chip:'))]
  miss = [k for k in need if not HITS.get(k)]
  print('port', lang, 'MISSING:' if miss else 'all hit', miss or '')
