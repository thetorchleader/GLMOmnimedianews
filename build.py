#!/usr/bin/env python3
"""GLM Omnimedia News — static site generator.

Reads stories.json and generates:
  index.html            homepage (hero + latest grid + topic sections + sidebar)
  stories/<slug>.html   individual story pages
  robots.txt
  sitemap.xml

No dependencies beyond the Python standard library. Run:  python3 build.py
"""
import html
import json
import os
import re
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))

# Update this to the real Vercel URL after the first deploy (used in sitemap.xml).
SITE_URL = "https://thetorchleader.github.io/GLMOmnimedianews"
SITE_NAME = "GLM Omnimedia News"
TAGLINE = "Biblical News for the Global Church"

NAV_SECTIONS = [
    "Latest",
    "Church & Ministry",
    "Religious Liberty",
    "World",
    "Culture & Family",
    "Theology",
    "Missions",
]

# The ministry's own logo: flaming torch over the open Bible (42 years).
# Served from the BCNN1 media library (absolute https URL; binary files
# cannot be pushed through the GitHub tools, so the file itself is not
# stored in this repo).
LOGO_URL = "https://blackchristiannews.com/wp-content/uploads/2026/09/torchlogo.webp"
LOGO_ALT = "Flaming torch over the open Bible — the Gospel Light logo"
LOGO_IMG = (
    f'<img class="brand-logo" src="{LOGO_URL}" alt="{LOGO_ALT}"'
    ' width="72" height="72" loading="eager">'
)

def brand_lockup(kind="story"):
    """Name-and-logo block shown wherever a story has no photo: the ministry's
    torch-over-Bible logo beside the site name. Pastor Whyte's direction
    (2026-11-04) — replaces the old plain-flame placeholder emblem, which he
    first asked to have removed on 2026-10-13."""
    return (
        f'<span class="brand-lockup brand-lockup-{kind}">'
        f'<img src="{LOGO_URL}" alt="{LOGO_ALT}">'
        f'<span class="brand-lockup-name">{SITE_NAME}</span>'
        "</span>"
    )


FLAME_SVG = (
    '<svg class="flame" viewBox="0 0 24 24" aria-hidden="true">'
    '<path fill="#c19a3f" d="M12.6 2.2c.9 3.9-4.1 5-4.1 9.2a4.9 4.9 0 0 0 9.8 0c0-1.9-.9-2.9-.9-2.9s1.9 1.1 1.9 3.9a7.3 7.3 0 1 1-14.6 0C4.7 7.6 9.9 6.2 12.6 2.2z"/>'
    '<path fill="#7a5a1d" d="M12.5 22.5a3.1 3.1 0 0 1-3.1-3.1c0-2.4 3.1-3.1 3.1-5.7 1.7 1.9 3.1 3 3.1 5.7a3.1 3.1 0 0 1-3.1 3.1z"/>'
    "</svg>"
)

FAVICON = LOGO_URL

# Placeholder shown when a story has no image (keeps cards intact).
PLACEHOLDER_IMG = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 800 450'%3E"
    "%3Crect width='800' height='450' fill='%23141824'/%3E"
    "%3C/svg%3E"
)

FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Playfair+Display:wght@600;700;800&"
    "family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&"
    "family=Source+Sans+3:wght@400;600;700&display=swap"
)


def esc(text):
    return html.escape(text or "", quote=True)


def img_url(image, prefix=""):
    """Return the image URL, prefixing only relative paths. Empty -> placeholder."""
    if not image:
        return PLACEHOLDER_IMG
    if image.startswith(("http://", "https://", "data:")):
        return image
    return prefix + image


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def fmt_date(iso):
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%B %d, %Y").replace(" 0", " ")


def load_stories():
    stories = []
    seen = set()
    # Legacy monolithic file (frozen — new stories go to data/*.json).
    legacy = os.path.join(ROOT, "stories.json")
    if os.path.exists(legacy):
        with open(legacy, encoding="utf-8") as f:
            for s in json.load(f):
                if s["slug"] not in seen:
                    seen.add(s["slug"])
                    stories.append(s)
    # Per-story data files (new format — one small file per story).
    data_dir = os.path.join(ROOT, "data")
    if os.path.isdir(data_dir):
        for name in sorted(os.listdir(data_dir)):
            if name.endswith(".json"):
                with open(os.path.join(data_dir, name), encoding="utf-8") as f:
                    s = json.load(f)
                if s["slug"] not in seen:
                    seen.add(s["slug"])
                    stories.append(s)
                else:
                    # data/ version wins over the legacy copy.
                    stories = [x for x in stories if x["slug"] != s["slug"]]
                    stories.append(s)
    stories.sort(key=lambda s: s["published_at"], reverse=True)
    return stories


