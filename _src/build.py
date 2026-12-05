#!/usr/bin/env python3
"""TeamEntry 사이트를 다섯 언어로 만듭니다. 글은 _src/content/<언어>.json에 있고, 결과는 저장소 맨 위에 씁니다."""
import html, json, math, random, shutil
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
MAIL = "lgw9898@gmail.com"
LANGS = ["en", "ko", "ja", "zh", "fr"]
HTML_LANG = {"en": "en", "ko": "ko", "ja": "ja", "zh": "zh-Hans", "fr": "fr"}
NAME = {"en": "English", "ko": "한국어", "ja": "日本語", "zh": "简体中文", "fr": "Français"}
CSS = "site.css?v=13"

LOGO = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3H3v18h4M17 3h4v18h-4" fill="none" '
        'stroke="currentColor" stroke-width="2.6"/><rect x="9" y="9" width="6" height="6" fill="currentColor"/></svg>')
GLOBE = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6">'
         '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/></svg>')

APPS = [
    dict(slug="daily-todo", icon="daily-todo", appstore="https://apps.apple.com/app/id6475230566"),
    dict(slug="kiku", icon="kiku", appstore="https://apps.apple.com/app/id6839604924",
         play="https://play.google.com/store/apps/details?id=io.github.teamentry.kiku"),
    dict(slug="remote-screen", icon="remote-screen", appstore="https://apps.apple.com/app/id6834323738"),
    dict(slug="link-cloud", icon="link-cloud", appstore="https://apps.apple.com/app/id6842452355", wide="mac.jpg"),
    dict(slug="tunestats", icon="music-statics", soon=True, wide_fixed="tunestats/wide.jpg"),
]


def lemniscate():
    pts = []
    for k in range(361):
        t = math.radians(k)
        d = 1 + math.sin(t) ** 2
        pts.append((500 + 440 * math.cos(t) / d, 180 + 440 * math.sin(t) * math.cos(t) / d))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def stars():
    rnd = random.Random(7)
    out = []
    for k in range(170):
        x, y = rnd.uniform(0, 1600), rnd.uniform(0, 900)
        r = rnd.choice([0.6, 0.8, 0.8, 1.0, 1.2, 1.6])
        tw = ' class="tw"' if k % 9 == 0 else ""
        out.append(f'<circle{tw} cx="{x:.0f}" cy="{y:.0f}" r="{r}" opacity="{rnd.uniform(0.25, 0.9):.2f}" '
                   f'style="animation-delay:{rnd.uniform(0, 6):.1f}s"/>')
    return "".join(out)


INF, STARS = lemniscate(), stars()


def shots(slug, lang):
    for l in (lang, "en"):
        d = ROOT / "img" / slug / l
        files = sorted(p.name for p in d.glob("*.jpg") if p.name != "mac.jpg") if d.is_dir() else []
        if files:
            return [f"img/{slug}/{l}/{f}" for f in files]
    return []


def wide(a, lang):
    if a.get("wide_fixed"):
        return "img/" + a["wide_fixed"]
    for l in (lang, "en"):
        if a.get("wide") and (ROOT / "img" / a["slug"] / l / a["wide"]).exists():
            return f"img/{a['slug']}/{l}/{a['wide']}"
    return None


def fill(s, c):
    contact = (f'<section class="contact-card"><div><h2>{c["ui"]["contact_title"]}</h2><p>{c["ui"]["contact_body"]}</p></div>'
               f'<a class="button" href="mailto:{MAIL}">{MAIL}</a></section>')
    return (s.replace("{CONTACT}", contact).replace("{DRAFT}", c["ui"]["draft"]).replace("{MAIL}", MAIL))


def lang_menu(up, path, lang):
    items = "".join(f'<a href="{up}{l}/{path}" hreflang="{HTML_LANG[l]}" lang="{HTML_LANG[l]}"'
                    f'{" class=on" if l == lang else ""}>{NAME[l]}</a>' for l in LANGS)
    return f'<details class="lang"><summary>{GLOBE}{NAME[lang]}</summary><div class="menu">{items}</div></details>'


