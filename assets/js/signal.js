// "Signal from noise": scroll-reactive effects.
// 1. A field of dots behind the page. While a section with data-shape sits in the middle of the screen,
//    the dots pull into a small piece of data behaviour for that section (see GEN); between sections they scatter.
// 2. Numbers with data-count follow scroll position (they count down again if you scroll back).
// 3. Section headings unscramble the first time they come into view.
// 4. A thin progress line along the top.
// Everything is skipped for people who ask for reduced motion; the page reads the same without it.
(function () {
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
    // Each section's formation is a small piece of data behaviour, not a picture:
    // growth = players rising after small tweaks, clusters = k-means groups in the forest polygons,
    // review = 80% of answers auto-accepted and 20% sent to a human, forecast = a series with its prediction band,
    // crowd = 140 people at the game jam, histogram = a distribution settling into shape.
    // Each returns, per dot, [x, y, kind] in a 0..1 box; kind 0 = grey, 1 = signal, -1 = not used (fades out).
    const R = Math.random, gauss = () => { let u = 0, v = 0; while (!u) u = R(); while (!v) v = R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.283 * v); };
    const GEN = {
      growth: () => {  // area under a rising curve; the dots on the edge are the signal
        const curve = x => 0.92 - 0.8 / (1 + Math.exp(-9 * (x - 0.55))) - 0.06 * x;
        return { ar: 0.5, pts: Array.from({ length: N }, (_, i) => {
          const x = R(), top = curve(x);
          if (i % 4 === 0) return [x, top + gauss() * 0.006, 1];
          return [x, top + R() * (0.96 - top), 0];
        }) };
      },
      clusters: () => {  // four groups, the smallest one (the cleared forest) in signal
        const C = [[.2, .35, .09, 0], [.55, .25, .07, 0], [.42, .7, .1, 0], [.82, .62, .05, 1]];
        return { ar: 0.6, pts: Array.from({ length: N }, (_, i) => {
          const c = C[i % 7 === 0 ? 3 : i % 3]; return [c[0] + gauss() * c[2], c[1] + gauss() * c[2] * 0.9, c[3]];
        }) };
      },
      review: () => {  // a grid of answers: 80% accepted (grey), 20% to review (signal), with a gap between
        const cols = Math.round(Math.sqrt(N / 0.35)), rows = Math.ceil(N / cols), cut = Math.round(cols * 0.8);
        return { ar: 0.35, pts: Array.from({ length: N }, (_, i) => {
          const cx = i % cols, cy = (i / cols) | 0; const gap = cx >= cut ? 0.03 : 0;
          return [cx / cols * 0.97 + gap, cy / rows, cx >= cut ? 1 : 0];
        }) };
      },
      forecast: () => {  // a noisy series, then the forecast and its widening band in signal
        const y = x => 0.55 - 0.18 * Math.sin(x * 9) - 0.12 * x + 0.05 * Math.sin(x * 31);
        return { ar: 0.4, pts: Array.from({ length: N }, () => {
          const x = R();
          if (x < 0.78) return [x, y(x) + gauss() * 0.02, 0];
          const w = (x - 0.78) * 0.9; return [x, y(x) + gauss() * w * 0.5, 1];
        }) };
      },
      crowd: () => {  // exactly 140 people, one dot each
        return { sz: 7, ar: 10 / 14 * 0.9, pts: Array.from({ length: N }, (_, i) => {
          if (i >= 140) return [R(), R(), -1];
          return [(i % 14) / 13, ((i / 14) | 0) / 9, 1];
        }) };
      },
      histogram: () => {  // stacked dots settling into a distribution, the middle bins in signal
        const bins = 28, mid = (bins - 1) / 2;
        const bin = Array.from({ length: N }, () => Math.max(0, Math.min(bins - 1, Math.round((gauss() * 0.16 + 0.5) * (bins - 1)))));
        const cnt = new Array(bins).fill(0); bin.forEach(b => cnt[b]++);
        const top = Math.max(...cnt), h = new Array(bins).fill(0);
        return { ar: 0.45, pts: bin.map(b => [b / (bins - 1), 1 - (h[b]++) / top, Math.abs(b - mid) < 2 ? 1 : 0]) };
      },
    };
    const shapes = {};
    [...new Set(sections.map(s => s.dataset.shape))].forEach(n => { if (GEN[n]) shapes[n] = GEN[n](); });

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
      const bh = Math.min(H * (sh.sz ? 0.5 : 0.8), bw * sh.ar);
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
        const q = sh ? sh.pts[i] : null, used = q && q[2] !== -1;
        if (used) {
          tx += (b[0] + q[0] * b[2] - tx) * f;
          ty += (b[1] + q[1] * b[3] - ty) * f;
        }
        d.x += (tx - d.x) * k; d.y += (ty - d.y) * k;
        const sig = f > 0.5 && q ? q[2] === 1 : d.sig;
        const fade = q && !used ? 1 - 0.8 * f : 1;
        if (sig) ctx.fillStyle = `rgba(${sigRGB},${(used && sh.sz ? 0.3 + 0.12 * f : 0.35 + 0.55 * f) * fade})`;
        else ctx.fillStyle = `rgba(${dotRGB},${baseA * (0.6 + 0.9 * (used ? f : 0)) * fade})`;
        const s = (used && sh.sz) ? 1.8 + (sh.sz - 1.8) * f : sig ? 2.4 : 1.8;
        ctx.fillRect(d.x, d.y, s, s);
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  });
})();
