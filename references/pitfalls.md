# Pitfalls and polish lessons

Read this when a page misbehaves or looks cheap, before porting a catalog component into an existing codebase, and before you judge captured frames. Everything here comes from real bugs and design corrections in the catalog build and from testing the skill's own tools.

Contents
1. Symptom, cause, fix
2. Moving indicators: the full rules
3. Making it look good

## 1. Symptom, cause, fix

| Symptom | Cause | Fix |
|---|---|---|
| Wide block children shrink-wrapped and centred | `place-items:center` on a `display:block` container now aligns block children in Chromium | Give block stages `place-items:normal` |
| Whole page scrolls sideways on phones | `grid-template-columns:1fr` lets a child's min-content (a carousel track) blow out the column | Use `minmax(0,1fr)` |
| Button could not be clicked | An invisible (opacity 0) sibling layer sat on top of it | `pointer-events:none` on hidden layers |
| Indicator lands in the wrong place on first paint | Measured before the web font loaded | Re-measure on `document.fonts.ready` and resize |
| The clicked chip vanished for ~0.2 s on every pick (ported choice chips) | The selected style (white label, transparent fill) was bound to the selected state, so it switched on at click while the capsule was still travelling: white on white | Switch the visual style when the indicator covers the item (section 2, rule 1) |
| The chip the capsule just left showed a white label on a white chip for a moment | The selected class came off at click and the label faded back over .15 s, so the label was still light when the capsule uncovered the chip | Keep the class until the indicator uncovers the item's centre, and put the colour transition on the selected class only (section 2, rule 1) |
| The capsule showed only in the gaps between chips, as broken pieces | Each chip kept its own `background`, painted above the capsule | Surfaces in `::before` at `z-index:-2`, capsule at `-1`, container `isolation:isolate` (section 2, rule 2) |
| The capsule showed a white ring over every chip it crossed | The chip borders were on the chips themselves, so they painted above the capsule | Draw the border on the surface `::before` too; the chip keeps only a transparent border (section 2, rule 2) |
| Dialog lingered after visibly closing | The rest test was far stricter than the eye | The core now rests within `eps` and under 20 × `eps` per second; still give px springs whose `onRest` drives logic `eps≈0.5`. `check_page.py` reports an `onRest` that fires long after a spring looks settled |
| Under reduced motion, a measured size was stale (choice chips) | `*{transition-duration:.01s!important}` keeps `transition-property:all`, so a size a spring writes becomes a 10 ms transition and an immediate measurement reads the old layout | The starter and showcase now use `transition:none!important`; in a codebase that keeps the 10 ms pattern, give elements whose size a spring writes `transition:none!important` |
| Slider broke after adding the date picker | Both declared `function setVal`; in one script the later declaration silently replaces the earlier | Prefix helpers per component (`dpText`), or wrap each component in its own block or module; check with `grep -oE "function [A-Za-z_]+" \| sort \| uniq -d` |
| A helper worked in the skill's starter but threw in a bigger page | The page never included it (`replayClass`) | Paste the whole core, or inline the two lines you need |
| Ctrl+F could not find text inside a closed accordion panel | Closed panels were `inert`, and find-in-page skips inert content | `makeAccordion` now sets `inert` only while a panel closes; closed `<details>` hide natively and button-markup panels use `hidden="until-found"` with a `beforematch` listener |
| After adding the core to a WordPress / Bootstrap page, the site's own `$(…)` calls broke, or the core did not load at all ("Identifier 'clamp' has already been declared") | The core loaded as loose globals: its `$` shadowed jQuery's for every later script, and a site's own `function clamp` made the core's `const clamp` a syntax error | Load `python scripts/add_core.py --script dest.js` instead: it defines only `window.Stretchy` |
| `tsc` failed with TS7016 "Could not find a declaration file for module './lib/stretchy-core'" (Vite react-ts and other strict configs without `allowJs`) | The module is plain JS and had no types; `// @ts-nocheck` in the JS does not help the importing file | `add_core.py --module` now writes `stretchy-core.d.ts` next to the module |
| The send button flickered at the "stretchy" setting | Its width spring overshot past 0 and the browser ignored the negative width, keeping the old size for that frame | Clamp sizes: `Math.max(24, w)`. `check_page.py` reports negative sizes written to inline styles ("NEGATIVE SIZE") |

