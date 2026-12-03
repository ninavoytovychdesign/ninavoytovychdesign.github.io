import json, re, os, html
from bs4 import BeautifulSoup
from PIL import Image

def _site_root(parent):
  """In the repository the pages sit beside build/; on the work machine they sit in site/."""
  return parent if os.path.exists(os.path.join(parent, 'assets/css/site.css')) else os.path.join(parent, 'site')
HERE = os.path.dirname(os.path.abspath(__file__))
# Where the generator writes and where it looks for its own files. Both can be set from
# the environment, so the build runs the same on this machine and in CI.
SITE = os.environ.get('SITE_OUT') or _site_root(os.path.dirname(HERE))
COVERS = os.environ.get('SITE_COVERS') or os.path.join(os.path.dirname(HERE), 'covers')
import hashlib as _h
VER = _h.md5(b''.join(open(f'{SITE}/assets/{x}','rb').read() for x in ('css/site.css','css/case-blocks.css','js/site.js','js/radar3d.js','js/polish.js','js/focus.js'))).hexdigest()[:8]
import sys; sys.path.insert(0, HERE)
import ua as U
LANG = os.environ.get('SITE_LANG', 'en'); UA = LANG == 'ua'; IT = LANG == 'it'
AP = '../' if (UA or IT) else ''
OUT = SITE + ('/ua' if UA else '/it' if IT else '')
RLANG = 'ua' if UA else 'it' if IT else 'en'   # language key for the 3D map data
QLANG = 'uk' if UA else 'en'   # the testimonials carry lang; the Italian build keeps en, as the site does
CUR_REL = 'index.html'
def _load_cases(lang):
  """One file per case, so each can be edited on its own. meta, nums and in_short are
  stored as objects with named fields; here they go back to the pairs the builder wants."""
  pairs = {'meta': ('label', 'value'), 'nums': ('value', 'caption'), 'in_short': ('label', 'text')}
  out = {}
  d = os.path.join(HERE, 'cases', lang)
  for fn in sorted(os.listdir(d)):
    if not fn.endswith('.json'): continue
    c = json.load(open(os.path.join(d, fn), encoding='utf-8'))
    for f, (a, b) in pairs.items():
      c[f] = [[r[a], r[b]] for r in c.get(f, [])]
    out[c.get('slug') or fn[:-5]] = c
  return out

cases = _load_cases('uk' if UA else 'en')
E = html.escape
import it_tr
import port as PORT
IT_TR = it_tr.translate_html

# The cases under NDA live in nda.py, which is not in the repository. Without it the
# generator builds the public site and leaves those pages out.
try:
  import nda as NDA
except ImportError:
  class NDA:
    P, P_SLUGS, TR, NO_COVER = [], [], [], set()
    VIEW_ID = {}
    TEMPLATE_NEXT = 'open-kharkiv'
    PAGE_PATH = ''
    COVER = COVER_SRC = NEXT = TYPE_YEAR = IN_SHORT = P_UA = NAME_UA = IN_SHORT_UA = {}
    page = None

# Covers for the cases that are not on the home page: converted once from the originals.
# The webp files live in the repository, so this runs only when the originals are at hand.
for slug, src in NDA.COVER_SRC.items():
  if os.path.exists(os.path.join(COVERS, src)):
    Image.open(os.path.join(COVERS, src)).convert('RGB').save(f'{SITE}/assets/covers/{slug}.webp','WEBP',quality=86,method=5)

# cover file, size, light background
COVER = {
  'lunora':('lunora.webp',1980,1236,True), 'ulovo':('ulovo.webp',1980,1236,True),
  'open-kharkiv':('open-kharkiv.webp',1980,1236,True), 'tripstone':('tripstone-wide.webp',2688,1168,True),
  'gora':('gora.webp',1320,824,True), 'asvida':('asvida.webp',1320,824,True),
  'numa':('numa.webp',1980,1236,True), 'nova-poshta':('nova-poshta-wide.webp',2688,1168,True),
}
P = NDA.P + [
 dict(slug='nova-poshta', name='Nova Poshta', service='UX research', industry='Real client · Projector course',
      desc='UX research for the business account and a hi-fi prototype of two scenarios, tested with 5 people. I led a team of 4 designers.'),
 dict(slug='asvida', name='ODA', service='Website', industry='Civic · NGO · 2026',
      desc='Website of an open data NGO: audit, structure, the full design and a system of styles and components for Webflow.'),
 dict(slug='tripstone', name='TripStone', service='UX audit and fixes', industry='Travel · AI · 2026',
      desc='An AI travel planner: discovery with Amplitude, competitors and an accessibility pass, then the unlock flow and trip settings.'),
 dict(slug='open-kharkiv', name='Open Kharkiv', service='App redesign', industry='CivicTech · 2025–2026',
      desc='Kharkiv’s city app, redesigned with one other designer. Four colour modes on one token set, text holds up at 160%.'),
 dict(slug='numa', name='Numa', service='iOS app', industry='HealthTech · 2026',
      desc='A family health app: a daily plan, health records and a letter to the doctor in one tap. In development.'),
 dict(slug='lunora', name='Lunora', service='Mobile app', industry='FinTech · 2025',
      desc='Subscription payments built around processing, failed and timeout states, refined after four usability tests.'),
 dict(slug='gora', name='GORA', service='Website and booking', industry='Hospitality · 2026',
      desc='A website with booking for forest cabins in West Virginia, from home page to booking flow. Live at gorastay.com.'),
 dict(slug='ulovo', name='Ulovo', service='iOS app', industry='Outdoor · 2026',
      desc='Bite forecast for anglers: activity by the hour, weather and moon. 12 flows and 86 screens, in development.'),
]
if UA:
  U.P_UA.update(NDA.P_UA); U.NAME_UA.update(NDA.NAME_UA); U.IN_SHORT_UA.update(NDA.IN_SHORT_UA)
  U.TR = list(NDA.TR) + U.TR
  for p in P:
    s, i, d = U.P_UA[p['slug']]; p['service'], p['industry'], p['desc'] = s, i, d
    p['name'] = U.NAME_UA.get(p['slug'], p['name'])
COVER.update(NDA.COVER)
BY = {p['slug']:p for p in P}
# Hidden for now: pages still build and open by direct link, but nothing on the site links to them
HIDDEN = {'ulovo'} | set(NDA.P_SLUGS)
VIS = [p for p in P if p['slug'] not in HIDDEN]
NEXT = dict(NDA.NEXT)
LABELS = {
 'lu-task':'Context','lu-research':'Research','lu-states':'States','lu-decisions':'Decisions','lu-trade':'Trade-offs','lu-metrics':'Metrics','lu-proto':'Prototype','lu-outro':'Outcome',
 'ul-task':'Context','ul-flows':'Structure','ul-decisions':'Decisions','ul-system':'System','ul-outro':'Outcome',
 'op-task':'Context','op-role':'Role','no-role':'Role','op-changes':'Changes','op-decisions':'Decisions','op-a11y':'Accessibility','op-new':'New','op-outro':'Outcome',
 'gr-task':'Context','gr-brief':'Brief','gr-decisions':'Decisions','gr-build':'Handoff','gr-v2':'Iteration 2','gr-outro':'Outcome',
 'n-task':'Context','n-research':'Research','n-ia':'Structure','n-decisions':'Decisions','n-system':'System','n-next':'Outcome',
 'no-task':'Context','no-research':'Research','no-decisions':'Decisions','no-next':'Outcome',
 'un-task':'Context','un-ia':'Structure','un-screens':'Decisions','un-more':'Mobile','un-system':'System','un-outro':'Outcome',
}
GENERIC_H2 = {'Key decisions','Takeaways','Context','What’s next'}
TYPE_YEAR = {
 'lunora':('Personal project','2025'), 'ulovo':('Freelance','2026'), 'open-kharkiv':('Team of 2','2025–2026'),
 'gora':('Client website','2026'), 'asvida':('Client website','2026'), 'numa':('Personal project','2026'),
 'nova-poshta':('Real client · Projector course','2024'),}
# In short: three lines built only from sentences already in each case
IN_SHORT = {
 'lunora':('Payment states – processing, error, timeout – most often leave people without an answer about their money.',
   'The full cycle on my own project: a survey, desk research, scenarios, states, a UI kit and four usability tests of the prototype.',
   'Processing now shows which step the payment is on. Timeout got its own state, separate from Failed. The first change came from usability tests; neither is retested yet.'),
 'ulovo':('An angler needs one answer: is it worth going today, and when exactly. The data for it is scattered – weather, wind, pressure, the Moon, twilight.',
   'The only designer: 12 flows and 86 screens and states. No brief and no tests with people – decisions rest on scenarios, iOS constraints and the weather API.',
   'Home answers “go or not, and when” before any scrolling, with none of the first version’s contradictions. The app is in development.'),
 'open-kharkiv':('The Kharkiv app already existed, but the design had aged: the branding had changed, and new city services had nowhere to go.',
   'Flows run in parallel, the two of us. Fully mine: the UI kit and styles, accessibility, sign-in, the Invincibility Points map, and the redesign of news, surveys and the card application.',
   'The first MVP in the new design went live in a month and a half, followed by 10 months of work on the app. Four colour modes, text up to 160%. I don’t have usage data.'),
 'gora':('The client wanted to sell not a night’s stay but a state of mind – and at the start there were no names, photos or texts.',
   'Home page, cabin catalogue, cabin page and booking, plus the page structure, styles and components for the Webflow build.',
   'Live at gorastay.com since July 2026, with booking through Lodgify. A new cabin is a new block and page from the same template.'),
 'numa':('Every day a mom keeps several kids’ medications and appointments in her head – and at the doctor’s has to find the right test result in a minute.',
   'A survey of 37 people, 6 in-depth interviews, usability tests of the first version and 78 screens in 9 scenarios.',
   'After tests the password is gone. Consent is a separate step because the data is medical and about children. At the doctor’s, the record goes out as a PDF or a letter from one screen. In development.'),
 'nova-poshta':('The account had two versions, and there wasn’t enough user knowledge to decide what to move into the new one first.',
   'I led a team of 4 designers through four weeks of Double Diamond: split the work, ran the in-depth interviews and user tests, presented the results.',
   'A hi-fi prototype of two scenarios tested with 5 people, and a list of old-version features worth moving first.'),
}
TYPE_YEAR.update(NDA.TYPE_YEAR)

IN_SHORT.update(NDA.IN_SHORT)

if UA:
  GENERIC_H2 = U.GENERIC_H2_UA
  IN_SHORT = U.IN_SHORT_UA
  TYPE_YEAR = {k: (U.TYPE_UA.get(t, t), y) for k, (t, y) in TYPE_YEAR.items()}

def in_short(slug, nums=''):
  """Problem / What I did / Result, as the case file states them."""
  rows = cases[slug]['in_short'] if slug in cases else [[k, v] for k, v in zip(('Problem','What I did','Result'), IN_SHORT[slug])]
  items = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
  return f'<dl class="in-short">{items}</dl>' + nums
# Contact address: deliberately not in this file. On the work machine it sits in
# build/.site-email; the automatic build gets it from the SITE_EMAIL variable.
def _contact():
  v = os.environ.get('SITE_EMAIL', '').strip()
  p = os.path.join(HERE, '.site-email')
  if not v and os.path.exists(p): v = open(p, encoding='utf-8').read().strip()
  if not v: raise SystemExit('no contact address: set SITE_EMAIL or create build/.site-email')
  return v

EMAIL = _contact()
CV = AP + 'assets/cv/Nina_Voytovych_CV_Product_Designer_%s.pdf' % (LANG or 'en').upper()

def lang_href(root, to):
  # the same page in another language: en lives at the site root, ua and it in subfolders
  base = f'{root}../' if (UA or IT) else root
  return f'{base}{CUR_REL}' if to == 'en' else f'{base}{to}/{CUR_REL}'
def alt_href(root):
  return lang_href(root, 'en' if (UA or IT) else 'ua')

DOMAIN = 'ninavoytovych.com'   # custom domain, e.g. 'ninavoytovych.design' – empty = github.io
SITE_URL = f'https://{DOMAIN}/' if DOMAIN else 'https://ninavoytovychdesign.github.io/'
HOSTS = ['ninavoytovychdesign.github.io'] + ([DOMAIN, 'www.' + DOMAIN] if DOMAIN else [])
# GoatCounter: the counter's code (the part before .goatcounter.com). Empty = no analytics.
GC_CODE = 'ninavoytovych'

def abs_url(lang):
  rel = '' if CUR_REL == 'index.html' else CUR_REL
  return SITE_URL + ('' if lang == 'en' else lang + '/') + rel
def alternates(root):
  cur = 'ua' if UA else 'it' if IT else 'en'
  links = [f'<link rel="canonical" href="{abs_url(cur)}">']
  links += [f'<link rel="alternate" hreflang="{h}" href="{abs_url(k)}">' for k, h in (('en', 'en'), ('ua', 'uk'), ('it', 'it'))]
  links.append(f'<link rel="alternate" hreflang="x-default" href="{abs_url("en")}">')
  return '\n'.join(links)

def analytics():
  # Counts only on the live site (github.io), not in previews; no cookies
  if not GC_CODE: return ''
  return ("<script>if(" + json.dumps(HOSTS) + ".indexOf(location.hostname)>-1){var s=document.createElement('script');"
          f"s.async=1;s.src='https://gc.zgo.at/count.js';s.dataset.goatcounter='https://{GC_CODE}.goatcounter.com/count';document.head.appendChild(s);}}</script>\n")

def head(title, desc, root, extra=''):
  return f'''<!DOCTYPE html>
<html lang="{'uk' if UA else 'it' if IT else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#F5F5F5">
<link rel="icon" href="{root}{AP}assets/icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{root}{AP}assets/icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{root}{AP}assets/icons/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{'Ніна Войтович' if UA else 'Nina Voytovych'}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE_URL}{'ua/' if UA else 'it/' if IT else ''}{'' if CUR_REL == 'index.html' else CUR_REL}">
<meta property="og:image" content="{SITE_URL}assets/og/og-{'ua' if UA else 'en'}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{'uk_UA' if UA else 'it_IT' if IT else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{root}{AP}assets/fonts/geologica-{"cyrillic" if UA else "latin"}-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}{AP}assets/fonts/inter-{"cyrillic" if UA else "latin"}-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{alternates(root)}
{extra}<script>document.documentElement.className+=' js';setTimeout(function(){{document.querySelectorAll('.reveal:not(.in)').forEach(function(e){{e.classList.add('in');}});}},3000);</script>
<link rel="stylesheet" href="{root}{AP}assets/css/site.css?v={VER}">
<script src="{root}{AP}assets/js/polish.js?v={VER}" defer></script>
<script src="{root}{AP}assets/js/focus.js?v={VER}" defer></script>
{analytics()}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="page-bg" aria-hidden="true"></div>
<div class="col-lines" aria-hidden="true"><div><span></span><span></span><span></span><span></span><span></span><span></span></div></div>
'''

def nav(root, current, home=False):
  links = [('Home', '#top' if home else f'{root}index.html', 'top'),
           ('Projects', '#work' if home else f'{root}index.html#work', 'work'),
           ('About', '#about' if home else f'{root}index.html#about', 'about'),
           ('Contact', '#contact', 'contact')]
  def a(l, h, k, cls):
    attrs = f' data-nav="{k}"' if home else ''
    if (home and k == 'top') or (not home and k == current): attrs += ' aria-current="page"' if not home else ' aria-current="true"'
    return f'<a{cls} href="{h}"{attrs}>{l}</a>'
  pill = f'<a class="wordmark" href="{links[0][1]}">Nina Voytovych</a>'
  pill += '<span class="nav-links">' + ''.join(a(*l, ' class="nav-link"') for l in links) + '</span>'
  other = alt_href(root)
  cur = 'ua' if UA else 'it' if IT else 'en'
  def la(k, h, t): return f'<a class="lang" hreflang="{h}" lang="{h}"' + (' aria-current="true"' if k == cur else f' href="{lang_href(root, k)}"') + f'>{t}</a>'
  langs = (f'<span class="nav-lang" role="group" aria-label="{"Мова" if UA else "Language"}">'
           + la('en', 'en', 'Eng') + la('ua', 'uk', 'Ua') + la('it', 'it', 'It') + '</span>')
  clock = f'<span class="nav-time" aria-label="{"Мій місцевий час" if UA else "My local time"}"><time class="t" data-tz="Europe/Rome"></time><span class="tz"></span></span>'
  pill += f'<span class="nav-end">{clock}{langs}</span>'
  sheet = ''.join(a(*l, '') for l in links)
  # the CV button lives in nav-end, which is hidden below 1024px, so the sheet
  # carries its own row with the three language files
  cv_dl = ('<svg class="ico-dl" viewBox="0 0 16 16" aria-hidden="true">'
           '<path d="M8 2v8M4.5 6.5 8 10l3.5-3.5M2.5 13h11"/></svg>')
  cv_row = ''.join(
    f'<a class="lang" href="{root}{AP}assets/cv/Nina_Voytovych_CV_Product_Designer_{c}.pdf" download'
    + f'>{c}{cv_dl}</a>'
    for c in ('EN', 'UA', 'IT'))
  cv_lbl = 'Резюме' if UA else 'CV'
  sheet += (f'<div class="sheet-extra sheet-cv"><span class="sheet-k">{cv_lbl}</span>'
            f'<span class="nav-lang" role="group" aria-label="{cv_lbl}">{cv_row}</span></div>')
  sheet += f'<div class="sheet-extra">{clock}{langs}</div>'
  return f'''<header class="nav-bar">
  <nav class="nav-pill" aria-label="Main">{pill}<button class="nav-menu-btn" type="button" aria-expanded="false" aria-controls="nav-sheet">Menu</button></nav>
  <nav class="nav-sheet" id="nav-sheet" aria-label="Menu">{sheet}</nav>
</header>
'''