def head(title, description, prefix):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | {esc(SITE_NAME)}</title>
<meta name="description" content="{esc(description)}">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS_URL}" rel="stylesheet">
<link rel="stylesheet" href="{prefix}assets/css/style.css">
</head>
<body>
"""


def utility_bar():
    return f"""<div class="utility-bar">
  <div class="container">
    <span class="soli">Soli Deo Gloria</span>
    <span class="dateline" id="today-date"></span>
    <span class="tagline-mini">{esc(TAGLINE)}</span>
  </div>
</div>
"""


def masthead(prefix):
    return f"""<header class="masthead">
  <a class="brandmark" href="{prefix}index.html" aria-label="{esc(SITE_NAME)} home">
    {LOGO_IMG}
    <h1>{esc(SITE_NAME)}</h1>
  </a>
  <p class="tagline">{esc(TAGLINE)}</p>
</header>
"""


def nav(prefix, current="home"):
    items = []
    for section in NAV_SECTIONS:
        anchor = "latest" if section == "Latest" else slugify(section)
        href = f"{prefix}index.html#{anchor}" if current != "home" else f"#{anchor}"
        items.append(f'<li><a href="{href}">{esc(section)}</a></li>')
    items.append(f'<li><a href="{prefix}books.html">Books</a></li>')
    items.append(f'<li><a href="{prefix}newsletter.html">Newsletter</a></li>')
    return "<nav class=\"main-nav\" aria-label=\"Sections\"><ul>\n" + "\n".join(items) + "\n</ul></nav>\n"


def radio_banner():
    return """<div class="radio-banner" style="background:#121d31;border-bottom:3px solid #c19a3f;padding:13px 16px;text-align:center;font-family:Georgia,'Times New Roman',serif;">
  <a href="https://glsiradio.org/public/glsiradio" style="color:#ffffff;font-size:19px;font-weight:bold;text-decoration:none;letter-spacing:.02em;">GLSI Radio &mdash; Listen Live</a>
  <span style="color:#c9cfd8;font-size:15px;"> &nbsp;&middot;&nbsp; The preaching of Daniel Whyte III, 24 hours a day &mdash; </span>
  <a href="https://glsiradio.org/public/glsiradio" style="color:#e8d9ae;font-size:15.5px;font-weight:bold;">Listen now &rarr;</a>
</div>
"""


def footer(prefix):
    cat_links = "\n".join(
        f'<li><a href="{prefix}index.html#{slugify(s) if s != "Latest" else "latest"}">{esc(s)}</a></li>'
        for s in NAV_SECTIONS
    )
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <h4>{esc(SITE_NAME)}</h4>
        <p>{esc(SITE_NAME)} is the news arm of GLM Omnimedia — serving the global Church with truthful, uncompromising journalism evaluated through a biblical lens. We report the news the mainstream will not, and we measure every story against the unchanging Word of God.</p>
      </div>
      <div>
        <h4>Sections</h4>
        <ul class="footer-links">
{cat_links}
        </ul>
      </div>
      <div>
        <h4>About</h4>
        <ul class="footer-links">
          <li><a href="{prefix}index.html#about">Our Mission</a></li>
          <li><a href="{prefix}index.html">Latest Stories</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>&copy; 2026 {esc(SITE_NAME)}. All rights reserved.</span>
      <span class="soli">Soli Deo Gloria</span>
    </div>
  </div>
</footer>
<script src="{prefix}assets/js/main.js"></script>
</body>
</html>
"""


def badge(category):
    return f'<span class="badge {slugify(category)}">{esc(category)}</span>'


def story_url(story, prefix=""):
    return f"{prefix}stories/{story['slug']}.html"


def has_real_image(story):
    """True when the story has a genuine image (not the shared placeholder).

    One legacy entry in the frozen stories.json carries the placeholder SVG
    inline as its image value; treat that as "no image" too.
    """
    img = story.get("image") or ""
    return bool(img) and not img.startswith("data:image/svg+xml,")


