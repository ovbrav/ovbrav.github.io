"""Build the static portfolio site from cards/*.md.

    pip install markdown pillow
    python build.py

Each card's front matter drives both its home-page card and its project page, so a number is
written once. Flagships have an `order`; the other cards are supporting pages linked from them.
Writes index.html, <slug>.html, 404.html, sitemap.xml, robots.txt and og/<page>.png.
"""
import datetime
import html
import re
from pathlib import Path

import markdown
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SITE = "https://ovbrav.github.io"
NAME = "Oliver"
LAST_NAME = ""          # add to show "Oliver <Last name>" in the hero and titles
EMAIL = "obravant@icloud.com"  # shown in the hero, About and footer
RESUME = "resume.pdf"  # in the repo root
GITHUB = "https://github.com/ovbrav"
HUGGINGFACE = "https://huggingface.co/ovbrav"
ROLE = "Thermal counter-drone tracking, search-and-rescue detection, and prompt-injection defense."
INTRO = ("I'm a community-college student. I set the goals and direct the work; AI coding agents write "
         "most of the code. Every number here links to how it was tested.")
CSS_VERSION = "5"

# Three numbers for the first screen: (value, label, card slug). Same wording as the cards.
RESULTS = [
    ("70.74", "mSA (mean state accuracy) on the Anti-UAV410 test set, mean of three training runs", "thermal-drone-tracker"),
    ("43.41", "mSA on CST Anti-UAV, trained only on Anti-UAV410, mean of three training runs", "thermal-drone-tracker"),
    ("0.842", "person AP50 on capture days never trained on, from sister models of the released one", "aerial-awareness"),
]

HOW_I_WORK = [
    "I set the goals and direct the work.",
    "AI coding agents write most of the code.",
    "Each headline number comes from data held out of training, and its page says how it was tested, how to reproduce it and where it fails.",
]

PRINCIPLES = [
    ("Held-out tests", "Every headline number is on data that was never used for training or for choosing settings. Where a test was less than blind, the page says so."),
    ("Adaptive attacks", "A defense is only tested once someone tries to beat it on purpose, so the injection guard is attacked with attacks written against it."),
    ("Failure analysis", "Each project page lists what the model gets wrong, with numbers, not only what it gets right."),
    ("License honesty", "Ultralytics YOLO is AGPL-3.0 and several datasets are research-only. The pages say what that means for reuse."),
    ("Local first", "Training, benchmarks and the agents' language models run on my own Mac Studio, not paid cloud GPUs."),
]

WRITING = [
    ("Drone surveillance law in the US: a brief for builders of aerial AI",
     "https://github.com/ovbrav/drone-surveillance-law-brief",
     "Whether a police drone over your backyard is a search: the flyover cases, newer digital-privacy rulings, FAA rules and state laws, and what they mean for people building aerial AI."),
]

TODAY = datetime.date.today()
UPDATED = f"{TODAY:%B} {TODAY.day}, {TODAY.year}"
FULL_NAME = f"{NAME} {LAST_NAME}".strip()


def esc(s):
    return html.escape(s, quote=True)


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
    meta["body"] = m.group(2)
    meta["slug"] = path.stem
    meta["parts"] = [tuple(p.split("|", 1)) for p in meta["parts"].split(";;")] if meta.get("parts") else []
    return meta


# ---------- shared pieces ----------

def contact_links(primary=True):
    out = []
    if RESUME:
        out.append(f'<a class="btn primary" href="{RESUME}">Resume (PDF)</a>')
    if EMAIL:
        out.append(f'<a class="btn" href="mailto:{EMAIL}">Email</a>')
    out.append(f'<a class="btn" href="{GITHUB}">GitHub</a>')
    out.append(f'<a class="btn" href="{HUGGINGFACE}">Hugging Face</a>')
    return "".join(out)


