// On the homepage the bar shows the name only once the large title has scrolled away,
// and its separator appears once content scrolls under it, as in iOS.
(() => {
  const bar = document.querySelector('.bar'), title = document.querySelector('.large-title');
  const onScroll = () => bar.classList.toggle('scrolled', scrollY > 4);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  if (!title || !('IntersectionObserver' in window)) return;
  bar.classList.add('collapsible');
  new IntersectionObserver(entries => bar.classList.toggle('show-title', !entries[entries.length - 1].isIntersecting),
    { rootMargin: '-52px 0px 0px 0px' }).observe(title);
})();

// Parallax for browsers without CSS scroll-driven animations: style.css moves each layer by
// --depth times --scroll. Skipped when the visitor has asked for reduced motion.
(() => {
  const scene = document.querySelector('.scenery');
  if (!scene || CSS.supports('animation-timeline: scroll()') || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  scene.classList.add('js');
  let queued = false;
  const update = () => { queued = false; scene.style.setProperty('--scroll', Math.min(scrollY, 760) + 'px'); };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, { passive: true });
  update();
})();
