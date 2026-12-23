#!/usr/bin/env python3
"""Build the English pages (site root) and the Persian pages (/fa/) from src/.

Usage:  python tools/build.py        (standard library only)

In src/*.html:
  <span data-lang="en">..</span><span data-lang="fa">..</span>   text in both languages
  {{english|persian}}                                          the same, inside attributes
  @assets/  @other                                             asset folder / same page in the other language
Screenshots and the demo video are listed in src/shots.json.
"""
import hashlib, json, re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = "https://hadimhm2000.github.io/"
PAGES = ["index.html", "about.html", "projects/judicial-efiling.html", "projects/regional-value.html",
         "projects/legal-automation.html", "projects/factory-cwm.html"]
SHOTS = json.loads((SRC / "shots.json").read_text(encoding="utf-8"))


def url(page, lang):
    return SITE + ("fa/" if lang == "fa" else "") + ("" if page == "index.html" else page)


def pick(html, lang):
    other = "fa" if lang == "en" else "en"
    html = re.sub(rf'<span data-lang="{other}">.*?</span>', "", html, flags=re.S)
    html = re.sub(rf'<span data-lang="{lang}">(.*?)</span>', r"\1", html, flags=re.S)
    return re.sub(r"\{\{([^{}|]*)\|([^{}|]*)\}\}", lambda m: m[1 if lang == "en" else 2], html)


def seo(page, lang, html):
    title = re.search(r"<title>(.*?)</title>", html)[1]
    desc = re.search(r'name="description" content="(.*?)"', html)[1]
    img = f"{SITE}assets/og-{lang}.png"
    font = "vazirmatn-arabic" if lang == "fa" else "geist-latin"
    out = [f'<link rel="preload" href="@assets/fonts/{font}-wght-normal.woff2" as="font" type="font/woff2" crossorigin>',
           f'<link rel="canonical" href="{url(page, lang)}">',
           f'<link rel="alternate" hreflang="en" href="{url(page, "en")}">',
           f'<link rel="alternate" hreflang="fa" href="{url(page, "fa")}">',
           f'<link rel="alternate" hreflang="x-default" href="{url(page, "en")}">',
           '<meta property="og:type" content="website">',
           f'<meta property="og:title" content="{title}">',
           f'<meta property="og:description" content="{desc}">',
           f'<meta property="og:url" content="{url(page, lang)}">',
           f'<meta property="og:locale" content="{"fa_IR" if lang == "fa" else "en_US"}">',
           f'<meta property="og:image" content="{img}">',
           '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
           '<meta name="twitter:card" content="summary_large_image">']
    if page == "index.html":
        person = {"@context": "https://schema.org", "@type": "Person",
                  "name": "هادی منتظران" if lang == "fa" else "Hadi Montazeran",
                  "jobTitle": "توسعه‌دهنده‌ی اتوماسیون" if lang == "fa" else "Automation developer",
                  "url": url(page, lang), "image": SITE + "assets/avatar.webp",
                  "sameAs": ["https://www.linkedin.com/in/hadi-montazeran-4b4931239"]}
        out.append('<script type="application/ld+json">' + json.dumps(person, ensure_ascii=False) + "</script>")
    return "\n".join(out)


def size(i):
    return f' width="{i["w"]}" height="{i["h"]}"' if "w" in i else ""


def gallery(page, lang):
    items = SHOTS.get(Path(page).stem) or []
    if not items:
        return ""
    figs = "".join(f'\n      <figure{" class=wide" if i.get("wide") else ""}><img src="@assets/shots/{escape(i["file"])}" alt="{escape(i[lang])}" loading="lazy"{size(i)}>'
                   f"<figcaption>{escape(i[lang])}</figcaption></figure>" for i in items)
    head = "See it working" if lang == "en" else "نمونه‌ی واقعی کار"
    return (f'<section class="sec" id="screens" style="padding-bottom:0">\n  <div class="wrap">\n    <h2 class="h2">{head}</h2>'
            f'\n    <div class="shots">{figs}\n    </div>\n  </div>\n</section>\n')


def build(page, lang):
    html = pick((SRC / page).read_text(encoding="utf-8"), lang)
    html = html.replace("<!-- seo -->", seo(page, lang, html))
    html = html.replace("<!-- shots -->\n", gallery(page, lang))
    v = SHOTS.get("home_video")
    if v:  # {"file": "demo.mp4", "poster": "demo.webp"}
        tag = (f'<video class="demo-video rise d4" controls playsinline preload="none" '
               f'src="@assets/shots/{v["file"]}" poster="@assets/shots/{v["poster"]}"></video>')
        html = re.sub(r"<!-- demo-video -->.*?<!-- /demo-video -->", tag, html, flags=re.S)
    html = re.sub(r"<!-- /?demo-video -->\n?", "", html)
    depth = page.count("/") + (lang == "fa")
    up = "../" * page.count("/")
    other = up + ("fa/" + page if lang == "en" else "../" + page)
    html = html.replace("@assets/", "../" * depth + "assets/").replace("@other", other)
    for name in ("site.css", "site.js"):  # a new address after each change, so browsers never mix old and new files
        v = hashlib.sha1((ROOT / "assets" / name).read_bytes()).hexdigest()[:8]
        html = html.replace(f'assets/{name}"', f'assets/{name}?v={v}"')
    left = re.search(r"data-lang=|\{\{|@assets|@other", html)
    assert not left, (page, lang, html[left.start() - 80:left.end() + 80])
    dest = ROOT / ("fa" if lang == "fa" else "") / page
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")


for p in PAGES:
    for l in ("en", "fa"):
        build(p, l)
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{url(p, l)}</loc></url>\n" for p in PAGES for l in ("en", "fa")) + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nDisallow: /src/\nDisallow: /tools/\nSitemap: {SITE}sitemap.xml\n")
print("built", len(PAGES) * 2, "pages")
