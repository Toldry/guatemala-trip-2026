"""Build the static HTML site (no Jekyll) for GitHub Pages.

Sources: src/versions/<semver>.md (one file per version)
Output:  the repository root:
    index.html          latest version (honours ?v=X.Y.Z by redirecting)
    vX.Y.Z/             each version (v1/ … v5/ redirect to X.0.0)
    assets/             css + js, versions.json
"""
import html
import json
import re
import shutil
import unicodedata
from pathlib import Path

import markdown

SRC = Path(__file__).resolve().parent.parent / "src" / "versions"
OUT = Path(__file__).resolve().parent.parent

def V(vid, date, label, summary):
    return {"id": vid, "date": date, "label": label, "summary": summary}


# Semantic versions: MAJOR = the plan changes, MINOR = content added,
# PATCH = corrections. Each has src/versions/<id>.md.
VERSIONS = [
    V("1.0.0", "22 Nov 2026", "First draft",
      "Driving loop: Antigua, Atitlán, Chichi festival, Xela, Semuc, Tikal."),
    V("2.0.0", "23 Nov 2026", "For first-timers, flying to Tikal",
      "An introduction to each place; fly GUA ↔ Flores for Tikal and Yaxhá."),
    V("3.0.0", "23 Nov 2026", "Driving to Tikal and back",
      "No flights: Semuc Champey, Tikal and Yaxhá by car, then back to GUA."),
    V("4.0.0", "23 Nov 2026", "Flights, swimming, bookings",
      "Fits the 21:25 arrival and 02:30 departure; swimming, operators, maps."),
    V("5.0.0", "23 Nov 2026", "€ prices, links, safety",
      "Q + € prices, links, crowd notes, health and safety, new maps."),
    V("5.0.1", "23 Nov 2026", "List fix", "Nested lists display correctly."),
    V("5.1.0", "23 Nov 2026", "Medicine kit explained",
      "Every medicine explained; jargon spelled out."),
    V("5.1.1", "23 Nov 2026", "Daily timeline",
      "A gridline for every day on the timeline."),
    V("5.2.0", "23 Nov 2026", "Practical notes per stop",
      "Notes box per stop; summary lists link back."),
    V("5.2.1", "23 Nov 2026", "Car type", "Small SUV, not a 4×4, and why."),
    V("5.3.0", "23 Nov 2026", "Car pick-up options",
      "Where to pick up the car; Antigua parking."),
    V("5.3.1", "23 Nov 2026", "Dengue", "December dengue risk."),
    V("6.0.0", "23 Nov 2026", "Car from the airport, new maps",
      "Car picked up on arrival; 30 m terrain maps."),
    V("6.1.0", "23 Nov 2026", "Trip cost", "Low/high cost estimate."),
    V("6.2.0", "23 Nov 2026", "Cycling",
      "Antigua bike ride; two cycling swap options."),
    V("6.3.0", "23 Nov 2026", "Daily distances",
      "Walking and cycling km per day, low–high."),
    V("6.4.0", "24 Nov 2026", "Calendar feed",
      "trip.ics to subscribe to in Google Calendar."),
    V("6.5.0", "24 Nov 2026", "Naturism",
      "Clothing-optional options near the route."),
    V("6.5.1", "24 Nov 2026", "Swimwear note removed",
      "Removed the Atitlán swimwear note."),
    V("6.6.0", "24 Nov 2026", "Works offline",
      "Installable app; guide and calendar links work offline."),
    V("6.7.0", "26 Nov 2026", "A plan for every day",
      "Every day 13–31 Dec has its own section and calendar events."),
    V("6.8.0", "26 Nov 2026", "Options side by side",
      "Alternative plans shown as Option 1 / Option 2, in the guide and calendar."),
    V("6.9.0", "26 Nov 2026", "Hot springs after Tajumulco",
      "Hot springs move to 23 Dec, after the summit; 21 Dec afternoon is free."),
    V("6.10.0", "26 Nov 2026", "Kayak on Atitlán",
      "Optional morning kayak or paddleboard on Lake Atitlán, 18 Dec."),
    V("6.11.0", "26 Nov 2026", "Day room on 30 Dec",
      "A day room before the 02:30 flight, with or without the car."),
    V("6.11.1", "26 Nov 2026", "Lodging blocks as booked",
      "Calendar lodging blocks run from check-in to check-out day."),
    V("7.0.0", "26 Nov 2026", "No Chichicastenango",
      "Chichi dropped; 20 Dec is a lake morning, then straight to Xela."),
    V("7.0.1", "26 Nov 2026", "Heading fix",
      "A naturism paragraph no longer shows as a heading."),
    V("7.1.0", "26 Nov 2026", "Car-free alternative",
      "A public-transport version of the trip, with its own page and calendar."),
    V("7.1.1", "27 Nov 2026", "Car-free page fix",
      "The car-free page no longer hides Part 1 to 22 Dec on wide screens."),
    V("7.2.0", "27 Nov 2026", "Zipline at Atitlán",
      "Zipline and butterfly dome at the Reserva Natural Atitlán, 18 Dec."),
    V("7.3.0", "27 Nov 2026", "Dark mode",
      "Light or dark colours, following the device setting."),
    V("7.4.0", "11 Dec 2026", "Early arrival, 11–13 Dec",
      "One of you lands on 11 Dec: bouldering, Pacaya, farms, as options."),
    V("7.4.1", "11 Dec 2026", "Cheaper airport shuttle",
      "11 Dec: a US$18 shared shuttle at 14:30 as the cheapest way to Antigua."),
]
LATEST = VERSIONS[-1]["id"]


# ------------------------------------------------------------ markdown
def slugify(value, separator="-"):
    """GitHub-style heading ids (keeps accented letters)."""
    value = re.sub(r"<[^>]+>", "", value)
    value = html.unescape(value).strip().lower()
    value = "".join(ch for ch in value
                    if ch in " -_" or unicodedata.category(ch)[0] in "LN")
    return value.replace(" ", separator)


BARE_URL = re.compile(
    r"(?<![<\"'=\]/])(?<!\]\()\b((?:https?://|www\.)[^\s<>)\]|]+[^\s<>)\]|.,;:!?'\"])")


def linkify_bare_urls(text):
    """Wrap bare URLs in <...> so Markdown turns them into links."""
    out = []
    in_code = False
    for line in text.split("\n"):
        if line.startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code or line.startswith("<pre"):
            out.append(line)
            continue
        out.append(BARE_URL.sub(
            lambda m: (f"<{m.group(1)}>" if m.group(1).startswith("http")
                       else f"[{m.group(1)}](https://{m.group(1)})"), line))
    return "\n".join(out)


LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+\.) ")


def normalise_lists(text):
    """Python-Markdown needs 4-space nesting and a blank line before lists."""
    out = []
    in_code = False
    for line in text.split("\n"):
        if line.startswith("```") or line.startswith("<pre"):
            in_code = not in_code if line.startswith("```") else in_code
        match = LIST_ITEM.match(line)
        if match and not in_code:
            indent = len(match.group(1))
            line = " " * (indent * 2) + line.lstrip()
            previous = out[-1] if out else ""
            if previous.strip() and not LIST_ITEM.match(previous) \
                    and not previous.startswith(" ") and indent == 0:
                out.append("")
        out.append(line)
    return "\n".join(out)


