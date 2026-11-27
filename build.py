"""Write public/index.html from plan.json. Run: python3 build.py"""
import datetime as dt
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
PLAN = json.loads((ROOT / "plan.json").read_text(encoding="utf-8"))

DAYS = ["maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag"]
MONTHS = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
          "augustus", "september", "oktober", "november", "december"]

# date, course, name, time, place
EXAMS = [
    ("2026-12-14", "LOG", "logica II", "ochtend", "test"),
    ("2027-01-07", "META", "metafysica", "08:30–17:00", "mondeling, lokaal 2.21 blandijn"),
    ("2027-01-11", "HK", "historische kritiek", "13:00–17:00", "aud. 5 jeanne wiemer, blandijn"),
    ("2027-01-18", "SPL", "sociale en politieke leerstelsels", "17:30–20:30", "aud. 6, ledeganck"),
    ("2027-01-23", "ETH", "ethiek", "08:30–12:30", "aud. a0.08, mercator a"),
    ("2027-01-25", "GMW", "moderne wijsbegeerte", "08:30–12:30", "aud. a0.08, mercator a"),
    ("2027-01-27", "ANT", "antieke wijsbegeerte", "08:30–12:30", "aud. 3 suzanne lilar, blandijn"),
]
EXAM_CODE = {e[0]: e[1] for e in EXAMS}

METHOD = [
    ("verwerken", "Kopjes en vragen eerst zelf proberen, dan lezen in samenhangende stukken. Boek dicht: schema of kaart uit het hoofd, checken, aanvullen. Begrippen en namen naar Anki."),
    ("ophalen n", "De n-de herhaling, altijd boek dicht: tien minuten alles opschrijven wat je weet of het schema reconstrueren, vergelijken, gaten bijwerken. ‘Ophalen 10'’ vooraan een blok herhaalt kort het vorige stuk."),
    ("toets", "In examenvorm, zonder notities, met tijdslimiet; daarna verbeteren. HK: MC en volzinnen. SPL: kennis-, vergelijkings- en tekstvraag en MC. ETH, GMW, ANT: uitgeschreven antwoorden."),
    ("mc-vragen", "HK: bij elk verwerkt stuk twee MC-vragen met plausibele afleiders, voor de toetsblokken."),
    ("ind. vragen", "SPL: na elk stuk de bijhorende indicatieve vragen in kernpunten (K kennis, V vergelijking); een week later opnieuw, in januari uitgeschreven."),
    ("mondeling", "Eerst kort schriftelijk voorbereiden, dan luidop met timer. Opnemen, herbeluisteren, twee verbeterpunten."),
    ("kaarten", "Argumentkaart (META): perspectief, operatie, metafysisch beeld, deugd. Tekstkaart (GMW): these, kernbegrippen met vindplaats, argumentstappen. Fiche (SPL): visie op staat, mens, religie, vooruitgang. Matrix (ANT): filosoof tegenover kennis, zijn, ziel, ethiek, god. Schema (HK): structuur, geen samenvatting."),
    ("laatste ronde", "De dag vóór een examen: alleen uit het hoofd overlopen, geen nieuwe stof, vroeg slapen. Herstart: een korte, lichte sessie na een examen."),
    ("buffer", "Inhalen wat niet af is; anders Anki of vrij."),
    ("elke dag", "Anki vóór het eerste blok. Een kwartier pauze tussen blokken. Een half uur bewegen. Zeven tot negen uur slaap op vaste uren."),
]

SPAN = re.compile(r"^(\d\d):(\d\d)–(\d\d):(\d\d)$")


def esc(s):
    return html.escape(s, quote=True)


def minutes(t):
    m = SPAN.match(t)
    if not m:
        return 0
    a, b, c, d = map(int, m.groups())
    return (c * 60 + d) - (a * 60 + b)


def hours(total):
    h, m = divmod(total, 60)
    return f"{h}u{m:02d}" if m else f"{h}u"


