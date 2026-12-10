# The same techniques in Motion, React Spring, GSAP and CSS

Read this when the project already animates with a library. Use the library the project has rather than adding the core next to it: never run two animation systems on one element. The techniques (edge pair, split axes, volume, kick…) and the two indicator rules in SKILL.md carry over unchanged; only the spring syntax differs.

Contents
1. One spring, four spellings
2. Worm tabs with Motion
3. React Spring
4. GSAP
5. CSS only: spring curves with linear()

## 1. One spring, four spellings

The core's spring is a unit-mass damped oscillator: force = −k·(x − target) − c·v. Motion and React Spring use the same physics, so the presets in `references/core-api.md` move over as they are.

| Core | Motion (`motion`, formerly Framer Motion) | React Spring | CSS |
|---|---|---|---|
| `k` | `stiffness` | `tension` | `python scripts/spring_css.py --k K --c C` |
| `c` | `damping` | `friction` | (same command) |
| mass 1 | `mass: 1` (default) | `mass: 1` (default) | baked into the curve |
| `setDampingScale(s)` | multiply `damping` by `s` | multiply `friction` by `s` | `--damping-scale s` |
| `to()` keeps velocity | `animate(motionValue, to, spring)` starts from the value's current velocity | `api.start()` keeps velocity | no: a retargeted transition restarts at zero speed |

Motion's `bounce` and `visualDuration` options describe a spring by feel instead; do not mix them with `stiffness`/`damping` on the same spring, and note that a higher Motion `bounce` is bouncier while a higher core damping scale is calmer.

## 2. Worm tabs with Motion

Two motion values are the two edges; each move gives the edge facing travel the stiff spring. Motion values update the DOM without React re-renders, and the selected look is a class set from their change events, so both indicator rules hold.

```jsx
import { animate, motion, useMotionValue, useMotionValueEvent, useTransform } from 'motion/react';
import { useLayoutEffect, useRef } from 'react';

const FAST = { type: 'spring', stiffness: 420, damping: 30 };   // core k 420, c 30
const SLOW = { type: 'spring', stiffness: 150, damping: 18 };   // core k 150, c 18

export function WormTabs({ tabs, value, onChange }) {
  const L = useMotionValue(0), R = useMotionValue(0);
  const width = useTransform(() => Math.max(0, R.get() - L.get()));
  const btns = useRef([]), box = useRef([]), lit = useRef(new Set()), cur = useRef(value), lastA = useRef(null);

  // Rule 1: .on arrives when the indicator covers the tab and leaves when the tab's centre is uncovered.
  const paint = () => {
    const l = L.get(), r = R.get(), b = box.current, on = lit.current;
    for (const j of on) {
      const m = (b[j][0] + b[j][1]) / 2;
      if (j !== cur.current && (l > m || r < m)) { btns.current[j]?.classList.remove('on'); on.delete(j); }
    }
    const t = b[cur.current];
    if (t && !on.has(cur.current) && l <= t[0] + 2 && r >= t[1] - 2) { btns.current[cur.current]?.classList.add('on'); on.add(cur.current); }
  };
  useMotionValueEvent(L, 'change', paint);
  useMotionValueEvent(R, 'change', paint);

  useLayoutEffect(() => {
    box.current = btns.current.map(b => [b.offsetLeft, b.offsetLeft + b.offsetWidth]);
    const [a, b] = box.current[value];
    cur.current = value;
    if (lastA.current === null) { L.set(a); R.set(b); paint(); }        // first paint: no animation
    else {
      const right = a >= lastA.current;                                // the edge facing travel is stiff
      animate(R, b, right ? FAST : SLOW);
      animate(L, a, right ? SLOW : FAST);
    }
    lastA.current = a;
  }, [value]);

  return (
    <div className="seg" role="tablist">
      <motion.span className="seg-ind" style={{ x: L, width }} />
      {tabs.map((t, i) => (
        <button key={t} role="tab" ref={el => (btns.current[i] = el)} aria-selected={i === value}
          tabIndex={i === value ? 0 : -1} onClick={() => onChange(i)}>{t}</button>
      ))}
    </div>
  );
}
```

Use the starter's tabs CSS for the layers and the `.on` transition. Add the arrow-key handler and the resize re-measure from the React port in `references/frameworks.md`. Motion honours reduced motion through `MotionConfig reducedMotion="user"`; check that the indicator still lands and `.on` still arrives with it.

Other techniques in Motion: **split axes** are separate `animate()` calls on width, height and radius values with different springs; **volume preservation** is `useTransform(() => clamp(1 - w.getVelocity() / 9000, .93, 1.07))` on the other axis's scale; a **kick** is `animate(v, 0, { ...spring, velocity: 7 })` on a value resting at 0.

## 3. React Spring

`const [s, api] = useSpring(() => ({ l: 0, r: 0 }))`, then per move `api.start({ r: { to: b, config: right ? { tension: 420, friction: 30 } : { tension: 150, friction: 18 } }, l: … })` (or two `useSpring`s, one per edge). Render with `<animated.span style={{ transform: s.l.to(l => \`translateX(${l}px)\`), width: to([s.l, s.r], (l, r) => Math.max(0, r - l)) }} />`, and set `.on` from the springs' `onChange` the same way as above. React Spring keeps velocity when a spring is retargeted.

## 4. GSAP

GSAP tweens run on durations and eases, not damped springs, so they cannot keep velocity across a retarget in the way the techniques need. Keep GSAP for timelines, scroll scenes and sequences, and drive the stretchy parts with the core (`add_core.py --module` or `--script`) on elements GSAP does not touch.

## 5. CSS only: spring curves with linear()

Where only CSS is possible (a CMS theme with no script, an entrance nobody interrupts, a library that takes an easing string), turn a spring into a `linear()` easing and its duration:

```
python scripts/spring_css.py --k 210 --c 14
/* spring k 210, c 14: damping ratio 0.48, overshoot 17%, 917 ms to rest, 26 stops (within 0.002) */
--spring-duration: 917ms;
--spring-easing: linear(0, 0.0305 1.8%, … , 1);
```

Put the two custom properties on the element and use them: `transition: transform var(--spring-duration) var(--spring-easing)`. The curve overshoots and settles like the spring, at the page's damping scale if you pass `--damping-scale`. It is not interruptible: a CSS transition retargeted mid-way restarts from where it is with zero velocity and the full duration, so anything people redirect (tabs, toggles clicked twice, drags) keeps real springs. Cut it under `prefers-reduced-motion` like any CSS motion.
