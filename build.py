#!/usr/bin/env python3
"""Builds the portfolio from content.json.

    python3 build.py

Writes two copies:
  out/editor/  every missing photo, demo or write-up shows as a dashed placeholder
  out/public/  placeholders are left out; this is what Cloudflare and GitHub Pages serve

The public copy links to clean addresses (/projects/gimbal), which both hosts serve
without a redirect. The editor copy keeps .html so it opens straight from disk.

BASE_PATH (default "/") is where the site lives on its host. Only 404.html uses it,
because that page is served at whatever address was missing.
"""
import datetime
import html
import json
import os
import shutil
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
_base = os.environ.get("BASE_PATH", "").strip("/")
BASE_PATH = f"/{_base}/" if _base else "/"
CLEAN = False  # set per copy in main(): clean addresses for public, .html for editor
SITE_URL = ""  # from content.json "siteUrl"; canonical URLs, sitemap and social cards use it


def absolute(path):
    """Full public address for a site path like "" or "projects/gimbal"."""
    return f"{SITE_URL}/{path}" if path else f"{SITE_URL}/"


def home(prefix, anchor=""):
    """Link to the homepage from a page whose path back to the root is `prefix`."""
    return ((prefix or "./") if CLEAN else prefix + "index.html") + anchor


def project_link(slug, from_root=True):
    return ("projects/" if from_root else "") + slug + ("" if CLEAN else ".html")

CHEVRON_LEFT = ('<svg class="chev" viewBox="0 0 12 20" aria-hidden="true">'
                '<path d="M10 2 2 10l8 8" fill="none" stroke="currentColor" stroke-width="2.4" '
                'stroke-linecap="round" stroke-linejoin="round"/></svg>')
CHEVRON_RIGHT = ('<svg class="chev" viewBox="0 0 12 20" aria-hidden="true">'
                 '<path d="m2 2 8 8-8 8" fill="none" stroke="currentColor" stroke-width="2.4" '
                 'stroke-linecap="round" stroke-linejoin="round"/></svg>')


