<div align="center">

<img src="assets/banner.jpeg" alt="stretchy-morph-ui — Physical spring morphing for web UIs" width="100%" />

<br /><br />

[![Version](https://img.shields.io/badge/version-v2.0.0-6B4EFF?style=for-the-badge)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-MIT-0FA597?style=for-the-badge)](LICENSE)
[![Components](https://img.shields.io/badge/showcase-31_components-FF4F7B?style=for-the-badge)](#-31-showcase-components)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-FFC23C?style=for-the-badge&labelColor=1E1A3D)](assets/stretchy-core.js)
[![Agents](https://img.shields.io/badge/works_with-Claude_Code_%26_Antigravity-8470FF?style=for-the-badge)](#-installation)

<p>
  <strong>An AI coding agent skill &amp; zero-dependency spring engine for rubbery, elastic web UI morphing.</strong><br />
  Elements squish, stretch, overshoot their target, and settle into place using physical springs instead of easing curves.
</p>

<p>
  <a href="#whats-included">What's Included</a> •
  <a href="#31-showcase-components">Showcase (31)</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#cli-tools">CLI Tools</a> •
  <a href="#common-spring-tuning-values">Spring Tuning</a>
</p>

</div>

---

> [!IMPORTANT]
> **The core principle of this skill:** Stretch must have a physical cause.
> The leading edge arrives before the trailing edge; fast movement stretches along the direction of travel; compression along one axis bulges the other to preserve volume; or an impact induces oscillation.
> Aimless wobbling looks cheap — purposeful deformation feels like real physical matter.

For example: a tab underline that stretches like an inchworm to the next tab, a button that collapses into a loading ring and inflates back, or a product image that lifts off its card, compresses into a circle, and drops into the cart.

---

## Damping Presets: `soft` → `bouncy` → `stretchy`

<div align="center">
  <img src="assets/bounce-levels.gif" alt="Damping presets preview: soft (1.8), bouncy (1.0), and stretchy (0.5)" width="100%" />
  <br />
  <sub>
    Live spring comparison using <code>setDampingScale('soft')</code> (<code>1.8</code>), <code>'bouncy'</code> (<code>1.0</code>), and <code>'stretchy'</code> (<code>0.5</code>).
  </sub>
</div>

---

## What's Included

| Pillar | Details | Location |
|---|---|---|
| **Zero-Dependency Spring Engine** | Physical `Spring` solver + helpers for edge pairs, volume preservation, bulging SVG edges, FLIP reordering, thrown objects, worm segmented controls (`makeSegmented`), and elastic accordions (`makeAccordion`, keeping closed panels searchable via find-in-page). Three builds from one source: inline, ES module + `.d.ts`, or `window.Stretchy` global script. | [`assets/stretchy-core.js`](assets/stretchy-core.js)<br />[`assets/stretchy-core.d.ts`](assets/stretchy-core.d.ts) |
| **31 Showcase Components** | Production-ready elastic components sharing the same core and light/dark colour tokens as [`assets/starter.html`](assets/starter.html), so any component pastes into a new page as is. | [`assets/showcase.html`](assets/showcase.html)<br />[`references/components.md`](references/components.md) |
| **11 Deformation Techniques** | Tuned spring presets, physics recipes, and ports for **Motion (Framer Motion), React Spring, GSAP, and CSS `linear()`**. | [`references/techniques.md`](references/techniques.md)<br />[`references/motion-libraries.md`](references/motion-libraries.md) |
| **New Component & Framework Guides** | 7 worked designs for custom components (hamburger to panel, pull-to-refresh, like button, range slider, drag to reorder, floating label, card to detail page) plus guides for React, Vue, Svelte, component libraries, SSR, and CMS themes. | [`references/new-components.md`](references/new-components.md)<br />[`references/frameworks.md`](references/frameworks.md) |
| **Pre-Flight Code & DOM Audit** | Scans existing codebases or live URLs for elasticity candidates, flags already-animated or data-heavy screens, and asks for confirmation before editing. | [`scripts/audit_ui.py`](scripts/audit_ui.py)<br />[`references/audit.md`](references/audit.md) |
| **Stepped Motion & Smoke Checker** | Headless Chromium / Firefox / WebKit inspector checking JS errors (normal & reduced motion), overflow, click blockers, arrow keys, spring metrics, dark-theme screenshots, and frame-by-frame motion strips. | [`scripts/check_page.py`](scripts/check_page.py) |
| **CLI Utilities** | Component extractor (`show_component.py`), core builder/sync (`add_core.py`), and spring-to-CSS `linear()` converter (`spring_css.py`). | [`scripts/`](scripts/) |

---

## 31 Showcase Components

Every component in [`assets/showcase.html`](assets/showcase.html) can be inspected or extracted individually with `python scripts/show_component.py <name>`.

<details>
<summary><strong>Browse all 31 showcase components</strong></summary>

| Category | Components |
|---|---|
| **Navigation & Layout** | `tabs` (Worm tab bar) · `stepper` (Checkout stepper) · `sidebar` (Collapsible sidebar) · `hero island` (Dynamic island) · `view switcher` (Grid ↔ list FLIP) · `carousel` (Jelly carousel) |
| **Inputs & Controls** | `toggles` (Stretchy switch) · `radio and checkbox` (Liquid radio & squash checkbox) · `chips` (Filter chips) · `choice chips` (Single-select chip radio) · `slider` (Velocity slider with pendulum bubble) · `quantity` (Quantity stepper) · `rating` (Star rating with capsule) · `date picker` (Single day or range) · `otp input` (Stretchy OTP / PIN input) · `theme toggle` (Stretchy day / night toggle) |
| **Search, Menus & Disclosure** | `search` (Search that bursts from its icon) · `dropdown` (Dropdown that pours from its button) · `goo menu` (Goo menu) · `accordion` (Elastic accordion) · `context menu` (Context menu from pointer) |
| **Feedback & Overlays** | `modal` (Modal from button) · `toast` (Toasts that sprout from a dot) · `tooltip` (Travelling tooltip) · `bottom sheet` (Jelly bottom sheet) · `notification bell` (Notification bell with popover) |
| **Actions & Commerce** | `send button` (Send button to loader) · `add to cart` (Add to cart throw) · `fab` (FAB that spreads into a form) · `swipe to delete` (Swipe-to-delete list with rubber band) · `upload progress` (Upload progress ring to check) |

</details>

---

## Repository Structure

```text
stretchy-morph-ui/
├── SKILL.md                    # Main agent instructions (workflow, rules, checklist)
├── CHANGELOG.md                # Release history (v2.0.0)
├── LICENSE                     # MIT License
├── README.md                   # You are here
├── assets/
│   ├── banner.jpeg             # Repository hero banner
│   ├── bounce-levels.gif       # Animated soft -> bouncy -> stretchy preset preview
│   ├── stretchy-core.js        # Spring engine + helpers
│   ├── stretchy-core.d.ts      # TypeScript declarations for the ES module build
│   ├── starter.html            # Starter template (light/dark mode, Thai typography, reduced motion)
│   └── showcase.html           # All 31 showcase components
├── references/
│   ├── audit.md                # Candidate scanning, ranking & confirmation templates (TH/EN)
│   ├── techniques.md           # 11 deformation techniques, code, and tuning parameters
│   ├── components.md           # Component catalog: recipes, spring values, gotchas
│   ├── new-components.md       # Designing new components + 7 worked designs
│   ├── core-api.md             # Builds, helper signatures, spring presets, runtime cost rules
│   ├── frameworks.md           # React, Vue, Svelte, component libraries, SSR, CMS themes
│   ├── motion-libraries.md     # Techniques in Motion, React Spring, GSAP, and CSS linear()
│   └── pitfalls.md             # Real-world pitfalls, indicator layering rules, motion polish
└── scripts/
    ├── audit_ui.py             # Scans codebases or live URLs for elasticity candidates
    ├── add_core.py             # Builds ES module (+ .d.ts), global script, or syncs inline pages
    ├── show_component.py       # Extracts a single showcase component (recipe, CSS, HTML, JS)
    ├── spring_css.py           # Converts (k, c) spring parameters to CSS linear() easing
    └── check_page.py           # Smoke testing + stepped frame-by-frame motion capture
```

---

## Installation

This skill follows the standard [`SKILL.md`](SKILL.md) format (YAML frontmatter with `name` + `description`), so the exact same folder works in both **Claude Code** and **Google Antigravity** without conversion.

| Tool | Global (All Projects) | Workspace (Project Only) |
|---|---|---|
| **Claude Code** | `~/.claude/skills/stretchy-morph-ui/` | `.claude/skills/stretchy-morph-ui/` |
| **Antigravity (IDE & `agy` CLI)** | `~/.gemini/config/skills/stretchy-morph-ui/` | `.agents/skills/stretchy-morph-ui/` |

### Claude Code

```bash
# Global (all projects)
git clone https://github.com/pafelab/stretchy-morph-ui.git ~/.claude/skills/stretchy-morph-ui

# Project only
git clone https://github.com/pafelab/stretchy-morph-ui.git .claude/skills/stretchy-morph-ui
```

### Antigravity

```bash
# Global (all projects)
git clone https://github.com/pafelab/stretchy-morph-ui.git ~/.gemini/config/skills/stretchy-morph-ui

# Project only (commit .agents/ to git to share with your team)
git clone https://github.com/pafelab/stretchy-morph-ui.git .agents/skills/stretchy-morph-ui
```

<details>
<summary><strong>Alternative setups: custom path (<code>skills.json</code>), shared symlink/junction, and <code>claude.ai</code> zip</strong></summary>

#### Custom Path via `skills.json` (Antigravity)

Antigravity also accepts `.agent/`, `_agents/`, and `_agent/` in place of `.agents/`. To store the repository elsewhere, register its parent directory in `skills.json` (inside `~/.gemini/config/` or `.agents/`):

```json
{
  "entries": [
    { "path": "~/src/my-skills", "include_only": ["stretchy-morph-ui"] }
  ]
}
```

#### Shared Setup for Both Tools

Clone once, then link the other location so edits reflect immediately in both tools.

**Windows (PowerShell — no admin privileges required for junctions):**
```powershell
git clone https://github.com/pafelab/stretchy-morph-ui.git "$HOME\.claude\skills\stretchy-morph-ui"
New-Item -ItemType Junction -Path "$HOME\.gemini\config\skills\stretchy-morph-ui" `
         -Target "$HOME\.claude\skills\stretchy-morph-ui"
```

**macOS / Linux:**
```bash
ln -s ~/.claude/skills/stretchy-morph-ui ~/.gemini/config/skills/stretchy-morph-ui
```

#### claude.ai

Zip this folder (keeping `stretchy-morph-ui/` at the top level of the archive) and upload it under **Settings → Capabilities → Skills**. Re-upload after updates; `metadata.version` in [`SKILL.md`](SKILL.md) shows the installed version.

```bash
zip -r stretchy-morph-ui.skill stretchy-morph-ui -x "*.git*" "*__pycache__*"
```

</details>

---

## Usage

### With an AI Coding Agent

You do not need to invoke the skill manually — Claude Code and Antigravity activate it automatically when your prompt involves animated, elastic, or morphing web UI:

- *"Build tabs where the active indicator stretches when switching."*
- *"Create an 'Add to Cart' button where the product image flies into the basket."*
- *"Make this page feel more alive and bouncy."*
- *"Make this toggle feel more springy / gooey / elastic."*

> [!NOTE]
> **Scope:** Designed for web UIs (plain HTML/CSS/JS, React, Vue, Svelte, and CMS themes). Not intended for video/motion graphics, chart animations, native mobile apps (SwiftUI, Flutter, React Native), canvas/WebGL scenes, or games.

### Using the Spring Engine Standalone

[`assets/stretchy-core.js`](assets/stretchy-core.js) works completely independently of the skill. Generate the build that fits your project:

```bash
python scripts/add_core.py --module src/lib/stretchy-core.js    # ES module + stretchy-core.d.ts (SSR-safe)
python scripts/add_core.py --script js/stretchy-core.global.js  # Plain <script>: defines only window.Stretchy
```

```js
import { Spring, makeAccordion, setDampingScale } from './lib/stretchy-core';
// or via plain <script>: const { Spring, makeAccordion, setDampingScale } = Stretchy;

const box = document.querySelector('.box');

const w = new Spring(120, {
  k: 280, c: 20, // stiffness, damping
  onUpdate: x => box.style.width = Math.max(0, x) + 'px',
});

w.to(320);                    // Animate to target while preserving momentum
w.kick(8);                    // Impulse nudge that oscillates and settles
setDampingScale('stretchy');  // Global damping: 'soft' (1.8), 'bouncy' (1), 'stretchy' (0.5)
```

Wrap existing accordions — supporting both native `<details>` (progressive enhancement + browser find-in-page) and button + panel markup (`hidden="until-found"`):

```js
const faq = makeAccordion(document.querySelector('.faq'), { gap: 6 });
faq.single = false; // Allow multiple panels open simultaneously
faq.open(0);        // Programmatically open the first panel
faq.destroy();      // Remove listeners and stop springs on SPA unmount
```

> [!TIP]
> In single-page apps, call `spring.stop()` on each `Spring` and invoke the cleanup function returned by `onResync(f)` when unmounting. When `prefers-reduced-motion: reduce` is active, `to()` snaps to the target and invokes `onRest` immediately.

---

## CLI Tools

### 1. Scan Existing Websites & Code (`audit_ui.py`)

Static scanning requires **zero external dependencies** (pure Python) across HTML/CSS/SCSS/Less/Stylus, JS/TS/JSX/TSX/MDX, React, Vue, Svelte, Angular, Astro, Web Components, server/CMS templates, and 18+ UI libraries. You can also inspect **live URLs** or local HTML with `--dom` via headless Chromium (Playwright, with Selenium or HTTP fallback):

```bash
python scripts/audit_ui.py ./src
python scripts/audit_ui.py http://localhost:5173/
python scripts/audit_ui.py page.html --dom
python scripts/audit_ui.py --stdin --ext .tsx < snippet.tsx
python scripts/audit_ui.py ./src --json --max-hits 10
```

The report lists the detected stack, existing motion, shared components with usage counts, and candidates grouped across **37 UI categories** mapped to showcase components and techniques.

### 2. Inspect Pages & Capture Stepped Motion (`check_page.py`)

Requires Playwright `>= 1.45` and Pillow (automatically falls back to installed Edge or Chrome, or supports `--browser firefox|webkit`):

```bash
pip install playwright pillow
playwright install chromium

# Errors (normal & reduced motion), overflow, click blockers, arrow keys, spring metrics (1280px & 390px)
python scripts/check_page.py assets/showcase.html --out out/

# Check a running dev server
python scripts/check_page.py http://localhost:5173/

# Click a selector and capture stepped frames until rest (32 ms per frame, cropped to .stage)
python scripts/check_page.py page.html --frames "#tabs button:nth-child(3)@.stage"

# Hover, drag, key presses, and custom jump strips
python scripts/check_page.py page.html \
  --frames "hover:#toolbar button:nth-child(2)" \
  --frames "drag(-160,0):#swipe .row@#swipe" \
  --frames "key(ArrowRight):#tabs [aria-selected=true]" \
  --jumps ".brand-filter button"
```

Exits with code `1` if JS errors, horizontal overflow, click blockers, or dead arrow keys are found — ready for CI pipelines.

### 3. Extract Components & Generate CSS `linear()`

```bash
python scripts/show_component.py --list              # List all 31 showcase components
python scripts/show_component.py tabs --recipe       # Print recipe, CSS, HTML, or JS for one component
python scripts/spring_css.py 420 30                  # Convert spring (k, c) into CSS linear() + duration
python scripts/add_core.py --check                   # Verify inline core in starter.html & showcase.html
```

---

## Token Cost

- [`SKILL.md`](SKILL.md) stays lean with only what every activation needs; deep dives live in [`references/`](references/) and are read by section.
- Agents copy [`assets/starter.html`](assets/starter.html) directly rather than re-typing the spring engine.
- [`scripts/show_component.py`](scripts/show_component.py) prints a single component at a time, so [`assets/showcase.html`](assets/showcase.html) never needs to be read in full.

---

## Common Spring Tuning Values

| Role | Stiffness (`k`) | Damping (`c`) |
|---|---|---|
| Leading edge of edge pair | `420–520` | `30–34` |
| Trailing edge of edge pair | `140–170` | `17–19` |
| Container width | `240–320` | `18–24` |
| Container height | `150–170` | `15–17` |
| Kick / Impulse feedback | `380–420` | `12–16` |

Damping ratio $\zeta = c / (2\sqrt{k})$: general state transitions typically sit between `0.6–0.8`, playful feedback between `0.3–0.5`, and values `> 1.0` will not overshoot. In **Motion** these map to `stiffness` / `damping`; in **React Spring**, `tension` / `friction`.

---

<div align="center">

See [`SKILL.md`](SKILL.md) · [`CHANGELOG.md`](CHANGELOG.md) · [`references/techniques.md`](references/techniques.md) · [`LICENSE`](LICENSE)

<sub>MIT © 2026 pafelab</sub>

</div>
