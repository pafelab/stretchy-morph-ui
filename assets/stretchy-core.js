/* =====================================================================
   stretchy-core.js  —  spring engine + stretch helpers, no dependencies.
   Three ways to load it (python scripts/add_core.py):
     • inline in a standalone page: assets/starter.html carries it (globals)
     • ES module for React, Vue, Svelte: --module <dest.js> (writes dest.d.ts too)
     • one global, window.Stretchy, for existing sites and CMS: --script <dest.js>
   Loading it touches no DOM, so it is safe to import on a server.
   API summary: references/core-api.md.
   ===================================================================== */

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const RM = typeof matchMedia === 'function' ? matchMedia('(prefers-reduced-motion: reduce)')
  : { matches: true };            // no DOM (server render): nothing animates

/* Global damping multiplier, read on every tick, so changing it retunes running animations.
   Above 1 is calmer, below 1 bouncier: soft 1.8, bouncy 1, stretchy 0.5. */
const DAMPING_PRESETS = { soft: 1.8, bouncy: 1, stretchy: 0.5 };
let dampingScale = 1;
function setDampingScale(x) { dampingScale = typeof x === 'string' ? (DAMPING_PRESETS[x] ?? 1) : x; }
const setBounce = setDampingScale;   // v1 name, same meaning (1.8 soft … 0.5 stretchy)

/* ---------------------------------------------------------------------
   Spring: damped oscillator, semi-implicit Euler, 8 substeps per frame.
   new Spring(x0, {k, c, eps, name, onUpdate(x, v), onRest()})
     .to(t, {k, c})  retarget, keeps velocity (interruptible)
     .set(x)         jump, no animation
     .drag(x, v)     follow a pointer, recording velocity
     .kick(v)        add an impulse (wobble feedback)
     .stop()         halt where it is, keeping x, v and target (teardown)
   x is in whatever unit you like (px, 0..1, degrees). It rests when it is
   within eps of the target and slower than 20 × eps per second. Pick eps to
   match: 0.05 for px springs that only draw, ~0.5 for px springs whose onRest
   triggers logic, 0.001 for 0..1 springs. `name` labels it in test reports.
   --------------------------------------------------------------------- */
class Spring {
  constructor(x, o = {}) {
    this.x = x; this.v = 0; this.t = x;
    this.k = o.k ?? 220; this.c = o.c ?? 18; this.eps = o.eps ?? 0.05; this.name = o.name || '';
    this.cb = o.onUpdate || (() => {}); this.rest = o.onRest || null;
    this.raf = 0; this.rec = null; this.tick = this.tick.bind(this);
  }
  to(t, o) {
    if (o) { if (o.k) this.k = o.k; if (o.c) this.c = o.c; }
    this.t = t;
    if (RM.matches) {             // reduced motion: snap, but still fire onRest
      cancelAnimationFrame(this.raf); this.raf = 0;
      this.x = t; this.v = 0; this.cb(t, 0); this.rest && this.rest(); return this;
    }
    if (!this.raf) { this.last = performance.now(); this.raf = requestAnimationFrame(this.tick); Spring.trace(this, 'start'); }
    else if (this.rec) { this.rec.to = t; this.rec.re++; }
    return this;
  }
  set(x) { cancelAnimationFrame(this.raf); this.raf = 0; Spring.trace(this, 'set'); this.x = this.t = x; this.v = 0; this.cb(x, 0); }
  drag(x, v) { cancelAnimationFrame(this.raf); this.raf = 0; Spring.trace(this, 'drag'); this.x = this.t = x; this.v = v; this.cb(x, v); }
  stop() { cancelAnimationFrame(this.raf); this.raf = 0; Spring.trace(this, 'stop'); }
  kick(v) { if (RM.matches) return; this.v += v; this.to(this.t); }
  tick(now) {
    const dt = Math.max(0, Math.min((now - this.last) / 1000, 1 / 30)); this.last = now;
    const n = 8, h = dt / n, c = this.c * dampingScale;
    for (let i = 0; i < n; i++) {
      const a = -this.k * (this.x - this.t) - c * this.v;
      this.v += a * h; this.x += this.v * h;
    }
    const r = this.rec;
    if (r) {
      if (this.x < r.min) r.min = this.x; if (this.x > r.max) r.max = this.x;
      const span = Math.abs(r.to - r.from) || 1;
      if (!r.near && Math.abs(this.x - this.t) < span * .01 && Math.abs(this.v) < span * .1) r.near = performance.now();
    }
    if (Math.abs(this.x - this.t) < this.eps && Math.abs(this.v) < this.eps * 20) {   // the last snap is under eps: invisible
      this.x = this.t; this.v = 0; this.raf = 0; Spring.trace(this, 'rest');
      this.cb(this.x, 0); this.rest && this.rest(); return;
    }
    this.cb(this.x, this.v);
    this.raf = requestAnimationFrame(this.tick);
  }
  /* Test hook, off unless a page sets globalThis.__stretchyTrace = [] before this script runs:
     then every move appends { name, k, c, from, to, min, max, ms, look, lag, eps, scale, re, hasRest, end },
     and globalThis.__stretchyLive holds the springs still moving (scripts/check_page.py reads both).
     ms: start to rest. look: start to looking settled (within 1 % of the move). lag: look to rest.
     re: how many times it was retargeted on the way. */
  static trace(s, ev) {
    const log = globalThis.__stretchyTrace; if (!Array.isArray(log)) return;
    const live = globalThis.__stretchyLive || (globalThis.__stretchyLive = new Set());
    const now = performance.now();
    if (ev === 'start') {
      s.rec = { from: s.x, to: s.t, min: s.x, max: s.x, t0: now, near: 0, re: 0 }; live.add(s); return;
    }
    const r = s.rec; if (!r) return; s.rec = null; live.delete(s);
    const f = x => Math.round(x * 100) / 100;
    log.push({ name: s.name, k: s.k, c: s.c, from: f(r.from), to: f(r.to), min: f(r.min), max: f(r.max),
               ms: Math.round(now - r.t0), look: Math.round((r.near || now) - r.t0), lag: r.near ? Math.round(now - r.near) : 0,
               eps: s.eps, scale: dampingScale, re: r.re, hasRest: !!s.rest, end: ev });
    if (log.length > 5000) log.splice(0, 1000);
  }
}