def time_cell(t):
    if SPAN.match(t):
        return f'<p class="t"><span class="s">{t[:5]}</span><span class="e">{t[6:]}</span></p>'
    return f'<p class="t"><span class="e">{esc(t)}</span></p>'


days = {}
for b in PLAN:
    days.setdefault(b["d"], []).append(b)
first = dt.date.fromisoformat(PLAN[0]["d"])
last = dt.date.fromisoformat(PLAN[-1]["d"])

CSS = """
:root {
  /* Sanzo Wada, A Dictionary of Color Combinations:
     no. 333 lemon yellow, burnt sienna, blue, cobalt green; no. 295 cream yellow, dull violet black */
  --paper: #f4f0e8;
  --ink: #1b1b38;
  --blue: #0f5ed6;
  --sienna: #b12d0a;
  --lemon: #f2d40a;
  --green: #79c097;
  --cream: #f6a93b;
  --ink-2: color-mix(in srgb, var(--ink) 60%, var(--paper));
  --hair: color-mix(in srgb, var(--ink) 14%, var(--paper));
  --display: Futura, "Futura PT", Jost, "Century Gothic", "Avenir Next", system-ui, sans-serif;
  --text: "Avenir Next", Avenir, "Helvetica Neue", system-ui, sans-serif;
  --m: clamp(20px, 6vw, 96px);
  --spine: 10rem;
  --time: 4.5rem;
  --gap: 24px;
  color-scheme: light;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 400 16px/24px var(--text); -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility; }
h1, h2, h3, p, ol, dl, dd { margin: 0; padding: 0; }
ol { list-style: none; }
.wrap { padding-inline: var(--m); max-width: 76rem; }

/* each course keeps one colour */
.META { --c: var(--blue); --on: var(--paper); }
.HK { --c: var(--sienna); --on: var(--paper); }
.SPL { --c: var(--lemon); --on: var(--ink); }
.ETH { --c: var(--green); --on: var(--ink); }
.GMW { --c: var(--cream); --on: var(--ink); }
.ANT, .LOG { --c: var(--ink); --on: var(--paper); }
.ALG { --c: var(--hair); }

/* today, on a field of dull violet black */
.band {
  --ink-2: color-mix(in srgb, var(--paper) 58%, var(--ink));
  --hair: color-mix(in srgb, var(--paper) 16%, var(--ink));
  background: var(--ink); color: var(--paper); padding-block: 28px 72px;
}
.band .ANT, .band .LOG { --c: var(--paper); --on: var(--ink); }
.head { display: flex; justify-content: space-between; align-items: baseline; gap: 24px; padding-bottom: 20px; margin-bottom: 56px; border-bottom: 1px solid var(--hair); font: 500 13px/20px var(--display); letter-spacing: 0.04em; }
.head h1 { font: 700 13px/20px var(--display); letter-spacing: 0.06em; }
.head .meta { display: flex; gap: 24px; color: var(--ink-2); }
.head button { text-align: left; padding: 0; border: 0; background: none; font: inherit; letter-spacing: inherit; color: var(--paper); text-decoration: underline; text-decoration-color: var(--ink-2); text-underline-offset: 4px; cursor: pointer; }
.head button[hidden] { display: none; }
.soon { display: grid; grid-template-columns: var(--spine) minmax(0, 1fr); column-gap: var(--gap); margin: -24px 0 56px; }
.soon[hidden] { display: none; }
.soon h2, .date .lab { font: 700 12px/20px var(--display); letter-spacing: 0.1em; color: var(--cream); }
.soon ol { display: grid; gap: 4px; }
.soon li { display: flex; align-items: flex-start; gap: 12px; font: 500 14px/20px var(--display); letter-spacing: 0.02em; }
.soon li::before { content: ""; flex: none; width: 5px; height: 16px; margin-top: 2px; background: var(--c); }
.band .day { padding: 0; border: 0; }
.band .date b { font-size: 80px; line-height: 0.82; letter-spacing: -0.03em; }
.band .date .dn { margin-top: 12px; }
.band .l { font-size: 17px; line-height: 26px; }
.band .row + .row { margin-top: 24px; }
.row.now .t .s { color: var(--cream); }
.row.now .t .s::after { content: " nu"; font: 700 11px/1 var(--display); letter-spacing: 0.1em; }

/* days */
main { padding-block: 0 96px; }
.day, .xday { display: grid; grid-template-columns: var(--spine) minmax(0, 1fr); column-gap: var(--gap); padding: 32px 0; border-top: 1px solid var(--hair); }
.day.wk { border-top: 3px solid var(--ink); }
main .day.first { border-top: 0; }
.day[hidden] { display: none; }
.date { align-self: start; display: grid; justify-items: start; }
.date span:empty { display: none; }
.date .lab { margin-bottom: 10px; }
.date .wk { margin-bottom: 8px; font: 500 12px/16px var(--display); letter-spacing: 0.06em; color: var(--ink-2); }
.date b { font: 700 36px/1 var(--display); letter-spacing: -0.02em; }
.date .dn { margin-top: 8px; font: 500 13px/18px var(--display); letter-spacing: 0.04em; }
.date .sum { font: 400 12px/18px var(--text); color: var(--ink-2); }
main .day.exam .date { margin: -12px 0 0 -12px; padding: 12px 14px 14px 12px; background: var(--c); color: var(--on); }
main .day.exam .date .wk, main .day.exam .date .sum { color: inherit; opacity: 0.75; }

/* one block: time, a bar in the course colour, what and how */
.row { display: grid; grid-template-columns: var(--time) minmax(0, 40rem); column-gap: var(--gap); }
.row + .row { margin-top: 20px; }
.t { font-variant-numeric: tabular-nums; }
.t .s { display: block; font: 500 16px/24px var(--text); white-space: nowrap; }
.t .e { display: block; font: 400 13px/20px var(--text); color: var(--ink-2); }
.c { padding-left: 16px; border-left: 5px solid var(--c, transparent); }
.k { padding-top: 3px; font: 500 12px/16px var(--display); letter-spacing: 0.06em; color: var(--ink-2); }
.l { margin-top: 3px; font: 500 16px/24px var(--text); text-wrap: pretty; }
.w { margin-top: 3px; font: 400 14px/21px var(--text); color: var(--ink-2); text-wrap: pretty; }
.row.x .l { font-weight: 700; }
.row.free .l { font-style: italic; font-weight: 400; color: var(--ink-2); }

/* exams and method close the page */
.end { margin-top: 48px; border-top: 3px solid var(--ink); }
.end > h2 { padding-top: 16px; font: 700 13px/20px var(--display); letter-spacing: 0.06em; }
.xday:first-of-type { border-top: 0; }
.xday.past { opacity: 0.4; }
.method { display: grid; grid-template-columns: var(--spine) minmax(0, 1fr); column-gap: var(--gap); }
.method dl { display: grid; grid-template-columns: 8.5rem minmax(0, 36rem); gap: 14px var(--gap); padding-top: 16px; }
.method dt { font: 500 13px/21px var(--display); letter-spacing: 0.04em; }
.method dd { font: 400 14px/21px var(--text); color: var(--ink-2); }
footer { padding-bottom: 56px; font: 500 12px/16px var(--display); letter-spacing: 0.06em; color: var(--ink-2); }

@media (max-width: 899px) {
  .band { padding-block: 20px 48px; }
  .head { flex-direction: column; gap: 2px; margin-bottom: 40px; }
  .head .meta { flex-direction: column-reverse; align-items: flex-start; gap: 2px; }
  .soon, .day, .xday, .method { grid-template-columns: minmax(0, 1fr); }
  .soon { margin: -16px 0 40px; }
  .soon h2 { margin-bottom: 8px; }
  .date { display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 10px; margin-bottom: 16px; }
  .date .lab, .date .wk { width: 100%; margin-bottom: 6px; }
  .date b { font-size: 28px; }
  .date .dn { margin: 0; }
  .date .sum { margin-left: auto; }
  .band .date b { font-size: 56px; }
  .band .date .dn { margin: 0; }
  main .day.exam .date { margin: -10px -12px 16px; padding: 10px 12px; }
  .row { grid-template-columns: 3.25rem minmax(0, 1fr); column-gap: 12px; }
  .c { padding-left: 12px; border-left-width: 4px; }
  .method dl { grid-template-columns: minmax(0, 1fr); gap: 0; }
  .method dt { margin-top: 14px; }
}
@media print {
  .band { background: none; color: var(--ink); }
  .day[hidden] { display: grid; }
}
"""