def page(title, description, body, path, og_image, og_type="website"):
    url = f"{SITE}/{path}"
    nav = '<a href="./#projects">Projects</a><a href="./#writing">Writing</a>'
    if RESUME:
        nav += f'<a href="{RESUME}">Resume</a>'
    else:
        nav += f'<a href="{GITHUB}">GitHub</a>'
    foot_links = [f'<a href="{GITHUB}">GitHub</a>', f'<a href="{HUGGINGFACE}">Hugging Face</a>']
    if EMAIL:
        foot_links.insert(0, f'<a href="mailto:{EMAIL}">{esc(EMAIL)}</a>')
    if RESUME:
        foot_links.append(f'<a href="{RESUME}">Resume</a>')
    foot_links.append(f'<a href="{GITHUB}/ovbrav.github.io">Site source</a>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="assets/fonts/inter-latin-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css?v={CSS_VERSION}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="brand" href="./">{esc(FULL_NAME)}</a><nav aria-label="Main">{nav}</nav></div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
<p>Directed by {esc(NAME)}; built with AI coding agents. Each number links to the test behind it.</p>
<p class="foot-links">{" · ".join(foot_links)}</p>
<p class="small">Last updated {UPDATED}. No cookies or trackers.</p>
</div></footer>
</body>
</html>
"""


def media_figure(meta):
    """Click-to-play video with a poster, or a still image, for a project page."""
    slug = meta["slug"]
    mp4, still = ROOT / "media" / f"{slug}.mp4", ROOT / "media" / f"{slug}-still.webp"
    caption = f'<figcaption>{esc(meta["caption"])}</figcaption>' if meta.get("caption") else ""
    if mp4.exists() and still.exists():
        w, h = Image.open(still).size
        return (f'<figure><video controls preload="none" playsinline poster="media/{slug}-still.webp" width="{w}" height="{h}">'
                f'<source src="media/{slug}.mp4" type="video/mp4"></video>{caption}</figure>')
    if still.exists():
        w, h = Image.open(still).size
        return (f'<figure><img src="media/{slug}-still.webp" width="{w}" height="{h}" alt="{esc(meta.get("alt", ""))}">'
                f'{caption}</figure>')
    if slug == "agent-injection-guard":
        return f'<figure>{guard_diagram()}</figure>'
    return ""


def guard_diagram():
    steps = [("Tool allowlist", "planned from each user request; other tools are blocked"),
             ("Output screener", "a local model cuts injected text from tool outputs"),
             ("Taint check", "blocks risky actions that use values from the cut text")]
    rows = "".join(f'<li><b>{esc(t)}</b><span>{esc(d)}</span></li>' for t, d in steps)
    return (f'<div class="diagram" role="img" aria-label="The guard\'s three layers between an AI agent and its tools">'
            f'<p class="diagram-ends">User request and agent</p><ol>{rows}</ol><p class="diagram-ends">Tools: email, files, web, payments</p></div>')


def poster(meta, eager=False):
    slug = meta["slug"]
    f = ROOT / "media" / f"{slug}-poster.webp"
    if f.exists():
        w, h = Image.open(f).size
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return f'<img src="media/{slug}-poster.webp" width="{w}" height="{h}" alt="{esc(meta.get("alt", ""))}" {load}>'
    if slug == "agent-injection-guard":
        return guard_diagram()
    return ""


def text_links(meta, page_link=True):
    out = []
    if page_link:
        out.append(f'<a href="{meta["slug"]}.html">Project page</a>')
    if meta.get("repo"):
        out.append(f'<a href="{meta["repo"]}">Code</a>')
    if meta.get("demo"):
        out.append(f'<a href="{meta["demo"]}">Live demo</a>')
    if meta.get("model"):
        out.append(f'<a href="{meta["model"]}">Model download</a>')
    return " · ".join(out)


def chip(status):
    if not status:
        return ""
    cls = "ok" if status.lower().startswith("held-out") else "caveat"
    return f'<span class="chip {cls}">{esc(status)}</span>'


# ---------- pages ----------

def build_card(meta):
    body_html = markdown.markdown(meta["body"], extensions=["tables"])
    body_html = re.sub(r"<thead>\s*<tr>\s*<th></th>\s*<th></th>\s*</tr>\s*</thead>", "", body_html)
    body_html = body_html.replace("<th>", '<th scope="col">')
    stat = ""
    if meta.get("headline"):
        second = f'<p class="cond">{esc(meta["second"])}</p>' if meta.get("second") else ""
        stat = (f'<div class="stat"><b>{esc(meta["headline"])}</b><span>{esc(meta["headline_label"])}</span>'
                f'<p class="cond">{esc(meta.get("condition", ""))}</p>{second}</div>')
    elif meta.get("condition"):
        stat = f'<p class="cond">{esc(meta["condition"])}</p>'
    links = text_links(meta, page_link=False)
    status_html = f'<p>{chip(meta["status"])}</p>' if meta.get("status") else ""
    links_html = f'<p class="linkrow">{links}</p>' if links else ""
    body = f"""<div class="wrap">
<p class="back"><a href="./">← All projects</a></p>
<p class="eyebrow">{esc(meta["shelf"])}</p>
<h1>{esc(meta["title"])}</h1>
<p class="lede">{esc(meta["tagline"])}</p>
{status_html}
{links_html}
{media_figure(meta)}
{stat}
<article class="prose">{body_html}</article>
</div>"""
    desc = meta["tagline"]
    if meta.get("headline"):
        desc = f'{meta["headline"]} {meta["headline_label"]}. {meta["tagline"]}'
    og = make_og(meta["slug"], meta["title"], meta.get("headline", ""), meta.get("headline_label", meta["tagline"]))
    (ROOT / f'{meta["slug"]}.html').write_text(
        page(f'{meta["title"]} · {FULL_NAME}', desc[:155], body, f'{meta["slug"]}.html', og, "article"), encoding="utf-8")


def build_index(cards):
    flagships = sorted((c for c in cards.values() if c.get("order")), key=lambda c: int(c["order"]))
    results = "".join(
        f'<li><a href="{slug}.html"><b>{esc(v)}</b><span>{esc(k)}</span><i aria-hidden="true">→</i></a></li>'
        for v, k, slug in RESULTS)
    projects = ""
    for i, m in enumerate(flagships):
        if m.get("headline"):
            num = f'<p class="num"><b>{esc(m["headline"])}</b> <span>{esc(m["headline_label"])}</span></p>'
        else:
            num = f'<p class="num"><span>{esc(m.get("condition", ""))}</span></p>'
        extra = f'<p class="extra">{esc(m["extra"])}</p>' if m.get("extra") else ""
        parts = ""
        if m["parts"]:
            parts = '<p class="parts">Includes: ' + " · ".join(f'<a href="{h}">{esc(t)}</a>' for t, h in m["parts"]) + "</p>"
        projects += f"""<article class="project">
<a class="thumb" href="{m["slug"]}.html" tabindex="-1" aria-hidden="true">{poster(m, eager=(i == 0))}</a>
<div>
<h3><a href="{m["slug"]}.html">{esc(m["title"])}</a></h3>
<p class="summary">{esc(m["tagline"])}</p>
{num}
{extra}
<p class="meta">{chip(m.get("status", ""))} <span class="linkrow">{text_links(m)}</span></p>
{parts}
</div>
</article>"""
    how = "".join(f"<li>{esc(t)}</li>" for t in HOW_I_WORK)
    principles = "".join(f"<li><b>{esc(t)}.</b> {esc(d)}</li>" for t, d in PRINCIPLES)
    writing = "".join(f'<article class="writing"><h3><a href="{h}">{esc(t)}</a></h3><p>{esc(d)}</p></article>' for t, h, d in WRITING)
    email_line = f' Email me at <a href="mailto:{EMAIL}">{esc(EMAIL)}</a>.' if EMAIL else ""
    body = f"""<div class="wrap">
<section class="hero">
<h1>{esc(FULL_NAME)}</h1>
<p class="role">{esc(ROLE)}</p>
<p class="intro">{esc(INTRO)}</p>
<p class="links">{contact_links()}</p>
<ul class="results" aria-label="Headline results">{results}</ul>
</section>
<section id="projects"><h2>Projects</h2>{projects}</section>
<section id="how"><h2>How I work</h2><ol class="how">{how}</ol></section>
<section id="method"><h2>How I measure</h2><ul class="principles">{principles}</ul></section>
<section id="writing"><h2>Writing</h2>{writing}</section>
<section id="about"><h2>About</h2>
<p>I'm a community-college student in the US, building machine-learning projects on my own Mac Studio. I'm looking for internships in
machine learning, AI security, and defense or drone work.{email_line}</p></section>
</div>"""
    og = make_og("index", f"{FULL_NAME}", RESULTS[0][0], RESULTS[0][1], subtitle=ROLE)
    (ROOT / "index.html").write_text(
        page(f"{FULL_NAME} · thermal tracking and agent security",
             "70.74 mSA on Anti-UAV410, thermal search-and-rescue detection and a prompt-injection guard, each with its test protocol.",
             body, "", og), encoding="utf-8")


def build_404(cards):
    flagships = sorted((c for c in cards.values() if c.get("order")), key=lambda c: int(c["order"]))
    links = "".join(f'<li><a href="{SITE}/{m["slug"]}.html">{esc(m["title"])}</a></li>' for m in flagships)
    body = f"""<div class="wrap"><section class="hero"><h1>Page not found</h1>
<p class="intro">That page doesn't exist. Try the <a href="{SITE}/">home page</a> or one of the projects:</p><ul>{links}</ul></section></div>"""
    html_ = page(f"Page not found · {FULL_NAME}", "Page not found.", body, "404.html", "og/index.png")
    # 404 is served from any path, so make relative links absolute.
    html_ = re.sub(r'(href|src)="(?!https?:|mailto:|#|data:)([^"]*)"', lambda m: f'{m.group(1)}="{SITE}/{m.group(2).lstrip("./")}"', html_)
    (ROOT / "404.html").write_text(html_, encoding="utf-8")


# ---------- generated assets ----------

def font(size, weight=600):
    path = "DejaVuSans-Bold.ttf" if weight >= 600 else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{path}", size)
    except OSError:
        return ImageFont.load_default(size)


def wrap_text(draw, text, fnt, width):
    words, lines, line = text.split(), [], ""
    for w in words:
        t = f"{line} {w}".strip()
        if draw.textlength(t, font=fnt) <= width:
            line = t
        else:
            lines.append(line)
            line = w
    lines.append(line)
    return lines


def make_og(name, title, value, label, subtitle=""):
    """1200x630 link-preview image: name, title, one number with its label, a poster crop."""
    out = ROOT / "og" / f"{name}.png"
    out.parent.mkdir(exist_ok=True)
    im = Image.new("RGB", (1200, 630), "#FFFFFF")
    d = ImageDraw.Draw(im)
    src = ROOT / "media" / f"{name}-poster.webp"
    text_w = 1200 - 120
    if src.exists():
        p = Image.open(src).convert("RGB")
        p = p.resize((480, int(480 * p.height / p.width)))
        im.paste(p, (1200 - 60 - 480, (630 - p.height) // 2))
        text_w = 1200 - 60 - 480 - 60 - 60
    d.rectangle((0, 0, 1200, 10), fill="#1A56C4")
    d.text((60, 60), FULL_NAME, font=font(30), fill="#4B5563")
    y = 120
    for line in wrap_text(d, title, font(52), text_w)[:3]:
        d.text((60, y), line, font=font(52), fill="#111418")
        y += 64
    if subtitle:
        for line in wrap_text(d, subtitle, font(26, 400), text_w)[:3]:
            d.text((60, y + 10), line, font=font(26, 400), fill="#4B5563")
            y += 36
        y += 20
    if value:
        d.text((60, y + 30), value, font=font(84), fill="#111418")
        yy = y + 135
        for line in wrap_text(d, label, font(26, 400), text_w)[:3]:
            d.text((60, yy), line, font=font(26, 400), fill="#4B5563")
            yy += 34
    im.save(out, optimize=False)
    return f"og/{name}.png"


def make_icons():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><style>.m{stroke:#A64B00;fill:none}.d{fill:#A64B00}
@media (prefers-color-scheme:dark){.m{stroke:#FFA24D}.d{fill:#FFA24D}}</style>
<circle class="m" cx="16" cy="16" r="10.5" stroke-width="3"/><path class="m" d="M16 1v7M16 24v7M1 16h7M24 16h7" stroke-width="3"/><circle class="d" cx="16" cy="16" r="3.5"/></svg>"""
    (ROOT / "favicon.svg").write_text(svg)
    for size, name, bg in [(32, "favicon.ico", None), (180, "apple-touch-icon.png", "#FFFFFF")]:
        s = size * 4
        im = Image.new("RGBA", (s, s), bg or (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c, r, w = s / 2, s * 10.5 / 32 * (0.8 if bg else 1), max(2, int(s * 3 / 32))
        d.ellipse((c - r, c - r, c + r, c + r), outline="#A64B00", width=w)
        k = r + s * 5 / 32
        for a, b in [((c, c - k), (c, c - r + w)), ((c, c + r - w), (c, c + k)), ((c - k, c), (c - r + w, c)), ((c + r - w, c), (c + k, c))]:
            d.line((a, b), fill="#A64B00", width=w)
        dr = s * 3.5 / 32
        d.ellipse((c - dr, c - dr, c + dr, c + dr), fill="#A64B00")
        im = im.resize((size, size), Image.LANCZOS)
        im.save(ROOT / name, **({"sizes": [(32, 32)]} if name.endswith(".ico") else {}))


def make_sitemap(cards):
    urls = [f"{SITE}/"] + [f"{SITE}/{s}.html" for s in sorted(cards)]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")


def main():
    cards = {p.stem: parse(p) for p in sorted((ROOT / "cards").glob("*.md"))}
    make_icons()
    for meta in cards.values():
        build_card(meta)
    build_index(cards)
    build_404(cards)
    make_sitemap(cards)
    print(f"built index.html, 404.html + {len(cards)} project pages")


if __name__ == "__main__":
    main()
