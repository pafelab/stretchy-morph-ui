# Using the core in React, Vue, Svelte, existing sites and CMS themes

Read this when the target is a framework codebase or an existing site rather than a new standalone page. If the project already animates with Motion (Framer Motion), React Spring, GSAP or CSS, read `references/motion-libraries.md` too.

## Get the core in

- Check for an existing copy first: `grep -rl "class Spring" src` (use the project's source folder), and look for a `stretchy-core.global.js` script tag. If the stretchy core is already there, use that copy; never add a second one.
- Framework with a bundler: `python scripts/add_core.py --module src/lib/stretchy-core.js` (pick the project's own lib folder) writes the core as an ES module with every top-level name exported, plus `src/lib/stretchy-core.d.ts`, so strict TypeScript projects without `allowJs` (the Vite react-ts template, for one) type-check the import as is. Import what you need: `import { Spring, edgePair, makeSegmented } from './lib/stretchy-core'`. Never re-type the core.
- Importing it is safe during server rendering (Next.js, Nuxt, SvelteKit, Astro): loading it touches no DOM. Constructing a `Spring` or an `edgePair` touches no DOM and may happen during render (as in the port below); measure, call `set()` / `to()`, and call `makeSegmented` / `makeAccordion` only in mount hooks (`useEffect` / `useLayoutEffect`, `onMounted`, `onMount`).
- Existing site, server-rendered or CMS templates with no bundler (WordPress, Shopify, Webflow, Laravel Blade, Django, Bootstrap, Alpine, HTMX): `python scripts/add_core.py --script assets/js/stretchy-core.global.js` (the theme's own script folder), load it with one `<script>` tag before your own script, and work inside a block of your own:

  ```html
  <script src="/assets/js/stretchy-core.global.js"></script>
  <script>
  {
    const { makeAccordion, makeSegmented } = Stretchy;
    document.querySelectorAll('[data-stretchy-faq]').forEach(el => makeAccordion(el, { gap: 6 }));
  }
  </script>
  ```

  The script build defines nothing but `window.Stretchy`, so the site's jQuery `$` and its own helpers keep working. Never paste the plain core (or the starter's inline copy) next to a site's scripts: its globals (`$`, `clamp`, `lerp`) shadow or collide with theirs. Re-bind after HTMX swaps (`htmx:afterSwap`) and Turbo visits.

## Rules

- Keep the *state* (selected tab, count, open or closed) in the framework; springs animate presentation only.
- Create springs once (`useRef`, `onMounted`, module scope of a Svelte component), write styles to element refs inside `onUpdate`. Never put spring values in component state: a re-render per frame drops frames and fights the spring.
- Update `aria-*` and focus through the framework's state on the same event that starts the animation.
- Tear down on unmount: `spring.stop()`, `edgePair.stop()`, `destroy()` on `makeSegmented` / `makeAccordion`, and call the function `onResync(f)` returned.
- Measure in layout effects and re-measure on resize and font load (`ResizeObserver`, `document.fonts.ready`).
- Keep the component's public API unchanged; change the smallest surface that achieves the effect.

## Component libraries and existing animation

A library that renders the markup (Radix, Headless UI, MUI): add the indicator as an extra element positioned from measured trigger rects, do not fork the library; its items paint their own background and switch the selected style at once, so move the surface under the indicator and let the animation set the selected look (SKILL.md, "Moving indicators"). An animation library already on the element (Framer Motion, React Spring, GSAP): reuse it with the same technique (`references/motion-libraries.md`) or replace it on that component only; never run two systems on one element. `<details>` / accordions rendered by a framework: see `python scripts/show_component.py accordion --recipe` (render `.acc-panel > .acc-in` yourself, leave `open` unbound, `makeAccordion` on mount, `destroy()` on unmount).

## React port (pattern)

Keep springs and DOM writes outside React's render cycle; keep the *state* in React.

```jsx
import { useEffect, useLayoutEffect, useRef } from 'react';
import { edgePair } from './lib/stretchy-core';   // written by: python scripts/add_core.py --module src/lib/stretchy-core.js

export function WormTabs({ tabs, value, onChange }) {
  const indRef = useRef(null), btnRefs = useRef([]), ep = useRef(null), first = useRef(true);
  const cur = useRef(value), box = useRef([]), lit = useRef(new Set());

  // The selected look (.on) is a class the animation sets, never a React prop: it arrives with the
  // indicator and leaves with it (SKILL.md, "Moving indicators", rule 1).
  const draw = (L, R) => {
    const el = indRef.current; if (!el) return;            // unmounted mid-animation
    el.style.transform = `translateX(${L}px)`;
    el.style.width = `${Math.max(0, R - L)}px`;
    const b = box.current, on = lit.current;
    for (const j of on) {                                    // leaves: the item's centre is uncovered
      const m = (b[j][0] + b[j][1]) / 2;
      if (j !== cur.current && (L > m || R < m)) { btnRefs.current[j]?.classList.remove('on'); on.delete(j); }
    }
    const t = b[cur.current];                                // arrives: the item is covered
    if (t && !on.has(cur.current) && L <= t[0] + 2 && R >= t[1] - 2) { btnRefs.current[cur.current]?.classList.add('on'); on.add(cur.current); }
  };
  if (!ep.current) ep.current = edgePair((L, R) => draw(L, R), { name: 'tab indicator' });

  const place = (animate) => {
    box.current = btnRefs.current.map(b => (b ? [b.offsetLeft, b.offsetLeft + b.offsetWidth] : [0, 0]));
    const t = box.current[value]; if (!t) return;
    cur.current = value;
    animate ? ep.current.to(t[0], t[1]) : ep.current.set(t[0], t[1]);
  };
  const placeRef = useRef(place); placeRef.current = place;   // latest closure for the observers below

  useLayoutEffect(() => { place(!first.current); first.current = false; }, [value]);

  useEffect(() => {                                        // re-measure on resize and font load
    const ro = new ResizeObserver(() => placeRef.current(false));
    ro.observe(indRef.current.parentElement);
    document.fonts?.ready.then(() => placeRef.current(false));
    return () => ro.disconnect();
  }, []);                                                  // once: re-running it on every click would snap the worm

  useEffect(() => () => ep.current.stop(), []);            // stop the springs on unmount

  return (
    <div className="seg" role="tablist" onKeyDown={e => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
      e.preventDefault(); const n = (value + d + tabs.length) % tabs.length;
      onChange(n); btnRefs.current[n]?.focus();
    }}>
      <span className="seg-ind" ref={indRef} />
      {tabs.map((t, i) => (
        <button key={t} role="tab" ref={el => (btnRefs.current[i] = el)}
          aria-selected={i === value} tabIndex={i === value ? 0 : -1}
          onClick={() => onChange(i)}>{t}</button>
      ))}
    </div>
  );
}
```

> Layering (rule 2) and timing (rule 1) are CSS: `.seg{position:relative;isolation:isolate}`, `.seg-ind{position:absolute;left:0;z-index:-1;pointer-events:none}`, each button's surface and border in a `::before` at `z-index:-2`, the button itself with no background and no transition, and the selected look with its own transition on the class the animation sets (`.seg button.on{color:#fff;transition:color .25s}`). The starter's tabs CSS is a ready copy.

The same shape works in Vue (`ref`, `onMounted`, `watch`) and Svelte (`bind:this`, `$:`). Never put spring values in component state; a re-render per frame drops frames and fights the spring.

### When a library renders the tabs (Radix, Headless UI, MUI)

Keep the library's components: focus handling and `aria-*` stay theirs. Put `<span className="seg-ind" ref={indRef} />` inside the list (`Tabs.List`), give the list a ref, and collect the triggers with `listRef.current.querySelectorAll('[role="tab"]')` in place of `btnRefs`. Drive the same `edgePair` from the controlled `value`. The library flips `data-state="active"` (or `aria-selected`) at click: do not style the selected look on that attribute. Style the `.on` class that the draw callback sets, and override the trigger's own background (and its `data-[state=active]` background, border or shadow utilities) to transparent so the indicator is not hidden behind it.

## Check it

Run the project's own type check, lint and tests. Start the project's dev server (`npm run dev` or the stack's equivalent), then `python scripts/check_page.py http://localhost:PORT/route --frames "CLICK_SELECTOR@CLIP_SELECTOR"` and look at the frames and jump strips. It also presses the arrow keys in every tab list and segmented bar, clicks every control with normal and reduced motion, and lists springs that settle slowly or write negative sizes.