JF_CONTACT = '263072045940049'
JF_TESTI = '263071288449061'

def modals():
  L = (lambda en, ua: ua if UA else en)
  close = L('Close', 'Закрити')
  x = f'<button type="button" class="md-x" data-close aria-label="{close}"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 3l10 10M13 3L3 13" stroke="currentColor" stroke-width="1.5"/></svg></button>'
  hp = '<div class="md-hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>'
  def fld(id_, label, ctrl, hint=''):
    h = f'<span class="md-hint">{hint}</span>' if hint else ''
    return f'<div class="md-f"><label for="{id_}">{label}{h}</label>{ctrl}<span class="md-err" id="{id_}-e" aria-live="polite"></span></div>'
  fail = L('Couldn’t send. Please write to me directly at', 'Не вдалося надіслати. Напишіть мені напряму на')
  contact = f"""<dialog class="md" id="md-contact" aria-labelledby="md-contact-h">
  <form class="md-box" data-jf="{JF_CONTACT}" data-kind="contact" novalidate>
    {x}
    <div class="md-body">
      <span class="label">{L('Contact', 'Контакт')}</span>
      <h2 class="md-h" id="md-contact-h">{L('Write to me', 'Напишіть мені')}</h2>
      <p class="md-sub">{L('It goes straight to my inbox, and I’ll reply from there.', 'Лист прийде мені на пошту, відповім звідти.')}</p>
      {fld('c-name', L('Name', 'Ім’я'), '<input id="c-name" name="q2_textbox0" type="text" autocomplete="name" required aria-describedby="c-name-e">')}
      {fld('c-mail', L('Email', 'Пошта'), '<input id="c-mail" name="q3_email1" type="email" autocomplete="email" required aria-describedby="c-mail-e">')}
      {fld('c-msg', L('Message', 'Повідомлення'), '<textarea id="c-msg" name="q4_textarea2" rows="5" required aria-describedby="c-msg-e" placeholder="' + L('About the project, the role or just hello', 'Про проєкт, роль або просто привіт') + '"></textarea>')}
      {hp}
      <p class="md-fail" hidden>{fail} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <button type="submit" class="btn md-send"><span class="md-l">{L('Send', 'Надіслати')}</span><span class="md-busy">{L('Sending…', 'Надсилаю…')}</span></button>
    </div>
    <div class="md-done" hidden tabindex="-1">
      <span class="md-tick" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2"/></svg></span>
      <h2 class="md-h">{L('Thank you!', 'Дякую!')}</h2>
      <p class="md-sub">{L('Your message is in my inbox. I’ll reply by email.', 'Лист уже в мене на пошті. Відповім вам на email.')}</p>
      <button type="button" class="btn btn--ink" data-close>{close}</button>
    </div>
  </form>
</dialog>"""
  testi = f"""<dialog class="md" id="md-testimonial" aria-labelledby="md-testi-h">
  <form class="md-box" data-jf="{JF_TESTI}" data-kind="testimonial" novalidate>
    {x}
    <div class="md-body">
      <span class="label">{L('Testimonials', 'Відгуки')}</span>
      <h2 class="md-h" id="md-testi-h">{L('Leave a testimonial', 'Залишити відгук')}</h2>
      <p class="md-sub">{L('It appears on the site after I review it.', 'Відгук з’явиться на сайті після того, як я його перегляну.')}</p>
      {fld('t-name', L('Name', 'Ім’я'), '<input id="t-name" name="t_name" type="text" autocomplete="name" required aria-describedby="t-name-e">')}
      {fld('t-role', L('Role and company', 'Роль і компанія'), '<input id="t-role" name="q3_textbox1" type="text" autocomplete="organization-title" aria-describedby="t-role-e">', L('optional', 'необов’язково'))}
      {fld('t-text', L('Testimonial', 'Відгук'), '<textarea id="t-text" name="q4_textarea2" rows="5" required aria-describedby="t-text-e" placeholder="' + L('What it was like to work with me', 'Як вам працювалось зі мною') + '"></textarea>')}
      <div class="md-f md-check"><label><input id="t-ok" name="q5_widget_TermsAndConditions3" type="checkbox" value="Accepted" required aria-describedby="t-ok-e"><span>{L('I agree that my name, role and testimonial can be published on this site', 'Погоджуюсь, що моє ім’я, роль і відгук можуть бути опубліковані на цьому сайті')}</span></label><span class="md-err" id="t-ok-e" aria-live="polite"></span></div>
      {hp}
      <p class="md-fail" hidden>{fail} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <button type="submit" class="btn md-send"><span class="md-l">{L('Send testimonial', 'Надіслати відгук')}</span><span class="md-busy">{L('Sending…', 'Надсилаю…')}</span></button>
    </div>
    <div class="md-done" hidden tabindex="-1">
      <span class="md-tick" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2"/></svg></span>
      <h2 class="md-h">{L('Thank you!', 'Дякую!')}</h2>
      <p class="md-sub">{L('Your testimonial will appear on the site after I review it.', 'Відгук з’явиться на сайті, щойно я його перегляну.')}</p>
      <button type="button" class="btn btn--ink" data-close>{close}</button>
    </div>
  </form>
</dialog>"""
  msgs = {'req': L('Fill this in', 'Заповніть це поле'), 'mail': L('Check the email – it looks incomplete', 'Перевірте пошту – схоже, адреса неповна'), 'ok': L('Please confirm to publish', 'Потрібна ваша згода на публікацію')}
  import json as _j
  return contact + testi + f'<script>window.MD_MSG={_j.dumps(msgs, ensure_ascii=False)};</script>'

def footer(root):
  return f'''<footer class="site-footer" id="contact" data-spy="contact">
  <div class="wrap">
    <div class="foot-cta">
      <button type="button" class="to-top" data-top aria-label="{'Нагору' if UA else ('Torna su' if IT else 'Back to top')}"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 13V4M3.5 8.5 8 4l4.5 4.5"/></svg></button>
      <p class="foot-status"><i aria-hidden="true"></i>Open to new projects · I reply within a day</p>
      <h2 class="h64 foot-h">Hiring a product designer for something with a lot of states? Write to me.</h2>
      <div class="foot-mailrow">
        <button type="button" class="foot-mail" data-copy="{EMAIL}" data-copied="Copied ✓"><span class="fm-addr">{EMAIL}</span><span class="fm-ico" aria-hidden="true"><svg class="i-copy" viewBox="0 0 24 24"><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/></svg><svg class="i-ok" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span><span class="sr-only"> – copy address</span></button>
        <span class="fm-live sr-only" role="status" aria-live="polite"></span>
      </div>
      <p class="foot-now" data-day="– working hours" data-off="– outside working hours, I’ll reply within a day" hidden>In Fano it’s <time class="fn-t"></time> <span class="fn-s"></span></p>
      <div class="foot-actions"><button type="button" class="btn btn--ink" data-modal="contact">Contact me</button>{'<a class="tlink foot-cv" href="' + root + CV + '" download>Download CV<svg class="ico-dl" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2v8M4.5 6.5 8 10l3.5-3.5M2.5 13h11"/></svg></a>' if PORT.SHOW_CV else ''}</div>
    </div>
    <div class="sign-off">
      <p class="foot-word" aria-hidden="true">Nina Voytovych</p>
      <div class="foot-bar">
        <span>© 2026 Nina Voytovych | Fano, Italy</span>
        <nav aria-label="Elsewhere">
          <a href="https://linkedin.com/in/nina-voytovych" target="_blank" rel="noopener">LinkedIn</a>
          <a href="https://www.behance.net/ninavoytovych" target="_blank" rel="noopener">Behance</a>
          <a href="https://dou.ua/users/nina-voytovych/" target="_blank" rel="noopener">DOU</a>
        </nav>
      </div>
    </div>
  </div>
</footer>
{modals()}
<script src="{root}{AP}assets/js/site.js?v={VER}" defer></script>
</body>
</html>
'''

def cover_img(slug, root, eager=False, alt='', compact=False):
  f, w, h, _ = COVER[slug]
  if compact and slug == 'tripstone': f, w, h = 'tripstone.webp', 1320, 824
  if compact and slug == 'nova-poshta': f, w, h = 'nova-poshta.webp', 1320, 824
  lz = '' if eager else ' loading="lazy"'
  _cv = _h.md5(open(f'{SITE}/assets/covers/{f}','rb').read()).hexdigest()[:8]
  return f'<img src="{root}{AP}assets/covers/{f}?v={_cv}" alt="{E(alt)}" width="{w}" height="{h}"{lz} decoding="async">'

def nda(kind='', note=True):
  before = '<i></i>' * 7
  after = '<i class="on"></i>' * 3 + '<b></b>' + '<i class="off"></i>' * 4
  n = '<span class="note">→ account settings, later</span>' if note else ''
  return f'<div class="nda {kind}" aria-hidden="true"><div class="r"><span class="k">Before</span><span class="steps">{before}</span></div><div class="r"><span class="k">After</span><span class="steps">{after}</span></div>{n}</div>'

NDA_CARD = f'<div class="nda-box">{nda()}<span class="cap">No visuals – NDA</span></div>'
NDA_FOCUS = f'<div class="nda-box">{nda("nda--dark")}</div>'

def pcard(slug, root, full=False, level=3):
  p = BY[slug]; light = COVER[slug][3]
  cls = 'pcard reveal' + (' light' if light else '') + (' full' if full else '')
  url = f'{root}work/{slug}.html'
  return f'''<article class="{cls}">
  <a class="media" href="{url}" tabindex="-1" aria-hidden="true">{cover_img(slug, root, alt="", compact=not full)}</a>
  <div class="meta"><h{level} class="name">{p["name"]}</h{level}><span class="svc">{p["service"]}</span><span>{p["industry"]}</span></div>
  <p class="desc">{p["desc"]}</p>
  <a class="tlink" href="{url}">{'Read the project' if p['slug'] == 'asvida' else 'Read the case'}<span class="sr-only"> – {E(p["name"])}</span> <span class="arrow" aria-hidden="true">→</span></a>
</article>'''

def more_tile():
  lead = 'А ще Нова Пошта – UX-дослідження бізнес-кабінету' if UA else 'Also Nova Poshta – UX research for the business account'
  cta = 'Усі проєкти' if UA else 'All projects'
  return f'''<article class="pcard more-tile reveal">
  <a class="media" href="work/index.html"><span class="more-lead">{lead}</span><span class="more-cta">{cta} <span class="arrow" aria-hidden="true">→</span></span></a>
</article>'''

# ── Home ─────────────────────────────────────────────
RINGS = [104, 190, 276]
YEARS = ['2024', '2025', '2026']
RADAR_HIDE = {'ulovo'}   # cases kept in Work / Projects but taken off the radar and the 3D map
def NODES_V(): return [n for n in NODES if n[0] not in RADAR_HIDE]
NODES = [  # slug, name, domain, x, y relative to radar centre (Figma 17:338), card meta, card body
  ('tripstone','TripStone','Travel',195,195,'Travel · AI · 2026','UX audit and fixes for an AI travel planner.'),
  ('numa','Numa','HealthTech',-265,-76,'HealthTech · iOS · 2026','A health record for the whole family.'),
  ('ulovo','Ulovo','Outdoor',48,-272,'Outdoor · iOS · 2026','Bite forecast for anglers. 12 flows, 86 screens.'),
  ('lunora','Lunora','FinTech',158,-106,'FinTech · Mobile · 2025','Payment states, four usability tests.'),
  ('open-kharkiv','Open Kharkiv','CivicTech',-106,158,'CivicTech · Mobile · 2025–2026','City app redesign. Four colour modes, text at 160%.'),
  ('asvida','ODA','CivicTech',0,-276,'CivicTech · Web · 2026','Open data NGO site, from audit to handoff. Live.'),
  ('nova-poshta','Nova Poshta','Logistics',-60,-85,'Logistics · Web · 2024','UX research of the business account, a team of 4.'),
]
CASE_COLOR = {'asvida':'#2CC8B2','lunora':'#6C58CE','ulovo':'#3778B8','tripstone':'#D07A44','gora':'#9C5C27','open-kharkiv':'#1C7154','numa':'#B5D640','nova-poshta':'#DA291C'}
# Domain label centres, Figma coordinates relative to the radar centre (720, 542)
DOMAINS = [('FinTech',1013,346),('Outdoor',864,226),('CivicTech',499,810),('HealthTech',402,375),('Travel',348,604)]
def px(v): return f'{v/560*100:.4f}%'


# degrees added to a case's slot on the radar, when a slot falls on the year labels
ANGLE_NUDGE = {}
NODE_TYPE = {  # short "what is it" line shown under the case name on the mobile radar
  'lunora': ('Finance app', 'Фінансовий застосунок'),
  'ulovo': ('App for anglers', 'Застосунок для рибалок'),
  'nova-poshta': ('Business account', 'Бізнес-кабінет'),
  'tripstone': ('AI travel planner', 'AI-планувальник подорожей'),
  'open-kharkiv': ('City app', 'Міський застосунок'),
  'numa': ('Family health app', 'Медкарта родини'),
  'asvida': ('NGO website', 'Сайт громадської організації'),
}

def radar_filters():
  doms = []
  for n in NODES_V():
    if n[2] not in doms: doms.append(n[2])
  allw = 'Усі' if UA else 'All'
  chips = f'<li><button type="button" class="rf" data-domain="" aria-pressed="true">{allw}<span class="cnt">{len(NODES_V())}</span></button></li>'
  for d in doms:
    c = sum(1 for n in NODES_V() if n[2] == d)
    chips += f'<li><button type="button" class="rf" data-domain="{d}" aria-pressed="false">{d}<span class="cnt">{c}</span></button></li>'
  lab = 'Домени' if UA else 'Domains'
  tl = 'Фільтр за доменом' if UA else 'Filter by domain'
  return (f'<div class="rf-wrap"><button type="button" class="rf-toggle" aria-expanded="false" aria-controls="rf-list">'
          f'<span class="rf-cur">{"Усі домени" if UA else "All domains"}</span><svg class="rf-chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.5"/></svg></button>'
          f'<button type="button" class="rf-3d" data-r3d-m aria-label="{R3.STR[RLANG]["trigger"]}">{R3D_ICO}<span class="l">{R3.STR[RLANG]["trigger"]}</span><span class="s">3D</span></button>'
          f'<ul class="radar-filters" id="rf-list" role="list" aria-label="{lab}">{chips}</ul></div>')

def radar_html():
  rings = ''.join(f'<circle class="ring" cx="280" cy="280" r="{r}" style="--d:{i*0.15:.2f}s"/>' for i, r in enumerate([18] + RINGS))
  axes = '<line class="axis" x1="0" y1="280" x2="560" y2="280"/><line class="axis" x1="280" y1="0" x2="280" y2="560"/>'
  import math
  def _pt(a, R=276): return f'{280 + R*math.sin(math.radians(a)):.2f},{280 - R*math.cos(math.radians(a)):.2f}'
  N, STEP = 0, 1.5   # trail is now a CSS conic gradient (.sweep-cone)
  trail = ''.join(f'<path d="M280,280 L{_pt(-(k+1)*STEP-0.2)} A276,276 0 0 1 {_pt(-k*STEP)} Z" opacity="{0.17*(1-k/N)**1.8:.3f}"/>' for k in range(N))
  sweep = ('<g class="sweep" aria-hidden="true"><g class="trail">' + trail + '</g>'
           '<line x1="280" y1="280" x2="280" y2="4" stroke="rgba(8,8,11,.32)" stroke-width="1" vector-effect="non-scaling-stroke"/></g>'
           '<circle class="core-pulse" cx="280" cy="280" r="18" aria-hidden="true"/>')
  doms = ''.join(f'<text class="yr" x="{280-r+4}" y="286">{y}</text>' for r, y in zip(RINGS, YEARS))
  nodes = ''
  for i, (slug, name, dom, x, y, meta, body) in enumerate(NODES_V()):
    if UA: meta, body = U.NODES_UA[slug]; name = U.NAME_UA.get(slug, name)
    r = (x*x + y*y) ** .5
    # cases sit in sweep order, one per sixth of the circle, so the sweep line meets them at even intervals
    a = math.radians(15 + 360 / len(NODES_V()) * i + ANGLE_NUDGE.get(slug, 0))
    x, y = round(r * math.sin(a)), round(-r * math.cos(a))
    ring = min(range(3), key=lambda k: abs(RINGS[k] - r))
    cov = '' if slug in NDA.NO_COVER else f'{AP}assets/covers/' + {'tripstone':'tripstone.webp','nova-poshta':'nova-poshta.webp'}.get(slug, COVER[slug][0])
    if cov: cov += '?v=' + _h.md5(open(SITE+'/'+cov[len(AP):] if AP else SITE+'/'+cov,'rb').read()).hexdigest()[:8]
    light = ' data-light="1"' if COVER[slug][3] else ''
    cls = 'radar-node' + (' left' if x < 0 or x > 150 else '') + (' r-edge' if x > 100 else '') + (' l-edge' if x < -200 else '')
    nodes += (f'<a class="{cls}" href="work/{slug}.html" data-key="{slug}" data-name="{E(name)}" data-domain="{dom}" data-x="{x}" data-y="{y}" '
              f'data-meta="{E(meta)}" data-body="{E(body)}" data-cover="{cov}"{light} style="--c:{CASE_COLOR[slug]};left:{px(x+280)};top:{px(y+280)};--d:{1.1+ring*0.35+i*0.04:.2f}s" '
              f'aria-label="{name}, {dom}, {YEARS[ring]}"><span class="mk" aria-hidden="true"></span><span class="lb">{name}<span class="ty">{NODE_TYPE[slug][1 if UA else 0]}</span></span></a>')
  return f'''<div class="radar" role="group" aria-label="Project map: rings are years, 2024 inside to 2026 outside; sectors are domains">
  <div class="sweep-cone" aria-hidden="true"></div>
  <svg viewBox="0 0 560 560" aria-hidden="true">{rings}{axes}{doms}{sweep}</svg>
  {nodes}
</div>'''


