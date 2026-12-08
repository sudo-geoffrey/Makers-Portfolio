#!/usr/bin/env python3
"""Builds the portfolio from content.json.

    python3 build.py

Writes two copies:
  out/editor/  every missing photo, demo or write-up shows as a dashed placeholder
  out/public/  placeholders are left out; upload this folder to your host
"""
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
MODEL_VIEWER = "https://cdn.jsdelivr.net/npm/@google/model-viewer@4/dist/model-viewer.min.js"


def esc(s):
    return html.escape(s or "", quote=True)


def kind_of(src):
    ext = Path(src).suffix.lower()
    if ext in (".glb", ".gltf"):
        return "model"
    if ext in (".mp4", ".webm", ".mov"):
        return "video"
    return "image"


def media(item, prefix, eager=False):
    """item: {"src", "alt", "poster"?}. Videos and 3D models load only on click."""
    src = prefix + item["src"]
    alt = esc(item.get("alt", ""))
    poster = prefix + item["poster"] if item.get("poster") else ""
    k = kind_of(item["src"])
    if k == "video":
        p = f' poster="{esc(poster)}"' if poster else ""
        return f'<video controls preload="none" playsinline{p} aria-label="{alt}"><source src="{esc(src)}"></video>'
    if k == "model":
        img = f'<img src="{esc(poster)}" alt="" loading="lazy">' if poster else ""
        return (f'<div class="model" data-src="{esc(src)}" data-alt="{alt}">{img}'
                f'<button type="button" class="model-load">View 3D model</button></div>')
    loading = "eager" if eager else "lazy"
    return f'<img src="{esc(src)}" alt="{alt}" loading="{loading}" decoding="async">'


def ph(text, label="Placeholder", cls=""):
    return (f'<div class="ph {cls}"><span class="ph-tag">{esc(label)}</span>'
            f'<span class="ph-text">{esc(text)}</span></div>')


def page(title, body, prefix, editor, needs_model=False, description=""):
    banner = ('<div class="editor-banner">Editor preview. Dashed boxes are placeholders; '
              'the public build leaves them out.</div>') if editor else ""
    script = ""
    if needs_model:
        script = f"""<script>
document.addEventListener('click', e => {{
  const b = e.target.closest('.model-load'); if (!b) return;
  const box = b.parentElement; b.disabled = true; b.textContent = 'Loading…';
  const go = () => {{
    const mv = document.createElement('model-viewer');
    mv.setAttribute('src', box.dataset.src); mv.setAttribute('alt', box.dataset.alt);
    mv.setAttribute('camera-controls', ''); mv.setAttribute('touch-action', 'pan-y');
    box.replaceChildren(mv);
  }};
  if (customElements.get('model-viewer')) return go();
  const s = document.createElement('script'); s.type = 'module'; s.src = '{MODEL_VIEWER}';
  s.onload = go; document.head.append(s);
}});
</script>"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
{banner}
<header class="site-header"><div class="wrap">
  <a class="brand" href="{prefix}index.html">Geoffrey Friberg</a>
  <nav>NAV</nav>
</div>HERO</header>
<main>
{body}
</main>
<footer class="site-footer"><div class="wrap">Geoffrey Friberg</div></footer>
{script}
</body>
</html>
"""


def nav(prefix, resume):
    links = [f'<a href="{prefix}index.html#projects">Projects</a>',
             f'<a href="{prefix}index.html#about">About</a>']
    if resume:
        links.append(f'<a href="{prefix}{esc(resume)}">Resume</a>')
    return "".join(links)


def card(p, editor, featured=False):
    if p.get("thumb"):
        thumb = media({"src": p["thumb"], "alt": ""}, "")
    elif editor:
        thumb = ph(p["thumbHint"], "Thumbnail")
    else:
        thumb = '<div class="perfboard" aria-hidden="true"></div>'
    cls = "card featured" if featured else "card"
    tag = ""
    body = f'<div class="card-body"><h3>{esc(p["title"])}</h3><p>{esc(p["blurb"])}</p></div>'
    thumb = f'<div class="thumb">{thumb}</div>'
    inner = body + thumb if featured else thumb + body
    return f'<a class="{cls}" href="projects/{p["slug"]}.html">{inner}</a>'


