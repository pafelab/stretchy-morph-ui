#!/usr/bin/env python3
"""
Smoke-test a stretchy UI page in a headless browser and capture its motion frame by frame.

Usage:
  python check_page.py PAGE.html|URL [--out DIR] [--frames "[ACTION:]SELECTOR[@CLIP]" ...]
                                  [--step 32] [--max-frames 40] [--hold 96] [--widths 1280,390]
                                  [--jumps SELECTOR ...] [--no-jumps] [--no-sweep] [--no-keys] [--no-dark]
                                  [--browser chromium|firefox|webkit] [--channel chromium|msedge|chrome]
  --out defaults to stretchy-check/STEM under the system temp directory (STEM = parent folder + "-" +
  page file name, e.g. assets-starter; or "page" for a URL).

Every width: JavaScript and console errors (failed web-font loads and /favicon.ico are ignored),
horizontal overflow with the outermost offending elements, visible controls whose centre is covered
by another element (an opacity-0 blocker is the classic "invisible layer steals the click" bug), and a
full-page screenshot.

First width only:
  * jump strips and --frames contact sheets (below);
  * keyboard: in every tab list, radio group and segmented bar, ArrowRight (then ArrowDown) on the
    selected item must move focus or selection; groups where nothing moves are reported;
  * sweep: every visible control (buttons, tabs, radios, switches, summaries, checkboxes) is clicked
    once, with normal motion and again under prefers-reduced-motion, and errors from either are reported;
  * spring metrics, for pages that use the stretchy core: slow settles, onRest firing long after a
    spring looks settled (raise eps), sizes that dip below 0, springs still moving at the end;
  * a dark-theme screenshot (prefers-color-scheme: dark) with its own error check.

Page time is deterministic while frames are captured: the page clock (timers, requestAnimationFrame,
performance.now, Date) and its CSS animations advance exactly --step ms per frame and stand still while
each screenshot is taken. A strip therefore shows the same slices of motion on any machine, from the
input until nothing has moved for --hold ms (no spring of the stretchy core and no CSS animation running;
on pages without the core, an unchanged picture), at most --max-frames rows, arrival and settle included.

Jump strips: for every group of selection controls (a tablist, a radiogroup, a makeSegmented bar
([data-seg]), or the parent of [role=tab] / [role=radio] buttons) it selects the first item, clicks the
last one and saves jump_N.png, one frame per row. LOOK at every strip; the script cannot judge them:
  * the clicked item must stay readable in every row, and so must the item the indicator leaves
    (a light label must not linger on a light surface, before arrival or after departure);
  * the indicator must pass over the items it crosses (under their labels only), not hide behind
    their surfaces and show only in the gaps.
Add selectors with --jumps (elements inside one parent form a group), skip with --no-jumps.

--frames runs one interaction and stitches its frames into a contact sheet, cropped to CLIP (or the
element's closest .stage, or the viewport). ACTION is click (default), hover, drag(DX,DY) or key(NAME):
  --frames "#tabs button:nth-child(3)@.stage"      --frames "hover:#toolbar button:nth-child(2)"
  --frames "drag(-160,0):#swipe .row@#swipe"       --frames "key(ArrowRight):#tabs [aria-selected=true]"

Exit code 1 if errors, overflow, click blockers or dead arrow keys were found. Frames, strips and
spring metrics are for your eyes and never change the exit code. Needs Playwright 1.45 or later.
"""
import argparse
import pathlib
import re
import sys
import tempfile

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright is not installed. Run: pip install playwright && playwright install chromium")
    sys.exit(2)

BLOCKERS_JS = r"""() => {
  const opacityChain = e => { let o = 1; while (e && e.nodeType === 1) { o *= parseFloat(getComputedStyle(e).opacity); e = e.parentElement; } return o; };
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).join('.') : '');
  const sel = 'button,a[href],input,select,textarea,[role=button],[role=tab],[role=switch],[role=slider],[role=radio],[role=option],[role=menuitem]';
  const out = [];
  for (const b of document.querySelectorAll(sel)) {
    if (b.closest('[inert]')) continue;
    const r = b.getBoundingClientRect(); if (r.width < 4 || r.height < 4) continue;
    const cs = getComputedStyle(b); if (cs.visibility === 'hidden' || cs.display === 'none' || cs.pointerEvents === 'none') continue;
    if (opacityChain(b) < 0.05) continue;
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue;
    const t = document.elementFromPoint(x, y);
    if (!t || b.contains(t) || t.contains(b)) continue;
    // ignore labels wrapping their own input
    if (t.closest('label') && t.closest('label').contains(b)) continue;
    out.push({ control: name(b), blocker: name(t), blockerOpacity: +opacityChain(t).toFixed(2) });
  }
  return out;
}"""