# User flows from Figma page «User flows» (114:3450), drawn compact for the Focus card
FLOWS = {
  'lunora': ('Lunora – payment states', [
      ('n','start','Subscription'), ('n','key','Processing'), ('n','step','Payment result'),
      ('split',[('ok','Success',['Active · new payment date'],None),
                ('err','Failed',['Retry or Change method'],'back to Processing'),
                ('wait','Timeout',['Still processing'],'back to Processing')])],
      None),
  'ulovo-states': ('Ulovo – a main screen', [
      ('n','start','Open the forecast'), ('n','key','Loading'),
      ('split',[('ok','Online',['Fresh forecast'],None),
                ('wait','Offline',['Last forecast · update time'],None),
                ('err','Error',['Message and retry'],None)])],
      'No geolocation – the spot is chosen by search.'),
  'ulovo': ('Ulovo – sign-in, e-mail first', [
      ('n','start','Sign in'), ('n','key','E-mail'), ('n','step','Account found?'),
      ('split',[('ok','Yes',['Password','Home'],None),
                ('ok','No',['Create account · e-mail filled in','Home'],None)])],
      'Cancel in Google sign-in returns without an error.'),
}
def mini_flow(key):
  title, rows, note = FLOWS[key]
  if UA: title, rows, note = U.FLOWS_UA[key]
  items = ''
  for r in rows:
    if r[0] == 'n':
      items += f'<li class="fl-row"><span class="fl-node fl-{r[1]}">{E(r[2])}</span></li>'
    else:
      cols = ''
      for kind, head, subs, loop in r[1]:
        sub = ''.join(f'<span class="fl-node fl-sub">{E(x)}</span>' for x in subs)
        lp = f'<span class="fl-loop"><span aria-hidden="true">↺ </span>{E(loop)}</span>' if loop else ''
        cols += f'<li class="fl-col"><span class="fl-node fl-out fl-{kind}">{E(head)}</span>{sub}{lp}</li>'
      items += f'<li class="fl-row fl-split"><ol class="fl-cols" style="--n:{len(r[1])}">{cols}</ol></li>'
  n = f'<p class="fl-note">{E(note)}</p>' if note else ''
  lab = 'Користувацький флоу' if UA else 'User flow'
  return f'<figure class="flow"><figcaption><span>{lab}</span>{E(title)}</figcaption><ol class="fl-list">{items}</ol>{n}</figure>'

def work_list():
  rows = ''
  for p in P:
    name = p['name']; svc = p['service']; ind = p['industry']
    rows += f'<li><a class="wl-row" href="work/{p["slug"]}.html"><span class="wl-name">{E(name)}</span><span class="wl-svc">{E(svc)}</span><span class="wl-ind">{E(ind)}</span><span class="wl-arrow" aria-hidden="true">→</span></a></li>'
  return f'<ol class="work-list reveal">{rows}</ol>'


# Focus stages: one large, legible animated scene per tab. Text comes from the cases; UA via U.STAGE_UA.
def _t(en):
  return U.STAGE_UA.get(en, en) if UA else en

HEAD = '<g class="hd"><circle class="hd-glow" r="9"/><circle class="hd-core" r="2.4"/></g>'

def stage_arch():
  t = [_t('Home'), _t('Records'), _t('Calendar')]
  kids = [[_t('Day plan'), _t('Keep an eye on')], [_t('Overview'), _t('Documents')], [_t('Day · week'), _t('Event')]]
  xs = [60, 160, 260]
  W = {'plus': 'M296 46 H232', 'trunk': 'M180 66 V90'}
  for i, x in enumerate(xs): W[f't{i}'] = f'M180 90 H{x} V112'
  tips = ''
  kid = ''
  for i, (x, ks) in enumerate(zip(xs, kids)):
    for j, k in enumerate(ks):
      y = 168 + j * 36
      W[f'c{i}{j}'] = f'M{x-36} 140 V{y+10} H{x-28}'
      tips += f'<circle class="tip" data-n="c{i}{j}" cx="{x-28}" cy="{y+10}" r="2"/>'
      kid += f'<g class="nd sm" data-n="c{i}{j}" style="--i:{3+i*2+j}"><text x="{x-24}" y="{y+14}" text-anchor="start">{k}</text></g>'
  order = ['plus', 'trunk', 't0', 't1', 't2'] + [f'c{i}{j}' for i in range(3) for j in range(2)]
  wires = ''.join(f'<path pathLength="1" class="ln{" sm" if w.startswith("c") else ""}" style="--i:{k}" d="{W[w]}"/>' for k, w in enumerate(order))
  chg = ''.join(f'<path pathLength="1" class="chg" data-w="{w}" d="{W[w]}"/>' for w in order)
  tabs = ''.join(f'<g class="nd tab hit" data-n="t{i}" data-hit="{i}" style="--i:{i+1}"><rect x="{x-44}" y="112" width="88" height="28"/><text x="{x}" y="130">{n}</text></g>' for i, (x, n) in enumerate(zip(xs, t)))
  return f'''<div class="fs-stage bp bp-arch fx" data-fx="arch" aria-hidden="true">
            <span class="fs-cap">{_t('Numa · structure')}</span>
            <svg viewBox="0 0 360 260" preserveAspectRatio="xMinYMid meet">{wires}{chg}{tips}<g class="nd root" data-n="root" style="--i:0"><rect x="128" y="26" width="104" height="40"/><text x="180" y="51">Numa</text></g>{tabs}{kid}<g class="nd plus hit" data-n="plus" data-hit="all" style="--i:9"><rect x="296" y="26" width="40" height="40"/><text x="316" y="52">+</text></g>{HEAD}</svg>
          </div>'''

def stage_states():
  W = {'in': 'M40 130 H118', 'os': 'M210 130 C240 130 240 60 266 60', 'of': 'M210 130 H266', 'ot': 'M210 130 C240 130 240 200 266 200',
       'lf': 'M300 146 C300 236 165 240 165 148', 'lt': 'M300 216 C300 250 165 254 165 148'}
  wires = ''.join(f'<path pathLength="1" class="ln{" loop" if w.startswith("l") else ""}" d="{d}"/>' for w, d in W.items())
  chg = ''.join(f'<path pathLength="1" class="chg" data-w="{w}" d="{d}"/>' for w, d in W.items())
  return f'''<div class="fs-stage bp bp-states fx" data-fx="states" aria-hidden="true">
            <span class="fs-cap">{_t('Lunora · payment states')}</span>
            <svg viewBox="0 0 360 260" preserveAspectRatio="xMinYMid meet">{wires}{chg}
              <g class="nd key" data-n="p"><rect x="118" y="112" width="92" height="36"/><circle class="ring-bg" cx="133" cy="130" r="6"/><circle class="ring" pathLength="1" cx="133" cy="130" r="6" transform="rotate(-90 133 130)"/><path class="ring-ok" pathLength="1" d="M130.2 130.2 l2 2 l3.6 -3.8"/><text x="172" y="134.5">Processing</text></g>
              <g class="nd st hit" data-n="s" data-hit="s"><rect x="266" y="44" width="76" height="32"/><text x="300" y="64.5">Success</text><path class="ok" pathLength="1" d="M325 60.5 l2.6 2.6 l5 -5.4"/></g>
              <g class="nd st hit" data-n="f" data-hit="f"><rect x="266" y="114" width="76" height="32"/><text x="304" y="134.5">Failed</text></g>
              <g class="nd st wait hit" data-n="t" data-hit="t"><rect x="266" y="184" width="76" height="32"/><text x="304" y="204.5">Timeout</text></g>
              {HEAD}
            </svg>
          </div>'''

def stage_a11y():
  rows = [('bg', 48), ('surface', 92), ('text', 136), ('accent', 180)]
  sw = ''.join(f'<path pathLength="1" class="ln sm" d="M94 {y} H112"/><g class="tok" data-k="{k}"><rect class="sw" x="8" y="{y-8}" width="16" height="16"/><text x="32" y="{y+3.5}">{k}</text></g>' for k, y in rows)
  card = lambda c: (f'<g class="card {c}"><rect class="cb" x="128" y="36" width="224" height="168"/><text class="ct" x="144" y="70">{_t("Transport map")}</text>'
                    f'<text class="cs" x="144" y="90">{_t("Routes at a stop")}</text><rect class="bb" x="144" y="104" width="64" height="24"/><text class="bt" x="156" y="120">{_t("Open")}</text></g>')
  return f'''<div class="fs-stage bp bp-a11y fx" data-fx="a11y" aria-hidden="true">
            <span class="fs-cap">{_t('Open Kharkiv · one token set')}</span>
            <svg viewBox="0 0 360 240" preserveAspectRatio="xMinYMid meet"><defs><clipPath id="fx-wipe"><rect class="wipe" x="128" y="30" width="0" height="180"/></clipPath></defs>
              <path pathLength="1" class="ln" d="M112 24 V196"/><path pathLength="1" class="ln" d="M112 196 H128"/>{sw}
              <path pathLength="1" class="chg" data-w="bus" d="M112 24 V196"/><path pathLength="1" class="chg" data-w="feed" d="M112 196 H128"/>
              {card("ca")}<g clip-path="url(#fx-wipe)">{card("cb2")}</g><rect class="wipe-edge" x="128" y="36" width="1.5" height="168"/>{HEAD}
            </svg>
            <ol class="bp-steps"><li class="m1 hit" data-hit="0">Light</li><li class="m2 hit" data-hit="1">Dark</li><li class="m3 hit" data-hit="2">HC 130%</li><li class="m4 hit" data-hit="3">Dark HC 160%</li></ol>
          </div>'''

import r3data as R3
R3D_ICO = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.5l5.5 3v7L8 14.5l-5.5-3v-7zM2.5 4.5L8 7.5l5.5-3M8 7.5v7" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>'
def r3d_block():
  """The 3D map's data, as published, kept per language in r3d-<lang>.json.
  Only the script's cache-busting version is refreshed on every build."""
  import json as _j
  cfg = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'r3d-{RLANG}.json')))
  cfg['src'] = f'{AP}assets/js/radar3d.js?v={VER}'
  lab = R3.STR[RLANG]['trigger']
  return (f'<button type="button" class="r3d-open" data-r3d>{R3D_ICO}<span>{lab}</span></button>'
          f'<script>window.R3D={_j.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")};</script>')

# Writing and talks, in About. Facts only from DOU and YouTube; no interviews (Nina's call)
PUB_JAR = 'https://send.monobank.ua/jar/AH8F2oqXr3'
PUB_FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSd3qvYAfW1DfMxkg8W7mdcXLDtdV1IQ7JHCZsSZWCILJ9dhVg/viewform'
PUB_TXT = {
  'en': ('Media', 'All articles on DOU', [
    ('DOU', 'Article', 'Why a beautiful interface doesn’t relieve user tension', 'May 2026 · in Ukrainian · 2,362 views · 40 comments', 'https://dou.ua/forums/topic/59645/'),
    ('DOU', 'Article', 'I tested GitHub Integration in Figma Make: the AI read the repository but invented a new designer', 'July 2026 · in Ukrainian, English version on Medium', 'https://dou.ua/forums/topic/60470/'),
    ('DOU Live', 'Stream', 'How to improve a design portfolio – real reviews', 'November 2026 · recording for a donation to the Azov fundraiser', 'https://dou.ua/calendar/58515/')], ('Donate', 'Get the recording')),
  'ua': ('Медіа', 'Усі статті на DOU', [
    ('DOU', 'Стаття', 'Чому красивий інтерфейс не знімає напругу користувача', 'Травень 2026 · 2 362 перегляди · 40 коментарів', 'https://dou.ua/forums/topic/59645/'),
    ('DOU', 'Стаття', 'Тестувала GitHub Integration у Figma Make: AI прочитав репозиторій, але вигадав нового дизайнера', 'Липень 2026 · також англійською на Medium', 'https://dou.ua/forums/topic/60470/'),
    ('DOU Live', 'Стрім', 'Як покращити портфоліо дизайнера – розбір реальних робіт', 'Листопад 2026 · запис за донат на збір для «Азову»', 'https://dou.ua/calendar/58515/')], ('Донат', 'Отримати запис')),
  'it': ('Media', 'Tutti gli articoli su DOU', [
    ('DOU', 'Articolo', 'Perché un’interfaccia bella non toglie la tensione all’utente', 'Maggio 2026 · in ucraino · 2.362 visualizzazioni · 40 commenti', 'https://dou.ua/forums/topic/59645/'),
    ('DOU', 'Articolo', 'Ho provato la GitHub Integration in Figma Make: l’AI ha letto il repository ma ha inventato un nuovo designer', 'Luglio 2026 · in ucraino, versione inglese su Medium', 'https://dou.ua/forums/topic/60470/'),
    ('DOU Live', 'Diretta', 'Come migliorare un portfolio di design – analisi di lavori reali', 'Novembre 2026 · registrazione con una donazione alla raccolta per l’«Azov»', 'https://dou.ua/calendar/58515/')], ('Dona', 'Ricevi la registrazione')),
}
def pubs_block():
  lab, more, items, (don, rec) = PUB_TXT[RLANG]
  ext = ' target="_blank" rel="noopener"'
  rows = ''
  for src, kind, title, meta, url in items:
    head = f'<span class="pub-src"><b>{src}</b>{kind}</span>'
    if 'calendar' in url:  # the stream: title opens the event, plus donate and get-the-recording links
      acts = f'<span class="pub-acts"><a href="{PUB_JAR}"{ext}>{don} <span aria-hidden="true">↗</span></a><a href="{PUB_FORM}"{ext}>{rec} <span aria-hidden="true">↗</span></a></span>'
      rows += f'<li><div class="pub-row pub-row--acts">{head}<a class="pub-t" href="{url}"{ext}>{E(title)}</a><span class="pub-m">{E(meta)}{acts}</span><span></span></div></li>'
    else:
      rows += f'<li><a class="pub-row" href="{url}"{ext}>{head}<span class="pub-t">{E(title)}</span><span class="pub-m">{E(meta)}</span><span class="pub-arr" aria-hidden="true">↗</span></a></li>'
  return (f'<div class="pubs reveal" data-notr><div class="pubs-h"><span class="pubs-k">{lab}</span>'
          f'<a class="tlink" href="https://dou.ua/users/nina-voytovych/articles/"{ext}>{more} <span class="arrow" aria-hidden="true">↗</span></a></div><ol class="pub-list">{rows}</ol></div>')

