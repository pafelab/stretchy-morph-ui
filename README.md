# stretchy-morph-ui

A skill for AI coding agents (Claude and Google Antigravity) that gives web UIs **rubbery, elastic morphing**: elements squish, stretch, overshoot their target, and settle into place using physical springs instead of easing curves.

For example: a tab underline that stretches like an inchworm to the next tab, a button that collapses into a loading ring and inflates back, or a product image that lifts off its card, compresses into a circle, and drops into the cart.

> **The core principle of this skill:** Stretch must have a physical cause.
> The leading edge arrives before the trailing edge; fast movement stretches along the direction of travel; compression along one axis bulges the other to preserve volume; or an impact induces oscillation.
> Aimless wobbling looks cheap, but purposeful deformation feels like real physical matter.

Version 2.0.0. What changed: [`CHANGELOG.md`](CHANGELOG.md).

## What's Included

- **Zero-dependency Spring Engine** (`assets/stretchy-core.js`) with helpers for edge pairs, volume preservation, bulging SVG edges, FLIP reordering, thrown objects, worm segmented controls (`makeSegmented`) and elastic accordions (`makeAccordion`, which keeps closed panels searchable with find-in-page). Three builds from one source: inline in a page, an ES module with TypeScript types, or a script that defines only `window.Stretchy` for existing sites.
- **31 Working Showcase Components**: tabs, stepper, sidebar, carousel, send button, toggles, radio/checkbox, chips, search, dropdown, slider, quantity, rating, add to cart, goo menu, modal, toast, tooltip, bottom sheet, FAB, accordion, dynamic island, date picker (single or range selection), choice chips (single-select chips), stretchy OTP input, notification bell with popover, FLIP grid/list view switcher, stretchy day/night theme toggle, swipe-to-delete list, pointer context menu, and upload progress ring. The showcase runs on the same core and colour tokens as the starter, so any component pastes into a new page as is.
- **11 Elastic Deformation Techniques** with code recipes and tuned spring presets, and the same techniques for projects that already use **Motion (Framer Motion), React Spring, GSAP or plain CSS** (`references/motion-libraries.md`).
- **Guide for Designing New Components** not in the catalog, with 7 worked designs (hamburger to panel, pull-to-refresh, like button, range slider, drag to reorder, floating label, card to detail page), and a frameworks guide for React, Vue, Svelte, component libraries, server rendering and CMS themes.
- **Component extractor** (`scripts/show_component.py`): prints one showcase component by name (`--recipe`, `--css`, `--html`, `--js`), so the showcase page never has to be read whole. `--list` shows all 31.
- **Core tool** (`scripts/add_core.py`): `--module` writes the engine as an ES module plus its `.d.ts`; `--script` writes a plain script that defines only `window.Stretchy`; `--inline` / `--check` keep a page's inline copy in sync.
- **Spring to CSS** (`scripts/spring_css.py`): turns a spring (k, c) into a CSS `linear()` easing and its duration, for CSS-only places.
- **API cheat sheet** (`references/core-api.md`): signatures of every helper, the spring preset table and runtime cost rules.
- **Pre-flight Code Audit Workflow** (Step 0, when asked to generally enhance existing UI without specific targets): scan existing code using `scripts/audit_ui.py` to identify candidates for elasticity, summarize findings with `file:line`, flag hits that are already animated or sit on data-heavy screens, and ask the user to confirm or customize **before modifying any files** (unless they said not to ask).
- **Page Inspection Script** (`scripts/check_page.py`) powered by headless Chromium (or Firefox / WebKit): JavaScript errors with normal and reduced motion, horizontal overflow, invisible click-blocking layers, dead arrow keys in tab lists and segmented controls, spring metrics (slow settles, late `onRest`, negative sizes), a dark-theme screenshot, and frame-by-frame captures on a stepped page clock.
- **Tests and CI** (`tests/run_all.py`, `.github/workflows/ci.yml`) and **eval cases** (`evals/`) for checking the skill's behaviour with and without it.

## Structure