OVERFLOW_JS = r"""() => {
  const W = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth <= W + 1) return { scrollWidth: document.documentElement.scrollWidth, offenders: [] };
  const clipped = e => { for (let p = e.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'hidden' || o === 'clip' || o === 'auto' || o === 'scroll') return true; } return false; };
  const bad = [...document.body.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > W + 1 && !clipped(e); });
  const outer = bad.filter(e => !bad.includes(e.parentElement));
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).join('.') : '');
  return { scrollWidth: document.documentElement.scrollWidth, offenders: outer.slice(0, 8).map(e => name(e) + ' right=' + Math.round(e.getBoundingClientRect().right)) };
}"""

# Test hooks, installed before the page's own scripts: the stretchy core records one entry per spring move
# when __stretchyTrace exists, and inline writes of a negative width, height or radius (which the browser
# ignores, freezing the old size for that frame) are collected in __stretchyNegative.
TRACE_INIT = r"""(() => {
  globalThis.__stretchyTrace = [];
  const bad = globalThis.__stretchyNegative = [];
  const SIZE = /^(width|height|minWidth|minHeight|maxWidth|maxHeight|flexBasis|borderRadius)$/;
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  for (const C of [globalThis.HTMLElement, globalThis.SVGElement]) {
    const d = C && Object.getOwnPropertyDescriptor(C.prototype, 'style');
    if (!d || !d.get) continue;
    const cache = new WeakMap();
    Object.defineProperty(C.prototype, 'style', { configurable: true, enumerable: d.enumerable,
      get() {
        const real = d.get.call(this); let px = cache.get(real);
        if (!px) {
          const el = this;
          px = new Proxy(real, {
            get(t, k) { const v = Reflect.get(t, k, t); return typeof v === 'function' ? v.bind(t) : v; },
            set(t, k, v) {
              if (typeof k === 'string' && SIZE.test(k) && /^\s*-\d*\.?\d/.test(String(v)) && bad.length < 200) bad.push(name(el) + ' ' + k);
              return Reflect.set(t, k, v, t);
            } });
          cache.set(real, px);
        }
        return px;
      },
      set(v) { d.set.call(this, v); } });
  }
})();"""

CONTROLS = ('button,[role=button],[role=tab],[role=radio]:not(input),[role=switch],[role=menuitem],[role=option],'
            'summary,input[type=checkbox],input[type=radio]')
SWEEP_JS = r"""async ([sel, max]) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  document.addEventListener('submit', e => e.preventDefault(), true);        // stay on this page
  const visible = e => { if (!e.isConnected || e.disabled || e.closest('[inert]')) return false;
    const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return r.width >= 4 && r.height >= 4 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const els = [...document.querySelectorAll(sel)].filter(visible).slice(0, max);
  let n = 0;
  for (const e of els) { if (!visible(e)) continue; try { e.click(); n++; } catch (_) {} await sleep(70); }
  await sleep(1500);
  return n;
}"""

GROUPS_DEFAULT = '[role="tab"], button[role="radio"], [role="radio"]:not(input), [data-seg]'
MARK_GROUPS_JS = r"""([sel, tag]) => {
  // Group visible controls by tablist / radiogroup, else by parent; tag each group and its items; return item counts.
  const groups = new Map();
  for (const e of document.querySelectorAll(sel)) {
    if (e.closest('[inert]') || e.disabled) continue;
    const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    if (r.width < 8 || r.height < 8 || cs.visibility === 'hidden' || cs.display === 'none') continue;
    const g = e.closest('[role=tablist],[role=radiogroup]') || e.parentElement;
    if (!groups.has(g)) groups.set(g, []);
    if (!groups.get(g).includes(e)) groups.get(g).push(e);
  }
  const counts = [];
  for (const [g, list] of groups) {
    if (list.length < 2) continue;
    g.setAttribute(`data-${tag}-group`, counts.length);
    list.forEach((e, i) => e.setAttribute(`data-${tag}-item`, counts.length + ':' + i));
    counts.push(list.length);
  }
  return counts;
}"""
UNMARK_JS = r"""(tag) => document.querySelectorAll(`[data-${tag}-group],[data-${tag}-item]`).forEach(e => {
  e.removeAttribute(`data-${tag}-group`); e.removeAttribute(`data-${tag}-item`); })"""