def card(story, prefix=""):
    breaking = '<span class="badge breaking">Breaking</span>' if story.get("breaking") else ""
    url = story_url(story, prefix)
    if has_real_image(story):
        thumb = (
            f'<a class="thumb" href="{url}">'
            f'<img src="{esc(img_url(story["image"], prefix))}" alt="{esc(story["title"])}" loading="lazy">'
            f"</a>"
        )
    else:
        # No image: shared CSS placeholder (style.css .thumb-empty) instead of
        # a repeated inline-SVG <img> — keeps index.html small enough to push.
        thumb = f'<a class="thumb thumb-empty" href="{url}">{brand_lockup("thumb")}</a>'
    return f"""<article class="card">
  {thumb}
  <div class="card-body">
    {breaking}{badge(story['category'])}
    <h3><a href="{story_url(story, prefix)}">{esc(story['title'])}</a></h3>
    <p class="summary">{esc(story['summary'])}</p>
    <div class="meta">
      <span>{fmt_date(story['published_at'])}</span>
      <span>Source: <a href="{esc(story['source_url'])}" rel="noopener" target="_blank">{esc(story['source_name'])}</a></span>
    </div>
  </div>
</article>
"""


def sidebar(stories, prefix=""):
    most_read = "\n".join(
        f'<li><a href="{story_url(s, prefix)}">{esc(s["title"])}</a></li>'
        for s in stories[:5]
    )
    return f"""<aside class="sidebar">
  <div class="widget">
    <h3>Most Read</h3>
    <ol class="most-read">
{most_read}
    </ol>
  </div>
  <div class="widget" id="about">
    <h3>About GLM Omnimedia</h3>
    <p>{esc(SITE_NAME)} is the umbrella news and publishing ministry of GLM Omnimedia — biblical evangelical journalism for the Christian community worldwide. Every story is reported truthfully and weighed against Scripture.</p>
  </div>
  <div class="widget">
    <h3>Verse of the Day</h3>
    <p class="verse-text" id="verse-text"></p>
    <span class="verse-ref" id="verse-ref"></span>
  </div>
</aside>
"""


def build_index(stories):
    # Breaking stories pin to the top, then newest first.
    stories = sorted(stories, key=lambda s: (bool(s.get("breaking")), s["published_at"]), reverse=True)
    hero = stories[0]
    if has_real_image(hero):
        hero_thumb = (
            f'<a class="hero-img" href="{story_url(hero)}" aria-label="{esc(hero["title"])}">'
            f'<img src="{esc(img_url(hero["image"]))}" alt="{esc(hero["title"])}">'
            f"</a>"
        )
    else:
        hero_thumb = (
            f'<a class="hero-img hero-img-empty" href="{story_url(hero)}" '
            f'aria-label="{esc(hero["title"])}">{brand_lockup("hero")}</a>'
        )
    hero_html = f"""<section class="hero" aria-label="Featured story">
  <div class="hero-card">
    {hero_thumb}
    <div class="hero-text">
      {badge(hero['category'])}
      <h2><a href="{story_url(hero)}">{esc(hero['title'])}</a></h2>
      <p class="summary">{esc(hero['summary'])}</p>
      <div class="meta">
        <span class="byline">By {esc(SITE_NAME)}</span>
        <span>{fmt_date(hero['published_at'])}</span>
        <span>Source: <a href="{esc(hero['source_url'])}" rel="noopener" target="_blank">{esc(hero['source_name'])}</a></span>
      </div>
    </div>
  </div>
</section>
"""

    latest_cards = "\n".join(card(s) for s in stories)
    latest_html = f"""<section id="latest" aria-label="Latest stories">
  <h2 class="section-title">Latest Stories <span class="count">{len(stories)} stor{"ies" if len(stories) != 1 else "y"}</span></h2>
  <div class="card-grid">
{latest_cards}
  </div>
</section>
"""

    topic_sections = []
    for section in NAV_SECTIONS[1:]:
        items = [s for s in stories if s["category"] == section]
        if items:
            lis = "\n".join(
                f"""<li>
      {badge(s['category'])}
      <h4><a href="{story_url(s)}">{esc(s['title'])}</a></h4>
      <div class="meta"><span>{fmt_date(s['published_at'])}</span>
      <span>Source: <a href="{esc(s['source_url'])}" rel="noopener" target="_blank">{esc(s['source_name'])}</a></span></div>
    </li>"""
                for s in items
            )
            list_html = f"<ul class=\"topic-list\">\n{lis}\n  </ul>"
        else:
            list_html = (
                f"<p class=\"coming-soon\">More {esc(section)} stories are on the way "
                "— check back soon.</p>"
            )
        topic_sections.append(
            f"""<section class="topic-row" id="{slugify(section)}" aria-label="{esc(section)}">
  <h2 class="section-title">{esc(section)}</h2>
  {list_html}
</section>"""
        )

    body = (
        head(f"{SITE_NAME} — {TAGLINE}", f"{SITE_NAME}: {TAGLINE}. Biblical evangelical news for the global Church.", "")
        + utility_bar()
        + masthead("")
        + nav("", current="home")
        + radio_banner()
        + '<main class="container">\n'
        + hero_html
        + '<div class="content-grid">\n<div class="primary">\n'
        + latest_html
        + "\n".join(topic_sections)
        + "\n</div>\n"
        + sidebar(stories)
        + "\n</div>\n</main>\n"
        + footer("")
    )
    return body