JS = r"""
(() => {
  const d = new Date();
  const p = n => String(n).padStart(2, '0');
  const q = new URLSearchParams(location.search).get('dag');
  const today = /^\d{4}-\d\d-\d\d$/.test(q || '') ? q : `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
  const span = (a, b) => Math.round((new Date(b + 'T12:00') - new Date(a + 'T12:00')) / 864e5);

  const soon = document.getElementById('binnenkort');
  document.querySelectorAll('.xday').forEach(x => {
    x.classList.toggle('past', x.dataset.d < today);
    const n = span(today, x.dataset.d);
    if (n < 1 || n > 7) return;
    const li = document.createElement('li');
    li.className = x.dataset.code;
    li.textContent = `${x.dataset.name}, ${x.dataset.label}, ${n === 1 ? 'morgen' : `over ${n} dagen`}`;
    soon.querySelector('ol').append(li);
    soon.hidden = false;
  });

  const days = [...document.querySelectorAll('main .day')];
  const cur = days.find(s => s.dataset.d >= today) || days[days.length - 1];
  cur.querySelector('.lab').textContent = cur.dataset.d === today ? 'vandaag' : 'eerstvolgende dag';
  document.getElementById('vandaag').append(cur);
  cur.classList.add('today');

  const past = days.filter(s => s.dataset.d < cur.dataset.d);
  const firstShown = () => {
    days.forEach(s => s.classList.remove('first'));
    const f = days.find(s => s !== cur && !s.hidden);
    if (f) f.classList.add('first');
  };
  past.forEach(s => { s.hidden = true; });
  firstShown();
  const more = document.getElementById('voorbij');
  if (past.length) {
    more.hidden = false;
    more.addEventListener('click', () => {
      const show = past[0].hidden;
      past.forEach(s => { s.hidden = !show; });
      more.textContent = show ? 'eerdere dagen verbergen' : 'eerdere dagen';
      firstShown();
    });
  }

  const mark = () => {
    const t = new Date(), m = t.getHours() * 60 + t.getMinutes();
    cur.querySelectorAll('.row[data-t]').forEach(r => {
      const x = /^(\d\d):(\d\d)–(\d\d):(\d\d)$/.exec(r.dataset.t);
      r.classList.toggle('now', cur.dataset.d === today && !q && !!x && m >= x[1] * 60 + +x[2] && m < x[3] * 60 + +x[4]);
    });
  };
  mark();
  setInterval(mark, 60000);
})();
"""

