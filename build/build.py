#!/usr/bin/env python3
"""TeamEntry 사이트를 다섯 언어로 만듭니다.

공통 문구는 content/site/<언어>.json, 앱 문구는 content/apps/<앱>/<언어>.json,
스토어 정보는 content/apps/<앱>/app.json, 그림은 assets/에 있습니다. 결과는 _site/에 씁니다.
"""
import argparse, html, json, math, random, re, shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONTENT = REPO / "content"
ASSETS = REPO / "assets"
OUT = REPO / "_site"
MAIL = "lgw9898@gmail.com"
URL = "https://teamentry.github.io/"
PRODUCTION_URL = "https://teamentry-website.teamentry01.workers.dev/"
OG_LOCALE = {"en": "en_US", "ko": "ko_KR", "ja": "ja_JP", "zh-Hans": "zh_CN", "fr": "fr_FR"}
# 언어 코드와 주소에 쓰는 폴더 이름입니다. 중국어 간체는 주소를 zh로 유지합니다.
LANGS = {"en": "en", "ko": "ko", "ja": "ja", "zh-Hans": "zh", "fr": "fr"}
NAME = {"en": "English", "ko": "한국어", "ja": "日本語", "zh-Hans": "简体中文", "fr": "Français"}
CSS = "assets/site.css?v=19"
STORY = 2

GLOBE = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6">'
         '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/></svg>')

APPS = sorted((dict(json.loads((d / "app.json").read_text()), slug=d.name)
               for d in (CONTENT / "apps").iterdir() if (d / "app.json").exists()), key=lambda a: a["order"])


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
    """그 언어의 스크린샷, 없으면 영어 스크린샷입니다."""
    for l in (lang, "en"):
        files = sorted((ASSETS / "apps" / slug / "screens" / l).glob("*.jpg"))
        if files:
            return [f"assets/apps/{slug}/screens/{l}/{f.name}" for f in files]
    return []


def wide(slug, lang):
    """넓은 그림은 wide/<언어>.jpg, wide/en.jpg, wide.jpg 순서로 찾습니다."""
    for rel in (f"wide/{lang}.jpg", "wide/en.jpg", "wide.jpg"):
        if (ASSETS / "apps" / slug / rel).exists():
            return f"assets/apps/{slug}/{rel}"
    return None


def icon(slug):
    return f"assets/apps/{slug}/icon.png"


def fill(s, c):
    contact = (f'<section class="contact-card"><div><h2>{c["ui"]["contact_title"]}</h2><p>{c["ui"]["contact_body"]}</p></div>'
               f'<a class="button" href="mailto:{MAIL}">{MAIL}</a></section>')
    return (s.replace("{CONTACT}", contact).replace("{MAIL}", MAIL))


def lang_menu(up, path, lang):
    items = "".join(f'<a href="{up}{d}/{path}" hreflang="{l}" lang="{l}"'
                    f'{" class=on" if l == lang else ""}>{NAME[l]}</a>' for l, d in LANGS.items())
    return f'<details class="lang"><summary>{GLOBE}{NAME[lang]}</summary><div class="menu">{items}</div></details>'


APP = {a["slug"]: a for a in APPS}


def describe(c, app, kind):
    """지원, 개인정보 페이지는 앱 소개와 겹치지 않게 그 문서의 첫 줄 설명을 씁니다."""
    if not app:
        return c["home"]["description"]
    t = c["apps"][app]
    if kind in ("support", "privacy"):
        m = re.search(r'class="article__meta">(.*?)</p>', t[kind], re.S)
        if m:
            return f'{t["name"]}: {re.sub("<[^>]+>", "", m.group(1)).strip()}'
    return t["summary"]


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", s))).strip()


