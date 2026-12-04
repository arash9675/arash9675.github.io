// "Signal from noise": scroll-reactive effects.
// 1. A field of dots behind the page. While a section with data-shape sits in the middle of the screen,
//    the dots pull into that section's shape (sampled from assets/img/bg/<shape>.svg); between sections they scatter.
// 2. Numbers with data-count follow scroll position (they count down again if you scroll back).
// 3. Section headings unscramble the first time they come into view.
// 4. A thin progress line along the top.
// Everything is skipped for people who ask for reduced motion; the page reads the same without it.
(function () {
  const BG = new URL('../img/bg/', document.currentScript.src).href;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = t => t * t * (3 - 2 * t);

  document.addEventListener('DOMContentLoaded', () => {
    const line = document.querySelector('.scroll-line');
    const counters = [...document.querySelectorAll('[data-count]')];
    counters.forEach(el => { el.dataset.final = el.textContent; });

    function onScroll() {
      const vh = innerHeight, max = document.documentElement.scrollHeight - vh;
      if (line) line.style.transform = `scaleX(${max > 0 ? scrollY / max : 0})`;
      if (calm) return;
      counters.forEach(el => {
        const r = el.getBoundingClientRect();
        const p = ease(clamp((vh - r.top) / (vh * 0.55)));
        const v = parseFloat(el.dataset.count) * p, dec = parseInt(el.dataset.dec || '0', 10);
        el.textContent = p >= 1 ? el.dataset.final : v.toFixed(dec);
      });
    }
    addEventListener('scroll', onScroll, { passive: true });
    addEventListener('resize', onScroll);
    onScroll();
    if (calm) return;

    // Headings: scramble -> word, once, when they enter the view.
    const glyphs = '01#%&*+=<>/\\[]{}?';
    const heads = document.querySelectorAll('.story-grid > h2, .work-h, .ix-h, .outside h2, .cv-grid h2, .contact h2');
    const decode = el => {
      const final = el.textContent; const t0 = performance.now(), dur = 650 + final.length * 12;
      el.setAttribute('aria-label', final);
      const step = now => {
        const k = clamp((now - t0) / dur);
        let out = '';
        for (let i = 0; i < final.length; i++) {
          const c = final[i];
          out += (c === ' ' || i / final.length < k) ? c : glyphs[(Math.random() * glyphs.length) | 0];
        }
        el.textContent = out;
        if (k < 1) requestAnimationFrame(step); else el.textContent = final;
      };
      requestAnimationFrame(step);
    };
    const hio = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { decode(e.target); hio.unobserve(e.target); }
    }), { threshold: 0.6 });
    heads.forEach(h => { h.dataset.decode = ''; hio.observe(h); });

    // Dot field
    const sections = [...document.querySelectorAll('[data-shape]')];
    if (!sections.length) return;
    const cv = document.createElement('canvas');
    cv.className = 'noise-field'; cv.setAttribute('aria-hidden', 'true');
    document.body.prepend(cv);
    const ctx = cv.getContext('2d');
    const small = matchMedia('(max-width: 760px)').matches;
    const N = small ? 700 : 1600;
    const dots = Array.from({ length: N }, (_, i) => ({
      hx: Math.random(), hy: Math.random(), x: 0, y: 0, ph: Math.random() * 6.283,
      sp: 0.4 + Math.random() * 0.8, sig: i % 9 === 0
    }));
    const shapes = {};
    const sample = name => new Promise(res => {
      if (name === 'noise' || shapes[name]) return res();
      const img = new Image();
      img.onload = () => {
        const w = 360, h = Math.max(1, Math.round(w * (img.naturalHeight || 1) / (img.naturalWidth || 1)));
        const off = document.createElement('canvas'); off.width = w; off.height = h;
        const o = off.getContext('2d'); o.drawImage(img, 0, 0, w, h);
        const data = o.getImageData(0, 0, w, h).data, pts = [];
        for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) if (data[(y * w + x) * 4 + 3] > 60) pts.push([x / w, y / h]);
        if (pts.length) {
          const out = [];
          for (let i = 0; i < N; i++) {
            const p = pts[(Math.random() * pts.length) | 0];
            out.push([p[0] + (Math.random() - .5) * .006, p[1] + (Math.random() - .5) * .006]);
          }
          shapes[name] = { pts: out, ar: h / w };
        }
        res();
      };
      img.onerror = () => res();
      img.src = BG + name + '.svg';
    });
    [...new Set(sections.map(s => s.dataset.shape))].forEach(sample);

    let W = 0, H = 0, dpr = 1, dotRGB = '17,17,17', sigRGB = '255,90,31';
    const resize = () => {
      dpr = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      dots.forEach(d => { if (!d.x) { d.x = d.hx * W; d.y = d.hy * H; } });
    };
    const readColors = () => {
      const cs = getComputedStyle(document.documentElement);
      dotRGB = (cs.getPropertyValue('--dot') || '17,17,17').trim();
      const sg = cs.getPropertyValue('--signal').trim();
      const m = sg.match(/^#([0-9a-f]{6})$/i);
      if (m) sigRGB = [0, 2, 4].map(i => parseInt(m[1].slice(i, i + 2), 16)).join(',');
    };
    resize(); readColors();
    addEventListener('resize', resize);
    new MutationObserver(readColors).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', readColors);

    // Which shape is active, and how formed (0 = noise, 1 = shape)
    const active = () => {
      let best = null, bp = 0;
      const mid = H * 0.5;
      for (const s of sections) {
        const r = s.getBoundingClientRect();
        if (r.top > mid || r.bottom < mid) continue;
        const into = Math.min(mid - r.top, r.bottom - mid);
        const p = ease(clamp(into / (H * 0.32)));
        if (p > bp) { bp = p; best = s; }
      }
      return [best, bp];
    };

    const box = (s, sh) => {
      // The shape fills most of the screen behind the content, faint enough that text stays readable.
      const bw = W * (small ? 0.94 : 0.86);
      const bh = Math.min(H * 0.8, bw * sh.ar);
      const w = bh / sh.ar;
      return [(W - w) / 2, (H - bh) / 2 + 24, w, bh];
    };

    let t = 0, last = performance.now(), visible = true;
    document.addEventListener('visibilitychange', () => { visible = !document.hidden; if (visible) { last = performance.now(); requestAnimationFrame(frame); } });
    function frame(now) {
      if (!visible) return;
      const dt = Math.min(50, now - last); last = now; t += dt / 1000;
      const [sec, p] = active();
      const sh = sec && shapes[sec.dataset.shape];
      const f = sh ? p : 0;
      const b = sh ? box(sec, sh) : null;
      ctx.clearRect(0, 0, W, H);
      const k = 1 - Math.pow(0.001, dt / 1000);  // frame-rate independent easing towards the target
      const baseA = small ? 0.22 : 0.3;
      for (let i = 0; i < N; i++) {
        const d = dots[i];
        const jx = Math.sin(t * d.sp + d.ph) * 14 * (1 - f), jy = Math.cos(t * d.sp * 0.8 + d.ph) * 14 * (1 - f);
        let tx = d.hx * W + jx, ty = d.hy * H + jy;
        if (sh) {
          const q = sh.pts[i];
          tx += (b[0] + q[0] * b[2] - tx) * f;
          ty += (b[1] + q[1] * b[3] - ty) * f;
        }
        d.x += (tx - d.x) * k; d.y += (ty - d.y) * k;
        if (d.sig) ctx.fillStyle = `rgba(${sigRGB},${0.3 + 0.4 * f})`;
        else ctx.fillStyle = `rgba(${dotRGB},${baseA * (0.6 + 0.9 * f)})`;
        const s = d.sig ? 2.4 : 1.8;
        ctx.fillRect(d.x, d.y, s, s);
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  });
})();