def home():
  HC = NODES_V()[0]
  o = head('Nina Voytovych – Product Designer', 'Product designer: information architecture, states and accessibility. Projects: Nova Poshta, ODA, TripStone, Open Kharkiv, Numa, Lunora.', '')
  o += nav('', 'top', home=True)
  o += f'''<main id="main">
<section class="hero wrap" id="top" data-spy="top" aria-labelledby="hero-title">
  <p class="hero-status"><span class="dot" aria-hidden="true"></span>At Involve.software</p>
  <h1 class="hero-title" id="hero-title">Product Designer</h1>
  <div class="hero-stage">
    <div class="radar-cell">
      {radar_html()}
      {radar_filters()}
      <p class="radar-key">{'Кільця – роки · сектори – домени' if UA else 'Rings – years · sectors – domains'}</p>
      {r3d_block()}
    </div>
    <div class="hero-bottom">
      <div class="hero-intro">
        <div class="hero-desc">
          <p class="lead">I design products where the logic gets complicated</p>
          <p class="sub">Working across FinTech, HealthTech and CivicTech – from onboarding and payments to the states in between.</p>
        </div>
        <div class="hero-cta">
          <button type="button" class="btn" data-modal="contact">Contact me</button>
          {f'<a class="btn btn--line" href="{CV}" download>Download CV</a>' if PORT.SHOW_CV else ''}
        </div>
      </div>
      <a class="hero-card" href="work/{HC[0]}.html" data-key="{HC[0]}">
        <div class="media" style="background:var({'--cover-light' if COVER[HC[0]][3] else '--cover-dark'})"><img src="{AP}assets/covers/{COVER[HC[0]][0]}?v={_h.md5(open(SITE+'/assets/covers/'+COVER[HC[0]][0],'rb').read()).hexdigest()[:8]}" alt="" width="{COVER[HC[0]][1]}" height="{COVER[HC[0]][2]}"></div>
        <div class="swap" aria-live="polite">
          <span class="meta">{(U.NODES_UA[HC[0]][0] if UA else HC[5])}</span>
          <span class="title">{(U.NAME_UA.get(HC[0], HC[1]) if UA else HC[1])}</span>
          <span class="body">{(U.NODES_UA[HC[0]][1] if UA else HC[6])}</span>
        </div>
      </a>
    </div>
  </div>
  <template id="nda-card-tpl">{NDA_CARD}</template>
</section>

<section class="about wrap" id="about" data-spy="about" aria-labelledby="about-h">
  <div class="row">
    <span class="label" id="about-h">About</span>
    <div>
      <p class="h64 statement reveal">I design the structure, states and text of an interface – <span>the things people notice only when they don’t work.</span></p>
      <div class="facts facts--photo reveal"><img class="me" src="{AP}assets/nina-voytovych.webp" alt="Nina Voytovych" width="675" height="675" loading="lazy" decoding="async">
        <ul><li class="mk"><span>Product designer at</span> <span>Involve.software</span></li><li><span>Middle since</span> <span>November 2025</span></li><li><span>FinTech, HealthTech</span> <span>and CivicTech</span></li></ul>
        <ul><li class="mk"><span>Freelance</span> <span>since 2024</span></li><li><span>Based in</span> <span>Fano, Italy</span></li><li><span>Ukrainian, English</span> <span>and Italian</span></li></ul>
        <ul><li class="mk"><span>MA in Design,</span> <span>Lviv Academy of Arts</span></li><li><span>Projector Institute,</span> <span>2023–2025</span></li><li><span>Courses in web, UX</span> <span>and mobile apps</span></li></ul>
      </div>
      {pubs_block()}
    </div>
  </div>
</section>

<section class="work wrap" id="work" data-spy="work" aria-labelledby="work-h">
  <div class="work-head">
    <span class="label">Work</span>
    <h2 class="h64" id="work-h">Selected work</h2>
    <a class="tlink" href="work/index.html">All projects <span class="arrow" aria-hidden="true">→</span></a>
  </div>
  <div class="work-grid">
    {pcard('nova-poshta','')}
    {pcard('asvida','')}
    {pcard('tripstone','', full=True)}
    {pcard('open-kharkiv','')}
    {pcard('numa','')}
  </div>
</section>

<section class="focus" id="focus" data-spy="focus" aria-labelledby="focus-h">
  <svg class="rings" viewBox="0 0 1100 1100" aria-hidden="true"><circle cx="550" cy="550" r="546"/><circle cx="550" cy="550" r="350"/><line x1="0" y1="550" x2="1100" y2="550"/><line x1="550" y1="0" x2="550" y2="1100"/></svg>
  <div class="wrap">
    <div class="work-head focus-head">
      <span class="label">Focus</span>
      <h2 class="h64" id="focus-h">What I’m strongest at</h2>
    </div>
    <div class="focus-grid">
      <div>
        <div class="focus-list" role="tablist" aria-label="Focus areas" aria-orientation="vertical">
          <button class="focus-tab" role="tab" id="ft-1" aria-controls="fp-1" aria-selected="false" tabindex="-1"><span class="big">Architecture</span><span class="sub">Information architecture and flows</span></button>
          <button class="focus-tab" role="tab" id="ft-2" aria-controls="fp-2" aria-selected="true" tabindex="0"><span class="big">States</span><span class="sub">Loading, errors and edge cases</span></button>
          <button class="focus-tab" role="tab" id="ft-3" aria-controls="fp-3" aria-selected="false" tabindex="-1"><span class="big">Accessibility</span><span class="sub">Contrast, text size and themes</span></button>
          <span class="focus-pos" aria-hidden="true">02 / 03</span>
        </div>
      </div>
      <div class="focus-card">
        <div role="tabpanel" id="fp-1" aria-labelledby="ft-1" hidden>
          {stage_arch()}
          <p class="title">Three tabs and one “+”.</p>
          <p class="body">Numa: Home, Records and Calendar for everyday use, and a single “+” that adds any of 11 entry types.</p>
          <a class="tlink tlink--inv" href="work/numa.html">Read the case <span class="arrow" aria-hidden="true">→</span></a>
        </div>
        <div role="tabpanel" id="fp-2" aria-labelledby="ft-2">
          {stage_states()}
          <p class="title">Processing, failed, timeout.</p>
          <p class="body">Lunora: 2 of 4 people couldn’t tell what was happening during long processing. So I added a progress ring with checkmarks – retest is next.</p>
          <a class="tlink tlink--inv" href="work/lunora.html">Read the case <span class="arrow" aria-hidden="true">→</span></a>
        </div>
        <div role="tabpanel" id="fp-3" aria-labelledby="ft-3" hidden>
          {stage_a11y()}
          <p class="title">Still readable at 160%.</p>
          <p class="body">Open Kharkiv: four colour modes on one token set, and the interface holds up when people scale text to 160%.</p>
          <a class="tlink tlink--inv" href="work/open-kharkiv.html">Read the case <span class="arrow" aria-hidden="true">→</span></a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="proof wrap" id="record" data-spy="record" aria-labelledby="record-h">
  <div class="row">
    <span class="label">Track record</span>
    <div>
      <h2 class="h64 reveal" id="record-h">New to the title.<br>Not new to building things.</h2>
      <ul>
        <li class="reveal"><p class="h40">10 years running my own brand</p><div><p class="lead">N.I.N.A.Design, fashion and lifestyle.</p><p class="detail">From 2013 to 2024 – before I moved into product design.</p></div></li>
        <li class="reveal"><p class="h40">32 commercial websites</p><div><p class="lead">Client and studio work.</p><p class="detail">Including GORA, a forest cabin site with booking, launched on Webflow.</p></div></li>
        <li class="reveal"><p class="h40">5 mobile apps</p><div><p class="lead">HealthTech, FinTech, CivicTech, Outdoor.</p><p class="detail">Numa, Open Kharkiv, Ulovo, Lunora and an investment platform under NDA.</p></div></li>
        <li class="reveal"><p class="h40">800+ people in the club</p><div><p class="lead">Product Design Club.</p><p class="detail">A community I founded and run, with weekly design coffees.</p></div></li>
        <li class="reveal"><p class="h40">100+ hours of mentoring</p><div><p class="lead">8 designers, one-to-one.</p><p class="detail">I also write about product design, accessibility and AI on DOU.</p></div></li>
      </ul>
    </div>
  </div>
</section>

<section class="words wrap" id="words" aria-labelledby="words-h">
  <div class="work-head words-head">
    <span class="label">Testimonials</span>
    <h2 class="h64" id="words-h">What people say</h2>
    <div class="t-nav" aria-label="Scroll testimonials" role="group">
      <button type="button" class="t-arrow" data-dir="-1" aria-label="Previous testimonials" aria-controls="t-track" disabled><span aria-hidden="true">←</span></button>
      <button type="button" class="t-arrow" data-dir="1" aria-label="Next testimonials" aria-controls="t-track"><span aria-hidden="true">→</span></button>
    </div>
  </div>
  <div class="t-grid" id="t-track" tabindex="0" aria-label="Testimonials, newest first">
    <figure class="t-card reveal">
      <figcaption class="t-who">
        <span class="t-name">Viktoriia O.</span>
        <span class="t-role">UX/UI Designer · my mentee</span>
        <span class="t-src">Testimonial via this site · Nov 2026</span>
      </figcaption>
      <blockquote lang="{QLANG}" class="t-clamp" id="t-vo">
        <div class="t-body">
        <p class="t-quote">“Nina is a wonderful mentor. We clicked from our very first session. She took a thoughtful, teacher-like approach to what needed to change in my portfolio, and today I work very differently than I did before.”</p>
        <p class="t-more">“She showed me how to do research, but she didn’t hold my hand: I had to defend my position and explain my design decisions. She helped me see that in design nobody tells you exactly what to do, so you need to understand for yourself why things work the way they do. I explored many topics on my own, by choice rather than obligation. We moved at my pace, without school-style deadlines, and scheduling sessions was easy.”</p>
        </div>
      </blockquote>
      <button type="button" class="t-toggle tlink" aria-expanded="false" aria-controls="t-vo" data-more="Read more" data-less="Show less" hidden>Read more</button>
    </figure>
    <figure class="t-card reveal">
      <figcaption class="t-who">
        <span class="t-name">Viktoria D.</span>
        <span class="t-role">UI/UX Designer · my mentee</span>
        <span class="t-src">LinkedIn recommendation · Sep 2026</span>
      </figcaption>
      <blockquote lang="{QLANG}" cite="https://www.linkedin.com/in/nina-voytovych/details/recommendations/">
        <p class="t-quote">“She never simply gives the answers – she always asks the right questions, and challenges thinking, which results in deep insights and astonishing results.”</p>
        <p class="t-more">“Throughout our mentorship, I became more confident in my design decisions and more intentional about the way I approach problems.”</p>
      </blockquote>
    </figure>
    <figure class="t-card reveal">
      <figcaption class="t-who">
        <span class="t-name">Ivan Andrieiev</span>
        <span class="t-role">Technical Project Manager at Involve.software</span>
        <span class="t-src">LinkedIn comment · translated</span>
      </figcaption>
      <blockquote lang="{QLANG}">
        <p class="t-quote">“I worked with Nina at the same company. Her subtle approach to understanding design really stayed with me.”</p>
      </blockquote>
    </figure>
  </div>
  <div class="t-actions">
    <button type="button" class="btn btn--ink" data-modal="testimonial">Leave a testimonial</button>
    <a class="tlink t-link" href="https://www.linkedin.com/in/nina-voytovych/details/recommendations/" target="_blank" rel="noopener">All recommendations on LinkedIn <span class="arrow" aria-hidden="true">→</span></a>
  </div>
</section>
</main>
'''
  return o + footer('')

# ── Case pages (layout of Figma 59:235) ──────────────
# ODA is a delivered client project, not a case study – its page says so
KIND = {'asvida': ('project', 'Проєкт', 'progetto', 'Project')}

def case_head(slug, root='../'):
  p = BY[slug]
  _kind = KIND.get(slug, ('case study',))[0]
  return head(f'{p["name"]} – {_kind} · Nina Voytovych', p['desc'][:160], root, f'<link rel="stylesheet" href="{root}{AP}assets/css/case-blocks.css?v={VER}">\n') + nav(root, 'work')

def hero(name, lead, meta, slug=None):
  if slug in TYPE_YEAR and not (slug in cases and cases[slug].get('meta_has_type')):
    t, y = TYPE_YEAR[slug]
    meta = list(meta) + [('Type', f'{t} · {y}')]
  m = ''.join(f'<div><dt>{E(k)}</dt><dd>{v}</dd></div>' for k, v in meta)
  return f'''<header class="case-hero wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Projects</a><span class="sl" aria-hidden="true">/</span><span aria-current="page">{E(name)}</span></nav>
  <h1 class="case-title">{E(name)}</h1>
  <div class="row">
    <span class="label">{KIND.get(slug, (None, None, None, 'Case'))[3]}</span>
    <div><p class="case-lead">{lead}</p><dl class="case-meta">{m}</dl></div>
  </div>
</header>
'''

def visual_cover(slug):
  f, w, h, light = COVER[slug]
  alt = BY[slug]["name"] + " – project screens"
  if os.path.exists(f'{SITE}/assets/cases/{slug}/cover-case.webp'):
    _cv = _h.md5(open(f'{SITE}/assets/cases/{slug}/cover-case.webp','rb').read()).hexdigest()[:8]
    img = f'<img src="../{AP}assets/cases/{slug}/cover-case.webp?v={_cv}" alt="{E(alt)}" width="2240" height="1260" decoding="async">'
    return f'<div class="case-visual case-visual--col wrap"><figure class="tile light">{img}</figure></div>\n'
  return f'<div class="case-visual wrap"><figure class="tile{" light" if light else ""}">{cover_img(slug, "../", eager=True, alt=alt)}</figure></div>\n'

def sec(label, sid, inner, lined=False):
  if UA: label = U.LABELS_UA.get(label, label)
  return f'<section class="row case-sec{" row--lined" if lined else ""}" id="{sid}"><span class="label">{label}</span><div class="content">{inner}</div></section>\n'

def next_row(slug):
  order = [p['slug'] for p in VIS]
  n = NEXT.get(slug) if NEXT.get(slug) in order else (order[(order.index(slug) + 1) % len(order)] if slug in order else order[0])
  light = ' light' if COVER[n][3] else ''
  return f'''<section class="next-row wrap" aria-label="Next case">
  <div class="row">
    <span class="label">Next</span>
    <div class="content">
      <a class="next-link" href="{n}.html">{BY[n]['name']} <span class="arrow" aria-hidden="true">→</span></a>
      <a class="next-cover{light}" href="{n}.html" tabindex="-1" aria-hidden="true">{cover_img(n, '../')}</a>
    </div>
  </div>
</section>
'''

def metrics_html(nums):
  """nums: a list of [value, caption] pairs from the case file."""
  if not nums: return ''
  items = ''.join(f'<div class="metric"><b>{b}</b><span>{t}</span></div>' for b, t in nums)
  return f'<div class="metrics">{items}</div>'

def norm_decision(d):
  """One decision format for every case: Why / What I did / Result, plus a status note."""
  if 'd3' in d.get('class', []):
    soup = BeautifulSoup('', 'lxml')
    head = d.select_one('.d3-head')
    why = d.select_one('.d3-blk:not(:has(h4)) p')
    blk = d.select_one('.d3-blk:has(h4)')
    did = blk.find('p') if blk else None
    chg = d.select_one('.d3-chg')
    card = d.select_one('.d3-card')
    rows = []
    if why: rows.append(('Why', why.decode_contents()))
    if did: rows.append(('What we did', did.decode_contents()))
    if chg: rows.append(('Result', chg.decode_contents()))
    status = ''
    if card:
      k = card.select_one('.d3-k'); p = card.find('p')
      if p: status = f'<p class="d-status"><span>{k.get_text(strip=True) if k else "Tested"}</span>{p.decode_contents()}</p>'
    figs = ''.join(str(f) for f in d.select(':scope > figure'))
    lab = head.select_one('.label') if head else None
    h3 = head.find('h3') if head else None
    dl = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    new = BeautifulSoup(f'<div class="d2" id="{d.get("id","")}">{lab or ""}{h3 or ""}<dl class="d2-dl">{dl}</dl>{status}{figs}</div>', 'lxml').find('div')
    if not d.get('id'): del new['id']
    d.replace_with(new)
    return
  dl = d.select_one('.d2-dl')
  if not dl: return
  got = None
  for row in dl.find_all('div', recursive=False):
    dt = row.find('dt')
    if not dt: continue
    k = dt.get_text(strip=True)
    if k in ('What I got', 'Що отримала', 'Що отримали'):
      got = row.find('dd').decode_contents(); row.decompose()
    elif k in ('What changed', 'Що змінилось', 'Що змінилося'):
      dt.string = 'Result'
  if got:
    note = BeautifulSoup(f'<p class="d-status"><span>Status</span>{got}</p>', 'lxml').find('p')
    dl.insert_after(note)


# New consistent mockups built in Figma (Case images – …): file -> (new file, new caption or None)
SWAP = {
 'lunora': {'02.webp':('m-processing-after.webp',None),'03.webp':('m-processing-before.webp',None),
            '04.webp':('m-states.webp',None),'05.webp':('m-next-step.webp',None),'06.webp':('m-onboarding.webp',None)},
 'ulovo': {'03.webp':('m-fish.webp',None),'04.webp':('m-offline.webp',None),'05.webp':('m-signin.webp',None)},
 'open-kharkiv': {'02.webp':('d-modules.webp',None),'04.webp':('d-request.webp',None),'03.webp':('m-home-states.webp',None),
            '09.webp':('m-text-size.webp','Light theme · high contrast · high contrast with 160% text'),
            '10.webp':('m-themes.webp','Home: Dark · High contrast · Dark high contrast')},
 'gora': {'02.webp':('m-home.webp','Home with the booking bar · mobile booking'),'03.webp':('m-cabins.webp',None),
          '04.webp':('m-booking.webp',None),'05.webp':('m-booking-steps.webp',None),
          '06.webp':('m-states.webp','Unavailable dates · field errors'),'09.webp':('m-mobile.webp',None)},
 'numa': {'02.webp':('d-tests.webp',None),'03.webp':('d-ia.webp',None),'04.webp':('m-home.webp','Home · notification actions · “Keep an eye on”'),'06.webp':('m-onboarding.webp',None)},
}
DROP = {'gora':['07.webp']}
ADD_FIG = {'ulovo': ('Changing the water body', 'm-location.webp', 'Location picker: search results and geolocation turned off', 'Location picker · search results · geolocation off')}