# Image sizes, written into <img width height> so the browser reserves the
# space before a lazy image loads. Without them, images that load while an
# anchor link scrolls past them push the target heading down the page.
# Remote (Wikimedia) sizes are looked up once and cached in this file.
IMAGE_SIZE_CACHE = OUT / "src" / "image_sizes.json"
_image_sizes = None


def image_size(src):
    global _image_sizes
    if _image_sizes is None:
        _image_sizes = (json.loads(IMAGE_SIZE_CACHE.read_text())
                        if IMAGE_SIZE_CACHE.exists() else {})
    from PIL import Image
    if not src.startswith(("http://", "https://")):
        local = OUT / re.sub(r"^(\.\./)+", "", src)
        if not local.exists():
            return None
        with Image.open(local) as image:
            return image.size
    if src not in _image_sizes:
        size = commons_thumb_size(src)
        if not size:
            return None
        _image_sizes[src] = size
        IMAGE_SIZE_CACHE.write_text(
            json.dumps(_image_sizes, indent=1, sort_keys=True) + "\n")
    return tuple(_image_sizes[src])


def commons_thumb_size(src):
    """Size of a Special:FilePath/<name>?width=N thumbnail, from the
    Wikimedia Commons API (one small JSON request, not the image)."""
    import time
    import urllib.parse
    import urllib.request
    match = re.match(r"https://commons\.wikimedia\.org/wiki/Special:FilePath/"
                     r"([^?]+)(?:\?width=(\d+))?$", src)
    if not match:
        print(f"warning: no size for {src}: not a Commons FilePath URL")
        return None
    name = urllib.parse.unquote(match.group(1))
    query = urllib.parse.urlencode({
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "size", "iiurlwidth": match.group(2) or "1280",
        "titles": "File:" + name})
    request = urllib.request.Request(
        "https://commons.wikimedia.org/w/api.php?" + query,
        headers={"User-Agent": "trip-guide-build/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                pages = json.load(response)["query"]["pages"]
            info = next(iter(pages.values()))["imageinfo"][0]
            width = info.get("thumbwidth") or info["width"]
            height = info.get("thumbheight") or info["height"]
            return [width, height]
        except Exception as error:  # offline or rate-limited: no size
            last_error = error
            time.sleep(2 * (attempt + 1))
    print(f"warning: no size for {src}: {last_error}")
    return None


def add_image_sizes(body):
    def add(match):
        tag = match.group(0)
        if " width=" in tag:
            return tag
        src = re.search(r'src="([^"]+)"', tag)
        size = image_size(html.unescape(src.group(1))) if src else None
        if not size:
            return tag
        return tag.replace("<img ", f'<img width="{size[0]}" height="{size[1]}" ', 1)
    return re.sub(r"<img [^>]*>", add, body)


def render(md_text, depth):
    prefix = "../" * depth
    md_text = re.sub(r'\{\{\s*"/maps/([^"]+)\.png"\s*\|\s*relative_url\s*\}\}',
                     lambda m: f"{prefix}maps/web/{m.group(1)}.jpg", md_text)
    md_text = md_text.replace("- [x] ", "- ☑ ")
    md_text = md_text.replace("- [ ] ", "- ☐ ")
    md_text = linkify_bare_urls(md_text)
    md_text = normalise_lists(md_text)
    converter = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists", "md_in_html",
                    "toc"],
        extension_configs={"toc": {"slugify": slugify}},
        output_format="html5")
    body = converter.convert(md_text)
    toc_html = sidebar_toc(converter.toc_tokens)
    # the in-page "Contents" list is only needed when there's no sidebar
    body = wrap_inline_toc(body)
    body = add_image_sizes(body)
    body = body.replace("<img ", '<img loading="lazy" ')
    body = re.sub(r'<a href="(https?://[^"]+)"',
                  r'<a href="\1" target="_blank" rel="noopener"', body)
    body = body.replace("<table>", '<div class="table-wrap"><table>')
    body = body.replace("</table>", "</table></div>")
    return body, toc_html