if (Array.isArray(globalThis.__stretchyTrace) && !globalThis.__stretchyLive) globalThis.__stretchyLive = new Set();   // test hook

/* ---------------------------------------------------------------------
   edgePair: two springs for the two edges of something that travels
   between slots. The edge facing the direction of travel is stiff, the
   other soft, so the shape stretches on the way and contracts on arrival.
   draw(L, R) receives both edges (left/right or top/bottom).
   Returns { set(a, b), to(a, b), stop() }.
   --------------------------------------------------------------------- */
function edgePair(draw, o = {}) {
  const fast = o.fast || { k: 420, c: 30 }, slow = o.slow || { k: 150, c: 18 }, n = o.name || 'edge pair';
  let L = 0, R = 0;
  const l = new Spring(0, { name: n + ' start edge', onUpdate: x => { L = x; draw(L, R); } });
  const r = new Spring(0, { name: n + ' end edge', onUpdate: x => { R = x; draw(L, R); } });
  return {
    set(a, b) { l.set(a); r.set(b); },
    to(a, b) {
      if (a >= l.t) { r.to(b, fast); l.to(a, slow); }   // moving right/down: R leads
      else { l.to(a, fast); r.to(b, slow); }            // moving left/up: L leads
    },
    stop() { l.stop(); r.stop(); }
  };
}

/* ---------------------------------------------------------------------
   Resync registry: re-measure after fonts load and on resize.
   onResync(f) returns a function that unregisters f.
   --------------------------------------------------------------------- */
const resyncs = [];
const onResync = f => { resyncs.push(f); return () => { const i = resyncs.indexOf(f); if (i >= 0) resyncs.splice(i, 1); }; };
const resyncAll = () => [...resyncs].forEach(f => f());
if (typeof addEventListener === 'function') addEventListener('resize', resyncAll);
if (typeof document !== 'undefined' && document.fonts) document.fonts.ready.then(resyncAll);

/* ---------------------------------------------------------------------
   makeSegmented: segmented control / tab bar with a worm indicator.
   Markup: <div class="seg"><span class="seg-ind"></span><button data-seg>…</button>…</div>
   The root must be position:relative; the indicator absolute, left:0.
   Returns { select(i, anim, notify), index, destroy() }.
   destroy() removes the listeners and stops the indicator where it is.
   --------------------------------------------------------------------- */