def apply_images(body, slug):
  sw = SWAP.get(slug, {})
  addfig = U.ADD_FIG_UA if UA else ADD_FIG
  for img in body.find_all('img'):
    f = img.get('src','').split('/')[-1]
    if f in DROP.get(slug, []):
      fig = img.find_parent('figure')
      if fig: fig.decompose()
      continue
    if f in sw:
      new, cap = sw[f]
      if not UA and os.path.exists(f'{SITE}/assets/cases/{slug}/' + new.replace('.webp', '-en.webp')): new = new.replace('.webp', '-en.webp')
      iw, ih = Image.open(f'{SITE}/assets/cases/{slug}/{new}').size
      import hashlib
      _h = hashlib.md5(open(f'{SITE}/assets/cases/{slug}/{new}','rb').read()).hexdigest()[:8]
      img['src'] = f'../{AP}assets/cases/{slug}/{new}?v={_h}'; img['width'] = str(iw); img['height'] = str(ih)
      ba = img.find_parent(class_='ba')
      if ba: ba['style'] = f'--p:50%;aspect-ratio:{iw}/{ih}'
      fig = img.find_parent('figure')
      if cap and UA: cap = U.SWAP_CAP_UA.get(cap, cap)
      if cap and fig and fig.find('figcaption'):
        fig.find('figcaption').clear(); fig.find('figcaption').append(BeautifulSoup(f'<span>{cap}</span>','lxml').span)
  if slug in addfig:
    title, file, alt, cap = addfig[slug]
    for d in body.select('.d2'):
      h = d.find('h3')
      if h and h.get_text(strip=True) == title and not d.find('figure'):
        d.append(BeautifulSoup(f'<figure><img class="gl" src="../{AP}assets/cases/{slug}/{file}" alt="{alt}" width="1680" height="1050" loading="lazy" decoding="async"><figcaption>{cap}</figcaption></figure>','lxml').figure)

def convert_sections(main_html, problem='', slug=''):
  soup = BeautifulSoup(main_html, 'lxml')
  body = soup.body
  for el in body.select('.next'): el.decompose()
  for el in body.select('[class~="rv"]'): el['class'] = [c for c in el['class'] if c != 'rv']
  for el in body.select('[style*="transition-delay"]'):
    el['style'] = re.sub(r'transition-delay:[^;]+;?\s*', '', el['style']).strip()
    if not el['style']: del el['style']
  apply_images(body, slug)
  for d in body.select('.d2'): norm_decision(d)
  for ul in body.select('ul.next3'):
    items = ''.join(f'<li><span class="n">{i+1:02d}</span><p>{li.decode_contents()}</p></li>' for i, li in enumerate(ul.find_all('li')))
    ul.replace_with(BeautifulSoup(f'<ol class="outcome">{items}</ol>', 'lxml').find('ol'))
  out = ''
  for s in body.select('section.cs'):
    kick = s.select_one('.kick'); h2 = kick.find('h2').get_text(' ', strip=True); kick.decompose()
    label = LABELS.get(s.get('id'), h2)
    pull = s.select_one(':scope > .pull')
    heading = ''
    if pull:
      ptxt = pull.get_text(' ', strip=True)
      if not (problem and ptxt[:40] == problem[:40]): heading = f'<h2>{pull.decode_contents().strip()}</h2>'
      pull.decompose()
    elif h2 not in GENERIC_H2 and h2 != label:
      heading = f'<h2>{E(h2)}</h2>'
    rest = ''.join(str(c) for c in s.children if getattr(c, 'name', None))
    out += sec(E(label), s.get('id'), heading + rest)
  return out

def build_case(slug):
  c = cases[slug]; p = BY[slug]
  o = case_head(slug)
  o += '<main id="main">\n' + hero(p['name'], c['lead'], c['meta'], slug)
  o += visual_cover(slug)
  o += '<div class="wrap short-wrap">' + sec('In short', c.get('short_id') or f'{slug}-short', in_short(slug, metrics_html(c['nums'])), True) + '</div>\n'
  body = ''
  body += ''.join(sec(s_['label'], s_['id'], s_['html']) for s_ in c['sections'])
  if UA or IT:
    # The case bodies are written for the English pages, one level up; the language
    # versions sit a level deeper, so every reference to the assets gets one more step.
    body = body.replace('src="../assets/', 'src="../../assets/').replace('"../assets/', '"../../assets/')
    body = re.sub(r'(?<=[,"]\s)\.\./assets/', '../../assets/', body)
  _k = f' data-case="{c["key"]}"' if c.get('key') else ''
  o += f'<div class="wrap"><article class="case case-body" id="{NDA.VIEW_ID.get(slug) or "view-"+slug}"{_k}>\n{body}</article></div>\n'
  o += next_row(slug) + '</main>\n'
  return o + footer('../')


def todo(what, media=False):
  return f'<div class="todo{" media" if media else ""}"><b>TODO(Nina)</b><span>{what}</span></div>'

def decision(n, title, why, did, got, changed, fig=''):
  status = f'<p class="d-status"><span>Status</span>{got}</p>' if got else ''
  return f'''<div class="d2"><span class="label">Decision {n:02d}</span><h3>{title}</h3>
<dl class="d2-dl"><div><dt>Why</dt><dd>{why}</dd></div><div><dt>What I did</dt><dd>{did}</dd></div><div><dt>Result</dt><dd>{changed}</dd></div></dl>{status}{fig}</div>'''

