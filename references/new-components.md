# Designing a stretchy version of any component

The catalog (`references/components.md`) covers the common components, but the method generalises. This file gives the method and 7 worked designs for components that are *not* in the catalog. For React, Vue and Svelte ports see `references/frameworks.md`; for projects that already use Motion, React Spring or CSS transitions, `references/motion-libraries.md`.

## The method

1. **List the state changes and their triggers.** Open/close, select, add/remove, drag, success/error, arrive/leave.
2. **Find the moving parts** in each change: what travels, what resizes, what appears, what gets touched, what receives something.
3. **Name the cause of each part's stretch** with the table "Where the stretch comes from" in SKILL.md: ask of every moving part which situation it is in (travels between slots, changes size, moves fast, is a big surface, hangs off something, gets tapped or receives something, becomes another element, waits in between, is dragged past a limit or reordered, joins or splits). Each "yes" names a technique in `techniques.md`. A part that flies to another place is a throw: `throwTo` in `references/core-api.md`, described under Container transform (section 9) in `techniques.md`.

4. **Choose one hero stretch per component.** Everything else gets a small kick, a fade or a colour change. Two big stretches at once compete and read as chaos.
5. **Write the numbers.** Resting states (sizes, radii, positions, 0..1 progress) and springs from the preset table in `references/core-api.md`. Decide deformation caps.
6. **Plan content.** What is visible in each state, how it is anchored, which layer fades when.
7. **Plan access.** Native element or ARIA role, state attributes, keyboard, focus after the morph, live text for anything only shown by motion, `inert` on hidden layers.
8. **Build, check, look, tune.** Run `scripts/check_page.py`, capture frames of the hero interaction, fix whatever looks like debug output.

## Worked designs

Now in the catalog, with working code (`python scripts/show_component.py NAME`): swipe to delete (#29), OTP / PIN input (#25), upload progress ring (#31), notification bell (#26), grid ↔ list view switcher (#27), context menu from the pointer (#30). Their catalog entries replace the sketches that used to be here.

### Hamburger menu that becomes a close button, then a panel
- Sentence: when tapped, the three bars fold into an X and the button grows into the menu panel, stretching because the middle bar's ends collapse toward its centre at different speeds and the panel's width leads its height.
- Middle bar: edge pair shrinking to its centre point (fast/slow edges), opacity out at the end. Top and bottom bars: rotation spring to ±45° plus a length kick so they overshoot slightly.
- Panel: container transform from the button rect (width k 300, height k 150), links stagger in 40 ms apart.
- Access: `aria-expanded`, `aria-controls`, Esc closes, focus first link, return focus to the button.

### Pull to refresh
- Sentence: as the list is pulled down, a blob hanging from the top stretches with the pull, and at the threshold it snaps free into a round spinner.
- Pull distance with rubber banding (`d^0.8` or `d·0.4` past 80 px). Draw the blob as an SVG path: a neck whose width shrinks as pull grows (`neck = lerp(40, 8, pull/threshold)`) ending in a circle. Past the threshold, kick a scale spring on the circle and hide the neck (it "snaps").
- Release: spring the spinner to its resting slot carrying the release velocity; on finish, shrink-kick it out and spring the list back.
- Access: a visible "รีเฟรช" button as an alternative; live text "อัปเดตแล้ว".

### Like button
- Sentence: pressing squashes the heart, releasing launches it taller than normal before it settles, and the count rolls up.
- Press: kick a squash spring negative (wide and flat). Release: kick positive. Fill colour crossfades. A ring pulse (`replayClass`). Count digits roll as in the quantity stepper.
- Access: `aria-pressed`, label includes the count.

### Two-thumb range slider
- Sentence: each thumb stretches with its own speed, and the selected range between them trails slightly behind them.
- Each thumb: tight follower spring + velocity stretch. The fill is an edge pair whose targets are the thumb positions, using softer springs, so it visibly lags on quick drags.
- Thumbs meeting: clamp, and kick both toward each other's opposite side for a bump.
- Access: two `role=slider` elements with `aria-valuemin/max/now` constrained by each other.

### Drag to reorder list
- Sentence: the picked-up item follows the finger, tilting with its sideways speed, while the others slide apart to open a gap and settle with a little stretch.
- Picked item: tight x/y springs to the pointer, `scale(1.04)` and a shadow, tilt from a lagging phantom on x (`rotate(clamp(gap·0.3, ±8)°)`).
- Others: compute the target index, apply `flipReorder` on index change. Drop: spring the item into its slot carrying velocity.
- Access: keyboard reorder (Space to pick up, arrows to move, live text "ย้ายไปลำดับที่ 3").

### Floating-label text field
- Sentence: on focus the label floats up and shrinks, and the underline grows outward from exactly where you clicked.
- Label: progress spring 0..1 driving `translateY` and `scale`. Underline: edge pair starting collapsed at the click x (or centre for keyboard focus) and expanding to 0 and full width.
- Error: translateX kick for a head-shake, colour to danger, message fades in below.
- Access: a real `label for`, `aria-invalid`, `aria-describedby` to the message.

### Card that becomes the detail page (shared element transition)
- Sentence: the tapped card lifts and grows into the page header while its neighbours drift away.
- Container transform at page level (fixed overlay) from the card rect to the header rect; the image keeps aspect via `object-fit:cover` while the box morphs. Neighbours: staggered opacity and a small translate away from the tapped card. Back reverses with swapped stiffness.
- Access: real navigation (history push), focus the page heading after the morph.