## 2. Moving indicators: the full rules

Any component where one shape travels to the chosen item (worm tabs, choice chips, segmented controls, radio dots, nav highlights, rating capsules) depends on two things besides its springs. Ports lose them first: the picked item vanishes for about 0.2 s, the item just left flashes a light label, or the indicator shows only in the gaps between items.

1. **The selected look arrives with the indicator and leaves with it.** Update `aria-selected`/`aria-checked`, focus and app state on click. Switch the *visual* selected style (light label, transparent or coloured fill, hidden border) on only on the first frame the indicator covers the item, and off on the first frame the item's centre is no longer covered. Put the colour transition on the selected class (`.seg button.on{color:#fff;transition:color .25s}`), not on the item, so the look fades in on arrival and drops at once on departure. The core's `makeSegmented` toggles `.on` from the indicator's draw callback this way, and the showcase's choice chips toggle `.cc-on` the same way in two dimensions. If the style switches on click, a light label sits on a light surface while the indicator is still on its way and the item disappears; if it switches off at click with a fade, the item just left shows a light label on a light surface after the indicator leaves. Styling `[aria-checked=true]`, `[data-state=active]` or a framework's `selected` prop directly does exactly that, so bind the visual style to a separate class that the animation sets.
2. **The indicator paints above item surfaces and below item content.** Container: `position:relative; isolation:isolate`. Item surface **and border**: a `::before` with `z-index:-2` (the item itself has no `background`, no visible `border` and no `z-index`; keep a transparent border on it if the box size depends on it). Indicator: `z-index:-1`, `pointer-events:none`. Only labels and icons paint on top. A border left on the item paints over the indicator as a ring on every item it crosses. If items keep their own background (component libraries usually do), the indicator slides *behind* every item it crosses and shows only in the gaps, so the worm reads as broken pieces and the slow trailing edge looks like it is stuck behind the neighbour. When the library cannot be restyled, override its surface to transparent and draw the surfaces yourself.

When you port any catalog component into an existing codebase or component library, copy its layer order and the timing of its state classes, not only its springs. Diff the CSS of the stateful classes against the showcase. Then look at the jump strip that `check_page.py` saves for the group: the clicked item must stay readable in every row, and so must the item the indicator leaves.

## 3. Making it look good

The first add-to-cart version flew a plain coloured ball along two independent springs, shrank the button into an empty violet oval and squashed the cart. The user said it was not pretty. What fixed it generalises:

- **Move the real thing.** Clone the product picture, lift it slightly with a shadow, then shrink it into a round chip that still shows the picture while it flies. Abstract dots read as debug output.
- **Intermediate shapes must carry meaning.** A shrunken button is an empty blob unless it shows something: a spinner, a check that draws itself, a count. The add button now becomes a green circle with a check, then grows into the − n + stepper.
- **Subtle volume on controls.** A ±18 % vertical bulge on a button looked like a pill-shaped egg. ±7 % reads as soft material.
- **Arrival needs a receiver.** The cart icon dips and tilts, a ring pulses out, the badge pops. Something must visibly *catch* what was thrown.
- **Don't clip status marks.** A badge inside a morphing `overflow:hidden` pill gets cut off; put it in a wrapper outside the clip.
- **Don't repeat information.** The cart pill showed "3 ชิ้น 195 บาท" next to a badge saying 3. It now shows only the total.
- **Draw illustrations at a fixed aspect.** Percent-positioned CSS shapes inside a tile stretch when the tile widens. Use an inline SVG with a viewBox, centred in the tile.
- **Make the palette yours.** Every demo built from the untouched starter is violet on lavender. Set the tokens from the brief or the brand first; the motion reads better on a page that looks designed.
