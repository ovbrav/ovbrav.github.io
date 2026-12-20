"""Build the static portfolio site: cards/*.md -> <slug>.html, plus index.html.

    pip install markdown
    python build.py
"""
import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
NAME = "Oliver"
GITHUB = "https://github.com/ovbrav"

# The three flagships, in order. Every number comes from the model card.
# parts: (label, href) links to the smaller projects folded into each flagship.
FEATURED = [
    ("thermal-drone-tracker", "Counter-drone tracking", [
        ("71.02", "mSA on Anti-UAV410, above every published result found using the standard protocol (MCATrack 69.18)"),
        ("43.07", "mSA on CST, trained only on Anti-UAV410 (comparable trackers: about 31)"),
        ("3.8 fps", "end to end on 6 CPU threads in the C++ build, with 0 of 94,711 frames differing from Python"),
    ], [("C++ edge build", "https://github.com/ovbrav/thermal-drone-tracker/tree/main/cpp"),
        ("Camera detector + live demo", "drone-detector.html"),
        ("Tracking console", "drone-tracker.html")]),
    ("agent-injection-guard", "Prompt-injection defense", [
        ("3", "defense layers between the agent and its tools"),
        ("0", "cloud calls: agent and screener are local open-weight models"),
        ("Held out", "tuned on one AgentDojo suite, tested once on the others"),
    ], [("Local model benchmark (cost table)", "local-llm-bench.html")]),
    ("aerial-awareness", "Thermal search and rescue", [
        ("0.84", "person AP50 with whole capture days held out (3 folds pooled)"),
        ("0.31", "on real rescue footage it never trained on; 0.45 with zoomed tiles"),
        ("0.95", "on the official HIT-UAV split (optimistic: shared flights), vs 0.94 published"),
    ], []),
]

WRITING = [
    ("Drone surveillance law in the US: a brief for builders of aerial AI",
     "https://github.com/ovbrav/drone-surveillance-law-brief",
     "Whether a police drone over your backyard is a search: the flyover cases, newer digital-privacy rulings, FAA rules and state laws, and what they mean for people building aerial AI."),
]

PRINCIPLES = [
    ("Held-out tests", "Every headline number is on data that was never used for training or for choosing settings. Where I broke that rule, the card says so."),
    ("Adaptive attacks", "A defense is only tested once someone tries to beat it on purpose, so the injection guard is attacked with attacks written against it."),
    ("Failure analysis", "Each card lists what the model gets wrong, with examples, not only what it gets right."),
    ("License honesty", "Ultralytics YOLO is AGPL-3.0 and several datasets are research-only. The cards say what that means for reuse."),
    ("Local first", "Training, benchmarks and the agents' language models run on my own Mac Studio, not paid cloud GPUs."),
]

# Hero strip: headline numbers repeated from FEATURED, same wording.
HERO_STATS = [
    ("71.02", "mSA on Anti-UAV410, above every published result found using the standard protocol"),
    ("43.07", "mSA on CST, trained only on Anti-UAV410"),
    ("0.84", "person AP50 with whole capture days held out"),
]

CSS_VERSION = "4"


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
    meta["body"] = m.group(2)
    meta["slug"] = path.stem
    return meta


LOGO = ("<svg class='logo' viewBox='0 0 32 32' aria-hidden='true'><circle cx='16' cy='16' r='11' fill='none' stroke='currentColor' stroke-width='2.5'/>"
        "<path d='M16 1v7M16 24v7M1 16h7M24 16h7' stroke='currentColor' stroke-width='2.5'/><circle cx='16' cy='16' r='3' fill='currentColor'/></svg>")
GH_ICON = ("<svg viewBox='0 0 16 16' aria-hidden='true'><path fill='currentColor' d='M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 "
           "0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 "
           "2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 "
           "2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 "
           "1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z'/></svg>")