def tripstone():
  slug = 'tripstone'
  def L(en, ua): return ua if UA else en
  def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
  def fig(f, alt, cap): return f'<figure><img class="gl" src="../{AP}assets/cases/tripstone/{f}" alt="{alt}" width="1680" height="1050" loading="lazy" decoding="async"><figcaption><span>{cap}</span></figcaption></figure>'
  def blk(lab, n, title, rows, figs='', note='', name='', kpi=()):
    dl = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    nt = f'<p class="d-status"><span>{L("Note","Примітка")}</span>{note}</p>' if note else ''
    lb = f'{n:02d}' + (f' · {name}' if name else '')
    kp = ('<p class="kpi">' + ''.join(f'<span><b>{v}</b>{t}</span>' for v, t in kpi) + '</p>') if kpi else ''
    return f'<div class="d2"><span class="label num">{lb}</span><h3>{title}</h3>{kp}<dl class="d2-dl">{dl}</dl>{nt}{figs}</div>'
  o = case_head(slug)
  meta = [(L('Role','Роль'), L('Product Designer','Product Designer')),
          (L('Platform','Платформа'), L('Web · Desktop and Mobile','Веб · Desktop і Mobile')),
          (L('Period','Період'), L('August – September 2026','Серпень – вересень 2026')),
          (L('Status','Статус'), L('Discovery done, redesign plan in progress','Дискавері завершено, план редизайну в роботі'))]
  o += '<main id="main">\n' + hero('TripStone', L(
    'A travel plan redesign based on product analytics. TripStone generates trip itineraries with AI.',
    'Редизайн плану подорожі в AI-планувальнику на основі продуктової аналітики.'), meta)
  short = ('<dl class="in-short">'
    f'<div><dt>{L("Task","Завдання")}</dt><dd>' + L('Make working with the travel plan simpler while keeping the table format. The agreed budget for the Plan Page redesign was 12–15 hours, so the highest-priority changes had to be identified.',
      'Спростити роботу з планом подорожі, зберігши табличний формат. Домовлений бюджет на редизайн Plan Page – 12–15 годин, тому потрібно було визначити зміни з найвищим пріоритетом.') + '</dd></div>'
    f'<div><dt>{L("What I did","Що зробила")}</dt><dd>' + L('Matched product analytics against passes through the free and paid scenarios, researched competitors and clarified the product logic with the developer.',
      'Зіставила продуктову аналітику з перевіркою безкоштовних і платних сценаріїв, дослідила конкурентів та уточнила логіку продукту з розробником.') + '</dd></div>'
    f'<div><dt>{L("Outcome of the work","Результат роботи")}</dt><dd>' + L('30 problems with evidence and recommendations, a proposed page structure, and requirements for interface states and further measurement.',
      'Сформувала 30 проблем із доказами й рекомендаціями, запропонувала структуру сторінки та підготувала вимоги до станів інтерфейсу й подальшого вимірювання.') + '</dd></div></dl>'
    '<div class="metrics">'
    f'<div class="metric"><b>{L("30 problems","30 проблем")}</b><span>{L("with evidence, priorities and proposed solutions","з доказами, пріоритетами й запропонованими рішеннями")}</span></div>'
    f'<div class="metric"><b>{L("11 states","11 станів")}</b><span>{L("in the interface state matrix, agreed before detailed mockups","у матриці станів інтерфейсу – до деталізації макетів")}</span></div>'
    f'<div class="metric"><b>{L("11 events","11 подій")}</b><span>{L("to add to tracking: 7 priority and 4 extra","для трекінгу: 7 пріоритетних і 4 додаткові")}</span></div></div>')
  o += visual_cover(slug)
  o += '<div class="wrap short-wrap">' + sec('In short','ts-short', short, True) + '</div>\n'

  body = sec('Context','ts-context', L('<h2>One page – two jobs</h2>','<h2>Одна сторінка – дві задачі</h2>') + '<div class="txt">' + L(
    '<p>The Plan Page both helps people work with the route and sells access to the full trip.</p><p>A person gets one open day. To see the rest, they have to unlock the trip. On this page they need to understand the quality of the plan, what can be edited and the terms of the purchase.</p><p>I started with a question: what exactly gets in the way of understanding the plan and its value before payment?</p>',
    '<p>Plan Page одночасно допомагає працювати з маршрутом і продає доступ до повної подорожі.</p><p>Користувач отримує один відкритий день. Щоб побачити решту, потрібно розблокувати подорож. На цій сторінці він має зрозуміти якість плану, можливості редагування та умови покупки.</p><p>Я почала з перевірки: що саме заважає зрозуміти план і його цінність до оплати?</p>') + L(
    '<p>I did three passes through production: seven-day trips to Milan and Fano and a three-day trip to Paris – on desktop and mobile. Separately I checked payment, generation of the locked days, adding a hotel and the budget update.</p><p>In parallel I analysed purchases, tour completion, AI interactions and returning users. I checked conclusions with the developer: some problems depended on the generation logic, some on how the interface explained it.</p><p>I also checked observations from the old mockups in production. For example, the problem with data from another city couldn’t be reproduced – I removed it from the final list.</p>',
    '<p>Провела три проходження продакшну: семиденні подорожі до Мілана й Фано та триденну до Парижа – на десктопі й мобільному. Окремо перевірила оплату, генерацію закритих днів, додавання готелю й оновлення бюджету.</p><p>Паралельно проаналізувала покупки, проходження туру, взаємодії з AI та повернення користувачів. Перевіряла висновки з розробником: частина проблем залежала від логіки генерації, частина – від того, як інтерфейс її пояснював.</p><p>Спостереження зі старих макетів також перевірила в продакшні. Наприклад, проблему з даними іншого міста не вдалося відтворити – її виключила з фінального списку.</p>') + '</div>')

  D_, C_, R_ = L('Data','Дані'), L('What I checked','Що перевірила'), L('Decision','Яке рішення прийняла')
  body += sec('Metrics','ts-metrics', L('<h2>How the metrics shaped the decisions</h2>','<h2>Як метрики вплинули на рішення</h2>')
    + blk(L('Metric','Метрика'),1, L('A low AI usage figure needed checking','Низька цифра використання AI потребувала перевірки'),
      name=L('AI Replace usage','Використання AI Replace'),
      kpi=[('~1%', L('3 interactions out of 353 non-buyers','3 взаємодії з 353 користувачів без покупки'))],
      rows=[
      (C_, L('After the text button was replaced with an icon, the action stopped showing up correctly in the existing tracking. The figure didn’t allow judging real usage of the feature.','Після заміни текстової кнопки іконкою дія перестала коректно відображатися в наявному трекінгу. Цифра не дозволяла оцінити реальне використання функції.')),
      (R_, L('I didn’t use the low figure as an argument to remove AI Replace. I suggested making the action clearer and restoring its measurement.','Не використала низький показник як аргумент прибрати AI Replace. Запропонувала зробити дію зрозумілішою та відновити її вимірювання.'))],
      note=L('For further evaluation it’s important to see the whole scenario: run AI → get a result → accept or undo the change.','Для подальшої оцінки важливо бачити весь сценарій: запуск AI → отримання результату → прийняття або скасування зміни.'))
    + blk(L('Metric','Метрика'),2, L('28% finished the tour, but the problem was also its content','Тур проходили 28%, але проблема була також у його змісті'),
      name=L('Tour completion','Проходження туру'),
      kpi=[('28%', L('88 completions out of 318 starts','88 завершень із 318 стартів')),
           (L('37 s','37 с'), L('median duration','медіанна тривалість'))],
      rows=[
      (C_, L('Four steps described features that didn’t exist or weren’t available in the current state. The tour set expectations the page didn’t confirm.','Чотири кроки описували можливості, яких не було або які були недоступними в поточному стані. Тур формував очікування, які сторінка не підтверджувала.')),
      (L('What I suggested','Що запропонувала'), L('Align the tips with the product’s real features and states, and explain actions at the moment of interaction. I put the tour recommendations outside the agreed Plan Page redesign.','Узгодити підказки з реальними можливостями та станами продукту, а пояснення дій показувати в момент взаємодії. Рекомендації щодо туру винесла за межі погодженого редизайну Plan Page.'))],
      note=L('With so few buyers I didn’t draw conclusions about the tour’s effect on conversion.','Через малу кількість покупців я не робила висновку про вплив проходження туру на конверсію.'))
    + blk(L('Metric','Метрика'),3, L('People decide to buy within minutes','Рішення про покупку приймають за кілька хвилин'),
      name=L('Purchase conversion','Конверсія в покупку'),
      kpi=[('13', L('buyers in 90 days','покупців за 90 днів')),
           (L('250 s','250 с'), L('median time to purchase','медіана до покупки')),
           (L('6.6%','6,6%'), L('came back in the first week','поверталися на першому тижні'))],
      rows=[
      (C_, L('The page had five names for one purchase. Weather, the map and editing were listed among paid features, although the tour called them free. Unlimited AI after payment wasn’t explained.','На сторінці було п’ять назв однієї покупки. Погода, карта й редагування стояли серед платних можливостей, хоча тур називав їх безкоштовними. Безлімітний AI після оплати не був пояснений.')),
      (R_, L('First priority: a clear offer – one name for the purchase, a clear line between free and paid, and an explanation of what opens after payment.','Першим пріоритетом визначила зрозумілу пропозицію: єдина назва покупки, чітка межа між безкоштовним і платним та пояснення того, що відкриється після оплати.'))],
      note=L('The numbers don’t prove why people don’t buy, but together with the audit they became the argument to focus on the first encounter with the plan.','Цифри не доводять причину відмов від покупки, але разом з аудитом стали аргументом зосередитися на першому знайомстві з планом.')))

  body += sec('Data quality','ts-data', L('<h2>Checking data quality first</h2>','<h2>Спочатку – перевірка якості даних</h2>') + '<div class="txt">' + L(
    '<p>On 20 July several parts of the product changed at once: registration, the cookie banner and the edit button. The 90-day statistics combined different versions of the user journey.</p><p>I asked for separate cuts before and after the changes. I also found that the existing events didn’t cover working with the table – the page’s main tool. I prepared a list of 7 priority and 4 additional events.</p>',
    '<p>20 липня змінили одразу кілька частин продукту: реєстрацію, кукі-банер і кнопку редагування. Статистика за 90 днів поєднувала різні версії користувацького шляху.</p><p>Я запросила окремі зрізи до й після змін. Також виявила, що наявні події не покривають роботу з таблицею – основним інструментом сторінки. Підготувала список із 7 пріоритетних і 4 додаткових подій.</p>') + '</div>')

  P_, S_, E_ = L('Problem','Проблема'), L('What I suggested','Що запропонувала'), L('What it should change','Що це має змінити')
  reg_rows = [
    (L('The default costs more than the intent: a person taps «Unlock my Milan trip», and the main button on the pricing page is the 5-trip pack at $9.99, while the single trip at $3.99 sits to the left without emphasis.',
       'Дефолт дорожчий за намір: людина тисне «Unlock my Milan trip», а основна кнопка на тарифах – пак за $9.99, тоді як окремий трип за $3.99 стоїть лівою карткою без акценту.'),
     L('A run through production plus the non-buyers cut: 49 clicks on Unlock trip against 5 on Buy this trip and 1 on View Plans.',
       'Прохід продакшну плюс зріз non-buyers: 49 кліків по Unlock trip проти 5 по Buy this trip і 1 по View Plans.'),
     L('Make the single trip the visual default and keep the pack as an upsell below it. An A/B test with no price change and no backend work.',
       'Зробити візуальним дефолтом окремий трип, а пак лишити апселом під ним. A/B-тест без зміни цін і без роботи з бекендом.'), '1'),
    (L('The AI suggestions ignore the typed request: «hotel» in the field, Culture in the category – and the answer is four museums and a church.',
       'AI-підказки не чують текстовий запит: у полі введено «hotel», у категорії – Culture, а у відповіді чотири музеї й церква.'),
     L('The full modal cycle plus 90 days of data: a median of 11 seconds from opening to Generate, 28% press «Try different preferences», and 40% close it without running anything.',
       'Повний цикл модалки плюс дані за 90 днів: медіана 11 секунд від відкриття до Generate, 28% тиснуть «Try different preferences», 40% закривають, нічого не запустивши.'),
     L('Either drop the field or make it lead and show what was taken into account. And don’t spend a try on a retry after a bad result.',
       'Або прибрати поле, або зробити його провідним і показувати, що саме враховано. І не списувати спробу за повтор після невдалого результату.'), '1'),
    (L('The tour teaches what isn’t available: nine steps on editing rows, swapping stops with AI and adding days – on a plan where one day is open.',
       'Тур пояснює те, що недоступне: девʼять кроків про редагування рядків, заміну зупинок через AI й додавання днів – на плані, де відкритий один день.'),
     L('Three runs through the tour plus 90 days: 318 starts, 217 skips, 88 completions. Two funnels show the tour adds no purchases – 2 of 88 who finished bought, against 7 of 225 who closed it.',
       'Три проходження туру плюс дані за 90 днів: 318 стартів, 217 пропусків, 88 завершень. Дві воронки показують, що тур не додає покупок: серед тих, хто завершив, купили 2 із 88, серед тих, хто закрив – 7 із 225.'),
     L('Cut the tour down to what is available now and show the rest at the moment of unlocking.',
       'Скоротити тур до того, що доступно зараз, а решту показати в момент розблокування.'), '2'),
    (L('The Booking banner looks for a room for two when the trip was created for four: the header says «4 travelers», the banner below says «2 travelers».',
       'Банер Booking шукає житло на двох, коли подорож створена на чотирьох: у шапці «4 travelers», а в банері нижче – «2 travelers».'),
     L('Three screenshots in a row after the trip was created. This is the only partner link on the page.',
       'Три знімки поспіль після створення подорожі. Це єдиний партнерський перехід на сторінці.'),
     L('Pass every traveller to the search, children included. A question for development – no design needed.',
       'Передавати в пошук усіх мандрівників, включно з дітьми. Питання до розробки, дизайн тут не потрібен.'), '1'),
  ]
  reg_tbl = ('<table class="mtable rtable"><thead><tr>'
             f'<th>{L("Problem","Проблема")}</th><th>{L("How I know","Як дізналася")}</th>'
             f'<th>{L("What I suggested","Що запропонувала")}</th><th>{L("Pr.","Пр.")}</th>'
             '</tr></thead><tbody>'
             + ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a, b, c, d in reg_rows)
             + '</tbody></table>')
  body += sec('Audit','ts-register',
    L('<h2>What one of the thirty problems looks like</h2>','<h2>Який вигляд має одна з тридцяти проблем</h2>') + '<div class="txt">' + L(
      '<p>Every entry in the register stands on its own: what is wrong, how I know it, and what to do – a concrete fix, not a direction. The grey line under each one carries the priority, the effort and the source of the evidence. Priority 1 means confirmed and needing neither new data nor a change to the architecture; of the thirty entries, eighteen were priority 1.</p><p>Four of them below.</p>',
      '<p>Кожен запис реєстру самодостатній: що саме не працює, звідки я це знаю і що пропоную зробити – конкретне рішення, а не напрямок. Сірий рядок під записом несе пріоритет, оцінку зусиль і джерело доказу. Пріоритет 1 – підтверджено і не потребує ні нових даних, ні переробки архітектури; із тридцяти записів таких вісімнадцять.</p><p>Нижче чотири з них.</p>')
    + '</div>' + reg_tbl)

  body += sec('Decisions','ts-decisions',
    blk(L('Decision','Рішення'),1, L('Explain the budget before unlocking','Пояснити бюджет до розблокування'), [
      (P_, L('In a test seven-day trip to Milan, €386 showed before payment and €2 456 after. I recalculated the costs: the initial sum covered only the first day for two people – about 16% of the full estimate. In the interface it looked like the budget for the whole trip. The developer confirmed: days 2–7 are generated only after payment.',
             'У тестовій семиденній подорожі до Мілана до оплати відображалося €386, після – €2 456. Я перерахувала витрати: початкова сума охоплювала лише перший день для двох людей – близько 16% повної оцінки. В інтерфейсі вона виглядала як бюджет усієї подорожі. Розробник підтвердив: дні 2–7 генеруються лише після оплати.')),
      (S_, L('Label the initial sum as the budget of the open day. After payment, show the generation state, and the total budget once the calculation is done.','Позначати початкову суму як бюджет відкритого дня. Після оплати показувати стан генерації, а загальний бюджет – після завершення розрахунку.'))],
      ('<figure class="bchart" role="img" aria-label="' + L('Estimated cost of the test trip: €386 before unlocking, €2 456 after','Оцінка витрат на тестову подорож: €386 до розблокування, €2 456 після') + '">'
       '<div class="bc-row"><span class="bc-l">' + L('Before unlocking · 1 day','До розблокування · 1 день') + '</span><span class="bc-bar" style="--w:15.7%"><b>€386</b></span></div>'
       '<div class="bc-row"><span class="bc-l">' + L('After unlocking · 7 days','Після розблокування · 7 днів') + '</span><span class="bc-bar bc-full" style="--w:100%"><b>€2 456</b></span></div>'
       '<figcaption>' + L('The first sum covered about 16% of the full estimate','Перша сума охоплювала близько 16% повної оцінки') + '</figcaption></figure>') +
      ('<figure class="shot"><div class="shot-fr">'
         '<span class="shot-bar" aria-hidden="true"><i></i><i></i><i></i>'
         '<em>tripstone.app/trips/milan-september</em></span>'
         f'<span class="shot-im"><img src="../{AP}assets/cases/tripstone/d1-locked.webp" '
         'width="2160" height="1000" loading="lazy" decoding="async" alt="'
         + L('The proposed plan page before unlocking: the budget of the open day and days 2–7 locked',
             'Запропонована сторінка плану до розблокування: бюджет відкритого дня й замкнені дні 2–7')
         + '">'
         '<b class="mk" style="--x:29.4%;--y:30.4%;--w:23.4%;--h:10.2%"><i>1</i></b>'
         '<b class="mk" style="--x:19.9%;--y:43%;--w:78.4%;--h:11.4%"><i>2</i></b>'
         '</span></div><figcaption>'
         '<span class="cap-l">' + L('1 – the sum is labelled as the budget of the open day, not of the whole trip','1 – сума підписана як бюджет відкритого дня, а не всієї подорожі') + '</span>'
         '<span class="cap-l">' + L('2 – days 2–7 are shown locked, so it is clear they are generated after payment','2 – дні 2–7 показані замкненими: видно, що вони генеруються після оплати') + '</span>'
         '</figcaption></figure>'))
    + blk(L('Decision','Рішення'),2, L('Keep the table and improve navigation','Зберегти таблицю й покращити навігацію'), [
      (P_, L('Days behaved differently: the first open, the second a blurred teaser, the rest locked. Repeated blocks made a long trip hard to scan, and the map didn’t show all stops.','Дні мали різну поведінку: перший відкритий, другий – розмитий тизер, наступні – замкнені. Повторювані блоки ускладнювали перегляд довгої подорожі, а карта не показувала всі зупинки.')),
      (L('What I researched','Що дослідила'), L('I compared competitors across 15 areas and looked at patterns from Airtable, Notion and Linear. The table turned out to be a strong base for editing a route, worth keeping.','Порівняла конкурентів за 15 напрямками та розглянула патерни Airtable, Notion і Linear. Таблиця виявилася сильною основою для редагування маршруту, яку варто зберегти.')),
      (S_, L('One table grouped by day, with a link between a row and its marker on the map. Keep dragging stops, route segments and weather, and cut repeated elements.','Одну таблицю з групуванням за днями та зв’язком між рядком і маркером на карті. Зберегти перетягування зупинок, відрізки маршруту й погоду, а повторювані елементи скоротити.'))],
      ('<figure><div class="ba" style="--p:50%;aspect-ratio:2240/1400" tabindex="-1">'
         f'<img class="ba-a" src="../{AP}assets/cases/tripstone/ts-after-plan.webp" alt="'
         + L('Proposed: the Plan Page after the redesign','Пропозиція: Plan Page після редизайну')
         + '" width="2240" height="1400" loading="lazy" decoding="async">'
         f'<img class="ba-b" src="../{AP}assets/cases/tripstone/ts-before-plan.webp" alt="'
         + L('Now: the Plan Page as it works today','Зараз: Plan Page у поточному вигляді')
         + '" width="2240" height="1400" loading="lazy" decoding="async">'
         '<span class="ba-tag l">' + L('Now','Зараз') + '</span>'
         '<span class="ba-tag r">' + L('Proposed','Пропозиція') + '</span>'
         '<span class="ba-line" aria-hidden="true"><i>‹ ›</i></span>'
         '<input type="range" min="0" max="100" step="1" value="50" aria-label="'
         + L('Compare: now and proposed','Порівняння: зараз і пропозиція') + '">'
         '</div><figcaption>'
         '<span class="cap-l">' + L('Now: the day as a wide table – time, budget and notes in columns','Зараз: день як широка таблиця – час, бюджет і нотатки колонками') + '</span>'
         '<span class="cap-l">' + L('Proposed: days in one navigation row, compact stops, one map beside the list','Пропозиція: дні в одному рядку навігації, компактні зупинки, одна карта поруч зі списком') + '</span>'
         '</figcaption></figure>'))
    + blk(L('Decision','Рішення'),3, L('Make the purchase and the state after it clear','Зробити покупку й стан після неї зрозумілими'), [
      (P_, L('The interface mixed buying a trip and buying credits. The default offer was a $9.99 pack instead of one trip for $3.99. After unlocking, the credit counter could update only after a reload, and generation of the remaining days wasn’t explained enough.','Інтерфейс змішував покупку подорожі та кредитів. За замовчуванням пропонувався пакет за $9.99 замість однієї подорожі за $3.99. Після розблокування лічильник кредитів міг оновитися лише після перезавантаження, а генерація решти днів не мала достатнього пояснення.')),
      (S_, L('Explain a single purchase through the trip, and a pack through credits. Align names and the description of access, show generation and update the credit balance on time. I prepared a matrix of 11 states so the page’s behaviour could be agreed before detailing the mockups.','Для одиничної покупки пояснювати пропозицію через подорож, для пакета – через кредити. Узгодити назви й опис доступу, показати генерацію та своєчасно оновлювати залишок кредитів. Підготувала матрицю з 11 станів, щоб поведінку сторінки можна було узгодити до деталізації макетів.'))],
      ('<figure class="states">' + ''.join(
        '<div class="st"><p class="st-k">' + k + '</p>'
        f'<span class="shot-im"><img src="../{AP}assets/cases/tripstone/{f}" '
        f'width="2064" height="256" loading="lazy" decoding="async" alt="{k}: {d}"></span>'
        '<p class="st-d">' + d + '</p></div>'
        for f, k, d in (
          ('d3-locked.webp', L('Before the purchase','До покупки'),
           L('€152 for the open day, the rest of the days locked, 3 AI edits','€152 за відкритий день, решта днів замкнена, 3 AI-правки')),
          ('d3-gen.webp', L('Generation','Генерація'),
           L('days fill in one by one, the budget is marked as in progress, AI without a limit','дні заповнюються по черзі, бюджет позначений як «в процесі», AI без ліміту')),
          ('d3-unlocked.webp', L('The full trip','Повний трип'),
           L('€1 064 for the whole trip, every day open','€1 064 за всю подорож, усі дні відкриті'))))
       + '<figcaption>' + L('The same row of the page in three states – it shows what exactly the payment changes','Один і той самий рядок сторінки в трьох станах – видно, що саме змінює оплата') + '</figcaption></figure>')))

  tsp_ = ('<figure class="tsp" data-tsp data-img="../cases/tripstone/proto/" data-l-try="' + L('Try it yourself','Спробувати самій') + '" data-l-auto="' + L('Watch it play','Дивитись автоматично') + '" data-l-pause="' + L('Pause','Пауза') + '" data-l-play="' + L('Play','Грати') + '" data-l-hint="' + L('Tap the screen: ✦ in the side rail, the «Where to» field, the city, «Done», «Create trip», «Unlock full trip», «Pay». Long pages scroll.','Тисни на екран: ✦ у бічній панелі, поле «Where to», місто, «Done», «Create trip», «Unlock full trip», «Pay». Довгі сторінки гортаються.') + '">'
    '<div class="tsp-head"><p class="tsp-k">' + L('Prototype','Прототип') + '</p><p class="tsp-t">' + L('From a ready trip to a new one','Від готового трипу до нового') + '</p>'
    '<p class="tsp-l">' + L('It starts on a ready trip to Paris; from there ✦ opens a side panel to create a trip to Milan. The creation screens are drawn to match the redesign; the Plan Page is from the redesign. The prototype plays on its own; switch to «Try it yourself» to click through it.','Старт – уже готовий трип до Парижа, звідти через ✦ відкривається бічна панель і створюється трип до Мілана. Екрани створення дорисовані під редизайн, Plan Page – з редизайну. Прототип гортається сам, а в режимі «Спробувати самій» його можна проклікати.') + '</p></div>'
    '<div class="tsp-dev" data-dev role="group" aria-label="' + L('TripStone prototype: creating a trip to Milan, generating day 1, payment and the full plan','Прототип TripStone: створення трипу до Мілана, генерація першого дня, оплата і повний план') + '">'
    '<div class="tsp-bar" aria-hidden="true"><span class="dots"><i></i><i></i><i></i></span><span class="url" data-url>tripstone.app/trips/paris-june</span></div>'
    '<div class="tsp-vp"><div class="tsp-stage" data-stage></div></div></div>'
    '<div class="tsp-foot"><ol class="tsp-steps"><li data-s="paris">' + L('Paris · a ready trip','Париж · готовий трип') + '</li><li data-s="where">' + L('Where to','Куди') + '</li><li data-s="dates">' + L('Dates','Дати') + '</li><li data-s="filled">' + L('Create the trip','Створити трип') + '</li><li data-s="gen1">' + L('Day 1 is generating','Генерація дня 1') + '</li><li data-s="locked">' + L('Day 1 for free','День 1 безкоштовно') + '</li><li data-s="pay">' + L('Payment','Оплата') + '</li><li data-s="gen">' + L('Days 2–7 are generating','Генерація днів 2–7') + '</li><li data-s="unlocked">' + L('The full trip','Увесь трип') + '</li></ol>'
    '<div class="tsp-ctl"><button type="button" data-try aria-pressed="false">' + L('Try it yourself','Спробувати самій') + '</button><button type="button" data-pp>' + L('Pause','Пауза') + '</button></div>'
    '<p class="tsp-h" data-hint aria-live="polite"></p></div></figure>'
    f'<script src="../{AP}assets/js/ts-proto.js" defer></script>')
  st_rows = [
    (L('Fills in the trip form','Заповнює форму подорожі'),
     L('The summary updates straight away, without Apply','Підсумок оновлюється одразу, без Apply'),
     L('City not found – what to do next','Місто не знайдено – що робити далі')),
    (L('Registration','Реєстрація'),
     L('Not «the plan is ready» – the plan is still being built','Не «план готовий» – план ще будується'),
     L('Sign-in failed – where to go','Вхід не вдався – куди подітися')),
    (L('The first day is generated','Генерація першого дня'),
     L('What is happening right now and how long it takes','Що саме зараз відбувається і скільки чекати'),
     L('Generation failed – is the form data lost','Генерація впала – чи втрачені дані форми')),
    (L('The plan is ready, day 1 is open','План готовий, день 1 відкритий'),
     L('«1 of 7 days open», «€386 for the first day»','«1 із 7 днів відкрито», «€386 за перший день»'),
     L('Some places have no photo – a neutral placeholder','Частина місць без фото – нейтральна заглушка')),
    (L('Looks at a locked day','Дивиться на закритий день'),
     L('How many stops are inside, and why it is locked','Скільки зупинок усередині, чому закрито'), '–'),
    (L('Taps «unlock»','Натискає «відкрити»'),
     L('Two lists: already free / will be added','Два списки: вже безкоштовно / додасться'), '–'),
    (L('Confirms the purchase','Підтверджує покупку'),
     L('The same word as on the pricing page','Те саме слово, що на сторінці цін'),
     L('Payment failed – was anything charged','Оплата не пройшла – чи списалося')),
    (L('Paid, the days are building','Оплата пройшла, дні будуються'),
     L('«Building the other six days» and how long it takes','«Будуємо решту шести днів» + скільки чекати'),
     L('Some days didn’t build','Частина днів не збудувалась')),
    (L('Every day is open','Усі дні відкриті'),
     L('The total is recalculated, the balance is updated','Сума перерахована, баланс оновлений'),
     L('The total is still being counted – show that','Сума ще рахується – показати це')),
    (L('Asks AI to pick a place','Просить AI підібрати місце'),
     L('How many tries are left, and that they are not money','Скільки спроб лишилось і що це не гроші'),
     L('Wrong result – retry without spending a try','Результат не той – повтор без списання')),
    (L('AI tries are used up','Спроби AI вичерпані'),
     L('When they come back, or what paying gives','Коли відновляться або що дає оплата'), '–'),
  ]
  st_tbl = ('<table class="mtable"><thead><tr>'
            f'<th>{L("Moment","Момент")}</th><th>{L("How we word it","Як підписуємо")}</th>'
            f'<th>{L("If it fails","Якщо збій")}</th></tr></thead><tbody>'
            + ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in st_rows)
            + '</tbody></table>')
  body += sec('States','ts-states',
    L('<h2>The state matrix</h2>','<h2>Матриця станів</h2>') + '<div class="txt">' + L(
      '<p>Each row is a moment a person goes through. The right-hand column is the one that exists nowhere in the product today: what we show when something goes wrong. Across three runs through production I didn’t see a single error state, so part of this matrix had to be designed without a reference.</p>',
      '<p>Кожен рядок – момент, який людина проходить. Права колонка – те, чого сьогодні немає ніде в продукті: що показуємо, коли щось пішло не так. За три проходження продакшну я не побачила жодного стану помилки, тож частину матриці довелося проєктувати без референсу.</p>')
    + '</div>' + st_tbl
    + '<p class="cap-note">' + L('The full matrix also records what the person sees at each moment; here it is trimmed to the wording and the failure.',
                                 'У повній матриці є ще колонка «що людина бачить»; тут вона скорочена до підпису й збою.') + '</p>')

  body += sec('Prototype','ts-proto', tsp_)

  body += sec('Scope','ts-scope', L('<h2>How I set the redesign scope</h2>','<h2>Як визначила обсяг редизайну</h2>') + '<div class="txt">' + L(
    '<p>Within the agreed 12–15 hours, priority went to changes in explanations, order of elements and visibility of actions:</p>',
    '<p>У межах домовлених 12–15 годин пріоритет отримали зміни в поясненнях, порядку елементів і видимості дій:</p>') + L(
    ul(['the partial budget and its update;','unlock terms;','states after payment;','navigation between days;','clear editing actions.']),
    ul(['частковий бюджет та його оновлення;','умови розблокування;','стани після оплати;','навігація між днями;','зрозумілі дії редагування.'])) + L(
    '<p>AI with change comparison and undo, recommendations for free time slots and comments on stops I left for later iterations.</p>',
    '<p>AI з порівнянням змін і скасуванням, рекомендації для вільних проміжків та коментарі до зупинок залишила для наступних ітерацій.</p>') + '</div>')

  rows = [(L('Clarity of the offer','Зрозумілість пропозиції'), L('Plan view → offer opened → successful purchase','Перегляд плану → відкриття пропозиції → успішна покупка')),
          (L('Ease of working with the route','Зручність роботи з маршрутом'), L('First edit, moves between days, map interactions','Перше редагування, переходи між днями, взаємодії з картою')),
          (L('AI usage','Використання AI'), L('Run → result → accept or undo','Запуск → результат → прийняття або скасування')),
          (L('State after payment','Стан після оплати'), L('Generation finished and the budget updated correctly','Завершення генерації та коректне оновлення бюджету'))]
  tbl = f'<table class="mtable"><thead><tr><th>{L("What we check","Що перевіряємо")}</th><th>{L("What we measure","Що вимірюємо")}</th></tr></thead><tbody>' + ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows) + '</tbody></table>'
  body += sec('Measurement','ts-measure', L('<h2>How to check the changes</h2>','<h2>Як перевірити зміни</h2>') + '<div class="txt">' + L(
    '<p>Before implementation, the events need to be agreed and baseline figures recorded. To evaluate the redesign I suggested tracking:</p>',
    '<p>Перед впровадженням потрібно узгодити події та зафіксувати базові показники. Для оцінки редизайну запропонувала відстежувати:</p>') + '</div>' + tbl + '<div class="txt">' + L(
    '<p>Separately, when testing the scenarios, it’s worth finding out whether people understand what the budget includes and what exactly opens after purchase.</p>',
    '<p>Окремо на перевірці сценаріїв варто з’ясувати, чи розуміють люди, що входить у бюджет і що саме відкривається після покупки.</p>') + '</div>')

  body += sec('Outcome','ts-outcome', L('<h2>Result and takeaways</h2>','<h2>Результат і висновки</h2>') + '<div class="txt">' + L(
    '<p>Discovery turned the general request “simplify the Plan Page” into a concrete redesign plan:</p>',
    '<p>Дискавері перетворило загальний запит «спростити Plan Page» на конкретний план редизайну:</p>') + L(
    ul(['30 problems with evidence and recommendations;','a proposed structure with 7 element moves;','a matrix of 11 interface states;','7 items for development;','priorities for extending tracking.']),
    ul(['30 проблем із доказами та рекомендаціями;','запропонована структура з 7 переміщеннями елементів;','матриця з 11 станів інтерфейсу;','7 пунктів для розробки;','пріоритети для розширення трекінгу.'])) + L(
    '<p>The most important thing for me was matching the numbers with what actually happens in the product. The low AI usage figure turned out to be unreliable because of tracking, and the budget gap was a consequence of generation after payment. These checks changed both how the problems were framed and the proposed solutions.</p><p>In my next project I’d check event coverage and the product’s change history at the very start of the analysis – before interpreting percentages.</p><p><b>Next stage:</b> agree the purchase model and scope of changes, finish the mockups and test the key scenarios. The redesign’s effect on conversion and plan usage can be measured after implementation.</p>',
    '<p>Найважливішим для мене було зіставити цифри з тим, що реально відбувається в продукті. Низький показник використання AI виявився ненадійним через трекінг, а різниця бюджету – наслідком генерації після оплати. Ці перевірки змінили і постановку проблем, і запропоновані рішення.</p><p>У наступному проєкті я перевіряла б покриття подіями та історію змін продукту ще на початку аналізу – до інтерпретації відсотків.</p><p><b>Наступний етап:</b> узгодити модель покупки й обсяг змін, завершити макети та перевірити ключові сценарії. Вплив редизайну на конверсію й використання плану можна буде оцінити після впровадження.</p>') + '</div>')
  o += f'<div class="wrap"><article class="case case-body" id="view-tripstone">\n{body}</article></div>\n' + next_row(slug) + '</main>\n'
  return o + footer('../')

