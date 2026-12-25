/* Icon pack pages: plays the live wallpapers (.ip-live[data-live], markup: tools/build_pack_media.py) over their still
   picture while they are on screen. A clip loads only when it comes into view. Without script, with reduced motion or
   with data saver on, the still pictures stay. */
(() => {
  const row = document.querySelector('.ip-live-row');
  if (!row || !('IntersectionObserver' in window)) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (navigator.connection && navigator.connection.saveData) return;

  let paused = false;
  const visible = new Set();
  const play = v => { const p = v.play(); if (p) p.catch(() => {}); };

  const io = new IntersectionObserver(entries => entries.forEach(({ target, isIntersecting }) => {
    let v = target.querySelector('video');
    if (!isIntersecting) {
      visible.delete(target);
      if (v) v.pause();
      return;
    }
    visible.add(target);
    if (paused) return;
    if (!v) {
      v = document.createElement('video');
      v.muted = v.loop = v.playsInline = true;
      v.setAttribute('muted', '');
      v.setAttribute('playsinline', '');
      v.setAttribute('aria-hidden', 'true');
      v.addEventListener('playing', () => v.classList.add('on'), { once: true });
      v.src = target.dataset.live;
      target.append(v);
    }
    play(v);
  }), { threshold: 0.25 });
  const items = row.querySelectorAll('.ip-live');
  items.forEach(el => io.observe(el));

  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'ip-live-toggle';
  btn.textContent = 'Pause';
  btn.setAttribute('aria-label', 'Pause the live wallpapers');
  btn.addEventListener('click', () => {
    paused = !paused;
    btn.textContent = paused ? 'Play' : 'Pause';
    btn.setAttribute('aria-label', (paused ? 'Play' : 'Pause') + ' the live wallpapers');
    items.forEach(el => {
      const v = el.querySelector('video');
      if (paused) { if (v) v.pause(); }
      else if (visible.has(el)) { io.unobserve(el); io.observe(el); }
    });
  });
  row.after(btn);
})();
