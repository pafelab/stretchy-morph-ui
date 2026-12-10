#!/usr/bin/env python3
"""Turn a spring (k, c) into a CSS easing: a `linear()` curve plus the duration it needs.

    python scripts/spring_css.py --k 210 --c 14
    python scripts/spring_css.py --k 420 --c 30 --damping-scale 0.5 --velocity 4

The curve is the same simulation the core runs (semi-implicit Euler, 8 substeps per 60 Hz frame, unit
mass), from 0 to 1, until it rests within 0.001. Use it where a CSS transition or keyframe animation is the
only option: a CMS theme with no script, an entrance that nobody interrupts, a library that takes an
easing string. It is not interruptible: a CSS transition retargeted mid-way restarts from where it is with
zero velocity, so anything users can redirect (tabs, drags, toggles clicked twice) keeps the core's springs.

--velocity is the starting speed in units of the whole move per second (4 = a flick that would cover the
move four times over in a second). --points caps the stops; the curve is simplified to stay within 0.002.
Standard library only.
"""
import argparse
import math
import sys


def simulate(k, c, v0=0.0, scale=1.0, fps=60, sub=8, limit=10.0):
    """Samples (t seconds, x) of a spring from 0 to 1, one per frame, until it rests or `limit` seconds pass."""
    x, v, t, out = 0.0, v0, 0.0, [(0.0, 0.0)]
    h = 1.0 / fps / sub
    while t < limit:
        for _ in range(sub):
            a = -k * (x - 1.0) - c * scale * v
            v += a * h
            x += v * h
        t += 1.0 / fps
        out.append((t, x))
        if abs(x - 1.0) < 0.001 and abs(v) < 0.02:
            out[-1] = (t, 1.0)
            break
    return out


def simplify(pts, tol):
    """Ramer-Douglas-Peucker on (t, x): keep the points the curve needs to stay within tol."""
    if len(pts) < 3:
        return pts
    (t0, x0), (t1, x1) = pts[0], pts[-1]
    worst, idx = -1.0, 0
    for i in range(1, len(pts) - 1):
        t, x = pts[i]
        d = abs(x - (x0 + (x1 - x0) * (t - t0) / (t1 - t0)))
        if d > worst:
            worst, idx = d, i
    if worst <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:idx + 1], tol)[:-1] + simplify(pts[idx:], tol)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--k", type=float, required=True, help="stiffness, as in new Spring(x, {k})")
    ap.add_argument("--c", type=float, required=True, help="damping, as in new Spring(x, {c})")
    ap.add_argument("--damping-scale", type=float, default=1.0, help="the page's global damping scale (soft 1.8, bouncy 1, stretchy 0.5)")
    ap.add_argument("--velocity", type=float, default=0.0, help="starting speed in moves per second (default 0)")
    ap.add_argument("--points", type=int, default=40, help="most stops in the linear() curve (default 40)")
    args = ap.parse_args()
    if args.k <= 0 or args.c < 0:
        print("k must be above 0 and c at least 0")
        return 2

    pts = simulate(args.k, args.c, args.velocity, args.damping_scale)
    rested = pts[-1][1] == 1.0
    tol = 0.002
    simple = simplify(pts, tol)
    while len(simple) > args.points:
        tol *= 1.5
        simple = simplify(pts, tol)
    dur = pts[-1][0]
    stops = []
    for i, (t, x) in enumerate(simple):
        val = f"{x:.4f}".rstrip("0").rstrip(".") if x not in (0.0, 1.0) else str(int(x))
        if i in (0, len(simple) - 1):
            stops.append(val)
        else:
            stops.append(f"{val} {t / dur * 100:.1f}%".replace(".0%", "%"))
    zeta = args.c * args.damping_scale / (2 * math.sqrt(args.k))
    peak = max(x for _, x in pts)
    ms = round(dur * 1000)
    easing = "linear(" + ", ".join(stops) + ")"
    print(f"/* spring k {args.k:g}, c {args.c:g}" + (f" x {args.damping_scale:g}" if args.damping_scale != 1 else "")
          + f": damping ratio {zeta:.2f}, overshoot {max(0.0, peak - 1) * 100:.0f}%, {ms} ms to rest"
          + ("" if rested else " (cut off: it had not rested)") + f", {len(simple)} stops (within {tol:.3f}) */")
    print(f"--spring-duration: {ms}ms;")
    print(f"--spring-easing: {easing};")
    print(f"/* e.g. transition: transform var(--spring-duration) var(--spring-easing); */")
    return 0


if __name__ == "__main__":
    sys.exit(main())