def build_index(c, by_slug, editor):
    feat = by_slug[c["featured"]]
    groups = "".join(
        f'<section class="group"><h2>{esc(g["title"])}</h2><div class="grid">'
        + "".join(card(by_slug[s], editor) for s in g["projects"])
        + "</div></section>"
        for g in c["groups"])
    a = c["about"]
    photo = ""
    if a.get("photo"):
        photo = f'<div class="about-photo">{media({"src": a["photo"], "alt": c["name"]}, "")}</div>'
    elif editor:
        photo = f'<div class="about-photo">{ph(a["photoHint"], "Photo")}</div>'
    paras = "".join(f"<p>{esc(t)}</p>" for t in a["paragraphs"])
    if editor and a.get("todo"):
        paras += ph(a["todo"], "To write")
    if editor and not c.get("resume"):
        paras += ph("Resume link appears in the nav once you add a public-safe PDF "
                    "(no phone, address or email) and set \"resume\" in content.json.", "Resume")
    hero = f"""
<div class="hero wrap">
  <h1>{esc(c["name"])}</h1>
  <p class="tagline">{esc(c["tagline"])}</p>
  <p class="intro">{esc(c["intro"])}</p>
  <div class="trace" aria-hidden="true"><i class="h"></i><i class="d"></i><i class="v"></i></div>
</div>"""
    body = f"""
<section id="projects" class="wrap projects">
  {card(feat, editor, featured=True)}
  {groups}
</section>
<section id="about" class="about"><div class="wrap">
  <h2>About</h2>
  <div class="about-grid">{photo}<div class="about-text">{paras}</div></div>
</div></section>"""
    out = page(f'{c["name"]}, {c["tagline"]}', body, "", editor, description=c["intro"])
    return out.replace("NAV", nav("", c.get("resume"))).replace("HERO", hero)


def build_project(c, p, nxt, editor):
    pre = "../"
    hero = ""
    if p.get("hero"):
        hero = f'<figure class="hero-media">{media(p["hero"], pre, eager=True)}</figure>'
    elif editor:
        hero = f'<figure class="hero-media">{ph(p["heroHint"], "Hero image, demo or 3D model", "tall")}</figure>'

    testing = ""
    if p.get("testing"):
        testing = f"<p>{esc(p['testing'])}</p>"
        if editor and p.get("testingHint"):
            testing += ph(p["testingHint"], "To add")
    elif editor:
        testing = ph(p["testingHint"], "To write")
    testing_sec = f'<section><h2>Testing &amp; iteration</h2>{testing}</section>' if testing else ""

    figs = "".join(
        f'<figure>{media(g, pre)}<figcaption>{esc(g.get("caption", ""))}</figcaption></figure>'
        for g in p.get("gallery", []))
    if editor:
        figs += "".join(f"<figure>{ph(h, 'Gallery')}</figure>" for h in p.get("galleryHints", []))
    gallery = f'<section><h2>Gallery</h2><div class="gallery">{figs}</div></section>' if figs else ""

    body = f"""
<article class="wrap project">
  <a class="back" href="../index.html#projects">All projects</a>
  <h1>{esc(p["title"])}</h1>
  <p class="goal">{esc(p["goal"])}</p>
  {hero}
  <section><h2>What I built</h2><p>{esc(p["built"])}</p></section>
  {testing_sec}
  {gallery}
  <a class="next" href="{nxt["slug"]}.html"><span>Next project</span>{esc(nxt["title"])}</a>
</article>"""
    srcs = [x.get("src", "") for x in [p.get("hero") or {}] + p.get("gallery", [])]
    needs_model = any(kind_of(s) == "model" for s in srcs if s)
    out = page(f'{p["title"]}, {c["name"]}', body, pre, editor, needs_model, p["goal"])
    return out.replace("NAV", nav(pre, c.get("resume"))).replace("HERO", "")


def main():
    c = json.loads((ROOT / "content.json").read_text())
    by_slug = {p["slug"]: p for p in c["projects"]}
    order = [c["featured"]] + [s for g in c["groups"] for s in g["projects"]]
    for mode in ("editor", "public"):
        editor = mode == "editor"
        out = ROOT / "out" / mode
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(ROOT / "assets", out / "assets")
        (out / "projects").mkdir()
        (out / "index.html").write_text(build_index(c, by_slug, editor))
        for i, slug in enumerate(order):
            nxt = by_slug[order[(i + 1) % len(order)]]
            (out / "projects" / f"{slug}.html").write_text(build_project(c, by_slug[slug], nxt, editor))
        if c.get("resume"):
            shutil.copy(ROOT / c["resume"], out / c["resume"])
    print("Built out/editor and out/public")


if __name__ == "__main__":
    main()
