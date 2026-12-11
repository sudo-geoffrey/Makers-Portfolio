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