def page(c, lang, path, title, body, app=None, active=None):
    up = "../" * (1 + path.count("/"))
    home = f"{up}{lang}/"
    ui = c["ui"]
    if app:
        base = f"{up}{lang}/apps/{app}/"
        items = [(ui["nav_overview"], base, "overview"), (ui["nav_support"], base + "support/", "support"),
                 (ui["nav_privacy"], base + "privacy/", "privacy")]
        nav = "".join(f'<a href="{h}"{" class=on" if k == active else ""}>{t}</a>' for t, h, k in items)
        crumb = f'<span class="crumb">{c["apps"][app]["name"]}</span>'
    else:
        nav = f'<a href="{home}#apps">{ui["nav_apps"]}</a><a href="{home}#doctrine">{ui["nav_doctrine"]}</a>'
        crumb = ""
    alts = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{up}{l}/{path}">' for l in LANGS)
    return f"""<!doctype html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(c['home']['description'])}">
{alts}
<link rel="icon" href="{up}img/mark.svg">
<link rel="stylesheet" href="{up}{CSS}">
</head>
<body>
<header><div class="wrap">
  <a class="brand" href="{home}">{LOGO}TeamEntry</a>{crumb}
  <nav>{nav}</nav>
  {lang_menu(up, path, lang)}
</div></header>
<main>
{body}
</main>
<footer><div class="wrap"><span class="math">0 · ∞</span><a href="mailto:{MAIL}">{MAIL}</a></div></footer>
<script>
document.addEventListener("click", function (e) {{
  document.querySelectorAll("details.lang[open]").forEach(function (d) {{ if (!d.contains(e.target)) d.removeAttribute("open"); }});
}});
</script>
</body>
</html>
"""


def home(c, lang):
    up = "../"
    cards = []
    for i, a in enumerate(APPS, 1):
        cards.append(f"""<a class="entry" href="apps/{a['slug']}/">
  <span class="idx math">a<sub>{i}</sub></span>
  <img src="{up}img/icons/{a['icon']}.png" alt="">
  <h3>{c['apps'][a['slug']]['name']}</h3>
</a>""")
    cards.append(f"""<div class="entry next">
  <span class="idx math">a<sub>{len(APPS) + 1}</sub></span>
  <div class="plus math">n + 1</div>
</div>""")
    body = f"""<section class="dark cosmos">
  <svg class="stars" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{STARS}</svg>
  <div class="wrap">
    <svg class="inf" viewBox="0 0 1000 360" aria-hidden="true">
      <path id="inf" d="{INF}"/>
      <circle class="zero" cx="500" cy="180" r="6"/>
      <circle class="walker" r="4"><animateMotion dur="18s" repeatCount="indefinite"><mpath href="#inf"/></animateMotion></circle>
    </svg>
    <h1 class="cosmos-word">Cosmos</h1>
  </div>
</section>

<section id="apps" class="block"><div class="wrap">
  <div class="matrix">
{chr(10).join(cards)}
  </div>
</div></section>

<section id="doctrine" class="dark block axioms"><div class="wrap">
  <p class="math">p = 0</p>
  <p class="math">n + 1</p>
  <p class="math big">0 · ∞</p>
  <p class="qed">∎</p>
</div></section>"""
    return page(c, lang, "", "TeamEntry", body)


