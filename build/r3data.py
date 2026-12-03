# Data for the 3D project map (assets/js/radar3d.js). Mirrors the cases on the home radar.
import json

CASES = [  # slug, device, finish, colour, x, y (radar coords, same as NODES in gen2.py)
  ('ulovo', 'phone', 'blue', '#3778B8', 48, -272),
  ('lunora', 'phone', 'black', '#6C58CE', 158, -106),
  ('tripstone', 'laptop', 'silver', '#D07A44', 195, 195),
  ('open-kharkiv', 'phone', 'natural', '#1C7154', -106, 158),
  ('numa', 'android', 'porcelain', '#B5D640', -265, -76),
]
SCREENS = {'ulovo': 4, 'lunora': 4, 'tripstone': 2, 'open-kharkiv': 4, 'numa': 4}

T = {
  'en': {
    'ulovo': dict(n='Ulovo', t='App for anglers', dom='Outdoor', yr='2026', fact='12 flows · 86 screens', role='Freelance',
                  d=['Home: the answer comes first', 'The fish filter changes the whole forecast', 'The forecast works by the water, offline']),
    'lunora': dict(n='Lunora', t='Finance app', dom='FinTech', yr='2025', fact='4 usability tests', role='Own project',
                   d=['Processing explains what is happening', 'Timeout is not Failed', 'A next step in every state']),
    'tripstone': dict(n='TripStone', t='AI travel planner', dom='Travel', yr='2026', fact='UX audit and fixes', role='UX audit',
                      d=['Explain the budget before unlocking', 'Keep the table and improve navigation', 'Make the purchase and the state after it clear']),
    'open-kharkiv': dict(n='Open Kharkiv', t='City app', dom='CivicTech', yr='2025–2026', fact='4 colour modes · text at 160%', role='Team of 2 designers',
                         d=['Home adapts to the person’s state', 'A card status always has a next step', 'Sign-in: a clearer choice and every state']),
    'numa': dict(n='Numa', t='Family health app', dom='HealthTech', yr='2026', fact='11 record types', role='Own product',
                 d=['Home shows the day, not a menu', 'One «+» for 11 record types', 'The health record can go to a doctor']),
  },
  'ua': {
    'ulovo': dict(n='Ulovo', t='Застосунок для рибалок', dom='Outdoor', yr='2026', fact='12 флоу · 86 екранів', role='Фриланс',
                  d=['Головна: відповідь першою', 'Фільтр риби змінює весь прогноз', 'Прогноз працює біля води, без звʼязку']),
    'lunora': dict(n='Lunora', t='Фінансовий застосунок', dom='FinTech', yr='2025', fact='4 юзабіліті-тести', role='Власний проєкт',
                   d=['Processing пояснює, що відбувається', 'Timeout – це не Failed', 'Наступний крок на кожному стані']),
    'tripstone': dict(n='TripStone', t='AI-планувальник подорожей', dom='Travel', yr='2026', fact='UX-аудит і правки', role='UX-аудит',
                      d=['Пояснити бюджет до розблокування', 'Зберегти таблицю й покращити навігацію', 'Зробити покупку й стан після неї зрозумілими']),
    'open-kharkiv': dict(n='Open Kharkiv', t='Міський застосунок', dom='CivicTech', yr='2025–2026', fact='4 колірні режими · текст 160%', role='Команда з 2 дизайнерок',
                         d=['Головна підлаштовується під стан людини', 'Статус картки завжди має наступний крок', 'Вхід: зрозуміліший вибір і всі стани']),
    'numa': dict(n='Numa', t='Медкарта родини', dom='HealthTech', yr='2026', fact='11 типів записів', role='Власний продукт',
                 d=['Головна показує день, а не меню', 'Один «+» для 11 типів записів', 'Медкарту можна віддати лікарю']),
  },
}
STR = {
  'en': dict(title='Project map', hint='Swipe, scroll or ← →', close='Close', prev='Previous case', next='Next case', cases='Cases',
             filters='Filters', dialog='Project map in 3D', all='All', open='Open the case →', read='Read the case →', back='← Back',
             ph='Screens change on their own · drag the device to turn it', ph1='Drag the device to turn it', caseWord='CASE', trigger='Open in 3D'),
  'ua': dict(title='Мапа проєктів', hint='Свайп, колесо або ← →', close='Закрити', prev='Попередній кейс', next='Наступний кейс', cases='Кейси',
             filters='Фільтри', dialog='Мапа проєктів у 3D', all='Усі', open='Відкрити кейс →', read='Читати кейс →', back='← Назад',
             ph='Екрани гортаються самі · потягни пристрій, щоб покрутити', ph1='Потягни пристрій, щоб покрутити', caseWord='КЕЙС', trigger='Відкрити в 3D'),
 'it': {"title": "Mappa del progetto", "hint": "Fai swipe, scorri o usa ← →", "close": "Chiudi", "prev": "Caso precedente", "next": "Caso successivo", "cases": "Casi studio", "filters": "Filtri", "dialog": "Mappa del progetto in 3D", "all": "Tutti", "open": "Apri il caso →", "read": "Leggi il caso →", "back": "← Indietro", "ph": "Le schermate scorrono da sole · trascina per ruotare", "ph1": "Trascina per ruotare", "caseWord": "CASO", "trigger": "Apri in 3D"},
}

def config(lang, url_of, screen_of, fallback, inert=None):
  cases = []
  for k, dev, fin, c, x, y in CASES:
    d = dict(T[lang][k]); d.update(k=k, dev=dev, finish=fin, c=c, x=x, y=y, url=url_of(k), screens=[screen_of(k, i) for i in range(1, SCREENS[k] + 1)])
    cases.append(d)
  return dict(lang=lang, first='ulovo', cases=cases, s=STR[lang], fallback=fallback, inert=inert or [])

def config_json(*a, **kw):
  return json.dumps(config(*a, **kw), ensure_ascii=False).replace('</', '<\\/')
