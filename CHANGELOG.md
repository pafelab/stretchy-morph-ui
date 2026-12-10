# Changelog

## 2.0.0 (2026-12-09)

### Fixed
- **Find-in-page reaches closed accordion answers again.** `makeAccordion` kept closed panels `inert`, and browsers skip inert content when searching. A panel is now inert only while it closes; closed `<details>` hide natively, and button-markup panels use `hidden="until-found"` with a `beforematch` listener, so a search hit opens them with the spring.
- **The core no longer breaks existing sites.** Loaded as a plain script it declared globals (`$`, `clamp`, `lerp`, …): jQuery's `$` was shadowed for every later script, and a site's own `function clamp` stopped the core with a syntax error. New `add_core.py --script` build defines only `window.Stretchy`; the docs route existing sites and CMS themes to it.
- **Strict TypeScript projects build.** `add_core.py --module` now writes `stretchy-core.d.ts` beside the module (the Vite react-ts template failed with TS7016, and the old `// @ts-nocheck` advice did not help).
- **The item an indicator leaves no longer flashes a light label.** The selected look now leaves with the indicator (off when the item's centre is uncovered) as well as arriving with it, and only the selected class carries the colour transition. Applies to `makeSegmented`, the choice chips, the view switcher, the starter, and the React and Motion ports.
- **Springs come to rest when they look still.** Rest now needs the spring within `eps` and slower than 20 × `eps` per second (was `eps` per second), so `onRest` no longer fires up to a second after a panel looks closed.
- **Send button**: its width is clamped; at the stretchy setting the shrink overshot past 0 and the browser ignored the negative width (found by the new negative-size check).
- **Reduced motion**: starter and showcase cut transitions with `transition:none` instead of a 10 ms duration that replayed spring-written sizes.
- `throwTo`'s flying clone is `aria-hidden` and `inert`.

### Changed
- **One engine.** The showcase now carries the core verbatim between the `CORE START` / `CORE END` markers (it had its own drifting copy); `add_core.py --check` verifies the starter and the showcase.
- **One set of colour tokens.** Showcase tokens renamed to the starter's (`--violet` → `--accent`, `--pink` → `--accent-2`, `--teal` → `--ok`, `--sun` → `--accent-3`, `--stage-v/-p/-t` → `--stage/-2/-3`; the starter gained `--accent-3`, `--stage-2`, `--stage-3`, `--island`), so a printed component pastes into a starter copy with no mapping.
- **Starter follows its own layering rule** (isolated bar, item surfaces at −2, indicator at −1, no `z-index` on items) and shows a hover surface under the indicator; `will-change` removed from the showcase indicator.
- **`setDampingScale('soft' | 'bouncy' | 'stretchy' | number)`** replaces `setBounce` (kept as an alias): a higher "bounce" meant less bounce, the opposite of Motion's `bounce`.
- **`check_page.py` rewritten for real motion review.** Page time is stepped (timers, `requestAnimationFrame`, `performance.now` and CSS animations advance a fixed `--step` per frame and stop during screenshots), so strips cover the whole move to rest on any machine; earlier strips covered about 90 ms and missed the arrival. Strips now include `[data-seg]` bars (four of six segmented controls in the showcase were skipped) and put the group's selection back afterwards. New: hover / `drag(dx,dy)` / `key(name)` frame actions, arrow-key check per indicator group, a click sweep with normal and reduced motion, a dark-theme screenshot, spring metrics (slow settles, late `onRest`, springs left moving), negative inline sizes, and `--browser firefox|webkit`.
- **`audit_ui.py`**: marks hits that are already animated (Framer Motion, React Spring, GSAP, CSS transitions, toast and carousel libraries) and hits on admin or data-table screens; no longer reports jQuery from a bare `$('…')` or Radix from any `data-state` attribute.
- **`show_component.py`**: reports only tokens the starter lacks (none today) and no longer mistakes a method call such as `spring.drag(` for another section's `drag`.
- **SKILL.md**: description says what the skill is not for (video, charts, native apps, canvas/WebGL, games) and names common components; Step 0 builds the recommended items when the user said not to ask or nobody can answer; the palette and `lang` are set before building; the "Moving indicators" section is shorter, with the full rules in `pitfalls.md`.
- `new-components.md`: the six designs that became catalog components (#25–#31) now point to the catalog instead of conflicting sketches. Stale component counts and file sizes removed across the docs.

### Added
- `assets/stretchy-core.d.ts`, `references/motion-libraries.md` (the techniques in Motion, React Spring, GSAP and CSS), `scripts/spring_css.py` (spring to CSS `linear()`), `tests/run_all.py` with a sample-app fixture, a GitHub Actions workflow, `evals/` cases and trigger queries, this changelog, and `metadata.version` in SKILL.md.

## 1.x

Earlier versions: 23 and then 31 showcase components, the spring core, the audit and checker scripts.