```
stretchy-morph-ui/
├── SKILL.md                    Main instructions read by the agent (workflow, rules, checklist)
├── CHANGELOG.md                What changed in each version
├── references/
│   ├── audit.md                How to identify, scan, decide, and rank candidate elements + confirmation templates (TH/EN)
│   ├── techniques.md           Deformation techniques, code, and tuning parameters
│   ├── components.md           Component catalog: recipes, spring values, gotchas
│   ├── new-components.md       Designing new components + worked designs
│   ├── core-api.md             Builds, helper signatures, spring presets, runtime cost rules
│   ├── frameworks.md           React, Vue, Svelte, component libraries, server rendering, CMS themes
│   ├── motion-libraries.md     The techniques in Motion, React Spring, GSAP and CSS linear()
│   └── pitfalls.md             Pitfalls from real builds, the full indicator rules, lessons on making motion look good
├── assets/
│   ├── stretchy-core.js        Spring engine + helpers
│   ├── stretchy-core.d.ts      Types for the ES module build
│   ├── starter.html            Starter template (light/dark mode, Thai typography, reduced motion)
│   └── showcase.html           All 31 showcase components
├── scripts/
│   ├── audit_ui.py             Scans user code: tech stack, existing animations, elasticity candidates
│   ├── add_core.py             Writes the core as an ES module (+ types) or a one-global script, or syncs a page's inline copy
│   ├── show_component.py       Prints one showcase component (recipe, CSS, HTML, JS)
│   ├── spring_css.py           Spring to CSS linear() easing
│   └── check_page.py           Smoke testing + stepped frame capture
├── tests/                      Regression tests (not needed to use the skill)
└── evals/                      Eval cases and trigger queries (not packaged)
```

## Installation

This skill follows the standard `SKILL.md` format (YAML frontmatter with `name` + `description`), allowing the exact same folder to be used in both Claude and Antigravity without file conversion. Simply clone it into the skills directory for your tool of choice.

| Tool | Global (All Projects) | Workspace (Project Only) |
|---|---|---|
| Claude Code | `~/.claude/skills/stretchy-morph-ui/` | `.claude/skills/stretchy-morph-ui/` |
| Antigravity (IDE & `agy` CLI) | `~/.gemini/config/skills/stretchy-morph-ui/` | `.agents/skills/stretchy-morph-ui/` |

### Claude Code

```bash
# Global (all projects)
git clone <repo-url> ~/.claude/skills/stretchy-morph-ui

# Project only
git clone <repo-url> .claude/skills/stretchy-morph-ui
```

### Antigravity

```bash
# Global (all projects)
git clone <repo-url> ~/.gemini/config/skills/stretchy-morph-ui

# Project only (commit .agents/ to git to share with your team)
git clone <repo-url> .agents/skills/stretchy-morph-ui
```

Antigravity also accepts `.agent/`, `_agents/`, and `_agent/` in place of `.agents/`, searching upwards from the active folder to the repository root.

To store the repository elsewhere, register the skill's parent directory in `skills.json` (placed in `~/.gemini/config/` or the project's `.agents/`). Antigravity scans one level down inside each configured `path`:

```json
{
  "entries": [
    { "path": "~/src/my-skills", "include_only": ["stretchy-morph-ui"] }
  ]
}
```

### Shared Setup for Both Tools (Windows)

Clone once, then create a directory junction pointing from the other location. Edits immediately reflect in both tools (junctions on Windows require no admin privileges):

```powershell
git clone <repo-url> "$HOME\.claude\skills\stretchy-morph-ui"
New-Item -ItemType Junction -Path "$HOME\.gemini\config\skills\stretchy-morph-ui" `
         -Target "$HOME\.claude\skills\stretchy-morph-ui"
