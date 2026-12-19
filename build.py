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
        ("3.8 fps", "end to end on 6 CPU threads in the C++ build (8 fps detector at 672 px), same answers as Python"),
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

CSS_VERSION = "3"


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
    meta["body"] = m.group(2)
    meta["slug"] = path.stem
    return meta


def page(title, description, body, home=False):
    nav_home = "" if home else '<a href="./">← All projects</a>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<link rel="stylesheet" href="style.css?v={CSS_VERSION}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><circle cx='16' cy='16' r='12' fill='none' stroke='%232563eb' stroke-width='3'/><circle cx='16' cy='16' r='3' fill='%232563eb'/></svg>">
</head>
<body>
<header class="top"><div class="wrap"><a class="brand" href="./">{NAME}</a><nav>{nav_home}<a href="{GITHUB}">GitHub</a></nav></div></header>
{body}
<footer><div class="wrap">Built and measured by {NAME}. Source for this site: <a href="{GITHUB}/ovbrav.github.io">ovbrav.github.io</a>.</div></footer>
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
        out.append(f'<a class="btn primary" href="{meta["slug"]}.html">Model card</a>')
    if meta.get("repo"):
        out.append(f'<a class="btn" href="{meta["repo"]}">Code</a>')
    elif meta.get("status"):
        out.append(f'<span class="note">{html.escape(meta["status"])}</span>')
    if meta.get("demo"):
        out.append(f'<a class="btn" href="{meta["demo"]}">Live demo</a>')
    return "".join(out)


def build_card(meta):
    body_html = markdown.markdown(meta["body"], extensions=["tables"])
    # Two-column "At a glance" tables have an empty header row; drop it.
    body_html = re.sub(r"<thead>\s*<tr>\s*<th></th>\s*<th></th>\s*</tr>\s*</thead>", "", body_html)
    extra = ""
    if meta["slug"] == "drone-synth":
        extra = '<img class="media" src="media/drone-synth-results.png" alt="Results chart" loading="lazy">'
    body = f"""<main class="wrap card-page">
<p class="eyebrow">{html.escape(meta["shelf"])} · Model card</p>
<h1>{html.escape(meta["title"])}</h1>
<p class="lede">{html.escape(meta["tagline"])}</p>
<div class="links">{links(meta, card=False)}</div>
{media(meta["slug"]) or panel(meta["slug"])}
{extra}
<article class="prose">{body_html}</article>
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
            parts_html = '<p class="parts"><span>Includes</span>' + "".join(
                f'<a href="{href}">{html.escape(t)}</a>' for t, href in parts) + "</p>"
        featured += f"""<section class="feature">
<a href="{slug}.html" class="feature-media">{visual}</a>
<div class="feature-body">
<p class="badge">Flagship {n} · {html.escape(label)}</p>
<h3><a href="{slug}.html">{html.escape(meta["title"])}</a></h3>
<p>{html.escape(meta["tagline"])}</p>
<div class="stats three">{stats_html(stats)}</div>
{parts_html}
<div class="links">{links(meta)}</div>
</div>
</section>"""

    writing = "".join(f'<li><a href="{href}">{html.escape(t)}</a><br><span>{html.escape(d)}</span></li>' for t, href, d in WRITING)
    principles = "".join(f"<li><b>{html.escape(t)}.</b> {html.escape(d)}</li>" for t, d in PRINCIPLES)
    body = f"""<main class="wrap">
<section class="hero">
<h1>Thermal drone AI and agent security, measured honestly.</h1>
<p class="lede">I'm {NAME}, a student building machine-learning projects end to end, trained on my own Mac Studio and tested
on held-out data. Every project has a model card that says how it was tested and where it fails.</p>
</section>
<section id="flagships">
<div class="features">{featured}</div>
</section>
<section class="writing"><h2>Writing</h2><ul>{writing}</ul></section>
<section class="principles"><h2>How I measure</h2><ul>{principles}</ul></section>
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
