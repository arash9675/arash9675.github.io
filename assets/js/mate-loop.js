// Diplomatic Chess page: the last three moves of a game, looped in the header.
// King, knight and Diplomat mate a lone king, which is impossible in normal chess.
// Line: 1. Dg8 Kh8  2. Kg6 Dd4  3. Nf7#   (White: Kf6, Ne5, Dd5 / Black: Kh7, Da1)
(function () {
  document.addEventListener('DOMContentLoaded', () => {
    const box = document.querySelector('[data-mate-loop]');
    if (!box) return;
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const sq = s => [s.charCodeAt(0) - 97, 8 - +s[1]];
    const start = { wK: 'f6', wN: 'e5', wD: 'd5', bK: 'h7', bD: 'a1' };
    const moves = [
      ['wD', 'g8', '1. Dg8', 'The Diplomat takes g8 for good.'],
      ['bK', 'h8', '1… Kh8', ''],
      ['wK', 'g6', '2. Kg6', 'The king covers g7 and h7.'],
      ['bD', 'd4', '2… Dd4', 'Black\'s Diplomat cannot help: it never blocks a knight.'],
      ['wN', 'f7', '3. Nf7#', 'Checkmate with king and knight.'],
    ];
    const label = { K: 'K', N: 'N', D: 'D' };

    let cells = '';
    for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++)
      cells += `<i class="ml-sq${(r + c) % 2 ? ' d' : ''}" style="--x:${c};--y:${r}"></i>`;
    box.innerHTML = `<div class="ml-board">${cells}<i class="ml-check"></i>${Object.keys(start).map(id =>
      `<b class="ml-pc ${id[0]}" data-id="${id}">${label[id[1]]}</b>`).join('')}</div>
      <p class="ml-moves" aria-live="off"></p><p class="ml-note"></p>`;
    box.setAttribute('aria-label', 'Animation: 1. Dg8 Kh8 2. Kg6 Dd4 3. Nf7 checkmate, king and knight mate with the Diplomat\'s help');

    const pcs = {}; box.querySelectorAll('.ml-pc').forEach(el => { pcs[el.dataset.id] = el; });
    const check = box.querySelector('.ml-check'), list = box.querySelector('.ml-moves'), note = box.querySelector('.ml-note');
    const place = (id, s) => { const [x, y] = sq(s); pcs[id].style.setProperty('--x', x); pcs[id].style.setProperty('--y', y); };

    function reset() {
      Object.entries(start).forEach(([id, s]) => place(id, s));
      box.classList.remove('mate'); list.textContent = ''; note.textContent = 'White to move.';
    }
    function show(k) {
      const [id, to, san, txt] = moves[k];
      place(id, to);
      list.textContent = moves.slice(0, k + 1).map(m => m[2]).join('  ');
      if (txt) note.textContent = txt;
      if (k === moves.length - 1) { const [x, y] = sq('h8'); check.style.setProperty('--x', x); check.style.setProperty('--y', y); box.classList.add('mate'); }
    }
    if (calm) { reset(); moves.forEach((_, k) => show(k)); return; }
    let k = -1;
    reset();
    (function tick() {
      k++;
      if (k < moves.length) { show(k); setTimeout(tick, k === moves.length - 1 ? 3600 : 1500); }
      else { k = -1; reset(); setTimeout(tick, 1400); }
    })();
  });
})();
