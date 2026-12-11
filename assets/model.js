// Loads the 3D viewer (hosted on this site, not a CDN) when someone clicks "View 3D model".
const VIEWER = new URL('vendor/model-viewer.min.js', document.currentScript.src).href;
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
  s.src = VIEWER + (tries ? '?retry=' + Date.now() : '');
  s.onload = show;
  s.onerror = () => { s.remove(); b.disabled = false; b.textContent = "3D model didn't load. Try again"; };
  document.head.append(s);
});