def asvida():
  slug = 'asvida'
  def L(en, ua): return ua if UA else en
  def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
  def fig(f, alt, cap):
    if not UA and os.path.exists(f'{SITE}/assets/cases/asvida/' + f.replace('.webp', '-en.webp')): f = f.replace('.webp', '-en.webp')
    w, h = Image.open(f'{SITE}/assets/cases/asvida/{f}').size
    return f'<figure><img class="gl" src="../{AP}assets/cases/asvida/{f}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"><figcaption><span>{cap}</span></figcaption></figure>'
  def dec(n, title, rows, figs=''):
    dl = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)
    return f'<div class="d2"><span class="label num">{n:02d}</span><h3>{title}</h3><dl class="d2-dl">{dl}</dl>{figs}</div>'
  P_, D_, C_ = L('Problem','Проблема'), L('Decision','Рішення'), L('What changed','Що змінилося')
  o = case_head(slug)
  meta = [(L('Role','Роль'), L('Product designer · led the design on my own','Продуктова дизайнерка · самостійно вела дизайн')),
          (L('Responsibility','Відповідальність'), L('Audit, market analysis, structure, UI, accessibility, styles, components and handoff','Аудит, аналіз аналогів, структура, UI, доступність, стилі, компоненти та передача')),
          (L('Platforms','Платформи'), 'Desktop · Tablet · Mobile'),
          (L('Period','Період'), L('August – October 2026','Серпень – жовтень 2026'))]
  o += '<main id="main">\n' + hero(L('ODA','АСВІДА'), L(
    'I designed the website of a civil society organisation: from the audit and structure to the responsive interface, styles, components and handoff to Webflow. The main tasks: present the organisation’s work clearly, help people find the right project and get in touch about cooperation.',
    'Спроєктувала сайт громадської організації: від аудиту й структури до адаптивного інтерфейсу, стилів, компонентів і передачі у Webflow. Основні задачі – зрозуміло представити діяльність організації, допомогти знайти потрібний проєкт і звернутися щодо співпраці.'), meta, slug)
  short = ('<dl class="in-short">'
    f'<div><dt>{L("Problem","Проблема")}</dt><dd>' + L('A potential partner arrives with specific questions – what the organisation does, which projects it runs, who it works with and how to reach it. At the start there was a Wix site, initial mockups of three pages and approved texts that didn’t line up with each other.',
      'Потенційний партнер приходить на сайт із конкретними питаннями – чим організація займається, які проєкти веде, з ким співпрацює і як до неї звернутися. На старті були сайт на Wix, початкові макети трьох сторінок і погоджені тексти, які між собою не сходилися.') + '</dd></div>'
    f'<div><dt>{L("What I did","Що зробила")}</dt><dd>' + L('Audited the live site, compared it with seven similar organisations, rebuilt the structure, and designed the pages and components for three screen sizes. Checked the contrast myself and handed the build 12 accessibility requirements.',
      'Проаудитувала чинний сайт, порівняла із сімома організаціями-аналогами, перебудувала структуру і спроєктувала сторінки й компоненти для трьох розмірів екрана. Контраст перевіряла сама й передала у верстку 12 вимог доступності.') + '</dd></div>'
    f'<div><dt>{L("Result","Результат")}</dt><dd>' + L('The site runs on opendataassociation.org. The team adds projects, news and reports themselves through the CMS. I handed over the design, the styles and the spec; I didn’t do the build.',
      'Сайт працює на opendataassociation.org. Проєкти, новини й звіти команда додає сама через CMS. Дизайн, стилі й специфікацію передала у верстку – верстку робила не я.') + '</dd></div></dl>'
    '<div class="metrics">'
    f'<div class="metric"><b>26</b><span>{L("problems found in the audit","проблем виявлено під час аудиту")}</span></div>'
    f'<div class="metric"><b>12</b><span>{L("accessibility requirements handed to the build","вимог доступності передано у верстку")}</span></div>'
    f'<div class="metric"><b>21</b><span>{L("colour pairs checked for contrast","кольорову пару перевірено на контраст")}</span></div></div>')
  o += visual_cover(slug)
  o += '<div class="wrap short-wrap">' + sec('In short', 'as-short', short, True) + '</div>\n'

  body = sec('Context', 'as-context', L('<h2>The site has to help people understand the organisation and its work</h2>','<h2>Сайт має допомагати зрозуміти організацію та її роботу</h2>') + '<div class="txt">' + L(
    '<p>The Open Data Association (ODA) works with open data, anti-corruption projects and training. For a potential partner the site has to answer specific questions: what the organisation does, which projects it runs, who it works with and how to reach it.</p><p>At the start there was a site on Wix, initial mockups of three pages and approved texts. My task was to bring these materials together and take the design all the way to handoff.</p>',
    '<p>АСВІДА працює з відкритими даними, антикорупційними проєктами й навчанням. Для потенційного партнера сайт має відповідати на конкретні питання: чим займається організація, які проєкти реалізує, з ким співпрацює та як до неї звернутися.</p><p>На старті були сайт на Wix, початкові макети трьох сторінок і погоджені тексти. Моєю задачею було узгодити ці матеріали та довести дизайн до передачі в розробку.</p>') + '</div>')

  body += sec('Audit', 'as-audit', L('<h2>26 problems – and a clear order of work</h2>','<h2>26 проблем – і чіткий порядок роботи</h2>') + '<div class="txt">' + L(
    '<p>I compared the live site, the mockups and the content matrix. I found 26 problems, 6 of which got the highest priority.</p><p>Three things affected the structure and interaction the most:</p>',
    '<p>Я зіставила чинний сайт, макети й контент-матрицю. Виявила 26 проблем, із яких 6 отримали найвищий пріоритет.</p><p>На структуру та взаємодію найбільше впливали три речі:</p>') + L(ul([
      '<b>The navigation didn’t match the content.</b> The header and footer had different sets of items, and some links were duplicated.',
      '<b>16 links had no accessible name.</b> With a screen reader, project and blog cards couldn’t be told apart by name.',
      '<b>The form needed work.</b> The initial mockups lacked the approved consent checkbox and interaction states.']),
    ul([
      '<b>Навігація не відповідала контенту.</b> Шапка й футер містили різні набори пунктів, частина посилань дублювалася.',
      '<b>16 посилань не мали доступного імені.</b> Картки проєктів і блогу неможливо було розрізнити за назвою через екранний читач.',
      '<b>Форма потребувала доопрацювання.</b> У початкових макетах бракувало погодженого чекбокса згоди та станів взаємодії.'])) + L(
    '<p>The audit set the priorities: structure, access to content and the form first, then component consistency and visual details.</p>',
    '<p>Аудит став основою пріоритетів: спочатку структура, доступ до контенту й форма, потім узгодженість компонентів і візуальні деталі.</p>') + '</div>'
    + fig('m-audit.webp', L('Audit summary','Зведення аудиту'), L('Audit summary: problems by priority and what to fix first','Зведення аудиту: проблеми за пріоритетом і що робити першим')))

  an_rows = [
    ('Transparency International Ukraine', L('Yes','Так'), L('Yes','Так'), L('Yes','Так'), '6'),
    (L('Anti-Corruption Action Centre','Центр протидії корупції'), L('Yes','Так'), L('Yes','Так'), '—', '8'),
    (L('CEDEM','ЦЕДЕМ'), L('Yes','Так'), '—', L('Yes','Так'), '3'),
    ('RISE Ukraine', '—', '—', L('Yes','Так'), '4'),
    ('Open Contracting Partnership', L('Yes','Так'), L('Yes','Так'), '—', '~10 + 7'),
    ('Open Data Institute', L('Under Key documents','У Key documents'), '—', L('Yes','Так'), '4'),
    ('Open Knowledge Foundation', '—', L('Yes, Funders','Так, Funders'), L('Yes','Так'), '5')]
  an_tbl = ('<table class="mtable atable"><thead><tr>'
            f'<th>{L("Organisation","Організація")}</th><th>{L("Annual reports","Річні звіти")}</th>'
            f'<th>{L("Finances, donors","Фінанси, донори")}</th><th>{L("Governing bodies","Органи управління")}</th>'
            f'<th>{L("Filter categories","Категорій")}</th></tr></thead><tbody>'
            + ''.join(
              f'<tr><td>{a}</td>'
              f'<td data-l="{L("Annual reports","Річні звіти")}">{b}</td>'
              f'<td data-l="{L("Finances, donors","Фінанси, донори")}">{c}</td>'
              f'<td data-l="{L("Governing bodies","Органи управління")}">{d}</td>'
              f'<td data-l="{L("Filter categories","Категорій")}">{e}</td></tr>' for a, b, c, d, e in an_rows)
            + '</tbody></table>')

  body += sec('Market', 'as-market', L('<h2>What information a potential partner needs to see</h2>','<h2>Яку інформацію потрібно показати потенційному партнеру</h2>') + '<div class="txt">' + L(
    '<p>Three questions were still open in the content matrix and were holding up approval of the structure: what belongs in the “Resources” section, whether the site needs financial transparency, and how to group the projects. I took them to seven Ukrainian and international organisations working on open data and public oversight, and looked at what each one keeps in its top-level navigation.</p>',
    '<p>У контент-матриці лишалися відкритими три питання, які блокували затвердження структури: що має бути в розділі «Ресурси», чи потрібна на сайті фінансова прозорість і як групувати проєкти. Я винесла їх на сім українських і міжнародних організацій у сфері відкритих даних та громадського контролю й дивилася, що кожна тримає в навігації верхнього рівня.</p>') + '</div>'
    + an_tbl + '<div class="txt">' + L(
    '<p>Annual reports are in the navigation of five organisations out of seven, finances or a donor list in four, governing bodies in four. Grouping by topic is used in all seven – not one organisation sorts projects by date or by donor, so the principle chosen in the mockup was right.</p><p>The difference showed up in the number of filter categories: three to eight in six of the seven, all fitting on one line. The mockup had thirteen, so the tabs had to be scrolled with arrows.</p><p>From this came what the site should carry: the donor, period and status of a project, reports and documents, a clear path to cooperation. Separately, I suggested adding governing bodies and founding documents to the information about the organisation.</p>',
    '<p>Річні звіти є в навігації у п’яти організацій із семи, фінанси або перелік донорів – у чотирьох, органи управління – у чотирьох. Групування за темою – у всіх семи: жодна не сортує проєкти за датою чи за донором, тож принцип, обраний у макеті, був правильний.</p><p>Різниця виявилася в кількості категорій фільтра: у шести організаціях із семи їх від трьох до восьми, і всі вміщаються в один рядок. У макеті було тринадцять, через що таби доводилося прокручувати стрілками.</p><p>Звідси склад інформації для сайту: донор, період і статус проєкту, звіти та документи, зрозумілий шлях до співпраці. Окремо запропонувала доповнити інформацію про організацію органами управління й установчими документами.</p>') + '</div>')

  body += sec('Decisions', 'as-decisions',
    dec(1, L('Build the navigation around a clear structure','Зібрати навігацію навколо зрозумілої структури'), [
      (P_, L('The menu mixed home-page sections with separate pages, and the footer duplicated links.','Меню змішувало секції головної та окремі сторінки, а футер дублював посилання.')),
      (D_, L('I designed the home page with anchor navigation. The blog, articles, reports and the privacy policy got their own pages. Project details open in a modal.','Спроєктувала головну з якірною навігацією. Блог, статті, звіти й політика конфіденційності отримали окремі сторінки. Деталі проєкту відкриваються в модальному вікні.')),
      (C_, L('Every type of content has its place and way in. In a project the key information – donor, period, directions and status – comes before the full description.','Для кожного типу контенту визначено місце й спосіб переходу. У проєкті ключова інформація – донор, період, напрями та статус – стоїть перед докладним описом.'))],
      fig('m-sitemap.webp', L('Sitemap','Карта сайту'), L('Sitemap: anchor sections, CMS pages, the project modal and external links','Карта сайту: секції-якорі, сторінки CMS, модальне вікно проєкту й зовнішні посилання')))
    + dec(2, L('Separate project navigation from project tags','Розділити навігацію проєктами та їхні теги'), [
      (P_, L('In the materials, six projects had 13 different tags. Using all of them in the filter overloaded the navigation.','У матеріалах шість проєктів мали 13 різних міток. Використання всіх міток у фільтрі перевантажувало навігацію.')),
      (D_, L('In the final interface the filter has five tabs, including “All projects”. Detailed attributes stay as tags on the cards.','У фінальному інтерфейсі фільтр містить п’ять табів, включно з «Усі проєкти». Детальні характеристики залишаються тегами на картках.')),
      (L('Next step','Подальший розвиток'), L('I suggested tying the filter to the organisation’s four strategic directions. That keeps a stable set of categories as the number of projects grows.','Запропонувала прив’язати фільтр до чотирьох стратегічних напрямів організації. Це дозволить зберігати стабільний набір категорій зі зростанням кількості проєктів.'))],
      fig('m-projects3.webp', L('Projects filter','Фільтр проєктів'), L('Projects: five filter tabs above the cards, detailed attributes as tags on the card itself','Проєкти: п’ять табів фільтра над картками, детальні характеристики – тегами на самій картці')))
    + dec(3, L('Match the call to action to the cooperation scenario','Узгодити заклик до дії зі сценарієм співпраці'), [
      (P_, L('The “Support” button could suggest a donation, while the form is meant for cooperation requests.','Кнопка «Підтримати» могла створювати очікування пожертви, хоча форма призначена для звернень щодо співпраці.')),
      (D_, L('I used “Join” as the way to the form. I added a choice of cooperation type, consent to data processing and clear error messages.','Використала «Долучитися» як перехід до форми. Передбачила вибір типу співпраці, згоду на обробку даних і зрозумілі повідомлення про помилки.')),
      (L('What changed in the design','Що змінилося в дизайні'), L('The button matches the next step, and the form has defined states for fields, the checkbox and focus. Errors are explained in text next to the field.','Кнопка відповідає наступному кроку, а форма має визначені стани полів, чекбокса й фокуса. Помилки пояснюються текстом поряд із полем.'))],
      fig('b-contact.webp', L('Cooperation form','Форма співпраці'), L('Cooperation form: the cooperation type and consent to personal data processing','Форма співпраці: тип співпраці й згода на обробку персональних даних'))))

  body += sec('Pages', 'as-pages', L('<h2>The home page block by block, the blog and an article</h2>','<h2>Головна по блоках, блог і стаття</h2>') + '<div class="txt">' + L(
    '<p>The home page is one page with nine anchor sections. Two of them below: the one that sets the paths through the site, and the one the project filter is meant to grow into.</p>',
    '<p>Головна – одна сторінка з дев’ятьма секціями-якорями. Нижче два з них: той, що задає шляхи сайтом, і той, у який має перерости фільтр проєктів.</p>') + '</div>'
    + fig('b-hero.webp', L('Hero','Хіро'), L('Hero: a headline about open data and two ways on – learn more about the organisation or go to the projects. A running line of topics below','Хіро: заголовок про відкриті дані й два шляхи – дізнатися більше про організацію або перейти до проєктів. Під ним біжучий рядок тем'))
    + fig('b-directions2.webp', L('Directions','Напрями'), L('Directions: four areas of work with topic tags','Напрями: чотири напрями діяльності з темами-тегами'))
    + '<div class="txt">' + L(
    '<p>The blog and articles are separate CMS pages. The list filters by category; on mobile the filter folds into a dropdown. Every article uses one template: the category in the breadcrumbs, date and reading time, a cover, a callout, sources and “Read also”.</p>',
    '<p>Блог і статті – окремі сторінки CMS. Список фільтрується за категоріями, на мобільному фільтр згортається у випадний список. Кожна стаття зібрана за одним шаблоном: категорія в хлібних крихтах, дата й час читання, обкладинка, блок-виноска, джерела та «Читайте також».</p>') + '</div>'
    + fig('m-blog-page2.webp', L('Blog page on desktop and mobile','Сторінка блогу на десктопі й мобільному'), L('Blog: category filter and article cards, Desktop and Mobile','Блог: фільтр категорій і картки статей, Desktop і Mobile'))
    + fig('m-article2.webp', L('Article page on desktop and mobile','Сторінка статті на десктопі й мобільному'), L('An article built from the CMS template, Desktop and Mobile','Стаття за шаблоном CMS, Desktop і Mobile')))

  body += sec('Accessibility', 'as-a11y', L('<h2>From checking contrast to interaction requirements</h2>','<h2>Від перевірки контрасту до вимог взаємодії</h2>') + '<div class="txt">' + L(
    '<p>I checked 21 colour pairs. Based on the results I changed two tokens and added three new ones for captions, errors and field borders.</p>',
    '<p>Перевірила 21 кольорову пару. За результатами змінила два токени й додала три нові для підписів, помилок і меж полів.</p>') + '</div>'
    + '<ul class="ratios">'
    + ''.join(f'<li><b>{v}</b><span class="aa">AA</span><p>{t}</p></li>' for v, t in [
        (L("4.67:1","4,67:1"), L("captions on the grey background","підписи на сірому фоні")),
        (L("4.80:1","4,80:1"), L("error text on dark","текст помилки на темному")),
        (L("3.12:1","3,12:1"), L("form field border","межа поля форми"))])
    + '</ul>'
    + '<div class="txt">' + L('<p>Separately I prepared 12 requirements for the build: visible focus, accessible card names, keyboard navigation, motion control and text form messages.</p>',
      '<p>Окремо підготувала 12 вимог до реалізації: видимий фокус, доступні імена карток, клавіатурна навігація, керування рухом і текстові повідомлення форми.</p>') + '</div>'
    + fig('m-contrast.webp', L('Colour contrast table','Таблиця контрасту'), L('Contrast of colour pairs from the site’s styles','Контраст кольорових пар зі стилів сайту')))

  body += sec('System', 'as-system', L('<h2>One set of rules for pages and new content</h2>','<h2>Єдині правила для сторінок і нового контенту</h2>') + '<div class="txt">' + L(
    '<p>I put together semantic colour variables, 25 text styles, spacing and components with states. I prepared page blocks for Desktop, Tablet and Mobile.</p><p>For the CMS I described the content structure and the links between collections. For the organisation’s team I prepared three instructions for creating images: article covers, project illustrations and editing staff photos.</p><p>This gives a base for developing the site further while keeping a consistent style.</p>',
    '<p>Зібрала семантичні кольорові змінні, 25 текстових стилів, відступи й компоненти зі станами. Блоки сторінок підготувала для Desktop, Tablet і Mobile.</p><p>Для CMS описала структуру контенту та зв’язки між колекціями. Для команди організації підготувала три інструкції зі створення зображень: обкладинки статей, ілюстрації проєктів і обробка фото співробітників.</p><p>Це дає основу для подальшого розвитку сайту зі збереженням узгодженого стилю.</p>') + '</div>'
    + fig('m-home2.webp', L('Home page on desktop and mobile','Головна на десктопі й мобільному'), L('Home on Desktop and Mobile','Головна на Desktop і Mobile')))

  body += sec('Outcome', 'as-outcome', L('<h2>What shipped, and what I never verified</h2>','<h2>Що вийшло і чого я не перевірила</h2>') + '<div class="txt">' + L(
    '<p>The site runs on opendataassociation.org. The team adds projects, news and reports themselves through the CMS – I built the structure for that into the design.</p><p>The hard part wasn’t drawing pages, it was agreeing on content: what exactly sits on a project card, which statuses it can have, what a person sees when the form doesn’t send. The content was cleared with a lawyer, so some decisions are a compromise between what reads well and what the organisation is allowed to say.</p><p>What I didn’t check: the built scenarios with a keyboard and a screen reader. I measured contrast on the mockups, not on the built site, and I didn’t do the build – so there may be a gap between my requirements and what shipped. That is the first thing I would check if I came back to this project.</p>',
    '<p>Сайт працює на opendataassociation.org. Проєкти, новини й звіти команда додає сама через CMS – структуру під це я закладала в дизайні.</p><p>Найважче було не малювати сторінки, а домовитися про зміст: що саме стоїть на картці проєкту, які статуси в нього бувають, що людина бачить, коли форма не відправилась. Контент узгоджувався з юристкою, тож частина рішень – це компроміс між тим, що зручно читати, і тим, що організація має право написати.</p><p>Чого я не перевірила: реалізовані сценарії з клавіатурою й екранним читачем. Контраст я рахувала на макетах, а не на зверстаному сайті, і верстку робила не я – тож між моїми вимогами й тим, що вийшло, може бути різниця. Це перше, що я б перевірила, якби поверталася до проєкту.</p>') + '</div>')
  o += f'<div class="wrap"><article class="case case-body" id="view-asvida">\n{body}</article></div>\n' + next_row(slug) + '</main>\n'
  return o + footer('../')


