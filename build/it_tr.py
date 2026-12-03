# Italian version of the site: built from the English pages, then every text unit
# is swapped for its translation from it_dict.json (unit = the inner HTML of a leaf block).
import json, os, re
from bs4 import BeautifulSoup, NavigableString, Comment

import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
DICT_PATH = _os.path.join(_HERE, 'it_dict.json')
MISSING = set()
INLINE = {'b', 'strong', 'i', 'em', 'a', 'span', 'br', 'code', 'sup', 'sub', 'abbr', 'small', 'mark', 's', 'u', 'time', 'q', 'wbr'}
SKIP = {'script', 'style', 'svg', 'noscript', 'template', 'canvas'}
ATTRS = ('alt', 'aria-label', 'title', 'placeholder', 'data-more', 'data-less', 'data-copied', 'data-l-try', 'data-l-auto', 'data-l-pause', 'data-l-play', 'data-l-hint',
         'data-meta', 'data-body', 'data-t', 'data-label', 'data-cap')
META = {('name', 'description'), ('property', 'og:title'), ('property', 'og:description')}

def _load():
  return json.load(open(DICT_PATH)) if os.path.exists(DICT_PATH) else {}
D = _load()

def norm(s): return re.sub(r'\s+', ' ', s).strip()
def has_text(s): return bool(re.search(r'[A-Za-z]', s))

def tr_text(s):
  """Translate a plain string (3D map data, JS labels). Unknown strings stay as they are."""
  k = norm(s)
  if not has_text(k): return s
  if k in D: return D[k]
  MISSING.add(k); return s

def _pure(el):
  for d in el.descendants:
    if getattr(d, 'name', None) and (d.name not in INLINE or d.name in SKIP): return False
  return True

def units(soup):
  """Yield (kind, node, key): kind 'html' for elements, 'text' for loose strings, 'attr' for attributes."""
  out = []
  def walk(el):
    for ch in list(el.children):
      if isinstance(ch, Comment): continue
      if isinstance(ch, NavigableString):
        if has_text(ch): out.append(('text', ch, norm(str(ch))))
        continue
      if ch.name in SKIP: continue
      if ch.get('translate') == 'no' or 'notranslate' in (ch.get('class') or []): continue
      if ch.name not in INLINE or True:
        if _pure(ch) and has_text(ch.get_text()) and ch.name not in ('br',):
          out.append(('html', ch, norm(ch.decode_contents())))
          continue
      walk(ch)
  body = soup.body or soup
  walk(body)
  for t in soup.find_all(True):
    if t.name in SKIP and t.name != 'svg': continue
    for a in ATTRS:
      v = t.get(a)
      if isinstance(v, str) and has_text(v): out.append(('attr', (t, a), norm(v)))
  if soup.title and has_text(soup.title.get_text()): out.append(('html', soup.title, norm(soup.title.decode_contents())))
  for m in soup.find_all('meta'):
    for k, v in META:
      if m.get(k) == v and has_text(m.get('content', '')): out.append(('attr', (m, 'content'), norm(m['content'])))
  return out

def load_dict(name):
  p = _os.path.join(_HERE, name)
  return json.load(open(p)) if _os.path.exists(p) else {}

DICTS = {'it': D, 'ua': load_dict('ua_dict.json')}

def translate_html(s, lang='it'):
  d = DICTS.get(lang, D)
  soup = BeautifulSoup(s, 'html.parser')
  for kind, node, key in units(soup):
    t = d.get(key)
    if t is None:
      MISSING.add(key); continue
    if kind == 'text':
      lead = re.match(r'^\s*', str(node)).group(0); trail = re.search(r'\s*$', str(node)).group(0)
      node.replace_with(lead + t + trail)
    elif kind == 'attr':
      el, a = node; el[a] = t
    else:
      node.clear()
      frag = BeautifulSoup(t, 'html.parser')
      for c in list(frag.contents): node.append(c)
  return str(soup)

def collect(paths):
  keys = []
  seen = set()
  for p in paths:
    soup = BeautifulSoup(open(p).read(), 'html.parser')
    for kind, node, key in units(soup):
      if key not in seen: seen.add(key); keys.append(key)
  return keys
