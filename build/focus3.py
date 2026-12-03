# Focus, round 2 (lab): same tabs, bigger living scenes – tree grows, state machine runs, tokens reflow. No mockups.
import json, re

T = {
 'en': dict(
   arch=dict(cap='Numa · structure and one flow', root='Numa', plus='+',
             tabs=[('Home',['Day plan','On watch']),('Records',['Overview','Documents']),('Calendar',['Day · week','Event'])],
             path=['What to add?','For whom','Form','Done'], path_cap='Flow: “+” → saved record'),
   states=dict(cap='Lunora · one screen, nine states', core='Processing', checks=['Checking card','Confirming payment','Almost done'],
             main=[('Success','The ring closes, a tick, next step.'),('Error','What happened and how to fix it. Retry.'),('Timeout','We don’t break the flow – offer to retry.')],
             more=[('Offline','Nothing is lost, we retry when back online.'),('Cancelled','The user left – we say what stays.'),('Limit','Clear limit, clear way around it.'),('Empty','First run: what to do next.')],
             counter='state', of='of'),
   a11y=dict(cap='Open Kharkiv · one token set, four modes', tokens=['background','surface','text','accent'],
             modes=['Light','Dark','Contrast 130%','Dark, contrast 160%'], card=('Transport map','Routes at the stop and arrival times','Open'), contrast='contrast'),
 ),
 'ua': dict(
   arch=dict(cap='Numa · структура й один флоу', root='Numa', plus='+',
             tabs=[('Головна',['План дня','На контролі']),('Медкарти',['Огляд','Документи']),('Календар',['День · тиждень','Подія'])],
             path=['Що додати?','Для кого','Форма','Готово'], path_cap='Флоу: «+» → збережений запис'),
   states=dict(cap='Lunora · один екран, дев’ять станів', core='Обробка', checks=['Перевіряємо картку','Підтверджуємо платіж','Майже готово'],
             main=[('Успіх','Кільце замикається, галочка, наступний крок.'),('Помилка','Що сталося і як виправити. Повторити.'),('Таймаут','Не ламаємо процес – пропонуємо повторити.')],
             more=[('Офлайн','Нічого не губиться, повторимо з мережею.'),('Скасовано','Користувач вийшов – кажемо, що лишається.'),('Ліміт','Зрозумілий ліміт, зрозумілий обхід.'),('Порожньо','Перший запуск: що робити далі.')],
             counter='стан', of='з'),
   a11y=dict(cap='Open Kharkiv · один набір токенів, чотири режими', tokens=['фон','поверхня','текст','акцент'],
             modes=['Світла','Темна','Контраст 130 %','Темна, контраст 160 %'], card=('Мапа транспорту','Маршрути на зупинці й час прибуття','Відкрити'), contrast='контраст'),
 ),
 'it': dict(
   arch=dict(cap='Numa · struttura e un flusso', root='Numa', plus='+',
             tabs=[('Home',['Piano del giorno','Sotto controllo']),('Cartelle',['Panoramica','Documenti']),('Calendario',['Giorno · settimana','Evento'])],
             path=['Cosa aggiungere?','Per chi','Modulo','Fatto'], path_cap='Flusso: “+” → record salvato'),
   states=dict(cap='Lunora · uno schermo, nove stati', core='In corso', checks=['Verifica della carta','Conferma del pagamento','Quasi fatto'],
             main=[('Successo','L’anello si chiude, una spunta, passo successivo.'),('Errore','Cosa è successo e come risolvere. Riprova.'),('Timeout','Non rompiamo il flusso – proponiamo di riprovare.')],
             more=[('Offline','Nulla va perso, riproviamo con la rete.'),('Annullato','L’utente è uscito – diciamo cosa resta.'),('Limite','Limite chiaro, soluzione chiara.'),('Vuoto','Primo avvio: cosa fare dopo.')],
             counter='stato', of='di'),
   a11y=dict(cap='Open Kharkiv · un set di token, quattro modalità', tokens=['sfondo','superficie','testo','accento'],
             modes=['Chiaro','Scuro','Contrasto 130%','Scuro, contrasto 160%'], card=('Mappa dei trasporti','Linee alla fermata e orari di arrivo','Apri'), contrast='contrasto'),
 ),
}

def stage(kind, cfg):
  return (f'<div class="fz-stage" data-fz="{kind}" aria-hidden="true"><svg class="fz" viewBox="0 0 640 440" preserveAspectRatio="xMidYMid meet"></svg>'
          f'<p class="fz-cap">{cfg["cap"]}</p><script type="application/json" class="fz-cfg">{json.dumps(cfg, ensure_ascii=False)}</script></div>')

def apply(html, lang):
  t = T[lang]
  def rep(m):
    kind = m.group(1)
    return stage(kind, t[kind])
  # the Italian page goes through a parser first, which may reorder attributes, so the
  # block is matched by what it is, not by the order its attributes happen to be written in
  html, n = re.subn(r'<div(?=[^>]*\bclass="fs-stage)(?=[^>]*\bdata-fx="(\w+)")[^>]*>.*?</div>\s*(?=<p class="title">)', rep, html, flags=re.S)
  assert n == 3, n
  return html