def template_page():
  o = head('Case template · Nina Voytovych', 'Case page template', '../', '<link rel="stylesheet" href="../assets/css/case-blocks.css">\n') + nav('../', 'work')
  meta = [('Role','Product Designer'),('Team','Solo / N designers'),('Platform','iOS · Android · Web'),('Status','Live / In development'),('Type','Own project / Freelance / NDA · 2026')]
  o += '<main id="main">\n' + hero('Project name', 'One sentence: what the product is and what changed for the people who use it.', meta)
  o += '<div class="wrap short-wrap">' + sec('In short','tpl-short', lined=True, inner='<dl class="in-short"><div><dt>Problem</dt><dd>What was broken or missing, in one or two sentences.</dd></div><div><dt>What I did</dt><dd>Your role and the work: research, flows, states, system.</dd></div><div><dt>Result</dt><dd>What changed for people, and how you know: tests, production, or still a hypothesis.</dd></div></dl><div class="metrics"><div class="metric"><b>0</b><span>What the number counts, and its source</span></div><div class="metric"><b>0</b><span>What the number counts, and its source</span></div><div class="metric"><b>0</b><span>What the number counts, and its source</span></div></div>') + '</div>\n'
  o += '<div class="case-visual wrap">' + todo('Cover – assets/covers/&lt;slug&gt;.webp, 1320×824 (2688×1168 for a wide one). Devices whole, never cropped. Dark #0E0E13, light #EFEFF1.', True) + '</div>\n'
  body = sec('Context','tpl-context','<h2>The problem in one sentence, in the user’s words</h2><div class="txt"><p>Product, users, your role and the constraints. Three or four sentences.</p></div>')
  body += sec('Research','tpl-research','<h2>The finding that shaped the design</h2><div class="txt"><p>Method and sample size. Only real numbers. No research – no section.</p></div><div class="ab-block ins-block"><span class="label">Survey · N people · key points</span><div class="ins-grid ins-2"><div class="ins"><b>N of N</b><p>Finding</p><span>Supporting detail</span></div><div class="ins"><b>N of N</b><p>Finding</p><span>Supporting detail</span></div></div><p class="ins-note">Limits of the sample.</p></div>')
  body += sec('Structure','tpl-structure','<h2>How the product is put together</h2><div class="txt"><p>Optional: one IA or flow diagram.</p></div>' + todo('Diagram', True))
  body += sec('Decisions','tpl-decisions', decision(1,'The change, not the feature','The evidence that made this necessary.','What you designed.','Where it is: prototype, UI kit, production – and whether it was tested.','What is different for the person now.','<figure>'+todo('One visual per decision, before/after where possible – assets/cases/&lt;slug&gt;/01.webp', True)+'<figcaption><span>Caption: what to notice</span></figcaption></figure>') + decision(2,'Second decision – two or three in total','Why.','What I did.','Status.','Result.'))
  body += sec('States','tpl-states','<h2>States and system</h2><div class="txt"><p>Loading, empty, error, offline and edge cases; tokens and components. Link states to the decisions they explain.</p></div>' + todo('States diagram with “→ Decision 01” links', True))
  body += sec('Outcome','tpl-outcome','<ol class="outcome"><li><span class="n">01</span><p>What worked, or what was measured.</p></li><li><span class="n">02</span><p>What you would do differently, or what was left out on purpose.</p></li><li><span class="n">03</span><p>What is next for the product.</p></li></ol>')
  o += f'<div class="wrap"><article class="case case-body" id="view-template">\n{body}</article></div>\n' + next_row(NDA.TEMPLATE_NEXT) + '</main>\n'
  return o + footer('../')

TYPE_OF = {'gora':'web','asvida':'web'}  # everything else is a product: apps and platforms
def work_index():
  o = head('Projects – Nina Voytovych', 'All case studies by Nina Voytovych, product designer.', '../') + nav('../', 'work')
  cards = ''.join(pcard(p['slug'], '../', level=2).replace('<article class="', f'<article data-type="{TYPE_OF.get(p["slug"], "product")}" class="', 1) for p in VIS)
  n_all = len(VIS); n_web = sum(1 for p in VIS if TYPE_OF.get(p['slug']) == 'web')
  flt = [('all', 'All', n_all), ('product', 'Products', n_all - n_web), ('web', 'Websites & landings', n_web)]
  if n_web == 0: flt = []  # one type only – filters would do nothing
  btns = ''.join(f'<li><button type="button" class="filter" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{lb}<span class="cnt">{n}</span></button></li>' for k, lb, n in flt)
  o += f'''<main id="main"><section class="work work-index wrap">
  <div class="work-head wi-head">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="sl" aria-hidden="true">/</span><span aria-current="page">Projects</span></nav>
    <h1 class="h64">All projects</h1>
    <ul class="filters" role="list" aria-label="Filter projects">{btns}</ul>
  </div>
  <p class="sr-only" aria-live="polite" data-filter-status></p>
  <div class="work-grid">{cards}</div>
</section></main>
'''
  return o + footer('../')

os.makedirs(f'{OUT}/work', exist_ok=True)
def tr(s):
  """Ukrainian and Italian are both built from the English page.
  Ukrainian first applies its replacement pairs, then the same unit dictionary the Italian
  version uses picks up whatever those pairs did not reach."""
  if IT: return IT_TR(s, 'it')
  if not UA: return s
  for a, b in U.TR: s = s.replace(a, b)
  s = IT_TR(s, 'ua')
  for a, b in U.CHROME_UA: s = s.replace(a, b)
  return s.replace('\u02bc', '\u2019')
def write(rel, fn):
  global CUR_REL
  CUR_REL = rel
  open(f'{OUT}/{rel}', 'w').write(PORT.apply(rel, tr(fn()), RLANG))
write('index.html', home)

for slug in cases:
  if slug in NDA.P_SLUGS: continue
  write(f'work/{slug}.html', lambda: build_case(slug))
if NDA.page: write(NDA.PAGE_PATH, lambda: NDA.page(sys.modules[__name__]))
# TripStone and ODA used to be written by hand-built functions of their own; their content
# now lives in the case files with every other case, so the common builder covers them.
# the case template is an internal preview, not part of the published site:
# set SITE_TEMPLATE=1 to write it locally
if not UA and not IT and os.environ.get('SITE_TEMPLATE'): write('work/case-template.html', template_page)
write('work/index.html', work_index)

def not_found():
  o = head('Page not found – Nina Voytovych', 'This page doesn’t exist.', '/') + nav('/', '')
  o += '''<main id="main">
<section class="nf wrap">
  <span class="label">404</span>
  <h1 class="h64">This page doesn’t exist.<br><span lang="uk">Такої сторінки немає.</span></h1>
  <p class="nf-sub">The link may be old, or the case moved. <span lang="uk">Можливо, посилання застаріло або кейс переїхав.</span></p>
  <div class="nf-cta"><a class="btn" href="/">Home · Головна</a><a class="btn btn--line" href="/work/index.html">Projects · Проєкти</a></div>
</section>
</main>
'''
  return o + footer('/')
if not UA and not IT:
  write('404.html', not_found)
  _p = f'{OUT}/404.html'; _s = open(_p).read().replace('/ua/404.html', '/ua/').replace('/it/404.html', '/it/').replace('"/404.html"', '"/"'); open(_p, 'w').write(_s)
print('ok')
PORT.report(RLANG)

# --- root files for the domain: sitemap, robots, CNAME (EN build writes the site root) ---
if not (UA or IT):
  import glob, datetime
  pages = []
  for f in sorted(glob.glob(f'{SITE}/**/*.html', recursive=True)):
    rel = os.path.relpath(f, SITE)
    if rel.startswith('lab-') or '/lab-' in rel or rel == '404.html' or 'case-template' in rel: continue
    if rel.startswith('admin/'): continue   # the admin is not part of the site
    if any(h in rel for h in HIDDEN): continue
    # the sitemap has to name the same URL as the page's own canonical: a language home
    # is the directory, every other page keeps index.html
    url = SITE_URL + ('' if rel == 'index.html' else rel)
    if rel.endswith('/index.html') and rel.count('/') == 1 and rel.split('/')[0] in ('ua', 'it'):
      url = SITE_URL + rel[:-10]
    pages.append(url)
  today = datetime.date.today().isoformat()
  sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in pages) + '</urlset>\n'
  open(f'{SITE}/sitemap.xml', 'w').write(sm)
  open(f'{SITE}/robots.txt', 'w').write(
    f'User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {SITE_URL}sitemap.xml\n')
  if DOMAIN: open(f'{SITE}/CNAME', 'w').write(DOMAIN + '\n')
  elif os.path.exists(f'{SITE}/CNAME'): os.remove(f'{SITE}/CNAME')
