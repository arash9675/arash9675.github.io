// The "How I got into data" pictures come alive. Each picture is a static SVG of square dots (assets/img/story/make_dots.py);
// here its dots are read back from the SVG, the SVG's own dots are hidden, and a canvas laid over it draws them in motion.
// Text and lines stay in the SVG. With reduced motion, or if anything fails, the static SVG is what people see.
(() => {
  if (!window.matchMedia || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const inOut = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
  const out3 = t => 1 - (1 - t) ** 3;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const seg = (t, a, b) => clamp((t - a) / (b - a), 0, 1);

  function readDots(svg) {
    const dots = [];
    svg.querySelectorAll('path[class^="sd-"]').forEach(p => {
      const tone = p.getAttribute('class').slice(3), role = p.dataset.r || '', re = /M(-?[\d.]+) (-?[\d.]+)h(-?[\d.]+)/g;
      const d = p.getAttribute('d'); let m;
      while ((m = re.exec(d))) { const s = +m[3]; dots.push({ x: +m[1] + s / 2, y: +m[2] + s / 2, s, tone, role, ox: 0, oy: 0, vx: 0, vy: 0, hold: 0 }); }
    });
    return dots;
  }
  // Dots of one role, in drawing order, split into lines wherever two neighbours are far apart.
  function lines(dots, role) {
    const out = []; let cur = null, prev = null;
    for (const d of dots) {
      if (d.role !== role) continue;
      if (!prev || Math.hypot(d.x - prev.x, d.y - prev.y) > 14) out.push(cur = []);
      cur.push(d); prev = d;
    }
    return out;
  }
  function along(line, u) {  // a point a share u of the way along a polyline
    const i = clamp(u * (line.length - 1), 0, line.length - 1), a = Math.floor(i), b = Math.min(line.length - 1, a + 1), f = i - a;
    return [line[a].x + (line[b].x - line[a].x) * f, line[a].y + (line[b].y - line[a].y) * f];
  }

  const scenes = {
    // The chart plays date by date: players per day grow after each change ships, and the change's mark appears as the
    // playhead reaches it. Click: the dots near the pointer burst apart, hang for a moment, then spring home.
    'sa-games'(api) {
      const { dots, svg } = api;
      const X0 = 8, X1 = 312, Y0 = 30, H = 160;  // plot box as in make_dots.py
      const tops = dots.filter(d => d.role === 'top').sort((a, b) => a.x - b.x);
      const marks = [...svg.querySelectorAll('text[data-x]')];
      const PLAY = 8, HOLD = 3.2, FADE = .6, CYC = PLAY + HOLD + FADE;
      const fmt = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' });
      const burst = (px, py, t) => {
        for (const d of dots) {
          const dx = d.x - px, dy = d.y - py, dd = Math.hypot(dx, dy) || 1;
          if (dd > 90) continue;
          const a = Math.atan2(dy, dx) + (Math.random() - .5) * 1.4, v = (120 + Math.random() * 160) * (1 - dd / 90) + 30;
          d.vx += Math.cos(a) * v; d.vy += Math.sin(a) * v; d.hold = t + .55 + Math.random() * .2;
        }
      };
      api.svg.style.cursor = 'pointer';
      api.svg.addEventListener('click', e => { const [x, y] = api.toBox(e.clientX, e.clientY); burst(x, y, api.time()); });
      let hinted = false;
      return (c, t, dt) => {
        const a = t % CYC, u = Math.min(1, a / PLAY), hx = X0 + u * (X1 - X0);
        const alpha = a > PLAY + HOLD ? 1 - (a - PLAY - HOLD) / FADE : 1;
        if (!hinted && t > PLAY + .5) { hinted = true; burst(250, 110, t); }  // one burst on first view shows it can be clicked
        for (const m of marks) m.style.opacity = hx >= +m.dataset.x ? alpha : 0;
        c.globalAlpha = alpha;
        for (const d of dots) {
          if (d.vx || d.vy || d.ox || d.oy) {
            const springs = t >= d.hold;
            d.vx += ((springs ? -d.ox * 30 : 0) - d.vx * (springs ? 6 : 3.2)) * dt;
            d.vy += ((springs ? -d.oy * 30 : 0) - d.vy * (springs ? 6 : 3.2)) * dt;
            d.ox += d.vx * dt; d.oy += d.vy * dt;
            if (springs && Math.abs(d.ox) + Math.abs(d.oy) < .02 && Math.abs(d.vx) + Math.abs(d.vy) < .5) d.ox = d.oy = d.vx = d.vy = 0;
          }
          if (d.x > hx + 1) continue;  // not played yet
          const grow = Math.min(1.4, Math.hypot(d.vx, d.vy) / 120);
          api.dot(d.x + d.ox, d.y + d.oy, d.s + grow, d.tone);
        }
        // the playhead: today's dot, the date and that day's players
        let head = tops[0];
        for (const d of tops) if (d.x <= hx + 1) head = d;
        api.dot(head.x + head.ox, head.y + head.oy, 4.6, 'h');
        const day = new Date(2025, 0, 1 + Math.round(u * 180)), n = Math.round((Y0 + H - head.y) / H * 400) * 10;
        c.font = '500 10px ' + api.font; c.fillStyle = api.ink2(); c.textAlign = 'right'; c.textBaseline = 'alphabetic';
        c.fillText(fmt.format(day) + '  ·  ' + n.toLocaleString('en') + ' players', X1, 14);
        c.globalAlpha = 1;
      };
    },

    // Now and then a dot swells into a label with something the courses taught, then shrinks back.
    'sa-study'(api) {
      const { dots, ctx } = api;
      // cluster centres as in make_dots.py (AREAS): data analysis, intelligent systems, security and human–AI interaction
      const C = { D: [72, 92], I: [250, 96], S: [162, 200] };
      const words = [
        ['D', 'SVD'], ['D', 'PCA'], ['D', 'Bayesian inference'], ['D', 'hypothesis tests'], ['D', 'hidden Markov models'],
        ['D', 'high-dimensional data'], ['D', 'spatio-temporal models'], ['D', 'data mining'],
        ['I', 'reinforcement learning'], ['I', 'MDPs'], ['I', 'imitation learning'], ['I', 'AI alignment'], ['I', 'AI safety'],
        ['S', 'threat modeling'], ['S', 'secure coding'], ['S', 'cache attacks'], ['S', 'Spectre'], ['S', 'user studies'],
        ['S', 'supply-chain attacks'], ['S', 'adversarial ML'],
      ];
      const pools = {};
      for (const k in C) {
        pools[k] = dots.filter(d => (k === 'S' ? d.tone === 'h' : d.tone === 'k') && Math.hypot(d.x - C[k][0], d.y - C[k][1]) < 34);
      }
      const order = words.map((w, i) => [Math.random(), i]).sort((a, b) => a[0] - b[0]).map(x => words[x[1]]);
      let next = .8, n = 0;
      const live = [];
      return (c, t) => {
        if (t > next) {
          const [k, word] = order[n++ % order.length], pool = pools[k];
          if (pool.length) live.push({ d: pool[Math.floor(Math.random() * pool.length)], word, t0: t });
          next = t + 1.25;
        }
        while (live.length && t - live[0].t0 > 2.6) live.shift();
        const busy = new Set(live.map(b => b.d));
        for (const d of dots) if (!busy.has(d)) api.dot(d.x, d.y, d.s, d.tone);
        c.font = '600 9.5px ' + api.font;
        for (const b of live) {
          const a = t - b.t0, g = a < .35 ? out3(a / .35) : a > 2.25 ? 1 - inOut((a - 2.25) / .35) : 1;
          const tw = c.measureText(b.word).width, W = b.d.s + (tw + 10 - b.d.s) * g, H = b.d.s + (15 - b.d.s) * g;
          const x = clamp(b.d.x, W / 2 + 1, api.w - W / 2 - 1), y = b.d.y;
          c.fillStyle = api.color(b.d.tone);
          c.beginPath(); c.roundRect(x - W / 2, y - H / 2, W, H, 2 * g); c.fill();
          if (g > .6) {
            c.globalAlpha = (g - .6) / .4; c.fillStyle = api.paper(); c.textAlign = 'center'; c.textBaseline = 'middle';
            c.fillText(b.word, x, y + .5); c.globalAlpha = 1;
          }
        }
      };
    },

    // European branch data runs into Snowflake; Snowpark streams it into new tables and views on the same server. As they
    // fill, the KPI dashboard below draws source against migrated, and the gaps light up orange.
    'sa-bi'(api) {
      const { dots } = api;
      const ins = lines(dots, 'in'), outs = lines(dots, 'out'), kpis = lines(dots, 'kpi');
      const cells = dots.filter(d => d.role === 'cell');
      // each outgoing line fills the table nearest its end, row by row
      const ends = outs.map(l => l[l.length - 1]);
      const targets = ends.map(() => []);
      for (const c of cells) {
        let best = 0;
        ends.forEach((e, i) => { if (Math.abs(c.y - e.y) < Math.abs(c.y - ends[best].y)) best = i; });
        targets[best].push(c);
      }
      targets.forEach(ts => ts.sort((a, b) => a.y - b.y || a.x - b.x));
      const bars = dots.filter(d => d.role === 'bar' || d.role === 'gap');
      const bx0 = Math.min(...bars.map(d => d.x)), bx1 = Math.max(...bars.map(d => d.x));
      const lit = new Set(), parts = [];
      let spawnIn = 0, spawnOut = .9, spawnK = 1.2, full = 0;
      return (c, t) => {
        if (t > spawnIn) { parts.push({ l: ins[Math.floor(Math.random() * ins.length)], t0: t, dur: 1.1 }); spawnIn = t + .16; }
        if (t > spawnOut && !full) {
          const i = Math.floor(Math.random() * outs.length);
          parts.push({ l: outs[i], t0: t, dur: .9, fill: targets[i] }); spawnOut = t + .12;
        }
        if (t > spawnK && lit.size) { parts.push({ l: kpis[Math.floor(Math.random() * kpis.length)], t0: t, dur: .8 }); spawnK = t + .3; }
        for (let i = parts.length - 1; i >= 0; i--) {
          const p = parts[i];
          if (t - p.t0 >= p.dur) {
            if (p.fill) { const nx = p.fill.find(x => !lit.has(x)); if (nx) lit.add(nx); }
            parts.splice(i, 1);
          }
        }
        if (!full && lit.size === cells.length) full = t;
        if (full && t - full > 3.2) { lit.clear(); full = 0; spawnOut = t + .6; }  // empty the tables and build them again
        const drawn = bx0 + (bx1 - bx0) * (lit.size / cells.length) + .5;  // the dashboard draws as far as the data has come
        const blink = full ? .5 + .5 * Math.cos((t - full) * 6) : 1;
        for (const d of dots) {
          if (d.role === 'in' || d.role === 'out' || d.role === 'kpi') api.dot(d.x, d.y, d.s, 'g');
          else if (d.role === 'cell') api.dot(d.x, d.y, d.s, lit.has(d) ? 'k' : 'g');
          else if (d.role === 'bar') api.dot(d.x, d.y, d.s, d.x <= drawn ? 'k' : 'g');
          else if (d.role === 'gap') api.dot(d.x, d.y, d.s + (d.x <= drawn ? 1.2 * blink : 0), d.x <= drawn ? 'h' : 'g');
          else api.dot(d.x, d.y, d.s, d.tone);
        }
        for (const p of parts) { const [x, y] = along(p.l, inOut((t - p.t0) / p.dur)); api.dot(x, y, 2.8, 'h'); }
      };
    },

    // A camera frame closes in on Brazil, takes a snapshot, and the map zooms in until the two forest
    // maps' disagreement shows pixel by pixel. Proportions are illustrative.
    'sa-globe'(api) {
      const { dots, svg } = api;
      const reg = {};
      for (const k of ['br']) {
        const ds = dots.filter(d => d.role === k);
        if (!ds.length) return null;
        const xs = ds.map(d => d.x), ys = ds.map(d => d.y);
        const b = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
        // pixel classes: each region dot splits into two pixels (top and bottom), patchy like real land cover
        const px = [];
        const seed = k === 'br' ? 1.3 : 4.1;
        for (const d of ds) for (const dy of [-1.27, 1.27]) {
          const x = d.x, y = d.y + dy;
          const nF = Math.sin(x * .41 + seed) + Math.cos(y * .37 - seed) + Math.sin((x - y) * .23);
          const nG = Math.sin(x * .29 - seed * 2) + Math.cos(y * .31 + seed) + Math.sin((x + y) * .19 + seed);
          px.push({ x, y, nF, nG });
        }
        const q = (arr, share) => { const s = arr.slice().sort((a, b) => b - a); return s[Math.floor(clamp(share, 0, 1) * (s.length - 1))]; };
        const tF = q(px.map(p => p.nF), .9);
        const forty = px.filter(p => p.nF >= tF), tG = q(forty.map(p => p.nG), .5);
        for (const p of px) p.c = p.nF < tF ? 'none' : p.nG >= tG ? 'both' : 'forty';
        reg[k] = { b, c: [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2], px, name: 'Brazil' };
      }
      const T = 11;  // seconds per snapshot
      return (c, t) => {
        const a = t % T, R = reg.br;
        const W = api.w, H = api.h, mid = [W / 2, H / 2];
        const bw = R.b[2] - R.b[0] + 14, bh = R.b[3] - R.b[1] + 14, Z = Math.min(W / bw, (H - 70) / bh, 5.2);
        const zin = inOut(seg(a, 2.4, 3.8)), zout = inOut(seg(a, 7.6, 8.9)), zf = zin * (1 - zout);
        const z = 1 + (Z - 1) * zf;
        const cam = [mid[0] + (R.c[0] - mid[0]) * zf, mid[1] + (R.c[1] - 8 - mid[1]) * zf];
        const S = (x, y) => [(x - cam[0]) * z + mid[0], (y - cam[1]) * z + mid[1]];
        svg.classList.toggle('sa-zoomed', a > 2.2 && a < 8.9);
        const grid = seg(a, 3.8, 4.4) * (1 - seg(a, 7.2, 7.7));
        for (const d of dots) {
          if (grid > 0 && d.role && reg[d.role] === R) continue;
          const [x, y] = S(d.x, d.y);
          if (x < -6 || y < -6 || x > W + 6 || y > H + 6) continue;
          api.dot(x, y, d.s * (1 + (z - 1) * .85), d.tone);
        }
        if (grid > 0) {
          const ps = 2.4 * z * .92;
          c.globalAlpha = grid;
          for (const p of R.px) { const [x, y] = S(p.x, p.y); api.dot(x, y, ps, p.c === 'both' ? 'k' : p.c === 'forty' ? 'h' : 'g'); }
          c.globalAlpha = 1;
        }
        // the viewfinder: four corner brackets close in on the region, then a flash
        const f = inOut(seg(a, 1.0, 2.0)), fv = seg(a, 1.0, 1.2) * (1 - seg(a, 2.6, 3.0));
        if (fv > 0) {
          const pad = 6, x0 = 8 + (R.b[0] - pad - 8) * f, y0 = 8 + (R.b[1] - pad - 8) * f;
          const x1 = W - 8 + (R.b[2] + pad - W + 8) * f, y1 = H - 8 + (R.b[3] + pad - H + 8) * f;
          const [sx0, sy0] = S(x0, y0), [sx1, sy1] = S(x1, y1), L = 10;
          c.globalAlpha = fv; c.strokeStyle = api.color('h'); c.lineWidth = 1.6; c.beginPath();
          for (const [x, y, dx, dy] of [[sx0, sy0, 1, 1], [sx1, sy0, -1, 1], [sx0, sy1, 1, -1], [sx1, sy1, -1, -1]]) {
            c.moveTo(x, y + dy * L); c.lineTo(x, y); c.lineTo(x + dx * L, y);
          }
          c.stroke(); c.globalAlpha = 1;
        }
        const fl = a > 2.0 && a < 2.35 ? 1 - (a - 2.0) / .35 : 0;
        if (fl > 0) { c.globalAlpha = fl * .75; c.fillStyle = api.paper(); c.fillRect(0, 0, W, H); c.globalAlpha = 1; }
        if (grid > 0) {  // title and key, drawn flat on top of the zoomed map
          c.globalAlpha = grid; c.textBaseline = 'middle'; c.textAlign = 'left';
          c.fillStyle = api.paper(); c.fillRect(0, 0, W, 24); c.fillRect(0, H - 26, W, 26);
          c.font = '600 12px ' + api.font; c.fillStyle = api.color('h');
          c.fillText(R.name + ': where the two forest maps disagree', 4, 12);
          c.font = '500 10px ' + api.font;
          let x = 4;
          for (const [tone, label] of [['k', 'both: forest'], ['h', 'only ForTy: forest'], ['g', 'neither']]) {
            api.dot(x + 4, H - 13, 7, tone); c.fillStyle = api.ink2(); c.fillText(label, x + 11, H - 12.5); x += c.measureText(label).width + 26;
          }
          c.globalAlpha = 1;
        }
      };
    },
  };

  function mount(svg) {
    const kind = [...svg.classList].find(k => scenes[k]);
    if (!kind) return;
    const fig = svg.parentElement, vb = svg.viewBox.baseVal, dots = readDots(svg);
    if (!dots.length || !vb || !vb.width) return;
    const cv = document.createElement('canvas'), ctx = cv.getContext('2d');
    if (!ctx || !ctx.roundRect) return;
    cv.className = 'sa-cv'; cv.setAttribute('aria-hidden', 'true');
    const pad = kind === 'sa-games' ? 40 : 0;  // the burst may fly a little past the picture
    let k = 1, offX = 0, offY = 0, t = 0, cols = {}, cs = null;  // scale and letterbox offset, as the SVG draws itself (xMidYMid meet)
    const readColors = () => {
      cs = getComputedStyle(svg);
      for (const tone of ['g', 'k', 'h']) { const p = svg.querySelector('path.sd-' + tone); if (p) cols[tone] = getComputedStyle(p).fill; }
      cols.paper = cs.getPropertyValue('--paper').trim() || '#fff';
      cols.ink2 = cs.getPropertyValue('--ink-2').trim() || '#444';
      cols.font = cs.getPropertyValue('--text').trim() || 'system-ui, sans-serif';
    };
    const api = {
      svg, dots, ctx, w: vb.width, h: vb.height,
      color: tone => cols[tone], paper: () => cols.paper, ink2: () => cols.ink2, get font() { return cols.font; },
      time: () => t,
      toBox: (cx, cy) => { const r = svg.getBoundingClientRect(); return [(cx - r.left - offX) / k + vb.x, (cy - r.top - offY) / k + vb.y]; },
      dot: (x, y, s, tone) => { ctx.fillStyle = cols[tone]; ctx.fillRect(x - s / 2, y - s / 2, s, s); },
    };
    readColors();
    let draw;
    try { draw = scenes[kind](api); } catch (e) { return; }
    if (!draw) return;
    const fit = () => {
      // the canvas needs a positioned parent; a static figure becomes relative, with its sticky top offset switched off
      fig.style.position = fig.style.top = '';
      if (getComputedStyle(fig).position === 'static') { fig.style.position = 'relative'; fig.style.top = '0'; }
      const r = svg.getBoundingClientRect(), f = fig.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1);
      if (!r.width) return;
      k = Math.min(r.width / vb.width, r.height / vb.height);
      offX = (r.width - vb.width * k) / 2; offY = (r.height - vb.height * k) / 2;
      const w = vb.width * k, h = vb.height * k;
      Object.assign(cv.style, { left: (r.left - f.left + offX - pad) + 'px', top: (r.top - f.top + offY - pad) + 'px', width: (w + 2 * pad) + 'px', height: (h + 2 * pad) + 'px' });
      cv.width = Math.round((w + 2 * pad) * dpr); cv.height = Math.round((h + 2 * pad) * dpr);
      ctx.setTransform(dpr * k, 0, 0, dpr * k, dpr * (pad - vb.x * k), dpr * (pad - vb.y * k));
    };
    fig.appendChild(cv);
    svg.classList.add('sa-live');  // hides the SVG's own dots (style.css)
    fit();
    new ResizeObserver(fit).observe(svg);
    new MutationObserver(readColors).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
    matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change', readColors);
    let on = false, last = 0, frames = 0;
    const frame = now => {
      if (!on) return;
      const dt = Math.min(.05, (now - last) / 1000); last = now; t += dt;
      if (++frames % 60 === 0) readColors();
      ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height); ctx.restore();
      ctx.save();
      if (!pad) { ctx.beginPath(); ctx.rect(vb.x, vb.y, vb.width, vb.height); ctx.clip(); }
      try { draw(ctx, t, dt); } catch (e) { on = false; svg.classList.remove('sa-live'); cv.remove(); ctx.restore(); return; }
      ctx.restore();
      requestAnimationFrame(frame);
    };
    new IntersectionObserver(es => {
      const vis = es[es.length - 1].isIntersecting && !document.hidden;
      if (vis && !on) { on = true; last = performance.now(); requestAnimationFrame(frame); } else if (!vis) on = false;
    }, { rootMargin: '60px' }).observe(fig);
  }

  const start = () => document.querySelectorAll('.story-art svg.sa-dots').forEach(svg => { try { mount(svg); } catch (e) { /* stays static */ } });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
