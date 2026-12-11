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

MODEL_VIEWER = "https://cdn.jsdelivr.net/npm/@google/model-viewer@4/dist/model-viewer.min.js"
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


MODEL_SCRIPT = """<script>
document.addEventListener('click', e => {
  const b = e.target.closest('.model-load'); if (!b) return;
  const box = b.parentElement; b.disabled = true; b.textContent = 'Loading 3D model…';
  const show = () => {
    const mv = document.createElement('model-viewer');
    mv.setAttribute('src', box.dataset.src); mv.setAttribute('alt', box.dataset.alt);
    mv.setAttribute('camera-controls', ''); mv.setAttribute('touch-action', 'pan-y');
    mv.setAttribute('shadow-intensity', '0.6');
    if (box.dataset.orbit) mv.setAttribute('camera-orbit', box.dataset.orbit);
    box.replaceChildren(mv);
  };
  if (customElements.get('model-viewer')) return show();
  // A failed module URL stays failed for the page's life, so each retry uses a fresh URL.
  const tries = Number(b.dataset.tries || 0); b.dataset.tries = tries + 1;
  const s = document.createElement('script'); s.type = 'module';
  s.src = '%s' + (tries ? '?retry=' + Date.now() : '');
  s.onload = show;
  s.onerror = () => { s.remove(); b.disabled = false; b.textContent = "3D model didn't load. Try again"; };
  document.head.append(s);
});
</script>""" % MODEL_VIEWER

# On the homepage the bar shows the name only once the large title has scrolled away,
# and its separator appears once content scrolls under it, as in iOS.
BAR_SCRIPT = """<script>
(() => {
  const bar = document.querySelector('.bar'), title = document.querySelector('.large-title');
  const onScroll = () => bar.classList.toggle('scrolled', scrollY > 4);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  if (!title || !('IntersectionObserver' in window)) return;
  bar.classList.add('collapsible');
  new IntersectionObserver(entries => bar.classList.toggle('show-title', !entries[entries.length - 1].isIntersecting),
    { rootMargin: '-52px 0px 0px 0px' }).observe(title);
})();
</script>"""


def page(*, title, description, body, prefix, editor, resume, needs_model=False, noindex=False,
         path=None, og_type="website", head_extra=""):
    banner = ('<div class="editor-banner">Editor preview. Dashed boxes are placeholders; '
              'the public site leaves them out.</div>') if editor else ""
    links = [f'<a href="{home(prefix, "#projects")}">Projects</a>',
             f'<a href="{home(prefix, "#about")}">About</a>']
    if resume:
        links.append(f'<a href="{prefix}{esc(resume)}" target="_blank" rel="noopener">Resume{NEW_TAB}</a>')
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
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="light dark">{'<meta name="robots" content="noindex">' if noindex else ""}
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="stylesheet" href="{prefix}assets/style.css">{seo}{head_extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{banner}
<header class="bar"><div class="wrap bar-inner">
  <a class="brand" href="{home(prefix)}">Geoffrey Friberg</a>
  <nav aria-label="Main">{"".join(links)}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="footer"><div class="wrap">© {year} Geoffrey Friberg</div></footer>
{MODEL_SCRIPT if needs_model else ""}
{BAR_SCRIPT}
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
        photo = f'<div class="about-photo">{media({"src": a["photo"], "alt": c["name"]}, "")}</div>'
    elif editor and a.get("photoHint"):
        photo = f'<div class="about-photo">{ph(a["photoHint"], "Photo")}</div>'
    paras = "".join(f"<p>{esc(t)}</p>" for t in a.get("paragraphs") or [])
    if editor and a.get("todo"):
        paras += ph(a["todo"], "To write")
    rows = []
    if c.get("resume"):
        rows.append(("Resume", esc(c["resume"])))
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
  {hero}
  <section><h2>What I built</h2><p>{esc(p["built"])}</p></section>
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


def sitemap(order):
    urls = [absolute("")] + [absolute(project_link(s)) for s in order]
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
        (out / "projects").mkdir()
        (out / "index.html").write_text(build_index(c, by_slug, editor), encoding="utf-8")
        for i, slug in enumerate(order):
            nxt = by_slug[order[(i + 1) % len(order)]]
            (out / "projects" / f"{slug}.html").write_text(build_project(c, by_slug[slug], nxt, editor), encoding="utf-8")
        if not editor:
            (out / "404.html").write_text(build_404(c), encoding="utf-8")
            robots = "User-agent: *\nAllow: /\n"
            if SITE_URL:
                (out / "sitemap.xml").write_text(sitemap(order), encoding="utf-8")
                robots += f"\nSitemap: {SITE_URL}/sitemap.xml\n"
            (out / "robots.txt").write_text(robots, encoding="utf-8")
        if c.get("resume"):
            (out / c["resume"]).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / c["resume"], out / c["resume"])
    print("Built out/editor and out/public")


if __name__ == "__main__":
    main()
