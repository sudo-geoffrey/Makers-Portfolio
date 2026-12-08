# Makers Portfolio

Geoffrey Friberg's engineering portfolio: a static site built from `content.json`.

## Editing

1. Edit `content.json`. Each project has a title, a one-line card blurb, a goal, a "What I built" paragraph and an optional "Testing & iteration" paragraph.
2. Put photos, clips and 3D models in `assets/projects/<slug>/` and point to them from `content.json`, for example `"thumb": "assets/projects/gimbal/thumb.jpg"` or `"hero": {"src": "assets/projects/gimbal/model.glb", "poster": "assets/projects/gimbal/poster.jpg", "alt": "Gimbal CAD"}`. Gallery items take `src`, `alt` and `caption`.
3. Run `python3 build.py` and open `out/editor/index.html`. Dashed boxes mark what's still missing.

`.mp4`/`.webm` files play only when clicked. `.glb`/`.gltf` models load only when someone clicks "View 3D model".

To add a resume, put a public-safe PDF (no phone, address or email) in the repo and set `"resume": "resume.pdf"`.

## Publishing

Pushing to `main` builds `out/public` (no placeholders) and deploys it to GitHub Pages.