```

On macOS / Linux, use:
```bash
ln -s ~/.claude/skills/stretchy-morph-ui ~/.gemini/config/skills/stretchy-morph-ui
```

### claude.ai

Zip this folder (ensuring `stretchy-morph-ui/` is at the top level of the archive, and leaving out the tests and evals) and upload it under Settings → Capabilities → Skills. Upload again after every update: the copy in your account does not follow the repository, and the version in `SKILL.md` (`metadata.version`) tells you which one is running.

```bash
zip -r stretchy-morph-ui.skill stretchy-morph-ui -x "*.git*" "stretchy-morph-ui/tests/*" "stretchy-morph-ui/evals/*" "*__pycache__*"
```

## Usage

You do not need to invoke the skill manually. The coding agent (Claude or Antigravity) automatically activates it whenever your prompt involves animated, elastic or morphing web UI, for instance:

- "Build tabs where the active indicator stretches when switching."
- "Create an 'Add to Cart' button where the product image flies into the basket."
- "Make this page feel more alive and bouncy."
- "Make this toggle feel more springy / gooey / elastic."

It is not meant for video or motion graphics, chart animation, native apps (SwiftUI, Flutter, React Native), canvas or WebGL scenes, or games.

### Using the Spring Engine Standalone

`stretchy-core.js` can be used completely independently of the skill. Pick the build that fits:

```bash
python scripts/add_core.py --module src/lib/stretchy-core.js   # ES module + stretchy-core.d.ts (safe to import during server rendering)
python scripts/add_core.py --script js/stretchy-core.global.js # plain <script>: defines only window.Stretchy
```

```js
import { Spring, setDampingScale } from './lib/stretchy-core';   // or: const { Spring, setDampingScale } = Stretchy;
const box = document.querySelector('.box');

const w = new Spring(120, {
  k: 280, c: 20,                       // stiffness, damping
  onUpdate: x => box.style.width = Math.max(0, x) + 'px',
});

w.to(320);                    // Animate to target while preserving current momentum (handles rapid clicks seamlessly)
w.kick(8);                    // Impulse nudge that oscillates and settles
setDampingScale('stretchy');  // Global damping: 'soft' 1.8, 'bouncy' 1, 'stretchy' 0.5 (setBounce is the old name)
```

Easily wrap existing accordions to make them smoothly stretch. Supports native `<details>` elements (which remain functional without JavaScript, and whose closed answers browser find-in-page still finds and opens) as well as button + panel markup:

```js
const faq = makeAccordion(document.querySelector('.faq'), { gap: 6 }); // details sharing the same name = mutually exclusive
faq.single = false;  // Allow multiple panels open simultaneously
faq.open(0);         // Programmatically open first panel
faq.destroy();       // remove listeners and stop springs (call on unmount in a single-page app)
```

In a single-page app, also call `spring.stop()` on each `Spring` (it halts in place, keeping its value and target) and the function that `onResync(f)` returned when the component unmounts.

When `prefers-reduced-motion: reduce` is active, `to()` instantly snaps to the target value and invokes `onRest` immediately, ensuring code awaiting animation completion continues to work seamlessly.

### Scanning Existing Websites & Code for Elastic UI Candidates

Static code scanning requires zero external dependencies (pure Python) and supports HTML/CSS/SCSS/Less/Stylus, JS/TS/JSX/TSX/MDX, React, Vue, Svelte, Angular, Astro, Web Components, and server/CMS templates (PHP/Blade, ERB, Twig, Handlebars, Nunjucks, Liquid, EJS, Pug, Jinja2/Django, Razor/Blazor, JSP, Phoenix HEEx, Go Templ) across UI libraries (Tailwind, Bootstrap, DaisyUI, Flowbite, Radix/shadcn, MUI, Chakra, AntD, Mantine, Vuetify, Element Plus, Naive UI, Quasar, Prime, Shoelace, Ionic, Alpine.js, HTMX).

You can also inspect **live websites / dev servers (`http://` / `https://`)** or local HTML with `--dom` in headless Chromium (Playwright, with automatic fallback to Selenium or static HTTP HTML fetch), traversing Shadow DOM and using computed-style/structural heuristics so Tailwind-only, CSS-in-JS, Webflow, WordPress, Shopify, and obfuscated-class sites are still detected:

```bash
python scripts/audit_ui.py ./src
python scripts/audit_ui.py http://localhost:5173/
python scripts/audit_ui.py page.html --dom
python scripts/audit_ui.py --stdin --ext .tsx < snippet.tsx
python scripts/audit_ui.py ./src --json --max-hits 10
```

The report lists the detected stack and existing motion, shared components with use counts, and candidate hits grouped across 37 UI categories mapped to showcase components and techniques. Hits that already animate (Framer Motion, React Spring, GSAP, CSS transitions, toast or carousel libraries) and hits on admin or data-table screens are marked, so the proposals can skip or reuse them. Paths are relative to the scanned root and hits are grouped per file or DOM selector; tests, stories, minified and generated files and comment lines are skipped; CSS-only matches are reported separately. Always inspect surrounding code or DOM selectors before presenting suggestions to the user.

