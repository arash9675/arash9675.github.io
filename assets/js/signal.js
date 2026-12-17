// "Signal from noise": scroll-reactive effects.
// 1. A field of dots behind the page. While a section with data-shape sits in the middle of the screen,
//    the dots pull into a small piece of data behaviour for that section (see GEN); between sections they scatter.
// 4. A thin progress line along the top.
// Everything is skipped for people who ask for reduced motion; the page reads the same without it.
(function () {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = t => t * t * (3 - 2 * t);

  document.addEventListener('DOMContentLoaded', () => {
    const line = document.querySelector('.scroll-line');

    function onScroll() {
      const vh = innerHeight, max = document.documentElement.scrollHeight - vh;
      if (line) line.style.transform = `scaleX(${max > 0 ? scrollY / max : 0})`;
    }
    addEventListener('scroll', onScroll, { passive: true });
    addEventListener('resize', onScroll);
    onScroll();
    // Story "Now": a picture and its project link light up together on hover or focus (style.css .pair-on)
    const pairEls = [...document.querySelectorAll('[data-pair]')];
    pairEls.forEach(el => {
      const set = on => pairEls.forEach(o => { if (o.dataset.pair === el.dataset.pair) o.classList.toggle('pair-on', on); });
      el.addEventListener('pointerenter', () => set(true)); el.addEventListener('pointerleave', () => set(false));
      el.addEventListener('focus', () => set(true)); el.addEventListener('blur', () => set(false));
    });
    if (calm) return;
    // Hovering a CV line, an Arash IRL entry or an Everything else row: nearby loose dots drift to its outline and light up
    let lure = null, lureA = 0;
    document.querySelectorAll('.cv-list > li, .outside-item, .ix-row').forEach(el => {
      const on = () => { lure = el; }, off = () => { if (lure === el) lure = null; };
      el.addEventListener('pointerenter', on); el.addEventListener('pointerleave', off);
      el.addEventListener('focusin', on); el.addEventListener('focusout', off);
    });
    let lureEl = null, lureR = null, lureRad = 240, lureLast = null, lureDX = 0, lureDY = 0, lure0 = null, lureOX = 0, lureOY = 0;

    // Story pictures fade in as their chapter scrolls in (style.css .js-art)
    const arts = document.querySelectorAll('.story-art');
    if (arts.length && 'IntersectionObserver' in window) {
      document.documentElement.classList.add('js-art');
      const io = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('in', e.isIntersecting)), { rootMargin: '0px 0px -12% 0px' });
      arts.forEach(a => io.observe(a));
    }

    // Dot field
    const sections = [...document.querySelectorAll('[data-shape]')];
    // text the dots should stay out of (inline-level boxes, so each line of text gets its own rectangle)
    const textEls = [...document.querySelectorAll('main p, main li, main dt, main dd, main h1, main h2, main h3, main summary, main figcaption, main .ix-title, main .ix-kind, main .ix-skills, main .ix-year, main .story-when, main .cv-when')]
      .filter(el => !el.closest('.game-embed'));
    const rng = document.createRange();
    if (!sections.length) return;
    const cv = document.createElement('canvas');
    cv.className = 'noise-field'; cv.setAttribute('aria-hidden', 'true');
    document.body.prepend(cv);
    const ctx = cv.getContext('2d');
    const quiet = [...document.querySelectorAll('[data-nodots]')]; let hushed = false;
    cv.style.transition = 'opacity .45s ease';
    const small = matchMedia('(max-width: 760px)').matches;
    const N = small ? 700 : 1600;
    const dots = Array.from({ length: N }, (_, i) => ({
      hx: Math.random(), hy: Math.random(), x: 0, y: 0, ph: Math.random() * 6.283,
      sp: 0.4 + Math.random() * 0.8, sig: i % 9 === 0
    }));
    // Each section's formation is a small piece of data behaviour, not a picture:
    // growth = players rising after small tweaks, globe = the forest dashboard's two countries on a sliced world disk,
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
      globe: () => {  // forest-map dashboard: the world as a sliced disk (same view as the story globe), Brazil and Uganda in signal
        // rows from globe.py's projection, rasterised: '.' sea, 'l' land, 'h' study country; 96 x 48 cells
        const G = ["                                      ..lllllll...........                                      ","                               lll..llll.......l..........lll.lll                               ","                           .lll......................l....l.lll.l.lll                           ","                       ..lllll......................ll.ll..llllllllllllll                       ","                    lllllll.l..........................lllllllllllllllllllll                    ","                 lllllllll................................lllllll.lllllllllllll                 ","               lllll..................................llllll....l.ll.llll....ll.l               ","             lllll....................................lllll............l..lllllll.l             ","           lllll........................................lllllllllll.........l.lllll.l           ","          llll........................................llllllllllllllll...ll.....llllll          ","        llll.........................................lllllllllllllllllllllllllllllllllll        ","       l..l.......................................llllllllllllllllllllllllllllllllllll.ll       ","      ...l.......................................llllllllllllllllllllllllllllllllll.llll.l      ","     ............................................lllllllllllllllllllllllllllllllllll.lllll.     ","    .....ll......................................llllllllllllllllllllllllllllllllllll.lllll.    ","   l............................................llllllllllllllllllllllllllllllllllllll..llll.   ","  llll...........................................llllllllllllllllllllllllllllllllllllll.lll...  ","  .lll.............................................lllllllllllllllllllllllllllllllllllllll....  "," ...l...llllllll.....................................lllllllllllllllllllllllllllllllllllllll... "," ....l.lllllllllll.....................................lll..ll.....lllllllllllllllllllllllll... "," ......llllllllhlllllh................................................llllllllllllllllllllll... ",".......llllllhhhlhhhhhh...............................................llllllllllllllhhlllll.....","......llllhhhhhhhhhhhhhhhhh...........................................lllllllllllllhhhllll......",".....llllllhhhhhhhhhhhhhhhhhhhhh.......................................llllllllllllllllll.......",".....llllhhhhhhhhhhhhhhhhhhhhhhhhh......................................llllllllllllllll........","......lllhhhhhhhhhhhhhhhhhhhhhhhhh......................................llllllllllllllll........",".......llhlhlhhhhhhhhhhhhhhhhhhh.........................................lllllllllllllll........"," ......llllllllhhhhhhhhhhhhhhhh.........................................llllllllllllllll....... "," .......lllllllllhhhhhhhhhhhhhhh.......................................lllllllllllllllll....... "," ..........llllllllhhhhhhhhhhhh........................................llllllllllllllll..ll.... ","  ..........lllllllhhhhhhhhhhhh........................................lllllllllllll....ll....  ","  ...........llllllllhhhhhhh............................................llllllllllll...ll.....  ","   ..........lllllllllhhhh.............................................llllllllllll....l.....   ","    ..........llllllllhhhh..............................................lllllllll...........    ","     .........llllllllhhhh..............................................lllllll............     ","      .........llllllllll...............................................lllll.............      ","       .........llllllll.................................................................       ","        .........llllll.................................................................        ","          ........llll................................................................          ","           .........lll..............................................................           ","             ........lll...........................................................             ","               .......ll....l....................................................               ","                 ........lll...................................................                 ","                    ........................................................                    ","                       ...........l......................................                       ","                           .......l...............................l..                           ","                               ......ll.........lllllllllllllllll                               ","                                      llllllllllllllllllll                                      "];
        const land = [], rim = [];
        G.forEach((row, j) => [...row].forEach((ch, i) => {
          if (ch === 'l' || ch === 'h') land.push([(i + .5) / 96, (j + .5) / 48, ch === 'h' ? 1 : 0]);
        }));
        const nr = Math.min(220, Math.max(0, N - land.length));
        for (let k = 0; k < nr; k++) { const a = k / nr * 6.283; rim.push([.5 + Math.cos(a) * .505, .5 + Math.sin(a) * .505, 0]); }
        // fewer dots than land cells (small screens): keep an even subset, every study-country cell first
        let use = land;
        if (land.length > N) { const hot = land.filter(p => p[2]), rest = land.filter(p => !p[2]), k = rest.length / (N - hot.length);
          use = hot.concat(Array.from({ length: N - hot.length }, (_, i) => rest[Math.floor(i * k)])); }
        const pts = use.concat(rim);
        return { ar: 1, under: true, pts: Array.from({ length: N }, (_, i) => i < pts.length ? pts[i] : [R(), R(), -1]) };
      },
      world: () => {  // homepage forest card: the whole world in horizontal slices across the page, Brazil and Uganda in signal
        // equirectangular, 75N to 56S, 150 x 40 cells: '.' sea, 'l' land, 'h' study country (scratchpad worlddots.py)
        const G = [".......................lllll..lllllllllllll........lllllllllllllll...............................ll.........lllllllllllllllll.lll....ll...............",".......lllllllll....llll..lllllll.lll..llllllll.....llllllllllllll.................lllll...............lllllllllllllllllllllllllllllllllllllll....l...","llll...llllllllllllllllllllllllllllllllll...llllll..lllllllll...................llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll","...ll..lllllllllllllllllllllllllllllll.lll...llll....lllll........ll..........llllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll",".....lllllllllllllllllllllllllllllll......lllll.l.......l....................llllll.llllllllllllllllllllllllllllllllllllllllllllllllllllllll..lllll...","........llll.......lllllllllllllllllll.....lllllll......................lll...llll.llllllllllllllllllllllllllllllllllllllllllllllllll.......llll......","...................llllllllllllllllllllll.llllllllll...................llll..llllllllllllllllllllllllllllllllllllllllllllllllllllllllll....lll........",".....................lllllllllllllllllllllllllllllll....................lllllllllllllllllllllllllllllllllllllllllllllllllllllllllllllll...............",".......................llllllllllllllllllllllllll..lll....................lllllllllllllllllllllllllllllllllllllllllllllllllllllllllll.l...............",".......................llllllllllllllllllllllllll.........................lllllllllllll....llll.llllllllllllllllllllllllllllllllllll..ll..............",".......................llllllllllllllllllllll..........................lllll..ll.lllllllllllllll.llllllllllllllllllllllllllllllll....ll...............","........................llllllllllllllllllll...........................llll....lll.ll.llllllllll.lllllllllllllllllllllllllllll.ll..lll................",".........................llllllllllllllllll.............................llllllll.........lllllllllllllllllllllllllllllllllllll...lll..................","..........................llllllllllllllll............................llllllllllllllllllllllllllllllllllllllllllllllllllllllll........................","...........................llllllll.....ll...........................lllllllllllllllllllllllllllllllllllllllllllllllllllllllll........................","............................lllllll.......l.........................lllllllllllllllllllllllllllllll....lllllllllllllllllllllll........................",".........l.....................llll..ll...ll.......................lllllllllllllllllllllllllllllllll....llllllll.lllllllll............................","................................lllllll...l..l......................lllllllllllllllllllllllllllllll......lllll....llllll.....l........................","....................................lllll..........................lllllllllllllllllllllllllllll..........lll......llllll....l........................",".......................................ll...lll.....................lllllllllllllllllllllllllllll.........lll.......lllll...llll......................",".........................................llllllllll..................lllllllllllllllllllllllllll............ll.....ll........lll......................","..........................................lllllllhllll.................ll....llllllllllllllllll...................lllll...lll.........................","..........................................lllhhhhhhhhhh.......................lllllllllhhhllll......................lll.lllll.lll.....................",".........................................lllllhhhhhhhhhhh.....................lllllllllllllll........................ll.llllll....l.l.................",".........................................lllhhhhhhhhhhhhhhhhh...................llllllllllll..........................ll....lll.....llll.lll..........","..........................................llhhhhhhhhhhhhhhhhh...................llllllllllll..............................llllll.....llll....ll.......","..........................................lllllhhhhhhhhhhhhh....................llllllllllll......................................ll..l...............","...........................................llllllhhhhhhhhhh.....................llllllllllll..ll...............................lllll..ll........l.....",".............................................llllllhhhhhhhh.....................lllllllllll..lll.............................lllllllllll..............",".............................................lllllhhhhhhhh......................llllllllll...lll...........................lllllllllllllll.....ll.....",".............................................lllllllhhhh.........................lllllllll...ll...........................lllllllllllllllll...........",".............................................llllllhhhh..........................llllllll.................................llllllllllllllllll..........",".............................................lllllllhh............................llllll...................................llllllllllllllll...........","............................................lllllllll..............................l.......................................ll......lllllll.........l..","............................................llllllll.................................................................................llll..........lll","............................................llll.......................................................................................ll.........lll.","............................................llll................................................................................................lll...","...........................................lllll......................................................................................................","...........................................llll.......................................................................................................","............................................llll......................................................................................................"];
        const land = [];
        G.forEach((row, j) => [...row].forEach((ch, i) => { if (ch !== '.') land.push([(i + .5) / 150, (j + .5) / 40, ch === 'h' ? 1 : 0]); }));
        let use = land;
        if (land.length > N) { const hot = land.filter(p => p[2]), rest = land.filter(p => !p[2]), k = rest.length / (N - hot.length);
          use = hot.concat(Array.from({ length: N - hot.length }, (_, i) => rest[Math.floor(i * k)])); }
        return { ar: 131 / 360, pts: Array.from({ length: N }, (_, i) => i < use.length ? use[i] : [R(), R(), -1]) };
      },
      timeline: () => {  // CV: one dotted bar per job or degree, placed by its dates; what is still running is in signal
        const now = new Date(), yNow = now.getFullYear() + now.getMonth() / 12;
        const when = t => { const m = t.match(/(\d{2}\/)?(\d{4})/); return m ? +m[2] + (m[1] ? (parseInt(m[1]) - 1) / 12 : 0) : null; };
        const rows = [...document.querySelectorAll('.cv-list > li')].map(li => {
          const tx = (li.querySelector('.cv-when') || {}).textContent || '', [a, b] = tx.split('–');
          const s0 = when(a || ''), open = /present|expected/i.test(b || ''), e0 = open ? yNow : when(b || '') ?? s0;
          return s0 ? [s0, Math.max(e0, s0 + 0.25), open, li.classList.contains('cv-edu')] : null;
        }).filter(Boolean);
        if (!rows.length) return { ar: 0.5, free: true, pts: Array.from({ length: N }, () => [R(), R(), -1]) };
        const y0 = Math.floor(Math.min(...rows.map(r => r[0]))), y1 = Math.ceil(yNow + 0.5), X = y => (y - y0) / (y1 - y0);
        const L = rows.length + 1, pts = [];
        rows.forEach((r, j) => { for (let x = X(r[0]); x <= X(r[1]); x += 0.006) pts.push([x, j / L, r[2] ? 1 : 0]); });
        for (let x = 0; x <= 1; x += 0.012) pts.push([x, 1, 0]);                        // the time axis
        for (let y = y0; y <= y1; y++) for (let k = 1; k <= 3; k++) pts.push([X(y), 1 - k * 0.025, 0]);  // a tick per year
        return { ar: 0.5, free: true, side: true, pts: Array.from({ length: N }, (_, i) => i < pts.length ? pts[i] : [R(), R(), -1]) };
      },
      // Project pages
      board: () => {  // Diplomatic Chess: the floating dots settle into the board under the looping mate (mate-loop.js)
        // each dark square is a small 3 x 3 patch of ordinary-sized dots
        const pts = [];
        for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) if ((r + c) % 2)
          for (let k = 0; k < 9; k++) pts.push([(c + 0.22 + (k % 3) * 0.28) / 8, (r + 0.22 + ((k / 3) | 0) * 0.28) / 8, 0]);
        return { ar: 1, pts: Array.from({ length: N }, (_, i) => i < pts.length ? pts[i] : [R(), R(), -1]) };
      },
      ticks: () => {  // TerminCheck: a check every 20 seconds, nothing, nothing ... then one slot opens
        const n = 40, hit = 29, per = Math.ceil(N / n);
        return { ar: 0.3, pts: Array.from({ length: N }, (_, i) => {
          const k = i % n, j = (i / n) | 0;
          if (k === hit) return [k / (n - 1), 1 - j / per, 1];
          return [k / (n - 1), 0.62 + (j / per) * 0.38, 0];
        }) };
      },
      funnel: () => {  // n8n: many job postings come in, the LLM scores them, a few matches come out
        return { ar: 0.42, pts: Array.from({ length: N }, (_, i) => {
          const x = R();
          if (x > 0.72 && i % 3) return [R() * 0.7, R(), 0];
          const w = 0.5 * (1 - ease(x)) + 0.03;
          return [x, 0.5 + gauss() * w * 0.45, x > 0.72 ? 1 : 0];
        }) };
      },
      suspect: () => {  // Murder in Shelter: players in a ring, one of them is the murderer
        const n = 12;
        return { sz: 9, ar: 1, pts: Array.from({ length: N }, (_, i) => {
          if (i >= n) return [R(), R(), -1];
          const a = i / n * 6.283 - 1.571;
          return [0.5 + Math.cos(a) * 0.45, 0.5 + Math.sin(a) * 0.45, i === 7 ? 1 : 0];
        }) };
      },
      descent: () => {  // Skydive VR: freefall, the canopy opens, a slow glide onto the target
        const alt = x => x < 0.35 ? x / 0.35 * 0.7 : 0.7 + (1 - Math.exp(-(x - 0.35) * 4)) * 0.27;
        return { ar: 0.45, pts: Array.from({ length: N }, (_, i) => {
          if (i % 10 === 0) { const a = R() * 6.283, r = Math.sqrt(R()) * 0.07; return [0.93 + Math.cos(a) * r * 0.5, 0.97 + Math.sin(a) * r * 0.25, 1]; }
          const x = R(); return [x * 0.93, alt(x) + gauss() * 0.008, x > 0.35 ? 1 : 0];
        }) };
      },
    };
    sections.forEach(s => s.classList.add('has-shape'));
    const shapes = {};
    [...new Set(sections.map(s => s.dataset.shape))].forEach(n => { if (GEN[n]) shapes[n] = GEN[n](); });

    let W = 0, H = 0, dpr = 1, dotRGB = '17,17,17', sigRGB = '255,90,31';
    const resize = () => {
      // measure the canvas as it is laid out (excludes a desktop scrollbar), so a dot drawn at x sits at x on screen
      const cr = cv.getBoundingClientRect();
      dpr = Math.min(devicePixelRatio || 1, 2); W = Math.round(cr.width) || innerWidth; H = Math.round(cr.height) || innerHeight;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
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
    if (window.ResizeObserver) new ResizeObserver(resize).observe(cv);  // e.g. a scrollbar appearing after load
    new MutationObserver(readColors).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', readColors);

    // Which shape is active, and how formed (0 = noise, 1 = shape)
    const active = () => {
      let best = null, bp = 0;
      const mid = H * 0.5;
      for (const s of sections) {
        const r = s.getBoundingClientRect();
        let p;
        if ('top' in s.dataset) p = r.top > H ? 0 : ease(clamp((r.bottom - H * 0.05) / (H * 0.3)));
        else {
          if (r.top > mid || r.bottom < mid) continue;
          // Forms quickly as the section reaches the middle, holds until 75% of the way through it, then dissolves.
          const prog = (mid - r.top) / r.height;
          p = ease(Math.min(clamp((mid - r.top) / (H * 0.18)), clamp((1 - prog) / 0.25)));
        }
        if (p > bp) { bp = p; best = s; }
      }
      return [best, bp];
    };

    const box = (s, sh) => {
      const lb = s.querySelector('.ml-board');
      if (lb) {  // dots fill the dark squares of the animated board
        const r = lb.getBoundingClientRect(), c = r.width / 8;
        return [r.left, r.top, r.width, r.height];
      }
      if ('top' in s.dataset) {
        // Project header: the formation sits in the free space right of the title and scrolls with it.
        const r = s.getBoundingClientRect(), fc = s.querySelector('.facts');
        const h1 = s.querySelector('h1').getBoundingClientRect(), ld = s.querySelector('.lead');
        const wrap = s.parentElement.getBoundingClientRect();
        const x0 = small ? wrap.left : Math.max(wrap.left + wrap.width * 0.6, ld ? ld.getBoundingClientRect().right + 40 : 0), x1 = wrap.right;
        // never on top of the text: start below the title when the title reaches into the free space
        let y0 = (!small && h1.right > x0 ? h1.bottom : r.top) + 24, y1 = (fc ? fc.getBoundingClientRect().top : r.bottom) - 24;
        if (small) { y0 = r.top + 8; y1 = s.firstElementChild.getBoundingClientRect().top - 16; }  // its own strip above the title
        let w = x1 - x0, h = Math.min(y1 - y0, w * sh.ar * (sh.sz ? 0.8 : 1));
        w = Math.min(w, h / sh.ar);
        return [x1 - w, y0 + (y1 - y0 - h) / 2, w, h];
      }
      if (sh.side && !small) {
        const col = s.querySelector('.cv-grid > div'), r = col.getBoundingClientRect(), sr = s.getBoundingClientRect();
        const y0 = Math.max(r.bottom + 40, sr.top + 220), w = r.width, h = Math.min(w * sh.ar, sr.bottom - y0 - 40);
        if (h > 80) return [r.left, y0, w, h];
      }
      // The globe is a picture, not a texture: on wide screens it sits whole in the free space under the screenshot.
      const md = sh.under && !small && s.querySelector('.case-media');
      if (md) {
        const m = md.getBoundingClientRect(), a = s.getBoundingClientRect();
        const y0 = m.bottom + 32, y1 = a.bottom, h = Math.min(y1 - y0, m.width * 0.6);
        if (h > 160) return [m.left + (m.width - h / sh.ar) / 2, y0 + (y1 - y0 - h) / 2, h / sh.ar, h];
      }
      // The shape fills most of the screen behind the content, faint enough that text stays readable.
      const bw = W * (small ? 0.94 : 0.86);
      const bh = Math.min(H * (sh.sz ? 0.5 : 0.8), bw * sh.ar);
      const w = bh / sh.ar;
      return [(W - w) / 2, (H - bh) / 2 + 24, w, bh];
    };

    // Fidget mode for sections marked data-play: hover pushes the dots aside, a click pops the nearest dot and sends a ripple
    // (pop) and sends a water-like ripple through its neighbours.
    const ptr = { x: -1e4, y: -1e4 }, ripples = [], pops = new Map();
    let playSec = null, playF = 0, playBox = null;
    const inBox = (x, y) => playBox && x > playBox[0] - 30 && x < playBox[0] + playBox[2] + 30 && y > playBox[1] - 30 && y < playBox[1] + playBox[3] + 30;
    if (document.querySelector('[data-play]')) document.documentElement.classList.add('js-play');
    addEventListener('pointermove', e => { ptr.x = e.clientX; ptr.y = e.clientY; }, { passive: true });
    document.addEventListener('pointerleave', () => { ptr.x = ptr.y = -1e4; });
    addEventListener('pointerdown', e => {
      if (!playSec || playF < 0.85 || !inBox(e.clientX, e.clientY) || e.target.closest('a, button, input, select, textarea')) return;
      ripples.push({ x: e.clientX, y: e.clientY, t0: t });
      if (ripples.length > 6) ripples.shift();
      let best = -1, bd = 26 * 26;  // the dot under the pointer pops
      const sh = shapes[playSec.dataset.shape];
      for (let i = 0; i < N; i++) {
        if (!sh.pts[i] || sh.pts[i][2] === -1) continue;
        const dx = dots[i].x - e.clientX, dy = dots[i].y - e.clientY, dd = dx * dx + dy * dy;
        if (dd < bd) { bd = dd; best = i; }
      }
      if (best >= 0) pops.set(best, t);
      // scatter: every formed dot gets a kick away from the click, then springs back home
      for (let i = 0; i < N; i++) {
        if (!sh.pts[i] || sh.pts[i][2] === -1) continue;
        const d = dots[i], dx = d.x - e.clientX, dy = d.y - e.clientY, dd = Math.hypot(dx, dy) || 1;
        const a = Math.atan2(dy, dx) + (Math.random() - 0.5) * 1.2, v = (420 + Math.random() * 520) * Math.exp(-dd / 520);
        d.vx = (d.vx || 0) + Math.cos(a) * v; d.vy = (d.vy || 0) + Math.sin(a) * v;
        d.hold = t + 0.45 + Math.random() * 0.2;  // drift out and hang for a moment before springing home
      }
    });

    let t = 0, last = performance.now(), visible = true;
    document.addEventListener('visibilitychange', () => { visible = !document.hidden; if (visible) { last = performance.now(); requestAnimationFrame(frame); } });
    function frame(now) {
      if (!visible) return;
      const dt = Math.min(50, now - last); last = now; t += dt / 1000;
      const [sec, p] = active();
      const sh = sec && shapes[sec.dataset.shape];
      const f = sh ? p : 0;
      const b = sh ? box(sec, sh) : null;
      const lock = !!(sec && sec.querySelector('.ml-board')) && f > 0.97;
      ctx.clearRect(0, 0, W, H);
      const play = !!(sh && 'play' in sec.dataset);
      playSec = play ? sec : null; playF = f; playBox = play ? b : null;
      if (play) sec.style.cursor = f > 0.85 && inBox(ptr.x, ptr.y) ? 'pointer' : '';
      while (ripples.length && t - ripples[0].t0 > 1.8) ripples.shift();
      const hush = quiet.some(q => { const r = q.getBoundingClientRect(); return r.top < H * 0.5 && r.bottom > H * 0.5; });
      if (hush !== hushed) { hushed = hush; cv.style.opacity = hush ? '0' : ''; }
      // Text on screen: dots that fall on a line of text are drawn much fainter, so the text stays readable.
      const boxes = [];
      for (const el of textEls) {
        const r = el.getBoundingClientRect();
        if (r.bottom < 0 || r.top > H || !r.width) continue;
        rng.selectNodeContents(el);
        for (const lr of rng.getClientRects()) if (lr.width > 2) boxes.push([lr.left - 3, lr.top - 2, lr.right + 3, lr.bottom + 2]);
      }
      if (lure) { lureEl = lure; lureRad = lure.classList.contains('ix-row') ? 460 : 240; }  // wide, short rows reach further
      lureA += ((lure ? 1 : 0) - lureA) * Math.min(1, dt / 220);
      if (lureEl && lureA > 0.01) {
        const r = lureEl.getBoundingClientRect(); lureR = [r.left - 14, r.top - 10, r.right + 14, r.bottom + 10];
        // how far the entry moved since the last frame (scrolling), so the dots holding on to it move with it
        lureDX = lureLast && lureLast[0] === lureEl ? r.left - lureLast[1] : 0; lureDY = lureLast && lureLast[0] === lureEl ? r.top - lureLast[2] : 0;
        lureLast = [lureEl, r.left, r.top];
        // where the entry was when it was picked: dots choose it from there, so the same group stays with it as it scrolls
        if (!lure0 || lure0[0] !== lureEl) lure0 = [lureEl, r.left, r.top];
        lureOX = r.left - lure0[1]; lureOY = r.top - lure0[2];
      } else { lureR = null; lureLast = lure0 = null; lureDX = lureDY = lureOX = lureOY = 0; }
      const k = 1 - Math.pow(0.001, dt / 1000);  // frame-rate independent easing towards the target
      const baseA = small ? 0.4 : 0.45;  // loose floating dots: visible, but text keeps a paper halo (see style.css)
      for (let i = 0; i < N; i++) {
        const d = dots[i];
        const q = sh ? sh.pts[i] : null, used = q && q[2] !== -1, roam = sh && sh.free && !used ? 1 : 1 - f;
        const jx = Math.sin(t * d.sp + d.ph) * 14 * roam, jy = Math.cos(t * d.sp * 0.8 + d.ph) * 14 * roam;
        let tx = d.hx * W + jx, ty = d.hy * H + jy, lit = 0;
        if (lureR && !used) {
          // nearest point on the entry's outline (dots inside are pushed out to the closest edge)
          const ex = tx + lureOX, ey = ty + lureOY;  // the dot's home, carried along by however far the entry has scrolled
          let cx = Math.min(Math.max(ex, lureR[0]), lureR[2]), cy = Math.min(Math.max(ey, lureR[1]), lureR[3]);
          if (cx === ex && cy === ey) {
            const e = [ex - lureR[0], lureR[2] - ex, ey - lureR[1], lureR[3] - ey], m = Math.min(...e);
            if (m === e[0]) cx = lureR[0]; else if (m === e[1]) cx = lureR[2]; else if (m === e[2]) cy = lureR[1]; else cy = lureR[3];
          }
          const dd = Math.hypot(cx - ex, cy - ey);
          if (dd < lureRad) { const w = (1 - dd / lureRad) ** (lureRad > 300 ? 1.4 : 2) * lureA; tx += (cx - tx) * w; ty += (cy - ty) * w; lit = w; }
        }
        if (used) {
          tx += (b[0] + q[0] * b[2] - tx) * f;
          ty += (b[1] + q[1] * b[3] - ty) * f;
        }
        // once a board is fully formed it is locked to its squares, so it never trails behind while the page scrolls
        if (lit) { const c = Math.min(1, lit * 4); d.x += lureDX * c; d.y += lureDY * c; }  // gathered dots ride along with the entry
        if (lock && used) { d.x = tx; d.y = ty; } else { d.x += (tx - d.x) * k; d.y += (ty - d.y) * k; }
        let sig = (f > 0.5 && q && (used || !sh.free) ? q[2] === 1 : d.sig) || lit > 0.35;
        let ox = 0, oy = 0, grow = 0, glow = 0;
        if (play && used) {
          // flow: a slow travelling wave keeps the formed shape breathing
          ox += Math.sin(t * 1.1 + d.y * 0.018 + d.ph) * 3.2; oy += Math.cos(t * 0.9 + d.x * 0.016 + d.ph) * 3.2;
          // scatter spring (underdamped, so dots overshoot a little as they settle back); no pull while the dot hangs after a click
          const ddt = dt / 1000;
          d.sx = d.sx || 0; d.sy = d.sy || 0; d.vx = d.vx || 0; d.vy = d.vy || 0;
          const held = d.hold && t < d.hold, kS = held ? 0 : 38, kD = held ? 4.2 : 5.5;
          d.vx += (-d.sx * kS - d.vx * kD) * ddt; d.vy += (-d.sy * kS - d.vy * kD) * ddt;
          d.sx += d.vx * ddt; d.sy += d.vy * ddt;
          ox += d.sx; oy += d.sy;
          const sp = Math.min(1, Math.hypot(d.vx, d.vy) / 600); grow += sp * 1.2; glow += sp * 0.6;
          const px = d.x - ptr.x, py = d.y - ptr.y, pd = Math.hypot(px, py) || 1;
          if (pd < 90) { const u = 1 - pd / 90, push = u * u * 18; ox += px / pd * push; oy += py / pd * push; grow += u * 1.4; glow += u * 0.5; }
          for (const r of ripples) {
            const age = t - r.t0, rx = d.x - r.x, ry = d.y - r.y, rd = Math.hypot(rx, ry) || 1;
            const front = age * 420, w = Math.exp(-(((rd - front) / 18) ** 2)) * Math.exp(-age * 1.8);
            if (w > 0.01) { ox += rx / rd * w * 10; oy += ry / rd * w * 10; grow += w * 2.6; glow += w; }
          }
          const p0 = pops.get(i);
          if (p0 !== undefined) { const a = t - p0; if (a > 0.9) pops.delete(i); else { grow += 7 * Math.exp(-a * 6) * (1 + Math.sin(a * 28) * 0.25); glow += 1 - a; } }
          ox *= f; oy *= f; grow *= f; glow = Math.min(1, glow * f);
        }
        let fade = q && !used && !sh.free ? 1 - 0.8 * f : 1;
        for (const bx of boxes) if (d.x > bx[0] && d.x < bx[2] && d.y > bx[1] && d.y < bx[3]) { fade *= 0.15; break; }
        // Floating dots and formed patterns both stand out from the page; formed ones a bit more.
        const on = used ? f : 0, big = used && sh.sz && !('top' in sec.dataset);
        if (glow) fade = Math.min(1, fade + glow * 0.8);  // stirred dots surface above text fades
        if (sig) ctx.fillStyle = `rgba(${sigRGB},${(big ? 0.55 : 0.6 + 0.4 * f) * fade})`;
        else ctx.fillStyle = `rgba(${dotRGB},${Math.min(1, (baseA * 0.6 + (0.78 - baseA * 0.6) * on) * fade + glow * 0.2)})`;
        const s = ((used && sh.sz) ? 1.8 + (sh.sz - 1.8) * f : (sig ? 2.4 : 1.8) + (used ? 0.4 * f : 0)) + grow;
        ctx.fillRect(d.x + ox - s / 2, d.y + oy - s / 2, s, s);
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  });
})();