NEW_TAB = '<span class="visually-hidden"> (opens in a new tab)</span>'
ARROW_OUT = ('<svg class="out" viewBox="0 0 12 12" aria-hidden="true"><path d="M3.5 2.5h6v6M9.5 2.5 2.5 9.5" '
             'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
# Simple one-colour marks, drawn for this site, sized like SF Symbols at body size.
ICONS = {
    "YouTube": '<path fill-rule="evenodd" d="M7 5h10a5 5 0 0 1 5 5v4a5 5 0 0 1-5 5H7a5 5 0 0 1-5-5v-4a5 5 0 0 1 5-5Zm3 4v6l5-3-5-3Z"/>',
    "LinkedIn": ('<path fill-rule="evenodd" d="M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z'
                 'M9.3 7.4a1.3 1.3 0 1 1-2.6 0 1.3 1.3 0 0 1 2.6 0ZM6.8 10h2.4v7H6.8ZM11 10h2.2v1.1c.5-.8 1.4-1.3 2.6-1.3 '
                 '2 0 3.2 1.3 3.2 3.7V17h-2.3v-3.2c0-1.2-.5-1.9-1.5-1.9s-1.8.7-1.8 2V17H11Z"/>'),
    "Instagram": ('<rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="currentColor" stroke-width="2"/>'
                  '<circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/>'
                  '<circle cx="17.2" cy="6.8" r="1.25"/>'),
    "Resume": ('<path d="M7 2.75h6.6L18.25 7.4V20a1.25 1.25 0 0 1-1.25 1.25H7A1.25 1.25 0 0 1 5.75 20V4A1.25 1.25 0 0 1 7 2.75Z" '
               'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
               '<path d="M13.5 3v4.5H18M8.75 12h6.5M8.75 15.5h6.5" fill="none" stroke="currentColor" stroke-width="1.8" '
               'stroke-linecap="round" stroke-linejoin="round"/>'),
}


def icon(name):
    body = ICONS.get(name, "")
    return f'<svg class="icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{body}</svg>' if body else ""


def esc(s):
    return html.escape(s or "", quote=True)


def kind_of(src):
    ext = Path(urlparse(src).path).suffix.lower()
    if ext in (".glb", ".gltf"):
        return "model"
    if ext in (".mp4", ".webm", ".mov"):
        return "video"
    return "image"


def local(path, prefix):
    """Site-relative paths get the page's prefix; full URLs and root paths are left alone."""
    return path if urlparse(path).scheme or path.startswith("/") else prefix + path


def media(item, prefix, eager=False):
    """item: {"src", "alt", "poster"?, "size"?, "orbit"?}. Videos and 3D models load only when clicked.
    "size" is [width, height] in pixels, so the page doesn't jump while the image loads."""
    src = local(item["src"], prefix)
    alt = esc(item.get("alt", ""))
    poster = local(item["poster"], prefix) if item.get("poster") else ""
    k = kind_of(item["src"])
    if k == "video":
        p = f' poster="{esc(poster)}"' if poster else ""
        return (f'<video controls preload="none" playsinline{p} aria-label="{alt}">'
                f'<source src="{esc(src)}"></video>')
    if k == "model":
        orbit = f' data-orbit="{esc(item["orbit"])}"' if item.get("orbit") else ""  # starting camera angle
        img = f'<img src="{esc(poster)}" alt="" loading="lazy" decoding="async">' if poster else ""
        return (f'<div class="model" data-src="{esc(src)}" data-alt="{alt}"{orbit}>{img}'
                f'<button type="button" class="model-load">View 3D model</button></div>')
    loading = "eager" if eager else "lazy"
    size = f' width="{item["size"][0]}" height="{item["size"][1]}"' if item.get("size") else ""
    return f'<img src="{esc(src)}" alt="{alt}"{size} loading="{loading}" decoding="async">'


def ph(text, label, cls=""):
    if not text:
        return ""
    return (f'<div class="ph {cls}"><span class="ph-tag">{esc(label)}</span>'
            f'<span class="ph-text">{esc(text)}</span></div>')



# Sent by Cloudflare with every page (it reads out/public/_headers). Only files from this site can
# run or load (plus Cloudflare Web Analytics, which Cloudflare adds to the live pages), so keep scripts in assets/ rather than inline. The 3D viewer needs WebAssembly,
# blob: and inline styles.
HEADERS = """/*
  Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval' https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self'; connect-src 'self' blob: data: https://cloudflareinsights.com; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests
  Strict-Transport-Security: max-age=31536000
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()
  Cross-Origin-Opener-Policy: same-origin
"""


def page(*, title, description, body, prefix, editor, resume, needs_model=False, noindex=False,
         path=None, og_type="website", head_extra=""):
    banner = ('<div class="editor-banner">Editor preview. Dashed boxes are placeholders; '
              'the public site leaves them out.</div>') if editor else ""
    links = [f'<a href="{home(prefix, "#projects")}">Projects</a>',
             f'<a href="{home(prefix, "#about")}">About</a>']
    current = ' aria-current="page"' if path == "performance" else ""
    links.append(f'<a href="{prefix}performance{"" if CLEAN else ".html"}"{current}>Performance</a>')
    if resume:
        resume = "resume" if CLEAN else "resume.html"
        links.append(f'<a href="{prefix}{esc(resume)}">Resume</a>')
    seo = ""
    if SITE_URL and CLEAN and path is not None:  # public pages only; the editor copy stays local
        url = absolute(path)
        seo = (f'\n<link rel="canonical" href="{esc(url)}">'
               f'\n<meta property="og:type" content="{og_type}">'
               f'\n<meta property="og:site_name" content="Geoffrey Friberg">'
               f'\n<meta property="og:title" content="{esc(title)}">'
               f'\n<meta property="og:description" content="{esc(description)}">'
               f'\n<meta property="og:url" content="{esc(url)}">'
               f'\n<meta name="twitter:card" content="summary">')
    year = datetime.date.today().year
    model_script = f'<script src="{prefix}assets/model.js"></script>\n' if needs_model else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="light dark">{'<meta name="robots" content="noindex">' if noindex else ""}
<meta name="theme-color" content="#b9e2f9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a3340" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{prefix}assets/icon.svg" type="image/svg+xml">
<link rel="icon" href="{prefix}assets/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{prefix}assets/icon-180.png">
<link rel="stylesheet" href="{prefix}assets/style.css">{seo}{head_extra}
<style>
.watch {{font-weight:600;text-decoration:underline;text-underline-offset:4px}}
@media(max-width:620px){{
 .bar-inner {{flex-direction:column;gap:0;padding:7px 8px 0}}
 nav {{width:100%;justify-content:space-evenly}}
 nav a,nav a:last-child {{padding:0 3px;margin:0;font-size:clamp(12px,3.65vw,16px);min-height:38px}}
 #about,#projects {{scroll-margin-top:85px}}
}}
.gallery.wide video,.hero-media img {{max-height:72vh;object-fit:contain}}
.gallery.wide img {{margin:auto}}
.gallery.wide video {{background:#111;aspect-ratio:auto}}
.thumb img[src^="field-media/"] {{object-fit:contain}}
.thumb:has(img[src^="field-media/"]) {{background:white}}
.hero-media:has(img[src$="EMG_Cover.webp"]) {{background:white}}
* {{scrollbar-width:none}}
*::-webkit-scrollbar {{display:none}}
.reader {{height:74vh;overflow:auto;border-radius:14px;background:#45474b;padding:10px;resize:vertical}}
.reader img {{margin:0 auto 10px;box-shadow:0 2px 6px #0005}}
#zoom:checked ~ .reader img {{width:1200px;max-width:none}}
.reader-tools {{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:16px 0}}
.reader-tools a {{color:var(--tint-text);text-decoration:underline}}
.notebook-link {{display:inline-flex;padding:12px 20px;border-radius:24px;color:white;background:#075c83;font-weight:600;text-decoration:none;margin:0 0 20px}}
.notebook-code {{overflow:auto;max-height:52vh;background:#102332;color:#eff8ff;padding:18px;border-radius:14px;font:14px/1.55 monospace}}
summary {{cursor:pointer;color:var(--tint-text);font-weight:600;padding:12px 0}}
</style></head>
<body>
<div class="scenery" aria-hidden="true"><div class="sky"></div><div class="far"></div><div class="peaks"></div><div class="near"></div></div>
<a class="skip" href="#main">Skip to content</a>
{banner}
<header class="bar"><div class="wrap bar-inner">
  <a class="brand" href="{home(prefix)}"><img class="brand-icon" src="{prefix}assets/icon.svg" alt="" width="22" height="22">Geoffrey Friberg</a>
  <nav aria-label="Main">{"".join(links)}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="footer"><div class="wrap">© {year} Geoffrey Friberg</div></footer>
{model_script}<script src="{prefix}assets/site.js"></script>
</body>
</html>
"""


def thumb(p, editor, featured=False):
    """Card thumbnails are photos only; a video or model belongs on the project page."""
    if p.get("thumb") and kind_of(p["thumb"]) == "image":
        return f'<div class="thumb">{media({"src": p["thumb"], "alt": ""}, "", eager=featured)}</div>'
    if editor and p.get("thumbHint"):
        return f'<div class="thumb">{ph(p["thumbHint"], "Thumbnail")}</div>'
    return '<div class="thumb thumb-empty" aria-hidden="true"></div>'


def card(p, editor):
    return (f'<a class="card" href="{project_link(p["slug"])}">{thumb(p, editor)}'
            f'<h3>{esc(p["title"])}</h3><p>{esc(p["blurb"])}</p></a>')


def feature(p, editor):
    return (f'<a class="feature" href="{project_link(p["slug"])}">'
            f'<div class="feature-text"><h2>{esc(p["title"])}</h2><p>{esc(p["blurb"])}</p></div>'
            f'{thumb(p, editor, featured=True)}</a>')


def build_index(c, by_slug, editor):
    groups = "".join(
        f'<section class="group" aria-labelledby="g{i}"><h2 id="g{i}">{esc(g["title"])}</h2>'
        f'<div class="grid">' + "".join(card(by_slug[s], editor) for s in g["projects"])
        + "</div></section>"
        for i, g in enumerate(c["groups"]))

    a = c["about"]
    photo = ""
    if a.get("photo") and kind_of(a["photo"]) == "image":
        photo = f'<div class="about-photo">{media({"src": a["photo"], "alt": a.get("photoAlt") or c["name"]}, "")}</div>'
    elif editor and a.get("photoHint"):
        photo = f'<div class="about-photo">{ph(a["photoHint"], "Photo")}</div>'
    paras = "".join(f"<p>{esc(t)}</p>" for t in a.get("paragraphs") or [])
    if editor and a.get("todo"):
        paras += ph(a["todo"], "To write")
    paras += f'<p><a class="watch" href="performance{"" if CLEAN else ".html"}">Watch me sing →</a></p>'
    rows = []
    if c.get("resume"):
        rows.append(("Resume", "resume" if CLEAN else "resume.html"))
    rows += [(l["label"], esc(l["url"])) for l in c.get("links") or []]
    if rows:
        paras += '<ul class="links" role="list">' + "".join(
            f'<li><a href="{href}" target="_blank" rel="noopener">{icon(label)}'
            f'<span class="links-label">{esc(label)}</span>{NEW_TAB}{ARROW_OUT}</a></li>'
            for label, href in rows) + "</ul>"
    if editor and not c.get("resume"):
        paras += ph("A Resume row appears here and in the menu once you add a public-safe PDF "
                    "(no home address, phone or email) and set \"resume\" in content.json. "
                    "It opens in a new tab.", "Resume")

    body = f"""
<section class="intro wrap">
  <h1 class="large-title">{esc(c["name"])}</h1>
  <p class="subtitle">{esc(c["tagline"])}</p>
  <p class="lede">{esc(c["intro"])}</p>
</section>
<section id="projects" class="wrap projects" aria-label="Projects">
  {feature(by_slug[c["featured"]], editor)}
  {groups}
</section>
<section id="about" class="about" aria-labelledby="about-h"><div class="wrap">
  <h2 id="about-h">About</h2>
  <div class="about-grid">{photo}<div class="about-text">{paras}</div></div>
</div></section>"""
    ld = ""
    if SITE_URL and not editor:
        person = {"@context": "https://schema.org", "@type": "Person", "name": c["name"],
                  "url": absolute(""), "description": c["intro"],
                  "sameAs": [l["url"] for l in c.get("links") or []]}
        ld = ('\n<script type="application/ld+json">'
              + json.dumps(person, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    return page(title=f'{c["name"]}, {c["tagline"]}', description=c["intro"], body=body,
                prefix="", editor=editor, resume=c.get("resume"), path="", head_extra=ld)


def build_project(c, p, nxt, editor):
    pre = "../"
    hero = ""
    if p.get("hero"):
        hero = f'<figure class="hero-media">{media(p["hero"], pre, eager=True)}</figure>'
        if p["hero"].get("caption"):
            hero += f'<p class="hero-caption">{esc(p["hero"]["caption"])}</p>'
    elif editor and p.get("heroHint"):
        hero = f'<figure class="hero-media">{ph(p["heroHint"], "Main image, demo or 3D model", "tall")}</figure>'

    testing = ""
    if p.get("testing"):
        testing = f"<p>{esc(p['testing'])}</p>"
        if editor and p.get("testingHint"):
            testing += ph(p["testingHint"], "To add")
    elif editor:
        testing = ph(p.get("testingHint"), "To write")
    testing_sec = f'<section><h2>Testing &amp; iteration</h2>{testing}</section>' if testing else ""

    notebook = ""
    if p.get("linkUrl"):
        notebook = f'<a class="notebook-link" target="_blank" rel="noopener" href="{esc(p["linkUrl"])}">{esc(p["linkLabel"])} ↗{NEW_TAB}</a>'
        if p.get("sourceUrl"):
            notebook += f' <a style="display:inline-block;margin:0 12px 20px;color:var(--tint-text)" href="{esc(p["sourceUrl"])}" target="_blank" rel="noopener">View on GitHub ↗{NEW_TAB}</a>'
    if p.get("details"):
        testing_sec = f'<section><h2>{"How I built it" if p["slug"] == "brew" else "Practice with friends"}</h2><p>{esc(p["details"])}</p></section>' + testing_sec
    if p.get("notebook"):
        code = (ROOT / "field-media/notebook.txt").read_text(encoding="utf-8")
        notebook = f'<a class="notebook-link" target="_blank" rel="noopener" href="{esc(p["notebook"])}">Open notebook in Google Colab ↗{NEW_TAB}</a>'
        testing_sec = f"""<section><h2>Model and evaluation</h2><p>{esc(p['methods'])}</p>
<details><summary>View notebook code</summary><pre class="notebook-code" tabindex="0"><code>{esc(code)}</code></pre></details></section>
<section><h2>Dataset limitations and outliers</h2><p>{esc(p['testing'])}</p><p>{esc(p['limitations'])}</p></section>"""

    figs = ""
    for g in p.get("gallery") or []:
        cap = f'<figcaption>{esc(g["caption"])}</figcaption>' if g.get("caption") else ""
        figs += f"<figure>{media(g, pre)}{cap}</figure>"
    if editor:
        figs += "".join(f"<figure>{ph(h, 'Gallery')}</figure>" for h in p.get("galleryHints") or [])
    # "wide" (one large image per row) and "phones" (tall screenshots) show images uncropped.
    layout = f' {esc(p["galleryLayout"])}' if p.get("galleryLayout") else ""
    gallery = f'<section><h2>Gallery</h2><div class="gallery{layout}">{figs}</div></section>' if figs else ""

    body = f"""
<article class="wrap project">
  <a class="back" href="{home(pre, "#projects")}">{CHEVRON_LEFT}All projects</a>
  <h1>{esc(p["title"])}</h1>
  <p class="goal">{esc(p["goal"])}</p>
  {notebook}
  {hero}
  <section><h2>{"My role" if p["slug"] in ("fire-drone", "gimbal") else "What I built"}</h2><p>{esc(p["built"])}</p></section>
  {testing_sec}
  {gallery}
  <a class="next" href="{project_link(nxt["slug"], from_root=False)}"><span class="next-text"><span class="next-label">Next project</span>
    <span class="next-title">{esc(nxt["title"])}</span></span>{CHEVRON_RIGHT}</a>
</article>"""
    srcs = [x.get("src", "") for x in [p.get("hero") or {}] + (p.get("gallery") or [])]
    return page(title=f'{p["title"]}, {c["name"]}', description=p["goal"], body=body, prefix=pre,
                editor=editor, resume=c.get("resume"), path=project_link(p["slug"]), og_type="article",
                needs_model=any(kind_of(s) == "model" for s in srcs if s))


def build_404(c):
    body = f"""
<article class="wrap project missing">
  <h1>Page not found</h1>
  <p class="goal">This address doesn't match a page on the site. It may have been mistyped or moved.</p>
  <a class="next" href="{home(BASE_PATH, "#projects")}"><span class="next-text"><span class="next-label">Go to</span>
    <span class="next-title">All projects</span></span>{CHEVRON_RIGHT}</a>
</article>"""
    return page(title=f'Page not found, {c["name"]}', description="", body=body, prefix=BASE_PATH,
                editor=False, resume=c.get("resume"), noindex=True)


def performance(c, editor):
    body = f"""
<article class="show">
  <div class="billing">Live with the band</div>
  <h1>Performance</h1>
  <p class="artist">Geoffrey Friberg</p>
  <div class="player">
    <video width="320" height="568" controls playsinline preload="metadata"
      aria-label="Geoffrey Friberg singing live with a band" poster="stage/live.webp">
      <source src="stage/live.mp4" type="video/mp4">
      <a href="stage/live.mp4">Watch the performance</a>
    </video>
  </div>
  <div class="credit">Vocals · 4:18</div>
  <div class="encore">
    <p>Thanks for listening!</p>
    <a href="{home("", "#about")}">Back to my portfolio</a>
  </div>
</article>"""
    html = page(title="Performance — Geoffrey Friberg", description="Watch Geoffrey Friberg sing live with a band.",
                body=body, prefix="", editor=editor, resume=c.get("resume"), path="performance",
                head_extra='<link rel="stylesheet" href="stage/club.css">')
    return html.replace("#b9e2f9", "#720e1b").replace("#0a3340", "#720e1b")


def sitemap(order):
    urls = [absolute(""), absolute("performance")] + [absolute(project_link(s)) for s in order]
    items = "".join(f"  <url><loc>{esc(u)}</loc></url>\n" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + "</urlset>\n")


def main():
    global CLEAN, SITE_URL
    c = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
    SITE_URL = (c.get("siteUrl") or "").rstrip("/")
    by_slug = {p["slug"]: p for p in c["projects"]}
    # Each project once, featured first, so "Next project" visits every page.
    order = list(dict.fromkeys([c["featured"]] + [s for g in c["groups"] for s in g["projects"]]))
    for mode in ("editor", "public"):
        editor = mode == "editor"
        CLEAN = not editor
        out = ROOT / "out" / mode
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(ROOT / "assets", out / "assets")
        shutil.copytree(ROOT / "stage", out / "stage")
        (out / "performance.html").write_text(performance(c, editor), encoding="utf-8")
        (out / "projects").mkdir()
        (out / "index.html").write_text(build_index(c, by_slug, editor), encoding="utf-8")
        for i, slug in enumerate(order):
            nxt = by_slug[order[(i + 1) % len(order)]]
            (out / "projects" / f"{slug}.html").write_text(build_project(c, by_slug[slug], nxt, editor), encoding="utf-8")
        if not editor:
            (out / "404.html").write_text(build_404(c), encoding="utf-8")
            (out / "_headers").write_text(HEADERS, encoding="utf-8")
            robots = "User-agent: *\nAllow: /\n"
            if SITE_URL:
                (out / "sitemap.xml").write_text(sitemap(order), encoding="utf-8")
                robots += f"\nSitemap: {SITE_URL}/sitemap.xml\n"
            (out / "robots.txt").write_text(robots, encoding="utf-8")
        shutil.copytree(ROOT / "field-media", out / "field-media")
        if c.get("resume"):
            pdf = esc(c["resume"])
            pages = sorted((ROOT / "field-media").glob("page-*.jpg"))
            images = "".join(f'<img src="field-media/{p.name}" alt="Résumé page {i} of {len(pages)}" loading="lazy">' for i,p in enumerate(pages,1))
            body = f"""
<article class="wrap project">
<h1>Résumé</h1>
<div class="reader-tools"><span>{len(pages)} pages</span>
<a href="{pdf}" target="_blank" rel="noopener">Open PDF {NEW_TAB}</a>
<a href="{pdf}" download>Download PDF</a></div>
<input id="zoom" type="checkbox"> <label for="zoom">Zoom in</label>
<div class="reader" tabindex="0" role="region" aria-label="Scrollable résumé">{images}</div>
</article>"""
            (out / "resume.html").write_text(page(title="Résumé — Geoffrey Friberg",
                description="Geoffrey Friberg’s projects, experience and education.",
                body=body, prefix="", editor=editor, resume=pdf, path="resume", noindex=True), encoding="utf-8")
    print("Built out/editor and out/public")


if __name__ == "__main__":
    main()
