# Accessibility Report — Data Lineage Tracker

Measured against **WCAG 2.1 Level AA**. Current as of **v0.11.0**
(December 2026).

**This file is the measurement record.** The formal conformance statement is
the VPAT, and the evidence behind it — every finding, how it was measured, and
what was wrong with the first attempt — is in `vpat/FINDINGS.md`, with the
remediation plan in `vpat/ROADMAP.md`. Where the two overlap, those files are
the longer story and this one is the numbers.

**0.11.0 is the release that closed the keyboard and screen reader gaps** this
report had listed as outstanding since v0.2.1. Sections 0 through 2 are
unchanged contrast work carried forward; sections 3 onward were rewritten.

---

## 0. Secondary text — a failure found and fixed in v0.3.0

The v0.2.1 report listed "contrast has not been verified for every small UI
element" as a known gap. Measuring it while choosing the scenario background
turned up a real failure, present since long before scenarios existed.

| Color | Used for | On white | On page | Result |
|---|---|---|---|---|
| `#888` | secondary text, 24 places | 3.54 | 3.21 | **Failed AA** |
| `#999` | hints, empty states, dates, 8 places | 2.85 | 2.58 | **Failed AA** |
| `#6b6b6b` | the replacement | **5.33** | **4.82** | Pass |

All 32 uses now use `#6b6b6b`, which clears AA on white panels, on the page
background, and on the scenario tint. Nothing else about the design changed.

**Still outstanding:** `#bbb` is used twice — the breadcrumb separator and the
"none" tag — at roughly 1.9:1. Both are arguably decorative rather than
informational, and darkening them changes how the interface looks rather than
just how it measures, so they are left as a deliberate decision rather than
silently restyled.

---

## 1. Color contrast

Every system type is drawn as a colored node with its name inside. Two ratios
matter: the label against the node fill, and the node border against the canvas.

**Requirements:** 4.5:1 for normal text (1.4.3), 3:1 for graphical objects and
user-interface components (1.4.11).

| System type | Label on fill | Border on canvas | Result |
|---|---|---|---|
| **Source** (blue) | **9.27:1** | **4.58:1** | Pass |
| **Destination** (green) | **9.21:1** | **7.15:1** | Pass |
| **Data Store** (purple) | **7.72:1** | **6.63:1** | Pass |
| **Manual Entry** (orange) | **6.85:1** | **4.43:1** | Pass |

Spare colors available when a SuperAdmin adds a new type — all vetted the same
way, so a new type cannot arrive with an unreadable combination:

| Color | Label on fill | Border on canvas | Result |
|---|---|---|---|
| Teal | 8.33:1 | 5.63:1 | Pass |
| Slate | 8.58:1 | 6.94:1 | Pass |
| Magenta | 8.79:1 | 6.60:1 | Pass |
| Olive | 7.78:1 | 5.34:1 | Pass |

Every combination clears AA for normal text, and most clear **AAA** (7:1) as
well. The weakest measurement anywhere is the Manual Entry border at 4.43:1,
comfortably above the 3:1 required for a graphical object.

## 1a. The scenario background

A scenario is tinted so it is obvious you are not looking at the live diagram.
Choosing the shade is a trade-off: too pale and it does nothing, too strong and
it starts eating into text contrast.

| Candidate | Difference from the page background (CIE Lab dE) | Worst text contrast on it |
|---|---|---|
| `#fdfaef` | 8.3 — easy to miss | 4.63 |
| **`#fcf7e3` (chosen)** | **12.7 — clearly noticeable** | **4.51** |
| `#fbf3d5` | 17.9 | 4.35 |
| `#f7ecc0` | 25.4 — heavy | 4.09 **fails AA** |

Contrast ratio is the wrong tool for comparing two pale backgrounds — every
candidate scores about 1.0 against the page — so perceptual difference (CIE Lab)
was used to judge visibility, and contrast ratio only to check the text on top.

On `#fcf7e3`, every text color in the app clears AA: body text 14.70:1,
headings 10.82:1, field labels 5.35:1, secondary text 4.96:1, primary blue
4.51:1, danger red 5.06:1.

**Color is not the only cue**, as WCAG 1.4.1 requires. The header names the
scenario, the name carries a "(Scenario)" suffix, and a badge appears beside it.
Someone who cannot see the tint at all still knows exactly where they are.