function makeSegmented(root, { attr = 'aria-pressed', initial = 0, onChange } = {}) {
  const btns = $$('[data-seg]', root), ind = $('.seg-ind', root); let cur = -1, box = [];
  const ac = new AbortController(), sig = { signal: ac.signal };   // destroy() removes every listener
  /* The selected look (.on, a light label) arrives with the indicator and leaves with it: on the first
     frame the indicator covers the button, off the first frame the button's centre is uncovered.
     Switched at click instead, a light label sits on the light track while the worm is on its way
     (arriving) or after it has left (departing). Give `.on` the colour transition, not the button. */
  const lit = new Set();
  const measure = () => { box = btns.map(b => [b.offsetLeft, b.offsetLeft + b.offsetWidth]); };
  const ep = edgePair((L, R) => {
    ind.style.transform = `translateX(${L}px)`; ind.style.width = Math.max(0, R - L) + 'px';
    for (const j of lit) {
      const m = (box[j][0] + box[j][1]) / 2;
      if (j !== cur && (L > m || R < m)) { btns[j].classList.remove('on'); lit.delete(j); }
    }
    if (cur >= 0 && !lit.has(cur) && L <= box[cur][0] + 2 && R >= box[cur][1] - 2) { btns[cur].classList.add('on'); lit.add(cur); }
  }, { name: 'segmented' });
  function select(i, anim = true, notify = true) {
    if (i === cur) return; cur = i; measure();
    btns.forEach((b, j) => {
      b.setAttribute(attr, String(j === i));
      if (attr === 'aria-selected') b.tabIndex = j === i ? 0 : -1;
    });
    const [a, b] = box[i]; anim ? ep.to(a, b) : ep.set(a, b);
    if (notify && onChange) onChange(i, btns[i]);
  }
  btns.forEach((b, i) => b.addEventListener('click', () => select(i), sig));
  root.addEventListener('keydown', e => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
    e.preventDefault(); const n = (cur + d + btns.length) % btns.length; select(n); btns[n].focus();
  }, sig);
  select(initial, false, false);
  const off = onResync(() => { measure(); ep.set(box[cur][0], box[cur][1]); });
  return { select, get index() { return cur; }, destroy() { ac.abort(); off(); ep.stop(); } };
}

/* ---------------------------------------------------------------------
   makeAccordion: elastic accordion. The panel's height overshoots and
   settles (the hero), its content lags like something shaken in a box,
   the opened card drifts apart from its neighbours, the cards below
   squash a little as they are pushed, and the chevron flips with a pop.
   Works on two kinds of markup, items being direct children of root:
     <details>  <summary>…</summary> any content </details>   (enhanced in
       place: content is wrapped in .acc-panel > .acc-in; a `name` group
       becomes single mode, since the browser would close siblings with
       no animation)
     <div class="acc-item"> <button class="acc-btn" aria-controls>…</button>
       <div class="acc-panel"><div class="acc-in">…</div></div> </div>
   A chevron is any [data-acc-chev] or svg inside the header.
   Closed panels stay searchable with find-in-page: a panel is inert only
   while it closes; once closed, <details> hides it natively and button
   markup gets hidden="until-found", which a search hit opens (beforematch).
   Options: single (one open at a time; default true, or false for details
   without a name), initial (index or array), gap (px each opened card
   moves away from its neighbours, 0 = off), squash (pushed-card squash),
   onChange(openIndexes).
   Returns { open(i), close(i), toggle(i), openIndexes, single, destroy() }.
   destroy() removes the listeners and stops the springs, leaving the
   current inline styles in place: call it when a framework unmounts the
   container.
   --------------------------------------------------------------------- */