def wrap_inline_toc(body):
    """Wrap the "Contents" paragraph and its whole list in .inline-toc.

    The list is matched by counting nested <ul> tags, so it works whether or
    not the last entry has sub-entries (a lazy regex once swallowed half of
    the car-free page, hiding it on wide screens).
    """
    start = body.find("<p><strong>Contents</strong></p>")
    if start < 0:
        return body
    first = body.find("<ul>", start)
    depth, pos = 0, first
    for tag in re.finditer(r"<(/?)ul\b[^>]*>", body[first:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            pos = first + tag.end()
            break
    else:
        return body
    return (body[:start] + '<div class="inline-toc">' + body[start:pos]
            + "</div>" + body[pos:])


def sidebar_toc(tokens):
    """Nested <nav> list of h2-h4 headings for the sticky sidebar."""
    flat = []

    def walk(items):
        for item in items:
            flat.append((item["level"], item["id"], item["name"]))
            walk(item["children"])
    walk(tokens)
    while flat and flat[0][0] != 2:
        flat.pop(0)
    flat = [entry for entry in flat if 2 <= entry[0] <= 4]
    if not flat:
        return ""
    out, depth = [], 1
    out.append('<ul class="toc-l2">')
    previous = 2
    for level, anchor, name in flat:
        if level > previous:
            for lv in range(previous + 1, level + 1):
                out.append(f'<ul class="toc-l{lv}">')
        elif level < previous:
            for _ in range(previous - level):
                out.append("</li></ul>")
            out.append("</li>")
        elif out[-1] != '<ul class="toc-l2">':
            out.append("</li>")
        out.append(f'<li><a href="#{anchor}" data-level="{level}">{name}</a>')
        previous = level
    for _ in range(previous - 2):
        out.append("</li></ul>")
    out.append("</li></ul>")
    return ('<aside class="sidebar" aria-label="Contents">'
            '<div class="sidebar-inner">'
            '<div class="toc-head"><span>Contents</span>'
            '<span class="toc-progress"><span id="toc-progress-bar"></span>'
            '</span></div>'
            '<nav class="toc" id="toc"><span class="toc-marker" '
            'id="toc-marker"></span>' + "".join(out) + "</nav></div></aside>")


# ------------------------------------------------------------ template
PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{prefix}assets/site.css">
<link rel="manifest" href="{manifest}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#0f3d3e" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a2a2b" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{prefix}assets/icon-192.png">
<link rel="apple-touch-icon" href="{prefix}assets/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Guatemala 2026">
{redirect}
</head>
<body class="{body_class}" data-version="{version}" data-latest="{latest}" data-prefix="{prefix}">
<nav class="version-line" aria-label="Versions">{version_line}</nav>
<div class="layout{layout_class}">
{sidebar}
<main class="content">
{body}
</main>
</div>
<footer class="site-footer">
  Built for two hikers · maps from <a href="https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM" target="_blank" rel="noopener">Copernicus DEM</a>, <a href="https://github.com/globalmaps/gmgt10" target="_blank" rel="noopener">Global Map Guatemala</a> and <a href="https://www.naturalearthdata.com" target="_blank" rel="noopener">Natural Earth</a> · photos from <a href="https://commons.wikimedia.org" target="_blank" rel="noopener">Wikimedia Commons</a>
</footer>
<script src="{prefix}assets/site.js"></script>
{mermaid}
</body>
</html>
"""

MERMAID = """<script type="module">
  import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
  // charts follow the device's light/dark setting, and redraw when it changes
  const dark = window.matchMedia("(prefers-color-scheme: dark)");
  const charts = [...document.querySelectorAll("pre.mermaid")];
  charts.forEach((el) => { el.dataset.source = el.textContent; });
  async function draw() {
    charts.forEach((el) => {
      el.removeAttribute("data-processed");
      el.textContent = el.dataset.source;
    });
    mermaid.initialize({ startOnLoad: false,
                         theme: dark.matches ? "dark" : "neutral" });
    await mermaid.run({ nodes: charts });
  }
  dark.addEventListener("change", draw);
  await draw();
</script>"""

# ?v=6.2.0 (or ?v=5, meaning 5.0.0) on the root page jumps to that version
REDIRECT = """<script>
  (function () {
    var v = new URLSearchParams(location.search).get("v");
    if (!v) return;
    if (/^\\d+$/.test(v)) v = v + ".0.0";
    if (/^\\d+\\.\\d+\\.\\d+$/.test(v) && v !== "%s") {
      location.replace("v" + v + "/" + location.hash);
    }
  })();
</script>""" % LATEST

CSS = """
:root {
  color-scheme: light dark;
  --ink: #1f2937; --muted: #6b7280; --line: #e5e7eb; --paper: #fffdf8;
  --accent: #c2410c; --accent-2: #15803d; --link: #1d4ed8;
  --warn-bg: #fff7ed; --warn-line: #fdba74;
  --head: #0f3d3e; --h1: #0f3d3e; --h3: #134e4a; --h4: #7c2d12; --h5: #374151;
  --th-bg: #f1f5f9; --row-alt: #fafaf9; --code-bg: #f1f5f9; --pre-bg: #f8fafc;
  --surface: #fff; --old-note: #b45309;
  --toc-link: #475569; --toc-sub: #64748b; --toc-strong: #0f3d3e;
  --hover-bg: rgba(194,65,12,.06); --flash: rgba(253,230,138,.9);
  --banner-bg: #fef3c7; --banner-ink: #78350f; --banner-link: #7c2d12;
  --img-filter: none;
}
/* dark theme, picked automatically from the device setting */
@media (prefers-color-scheme: dark) {
  :root {
    --ink: #e5e7eb; --muted: #a1a8b3; --line: #313a44; --paper: #121619;
    --accent: #fb923c; --accent-2: #4ade80; --link: #8ab8ff;
    --warn-bg: #2a2016; --warn-line: #b45309;
    --head: #0a2a2b; --h1: #7fd8cc; --h3: #5eead4; --h4: #fdba74; --h5: #d1d5db;
    --th-bg: #1f262e; --row-alt: #171c21; --code-bg: #232b33; --pre-bg: #1a2026;
    --surface: #121619; --old-note: #fbbf24;
    --toc-link: #aeb7c2; --toc-sub: #8e99a6; --toc-strong: #7fd8cc;
    --hover-bg: rgba(251,146,60,.1); --flash: rgba(202,138,4,.45);
    --banner-bg: #3a2a10; --banner-ink: #fde68a; --banner-link: #fdba74;
    --img-filter: brightness(.9);
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 1rem; }
.version-line {
  max-width: 1300px; margin: 0 auto; padding: .5rem 1rem 0;
  font-size: .85rem; color: var(--muted);
}
.version-line a { color: var(--muted); }
.version-line strong { color: var(--ink); }
.version-line .old-note { color: var(--old-note); }
body {
  margin: 0; color: var(--ink); background: var(--paper);
  font: 17px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}
a { color: var(--link); text-underline-offset: 2px; }
/* long bare URLs wrap instead of widening the page on phones */
.content a { overflow-wrap: anywhere; }
a:hover { color: var(--accent); }
.site-header {
  position: sticky; top: 0; z-index: 10; background: var(--head); color: #fff;
  box-shadow: 0 2px 8px rgba(0,0,0,.15);
}
.bar {
  max-width: 1300px; margin: 0 auto; padding: .55rem 1rem;
  display: flex; gap: 1rem; align-items: center; justify-content: space-between;
  flex-wrap: wrap;
}
.brand { color: #fff; font-weight: 700; text-decoration: none; }
.tools { display: flex; gap: .6rem; align-items: center; flex-wrap: wrap; }
.version-picker { font-size: .9rem; display: flex; gap: .4rem; align-items: center; }
select {
  font: inherit; font-size: .9rem; padding: .3rem .5rem; border-radius: 6px;
  border: 1px solid #94a3b8; max-width: 22rem;
  color: var(--ink); background: var(--surface);
}
.button {
  color: #0f3d3e; background: #fde68a; padding: .3rem .75rem;
  border-radius: 6px; text-decoration: none; font-size: .9rem; font-weight: 600;
}
.button.ghost { background: transparent; color: #fff; border: 1px solid #94a3b8; }
.banner {
  background: var(--banner-bg); color: var(--banner-ink); text-align: center; padding: .45rem 1rem;
  font-size: .95rem;
}
.banner a { color: var(--banner-link); font-weight: 700; }
.content { max-width: 920px; margin: 0 auto; padding: 1.5rem 1.1rem 4rem; }
h1 { font-size: 2.1rem; line-height: 1.2; margin: .6rem 0 .2rem; color: var(--h1); }
h2 {
  font-size: 1.7rem; margin-top: 3rem; padding-bottom: .3rem;
  border-bottom: 3px solid var(--accent); color: var(--h1);
}
h3 { font-size: 1.35rem; margin-top: 2.4rem; color: var(--h3); }
h4 { font-size: 1.12rem; margin-top: 1.8rem; color: var(--h4); }
h5 { font-size: 1rem; margin-top: 1.4rem; color: var(--h5); text-transform: none; }
h1 + h3 { margin-top: 0; color: var(--muted); font-weight: 500; }
img { max-width: 100%; height: auto; border-radius: 8px; display: block; margin: .6rem auto;
  filter: var(--img-filter); }
p > em:only-child, img + em { display: block; text-align: center; color: var(--muted); font-size: .92rem; }
blockquote {
  margin: 1.2rem 0; padding: .7rem 1rem; background: var(--warn-bg);
  border-left: 4px solid var(--warn-line); border-radius: 6px;
}
blockquote p { margin: .35rem 0; }
.table-wrap { overflow-x: auto; margin: 1rem 0; }
table { border-collapse: collapse; width: 100%; font-size: .93rem; }
th, td { border: 1px solid var(--line); padding: .45rem .6rem; vertical-align: top; }
th { background: var(--th-bg); text-align: left; }
tr:nth-child(even) td { background: var(--row-alt); }
code { background: var(--code-bg); padding: .05rem .3rem; border-radius: 4px; font-size: .9em; }
pre { background: var(--pre-bg); padding: .8rem; border-radius: 8px; overflow-x: auto; line-height: 1.3; }
pre code { background: none; padding: 0; }
pre.mermaid { background: transparent; text-align: center; }
hr { border: 0; border-top: 1px solid var(--line); margin: 2.5rem 0; }
.site-footer { text-align: center; color: var(--muted); font-size: .85rem; padding: 2rem 1rem; }
/* embedded in the compare page */
body.embed .version-line, body.embed .site-footer { display: none; }
body.embed .content { padding-top: .5rem; }
/* compare page */
.compare-controls { display: flex; gap: 1rem; flex-wrap: wrap; align-items: end; margin: 1rem 0; }
.compare-controls label { display: flex; flex-direction: column; font-size: .9rem; gap: .25rem; }
.compare-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .8rem; }
.compare-grid iframe {
  width: 100%; height: calc(100vh - 13rem); border: 1px solid var(--line);
  border-radius: 8px; background: var(--surface);
}
body.compare .content { max-width: 1600px; }
.version-list { padding-left: 1.2rem; }
@media (max-width: 900px) { .compare-grid { grid-template-columns: 1fr; } }

/* ---- sidebar table of contents (wide screens) ---- */
.sidebar { display: none; }
@media (min-width: 1200px) {
  .layout.has-sidebar {
    display: grid; grid-template-columns: 300px minmax(0, 920px);
    gap: 2.5rem; max-width: 1300px; margin: 0 auto; padding: 0 1rem;
  }
  .layout.has-sidebar .content { margin: 0; }
  .layout.has-sidebar .inline-toc { display: none; }
  .sidebar { display: block; }
  .sidebar-inner {
    position: sticky; top: 1rem; max-height: calc(100vh - 2rem);
    margin-top: 1.5rem; display: flex; flex-direction: column;
    border-right: 1px solid var(--line);
  }
  body.embed .layout.has-sidebar { display: block; }
  body.embed .sidebar { display: none; }
  body.embed .inline-toc { display: block; }
}
.toc-head {
  display: flex; flex-direction: column; gap: .4rem; padding: 0 1rem .6rem .2rem;
  font-size: .78rem; font-weight: 700; letter-spacing: .08em;
  text-transform: uppercase; color: var(--muted);
}
.toc-progress {
  display: block; height: 3px; background: var(--line); border-radius: 3px;
  overflow: hidden;
}
#toc-progress-bar {
  display: block; height: 100%; width: 0; border-radius: 3px;
  background: linear-gradient(90deg, var(--accent-2), var(--accent));
  transition: width .15s linear;
}
.toc {
  position: relative; overflow-y: auto; overscroll-behavior: contain;
  padding: .2rem .6rem 2rem 0; scrollbar-width: thin;
  mask-image: linear-gradient(to bottom, transparent 0, #000 .8rem,
                              #000 calc(100% - 1.6rem), transparent 100%);
}
.toc ul { list-style: none; margin: 0; padding: 0; }
.toc a {
  position: relative; display: block; padding: .22rem .5rem .22rem .9rem;
  border-radius: 6px; color: var(--toc-link); text-decoration: none;
  font-size: .86rem; line-height: 1.35;
  transition: color .2s, background-color .2s;
}
.toc a:hover { color: var(--accent); background: var(--hover-bg); }
.toc a[data-level="2"] {
  font-weight: 700; color: var(--toc-strong); margin-top: .7rem; font-size: .9rem;
}
.toc .toc-l2 > li:first-child > a { margin-top: 0; }
.toc a[data-level="3"] { padding-left: 1.4rem; }
.toc a[data-level="4"] { padding-left: 2.3rem; font-size: .8rem; color: var(--toc-sub); }
/* day-level entries fold away unless their chapter is the one being read */
.toc .toc-l4 {
  max-height: 0; overflow: hidden; opacity: 0;
  transition: max-height .4s ease, opacity .3s ease;
}
.toc li.open > .toc-l4 { max-height: 40rem; opacity: 1; }
.toc a.active { color: var(--accent); font-weight: 600; }
.toc a.in-path:not(.active) { color: var(--toc-strong); }
.toc-marker {
  position: absolute; left: 0; top: 0; width: 3px; height: 0;
  border-radius: 3px; background: var(--accent); opacity: 0;
  transition: transform .3s cubic-bezier(.2,.8,.2,1),
              height .3s cubic-bezier(.2,.8,.2,1), opacity .3s;
}
/* briefly highlight the heading you jumped to */
h2, h3, h4, h5 { scroll-margin-top: 1rem; }
.flash { animation: flash 1.6s ease; }
@keyframes flash {
  0% { background: var(--flash); }
  100% { background: transparent; }
}
/* phones and tablets: a section bar that slides up when you scroll up,
   with previous/next and a contents sheet (the sidebar takes over >=1200px) */
.secbar, .secsheet, .secshade { display: none; }
@media (max-width: 1199.98px) {
  .secbar {
    display: flex; align-items: center; gap: .4rem;
    position: fixed; left: .6rem; right: .6rem; z-index: 40;
    bottom: calc(.8rem + env(safe-area-inset-bottom, 0px));
    max-width: 560px; margin: 0 auto; padding: .45rem;
    background: var(--surface); color: var(--ink);
    border: 1px solid var(--line); border-radius: 16px;
    box-shadow: 0 8px 28px rgba(0,0,0,.22);
    transform: translateY(calc(100% + 2rem)); visibility: hidden;
    transition: transform .25s ease, visibility 0s linear .25s;
  }
  .secbar.show {
    transform: none; visibility: visible;
    transition: transform .25s ease, visibility 0s;
  }
  .secbar button, .secsheet button {
    font: inherit; color: inherit; background: none; border: 0; cursor: pointer;
  }
  .secbar .sb-btn {
    flex: none; width: 2.6rem; height: 2.6rem; border-radius: 12px;
    display: grid; place-items: center; font-size: 1.3rem; line-height: 1;
    color: var(--toc-strong); background: rgba(127,127,127,.12);
  }
  .secbar .sb-btn:disabled { opacity: .3; cursor: default; }
  .secbar .sb-where {
    flex: 1; min-width: 0; text-align: center; line-height: 1.25;
    padding: .1rem .2rem;
  }
  .secbar .sb-chapter, .secbar .sb-title {
    display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .secbar .sb-chapter { font-size: .75rem; color: var(--muted); }
  .secbar .sb-title { font-size: .95rem; font-weight: 700; color: var(--toc-strong); }
  .secbar .sb-progress {
    position: absolute; left: 1rem; right: 1rem; bottom: 0; height: 3px;
    border-radius: 3px; overflow: hidden; background: var(--line);
  }
  .secbar .sb-progress span {
    display: block; height: 100%; width: 0; background: var(--accent);
  }
  .secshade {
    display: block; position: fixed; inset: 0; z-index: 41;
    background: rgba(15,23,42,.4); opacity: 0; visibility: hidden;
    transition: opacity .25s, visibility 0s linear .25s;
  }
  .secsheet {
    display: flex; flex-direction: column;
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 42;
    max-width: 640px; margin: 0 auto; max-height: 78vh; max-height: 78dvh;
    background: var(--surface); color: var(--ink);
    border-radius: 20px 20px 0 0; box-shadow: 0 -10px 30px rgba(0,0,0,.25);
    transform: translateY(105%); visibility: hidden;
    transition: transform .28s cubic-bezier(.2,.8,.2,1), visibility 0s linear .28s;
  }
  body.sheet-open .secshade { opacity: 1; visibility: visible; transition: opacity .25s; }
  body.sheet-open .secsheet {
    transform: none; visibility: visible;
    transition: transform .28s cubic-bezier(.2,.8,.2,1);
  }
  body.sheet-open { overflow: hidden; }
  .secsheet .ss-head {
    display: flex; align-items: center; justify-content: space-between;
    padding: .9rem 1.1rem .5rem; border-bottom: 1px solid var(--line);
    font-size: .78rem; letter-spacing: .06em; text-transform: uppercase;
    color: var(--muted);
  }
  .secsheet .ss-close { font-size: 1.4rem; padding: 0 .3rem; color: var(--muted); }
  .secsheet .ss-list {
    overflow-y: auto; overscroll-behavior: contain;
    padding: .4rem .7rem calc(1.2rem + env(safe-area-inset-bottom, 0px));
  }
  .secsheet a {
    display: block; padding: .55rem .7rem; border-radius: 10px;
    color: var(--toc-link); text-decoration: none; font-size: .95rem;
  }
  .secsheet a[data-level="2"] {
    color: var(--toc-strong); font-weight: 700; margin-top: .4rem;
  }
  .secsheet a[data-level="4"] { padding-left: 1.7rem; font-size: .88rem; }
  .secsheet a.ss-today {
    margin: .3rem 0 .5rem; background: rgba(34,197,94,.12);
    color: var(--toc-strong); font-weight: 600;
  }
  .secsheet a.ss-today small {
    display: block; font-weight: 400; font-size: .75rem; color: var(--muted);
  }
  .secsheet a.current {
    background: var(--hover-bg); color: var(--accent); font-weight: 700;
  }
  .secsheet a.in-path:not(.current) { color: var(--toc-strong); font-weight: 600; }
  .secsheet li.closed > ul { display: none; }
  .secsheet ul { list-style: none; margin: 0; padding: 0; }
  body.embed .secbar, body.embed .secsheet, body.embed .secshade { display: none; }
}
@media print { .secbar, .secsheet, .secshade { display: none !important; } }
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .secbar, .secsheet, .secshade { transition: none !important; }
  .toc-marker, .toc .toc-l4, #toc-progress-bar { transition: none; }
  .flash { animation: none; }
}
"""

JS = r"""


// ---- #section links: re-align once the scroll has settled, in case
// something above the section (an image without a size, a font) changed
// height while the page scrolled to it ----
(function () {
  function target() {
    return location.hash &&
      document.getElementById(decodeURIComponent(location.hash.slice(1)));
  }
  function align() {
    var el = target();
    var margin = parseFloat(getComputedStyle(el || document.body).scrollMarginTop) || 0;
    if (el && Math.abs(el.getBoundingClientRect().top - margin) > 40) {
      el.scrollIntoView({ block: "start", behavior: "instant" });
    }
  }
  function alignWhenSettled() {
    var timer;
    function settled() {
      clearTimeout(timer);
      timer = setTimeout(function () {
        window.removeEventListener("scroll", settled);
        align();
      }, 150);
    }
    window.addEventListener("scroll", settled, { passive: true });
    settled();
    // stop listening after a few seconds so later scrolling is untouched
    setTimeout(function () { window.removeEventListener("scroll", settled); }, 4000);
  }
  window.addEventListener("hashchange", alignWhenSettled);
  if (location.hash) {
    window.addEventListener("load", function () {
      align(); setTimeout(align, 600); setTimeout(align, 1500);
    });
  }
})();

// ---- offline: register the service worker (scope = site root) ----
if ("serviceWorker" in navigator) {
  window.addEventListener("load", function () {
    var prefix = document.body.dataset.prefix || "";
    navigator.serviceWorker.register(prefix + "sw.js").catch(function () {});
  });
}

// ---- sidebar table of contents: scroll tracking ----
(function () {
  var toc = document.getElementById("toc");
  if (!toc) return;
  var marker = document.getElementById("toc-marker");
  var progress = document.getElementById("toc-progress-bar");
  var links = Array.prototype.slice.call(toc.querySelectorAll("a[href^='#']"));
  var targets = links.map(function (a) {
    return document.getElementById(decodeURIComponent(a.hash.slice(1)));
  });
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var activeIndex = -1;

  function headerOffset() {
    var header = document.querySelector(".site-header");
    return (header ? header.offsetHeight : 0) + 24;
  }

  function placeMarker(link) {
    if (!link) { marker.style.opacity = 0; return; }
    var navBox = toc.getBoundingClientRect();
    var box = link.getBoundingClientRect();
    var top = box.top - navBox.top + toc.scrollTop;
    marker.style.transform = "translateY(" + top + "px)";
    marker.style.height = box.height + "px";
    marker.style.opacity = 1;
  }

  function keepVisible(link) {
    var navBox = toc.getBoundingClientRect();
    var box = link.getBoundingClientRect();
    var margin = navBox.height * 0.3;
    var delta = 0;
    if (box.top < navBox.top + margin) delta = box.top - navBox.top - margin;
    else if (box.bottom > navBox.bottom - margin)
      delta = box.bottom - navBox.bottom + margin;
    if (delta) toc.scrollBy({ top: delta, behavior: reduced ? "auto" : "smooth" });
  }

  function setActive(index) {
    if (index === activeIndex) return;
    activeIndex = index;
    links.forEach(function (a) { a.classList.remove("active", "in-path"); });
    toc.querySelectorAll("li.open").forEach(function (li) { li.classList.remove("open"); });
    if (index < 0) { placeMarker(null); return; }
    var link = links[index];
    link.classList.add("active");
    // open the chapter that holds the active entry, and mark its ancestors
    var li = link.parentElement;
    var level = link.dataset.level;
    var chapter = level === "4" ? li.parentElement.closest("li") : li;
    if (chapter && chapter.querySelector(":scope > .toc-l4")) chapter.classList.add("open");
    var ancestor = li.parentElement.closest("li");
    while (ancestor && toc.contains(ancestor)) {
      var a = ancestor.querySelector(":scope > a");
      if (a) a.classList.add("in-path");
      ancestor = ancestor.parentElement.closest("li");
    }
    // wait for the fold animation before measuring
    placeMarker(link);
    setTimeout(function () { placeMarker(link); keepVisible(link); }, 420);
  }

  // While the page scrolls to a heading you clicked in the sidebar, keep
  // that entry highlighted instead of stepping through (and unfolding)
  // every section scrolled past on the way.
  var jumping = false, jumpTimer;
  function settleJump() {
    clearTimeout(jumpTimer);
    jumpTimer = setTimeout(function () { jumping = false; update(); }, 180);
  }
  toc.addEventListener("click", function (event) {
    var a = event.target.closest("a[href^='#']");
    var index = links.indexOf(a);
    if (index < 0) return;
    jumping = true;
    setActive(index);
    settleJump();
  });

  var ticking = false;
  function update() {
    ticking = false;
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var fraction = max > 0 ? Math.min(1, window.scrollY / max) : 0;
    progress.style.width = (fraction * 100).toFixed(1) + "%";
    if (jumping) { settleJump(); return; }
    var line = headerOffset() + 8;
    var index = -1;
    for (var i = 0; i < targets.length; i++) {
      if (targets[i] && targets[i].getBoundingClientRect().top <= line) index = i;
      else if (targets[i]) break;
    }
    if (max > 0 && window.scrollY >= max - 2) index = targets.length - 1;
    setActive(index);
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  window.addEventListener("resize", function () {
    placeMarker(links[activeIndex]);
  });
  update();

  // flash the heading you jump to, from the sidebar or any in-page link
  document.addEventListener("click", function (event) {
    var a = event.target.closest("a[href^='#']");
    if (!a) return;
    var target = document.getElementById(decodeURIComponent(a.hash.slice(1)));
    if (!target) return;
    target.classList.remove("flash");
    void target.offsetWidth;
    target.classList.add("flash");
  });
})();

// ---- phones and tablets: section bar + contents sheet, built from the
// sidebar contents. It slides up when you scroll up and hides when you
// scroll down; the arrows step through chapters and days. ----
(function () {
  var toc = document.getElementById("toc");
  if (!toc || document.body.classList.contains("embed")) return;
  var wide = window.matchMedia("(min-width: 1200px)");
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var DAY = /^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b/;

  var entries = Array.prototype.slice.call(toc.querySelectorAll("a[href^='#']"))
    .map(function (a) {
      return {
        link: a, level: a.dataset.level, text: a.textContent.trim(),
        target: document.getElementById(decodeURIComponent(a.hash.slice(1)))
      };
    })
    .filter(function (e) { return e.target; });
  if (!entries.length) return;
  // prev/next steps: every chapter (level 3) and every dated day (level 4)
  var steps = entries.filter(function (e) {
    return e.level === "3" || (e.level === "4" && DAY.test(e.text));
  });

  function el(tag, cls, html) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (html) node.innerHTML = html;
    return node;
  }

  var bar = el("nav", "secbar");
  bar.setAttribute("aria-label", "Section navigation");
  bar.innerHTML =
    '<button class="sb-btn sb-prev" type="button" aria-label="Previous section">‹</button>' +
    '<button class="sb-where" type="button" aria-label="Open contents">' +
    '<span class="sb-chapter"></span><span class="sb-title"></span></button>' +
    '<button class="sb-btn sb-next" type="button" aria-label="Next section">›</button>' +
    '<button class="sb-btn sb-menu" type="button" aria-label="Open contents">☰</button>' +
    '<span class="sb-progress"><span></span></span>';
  var shade = el("div", "secshade");
  var sheet = el("div", "secsheet");
  sheet.setAttribute("role", "dialog");
  sheet.setAttribute("aria-label", "Contents");
  sheet.innerHTML =
    '<div class="ss-head"><span>Contents</span>' +
    '<button class="ss-close" type="button" aria-label="Close contents">×</button></div>' +
    '<div class="ss-list"></div>';
  var list = sheet.querySelector(".ss-list");
  var tree = toc.querySelector("ul").cloneNode(true);
  list.appendChild(tree);
  document.body.appendChild(bar);
  document.body.appendChild(shade);
  document.body.appendChild(sheet);

  var sheetLinks = Array.prototype.slice.call(tree.querySelectorAll("a[href^='#']"));
  var chapter = bar.querySelector(".sb-chapter");
  var title = bar.querySelector(".sb-title");
  var prev = bar.querySelector(".sb-prev");
  var next = bar.querySelector(".sb-next");
  var progress = bar.querySelector(".sb-progress span");

  // "Today" shortcut at the top of the sheet, while the trip is on
  (function () {
    var now = new Date();
    var month = now.toLocaleString("en-GB", { month: "short" }).slice(0, 3);
    var today = entries.filter(function (e) {
      var m = DAY.exec(e.text);
      return m && +m[2] === now.getDate() && m[3] === month;
    })[0];
    if (!today) return;
    var a = el("a", "ss-today");
    a.href = today.link.getAttribute("href");
    a.innerHTML = "<small>Today</small>";
    a.appendChild(document.createTextNode(today.text));
    list.insertBefore(a, tree);
  })();

  var currentIndex = -1;
  function locate() {
    var line = 80, index = -1;
    for (var i = 0; i < entries.length; i++) {
      if (entries[i].target.getBoundingClientRect().top <= line) index = i;
      else break;
    }
    return index;
  }

  function render(index) {
    if (index === currentIndex) return;
    currentIndex = index;
    var here = entries[index];
    var chap = null;
    for (var i = index; i >= 0; i--) {
      if (entries[i].level === "3") { chap = entries[i]; break; }
    }
    if (!here) {
      chapter.textContent = "";
      title.textContent = "Contents";
    } else if (here.level === "4" && chap) {
      chapter.textContent = chap.text;
      title.textContent = here.text;
    } else {
      var part = null;
      for (var j = index; j >= 0; j--) {
        if (entries[j].level === "2") { part = entries[j]; break; }
      }
      chapter.textContent = part && part !== here ? part.text : "";
      title.textContent = here.text;
    }
  }

  function stepAfter() {
    for (var i = 0; i < steps.length; i++) {
      if (steps[i].target.getBoundingClientRect().top > 81) return steps[i];
    }
    return null;
  }
  function stepBefore() {
    // the step that starts the section you're in counts as "here": go to
    // the one before it, unless you're well into the section
    var last = null, beforeLast = null;
    for (var i = 0; i < steps.length; i++) {
      var top = steps[i].target.getBoundingClientRect().top;
      if (top <= 81) { beforeLast = last; last = steps[i]; } else break;
    }
    if (!last) return null;
    return last.target.getBoundingClientRect().top < -window.innerHeight * 0.5
      ? last : beforeLast;
  }

  function go(entry) {
    if (!entry) return;
    holdBar();
    if (location.hash === entry.link.hash) {
      entry.target.scrollIntoView({ behavior: reduced ? "auto" : "smooth" });
    } else {
      location.hash = entry.link.hash;
    }
  }
  prev.addEventListener("click", function () { go(stepBefore()); });
  next.addEventListener("click", function () { go(stepAfter()); });

  // ---- the sheet ----
  function openSheet() {
    var here = entries[currentIndex], match = null;
    sheetLinks.forEach(function (a) { a.classList.remove("current", "in-path"); });
    tree.querySelectorAll("li").forEach(function (li) {
      if (li.querySelector(":scope > ul.toc-l4")) li.classList.add("closed");
    });
    if (here) {
      match = tree.querySelector("a[href='" + here.link.getAttribute("href") + "']");
      if (match) {
        match.classList.add("current");
        var li = match.parentElement;
        li.classList.remove("closed");
        for (var up = li.parentElement.closest("li"); up; up = up.parentElement.closest("li")) {
          up.classList.remove("closed");
          var a = up.querySelector(":scope > a");
          if (a) a.classList.add("in-path");
        }
      }
    }
    document.body.classList.add("sheet-open");
    if (match) {
      var box = list.getBoundingClientRect();
      list.scrollTop += match.getBoundingClientRect().top - box.top - box.height / 3;
    }
    sheet.querySelector(".ss-close").focus({ preventScroll: true });
  }
  function closeSheet() { document.body.classList.remove("sheet-open"); }
  bar.querySelector(".sb-menu").addEventListener("click", openSheet);
  bar.querySelector(".sb-where").addEventListener("click", openSheet);
  sheet.querySelector(".ss-close").addEventListener("click", closeSheet);
  shade.addEventListener("click", closeSheet);
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeSheet();
  });
  // a chapter with days: first tap opens it, a second tap goes there
  tree.addEventListener("click", function (event) {
    var a = event.target.closest("a");
    if (!a) return;
    var li = a.parentElement;
    if (li.classList.contains("closed")) {
      event.preventDefault();
      li.classList.remove("closed");
      return;
    }
    holdBar();
    closeSheet();
  });
  list.addEventListener("click", function (event) {
    if (event.target.closest(".ss-today")) { holdBar(); closeSheet(); }
  });

  // ---- show on scroll up, hide on scroll down ----
  var lastY = window.scrollY, held = false, holdTimer, ticking = false;
  function holdBar() {
    // keep the bar as it is while a jump scrolls the page
    held = true;
    clearTimeout(holdTimer);
    holdTimer = setTimeout(function () { held = false; lastY = window.scrollY; }, 900);
  }
  function update() {
    ticking = false;
    if (wide.matches) { bar.classList.remove("show"); return; }
    var y = window.scrollY;
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    progress.style.width = (max > 0 ? Math.min(100, y / max * 100) : 0).toFixed(1) + "%";
    render(locate());
    prev.disabled = !stepBefore();
    next.disabled = !stepAfter();
    if (held) {
      clearTimeout(holdTimer);
      holdTimer = setTimeout(function () { held = false; lastY = window.scrollY; }, 200);
      return;
    }
    var delta = y - lastY;
    if (y < 300) bar.classList.remove("show");
    else if (delta < -6) bar.classList.add("show");
    else if (delta > 6) bar.classList.remove("show");
    if (Math.abs(delta) > 6) lastY = y;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  update();
})();
"""

def version_line(prefix, current):
    """One line of links to every version; the current one in bold."""
    items = []
    for meta in VERSIONS:
        vid = meta["id"]
        href = prefix if vid == LATEST else f"{prefix}v{vid}/"
        label = vid + (" (latest)" if vid == LATEST else "")
        title = html.escape(f'{meta["label"]}: {meta["summary"]}')
        if vid == current:
            items.append(f'<strong title="{title}">{label}</strong>')
        else:
            items.append(f'<a href="{href}" title="{title}">{label}</a>')
    note = ""
    if current and current != LATEST:
        note = (' <span class="old-note">· you\'re reading an older '
                f'version; <a href="{prefix}">go to the latest</a></span>')
    return "Versions: " + " · ".join(items) + note


def page(title, body, depth, version, body_class="", redirect=False,
         sidebar="", nav=None, manifest=None):
    prefix = "../" * depth
    return PAGE.format(
        title=html.escape(title), prefix=prefix, body=body, version=version,
        manifest=manifest or f"{prefix}manifest.webmanifest",
        sidebar=sidebar, layout_class=" has-sidebar" if sidebar else "",
        version_line=(nav if nav is not None
                      else version_line(prefix, version)),
        latest=LATEST, body_class=body_class,
        redirect=REDIRECT if redirect else "",
        mermaid=MERMAID if 'class="mermaid"' in body else "")


OLD_ALIAS = {"v1": "1.0.0", "v2": "2.0.0", "v3": "3.0.0", "v4": "4.0.0",
             "v5": "5.0.0"}
STUB = """<!doctype html><meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=../v{vid}/">
<link rel="canonical" href="../v{vid}/">
<script>location.replace("../v{vid}/" + location.hash);</script>
<a href="../v{vid}/">Version {vid}</a>"""


SW_TEMPLATE = r"""// Offline support for the Guatemala guide. Generated by build_site.py.
const VERSION = "__VERSION__";
const CORE = "core-" + VERSION;      // latest page, assets, maps, photos
const RUNTIME = "runtime-v1";        // older versions, CDN code, extras
const PRECACHE = __PRECACHE__;       // same-origin, relative to scope
const PHOTOS = __PHOTOS__;           // cross-origin images on the page
const MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CORE);
    await cache.addAll(PRECACHE);
    // chart code from the CDN: best effort, needs CORS for a module
    try {
      const res = await fetch(MERMAID, { mode: "cors" });
      if (res.ok) await cache.put(MERMAID, res);
    } catch (e) { /* the chart just won't draw offline */ }
    // photos: best effort, opaque responses are fine for <img>
    await Promise.all(PHOTOS.map(async (url) => {
      try {
        const res = await fetch(url, { mode: "no-cors" });
        await cache.put(url, res);
      } catch (e) { /* keep going */ }
    }));
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) {
      if (key.startsWith("core-") && key !== CORE) await caches.delete(key);
    }
    await self.clients.claim();
  })());
});