**Proposed and removed records** are shown by pattern, not color: a dashed
outline and a struck-through, faded row. Both survive every form of color
blindness, and both are stated in text for screen readers.

---

## 1b. A task's circle on the diagram (v0.7.0)

A task is drawn as a small circle, and one attached to a system sits **inside**
that system's box — so the ring has to read against every fill in
`TYPE_PALETTE`, not just against the canvas.

| Ring color | Worst palette fill | Ratio | On white |
|---|---|---|---|
| **`#1B3A5C` (chosen)** | purple `#e8daef` | **8.69:1** | 11.63:1 |
| `#D4772C` (the app's selected orange) | purple `#e8daef` | **2.43:1 — fails** | 3.24:1 |

The second row is why **selection is an outer halo rather than a recolor**.
Recoloring the ring to the selected orange was the first attempt and it is
worse than useless: at 2.43:1 it is under the 3:1 WCAG 1.4.11 requires for a
non-text indicator, so a selected task inside a purple box would have been
*less* visible than an unselected one. The dark ring stays and the orange is
drawn as a concentric ring outside it, where its neighbors are the dark ring
(3.58:1) and the fill.

Checked against all eight palette fills, not a chosen one: purple 8.69, green
8.71, blue 9.46, orange 9.54, teal 9.61, plus white 11.63 and the scenario
tint 10.82. The worst case is what matters, and it is not the lightest fill —
an earlier note in CLAUDE.md said 9.4:1 on the basis of that wrong assumption.

The circle's **fill** carries the status (see 1c below). The fill is
decorative as far as the *shape* goes: against some box fills it is nearly the
same luminance (1.01:1 on magenta), and it is the **ring** that delineates the
circle, which is what 1.4.11 asks of a non-text indicator. That is also why the
ring keeps one color across all five statuses — recoloring it per status
would put the measurement above back in play five times over.

The circle carried a letter "T" in the first version and does not now — a
single letter inside an 11px circle was illegible at the zoom levels people
actually use, and it is not a label in any language.

**Color is not the only cue.** Selection also opens the details flyout. A
proposed task is drawn with a **dashed** ring and a retired one is struck
through, matching systems and flows — patterns, not colors. The status is in
the circle's hover card as words, and the whole task list is available as a
table in the Tasks catalog, which is what a screen reader user will use.

---

## 1c. Task status colors (v0.7.1, extended in 0.8.0)

The circle's fill says where the work stands. Seven states, and the only
contrast that has to hold is against the ring and the mark drawn inside it —
both `#1B3A5C`, as above.

| State | Fill | Ring and mark against it |
|---|---|---|
| Completed | `#b2dcb6` | 7.64:1 |
| Past its end date | `#f2b3ab` | 6.54:1 |
| Blocked | `#e8938a` | **4.97:1 (worst case)** |
| In progress | `#f6e08f` | 8.85:1 |
| Not started, past its start date | `#f8c489` | 7.33:1 |
| Automated, nothing recorded yet | `#93bde4` | 5.89:1 |
| Nothing recorded yet | `#dfe3e8` | 9.02:1 |

Every one clears 4.5:1, so the mark passes as text as well as the 3:1 that
1.4.11 asks of a non-text indicator. Measured over all seven fills rather than
inferred from the lightest — the mistake made twice before in this project and
recorded in section 1b.

**The two resting states are 1.53:1 apart, and that is on purpose rather than
an oversight.** `#93bde4` against `#dfe3e8` is nowhere near a contrast anybody
could rely on, so the blue is not what tells an automated task from a manual
one: the mark is. Automated draws a triangle, *nothing recorded yet* draws
nothing, and the gap between a mark and no mark does not depend on color
vision at all. The blue exists to make "which of these need a person" a scan
rather than a count, for the people who can use it — which is exactly the role
color plays everywhere else in this section. Raising the contrast between the
two would mean a darker blue, which would then be competing with the five
stage colors for attention it does not deserve: automation is not urgency.

**Blocked and Past its end date are deliberately both red**, which Ben asked
for and which is defensible only because the mark carries the distinction:
red means "needs attention" and the mark says which kind. They are not the
same red — 1.32:1 apart in luminance, so they are distinguishable side by side
— but anyone relying on hue alone will read both as "a problem", which is
true of both. The cross and the exclamation mark are what separate them, and
that is the same reliance on the mark that the rest of this section rests on.

**Each state also draws a mark inside the ring, and that is a requirement
rather than a flourish.** The stage fills cannot be separated by hue: *in
progress* yellow and *not started, past its start date* orange are 15 degrees
apart, which is no distinction at all under deuteranopia or protanopia, and
both sit beside a red at 7 degrees. Hue separation across the set runs from 15
to 179 degrees, and luminance ratios between pairs from 1.02 to 1.38:1 — so
anybody relying on lightness alone cannot separate them either. Color here is
a fast scan for people who can use it; the mark is the actual distinction, and
WCAG 1.4.1 is satisfied by the mark, not by the palette.

| State | Mark |
|---|---|
| Completed | a check |
| Past its end date | an exclamation mark |
| In progress | a half-filled disc |
| Blocked | a cross |
| Not started, past its start date | a hollow inner ring |
| Automated, nothing recorded yet | a triangle |
| Nothing recorded yet | **none** |

*Nothing recorded yet* deliberately has no mark: the absence of information is
shown as an absence, the same way the Tasks catalog shows a dash. And the
hollow ring is a ring rather than a dash because a horizontal bar is already
what a retired task draws across itself — two marks that look alike on one
canvas is worse than one that needs a glance at the key.

The diagram key lists each state in use with the real circles — the same component the
diagram draws, so the key cannot drift from what it explains. It appears only
once something on that diagram is actually color-coded; with tasks present but
nothing recorded, the key is a single gray circle labeled "Task", and with no
tasks at all there is no entry. The automated row follows the same rule
independently: it appears whenever something on the diagram is automated, and
is left out of the full key when nothing is, so the key never explains a color
that is not on screen. A key that explains colors appearing nowhere on
screen is noise, and noise in a key is read past. The hover card
names the state in words whenever the color says something the status does
not, which is the two date-driven states.

The cross is two strokes, so it reads at the size the exclamation mark does
and cannot be mistaken for it — which matters more here than elsewhere,
because those two share a color family.

**Known gap:** the marks have not been checked at small zoom by anyone but the
author. They are drawn inside an 11px-radius circle, and the "T" that used to
sit there was removed for being illegible at the zoom levels people actually
use. If a mark cannot be read at 0.5x the answer is a larger circle, not a
cleverer glyph.

## 1d. Category focus mode (v0.12.0)

The focus bar and the category chips. Computed over every pair rather than
inferred from the lightest, which is the mistake this document records twice
already.

| Pair | Ratio | Needs | |
|---|---|---|---|
| Bar label `#1B3A5C` on `#eef4fb` | 10.50:1 | 4.5:1 | pass |
| Note text `#4a5764` on `#eef4fb` | 6.68:1 | 4.5:1 | pass |
| "Show tasks" `#1B3A5C` on `#eef4fb` | 10.50:1 | 4.5:1 | pass |
| Chip text `#1B3A5C` on `#e8eef5` | 9.95:1 | 4.5:1 | pass |
| Remove glyph, hover `#1B3A5C` on `#c9d9e8` | 8.07:1 | 4.5:1 | pass |
| Chip text in the flyout, on white | 11.63:1 | 4.5:1 | pass |

**Two boundaries come in under 3:1 and neither is a 1.4.11 failure**, which is
worth stating precisely rather than reporting as a pass or as a failure:

- The focus bar's bottom border, `#cddcec` on white, is **1.40:1**. It
  separates a region from the content below it. A region is not a user
  interface component, and every control inside it carries its own boundary.
- A chip's outline, `#b7c9db` on white, is **1.69:1**, and its fill is only
  1.11:1 against the white flyout. 1.4.11 covers boundaries *needed to
  identify a control*; a chip is a value, and the value is its text at
  9.95:1. The remove button inside it has no border at all by design and is
  perceived by its glyph, the same way a text link is.

**So in the read view a chip reads as plain text with a faint outline rather
than as a chip.** That was measured and put to Ben in December 2026; his
answer was that it is fine. Recorded because it looks like an oversight to
anyone who measures it later, and it is a decision.

## 2. Color blindness

Source-blue and Destination-green were checked under simulated deuteranopia
(green-blind, the most common form), protanopia (red-blind), and tritanopia.

**Finding, stated plainly:** blue and green are distinguishable by *hue* to most
people, but they sit close together in *lightness*. Under deuteranopia the two
node fills differ by a contrast ratio of only 1.16:1. Someone with red-green
color blindness should not be expected to tell them apart by color alone.

Two things address this:

1. **Color is never the only cue.** Every node prints its type name inside it,
   and the type is also shown in the details panel and in the Systems table.
   This satisfies **WCAG 1.4.1 (Use of Color)** — the requirement is not that
   colors be distinguishable, but that color is not the *only* way information
   is conveyed.
2. Of the palettes tested, the chosen one gives the **best lightness separation**
   available while keeping every combination above AA. Two earlier candidates
   measured 1.01:1 and 1.10:1 under the same simulation.

If stronger visual separation is ever wanted, the options are different shapes
per type, or a pattern fill — both larger changes than color alone.

---

## 3. Keyboard operability

**Every function of the application can be reached and operated from the
keyboard**, with one exception named in section 6: dragging things around the
diagram, which is layout rather than data.

| Area | State |
|---|---|
| Sidebar navigation | 17 real `<button>`s with `aria-current="page"` on the open one. Were `<div>`s until 0.11.0 — unreachable by keyboard at all. |
| Opening a record from a catalog | The name cell is a `<button>`; the row keeps its click handler so the mouse behaves as before. |
| Schema breadcrumb | A `<button>`, not a `<span>`. |
| Sortable headers | Focusable, respond to Enter and Space, expose `aria-sort`. |
| Dropdowns | `Combo` everywhere a list of records is chosen: arrow keys, Enter, Escape, type-to-filter. |
| Dialogs | Focus moves in, is contained, Escape closes, focus returns. See section 5. |
| Narrow viewports | The collapsed sidebar is a disclosure with `aria-expanded`; Escape and the scrim both close it. |
| Skip link | First Tab stop on the page, jumps past the sidebar to `<main>`. |

**A control is never disabled by the press that activated it.** `disabled`
removes an element from the tab order, so a button that disables itself while
saving drops focus on `<body>` — which a screen reader announces as a cursor
jump, cutting off whatever it was about to read. Thirty-two buttons carry
`aria-disabled` plus a guarded handler instead; three form controls still use
`disabled`, named in section 6.

## 4. Structure, labels and announcements

| Area | State |
|---|---|
| Landmarks | `<nav>` with a name, `<main id="main-content">`, and the details flyout as a named `role="region"`. |
| Headings | The product name is the `<h1>`; every screen's title is an `<h2>`; every dialog's header text is an `<h2>` carrying the id its dialog is named by. |
| Form labels | Every control in the application has a programmatic name — `htmlFor` plus an id where there is visible text, `aria-label` where there is not. 40 controls were unnamed before 0.11.0, and 6 more carried a name that was *polluted* rather than missing (see below). |
| The definition marker | The small **i** beside a field that has a definition is rendered **outside** its `<label>`, in a `.field-label-row`. Inside the label it joined the field's accessible name, so a defined field announced as "Description i". It is focusable, so `aria-hidden` was not available as a fix. |
| Setting descriptions | The sentence under each Preferences setting is tied to its control with `aria-describedby`. |
| Control groups | A caption over a group of controls is a `.group-label` with `role="group"` and `aria-labelledby`, not a `<label>` that names nothing. |
| Validation | A summary with `role="alert"`; failing fields set `aria-invalid` and point at their message with `aria-describedby` in the Add windows. |
| Errors on anonymous screens | Sign-in, forgot-password, reset and the two-factor challenge all announce their errors through `role="alert"`. |
| Status messages | The notification banner is `role="status" aria-live="polite"`. One further polite `.sr-only` live region announces a sort result — "Sorted by Name, ascending" — which was silent before. |
| Opening a record | Focus moves to the panel's heading, which is both the announcement and the orientation. Closing returns focus to the row that opened it. |
| Icon-only buttons | Every `×`, the type-key information button and the navigation toggle carry an `aria-label`; decorative glyphs are `aria-hidden`. |
| The diagram | `role="img"` with a description, pointing at the Systems, Data Flows and Tasks tables, which carry the same information in navigable form. |

## 5. Dialogs

All nineteen windows in the application share one behavior, provided by
`useDialog`:

- Focus moves to the **dialog container** on open, not to its first control —
  which is the close button in every one of them. Focusing the container is
  what makes a screen reader read the dialog's name and role before its
  contents.
- Focus is **contained**: Tab wraps at both ends rather than walking out into
  the page behind.
- **Escape closes**, unless something nested has already claimed the key — a
  `Combo` with its list open keeps it, and a confirmation opened from inside a
  window closes only itself.
- Focus **returns to whatever opened it**, or to `<main>` where that element no
  longer exists.
- Each carries `role="dialog"` (or `role="alertdialog"` for confirmations),
  `aria-modal="true"` and a name.

**`inert` is not applied to the content behind a dialog**, which is a
deliberate limit rather than an oversight: these dialogs render inside the
application's own tree, so inerting the root would inert the dialog with it,
and doing it properly means moving all nineteen into a portal.
`aria-modal="true"` plus the focus containment above is what the criteria ask
for.

## 6. Reflow and zoom

- **320 CSS px** (WCAG 1.4.10): no horizontal scrolling, and nothing clipped.
  Measured in a 320px viewport: the document's scroll width equals its client
  width, and no control is drawn outside a clipping container. Before 0.11.0
  the content area reported a 630px scroll width against a 320px client width,
  with seven controls — Add Flow, Add Task, Export, both zoom buttons and the
  whole user menu — drawn outside an `overflow: hidden` container and therefore
  **unreachable by any gesture at all**.
- **200% and 400% zoom** (1.4.4): passes. The sidebar collapses to a toggle
  below 700px, and the toolbar and counts bar wrap rather than truncating.
- **Text-only resize** will not work: 145 rules use `px` font sizes. Page zoom
  is what satisfies 1.4.4, and that is the common case, but a browser setting
  that scales only text will not reach this application.
- **Data tables and the diagram scroll in their own containers**, which 1.4.10
  permits for two-dimensional content.

## 7. Screen reader support

**Tested with VoiceOver on Safari (macOS), 30 November 2026**, by the
maintainer, against a written script (`vpat/VOICEOVER-SCRIPT.md`). That testing
is what moved this section from "should work" to "does work", and it changed
the plan: it found one defect nothing else could have, and cleared the one risk
that would have meant a rebuild.

| Test | Result |
|---|---|
| Dropdowns (`Combo`, which draws its list through a portal) | **Flawless** — named, announced as a combo box, options read while arrowing, selection confirmed. This was the single biggest risk in the evaluation. |
| Landmarks, headings, skip link | Flawless |
| The whole authentication flow, including two-factor | Flawless |
| Error announcement on a failed sign-in | Announced, then **cut off** — see below |
| Opening a record | Announced nothing (fixed in 0.11.0: focus now moves to the heading) |
| Catalog table, `aria-sort` on headers | Read correctly; the **sort result** was silent (fixed) |
| Unlabeled fields | VoiceOver guessed correctly from adjacent text — which lowered the severity and did not make it correct, since the name was genuinely absent from the accessibility tree. Fixed regardless. |

**The cut-off error is the finding worth repeating**, because no other method
would have produced it. Pressing Sign In with a wrong password read `"In-"`,
then a sound, then silence. The cause was not the live region: it was that the
button disabled itself on press, which dropped focus to `<body>`, and the focus
change aborted the announcement the same press had triggered. The live region
added for 4.1.3 is what made a long-standing defect audible.

**Not tested:** NVDA and JAWS on Windows. Those do not guess from adjacent
text the way VoiceOver does, which is part of why the labeling work was done
properly rather than left at "it reads anyway".

## 8. Known gaps

Reported honestly rather than left for someone to discover.

- **The diagram is not navigable by screen reader.** It is an image with a
  summary. The equivalent information is fully available in the Systems, Data
  Flows and Tasks tables — the standard approach for a complex visualization —
  but it is not the same experience.
- **Dragging on the diagram has no keyboard equivalent**: moving a system box,
  adjusting where an arrow attaches or bends, and repositioning a task's
  circle all need a mouse. Nothing is unreachable, because position is layout
  only and every record is fully readable and editable from its catalog and
  flyout, but the gesture itself is mouse-only.
- **Three form controls still use `disabled` while a save is in flight** — the
  field-hide checkbox in Preferences and the two scenario dropdowns — so each
  briefly drops focus. They are controlled React inputs, where a guarded
  change handler can leave the control showing a value the application does not
  hold; that is a worse failure than the one it would fix, and none of the
  three has a live region attached.
- **`inert` is not applied behind dialogs** (section 5).
- **Text-only resize is not supported** (section 6).
- **No `prefers-reduced-motion` rules**, and two rules carry animations. Not
  yet assessed against 2.3.1 or 2.2.2.
- **Release notes render an `H2` inside an `H3`**, because the notes are
  markdown using `##`. A minor 1.3.1 irregularity; the fix is a heading-level
  offset when rendering.
- **In the details flyout, a required field sets `aria-invalid` without
  pointing at its message** with `aria-describedby`. The three Add windows do
  this correctly.
- **The task marks have not been checked at small zoom** by anyone but the
  author (section 1c).
- **No NVDA or JAWS testing** (section 7).
- **`#bbb` is used twice at roughly 1.9:1** (section 0).
- **Contrast is not verified for every small element.** Badges are measured as
  they are introduced:

  | Badge | Colors | Ratio | AA small text (4.5:1) |
  |---|---|---|---|
  | `badge-manual` — a data flow with manual steps | `#8a4b00` on `#fff3e0` | 6.20:1 | passes |
  | `fd-off` — a field marked not used | `#8a4b00` on `#fff3e0` | 6.20:1 | passes |
  | Account chip, secondary line | `#4a5764` on `#fff` | 7.40:1 | passes |
  | Account chip, avatar initials | `#fff` on `#2E75B6` | 4.84:1 | passes |
  | Account chip, name | `#1B3A5C` on `#fff` | 11.63:1 | passes |
  | Account menu item, hovered | `#1B3A5C` on `#f1f5f9` | 10.61:1 | passes |
  | Disabled input value | `#5a6472` on `#e4e9ef` | 4.91:1 | passes |

  The account chip moved out of the navy sidebar into the white toolbar in
  0.6.0, so none of its colors are inherited any more and all four were
  measured rather than assumed.

## 9. How these numbers were produced

Contrast ratios use the WCAG 2.1 relative luminance formula, computed directly
from the hex values in `TYPE_PALETTE` (`app.py`). Color-blindness figures use
standard linear transformation matrices for each type of dichromacy. The
canvas background is `#f5f8fb`. Anyone can re-run these; the calculation is a
dozen lines and depends on nothing beyond the palette values themselves.

**The structural and keyboard findings were measured in a running browser, not
read out of the source**, and that distinction earned itself three times during
this evaluation. Reading a window of source around each dialog produced the
wrong count of unnamed dialogs twice, because `aria-label="Close"` on a nested
button reads as the dialog's own name. The method that works is to open the
thing and compute the accessible name — walk `aria-labelledby`, `aria-label`,
`label[for]`, a wrapping `<label>`, then `title`, and report what is left.

**And the computed name has to be judged, not merely obtained.** The sweep that
produced the figure of 40 reported every control whose name came back empty,
which is not the same question as whether the name is right. Six controls in
the three Add windows had a name that was populated and wrong — "Description i",
because the definition marker sat inside the `<label>` — and a sweep looking for
`(none)` cannot see that. Read the names, do not just count the blanks.

Three measurement notes for whoever repeats this:

- **Chrome will not make its own window narrower than 500px**, which is why
  reflow went unmeasured for a session. Measure in an **iframe** sized to
  320px: it gets its own viewport, so media queries evaluate at its real width.
- **`.focus()` failing is completely silent** — no exception, no console line.
  Any claim that focus moved has to be checked by reading
  `document.activeElement` afterwards, which is how two separate focus bugs in
  this release were found after they had been declared fixed.
- **Some defects appear only where data exists.** The definition marker is
  rendered only for a field that has a definition, so which controls carried a
  polluted name depended on what that installation had defined. A sweep run
  against a fresh database would have found none of them and reported clean.