function makeAccordion(root, { single, initial = [], gap = 0, squash = true, onChange } = {}) {
  const items = $$(':scope > details, :scope > .acc-item', root);
  const isDet = items[0] && items[0].tagName === 'DETAILS';
  if (single === undefined) single = !isDet || items.some(d => d.hasAttribute('name'));
  const ac = new AbortController(), sig = { signal: ac.signal };   // destroy() removes every listener
  const st = items.map((item, i) => {
    let header, panel, inner;
    if (item.tagName === 'DETAILS') {
      header = $(':scope > summary', item);
      if (item.hasAttribute('name')) { item.dataset.accName = item.getAttribute('name'); item.removeAttribute('name'); }
      panel = $(':scope > .acc-panel', item);
      if (!panel) {
        panel = document.createElement('div'); panel.className = 'acc-panel';
        inner = document.createElement('div'); inner.className = 'acc-in';
        [...item.childNodes].forEach(n => { if (n !== header) inner.appendChild(n); });
        panel.appendChild(inner); item.appendChild(panel);
      }
    } else {
      header = $('.acc-btn', item); panel = $('.acc-panel', item);
    }
    inner = inner || $('.acc-in', panel) || panel.firstElementChild;
    panel.style.overflow = 'hidden'; panel.style.height = '0px';
    inner.style.display = 'flow-root';                                   // flow-root: child margins count
    const chev = $('[data-acc-chev]', header) || $('svg', header);
    const s = { item, header, panel, inner, chev, open: false, det: item.tagName === 'DETAILS', expect: item.open };
    let rot = 0, pop = 0;
    const drawChev = () => { if (chev) chev.style.transform = `rotate(${rot}deg) scale(${1 + pop * .22},${1 - pop * .22})`; };
    s.h = new Spring(0, { k: 210, c: 14, eps: .5, name: 'accordion height',
      onUpdate: (h, v) => {
        // A closing panel lands on a floor at 0 instead of ringing back open
        // (any global damping scale below 1 can make the closing spring underdamped).
        if (!s.open && h <= 0 && v < 0) { s.h.x = 0; s.h.v = 0; h = v = 0; }
        panel.style.height = Math.max(0, h) + 'px';
        inner.style.transform = `translateY(${clamp(-v * .012, -10, 10)}px)`;
        if (squash) drawPush();
      },
      onRest: () => {                       // re-check: also fires after an open, or a close that was interrupted
        if (s.open) return;
        panel.style.height = '0px';
        if (s.det) { if (item.open) detOpen(s, false); }
        else panel.setAttribute('hidden', 'until-found');
        panel.inert = false;                // closed and hidden, but still found by find-in-page
      } });
    s.sep = new Spring(0, { k: 260, c: 18, eps: .001, name: 'accordion gap', onUpdate: x => {
      if (!gap) return;
      item.style.marginTop = i > 0 ? x * gap + 'px' : '';
      item.style.marginBottom = i < items.length - 1 ? x * gap + 'px' : '';
    } });
    s.rot = new Spring(0, { k: 300, c: 15, eps: .1, name: 'accordion chevron', onUpdate: x => { rot = x; drawChev(); } });
    s.pop = new Spring(0, { k: 420, c: 14, eps: .001, name: 'accordion chevron pop', onUpdate: x => { pop = x; drawChev(); } });
    if (!s.det) {
      header.setAttribute('aria-expanded', 'false');
      panel.setAttribute('hidden', 'until-found');
      panel.addEventListener('beforematch', () => toggle(i, true), sig);   // a search hit opens it
    }
    if (squash) item.style.transformOrigin = '50% 0';                    // once, not per frame
    return s;
  });

  /* Remember what we set, so the async toggle event can tell our changes from external ones. */
  function detOpen(s, v) { s.expect = v; s.item.open = v; }

  /* Pushed cards: each card below a moving panel squashes by the sum of the
     panels' height velocities above it (pushed down = flatter, pulled up = taller). */
  function drawPush() {
    let v = 0;
    st.forEach(s => {
      const y = clamp(v / 30000, -.04, .04);
      const t = Math.abs(y) < .001 ? '' : `scale(${1 + y * .5},${1 - y})`;
      if (t !== s.pushT) { s.pushT = t; s.item.style.transform = t; }   // write only when it changes
      v += s.h.v;
    });
  }

  function setOpen(i, on, anim = true) {
    const s = st[i]; if (!s || s.open === on) return;
    s.open = on;                                                   // state first: under reduced motion
    s.item.classList.toggle('open', on);                           // to() calls onRest synchronously
    if (!s.det) s.header.setAttribute('aria-expanded', String(on));
    if (on) {
      s.panel.inert = false; s.panel.removeAttribute('hidden');
      if (s.det && !s.item.open) detOpen(s, true);                 // render the content before measuring
      const H = s.inner.offsetHeight;
      anim ? s.h.to(H, { k: 210, c: 14 }) : s.h.set(H);            // underdamped: visible overshoot
    } else {
      s.panel.inert = true;                                        // no focus into a closing panel
      anim ? s.h.to(0, { k: 260, c: 30 }) : (s.h.set(0), s.h.rest());  // ζ≈.93: no ringing back open at scale .5
    }
    anim ? s.sep.to(on ? 1 : 0) : s.sep.set(on ? 1 : 0);
    anim ? s.rot.to(on ? 180 : 0) : s.rot.set(on ? 180 : 0);
    if (anim) s.pop.kick(on ? 7 : -5);
  }
  const openIndexes = () => st.map((s, i) => s.open ? i : -1).filter(i => i >= 0);
  function toggle(i, on = !st[i].open, anim = true) {
    if (on && single) st.forEach((s, j) => j !== i && setOpen(j, false, anim));
    setOpen(i, on, anim);
    onChange && onChange(openIndexes());
  }

  st.forEach((s, i) => {
    s.header.addEventListener('click', e => { e.preventDefault(); toggle(i); }, sig);
    if (s.det) s.item.addEventListener('toggle', () => {        // find-in-page, #hash, other scripts
      if (s.item.open === s.expect) return;                      // our own change, possibly already superseded
      s.expect = s.item.open; toggle(i, s.item.open, s.item.open);
    }, sig);
  });
  root.addEventListener('keydown', e => {
    const i = st.findIndex(s => s.header === e.target); if (i < 0) return;
    const n = st.length, to = { ArrowDown: (i + 1) % n, ArrowUp: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault(); st[to].header.focus();
  }, sig);

  /* Re-measure open panels when their content or width changes. */
  const remeasure = () => st.forEach(s => {
    if (!s.open) return;
    const H = s.inner.offsetHeight; if (Math.abs(H - s.h.t) < 1) return;
    s.h.raf ? s.h.to(H) : s.h.set(H);
  });
  let ro = null, off = () => {};
  if (window.ResizeObserver) { ro = new ResizeObserver(remeasure); st.forEach(s => ro.observe(s.inner)); }
  else off = onResync(remeasure);          // the observer already covers resize and late fonts

  const init = new Set([].concat(initial));
  st.forEach((s, i) => { if (init.has(i) || (s.det && s.item.open)) { if (s.det) detOpen(s, false); init.add(i); } });
  [...init].slice(0, single ? 1 : undefined).forEach(i => setOpen(i, true, false));

  return {
    open: i => toggle(i, true), close: i => toggle(i, false), toggle: i => toggle(i),
    get openIndexes() { return openIndexes(); },
    get single() { return single; },
    set single(x) { single = x; if (x) openIndexes().slice(1).forEach(i => setOpen(i, false)); },
    destroy() { ac.abort(); if (ro) ro.disconnect(); off(); st.forEach(s => [s.h, s.sep, s.rot, s.pop].forEach(x => x.stop())); }
  };
}

/* ---------------------------------------------------------------------
   Deformation helpers
   --------------------------------------------------------------------- */

/* Volume preservation: when width changes with velocity v (px/s), return a
   scale for the other axis. Keep lo/hi tight (≈0.93..1.07) for controls. */
const volumeScale = (v, k = 9000, lo = 0.93, hi = 1.07) => clamp(1 - v / k, lo, hi);

/* Stretch along a direction of travel. Returns a transform fragment that
   lengthens along (vx, vy) and thins across it while keeping content upright. */
function alongVelocity(vx, vy, { max = 0.35, div = 3400, thin = 0.45 } = {}) {
  const sp = Math.hypot(vx, vy); if (sp < 40) return '';
  const a = Math.atan2(vy, vx) * 180 / Math.PI, s = Math.min(max, sp / div);
  return `rotate(${a}deg) scale(${1 + s},${1 - s * thin}) rotate(${-a}deg)`;
}

/* Bulging edges for big moving surfaces (draw the surface as an SVG path).
   b = edgeBulge(v): the middle lags behind the direction of motion. */
const edgeBulge = (v, k = 0.05, max = 56) => clamp(-v * k, -max, max);
/* Surface anchored left, moving right edge (sidebar). */
const rightEdgePath = (w, h, b) => `M0 0H${w}Q${w + b} ${h / 2} ${w} ${h}H0Z`;
/* Surface anchored bottom, moving top edge with rounded corners (sheet).
   `extra` extends below so an upward overshoot never shows a gap. */
const topEdgePath = (w, h, r, b, extra = 60) =>
  `M0 ${r}Q0 0 ${r} 0Q${w / 2} ${b} ${w - r} 0Q${w} 0 ${w} ${r}V${h + extra}H0Z`;

/* ---------------------------------------------------------------------
   flipReorder: animate a list reorder with springs that keep velocity,
   stretching items vertically while they move.
   els: the items; mutate(): reorders the DOM.
   --------------------------------------------------------------------- */
function flipReorder(els, mutate) {
  const first = els.map(e => e.getBoundingClientRect().top);
  mutate();
  const last = els.map(e => e.getBoundingClientRect().top);          // read all, then write all: one reflow
  els.forEach((e, i) => {
    if (!e._flip) e._flip = new Spring(0, { k: 230, c: 20, name: 'flip reorder', onUpdate: (y, v) => {
      e.style.transform = `translateY(${y}px) scale(${1 - Math.min(.05, Math.abs(v) / 14000)},${1 + Math.min(.14, Math.abs(v) / 5000)})`;
    } });
    e._flip.drag(e._flip.x + first[i] - last[i], e._flip.v); e._flip.to(0);
  });
}

/* ---------------------------------------------------------------------
   throwTo: lift a clone of `fromEl` off the page, shrink it into a round
   chip and throw it along an arc into `toEl` (add-to-cart, save-to-folder,
   send-to-inbox…). Time-based so the arc is predictable; stretch comes from
   the frame-to-frame velocity. `container` must be position:relative and
   contain both elements. The clone is hidden from assistive tech.
   --------------------------------------------------------------------- */
function throwTo({ container, fromEl, toEl, background = 'transparent', duration = 800,
                   arc = 90, endSize = 30, startRadius = 20, pad = 20, onArrive = () => {} }) {
  if (RM.matches) { onArrive(); return; }
  const easeIO = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const easeOut = t => 1 - Math.pow(1 - t, 3);
  const sr = container.getBoundingClientRect(), a = fromEl.getBoundingClientRect(), c = toEl.getBoundingClientRect();
  const x0 = a.left + a.width / 2 - sr.left, y0 = a.top + a.height / 2 - sr.top;
  const x1 = c.left + c.width / 2 - sr.left, y1 = c.top + c.height / 2 - sr.top;
  const w0 = a.width + pad, h0 = a.height + pad;
  const cx = x0 + (x1 - x0) * .35, cy = Math.min(y0, y1) - arc, t0 = performance.now();
  const el = document.createElement('div');
  Object.assign(el.style, {
    position: 'absolute', left: 0, top: 0, zIndex: 5, display: 'grid', placeItems: 'center',
    overflow: 'hidden', pointerEvents: 'none', background, borderRadius: startRadius + 'px',
    boxShadow: '0 16px 30px -12px rgba(20,10,60,.5)', transition: 'opacity .16s'
  });
  el.setAttribute('aria-hidden', 'true'); el.inert = true;            // a moving picture, not content
  const clone = fromEl.cloneNode(true); clone.removeAttribute('style'); clone.removeAttribute('id');
  Object.assign(clone.style, { width: '84%', height: '84%' });
  el.appendChild(clone); container.appendChild(el);
  let px = x0, py = y0, pt = t0, st = 0, ang = 0;
  (function frame(now) {
    const t = clamp((now - t0) / duration, 0, 1);
    const lift = Math.sin(clamp(t / .14, 0, 1) * Math.PI / 2) * (1 - clamp((t - .14) / .3, 0, 1));
    const u = easeIO(clamp((t - .1) / .9, 0, 1)), s = easeOut(clamp((t - .08) / .72, 0, 1));
    const bx = (1 - u) * (1 - u) * x0 + 2 * u * (1 - u) * cx + u * u * x1;
    const by = (1 - u) * (1 - u) * y0 + 2 * u * (1 - u) * cy + u * u * y1 - lift * 12;
    const dt = Math.max(1, now - pt), vx = (bx - px) / dt * 1000, vy = (by - py) / dt * 1000;
    px = bx; py = by; pt = now;
    const sp = Math.hypot(vx, vy);
    st = st * .7 + Math.min(.34, sp / 3400) * .3; if (sp > 40) ang = Math.atan2(vy, vx) * 180 / Math.PI;
    const sc = 1 + lift * .08;
    el.style.width = lerp(w0, endSize, s) + 'px'; el.style.height = lerp(h0, endSize, s) + 'px';
    el.style.borderRadius = lerp(startRadius, endSize / 2, s) + 'px';
    el.style.transform = `translate(${bx}px,${by}px) translate(-50%,-50%) rotate(${ang}deg) scale(${(1 + st) * sc},${(1 - st * .45) * sc}) rotate(${-ang}deg)`;
    if (t < 1) requestAnimationFrame(frame);
    else { el.style.opacity = 0; el.style.transform += ' scale(.4)'; setTimeout(() => el.remove(), 180); onArrive(); }
  })(t0);
}

/* Restart a CSS keyframe animation (e.g. a ring pulse on arrival). */
function replayClass(el, cls) { el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); }