GROUP_LABEL_JS = ("e => e.getAttribute('aria-label') || (e.id ? '#' + e.id : e.className && '.' + String(e.className).split(' ')[0])"
                  " || e.tagName.toLowerCase()")
SELECTED_JS = r"""([tag, g]) => { const items = [...document.querySelectorAll(`[data-${tag}-item^="${g}:"]`)];
  const i = items.findIndex(e => ['aria-selected', 'aria-checked', 'aria-pressed'].some(a => e.getAttribute(a) === 'true') || e.checked);
  return Math.max(0, i); }"""
STATE_JS = r"""([tag, g]) => { const items = [...document.querySelectorAll(`[data-${tag}-item^="${g}:"]`)];
  return JSON.stringify([items.indexOf(document.activeElement), items.map(e => ['aria-selected', 'aria-checked', 'aria-pressed']
    .map(a => e.getAttribute(a)).concat([!!e.checked]))]); }"""

# Web Animations stepping: CSS transitions and keyframes stand still and advance only with the page clock.
STEP_CSS_JS = r"""(ms) => { for (const a of document.getAnimations()) { try {
  if (a.playState === 'finished' || a.playState === 'idle') continue;
  if (!a.__stepped) { a.__stepped = true; a.pause(); } else a.currentTime = (a.currentTime || 0) + ms;
} catch (e) {} } }"""
RELEASE_CSS_JS = r"""() => { for (const a of document.getAnimations()) { try { if (a.__stepped) { a.__stepped = false; a.play(); } } catch (e) {} } }"""

FONT_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")
FONT_EXTS = (".woff", ".woff2", ".ttf", ".otf")


class Stepper:
    """Freeze page time; step() advances the JS clock and CSS animations by exactly `ms`."""
    def __init__(self, page, ms):
        self.page, self.ms = page, ms

    def __enter__(self):
        # Python's clock API takes seconds. Pause just ahead of the page's time; the clock may already be a
        # little further than the page last reported, so step further ahead until it accepts.
        for ahead in (5, 50, 250, 1000, 5000):
            try:
                self.page.clock.pause_at((self.page.evaluate("Date.now()") + ahead) / 1000)
                break
            except Exception:
                if ahead == 5000:
                    raise
        self.page.evaluate(STEP_CSS_JS, 0)                      # pause what is already running
        return self

    def step(self):
        self.page.clock.run_for(self.ms)
        self.page.evaluate(STEP_CSS_JS, self.ms)

    def __exit__(self, *exc):
        try:
            self.page.evaluate(RELEASE_CSS_JS)
        finally:
            self.page.clock.resume()


ACTIVE_JS = r"""(clip) => {
  // [springs still visibly moving (null when the page has no stretchy core), CSS animations running inside clip]
  // A spring counts until it is within half a pixel (or 0.2 % of its move, for 0..1 springs) and nearly still.
  const live = globalThis.__stretchyLive;
  let springs = null;
  if (live) {
    springs = 0;
    for (const s of live) {
      const span = s.rec ? Math.abs(s.rec.to - s.rec.from) || 1 : 1, tol = Math.min(0.5, span * 0.002);
      if (Math.abs(s.x - s.t) > tol || Math.abs(s.v) > tol * 20) springs++;
    }
  }
  let css = 0;
  for (const a of document.getAnimations()) { try {
    const t = a.effect && a.effect.getComputedTiming();
    if (!t || a.playState === 'finished' || a.playState === 'idle') continue;
    if (!(t.endTime === Infinity || (a.currentTime || 0) < t.endTime)) continue;
    const el = a.effect.target;
    if (clip && el && el.getBoundingClientRect) {            // a spinner elsewhere on the page does not count
      const r = el.getBoundingClientRect();
      if (r.right < clip.x || r.left > clip.x + clip.width || r.bottom < clip.y || r.top > clip.y + clip.height) continue;
    }
    css++;
  } catch (e) {} }
  return [springs, css];
}"""


