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

# Flagships lead the home page with big feature cards. Every number comes from the model card.
FEATURED = [
    ("aerial-awareness", "Thermal search and rescue", [
        ("0.84", "person AP50 with whole capture days held out (3 folds pooled)"),
        ("0.31", "on real rescue footage it never trained on; 0.45 with zoomed tiles"),
        ("0.95", "on the official HIT-UAV split (optimistic: shared flights), vs 0.94 published"),
    ]),
    ("thermal-drone-tracker", "Counter-drone tracking", [
        ("71.02", "mSA on Anti-UAV410, above the best published result found (69.18)"),
        ("10 / 10", "Anti-UAV410 attributes ahead of SiamDT, re-scored from released results"),
        ("43.07", "mSA on CST, trained only on Anti-UAV410 (comparable trackers: about 31)"),
    ]),
]

# Work in progress: shown without a link or numbers until results are final.
IN_PROGRESS = [
    ("Prompt-injection defense for local AI agents",
     "A layered guard (tool allowlist, a local model screening tool outputs, provenance checks on risky actions) "
     "tested on the AgentDojo benchmark with local models only. Held-out results and adaptive attacks are running now."),
]

# Smaller tiles below the flagships.
PROJECTS = [
    ("drone-detector", [("4.5%", "false alarms on drone-free photos, down from 69%"), ("92.8%", "recall on 8,349 held-out images")]),
    ("drone-tracker", [("19", "ID switches, down from 72 after tuning"), ("0", "false tracks on a no-drone clip")]),
    ("drone-audio", [("90%", "of drones heard at equal noise, vs 24% baseline"), ("0.7%", "false alarms on site background")]),
    ("drone-ops-assistant", [("26% → 95%", "correct with retrieval, same local model"), ("0", "cloud calls")]),
    ("drone-synth", [("21% → 11%", "false alarms with synthetic data, when real data is scarce"), ("0", "measurable gain with plenty of real data")]),
    ("local-llm-bench", [("3x", "faster: Gemma 4 E4B matched Qwen 27B"), ("100", "graded items across 3 suites")]),
    ("prompttinker", [("2.3 → 8.0", "prompt score on held-out ideas"), ("0", "dependencies")]),
]

PRINCIPLES = [
    ("Held-out tests", "Every headline number is on data that was never used for training or for choosing settings. Where I broke that rule, the card says so."),
    ("Controls", "A fair control run turned a would-be \"synthetic data works\" into an honest finding, and became a better detector."),
    ("Failure analysis", "Each card lists what the model gets wrong, with examples, not only what it gets right."),
    ("License honesty", "Ultralytics YOLO is AGPL-3.0 and ESC-50 is non-commercial. The cards say what that means for reuse."),
    ("Local first", "Training, benchmarks and the LLM assistant run on my own Mac Studio, not paid cloud GPUs."),
]

CSS_VERSION = "2"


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
    return f'<img class="{cls}" src="media/{slug}.jpg" alt="Sample output of {slug}" loading="lazy">'


def links(meta, card=True):
    out = []
    if card:
        out.append(f'<a class="btn primary" href="{meta["slug"]}.html">Model card</a>')
    out.append(f'<a class="btn" href="{meta["repo"]}">Code</a>')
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
{media(meta["slug"])}
{extra}
<article class="prose">{body_html}</article>
</main>"""
    (ROOT / f'{meta["slug"]}.html').write_text(
        page(f'{meta["title"]}: model card · {NAME}', meta["tagline"], body), encoding="utf-8")


def stats_html(stats):
    return "".join(f'<div class="stat"><b>{html.escape(v)}</b><span>{html.escape(k)}</span></div>' for v, k in stats)


def build_index(cards):
    featured = ""
    for slug, label, stats in FEATURED:
        meta = cards[slug]
        featured += f"""<section class="feature">
<a href="{slug}.html" class="feature-media">{media(slug, "thumb")}</a>
<div class="feature-body">
<p class="badge">Flagship · {html.escape(label)}</p>
<h3><a href="{slug}.html">{html.escape(meta["title"])}</a></h3>
<p>{html.escape(meta["tagline"])}</p>
<div class="stats three">{stats_html(stats)}</div>
<div class="links">{links(meta)}</div>
</div>
</section>"""

    wip = "".join(f"""<div class="wip"><p class="badge muted">In progress</p><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p></div>"""
                  for t, d in IN_PROGRESS)

    tiles = ""
    for slug, stats in PROJECTS:
        meta = cards[slug]
        tiles += f"""<section class="tile">
<a href="{slug}.html" class="tile-media">{media(slug, "thumb")}</a>
<div class="tile-body">
<p class="eyebrow">{html.escape(meta["shelf"])}</p>
<h3><a href="{slug}.html">{html.escape(meta["title"])}</a></h3>
<p>{html.escape(meta["tagline"])}</p>
<div class="stats">{stats_html(stats)}</div>
<div class="links">{links(meta)}</div>
</div>
</section>"""

    principles = "".join(f"<li><b>{html.escape(t)}.</b> {html.escape(d)}</li>" for t, d in PRINCIPLES)
    stack = """<div class="stack" aria-label="How the counter-drone projects connect">
<div class="node"><a href="drone-synth.html">Synthetic data</a><small>Blender renders</small></div><span class="arrow">→</span>
<div class="node"><a href="drone-detector.html">Camera detector</a><small>YOLO, in browser</small></div><span class="arrow">→</span>
<div class="node"><a href="drone-tracker.html">Tracker + alerts</a><small>IDs, zones, events</small></div><span class="arrow">←</span>
<div class="node"><a href="drone-audio.html">Microphone detector</a><small>CNN, in browser</small></div>
<div class="node wide"><a href="drone-ops-assistant.html">Ops assistant</a><small>Local LLM answers FAA rule questions about the flight, with citations</small></div>
</div>"""
    body = f"""<main class="wrap">
<section class="hero">
<h1>AI and counter-drone projects, measured honestly.</h1>
<p class="lede">I'm {NAME}, a student building machine-learning projects end to end, trained on my own Mac Studio and tested
on held-out data. Every project has a model card that says how it was tested and where it fails.</p>
</section>
<section id="flagships">
<h2 class="first">Flagship projects</h2>
<p class="shelf-intro">The two projects I'd show first: thermal-camera AI for finding lost people and for tracking tiny drones, each scored against published baselines.</p>
<div class="features">{featured}</div>
{wip}
</section>
<section id="projects">
<h2>More projects</h2>
<p class="shelf-intro">Earlier and supporting work: a counter-drone stack (camera, tracker, microphone, synthetic data, FAA rules assistant) and tools for local language models.</p>
<div class="grid small">{tiles}</div>
<h3 class="stack-title">How the counter-drone projects connect</h3>
{stack}
</section>
<section class="principles"><h2>How I measure</h2><ul>{principles}</ul></section>
</main>"""
    (ROOT / "index.html").write_text(
        page(f"{NAME} · AI and counter-drone projects",
             "Machine-learning projects with honest model cards: thermal search and rescue, thermal counter-drone tracking, drone detection, acoustic sensing, local LLMs.",
             body, home=True), encoding="utf-8")


def main():
    cards = {p.stem: parse(p) for p in sorted((ROOT / "cards").glob("*.md"))}
    for meta in cards.values():
        build_card(meta)
    build_index(cards)
    print(f"built index.html + {len(cards)} model cards")


if __name__ == "__main__":
    main()