async function fromCache(request) {
  return (await caches.match(request, { ignoreSearch: true }))
      || (await caches.match(request.url.split("#")[0], { ignoreSearch: true }));
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  const sameOrigin = url.origin === self.location.origin;

  // pages: network first (3 s), then the cached copy
  if (request.mode === "navigate") {
    event.respondWith((async () => {
      try {
        const res = await Promise.race([
          fetch(request),
          new Promise((_, reject) => setTimeout(() => reject("slow"), 3000)),
        ]);
        if (res.ok) {
          const cache = await caches.open(sameOrigin && url.pathname.match(/\/v\d/) ? RUNTIME : CORE);
          cache.put(request.url.split("?")[0], res.clone());
        }
        return res;
      } catch (e) {
        return (await fromCache(request))
            || (await caches.match(self.registration.scope))
            || Response.error();
      }
    })());
    return;
  }

  // everything else: cache first, fill the cache on the way
  event.respondWith((async () => {
    const hit = await fromCache(request);
    if (hit) return hit;
    try {
      const res = await fetch(request);
      if (res.ok || res.type === "opaque") {
        (await caches.open(RUNTIME)).put(request, res.clone());
      }
      return res;
    } catch (e) {
      return Response.error();
    }
  })());
});
"""


def make_icons():
    """Two app icons: three volcano peaks over a lake, drawn with PIL."""
    from PIL import Image, ImageDraw
    for size in (192, 512):
        scale = 4
        s = size * scale
        img = Image.new("RGB", (s, s), "#0f3d3e")
        draw = ImageDraw.Draw(img)
        draw.ellipse([s * .62, s * .14, s * .80, s * .32], fill="#f2b45a")
        for left, peak, right, height, colour in (
                (.02, .30, .58, .30, "#3f6b5a"),
                (.38, .66, .98, .24, "#2f5a4b"),
                (.20, .50, .80, .38, "#e8dcc4")):
            draw.polygon([(s * left, s * .72), (s * (peak - .04), s * height),
                          (s * (peak + .04), s * height), (s * right, s * .72)],
                         fill=colour)
        draw.rectangle([0, s * .72, s, s], fill="#2f7fa6")
        for row in (.80, .88):
            draw.line([(s * .18, s * row), (s * .82, s * row)],
                      fill="#7fb8d4", width=max(2, s // 90))
        img.resize((size, size), Image.LANCZOS).save(
            OUT / "assets" / f"icon-{size}.png", optimize=True)


def make_web_maps():
    """Smaller JPEG copies of the map PNGs for the page and offline cache."""
    from PIL import Image
    out = OUT / "maps" / "web"
    out.mkdir(exist_ok=True)
    for png in sorted((OUT / "maps").glob("*.png")):
        target = out / (png.stem + ".jpg")
        if target.exists() and target.stat().st_mtime >= png.stat().st_mtime:
            continue
        im = Image.open(png).convert("RGB")
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)),
                           Image.LANCZOS)
        im.save(target, quality=82, optimize=True, progressive=True)


def build_pwa(latest_html, pt_html=""):
    make_icons()
    make_web_maps()
    manifest = {
        "name": "Guatemala · 13–31 December 2026",
        "short_name": "Guatemala 2026",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#fffdf8",
        "theme_color": "#0f3d3e",
        "icons": [
            {"src": "assets/icon-192.png", "sizes": "192x192",
             "type": "image/png", "purpose": "any maskable"},
            {"src": "assets/icon-512.png", "sizes": "512x512",
             "type": "image/png", "purpose": "any maskable"},
        ],
    }
    (OUT / "manifest.webmanifest").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2))
    used = sorted(set(re.findall(r'src="(maps/web/[^"]+)"', latest_html))
                  | set(re.findall(r'src="\.\./(maps/web/[^"]+)"', pt_html)))
    precache = ["./", "assets/site.css", "assets/site.js",
                "assets/icon-192.png", "assets/icon-512.png",
                "manifest.webmanifest", "trip.ics", *used,
                PT_DIR + "/", PT_DIR + "/manifest.webmanifest", PT_ICS]
    photos = sorted(set(html.unescape(u) for u in re.findall(
        r'<img[^>]+src="(https://[^"]+)"', latest_html + pt_html)))
    import hashlib
    stamp = hashlib.sha1((latest_html + pt_html).encode()).hexdigest()[:10]
    sw = (SW_TEMPLATE.replace("__VERSION__", f"{LATEST}-{stamp}")
          .replace("__PRECACHE__", json.dumps(precache, indent=2))
          .replace("__PHOTOS__", json.dumps(photos, indent=2)))
    (OUT / "sw.js").write_text(sw)


def build_ics(source="calendar.py", output="trip.ics", name="Guatemala 2026",
              uid_domain="guatemala-trip-2026"):
    """An .ics feed: all-day 'where you sleep' blocks + timed events, in UTC.

    trip.ics comes from src/calendar.py (the main guide); the car-free page
    has its own feed from src/calendar_public_transport.py.
    """
    import datetime as dt
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "calendar_data", SRC.parent / source)
    cal = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cal)
    offset = dt.timedelta(hours=6)  # Guatemala is UTC-6 all year
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    def esc(text):
        return (text.replace("\\", "\\\\").replace(";", "\\;")
                .replace(",", "\\,").replace("\n", "\\n"))

    def fold(line):
        raw = line.encode("utf-8")
        out = []
        while len(raw) > 75:
            cut = 75 if not out else 74
            while (raw[cut] & 0xC0) == 0x80:  # don't split a UTF-8 char
                cut -= 1
            out.append(raw[:cut].decode("utf-8"))
            raw = raw[cut:]
        out.append(raw.decode("utf-8"))
        return "\r\n ".join(out)

    lines = ["BEGIN:VCALENDAR", "VERSION:2.0",
             "PRODID:-//guatemala-trip-2026//EN", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", f"X-WR-CALNAME:{name}",
             "X-WR-TIMEZONE:America/Guatemala",
             "REFRESH-INTERVAL;VALUE=DURATION:PT6H",
             "X-PUBLISHED-TTL:PT6H"]

    def event(uid, start_lines, summary, location, note, anchor):
        url = cal.GUIDE + anchor
        description = (note + "\n\n" if note else "") + "Guide: " + url
        lines.extend(["BEGIN:VEVENT", f"UID:{uid}@{uid_domain}",
                      f"DTSTAMP:{stamp}", *start_lines,
                      f"SUMMARY:{esc(summary)}",
                      f"LOCATION:{esc(location)}",
                      f"DESCRIPTION:{esc(description)}",
                      f"URL:{url}", "TRANSP:TRANSPARENT", "END:VEVENT"])

    for start, nights, place, location, anchor in cal.SLEEP:
        day = dt.date.fromisoformat(start)
        checkout = day + dt.timedelta(days=nights)
        # The block runs from check-in day to check-out day inclusive, so a
        # travel day shows both places. DTEND is exclusive, hence +1 day.
        end = checkout + dt.timedelta(days=1)
        event(f"sleep-{start}", [f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
                                 f"DTEND;VALUE=DATE:{end:%Y%m%d}"],
              f"🛏 {place}", location,
              f"{nights} night(s): check in {day:%a %d %b}, "
              f"check out {checkout:%a %d %b}.", anchor)
    for date, begin, finish, title, location, note, anchor in cal.TIMED:
        def utc(clock):
            local = dt.datetime.fromisoformat(f"{date}T{clock}")
            return (local + offset).strftime("%Y%m%dT%H%M%SZ")
        option = re.match(r"Option (\d+):", title)
        suffix = f"-opt{option.group(1)}" if option else ""
        event(f"{date}-{begin.replace(':', '')}{suffix}",
              [f"DTSTART:{utc(begin)}", f"DTEND:{utc(finish)}"],
              title, location, note, anchor)
    lines.append("END:VCALENDAR")
    (OUT / output).write_bytes(
        ("\r\n".join(fold(l) for l in lines) + "\r\n").encode("utf-8"))


# ------------------------------------------------------------ car-free page
PT_DIR = "public-transport"
PT_ICS = "public-transport.ics"
PT_VERSION = "3.10.0"
PT_TITLE = "Guatemala by shuttle, bus and boat · 13–31 December 2026"
PT_NAV = ('<strong>Guatemala by shuttle, bus and boat</strong> · '
          'version {version} · <a href="../{ics}">calendar feed</a>')


def build_public_transport():
    """public-transport/index.html + public-transport.ics, from
    src/public-transport.md and src/calendar_public_transport.py."""
    source = (SRC.parent / "public-transport.md").read_text()
    body, sidebar = render(source, 1)
    folder = OUT / PT_DIR
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir()
    (folder / "index.html").write_text(page(
        PT_TITLE, body, 1, LATEST, sidebar=sidebar,
        nav=PT_NAV.format(version=PT_VERSION, ics=PT_ICS),
        manifest="manifest.webmanifest"))
    # its own manifest, so the home-screen icon opens this page
    (folder / "manifest.webmanifest").write_text(json.dumps({
        "name": PT_TITLE,
        "short_name": "Guatemala bus",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#fffdf8",
        "theme_color": "#0f3d3e",
        "icons": [
            {"src": "../assets/icon-192.png", "sizes": "192x192",
             "type": "image/png", "purpose": "any maskable"},
            {"src": "../assets/icon-512.png", "sizes": "512x512",
             "type": "image/png", "purpose": "any maskable"},
        ],
    }, ensure_ascii=False, indent=2))
    build_ics("calendar_public_transport.py", PT_ICS,
              "Guatemala 2026 (no car)", "guatemala-trip-2026-no-car")


def main():
    for target in list(OUT.iterdir()):
        name = target.name
        if (name in ("_config.yml", "index.md", "_includes", "_data",
                     "compare", "assets") or re.fullmatch(r"v[\d.]+", name)):
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
    (OUT / ".nojekyll").write_text("")
    (OUT / "assets").mkdir()
    (OUT / "assets" / "site.css").write_text(CSS.lstrip())
    (OUT / "assets" / "site.js").write_text(JS.lstrip())
    (OUT / "assets" / "versions.json").write_text(
        json.dumps(VERSIONS, ensure_ascii=False, indent=2))

    for meta in VERSIONS:
        vid = meta["id"]
        source = (SRC / f"{vid}.md").read_text()
        title = f"{vid} · Guatemala · 13–31 Dec 2026"
        folder = OUT / f"v{vid}"
        folder.mkdir()
        body, sidebar = render(source, 1)
        (folder / "index.html").write_text(
            page(title, body, 1, vid, sidebar=sidebar))
        if vid == LATEST:
            body, sidebar = render(source, 0)
            (OUT / "index.html").write_text(
                page("Guatemala · 13–31 December 2026", body, 0, vid,
                     redirect=True, sidebar=sidebar))
    # keep the old /v1/ … /v5/ links working
    for old, vid in OLD_ALIAS.items():
        (OUT / old).mkdir()
        (OUT / old / "index.html").write_text(STUB.format(vid=vid))
    build_ics()
    build_public_transport()
    build_pwa((OUT / "index.html").read_text(),
              (OUT / PT_DIR / "index.html").read_text())
    print("built", [v["id"] for v in VERSIONS])


if __name__ == "__main__":
    main()