def run_until_still(page, stp, shoot, max_frames, hold_steps, during=None, clip=None):
    """Screenshot and step until nothing has moved for hold_steps steps (no spring of the stretchy core and no CSS
    animation running; on pages without the core, identical pictures), or max_frames. `during(i)` runs before step i."""
    frames = [shoot()]
    quiet = 0
    busy = getattr(during, "steps", 0)
    for i in range(1, max_frames):
        if during:
            during(i)
        stp.step()
        png = shoot()
        springs, css = page.evaluate(ACTIVE_JS, clip)
        calm = css == 0 and (springs == 0 if springs is not None else png == frames[-1])
        quiet = quiet + 1 if calm else 0
        frames.append(png)
        if quiet >= hold_steps and i >= busy and len(frames) >= 4:
            return frames[:len(frames) - (hold_steps - 1)]     # one copy of the settled picture
    return frames


def settle(page, timeout=3000):
    """Wait (page clock running) until no spring of the stretchy core is visibly moving, at most `timeout` ms."""
    waited = 0
    while waited < timeout:
        springs, _ = page.evaluate(ACTIVE_JS, None)
        if not springs:
            return
        page.wait_for_timeout(100)
        waited += 100


def contact_sheet(pngs, out_path, cols=2, scale=0.5):
    from PIL import Image
    import io
    ims = [Image.open(io.BytesIO(b)).convert("RGB") for b in pngs]
    w, h = ims[0].size
    tw, th = max(1, int(w * scale)), max(1, int(h * scale))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, th * rows), "white")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    sheet.save(out_path)


def stack_strip(pngs, out_path, gap=4):
    from PIL import Image
    import io
    ims = [Image.open(io.BytesIO(b)).convert("RGB") for b in pngs]
    w = max(i.width for i in ims)
    sheet = Image.new("RGB", (w, sum(i.height for i in ims) + gap * (len(ims) - 1)), (128, 128, 128))
    y = 0
    for im in ims:
        sheet.paste(im, (0, y))
        y += im.height + gap
    sheet.save(out_path)


def has_pillow():
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


ACTION = re.compile(r'^(?:(click|hover)|drag\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)|key\(([^)]+)\)):(.+)$')


def parse_action(spec):
    """'[ACTION:]SELECTOR[@CLIP]' -> (kind, arg, selector, clip)."""
    m = ACTION.match(spec)
    if m:
        kind = m.group(1) or ('drag' if m.group(2) is not None else 'key')
        arg = (int(m.group(2)), int(m.group(3))) if kind == 'drag' else m.group(4)
        rest = m.group(5)
    else:
        kind, arg, rest = 'click', None, spec
    sel, _, clip = rest.partition('@')
    return kind, arg, sel.strip(), clip.strip()


def clip_box(page, target, clip_sel):
    if clip_sel:
        box = page.locator(clip_sel).first.bounding_box()
    else:
        box = target.evaluate("e => { const s = e.closest('.stage') || document.documentElement; const r = s.getBoundingClientRect(); return {x:r.left,y:r.top,width:r.width,height:r.height}; }")
    vp = page.viewport_size
    x, y = max(0, box["x"]), max(0, box["y"])
    return {"x": x, "y": y, "width": max(1, min(box["width"], vp["width"] - x)), "height": max(1, min(box["height"], vp["height"] - y))}


def capture_frames(page, spec, out_dir, idx, step, max_frames, hold_steps):
    kind, arg, sel, clip_sel = parse_action(spec)
    target = page.locator(sel).first
    target.scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    settle(page)
    clip = clip_box(page, target, clip_sel)
    b = target.bounding_box()
    cx, cy = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    if kind == 'key':
        target.focus()
    if kind == 'drag':
        page.mouse.move(cx, cy)
    shoot = lambda: page.screenshot(clip=clip)
    during = None
    with Stepper(page, step) as stp:
        if kind == 'click':
            page.mouse.click(cx, cy)
        elif kind == 'hover':
            page.mouse.move(cx, cy)
        elif kind == 'key':
            page.keyboard.press(arg)
        else:                                                   # drag: move over ~10 steps, then release
            dx, dy = arg
            n = 10
            page.mouse.down()

            def during(i):
                if i <= n:
                    page.mouse.move(cx + dx * i / n, cy + dy * i / n)
                if i == n + 1:
                    page.mouse.up()
            during.steps = n + 2
        frames = run_until_still(page, stp, shoot, max_frames, hold_steps, during, clip)
    page.wait_for_timeout(400)
    out = out_dir / f"frames{idx}_sheet.png"
    contact_sheet(frames, out)
    return out.name, len(frames)