def app_page(c, lang, i, a):
    up, ui, t = "../../../", c["ui"], c["apps"][a["slug"]]
    if a.get("soon"):
        cta = f'<span class="btn soon">{ui["soon"]}</span>'
    else:
        cta = f'<a class="btn" href="{a["appstore"]}">{ui["app_store"]}</a>'
        if a.get("play"):
            cta += f'<a class="btn ghost" href="{a["play"]}">{ui["google_play"]}</a>'
    imgs = "".join(f'<img src="{up}{s}" alt="" loading="lazy">' for s in shots(a["slug"], lang))
    strip = f'<div class="strip-wrap"><div class="strip">{imgs}</div></div>' if imgs else ""
    w = wide(a, lang)
    wide_html = (f'<section class="dark block"><div class="wrap"><img class="wide" src="{up}{w}" alt="" loading="lazy"></div></section>'
                 if w else "")
    roman = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii"]
    specs = "".join(f'<li><span class="math">{roman[k]}.</span>{ft}</li>' for k, (ft, _) in enumerate(t["features"]))
    body = f"""<section class="app-hero"><div class="wrap">
  <img class="icon" src="{up}img/icons/{a['icon']}.png" alt="">
  <p class="name"><span class="math">a<sub>{i}</sub></span> &nbsp; {t['name']} &nbsp; <span class="math">p = 0</span></p>
  <h1 class="display">{t['headline']}</h1>
  <p class="lead">{t['summary']}</p>
  <div class="cta">{cta}</div>
  <p class="platforms">{t['platforms']}</p>
</div></section>
{strip}
<section class="block"><div class="wrap">
  <ol class="specs">{specs}</ol>
</div></section>
{wide_html}"""
    return page(c, lang, f"apps/{a['slug']}/", f"{t['name']} | TeamEntry", body, a["slug"], "overview")


def doc_page(c, lang, a, kind):
    t = c["apps"][a["slug"]]
    body = f'<section class="doc"><div class="wrap narrow prose">{fill(c["docs"][a["slug"]][kind], c)}</div></section>'
    title = c["ui"]["nav_support"] if kind == "support" else c["ui"]["nav_privacy"]
    return page(c, lang, f"apps/{a['slug']}/{kind}/", f"{t['name']} {title} | TeamEntry", body, a["slug"], kind)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def main():
    for l in LANGS:
        if (ROOT / l).is_dir():
            shutil.rmtree(ROOT / l)
    for lang in LANGS:
        c = json.loads((SRC / "content" / f"{lang}.json").read_text())
        write(ROOT / lang / "index.html", home(c, lang))
        for i, a in enumerate(APPS, 1):
            write(ROOT / lang / "apps" / a["slug"] / "index.html", app_page(c, lang, i, a))
            for kind in ("support", "privacy"):
                write(ROOT / lang / "apps" / a["slug"] / kind / "index.html", doc_page(c, lang, a, kind))
    # 예전 주소(한국어는 맨 위, 영어는 /en/)를 새 주소로 넘깁니다. App Store에 적힌 지원, 개인정보 주소가 계속 열려야 합니다.
    for old, slug in (("kiku", "kiku"), ("link-cloud", "link-cloud"), ("screen-anywhere", "remote-screen")):
        for base, lang in (("", "ko"), ("en/", "en")):
            for kind in ("", "support/", "privacy/"):
                path = f"{base}{old}/{kind}"
                target = "../" * path.count("/") + f"{lang}/apps/{slug}/{kind}"
                write(ROOT / path / "index.html", f"""<!doctype html>
<html><head><meta charset="utf-8"><title>TeamEntry</title>
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="https://teamentry.github.io/{lang}/apps/{slug}/{kind}">
</head><body><a href="{target}">{target}</a></body></html>
""")
    write(ROOT / "img" / "mark.svg", LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"'))
    alts = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{l}/">' for l in LANGS)
    links = " ".join(f'<a href="{l}/">{NAME[l]}</a>' for l in LANGS)
    write(ROOT / "index.html", f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>TeamEntry</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
{alts}
<script>
var s={json.dumps(LANGS)},w=navigator.languages||[navigator.language||"en"],l="en";
for(var i=0;i<w.length;i++){{var p=w[i].toLowerCase().split("-")[0];if(s.indexOf(p)>=0){{l=p;break;}}}}
location.replace(l+"/");
</script></head>
<body><p>{links}</p></body></html>
""")


main()