out = []
w = out.append
w('<!doctype html>\n<html lang="nl">\n<head>\n<meta charset="utf-8">\n'
  '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
  '<meta name="robots" content="noindex">\n<meta name="theme-color" content="#1b1b38">\n'
  f'<title>studieplanning</title>\n<style>{CSS}</style>\n</head>\n<body>\n')

w('<header class="band">\n<div class="wrap">\n<div class="head"><h1>studieplanning</h1><p class="meta">'
  '<button type="button" id="voorbij" hidden>eerdere dagen</button>'
  f'<span>{first.day} {MONTHS[first.month - 1]} {first.year} tot {last.day} {MONTHS[last.month - 1]} {last.year}</span></p></div>\n'
  '<section class="soon" id="binnenkort" aria-labelledby="bk" hidden><h2 id="bk">binnenkort</h2><ol></ol></section>\n'
  '<div id="vandaag"></div>\n</div>\n</header>\n<main class="wrap">\n')

prev_week = None
for iso, blocks in days.items():
    d = dt.date.fromisoformat(iso)
    week = d.isocalendar()[1]
    classes = ["day"]
    if week != prev_week:
        classes.append("wk")
    if iso in EXAM_CODE:
        classes += ["exam", EXAM_CODE[iso]]
    wk = f"week {week}" if week != prev_week else ""
    prev_week = week
    study = [b for b in blocks if b["v"] not in ("EXAMEN", "VRIJ")]
    total = sum(minutes(b["t"]) for b in study)
    if iso in EXAM_CODE:
        summary = "examen"
    elif study:
        summary = f"{len(study)} {'blok' if len(study) == 1 else 'blokken'}" + (f" · {hours(total)}" if total else "")
    else:
        summary = "vrij"
    w(f'<section class="{" ".join(classes)}" id="d-{iso}" data-d="{iso}" aria-label="{DAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]}">\n'
      f'<h2 class="date"><span class="lab"></span><span class="wk">{wk}</span><b>{d.day}</b>'
      f'<span class="dn">{DAYS[d.weekday()]} {MONTHS[d.month - 1]}</span><span class="sum">{summary}</span></h2>\n<ol>\n')
    for b in blocks:
        if b["v"] == "VRIJ":
            w(f'<li class="row free"><p class="t"></p><div class="c"><p class="l">{esc(b["l"].lower())}</p></div></li>\n')
            continue
        exam = b["v"] == "EXAMEN"
        code = EXAM_CODE[iso] if exam else b["v"]
        how = f'<p class="w">{esc(b["w"])}</p>' if b["w"] else ""
        label = "examen" if exam else code.lower()
        w(f'<li class="row {code}{" x" if exam else ""}" data-t="{esc(b["t"])}">{time_cell(b["t"])}'
          f'<div class="c"><p class="k">{label}</p><p class="l">{esc(b["l"])}</p>{how}</div></li>\n')
    w('</ol>\n</section>\n')