def page(title, description, body, home=False):
    prefix = "" if home else "./"
    nav = (f'<a href="{prefix}#flagships">Projects</a><a href="{prefix}#writing">Writing</a>'
           f'<a href="{prefix}#method">Method</a><a class="gh" href="{GITHUB}">{GH_ICON}<span>GitHub</span></a>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta name="theme-color" content="#07090d">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css?v={CSS_VERSION}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><circle cx='16' cy='16' r='11' fill='none' stroke='%23ff8a3d' stroke-width='3'/><circle cx='16' cy='16' r='3.5' fill='%23ff8a3d'/></svg>">
</head>
<body class="{'home' if home else 'sub'}">
<div class="bg" aria-hidden="true"></div>
<header class="top"><div class="wrap"><a class="brand" href="./">{LOGO}<span>{NAME}</span></a><nav>{nav}</nav></div></header>
{body}
<footer><div class="wrap foot">
<div><a class="brand" href="./">{LOGO}<span>{NAME}</span></a><p>Built and measured by {NAME}. Every number on this site comes from a held-out test described in its model card.</p></div>
<div class="foot-links"><a href="{GITHUB}">GitHub</a><a href="{GITHUB}/ovbrav.github.io">Source for this site</a></div>
</div></footer>
</body>
</html>
"""


def media(slug, cls="media"):
    mp4 = ROOT / "media" / f"{slug}.mp4"
    if mp4.exists():
        return (f'<video class="{cls}" src="media/{slug}.mp4" poster="media/{slug}.jpg" autoplay muted loop '
                f'playsinline preload="metadata" aria-label="Demo of {slug}"></video>')
    if (ROOT / "media" / f"{slug}.jpg").exists():
        return f'<img class="{cls}" src="media/{slug}.jpg" alt="Sample output of {slug}" loading="lazy">'
    return ""


def links(meta, card=True):
    out = []
    if card:
        out.append(f'<a class="btn primary" href="{meta["slug"]}.html">Model card <span aria-hidden="true">→</span></a>')
    if meta.get("repo"):
        out.append(f'<a class="btn" href="{meta["repo"]}">{GH_ICON} Code</a>')
    elif meta.get("status"):
        out.append(f'<span class="note">{html.escape(meta["status"])}</span>')
    if meta.get("demo"):
        out.append(f'<a class="btn" href="{meta["demo"]}">Live demo</a>')
    return "".join(out)


def build_card(meta):
    body_html = markdown.markdown(meta["body"], extensions=["tables"])
    # Two-column "At a glance" tables have an empty header row; drop it.
    body_html = re.sub(r"<thead>\s*<tr>\s*<th></th>\s*<th></th>\s*</tr>\s*</thead>", "", body_html)
    visual = media(meta["slug"]) or panel(meta["slug"])
    body = f"""<main class="card-page">
<section class="card-hero"><div class="wrap narrow">
<a class="back" href="./">← All projects</a>
<p class="eyebrow">{html.escape(meta["shelf"])} · Model card</p>
<h1>{html.escape(meta["title"])}</h1>
<p class="lede">{html.escape(meta["tagline"])}</p>
<div class="links">{links(meta, card=False)}</div>
</div></section>
<div class="wrap narrow">
<div class="frame">{visual}</div>
<article class="prose">{body_html}</article>
</div>
</main>"""
    (ROOT / f'{meta["slug"]}.html').write_text(
        page(f'{meta["title"]}: model card · {NAME}', meta["tagline"], body), encoding="utf-8")


def stats_html(stats):
    return "".join(f'<div class="stat"><b>{html.escape(v)}</b><span>{html.escape(k)}</span></div>' for v, k in stats)


def panel(slug):
    """Stand-in for a demo video: how the defense's layers sit between the agent and its tools."""
    if slug != "agent-injection-guard":
        return ""
    steps = [("User request", "plans which tools this task may use"),
             ("Tool allowlist", "other tools are blocked for this request"),
             ("Output screener", "a local model cuts injected text from tool outputs"),
             ("Provenance check", "risky actions need arguments that trace back to the user")]
    rows = "".join(f'<li><b>{html.escape(t)}</b><span>{html.escape(d)}</span></li>' for t, d in steps)
    return f'<div class="panel"><p class="panel-title">How the guard works</p><ol>{rows}</ol></div>'


def build_index(cards):
    featured = ""
    for n, (slug, label, stats, parts) in enumerate(FEATURED, 1):
        meta = cards[slug]
        visual = media(slug, "thumb") or panel(slug)
        parts_html = ""
        if parts:
            parts_html = '<div class="parts"><span>Includes</span>' + "".join(
                f'<a href="{href}">{html.escape(t)}</a>' for t, href in parts) + "</div>"
        featured += f"""<article class="feature{' flip' if n % 2 == 0 else ''}">
<a href="{slug}.html" class="frame feature-media" aria-label="{html.escape(meta["title"])} model card">{visual}</a>
<div class="feature-body">
<p class="kicker"><span class="num">{n:02d}</span>{html.escape(label)}</p>
<h3><a href="{slug}.html">{html.escape(meta["title"])}</a></h3>
<p class="tagline">{html.escape(meta["tagline"])}</p>
<div class="stats">{stats_html(stats)}</div>
{parts_html}
<div class="links">{links(meta)}</div>
</div>
</article>"""

    writing = "".join(f'<a class="write-card" href="{href}"><span class="kicker">Policy brief</span><b>{html.escape(t)}</b>'
                      f'<span class="desc">{html.escape(d)}</span><span class="go">Read on GitHub →</span></a>' for t, href, d in WRITING)
    principles = "".join(f'<div class="principle"><span class="num">{i:02d}</span><b>{html.escape(t)}</b><p>{html.escape(d)}</p></div>'
                         for i, (t, d) in enumerate(PRINCIPLES, 1))
    strip = "".join(f'<div><b>{html.escape(v)}</b><span>{html.escape(k)}</span></div>' for v, k in HERO_STATS)
    body = f"""<main>
<section class="hero"><div class="wrap">
<p class="pill"><span class="dot"></span>Thermal vision · Counter-drone · Agent security</p>
<h1>Thermal drone AI and agent security, <span class="grad">measured honestly.</span></h1>
<p class="lede">I'm {NAME}, a student building machine-learning projects end to end, trained on my own Mac Studio and tested
on held-out data. Every project has a model card that says how it was tested and where it fails.</p>
<div class="links"><a class="btn primary" href="#flagships">See the flagships <span aria-hidden="true">↓</span></a><a class="btn" href="{GITHUB}">{GH_ICON} GitHub</a></div>
<div class="strip">{strip}</div>
</div></section>
<section id="flagships" class="section"><div class="wrap">
<div class="section-head"><p class="kicker">Flagship projects</p><h2>Three projects, each tested on data it never saw.</h2></div>
<div class="features">{featured}</div>
</div></section>
<section id="writing" class="section"><div class="wrap">
<div class="section-head"><p class="kicker">Writing</p><h2>Law and policy for aerial AI</h2></div>
{writing}
</div></section>
<section id="method" class="section"><div class="wrap">
<div class="section-head"><p class="kicker">Method</p><h2>How I measure</h2></div>
<div class="principles">{principles}</div>
</div></section>
</main>"""
    (ROOT / "index.html").write_text(
        page(f"{NAME} · Thermal drone AI and agent security",
             "Three flagship machine-learning projects with honest model cards: a thermal counter-drone tracker, a prompt-injection defense for local AI agents, and thermal search and rescue.",
             body, home=True), encoding="utf-8")


def main():
    cards = {p.stem: parse(p) for p in sorted((ROOT / "cards").glob("*.md"))}
    for meta in cards.values():
        build_card(meta)
    build_index(cards)
    print(f"built index.html + {len(cards)} model cards")


if __name__ == "__main__":
    main()
