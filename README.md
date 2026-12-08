# Makers Portfolio

Geoffrey Friberg's engineering portfolio: a static site built from `content.json`.

## Editing

1. Edit `content.json`. Each project has a title, a one-line card blurb, a goal, a "What I built" paragraph and an optional "Testing & iteration" paragraph.
2. Put photos, clips and 3D models in `assets/projects/<slug>/` and point to them from `content.json`, for example `"thumb": "assets/projects/gimbal/thumb.jpg"` or `"hero": {"src": "assets/projects/gimbal/model.glb", "poster": "assets/projects/gimbal/poster.jpg", "alt": "Gimbal CAD"}`. Gallery items take `src`, `alt` and `caption`.
3. Run `python3 build.py` and open `out/editor/index.html`. Dashed boxes mark what's still missing.

`.mp4`/`.webm` files play only when clicked. `.glb`/`.gltf` models load only when someone clicks "View 3D model".

To add a resume, put a public-safe PDF (no phone, address or email) in the repo and set `"resume": "resume.pdf"`.

## Publishing on Cloudflare

`wrangler.jsonc` sets the site up as a Cloudflare Worker with no code: Cloudflare serves the files in `out/public`, shows `404.html` for unknown addresses, and serves `/projects/gimbal` from `projects/gimbal.html`.

One-time setup in the Cloudflare dashboard:

1. Go to **Workers & Pages → Create → Import a repository** and pick `Makers-Portfolio`.
2. Leave **Deploy command** as `npx wrangler deploy` and **Root directory** empty. The build command can stay empty too: `wrangler.jsonc` tells Wrangler to run `python3 build.py` before every deploy.
3. Deploy. Every push to `main` deploys again.
4. To use your domain: open the Worker → **Settings → Domains & Routes → Add → Custom domain**, and enter it (for example `geoffrey.dev` or `portfolio.geoffrey.dev`). Cloudflare creates the DNS record and certificate.

The Worker's name in the dashboard must match `"name"` in `wrangler.jsonc` (`makers-portfolio`).

Preview locally with Cloudflare's server: `npx wrangler dev` (it builds first), then open http://localhost:8787.

## Publishing on GitHub Pages

Pushing to `main` also builds `out/public` and deploys it to GitHub Pages at https://sudo-geoffrey.github.io/Makers-Portfolio/. Once the Cloudflare site is live, you can turn this off in the repo's Settings → Pages, or delete `.github/workflows/pages.yml`.

`BASE_PATH` tells `404.html` where the site lives. It defaults to `/` (Cloudflare or a custom domain); the GitHub workflow sets `/Makers-Portfolio/`.