w('<section class="end" aria-labelledby="examens">\n<h2 id="examens">examens</h2>\n')
for iso, code, name, time, place in EXAMS:
    d = dt.date.fromisoformat(iso)
    label = f"{DAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]}"
    w(f'<section class="xday" data-d="{iso}" data-code="{code}" data-name="{esc(name)}" data-label="{label}">\n'
      f'<h3 class="date"><b>{d.day}</b><span class="dn">{DAYS[d.weekday()]} {MONTHS[d.month - 1]}</span></h3>\n'
      f'<ol><li class="row {code}">{time_cell(time)}<div class="c"><p class="k">{code.lower()}</p>'
      f'<p class="l">{esc(name)}</p><p class="w">{esc(place)}</p></div></li></ol>\n</section>\n')
w('</section>\n')

w('<section class="end method" aria-labelledby="werkwijze">\n<h2 id="werkwijze">werkwijze</h2>\n<dl>\n')
for k, v in METHOD:
    w(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>\n')
w('</dl>\n</section>\n</main>\n<footer class="wrap">kleuren: sanzo wada, combinaties 333 en 295</footer>\n')
w(f'<script>{JS}</script>\n</body>\n</html>\n')

page = "".join(out)
assert "—" not in page
(ROOT / "public" / "index.html").write_text(page, encoding="utf-8")
print(f"public/index.html: {len(days)} days, {len(PLAN)} rows")
