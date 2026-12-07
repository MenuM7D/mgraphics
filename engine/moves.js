// Text-move primitives: five entrance moves for a video's TITLE or a KEY WORD.
// They are never used to tick captions word by word (owner decision Dec 2; gate MOVE-ENTRANCE).
//
// Element shape (config.json scenes[].elements[]):
//   {type:'move', move:'maskReveal'|'stagger'|'whipPan'|'slice'|'zoomThrough',
//    text:'...', rect:[x,y,w,h], at:1.2, dur:0.6, role:'title'|'keyWord',
//    font:'Cairo', size:96, weight:900, color:'#E9E7E3', dir:'rtl'|'ltr',
//    opts:{...per move, plus calm:true}}
//
// Everything here is a pure function of `at` (scene narration-local seconds) like the rest of the engine:
// no CSS transitions, no timers, no randomness. A frame rendered at T is the same every time it is rendered.
//
// Colour is never hardcoded: type colour comes from el.color / --fg, accents from --accent (the project palette),
// so the same move reads correctly in every video's own colours. Font is a parameter too (el.font / theme.displayFont).
// opts.calm:true is the quieter variant for when the frame is already busy (see docs/TEXT_MOVES.md).
(function () {
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const eo = (x) => 1 - Math.pow(1 - clamp(x), 3);          // ease-out cubic: lands, does not stop dead
  const eio = (x) => (clamp(x) < 0.5 ? 4 * Math.pow(clamp(x), 3) : 1 - Math.pow(-2 * clamp(x) + 2, 3) / 2);
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  // Display face for titles and key words (owner, Dec 5 04:57: Cairo Black; body and captions keep the channel face).
  // Parameter: el.font overrides, theme.displayFont overrides the default for a whole video.
  const DISPLAY = () => (typeof PROJECT !== 'undefined' && PROJECT.theme && PROJECT.theme.displayFont) || 'Cairo';
  // Amplitude of the move. calm:true halves it and stretches the timing, for crowded frames.
  const amp = (el) => ((el.opts || {}).calm ? 0.55 : 1);
  const stretch = (el) => ((el.opts || {}).calm ? 1.18 : 1);
  const ACCENT = (el) => (el.opts || {}).accent || 'var(--accent)';

  // ---- layout helpers
  function box(el) {
    const r = el.rect || [0, 0, 1080, 200];
    return `left:${r[0]}px;top:${r[1]}px;width:${r[2]}px;height:${r[3]}px;`;
  }
  function type(el) {
    const f = [];
    f.push(`font-family:${el.font || DISPLAY()}`);
    f.push(`font-size:${el.size || 96}px`);
    f.push(`font-weight:${el.weight || 900}`);
    f.push(`color:${el.color || 'var(--fg)'}`);
    f.push(`direction:${el.dir === 'ltr' ? 'ltr' : 'rtl'}`);
    f.push('line-height:1.15');
    f.push('white-space:nowrap');
    return f.join(';') + ';';
  }
  // data-move marks the outer box of a move: the QA tools (TEXT-OVERLAP, TEXT-MIN-SIZE) treat it as ONE text object,
  // because a move may paint the same word more than once (slice halves, whip sub-frames) without colliding with itself.
  const frame = (el, inner, extra) =>
    `<div data-move="1" style="${box(el)}position:absolute;display:flex;align-items:center;justify-content:center;direction:${el.dir === 'ltr' ? 'ltr' : 'rtl'};overflow:visible;${extra || ''}">${inner}</div>`;
  const TC = document.createElement('canvas').getContext('2d');
  const WC = new Map();
  function textW(el) {
    const fontCss = `${el.weight || 900} ${el.size || 96}px '${el.font || DISPLAY()}'`;
    const key = fontCss + '|' + el.text;
    if (!WC.has(key)) { TC.font = fontCss; WC.set(key, TC.measureText(String(el.text)).width); }
    return WC.get(key);
  }
  const run = (el, t) => `<span style="position:absolute;left:0;top:0;right:0;bottom:0;display:flex;align-items:center;justify-content:center;${type(el)};${t || ''}">${esc(el.text)}</span>`;

  // 1) MASK REVEAL - a wipe cut out of the real type, with a hairline of accent riding its front edge.
  //    opts.soft (default true) soft-edged wipe, opts.soft:false solid block wipe, opts.feather px of soft edge,
  //    opts.edge:false drops the accent hairline, opts.accent overrides the palette accent.
  function maskReveal(el, at) {
    const o = el.opts || {};
    const u = eo((at - (el.at || 0)) / ((el.dur || 0.6) * stretch(el)));
    const p = u * 100;
    const rtl = el.dir !== 'ltr';
    const w = (el.rect || [0, 0, 1080, 200])[2] || 1080;
    const featherPx = o.feather || Math.max(26, (el.size || 96) * 0.5);
    const f = Math.max(0.5, (featherPx / w) * 100);
    let maskCss;
    if (o.soft === false) {
      maskCss = rtl ? `clip-path:inset(0 0 0 ${(100 - p).toFixed(2)}%);` : `clip-path:inset(0 ${(100 - p).toFixed(2)}% 0 0);`;
    } else {
      const g = rtl
        ? `linear-gradient(to left, #000 ${Math.max(0, p - f).toFixed(2)}%, #000 ${p.toFixed(2)}%, transparent ${Math.min(100, p + f).toFixed(2)}%)`
        : `linear-gradient(to right, #000 ${Math.max(0, p - f).toFixed(2)}%, #000 ${p.toFixed(2)}%, transparent ${Math.min(100, p + f).toFixed(2)}%)`;
      maskCss = `-webkit-mask-image:${g};mask-image:${g};`;
    }
    const word = `<span style="display:inline-block;${type(el)}${maskCss}">${esc(el.text)}</span>`;
    const fade = Math.pow(1 - u, 0.7);
    if (o.edge === false || fade <= 0.01) return frame(el, word);
    const x = rtl ? (100 - p) : p;
    const bar = `<div style="position:absolute;left:calc(${x.toFixed(2)}% - 1px);top:-8%;height:116%;width:2px;background:${ACCENT(el)};opacity:${(0.9 * fade).toFixed(3)};box-shadow:0 0 12px ${ACCENT(el)}"></div>`;
    return frame(el, word + bar);
  }

  // 2) STAGGER - opts.level 'word' (default) or 'letter'.
  //    word: each word rises out of its own baseline and settles, one after the other.
  //    letter: one continuous soft-edged sweep across the whole joined run. Arabic is cursive, so the run is never
  //    split into per-letter spans; the mask just moves, and the joins stay intact.
  function stagger(el, at) {
    const o = el.opts || {};
    const t0 = el.at || 0;
    const level = o.level === 'letter' ? 'letter' : 'word';
    const dir = el.dir === 'ltr' ? 1 : -1;
    if (level === 'letter') {
      const dur = (el.dur || 0.7) * stretch(el);
      const u = eo((at - t0) / dur);
      const w = (el.rect || [0, 0, 1080, 200])[2] || 1080;
      const f = Math.max(2, ((o.feather || (el.size || 96) * 0.30) / w) * 100);
      const p = u * (100 + 2 * f) - f;                       // sweep from before the run to past its end
      const g = dir > 0
        ? `linear-gradient(to right, #000 ${Math.max(0, p - f).toFixed(2)}%, #000 ${p.toFixed(2)}%, transparent ${(p + f).toFixed(2)}%)`
        : `linear-gradient(to left, #000 ${Math.max(0, p - f).toFixed(2)}%, #000 ${p.toFixed(2)}%, transparent ${(p + f).toFixed(2)}%)`;
      return frame(el, `<span style="${type(el)}-webkit-mask-image:${g};mask-image:${g}">${esc(el.text)}</span>`);
    }
    const words = String(el.text).split(/\s+/).filter(Boolean);
    const step = (o.step === undefined ? 0.075 : o.step) * stretch(el);
    const wd = (o.wordDur || 0.32) * stretch(el);
    const rise = (o.rise === undefined ? 0.42 : o.rise) * amp(el); // em
    let h = '';
    words.forEach((word, i) => {
      const u = clamp((at - t0 - i * step) / wd);
      const e = eo(u);
      const op = clamp(u * 2.4);                              // ink appears early, then the word settles
      h += `<span style="display:inline-block;${type(el)}opacity:${op.toFixed(3)};transform:translateY(${((1 - e) * rise).toFixed(3)}em) scale(${(1 + (1 - e) * 0.035).toFixed(4)})">${esc(word)}</span>`;
      if (i < words.length - 1) h += '<span style="display:inline-block;width:0.26em"></span>';
    });
    return frame(el, h);
  }

  // 3) WHIP PAN - the real thing, not a CSS blur: N samples taken back across one frame's exposure and stacked at
  //    1/N each, plus the sharp current copy on top so the word resolves to full ink the instant it lands.
  //    opts.subframes 5-8, opts.from px of travel, opts.dir 'right'|'left'|'up'|'down', opts.exposure seconds.
  function whipPan(el, at) {
    const o = el.opts || {};
    const t0 = el.at || 0;
    const dur = (el.dur || 0.24) * stretch(el);
    const N = Math.max(2, Math.min(20, o.subframes || 12));
    const dist = (o.from === undefined ? 620 : o.from) * amp(el);
    const axis = (o.dir === 'up' || o.dir === 'down') ? 'y' : 'x';
    const sgn = (o.dir === 'up' || o.dir === 'right') ? -1 : (o.dir === 'down' || o.dir === 'left') ? 1 : (el.dir === 'ltr' ? -1 : 1);
    const u = clamp((at - t0) / dur);
    if (u >= 1) return frame(el, run(el));
    const exposure = (o.exposure || 1 / 60);                  // 180-degree shutter at 30 fps
    const travel = (t) => sgn * dist * (1 - eo((t - t0) / dur));
    // gap between two samples at the current speed: a hair of blur that wide bridges them, so the smear reads as
    // one continuous streak instead of a row of copies. The accumulation is still real; this only fills the gaps.
    const span = Math.abs(travel(at) - travel(at - exposure));
    const bridge = Math.min(7, span / (N * 1.4));
    let h = '';
    for (let k = N - 1; k >= 1; k--) {
      const tk = at - exposure * (k / (N - 1));
      const d = travel(tk);
      const tr = axis === 'x' ? `translateX(${d.toFixed(1)}px)` : `translateY(${d.toFixed(1)}px)`;
      h += run(el, `opacity:${(1 / N).toFixed(3)};transform:${tr};filter:blur(${bridge.toFixed(2)}px)`);
    }
    h += run(el, `transform:${axis === 'x' ? `translateX(${travel(at).toFixed(1)}px)` : `translateY(${travel(at).toFixed(1)}px)`}`);
    return frame(el, h);
  }

  // 4) SLICE - the word is cut on a shallow diagonal, the two halves separate and snap back together while a
  //    hairline of accent crosses the cut and leaves. The word always lands whole.
  //    opts.offset px of separation at the peak, opts.angle degrees of cut, opts.slice px thickness of the light,
  //    opts.light / opts.accent override the palette accent.
  function slice(el, at) {
    const o = el.opts || {};
    const u = clamp((at - (el.at || 0)) / ((el.dur || 0.5) * stretch(el)));
    const peak = (o.offset === undefined ? 18 : o.offset) * amp(el);
    // opens fast, heals by 72% and stays healed: the word is whole and readable for the rest of the move
    const off = peak * Math.sin(Math.PI * clamp(u / 0.72));
    const ang = o.angle === undefined ? 7.5 : o.angle;
    const cut = o.cut === undefined ? 56 : o.cut;          // where the cut sits, % of the box height
    const th = o.slice === undefined ? 5 : o.slice;
    const light = o.light || ACCENT(el);
    const w0 = (el.rect || [0, 0, 1080, 200])[2] || 1080;
    const top = `polygon(0 0, 100% 0, 100% ${(cut - ang / 2).toFixed(2)}%, 0 ${(cut + ang / 2).toFixed(2)}%)`;
    const bot = `polygon(0 ${(cut + ang / 2).toFixed(2)}%, 100% ${(cut - ang / 2).toFixed(2)}%, 100% 100%, 0 100%)`;
    const txt = (t) => `<span style="position:absolute;left:0;top:0;right:0;bottom:0;display:flex;align-items:center;justify-content:center;${type(el)};${t}">${esc(el.text)}</span>`;
    const up = -off, dn = off * 0.22;
    const shadow = off > 0.4 ? `filter:drop-shadow(0 ${Math.max(1, off * 0.14).toFixed(1)}px 0 rgba(0,0,0,0.6));` : '';
    // the blade is brightest exactly when the halves part, and it leaves as they close
    const bu = Math.sin(Math.PI * clamp(u / 0.72));
    const barW = Math.min(w0, textW(el)) * 1.08;
    const bar = bu <= 0.02 ? '' :
      `<div style="position:absolute;left:50%;top:${cut}%;width:${barW.toFixed(0)}px;margin-left:${(-barW / 2).toFixed(0)}px;height:${th}px;transform:rotate(${(-ang).toFixed(2)}deg);transform-origin:center">` +
        `<div style="position:absolute;inset:0;background:#000;opacity:${(0.45 * bu).toFixed(3)}"></div>` +
        `<div style="position:absolute;top:0;height:100%;width:38%;left:${(-38 + 176 * Math.min(1, u / 0.8)).toFixed(1)}%;background:linear-gradient(90deg,transparent,${light} 30%,#fff 50%,${light} 70%,transparent);opacity:${bu.toFixed(3)};box-shadow:0 0 ${(16 * bu).toFixed(0)}px 2px ${light}"></div>` +
      `</div>`;
    return frame(
      el,
      txt(`clip-path:${top};transform:translateY(${up.toFixed(2)}px);${shadow}`) +
        txt(`clip-path:${bot};transform:translateY(${dn.toFixed(2)}px)`) +
        bar
    );
  }

  // 5) ZOOM THROUGH - a mask dolly, not a scale-up. The letterforms are windows cut in a plate; what you see through
  //    them is the INCOMING scene, already full-frame and 1:1, so when the plate is gone the cut is invisible.
  //    The camera pushes into the word and the counter it is aimed at opens out and swallows the frame.
  //    opts.through: CSS background of the incoming visual (image url, gradient, or colour) - the next scene's own art
  //    opts.throughScale: scale the incoming art starts at (settles to 1 at the join; 1 = matched from the first frame)
  //    opts.focus: {x,y} in % of the word box, or 'auto' (default) = nearest ink point to the middle, measured from
  //                the real glyphs, so the dive always lands on the letter and the scene fills the frame
  //    opts.scale: how far the camera travels (auto from the measured free radius)
  // The aperture has to open inside a real counter of a real letter, so the focus is found by geometry, not guessed:
  // rasterise the run, flood-fill the outside, and what is left transparent is a counter. The counter nearest the
  // middle of the word wins, and its inscribed radius is how big the hole is on the frame it opens.
  const FC = new Map();
  function autoFocus(el) {
    const key = [el.font || DISPLAY(), el.size || 96, el.weight || 900, el.text].join('|');
    if (FC.has(key)) return FC.get(key);
    const size = el.size || 96;
    const W = Math.max(64, Math.ceil(size * (el.text || '').length * 2 + 240)), H = Math.ceil(size * 2.4);
    const c = document.createElement('canvas');
    c.width = W; c.height = H;
    const g = c.getContext('2d');
    g.font = `${el.weight || 900} ${size}px '${el.font || DISPLAY()}'`;
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
    g.direction = el.dir === 'ltr' ? 'ltr' : 'rtl';
    g.fillText(el.text, W / 2, H / 2);
    const d = g.getImageData(0, 0, W, H).data;
    const inkAt = (x, y) => d[(y * W + x) * 4 + 3] > 120;
    const freeAt = (bx, by) => {
      for (let r = 2; r < Math.max(W, H); r += 1) {
        for (let a2 = 0; a2 < 32; a2++) {
          const x = Math.round(bx + r * Math.cos(a2 / 32 * 2 * Math.PI)), y = Math.round(by + r * Math.sin(a2 / 32 * 2 * Math.PI));
          if (x < 0 || y < 0 || x >= W || y >= H) return r;
          if (d[(y * W + x) * 4 + 3] < 60) return r;
        }
      }
      return 6;
    };
    // flood fill from the border: everything reachable is open background, everything else is enclosed by ink
    const outside = new Uint8Array(W * H);
    const st = [];
    for (let x = 0; x < W; x++) { st.push(x, 0, x, H - 1); }
    for (let y = 0; y < H; y++) { st.push(0, y, W - 1, y); }
    while (st.length) {
      const y = st.pop(), x = st.pop();
      if (x < 0 || y < 0 || x >= W || y >= H) continue;
      const i = y * W + x;
      if (outside[i] || inkAt(x, y)) continue;
      outside[i] = 1;
      st.push(x + 1, y, x - 1, y, x, y + 1, x, y - 1);
    }
    let best = null, bd = Infinity, bestFree = 0;
    for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) {
      const i = y * W + x;
      if (outside[i] || inkAt(x, y)) continue;
      const dd = (x - W / 2) ** 2 + (y - H / 2) ** 2;
      if (dd < bd) {
        const fr = freeAt(x, y);
        if (fr >= Math.max(3, size * 0.05)) { bd = dd; best = [x, y]; bestFree = fr; }
      }
    }
    let out;
    if (best) {
      out = { x: (best[0] / W) * 100, y: (best[1] / H) * 100, counter: bestFree, free: bestFree };
    } else {
      // no closed counter (a run like "الكود" with no loop): fall back to the ink point nearest the middle
      let bi = null, bid = Infinity;
      for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) {
        if (d[(y * W + x) * 4 + 3] > 200) {
          const dd = (x - W / 2) ** 2 + (y - H / 2) ** 2;
          if (dd < bid) { bid = dd; bi = [x, y]; }
        }
      }
      out = bi ? { x: (bi[0] / W) * 100, y: (bi[1] / H) * 100, free: freeAt(bi[0], bi[1]) } : { x: 50, y: 50 };
    }
    FC.set(key, out);
    return out;
  }

  // Every enclosed counter in the line, in reading order (rightmost first for RTL), with the ink box they sit in.
  // The zoomThrough aperture is one of these: the hole the letter already has, not a disc laid over the word.
  const CC = new Map();
  function countersOf(el) {
    const key = [el.font || DISPLAY(), el.size || 96, el.weight || 900, el.text, el.dir === 'ltr' ? 'ltr' : 'rtl'].join('|');
    if (CC.has(key)) return CC.get(key);
    const size = el.size || 96;
    const W = Math.max(160, Math.ceil(size * String(el.text || '').length * 2 + 400)), H = Math.ceil(size * 3);
    const c = document.createElement('canvas');
    c.width = W; c.height = H;
    const g = c.getContext('2d');
    g.font = `${el.weight || 900} ${size}px '${el.font || DISPLAY()}'`;
    g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = '#fff';
    g.direction = el.dir === 'ltr' ? 'ltr' : 'rtl';
    g.fillText(el.text, W / 2, H / 2);            // H/2 is the alphabetic baseline: one reference line, shared
    const d = g.getImageData(0, 0, W, H).data;
    const ink = (x, y) => d[(y * W + x) * 4 + 3] > 120;
    const outside = new Uint8Array(W * H);
    const st = [];
    for (let x = 0; x < W; x++) { st.push(x, 0, x, H - 1); }
    for (let y = 0; y < H; y++) { st.push(0, y, W - 1, y); }
    while (st.length) {
      const y = st.pop(), x = st.pop();
      if (x < 0 || y < 0 || x >= W || y >= H) continue;
      const i = y * W + x;
      if (outside[i] || ink(x, y)) continue;
      outside[i] = 1;
      st.push(x + 1, y, x - 1, y, x, y + 1, x, y - 1);
    }
    const seen = new Uint8Array(W * H);
    const list = [];
    let ix0 = 1e9, ix1 = -1, iy0 = 1e9, iy1 = -1;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      if (ink(x, y)) { if (x < ix0) ix0 = x; if (x > ix1) ix1 = x; if (y < iy0) iy0 = y; if (y > iy1) iy1 = y; }
    }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x;
      if (outside[i] || ink(x, y) || seen[i]) continue;
      const q = [[x, y]]; seen[i] = 1;
      const pts = [];
      let n = 0, sx = 0, sy = 0, mnx = 1e9, mxx = -1e9, mny = 1e9, mxy = -1e9;
      while (q.length) {
        const p = q.pop(); n++; sx += p[0]; sy += p[1]; pts.push(p[0], p[1]);
        if (p[0] < mnx) mnx = p[0]; if (p[0] > mxx) mxx = p[0]; if (p[1] < mny) mny = p[1]; if (p[1] > mxy) mxy = p[1];
        const nb = [[p[0] + 1, p[1]], [p[0] - 1, p[1]], [p[0], p[1] + 1], [p[0], p[1] - 1]];
        for (const nb1 of nb) {
          const ax = nb1[0], ay = nb1[1];
          if (ax < 0 || ay < 0 || ax >= W || ay >= H) continue;
          const j = ay * W + ax;
          if (outside[j] || ink(ax, ay) || seen[j]) continue;
          seen[j] = 1; q.push([ax, ay]);
        }
      }
      if (n > 8) list.push({ x: sx / n, y: sy / n, w: mxx - mnx + 1, h: mxy - mny + 1,
                             r: Math.min(mxx - mnx + 1, mxy - mny + 1) / 2, area: n,
                             mnx, mxx, mny, mxy, cells: pts.slice() });
    }
    list.sort((a1, b1) => b1.x - a1.x);   // reading order: rightmost first for RTL
    const out = { list, inkCx: (ix0 + ix1) / 2, inkCy: (iy0 + iy1) / 2, baseY: H / 2,
                  inkX: ix0, inkY: iy0, inkW: ix1 - ix0 + 1, inkH: iy1 - iy0 + 1, W, H };
    CC.set(key, out);
    return out;
  }

  // The counter's own outline, taken from the region it was found in: one span per row, left edge down and right edge
  // up, so the opening is the shape the letter really has on screen instead of an oval fitted over it. Smoothed once
  // and thinned, because the outline starts life on pixel centres.
  const OL = new Map();
  function outlineOf(c) {
    const key = [c.mnx, c.mny, c.mxx, c.mxy, c.area].join(',');
    if (OL.has(key)) return OL.get(key);
    const rows = new Map();
    for (let i = 0; i < c.cells.length; i += 2) {
      const x = c.cells[i], y = c.cells[i + 1];
      const r = rows.get(y);
      if (!r) rows.set(y, [x, x]);
      else { if (x < r[0]) r[0] = x; if (x > r[1]) r[1] = x; }
    }
    const ys = [...rows.keys()].sort((a, b) => a - b);
    let pts = [];
    for (const y of ys) pts.push([rows.get(y)[0] - 0.5, y - 0.5]);
    for (let i = ys.length - 1; i >= 0; i--) pts.push([rows.get(ys[i])[1] + 0.5, ys[i] + 0.5]);
    for (let pass = 0; pass < 2; pass++) {                     // a closed moving average: no pixel stair-steps left
      const n = pts.length, out = [];
      for (let i = 0; i < n; i++) {
        let ax2 = 0, ay2 = 0;
        for (let k = -2; k <= 2; k++) { const q = pts[(i + k + n) % n]; ax2 += q[0]; ay2 += q[1]; }
        out.push([ax2 / 5, ay2 / 5]);
      }
      pts = out;
    }
    const step = Math.max(1, Math.ceil(pts.length / 110));
    const thin = pts.filter((_, i) => i % step === 0);
    OL.set(key, thin);
    return thin;
  }

  // The rendered ink box of the same text, measured once per style: the canvas anchor is not the ink centre, and an
  // aperture placed from the canvas anchor lands off the letter. Everything is mapped through this box instead.
  const MT = new Map();
  function measureText(el, style) {
    const key = style + '|' + el.text;
    if (MT.has(key)) return MT.get(key);
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', '10'); svg.setAttribute('height', '10');
    svg.style.cssText = 'position:absolute;left:-99999px;top:0';
    // The type is drawn on its alphabetic baseline, in the SVG and on the canvas, so the two rasterisers share one
    // reference line and the counter can be placed exactly. yb puts that baseline where the em box is centred on the
    // rect's middle, which is what dominant-baseline="central" used to do for us.
    svg.innerHTML = '<text x="0" y="0" text-anchor="middle" style="' + style + '">' + esc(el.text) + '</text>';
    document.body.appendChild(svg);
    const b = svg.querySelector('text').getBBox();
    document.body.removeChild(svg);
    const out = { yb: -(b.y + b.height / 2) };
    MT.set(key, out);
    return out;
  }

  function zoomThrough(el, at) {
    const o = el.opts || {};
    const t0 = el.at || 0;
    const dur = (el.dur || 0.85) * stretch(el);
    if (at >= t0 + dur) return '';                 // the incoming scene owns the frame from here, at 1:1
    const u = clamp((at - t0) / dur);
    const r = el.rect || [0, 0, 1080, 200];
    const size = el.size || 96, weight = el.weight || 900, fam = el.font || DISPLAY();
    const tx = r[0] + r[2] / 2, ty = r[1] + r[3] / 2;
    const style = `font-family:${fam};font-size:${size}px;font-weight:${weight};direction:${el.dir === 'ltr' ? 'ltr' : 'rtl'}`;
    // The aperture is one real enclosed counter of the line. Default is the roundest of the real counters (a loop is a
    // doorway; a thin sliver is not), and opts.counter picks one in reading order, 1 = the first the eye meets.
    const m = countersOf(el);
    const mb = measureText(el, style);
    const px = (cx) => tx + (cx - m.W / 2);                       // both rasterise the same font at the same size on the
    const py = (cy) => ty + mb.yb + (cy - m.baseY);               // same alphabetic baseline: the map is a translation
    const big = m.list.reduce((b, c) => (!b || c.area > b.area ? c : b), null);
    let pick = null;
    if (m.list.length) {
      if (o.counter) pick = m.list[Math.min(m.list.length, Math.max(1, o.counter)) - 1];
      else {
        const cand = m.list.filter((c) => c.area >= 0.45 * big.area);
        pick = cand.reduce((b, c) => {
          const q = Math.abs(c.area / (c.w * c.h) - 0.72);
          return (!b || q < b.q) ? { c, q } : b;
        }, null).c;
      }
    }
    const text = (fill) => `<text x="${tx.toFixed(1)}" y="${(ty + mb.yb).toFixed(1)}" text-anchor="middle" ` +
      `dominant-baseline="alphabetic" style="${style};fill:${fill}">${esc(el.text)}</text>`;
    const out = pick ? outlineOf(pick) : null;
    // the opening in stage space, inset a hair so it never paints over the letter's own stroke
    let pts, ox, oy;
    if (out) {
      ox = px(pick.x); oy = py(pick.y);
      const inset = Math.max(0.5, 0.05 * Math.min(pick.w, pick.h));
      const rm = Math.sqrt(pick.area / Math.PI);
      const f = Math.max(0.55, 1 - inset / Math.max(1, rm));
      pts = out.map((q) => [ox + (px(q[0]) - ox) * f, oy + (py(q[1]) - oy) * f]);
    } else {
      ox = tx; oy = ty;
      const q = size * 0.12;
      pts = [[ox - q, oy - q], [ox + q, oy - q], [ox + q, oy + q], [ox - q, oy + q]];
    }
    const k0 = (o.scale === undefined ? 5.5 : o.scale) * amp(el);
    const s = 1 + k0 * Math.pow(u, 2.6);                           // the camera: the word holds, then commits
    // how far the opening has to grow before the farthest corner is inside it: the ray from the centre to each corner
    // is run against the counter's own outline, so the shape clears the frame, not just its bounding box
    const reach = (vx, vy) => {
      const L = Math.hypot(vx, vy); if (!L) return 1e-6;
      const dx = vx / L, dy = vy / L;
      let best = 0;
      for (let i = 0; i < pts.length; i++) {
        const a = pts[i], b = pts[(i + 1) % pts.length];
        const ex = b[0] - a[0], ey = b[1] - a[1];
        const den = dx * ey - dy * ex;
        if (Math.abs(den) < 1e-9) continue;
        const ax2 = a[0] - ox, ay2 = a[1] - oy;
        const t = (ax2 * ey - ay2 * ex) / den;
        const w2 = (dy * ax2 - dx * ay2) / den;
        if (t > 0 && w2 >= -1e-6 && w2 <= 1 + 1e-6) best = Math.max(best, t);
      }
      return best;
    };
    let kNeed = 1;
    for (const cnr of [[0, 0], [1080, 0], [0, 1920], [1080, 1920]]) {
      const vx = cnr[0] - ox, vy = cnr[1] - oy;
      kNeed = Math.max(kNeed, Math.hypot(vx, vy) / Math.max(1e-6, reach(vx, vy) * s));
    }
    kNeed *= 1.03;                                                 // a hair past the corners so no sliver of type survives
    const open = Math.pow(clamp((u - 0.30) / 0.55), 1.7);          // full frame at u=.85, held to the cut
    const k = 1 + (kNeed - 1) * open;
    const through = o.through || ACCENT(el);
    const key = (el.text || '') + '|' + size + '|' + through;
    const id = 'mz' + Math.abs([...key].reduce((h, c) => (h * 31 + c.charCodeAt(0)) | 0, 7)).toString(36);
    const path = pts.map((q, i) => (i ? 'L' : 'M') + q[0].toFixed(2) + ',' + q[1].toFixed(2)).join('') + 'Z';
    const Ta = `translate(${ox.toFixed(2)},${oy.toFixed(2)}) scale(${(s * k).toFixed(5)}) translate(${(-ox).toFixed(2)},${(-oy).toFixed(2)})`;
    const Tt = `translate(${ox.toFixed(2)},${oy.toFixed(2)}) scale(${s.toFixed(5)}) translate(${(-ox).toFixed(2)},${(-oy).toFixed(2)})`;
    const ink = el.color || 'var(--fg)';
    const ts = o.throughScale === undefined ? 1 : o.throughScale;
    const bgSize = ts === 1 ? 'cover' : ((ts + (1 - ts) * u) * 100).toFixed(2) + '%';
    // The counter is lit first (accent), then the next scene resolves inside it as it opens: at the cut the frame IS the
    // scene, so the hand-off to the next beat is invisible. The type sits under the opening and is eaten by it.
    const lit = o.lit === false ? null : (o.lit || ACCENT(el));
    const op = clamp((u - 0.10) / 0.40);
    const mk = (bg, extra) => '<div style="position:absolute;inset:0;background:' + bg + ';background-size:' + bgSize +
      ';background-position:center;background-repeat:no-repeat;-webkit-mask:url(#' + id + 'a);mask:url(#' + id + 'a);' + extra + '"></div>';
    return '<svg width="0" height="0" style="position:absolute"><defs>' +
        '<mask id="' + id + 'a" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">' +
          '<g transform="' + Ta + '"><path d="' + path + '" fill="#fff"/></g></mask>' +
      '</defs></svg>' +
      '<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0;overflow:hidden">' +
        '<g transform="' + Tt + '">' + text(ink) + '</g></svg>' +
      (lit ? mk(lit, '') : '') +
      mk(through, 'opacity:' + op.toFixed(3));
  }

  if (typeof window !== 'undefined') { window.__moveCounters = countersOf; }

  const MOVES = { maskReveal, stagger, whipPan, slice, zoomThrough };
  window.TEXT_MOVE_NAMES = Object.keys(MOVES);
  window.textMoveHTML = function (el, at) {
    if (!el || !el.move) return '';
    if (at < (el.at || 0)) return '';
    const fn = MOVES[el.move];
    return fn ? fn(el, at) : '';
  };
})();