def capture_jumps(page, selector, out_dir, step, max_frames, hold_steps, limit=12):
    counts = page.evaluate(MARK_GROUPS_JS, [selector, "jump"])[:limit]
    saved, failed = [], []
    for g, n in enumerate(counts):
        try:
            group = page.locator(f'[data-jump-group="{g}"]')
            group.scroll_into_view_if_needed()
            first, last = page.locator(f'[data-jump-item="{g}:0"]'), page.locator(f'[data-jump-item="{g}:{n - 1}"]')
            was = page.evaluate(SELECTED_JS, ["jump", g])      # put it back afterwards (a strip of a global
            fb = first.bounding_box()                           # setting must not change the rest of the run)
            page.mouse.click(fb["x"] + fb["width"] / 2, fb["y"] + fb["height"] / 2)
            page.wait_for_timeout(300)
            settle(page)                                        # start from a still page
            box, lb, vp, pad = group.bounding_box(), last.bounding_box(), page.viewport_size, 12
            clip = {"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad)}
            clip["width"] = min(box["width"] + 2 * pad, vp["width"] - clip["x"])
            clip["height"] = min(box["height"] + 2 * pad, vp["height"] - clip["y"])
            with Stepper(page, step) as stp:
                page.mouse.click(lb["x"] + lb["width"] / 2, lb["y"] + lb["height"] / 2)
                frames = run_until_still(page, stp, lambda: page.screenshot(clip=clip), max_frames, hold_steps, clip=clip)
            page.wait_for_timeout(300)
            if was != n - 1:
                wb = page.locator(f'[data-jump-item="{g}:{was}"]').bounding_box()
                page.mouse.click(wb["x"] + wb["width"] / 2, wb["y"] + wb["height"] / 2)
                page.wait_for_timeout(700)
            out = out_dir / f"jump_{g}.png"
            stack_strip(frames, out)
            saved.append(f"{group.evaluate(GROUP_LABEL_JS)}: {out.name} ({len(frames)} rows, {step} ms apart)")
        except Exception as e:                                  # keep going with the other groups
            failed.append(f"group {g}: could not capture ({e.__class__.__name__}: {str(e).splitlines()[0][:120]})")
    page.evaluate(UNMARK_JS, "jump")
    return saved, failed


def check_keys(page, selector, limit=24):
    """Groups where arrow keys move neither focus nor selection."""
    counts = page.evaluate(MARK_GROUPS_JS, [selector, "key"])[:limit]
    dead = []
    for g, n in enumerate(counts):
        try:
            start = page.evaluate(SELECTED_JS, ["key", g])
            keys = ("ArrowRight", "ArrowDown") if start < n - 1 else ("ArrowLeft", "ArrowUp")
            moved = False
            for key in keys:
                page.locator(f'[data-key-item="{g}:{start}"]').focus()
                before = page.evaluate(STATE_JS, ["key", g])
                page.keyboard.press(key)
                page.wait_for_timeout(150)
                if page.evaluate(STATE_JS, ["key", g]) != before:
                    moved = True
                    break
            if not moved:
                dead.append(page.locator(f'[data-key-group="{g}"]').evaluate(GROUP_LABEL_JS) + f" ({'/'.join(keys)} did nothing)")
        except Exception:
            continue
    page.evaluate(UNMARK_JS, "key")
    return dead, len(counts)


def spring_report(page):
    """Lines about the springs the page ran (empty when the page does not use the stretchy core)."""
    data = page.evaluate("""() => ({ log: globalThis.__stretchyTrace || [], live: [...(globalThis.__stretchyLive || [])]
      .map(s => s.name || `k ${s.k} c ${s.c}`), scale: typeof dampingScale === 'number' ? dampingScale : 1 })""")
    log, live = data["log"], data["live"]
    if not log and not live:
        return []
    zeta = lambda t: t["c"] * t.get("scale", data["scale"]) / (2 * max(t["k"], 1e-9) ** .5)
    label = lambda t: f"{t['name'] or 'spring'} (k {t['k']:g}, c {t['c']:g}, ζ {zeta(t):.2f})"
    rests = [t for t in log if t["end"] == "rest"]
    lines = []
    if rests:
        ms = sorted(t.get("look", t["ms"]) for t in rests)
        over, who = 0.0, None
        for t in rests:                                     # clean moves only: a retarget mid-way skews the ratio
            span = t["to"] - t["from"]
            if abs(span) < 8 or t.get("re", 0):
                continue
            o = (t["max"] - t["to"]) / span if span > 0 else (t["to"] - t["min"]) / -span
            if o > over:
                over, who = o, t
        lines.append(f"  springs: {len(log)} moves, median time to look settled {ms[len(ms) // 2]} ms, slowest {ms[-1]} ms"
                     + (f", largest overshoot {over * 100:.0f}% ({label(who)})" if who else ""))
    seen, per_kind = set(), {}

    def once(kind, t):
        key = (kind, t["name"], t["k"], t["c"])
        if key in seen or per_kind.get(kind, 0) >= 5:
            return False
        seen.add(key)
        per_kind[kind] = per_kind.get(kind, 0) + 1
        return True
    for t in sorted(rests, key=lambda t: -t.get("look", t["ms"])):
        if t.get("look", t["ms"]) > 1500 and once("slow", t):
            lines.append(f"    slow: takes {t.get('look', t['ms'])} ms to look settled: {label(t)}")
    for t in sorted(rests, key=lambda t: -t["lag"]):
        if t["hasRest"] and t["lag"] > 300 and once("lag", t):
            lines.append(f"    onRest late: fires {t['lag']} ms after it looks settled: {label(t)} eps {t.get('eps', '?')}"
                         " (use eps≈0.5 for px springs whose onRest drives logic)")
    if live:
        lines.append(f"    still moving at the end: {', '.join(sorted(set(live))[:8])}")
    return lines


def negative_report(page):
    """Inline width / height / radius writes below zero seen so far (the browser drops them: the old size stays)."""
    neg = page.evaluate("globalThis.__stretchyNegative || []")
    if not neg:
        return []
    counts = {}
    for n in neg:
        counts[n] = counts.get(n, 0) + 1
    return ["  NEGATIVE SIZE written (ignored by the browser, so the old size sticks for that frame): "
            + ", ".join(f"{n} ×{c}" for n, c in sorted(counts.items(), key=lambda kv: -kv[1])[:6])
            + " (clamp it: Math.max(0, …))"]


def is_ignorable_failure(text, url):
    """True for failed font loads and the browser's own /favicon.ico request (a dev server without one is not a bug)."""
    if "Failed to load resource" not in text and "ERR_" not in text:
        return False
    from urllib.parse import urlparse
    u = urlparse(url or "")
    return u.netloc in FONT_HOSTS or u.path.lower().endswith(FONT_EXTS) or u.path.lower().endswith("/favicon.ico")


def watch_errors(page):
    errors = []
    page.on("pageerror", lambda e: errors.append((f"pageerror: {e}", "")))
    page.on("console", lambda m: errors.append((f"console: {m.text}", (m.location or {}).get("url", ""))) if m.type == "error" else None)
    return errors


def real_errors(errors):
    return [(t, u) for t, u in errors if not is_ignorable_failure(t, u)]


def print_errors(label, errors):
    real = real_errors(errors)
    if real:
        print(f"  JS ERRORS{label}:")
        for text, url in real:
            print(f"    {text}" + (f"  [{url}]" if url else ""))
    else:
        print(f"  no JS errors{label}" + (" (failed font or favicon requests ignored)" if errors else ""))
    return bool(real)


def launch_browser(p, name="chromium", channel=""):
    """Chromium: bundled build first, then installed Edge or Chrome. Firefox / WebKit: Playwright's builds."""
    if name != "chromium":
        try:
            browser = getattr(p, name).launch()
            print(f"browser: {name}")
            return browser
        except Exception as e:
            print(f"Could not start {name}. Run: python -m playwright install {name}")
            print("  last error: " + str(e).strip().splitlines()[0][:200])
            sys.exit(2)
    order = [channel] if channel else ["chromium", "msedge", "chrome"]
    last = ""
    for ch in order:
        try:
            browser = p.chromium.launch() if ch == "chromium" else p.chromium.launch(channel=ch)
            print(f"browser: {ch}")
            return browser
        except Exception as e:                              # missing browser: try the next one
            last = str(e).strip().splitlines()[0] if str(e).strip() else e.__class__.__name__
    print("No browser could be started (tried: " + ", ".join(order) + "). "
          "Install Chrome or Edge, or run: python -m playwright install chromium")
    print("  last error: " + last[:200])
    sys.exit(2)


def new_page(browser, width, **ctx):
    context = browser.new_context(viewport={"width": width, "height": 900 if width > 600 else 844}, **ctx)
    page = context.new_page()
    page.add_init_script(TRACE_INIT)
    return context, page


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", help="local HTML file, or the URL of a running dev server")
    ap.add_argument("--out", default=None, help="output folder (default: stretchy-check/STEM under the system temp directory)")
    ap.add_argument("--browser", default="chromium", choices=["chromium", "firefox", "webkit"])
    ap.add_argument("--channel", default="", help="chromium only: chromium (Playwright's build), msedge or chrome; default tries them in that order")
    ap.add_argument("--frames", action="append", default=[], help='[ACTION:]SELECTOR[@CLIP]; ACTION: click, hover, drag(DX,DY), key(NAME)')
    ap.add_argument("--step", type=int, default=32, help="page-time milliseconds between captured frames (default 32)")
    ap.add_argument("--max-frames", "--count", dest="max_frames", type=int, default=40, help="most frames per strip or sheet (default 40)")
    ap.add_argument("--hold", type=int, default=96, help="stop a capture once nothing has moved for this many ms of page time "
                    "(default 96; raise it for sequences that pause between phases, e.g. --hold 1600)")
    ap.add_argument("--widths", default="1280,390")
    ap.add_argument("--jumps", action="append", default=[], help="extra selector for selection controls to capture first-to-last jump strips of")
    ap.add_argument("--no-jumps", action="store_true", help="skip the jump strips")
    ap.add_argument("--no-keys", action="store_true", help="skip the arrow-key check")
    ap.add_argument("--no-sweep", action="store_true", help="skip clicking every control (normal and reduced motion)")
    ap.add_argument("--sweep-max", type=int, default=150, help="most controls the sweep clicks (default 150)")
    ap.add_argument("--no-dark", action="store_true", help="skip the dark-theme screenshot")
    ap.add_argument("--slowmo", type=float, default=None, help=argparse.SUPPRESS)      # v1 flag: page time is now stepped
    ap.add_argument("--interval", type=int, default=None, help=argparse.SUPPRESS)     # v1 flag: use --step
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):                  # Thai labels on Windows consoles
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.slowmo is not None or args.interval is not None:
        print("note: --slowmo and --interval are no longer used; frames are stepped --step ms of page time apart")

    if args.page.lower().startswith(("http://", "https://")):
        target, stem = args.page, "page"
    else:
        page_path = pathlib.Path(args.page).resolve()
        if not page_path.is_file():
            print(f"Page not found: {page_path}")
            sys.exit(2)
        target = page_path.as_uri()
        stem = page_path.parent.name + "-" + page_path.stem if page_path.parent.name else page_path.stem
    out_dir = pathlib.Path(args.out) if args.out else pathlib.Path(tempfile.gettempdir()) / "stretchy-check" / stem
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"output: {out_dir}  (every file named below is in this folder)")
    widths = [int(w) for w in args.widths.split(",")]
    groups = ", ".join([GROUPS_DEFAULT] + args.jumps)
    hold = max(1, -(-args.hold // max(1, args.step)))     # steps of stillness that end a capture
    pillow = has_pillow()
    warnings = problems = 0

    with sync_playwright() as p:
        browser = launch_browser(p, args.browser, args.channel)
        for width in widths:
            first = width == widths[0]
            print(f"\n== {width}px ==")
            context, page = new_page(browser, width)
            clock = hasattr(page, "clock")
            if clock:
                page.clock.install()
            errors = watch_errors(page)
            page.goto(target)
            page.wait_for_timeout(1200)

            ov = page.evaluate(OVERFLOW_JS)
            if ov["offenders"]:
                problems += 1
                print(f"  OVERFLOW: page is {ov['scrollWidth']}px wide")
                for o in ov["offenders"]:
                    print(f"    {o}")
            else:
                print("  no horizontal overflow")

            found, seen = [], set()
            height, vh, y = page.evaluate("document.documentElement.scrollHeight"), page.evaluate("innerHeight"), 0
            while y < height:
                page.evaluate(f"window.scrollTo(0,{y})")
                page.wait_for_timeout(60)
                for item in page.evaluate(BLOCKERS_JS):
                    key = (item["control"], item["blocker"])
                    if key not in seen:
                        seen.add(key)
                        found.append(item)
                y += vh
            page.evaluate("window.scrollTo(0,0)")
            if found:
                problems += 1
                print("  CLICK BLOCKERS:")
                for b in found:
                    flag = "  <- invisible layer" if b["blockerOpacity"] < 0.05 else ""
                    print(f"    {b['control']} covered by {b['blocker']} (opacity {b['blockerOpacity']}){flag}")
            else:
                print("  no click blockers")

            shot = out_dir / f"page_{width}.png"
            page.screenshot(path=str(shot), full_page=True)
            print(f"  screenshot: {shot.name}")

            if first and (args.frames or not args.no_jumps) and not (clock and pillow):
                print("  frames and jump strips skipped: " + ("pip install pillow" if not pillow else "Playwright 1.45+ needed (pip install -U playwright)"))
            elif first:
                for i, spec in enumerate(args.frames):
                    try:
                        name, n = capture_frames(page, spec, out_dir, i, args.step, args.max_frames, hold)
                        print(f"  frames for {spec}: {name} ({n} frames, {args.step} ms apart)")
                    except Exception as e:  # keep checking the rest
                        warnings += 1
                        print(f"  frames for {spec}: could not capture ({str(e).splitlines()[0][:160]})")
                if not args.no_jumps:
                    strips, failed = capture_jumps(page, groups, out_dir, args.step, args.max_frames, hold)
                    if strips:
                        print("  jump strips (look at the clicked item and the item it leaves, in every row):")
                        for s in strips:
                            print(f"    {s}")
                    if failed:
                        warnings += len(failed)
                        print("  jump strips NOT captured:")
                        for s in failed:
                            print(f"    {s}")

            if first and not args.no_keys:
                dead, n = check_keys(page, groups)
                if dead:
                    problems += 1
                    print("  ARROW KEYS DEAD in:")
                    for d in dead:
                        print(f"    {d}")
                elif n:
                    print(f"  arrow keys move focus or selection in all {n} groups")

            if first:                                           # springs of the interactions above, once settled
                page.wait_for_timeout(1500)
                for line in spring_report(page):
                    print(line)
                page.evaluate("globalThis.__stretchyTrace && (globalThis.__stretchyTrace.length = 0)")

            if first and not args.no_sweep:                     # errors only: rapid clicks make metrics meaningless
                n = page.evaluate(SWEEP_JS, [CONTROLS, args.sweep_max])
                print(f"  sweep: clicked {n} controls")

            if first:
                neg = negative_report(page)
                warnings += len(neg)
                for line in neg:
                    print(line)

            if print_errors("", errors):
                problems += 1
            context.close()

            if first and not args.no_sweep:
                context, page = new_page(browser, width, reduced_motion="reduce")
                errors = watch_errors(page)
                page.goto(target)
                page.wait_for_timeout(800)
                n = page.evaluate(SWEEP_JS, [CONTROLS, args.sweep_max])
                print(f"  reduced motion: clicked {n} controls")
                live = page.evaluate("[...(globalThis.__stretchyLive || [])].length")
                if live:
                    warnings += 1
                    print(f"    {live} spring(s) still animating under reduced motion (they should snap)")
                if print_errors(" (reduced motion)", errors):
                    problems += 1
                context.close()

            if first and not args.no_dark:
                context, page = new_page(browser, width, color_scheme="dark")
                errors = watch_errors(page)
                page.goto(target)
                page.wait_for_timeout(1000)
                shot = out_dir / f"page_{width}_dark.png"
                page.screenshot(path=str(shot), full_page=True)
                print(f"  dark screenshot: {shot.name}")
                if real_errors(errors) and print_errors(" (dark)", errors):
                    problems += 1
                context.close()
        browser.close()

    result = "problems found" if problems else "clean"
    if warnings:
        result += f" ({warnings} warning(s) above)"
    print("\nRESULT: " + result)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