### Page Inspection & Smoke Testing

Requires Playwright 1.45 or later and Pillow. Its Chromium download is optional, because the script falls back to installed Edge or Chrome when it is missing (`--channel` picks one); `--browser firefox|webkit` runs Playwright's other engines. It accepts a local file or a URL, and writes to a temp folder unless `--out` is given:

```bash
pip install playwright pillow
playwright install chromium

# Errors (normal and reduced motion), overflow, click blockers, arrow keys, spring metrics, at 1280px and 390px
python scripts/check_page.py assets/showcase.html --out out/

# Same checks against a running dev server
python scripts/check_page.py http://localhost:5173/

# Click a selector and capture its motion until it rests, 32 ms of page time per frame, cropped to .stage
python scripts/check_page.py page.html --frames "#tabs button:nth-child(3)@.stage"

# Hover, drag and key presses
python scripts/check_page.py page.html --frames "hover:#toolbar button:nth-child(2)" \
  --frames "drag(-160,0):#swipe .row@#swipe" --frames "key(ArrowRight):#tabs [aria-selected=true]"

# Also capture jump strips for a custom selection group (tabs, radio groups and [data-seg] bars are found automatically)
python scripts/check_page.py page.html --jumps ".brand-filter button"
```

While frames are captured, the page's clock (timers, `requestAnimationFrame`, `performance.now`) and its CSS animations advance exactly `--step` ms (default 32) per frame and stand still during each screenshot, so every strip shows the same slices of motion on any machine, from the input until nothing moves (`--hold`, `--max-frames`).

For every tab list, radio group and segmented bar the script saves `jump_N.png`: it selects the first item, clicks the last one, and stacks one frame per row. Look at the clicked item and the item the indicator leaves in every row. Both must stay readable, and the indicator must pass over the items it crosses, not hide behind them.

Exits with code 1 if errors, overflow, click blockers or dead arrow keys are detected, making it suitable for CI pipelines. Frames, jump strips and spring metrics are for review and never change the exit code.

## Developing the skill

```bash
python tests/run_all.py --quick   # seconds: extractor, core sync, types, docs consistency, scanner, spring_css
python tests/run_all.py           # + browser tests: every catalog component pasted into the starter (normal and
                                  #   reduced motion), find-in-page, the one-global build, both indicator rules,
                                  #   strict TypeScript, check_page on the starter
python tests/run_all.py --full    # + check_page over the whole showcase
```

CI runs the full set on every push and pull request. After changing `assets/stretchy-core.js`, run `python scripts/add_core.py --inline assets/starter.html` and `--inline assets/showcase.html`, and keep `assets/stretchy-core.d.ts` in step (a test compares their names).

`evals/` holds behaviour cases (prompt, expected outcome, graders) in the layout `claude plugin eval` reads, plus `evals/trigger_queries.json` for testing when the skill should and should not activate. They are real model runs, so run them on purpose: `claude plugin eval . --allow-tools Write,Edit,Bash --scaffold`.

## Token cost

- SKILL.md is kept to what every activation needs; details live in `references/` and are read by section.
- The agent copies `assets/starter.html` and never re-types the core.
- `scripts/show_component.py` prints one component, so the showcase (`assets/showcase.html`) is never read whole.

## Common Spring Tuning Values

| Role | k | c |
|---|---|---|
| Leading edge of edge pair | 420–520 | 30–34 |
| Trailing edge of edge pair | 140–170 | 17–19 |
| Container width | 240–320 | 18–24 |
| Container height | 150–170 | 15–17 |
| Kick / Impulse feedback | 380–420 | 12–16 |

Damping ratio $\zeta = c / (2\sqrt{k})$: general state transitions typically range between 0.6–0.8, playful feedback between 0.3–0.5; values exceeding 1.0 will not overshoot. In Motion these are `stiffness` / `damping`, in React Spring `tension` / `friction`.

For more details, see [`SKILL.md`](SKILL.md) and [`references/techniques.md`](references/techniques.md).
