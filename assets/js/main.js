// Theme toggle, mobile menu, lightbox, hero data demo, project preview panel, reveal-on-scroll.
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


    // Hero demo: messy cells are fixed one by one, the duplicate row drops out, then the table turns into the chart.
    const demo = document.querySelector('[data-demo]');
    if (demo) {
      const cells = [...demo.querySelectorAll('td[data-clean]')];
      cells.forEach(td => { td.dataset.raw = td.textContent; });
      const dup = demo.querySelector('[data-drop]');
      const state = demo.querySelector('.demo-state');
      let timers = [];
      const later = (fn, ms) => timers.push(setTimeout(fn, ms));
      const finish = () => {
        cells.forEach(td => { td.textContent = td.dataset.clean; td.classList.add('fix'); });
        if (dup) dup.classList.add('gone');
        demo.classList.add('charted'); state.textContent = 'chart';
      };
      const play = () => {
        timers.forEach(clearTimeout); timers = [];
        demo.classList.add('armed'); demo.classList.remove('charted');
        cells.forEach(td => { td.textContent = td.dataset.raw; td.classList.remove('fix'); });
        if (dup) dup.classList.remove('gone');
        state.textContent = 'raw';
        let t = 900;
        later(() => { state.textContent = 'cleaning'; }, t);
        cells.forEach((td, i) => later(() => { td.textContent = td.dataset.clean; td.classList.add('fix'); }, t + i * 120));
        t += cells.length * 120 + 200;
        if (dup) later(() => dup.classList.add('gone'), t);
        later(() => { state.textContent = 'clean'; }, t + 400);
        later(() => { demo.classList.add('charted'); state.textContent = 'chart'; }, t + 1500);
      };
      const btn = demo.querySelector('.demo-replay');
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
        demo.classList.add('armed'); finish();
        btn.addEventListener('click', finish);
      } else {
        play();
        btn.addEventListener('click', play);
      }
    }

    // Project index: hovering or focusing a row shows its picture in the fixed preview frame beside the list.
    const pv = document.querySelector('.ix-preview');
    if (pv) {
      const img = pv.querySelector('img'), cap = pv.querySelector('figcaption');
      let want = img.getAttribute('src');
      const show = r => {
        if (!r.dataset.img || r.dataset.img === want) return;
        want = r.dataset.img;
        document.querySelectorAll('.ix-row.on').forEach(x => x.classList.remove('on'));
        r.classList.add('on');
        img.classList.add('swap');
        const next = new Image();
        next.onload = () => { if (want !== r.dataset.img) return; img.src = want; cap.textContent = r.querySelector('.ix-title').textContent; img.classList.remove('swap'); };
        next.src = r.dataset.img;
      };
      document.querySelectorAll('.ix-row[data-img]').forEach((r, n) => {
        if (n === 0) r.classList.add('on');
        r.addEventListener('mouseenter', () => show(r));
        r.addEventListener('focus', () => show(r));
      });
    }

    // Intro animations: sections and their children rise in as they scroll into view, siblings staggered.
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!calm && 'IntersectionObserver' in window) {
      root.classList.add('anim');
      const name = document.querySelector('.hero-name');
      if (name) name.querySelectorAll('span').forEach(s => { s.innerHTML = '<i>' + s.innerHTML + '</i>'; });
      const groups = ['.hero-copy > *', '.demo', '.story > li', '.work-h', '.case', '.ix-h', '.ix > li',
        '.outside-poster', '.outside h2', '.outside-item', '.cv-grid h2', '.cv-list > li', '.skill-lines > div',
        '.contact .wrap > *', '.crumbs', '.p-hero > *', '.facts > div',
        '.video', '.p-main > h2, .p-main > p, .p-main > ul, .p-main > div, .p-main > figure', '.shot', '.p-side > *', '.next-prev'];
      const io = new IntersectionObserver(entries => entries.forEach(e => {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      }), { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
      groups.forEach(sel => document.querySelectorAll(sel).forEach(el => {
        if (el.classList.contains('rv')) return;
        const sibs = [...el.parentElement.children].filter(c => c.matches(sel));
        el.style.setProperty('--d', (Math.min(sibs.indexOf(el), 5) * 0.05).toFixed(2) + 's');
        el.classList.add('rv');
        io.observe(el);
      }));
    }

    const y = document.querySelector('[data-year]');
    if (y) y.textContent = new Date().getFullYear();
  });
})();