def faq_items(text):
    """지원 페이지의 <details><summary> 질문과 답입니다. 답 안의 목록과 줄바꿈도 읽습니다."""
    return [(plain(q), plain(a)) for q, a in
            re.findall(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", text, re.S)]


# schema.org applicationCategory와 operatingSystem입니다. Google이 받는 분류만 씁니다.
OS = {"iPhone": "iOS", "iPad": "iPadOS", "Apple Watch": "watchOS", "Mac": "macOS", "Android": "Android", "Windows": "Windows"}


def store_name(t):
    """App Store에 보이는 이름입니다. 아직 없으면 앱 이름을 씁니다."""
    return t.get("store_name") or t["name"]


def systems(en):
    return ", ".join(OS[p.strip()] for p in re.split("[,、]", plain(en["platforms"])))


def data(c, lang, path, app, kind):
    """검색엔진과 AI가 읽는 구조화 데이터입니다."""
    org = {"@type": "Organization", "name": "TeamEntry", "url": URL, "logo": f"{URL}assets/apple-touch-icon.png", "email": MAIL}
    if not app:
        return [{"@context": "https://schema.org", **org},
                {"@context": "https://schema.org", "@type": "WebSite", "name": "TeamEntry", "url": URL, "inLanguage": lang}]
    t, a = c["apps"][app], APP[app]
    if kind == "overview":
        soft = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": store_name(t),
                "description": t["summary"], "url": f"{URL}{LANGS[lang]}/{path}", "image": f"{URL}{icon(app)}",
                "operatingSystem": a["os"], "applicationCategory": a["category"],
                "inLanguage": lang, "publisher": org,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
        # 검색엔진과 AI가 다른 표기로 찾아도 같은 앱으로 알게 합니다.
        names = [n for n in [t["name"], *t.get("aliases", [])] if n != store_name(t)]
        if names:
            soft["alternateName"] = names if len(names) > 1 else names[0]
        if a.get("appstore"):
            soft["downloadUrl"] = a["appstore"]
            soft["sameAs"] = [x for x in (a.get("appstore"), a.get("play")) if x]
        soft["featureList"] = [f"{h}: {p}" if p else h for h, p in ((plain(x), plain(y)) for x, y in t["features"])]
        images = [f"{URL}{s}" for s in shots(app, lang)]
        if images:
            soft["screenshot"] = images
        return [soft]
    if kind == "guide":
        g = t["guides"][path.split("/")[-2]]
        here = f"{URL}{LANGS[lang]}/{path}"
        items = faq_items(g["body"])
        return [{"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["description"],
                 "url": here, "mainEntityOfPage": here, "inLanguage": lang, "image": f"{URL}assets/apps/{app}/{g['image']}" if g.get("image") else f"{URL}{icon(app)}", "author": org, "publisher": org,
                 "about": {"@type": "SoftwareApplication", "name": store_name(t), "url": f"{URL}{LANGS[lang]}/apps/{app}/",
                           "operatingSystem": a["os"], "applicationCategory": a["category"]}},
                {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in items]}]
    if kind == "support":
        items = faq_items(t["support"])
        if items:
            return [{"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in items]}]
    return []


def page(c, lang, path, title, body, app=None, active=None, story=None):
    up = "../" * (1 + path.count("/"))
    home = f"{up}{LANGS[lang]}/"
    ui = c["ui"]
    if app:
        base = f"{up}{LANGS[lang]}/apps/{app}/"
        items = [(ui["nav_overview"], base, "overview"), (ui["nav_support"], base + "support/", "support"),
                 (ui["nav_privacy"], base + "privacy/", "privacy")]
        nav = "".join(f'<a href="{h}"{" class=on" if k == active else ""}>{t}</a>' for t, h, k in items)
        crumb = f'<span class="crumb">{c["apps"][app]["name"]}</span>'
    else:
        nav = f'<a href="{home}#apps">{ui["nav_apps"]}</a><a href="{home}#doctrine">{ui["nav_doctrine"]}</a>'
        crumb = ""
    # 검색엔진과 공유 미리보기는 상대 주소를 읽지 못해 절대 주소를 씁니다.
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{URL}{d}/{path}">' for l, d in LANGS.items())
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{URL}en/{path}">\n<link rel="canonical" href="{URL}{LANGS[lang]}/{path}">'
    desc = html.escape(c["apps"][app]["guides"][path.split("/")[-2]]["description"] if active == "guide" else describe(c, app, active))
    image, card = (f"{URL}{icon(app)}", "summary") if app else (f"{URL}assets/og.png", "summary_large_image")
    share = (f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="TeamEntry">\n'
             f'<meta property="og:title" content="{html.escape(title)}">\n<meta property="og:description" content="{desc}">\n'
             f'<meta property="og:url" content="{URL}{LANGS[lang]}/{path}">\n<meta property="og:locale" content="{OG_LOCALE[lang]}">\n'
             f'<meta property="og:image" content="{image}">\n<meta name="twitter:card" content="{card}">')
    ld = "".join(f'\n<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in data(c, lang, path, app, active))
    banner = ""
    if app and active == "overview" and APP.get(app, {}).get("appstore"):
        app_id = re.search(r"id(\d+)", APP[app]["appstore"]).group(1)
        banner = f'\n<meta name="apple-itunes-app" content="app-id={app_id}">'
    frame = f"""<header><div class="wrap">
  <a class="brand" href="{home}"><img src="{up}assets/favicon.svg" alt="">TeamEntry</a>{crumb}
  <nav>{nav}</nav>
  {lang_menu(up, path, lang)}
</div></header>
<main>
{body}
</main>
<footer><div class="wrap"><span class="math">0 · ∞</span><a href="mailto:{MAIL}">{MAIL}</a></div></footer>"""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{share}{banner}
{alts}{ld}
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{up}assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
{story["head"] if story else f'<link rel="stylesheet" href="{up}{CSS}">'}
</head>
<body>
{story["body"] if story else frame}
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
  <img src="{up}{icon(a['slug'])}" alt="">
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


def story_page(c, lang, a):
    """스크롤에 맞춰 화면이 바뀌는 소개 페이지. 문구는 앱 텍스트의 story, 그림은 assets/apps/<slug>/story에 있습니다."""
    up, ui, t = "../../../", c["ui"], c["apps"][a["slug"]]
    s, base = t["story"], f"{up}assets/apps/{a['slug']}/story/"
    own = f"{base}{LANGS[lang]}/"
    name = t["name"]
    # 휴대폰에서는 그 휴대폰의 스토어 버튼만 보입니다(story.css의 data-os).
    store = (f'<div class="stores"><a class="store ios" href="{a["appstore"]}">{ui["app_store"]}</a>'
             f'<a class="store play" href="{a["play"]}">{ui["google_play"]}</a></div>')
    get = (f'<a class="get ios" href="{a["appstore"]}">{s["get"]}</a><a class="get play" href="{a["play"]}">{s["get"]}</a>'
           f'<a class="get all" href="#get">{s["get"]}</a>')
    screens = "".join(f'<img src="{own}{n}.jpg" alt="">' for n in ("open", "genre", "s2", "s0", "s1", "s3"))
    covers = "".join(f'<button type="button"{" data-right" if k == 2 else ""} aria-label="{k}"></button>' for k in range(1, 5))
    cards = "".join(f'<img src="{own}card{k}.jpg" alt="">' for k in range(4))
    lines = ""
    for k, (h, p) in enumerate(s["lines"]):
        if isinstance(h, list):
            h = f'<h2 id="answer" data-plain="{html.escape(h[0])}" data-right="{html.escape(h[1])}">{h[0]}</h2>'
        else:
            h = f"<h2>{h}</h2>"
        lines += f'<div{" class=wide" if k == len(s["lines"]) - 1 else ""}>{h}<p>{p}</p></div>'
    figures = "".join(f'<figure><img src="{own}{n}.jpg" alt="{html.escape(f'{name} {h}: {p}')}" loading="lazy" width="620" height="1348">'
                      f"<figcaption><b>{h}</b>{p}</figcaption></figure>"
                      for n, (h, p) in zip(("taste", "stats", "play", "games"), s["rest"]))
    model = s["model"].format(
        model='<a href="https://sketchfab.com/3d-models/31f5862ac47b436f8db70f8aa47d2b07">Vintage Stereo Hi-Fi Stack</a>',
        license='<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>')
    path = f"apps/{a['slug']}/"
    guides = "".join(f'<a href="{k}/">{g["title"]}</a>' for k, g in t.get("guides", {}).items())
    font = '\n<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
    os = ('<script>(function(n){var o=/Android/.test(n.userAgent)?"android":/iPhone|iPad/.test(n.userAgent)||'
          '(/Mac/.test(n.platform)&&n.maxTouchPoints>1)?"ios":"";if(o)document.documentElement.dataset.os=o})(navigator)</script>')
    head = (f'{os}\n<meta name="theme-color" content="#141312">\n<link rel="preload" as="image" href="{base}cabinet.jpg">'
            f'{"" if lang in ("ja", "zh-Hans") else font}\n<link rel="stylesheet" href="{base}story.css?v={STORY}">')
    body = f"""<header>
  <a class="brand" href="#top"><img src="{up}{icon(a['slug'])}" alt="" width="34" height="34">{name}</a>
  <div class="tools">{lang_menu(up, path, lang)}{get}</div>
</header>
<main id="top">
  <section class="story" id="story"><div class="pin" id="stage">
    <div class="glow" id="glow"></div>
    <div class="hero" id="hero"><h1>{s["hero"][0]}</h1><div><p>{s["hero"][1]}</p>{store}</div></div>
    <div class="cabinet" id="cabinet" role="img" aria-label="{s["cabinet"]}"><img src="{base}cabinet.jpg" alt="" width="6522" height="1840"><i id="slot"></i></div>
    <div class="shade" id="shade"></div>
    <div class="phone" id="phone"><div class="screen">{screens}<div class="guess" id="guess">{covers}</div></div></div>
    <div class="record" id="record"><i></i></div>
    <img class="sleeve" id="sleeve" src="{base}discovery.jpg" alt="">
    <div class="cards" id="cards">{cards}</div>
    <div class="lines" id="lines">{lines}</div>
  </div></section>
  <section class="wall" id="wall"><div class="pin"><div class="panel" id="panel"></div><div class="side"><h2>{s["wall"][0]}</h2><p>{s["wall"][1]}</p></div></div></section>
  <section class="days"><h2>{s["days"][0]}</h2><img src="{own}calendar.jpg" alt="{html.escape(plain(s['days'][0]))}" loading="lazy" width="1206" height="1190"><p>{s["days"][1]}</p></section>
  <section class="rest">{figures}</section>
  <section class="pad"><div><h2>{s["pad"][0]}</h2><p>{s["pad"][1]}</p></div><img src="{base}ipad.jpg" alt="{html.escape(f"iPad {s['cabinet']}")}" loading="lazy" width="1300" height="1484"></section>
  <section class="last" id="get"><img src="{up}{icon(a['slug'])}" alt="" width="180" height="180"><h2>{s["last"][0]}</h2><p>{s["last"][1]}</p>{store}</section>
</main>
<footer>
  <p>{s["need"]}</p>
  <p>{s["cover_note"]} {model}</p>
  <nav>{guides}</nav>
  <nav><a href="support/">{ui["nav_support"]}</a><a href="privacy/">{ui["nav_privacy"]}</a><a href="{up}{LANGS[lang]}/">TeamEntry</a></nav>
</footer>
<script type="module" src="{base}story.js?v={STORY}"></script>"""
    return page(c, lang, path, f"{t.get('title') or store_name(t)} | TeamEntry", "", a["slug"], "overview", {"head": head, "body": body})


def app_page(c, lang, i, a):
    up, ui, t = "../../../", c["ui"], c["apps"][a["slug"]]
    if "story" in t:
        return story_page(c, lang, a)
    if a.get("soon"):
        cta = f'<span class="btn soon">{ui["soon"]}</span>'
    else:
        cta = f'<a class="btn" href="{a["appstore"]}">{ui["app_store"]}</a>'
        if a.get("play"):
            cta += f'<a class="btn" href="{a["play"]}">{ui["google_play"]}</a>'
    # 직접 받는 판(Mac, Windows) 버튼입니다. app.json의 downloads 순서대로 놓습니다.
    dls = a.get("downloads", [])
    dl_btns = "".join(
        f'<a class="btn outline" href="{d["url"]}" download>{ui["download_" + d["os"]]}</a>' for d in dls)
    dl_notes = " · ".join(ui["download_note"].format(**d) for d in dls if d.get("min_os"))
    downloads = (f'<div class="cta downloads">{dl_btns}</div>'
                 + (f'<p class="download-note">{dl_notes}</p>' if dl_notes else "")) if dls else ""
    imgs = "".join(f'<img src="{up}{s}" alt="" loading="lazy">' for s in shots(a["slug"], lang))
    strip = f'<div class="strip-wrap"><div class="strip">{imgs}</div></div>' if imgs else ""
    w = wide(a["slug"], lang)
    wide_html = (f'<section class="dark block"><div class="wrap"><img class="wide" src="{up}{w}" alt="" loading="lazy"></div></section>'
                 if w else "")
    roman = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii"]
    specs = "".join(f'<li><span class="math">{roman[k]}.</span>{ft}{f"<p>{fb}</p>" if fb else ""}</li>' for k, (ft, fb) in enumerate(t["features"]))
    links = "".join(f'<li><a href="{k}/">{g["title"]}</a></li>' for k, g in t.get("guides", {}).items())
    guides = f'<section class="doc"><div class="wrap narrow prose"><h2>{t["guides_title"]}</h2><ul>{links}</ul></div></section>' if links else ""
    body = f"""<section class="app-hero"><div class="wrap">
  <img class="icon" src="{up}{icon(a['slug'])}" alt="">
  <p class="name"><span class="math">a<sub>{i}</sub></span> &nbsp; {t['name']} &nbsp; <span class="math">p = 0</span></p>
  <h1 class="display">{t['headline']}</h1>
  <p class="lead">{t['summary']}</p>
  <div class="cta">{cta}</div>
  {downloads}
  <p class="platforms">{t['platforms']}</p>
</div></section>
{strip}
<section class="block"><div class="wrap">
  <ol class="specs">{specs}</ol>
</div></section>
{wide_html}{guides}"""
    return page(c, lang, f"apps/{a['slug']}/", f"{t.get('title') or store_name(t)} | TeamEntry", body, a["slug"], "overview")


def doc_page(c, lang, a, kind):
    t = c["apps"][a["slug"]]
    body = f'<section class="doc"><div class="wrap narrow prose">{fill(t[kind], c)}</div></section>'
    title = c["ui"]["nav_support"] if kind == "support" else c["ui"]["nav_privacy"]
    return page(c, lang, f"apps/{a['slug']}/{kind}/", f"{t['name']} {title} | TeamEntry", body, a["slug"], kind)


def guide_page(c, lang, a, slug):
    """검색하는 질문 하나에 답하는 안내 페이지입니다. 글은 앱 텍스트의 guides에 있습니다."""
    t, ui, up = c["apps"][a["slug"]], c["ui"], "../../../../"
    g = t["guides"][slug]
    if a.get("soon"):
        buttons = f'<span class="btn soon">{ui["soon"]}</span>'
    else:
        buttons = " ".join(f'<a class="button" href="{a[k]}">{ui[label]}</a>' for k, label in (("appstore", "app_store"), ("play", "google_play")) if a.get(k))
    get = (f'<p>{buttons}</p>\n'
           f'<h2>{t["guides_title"]}</h2>\n<ul>'
           + "".join(f'<li><a href="{up}{LANGS[lang]}/apps/{a["slug"]}/{k}/">{x["title"]}</a></li>' for k, x in t["guides"].items() if k != slug) + "</ul>")
    text = g["body"].replace("{GET}", get)
    if g.get("image"):
        picture = f'<img class="figure" src="{up}assets/apps/{a["slug"]}/{g["image"]}" alt="{html.escape(g["alt"])}" loading="lazy">'
        text = text.replace("<h2>", f"{picture}\n<h2>", 1)
    body = f'<section class="doc"><div class="wrap narrow prose">{text}</div></section>'
    return page(c, lang, f"apps/{a['slug']}/{slug}/", f"{g['title']} | {t['name']}", body, a["slug"], "guide")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def load(lang):
    c = json.loads((CONTENT / "site" / f"{lang}.json").read_text())
    c["apps"] = {a["slug"]: json.loads((CONTENT / "apps" / a["slug"] / f"{lang}.json").read_text()) for a in APPS}
    return c


for _a in APPS:
    _a["os"] = systems(json.loads((CONTENT / "apps" / _a["slug"] / "en.json").read_text()))


def redirect(path, target, canonical):
    write(OUT / path / "index.html", f"""<!doctype html>
<html><head><meta charset="utf-8"><title>TeamEntry</title>
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{URL}{canonical}">
</head><body><a href="{target}">{target}</a></body></html>
""")


def seo():
    # 검색엔진 소유 확인 파일입니다. 지우면 Search Console 확인이 풀립니다.
    write(OUT / "google7b5c017b47808cd9.html", "google-site-verification: google7b5c017b47808cd9.html")
    write(OUT / "google3605d90543969683.html", "google-site-verification: google3605d90543969683.html")
    write(OUT / "navere1f2001ebe270ccac959950f01ef1990.html", "naver-site-verification: navere1f2001ebe270ccac959950f01ef1990.html")
    c = load("en")
    paths = [""] + [f"apps/{a['slug']}/{k}" for a in APPS
                    for k in ("", "support/", "privacy/", *(f"{g}/" for g in c["apps"][a["slug"]].get("guides", {})))]
    urls = []
    for p in paths:
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{URL}{d}/{p}"/>' for l, d in LANGS.items())
        urls += [f"<url><loc>{URL}{d}/{p}</loc>{alt}</url>" for d in LANGS.values()]
    write(OUT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")
    # AdMob이 광고 판매자를 확인하는 파일입니다. 지우면 오프라인 게임의 광고 수익이 줄 수 있습니다.
    write(OUT / "app-ads.txt", "google.com, pub-7983666666209606, DIRECT, f08c47fec0942fa0\n")
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {URL}sitemap.xml\n")
    lines = ["# TeamEntry", "", f"> {c['home']['description']} Every app is free to download, with no account.", "",
             "Pages are available in English (/en/), Korean (/ko/), Japanese (/ja/), Simplified Chinese (/zh/) and French (/fr/).", "",
             "## Apps", ""]
    for a in APPS:
        t = c["apps"][a["slug"]]
        store = f" App Store: {a['appstore']}" if a.get("appstore") else " Coming soon to the App Store."
        lines.append(f"- [{store_name(t)}]({URL}en/apps/{a['slug']}/): {t['summary']} Platforms: "
                     f"{re.sub('<[^>]+>', '', t['platforms'])}.{store} "
                     f"Support: {URL}en/apps/{a['slug']}/support/ Privacy: {URL}en/apps/{a['slug']}/privacy/")
    guides = [f"- [{g['title']}]({URL}en/apps/{a['slug']}/{k}/): {g['description']}"
              for a in APPS for k, g in c["apps"][a["slug"]].get("guides", {}).items()]
    lines += ["", "## Guides", "", *guides] if guides else []
    lines += ["", "## Contact", "", f"- {MAIL}", ""]
    write(OUT / "llms.txt", "\n".join(lines))


# 키쿠 테마 공유 링크(/kiku/t/<테마 ID>)를 iPhone 밖에서 열었을 때 보이는 안내 문구입니다.
SHARED_THEME = {
    "en": ("Someone shared a Keyku keyboard theme", "Open this link on iPhone to try the keyboard right away, without installing. Or get Keyku:", "Page not found", "Go to TeamEntry"),
    "ko": ("키쿠 키보드 테마를 공유받았어요", "iPhone에서 이 링크를 열면 설치하지 않고 바로 쳐 볼 수 있어요. 또는 키쿠를 받으세요:", "페이지를 찾을 수 없어요", "TeamEntry로 가기"),
    "ja": ("キーキャップのキーボードテーマが届きました", "iPhoneでこのリンクを開くと、インストールせずにすぐ打ってみられます。アプリはこちら:", "ページが見つかりません", "TeamEntryへ"),
    "zh-Hans": ("有人分享了一个键帽键盘主题", "在 iPhone 上打开此链接，无需安装即可直接试打。或者下载键帽键盘：", "找不到页面", "前往 TeamEntry"),
    "fr": ("On vous a partagé un thème de clavier Keycap", "Ouvrez ce lien sur iPhone pour essayer le clavier tout de suite, sans l’installer. Ou téléchargez Keycap :", "Page introuvable", "Aller sur TeamEntry"),
}


def not_found():
    """404.html입니다. /kiku/t/로 시작하면 키꾸 테마 공유 안내를, 그 밖에는 페이지 없음 안내를 보입니다.

    iPhone에 키꾸가 있으면 링크가 앱으로, 없으면 앱 클립으로 열려 이 페이지는 Android·PC·다른 브라우저에서만 봅니다.
    Safari가 앱 클립 카드를 띄우도록 공유 링크에서만 apple-itunes-app 메타를 씁니다.
    """
    kiku = next(a for a in APPS if a["slug"] == "kiku")
    app_id = kiku["appstore"].rsplit("id", 1)[-1]
    blocks = []
    for lang, d in LANGS.items():
        c = load(lang)
        ui, name = c["ui"], c["apps"]["kiku"]["name"]
        title, text, missing, home_link = (html.escape(x) for x in SHARED_THEME[lang])
        blocks.append(f"""<section data-lang="{d}" hidden>
<div data-kind="theme" hidden><img src="/{icon('kiku')}" alt="" width="96" height="96" style="display:block;margin:0 auto 16px;border-radius:22px">
<h1>{title}</h1><p>{text}</p>
<p><a class="btn" href="{kiku['appstore']}">{ui['app_store']}</a> <a class="btn" href="{kiku['play']}">{ui['google_play']}</a></p>
<p><a href="/{d}/apps/kiku/">{html.escape(name)}</a></p></div>
<div data-kind="missing" hidden><h1>{missing}</h1><p><a href="/{d}/">{home_link}</a></p></div>
</section>""")
    langs = json.dumps(list(LANGS.values()))
    write(OUT / "404.html", f"""<!doctype html>
<html><head><meta charset="utf-8"><title>TeamEntry</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<script>
if (location.pathname.indexOf("/kiku/t/") === 0) document.write('<meta name="apple-itunes-app" content="app-id={app_id}, app-clip-bundle-id=io.github.teamentry.kiku.Clip, app-clip-display=card">');
</script>
<link rel="stylesheet" href="/{CSS}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
</head><body><main class="wrap" style="text-align:center;padding:64px 20px">
{"".join(blocks)}
</main>
<script>
var s={langs},w=navigator.languages||[navigator.language||"en"],l="en";
for(var i=0;i<w.length;i++){{var p=w[i].toLowerCase().split("-")[0];if(s.indexOf(p)>=0){{l=p;break;}}}}
var kind=location.pathname.indexOf("/kiku/t/")===0?"theme":"missing";
var sec=document.querySelector('section[data-lang="'+l+'"]');sec.hidden=false;sec.querySelector('[data-kind="'+kind+'"]').hidden=false;
</script></body></html>
""")


def app_links():
    # 유니버설 링크와 앱 클립 연결 파일입니다. 확장자 없이 .well-known에 둡니다(키꾸 /kiku/t/ 공유 링크).
    (OUT / ".well-known").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(REPO / "build" / "apple-app-site-association", OUT / ".well-known" / "apple-app-site-association")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    for lang, d in LANGS.items():
        c = load(lang)
        write(OUT / d / "index.html", home(c, lang))
        for i, a in enumerate(APPS, 1):
            write(OUT / d / "apps" / a["slug"] / "index.html", app_page(c, lang, i, a))
            for kind in ("support", "privacy"):
                write(OUT / d / "apps" / a["slug"] / kind / "index.html", doc_page(c, lang, a, kind))
            for guide in c["apps"][a["slug"]].get("guides", {}):
                write(OUT / d / "apps" / a["slug"] / guide / "index.html", guide_page(c, lang, a, guide))
    # 예전 주소를 새 주소로 넘깁니다. App Store에 적힌 지원, 개인정보 주소가 계속 열려야 합니다.
    for r in json.loads((REPO / "build" / "redirects.json").read_text()):
        for kind in ("", "support/", "privacy/"):
            path = r["from"] + kind
            redirect(path, "../" * path.count("/") + r["to"] + kind, r["to"] + kind)
    shutil.copytree(ASSETS, OUT / "assets")
    seo()
    not_found()
    app_links()
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{URL}{d}/">' for l, d in LANGS.items())
    links = " ".join(f'<a href="{d}/">{NAME[l]}</a>' for l, d in LANGS.items())
    if URL == PRODUCTION_URL:
        alts += f'\n<link rel="canonical" href="{URL}">'
    write(OUT / "index.html", f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>TeamEntry</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta property="og:title" content="TeamEntry">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="{URL}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
{alts}
<script>
var s={json.dumps(list(LANGS.values()))},w=navigator.languages||[navigator.language||"en"],l="en";
for(var i=0;i<w.length;i++){{var p=w[i].toLowerCase().split("-")[0];if(s.indexOf(p)>=0){{l=p;break;}}}}
location.replace(l+"/");
</script></head>
<body><p>{links}</p></body></html>
""")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["staging", "production"], default="staging")
    args = parser.parse_args()
    if args.target == "production":
        URL = PRODUCTION_URL
        OUT = REPO / "_site-production"
    main()
