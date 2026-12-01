// Theme toggle, mobile menu, experience tabs, project filter, lightbox, reveal-on-scroll.
(function () {
  const root = document.documentElement;
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };
  const saved = store.get('theme');
  if (saved) root.setAttribute('data-theme', saved);

  document.addEventListener('DOMContentLoaded', () => {
    const themeBtn = document.querySelector('[data-theme-toggle]');
    if (themeBtn) themeBtn.addEventListener('click', () => {
      const dark = root.getAttribute('data-theme') === 'dark' ||
        (!root.getAttribute('data-theme') && matchMedia('(prefers-color-scheme: dark)').matches);
      const next = dark ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      store.set('theme', next);
    });

    const menuBtn = document.querySelector('.menu-btn');
    const nav = document.querySelector('.nav');
    if (menuBtn && nav) {
      menuBtn.addEventListener('click', () => {
        const open = nav.classList.toggle('open');
        menuBtn.setAttribute('aria-expanded', open);
      });
      nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => nav.classList.remove('open')));
    }

    // Filter buttons: [data-filter-group] holds buttons with data-filter; targets have data-tags.
    document.querySelectorAll('[data-filter-group]').forEach(group => {
      const target = document.querySelector(group.dataset.filterGroup);
      group.querySelectorAll('button').forEach(btn => btn.addEventListener('click', () => {
        group.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b === btn));
        const f = btn.dataset.filter;
        target.querySelectorAll('[data-tags]').forEach(el => {
          el.hidden = f !== 'all' && !el.dataset.tags.split(' ').includes(f);
        });
      }));
    });

    // Lightbox for screenshot galleries
    const shots = [...document.querySelectorAll('.shot img')];
    if (shots.length) {
      const lb = document.createElement('div');
      lb.className = 'lightbox';
      lb.setAttribute('role', 'dialog');
      lb.setAttribute('aria-modal', 'true');
      lb.innerHTML = '<button class="lb-btn lb-close" aria-label="Close">✕</button>' +
        '<button class="lb-btn lb-prev" aria-label="Previous">‹</button>' +
        '<figure><img alt=""><p></p></figure>' +
        '<button class="lb-btn lb-next" aria-label="Next">›</button>';
      document.body.appendChild(lb);
      let i = 0;
      const img = lb.querySelector('img'), cap = lb.querySelector('p');
      const show = n => {
        i = (n + shots.length) % shots.length;
        img.src = shots[i].src; img.alt = shots[i].alt;
        const fc = shots[i].closest('figure').querySelector('figcaption');
        cap.textContent = fc ? fc.textContent : shots[i].alt;
        lb.classList.add('open');
      };
      const close = () => lb.classList.remove('open');
      shots.forEach((s, n) => s.closest('button')?.addEventListener('click', () => show(n)));
      lb.querySelector('.lb-close').onclick = close;
      lb.querySelector('.lb-prev').onclick = () => show(i - 1);
      lb.querySelector('.lb-next').onclick = () => show(i + 1);
      lb.addEventListener('click', e => { if (e.target === lb) close(); });
      document.addEventListener('keydown', e => {
        if (!lb.classList.contains('open')) return;
        if (e.key === 'Escape') close();
        if (e.key === 'ArrowLeft') show(i - 1);
        if (e.key === 'ArrowRight') show(i + 1);
      });
    }

    // Reveal on scroll
    const els = document.querySelectorAll('.reveal');
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(entries => entries.forEach(e => {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      }), { rootMargin: '0px 0px -40px 0px' });
      els.forEach(el => io.observe(el));
    } else els.forEach(el => el.classList.add('in'));

    const y = document.querySelector('[data-year]');
    if (y) y.textContent = new Date().getFullYear();
  });
})();