def build_story_page(story, stories):
    idx = stories.index(story)
    newer = stories[idx - 1] if idx > 0 else None
    older = stories[idx + 1] if idx < len(stories) - 1 else None

    commentary_html = ""
    if story.get("commentary"):
        commentary_html = f"""<aside class="commentary-box" aria-label="Commentary">
  <p class="who">Daniel Whyte III on this story</p>
  <p>{esc(story['commentary'])}</p>
</aside>
"""

    nav_links = [f'<a class="btn ghost" href="../index.html">&larr; Back to Home</a>']
    if older:
        nav_links.append(f'<a class="btn" href="{older["slug"]}.html">Older Story &rarr;</a>')
    if newer:
        nav_links.insert(0, f'<a class="btn" href="{newer["slug"]}.html">&larr; Newer Story</a>')

    if has_real_image(story):
        figure_html = f"""<figure class="story-figure">
    <img src="{esc(img_url(story['image'], '../'))}" alt="{esc(story['title'])}">
    <figcaption>{esc(story['image_credit'])}</figcaption>
  </figure>"""
    else:
        figure_html = f"""<figure class="story-figure">
    {brand_lockup("story")}
  </figure>"""

    body = (
        head(story["title"], story["summary"], "../")
        + utility_bar()
        + masthead("../")
        + nav("../", current="story")
        + f"""<main>
<article class="story-wrap">
  <p class="breadcrumb"><a href="../index.html">Home</a> &rsaquo; {esc(story['category'])} &rsaquo; {esc(story['title'][:60])}&hellip;</p>
  <header class="story-head">
    {badge(story['category'])}
    <h1>{esc(story['title'])}</h1>
    <div class="meta">
      <span class="byline">By {esc(SITE_NAME)}</span>
      <span>{fmt_date(story['published_at'])}</span>
      <span>Source: <a href="{esc(story['source_url'])}" rel="noopener" target="_blank">{esc(story['source_name'])}</a></span>
    </div>
  </header>
  {figure_html}
{commentary_html}  <div class="story-body">
{story['body_html']}
  </div>
  <aside class="takeaway-box" aria-label="Biblical worldview takeaway">
    <p class="label">Biblical Worldview Takeaway</p>
    <p>{esc(story['takeaway'])}</p>
  </aside>
  <p class="source-line">Read the original at <a href="{esc(story['source_url'])}" rel="noopener" target="_blank">{esc(story['source_name'])}</a>.</p>
  <nav class="story-nav" aria-label="Story navigation">
    {"".join(nav_links)}
  </nav>
</article>
</main>
"""
        + footer("../")
    )
    return body


def build_sitemap(stories):
    urls = [f"  <url><loc>{SITE_URL}/</loc><lastmod>{stories[0]['published_at']}</lastmod></url>"]
    for s in stories:
        urls.append(
            f"  <url><loc>{SITE_URL}/stories/{s['slug']}.html</loc>"
            f"<lastmod>{s['published_at']}</lastmod></url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def build_robots():
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"


def write(path, content):
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    stories = load_stories()
    if not stories:
        raise SystemExit("stories.json is empty — nothing to build.")

    write(os.path.join(ROOT, "index.html"), build_index(stories))
    for story in stories:
        write(
            os.path.join(ROOT, "stories", story["slug"] + ".html"),
            build_story_page(story, stories),
        )
    write(os.path.join(ROOT, "robots.txt"), build_robots())
    write(os.path.join(ROOT, "sitemap.xml"), build_sitemap(stories))

    print(f"Built {SITE_NAME}:")
    print(f"  index.html")
    for s in stories:
        print(f"  stories/{s['slug']}.html")
    print("  robots.txt, sitemap.xml")
    print(f"  {len(stories)} stories total.")


if __name__ == "__main__":
    main()
