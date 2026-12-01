# VPAT evaluation — working findings

Evidence log for the Accessibility Conformance Report (VPAT® 2.5 INT edition).
Written as testing happens so nothing is lost between sessions. This is **not**
the report; it is the evidence the report will be built from.

**Under test:** Data Lineage Tracker 0.10.0, local Docker instance at
`localhost:8765`, seeded fictional district.
**Browser:** Chrome 158.0.0.0 on macOS (Intel), viewport 1470×682, DPR 2.
**Account:** `vpat-test@example.gov`, SuperAdmin, two-factor not enrolled.
**Method so far:** DOM and accessibility-tree inspection, real `Tab` key
traversal with a `focusin` logger, computed-style reads, window resizing.
**Not yet done:** screen reader testing (VoiceOver script to follow), true 320px
reflow, Viewer-role pass, authentication screens, diagram internals, most
administration screens.

---

## Session 1 — 30 November 2026

### F-01 The entire primary navigation is unreachable by keyboard

**Severity: critical. WCAG 2.1.1 Keyboard (A), 4.1.2 Name, Role, Value (A).**

All 17 sidebar entries are plain `<div class="nav-item">` with no `role`, no
`tabindex` and no key handler:

```html
<div class="nav-item active"><span class="nav-icon">◎</span> Current Architecture</div>
<div class="nav-item nav-scenario" title=""><span class="nav-icon">□</span> Task leak check (Scenario)</div>
```

Measured: `document.querySelectorAll('.nav-item').length` = 17,
of which `tabIndex >= 0` = **0**.

A real `Tab` traversal of the signed-in diagram screen produces **13 stops**,
and not one is in the sidebar:

1. `nav.sidebar-nav` (the scroll container itself, focusable only because it scrolls)
2. view switcher combobox
3. account menu button
4–7. Add System, Add Flow, Add Task, Export
8–10. Zoom out, zoom level, zoom in
11. system types key
12. Open help
13. version badge

`read_page filter=interactive` agrees: 13 interactive elements, no navigation.

**What this means in practice.** A keyboard-only user who signs in cannot reach
Systems, Data Flows, Data Elements, Contributors, Tasks, Release Notes, Users or
Preferences. Scenarios are partly reachable because the view switcher combobox
lists them, which is the only reason this is not total.

**The fix is already in the codebase.** `.version-badge` does it correctly —
`role="button"`, `tabindex="0"`, `aria-label` — so the pattern exists and the
sidebar simply never got it.

### F-02 Table rows cannot be opened from the keyboard

**Severity: critical. WCAG 2.1.1 Keyboard (A).**

On the Systems catalog, `tbody tr` has `cursor: pointer` and a click handler but
`tabIndex` is `-1`. Opening any record's detail flyout therefore needs a mouse.
Combined with F-01 this is what takes the product from "some functionality" to
"most functionality" for keyboard users: the catalogs cannot be reached, and
where they can be reached by other means the records inside cannot be opened.

### F-03 Focus is not contained in dialogs, and Escape does not close them

**Severity: high. WCAG 2.4.3 Focus Order (A). Not a 2.1.2 keyboard trap.**

Measured with the **Your profile** window open, starting focus on `body`:
Tab visits **12 controls of the page behind the dialog** — view switcher,
account menu, Add System, Add Flow, Add Task, Export, three zoom controls,
system types key, help — before reaching the dialog's own Close button at stop
13 and "Add a picture" at 14.

The background is not `inert`, so those controls are operable while the dialog
is open: a keyboard user can press "+ Add System" from behind an open dialog.

`Escape` was pressed with the dialog open: `modalStillOpen: true`.

### F-04 Dialogs have no role, no accessible name, and do not receive focus

**Severity: high. WCAG 4.1.2 Name, Role, Value (A), 1.3.1 Info and Relationships (A).**

`.modal-overlay` carries no `role="dialog"`, no `aria-modal`, and no
`aria-label` or `aria-labelledby`. After opening the profile window,
`document.activeElement` is `BODY`.

The visible title "Your profile" is not a heading element — the document's only
heading at any time is the `<h1>` holding the application name. A screen reader
user gets no announcement that a dialog opened, no name for it, and no heading
to navigate to.

### F-05 Read-only fields take focus with no visible focus indicator

**Severity: high. WCAG 2.4.7 Focus Visible (AA). Introduced in 0.10.0.**

The Email and Role fields in the profile window are `readonly` (not `disabled`),
so they are in the tab order — `tabIndex: 0`, `readOnly: true` — and the rule
that styles them removes every indicator:

```css
input.input-fixed, input.input-fixed:focus {
  background: #f4f6f8; color: #555; cursor: default;
  border-color: #dfe3e8; outline: none; box-shadow: none;
}
```

Focus lands on them and nothing on screen changes. Two candidate fixes: add
`tabindex="-1"` so they are not focus stops, or give `:focus-visible` a real
indicator. The first is probably right — they are not editable.

Two other rules remove outlines and need checking against their replacements:

- `.login-box input:focus` replaces the outline with a 3px ring at **0.15 alpha**
  plus a blue border. On the sign-in screen. Needs measuring.
- `.tip-mark:hover, .tip-mark:focus` sets `outline: none` but inverts to white
  on blue, which is a visible change. Probably passes; measure.

### F-06 No `main` landmark and almost no heading structure

**Severity: medium. WCAG 1.3.1 (A), 2.4.1 Bypass Blocks (A).**

The document has exactly one landmark — `<nav aria-label="Main">` — and no
`<main>`, `banner` or `contentinfo`. The whole application shell is nested
`<div>`s.

There is exactly **one heading in the entire application**: the `<h1>` holding
"DATA LINEAGE TRACKER" in the sidebar. The view title ("Systems Catalog —
Current Architecture") is a `<span class="toolbar-title">`. So a screen reader
user cannot jump to the content, and there is no heading describing what they
are looking at.

Combined with the absence of a skip link (already recorded in
`ACCESSIBILITY.md`), 2.4.1 has no mechanism at all: no skip link, no landmarks
to jump between, no headings.

---

## What is already right

Worth recording as carefully as the failures, because these are what will let
the report say "Supports" honestly.

- **`lang="en"`** on `<html>`, correct page title. (3.1.1, 2.4.2)
- **No unlabeled form controls** anywhere tested: every input, select and
  textarea resolved to an accessible name, and every button and link had one.
  Zero exceptions on the diagram and Systems screens.
- **No duplicate `id`s, no positive `tabindex`.** (4.1.1, 2.4.3)
- **The diagram carries a real text alternative**: `role="img"` with
  "Data lineage diagram: 13 systems and 10 data flows. The Systems and Data
  Flows tables in the sidebar list the same information." Decorative SVGs are
  `aria-hidden="true"`. (1.1.1)
- **The account menu is a correct menu-button pattern**: `aria-haspopup="menu"`,
  `aria-expanded` that updates, `role="menu"` with `role="menuitem"` children.
- **The view switcher is a correct combobox**: `role="combobox"`,
  `aria-expanded`, `aria-autocomplete="list"`, `aria-invalid`, and an
  `aria-label`.
- **Catalog tables are real tables with sortable headers done properly**:
  `<table>`, `<th role="columnheader">`, `aria-sort` maintained as
  `ascending`/`none`, and `tabIndex="0"` so sorting is keyboard-operable. This
  is better than most applications manage. (1.3.1, 4.1.2)
- **Focus indicators are mostly the browser default and intact** — only four
  rules in 495 remove an outline, and three replace it with something.

### F-07 The schema breadcrumb's back-link is mouse-only

**Severity: medium. WCAG 2.1.1 Keyboard (A).** Found while fixing F-06.

`.crumb-link` in the schema drill-down was a `<span>` with an `onClick` and
`cursor: pointer` — the only way back out of a system's schema, and not
reachable from the keyboard. Same class of fault as F-01, one element.

---

## Fixed in this session

Five of the seven, plus F-07. Verified in the browser after each change, not
merely written.

| Finding | Fix | Verified |
|---|---|---|
| F-01 sidebar | All 12 render sites are `<button type="button">` with `aria-current="page"` on the active one; `.nav-item` gained button resets so it looks identical | 17 nav items, all `BUTTON`, all focusable; `aria-current` follows the view; active item still has its 3px `#5BA4E6` left border and `rgba(255,255,255,0.15)` background |
| F-05 read-only fields | `tabIndex={-1}` on the profile Email and Role inputs | both now report `tabIndex: -1`, no longer focus stops |
| F-06 `main` landmark | `.main-area` is now `<main id="main-content" tabIndex={-1}>` | `MAIN#main-content` present |
| F-06 headings | `.toolbar-title` and `.breadcrumb` are now `<h2>`, with `margin: 0` | every screen has an H2 naming it — "Systems Catalog — Current Architecture", "Lineage Diagram — Current Architecture" |
| F-06 skip link | `<a class="skip-link" href="#main-content">` as the first child of `.app` | it is the **first** tab stop, visible when focused, and Enter moves focus to `MAIN#main-content` |
| F-07 breadcrumb | `.crumb-link` is a `<button>` with the same resets | — |

Also while in there: the `nav-icon` spans (decorative symbols like ◎ and ▢)
are now `aria-hidden="true"`, so a screen reader reads "Systems (13)" rather
than "white square containing black small square Systems 13". And the scenario
items' `title={s.description || ''}` became `|| undefined`, because an empty
`title` attribute is a tooltip promise nothing keeps — the conditional-`title`
trap already recorded in `CLAUDE.md`.

**Four static checks green** after the change: `check_jsx.py`,
`check_identifiers.py --check`, `check_payloads.py --check`,
`gen_field_catalog.py --check`. `./tools/check_jsx.sh` — the authoritative
Babel compile — still needs running on Ben's machine before any commit.

**Still open from this session:** F-02 (table rows are mouse-only — five
tables, needs a decision between focusable rows and a real button in the name
cell) and F-03/F-04 (19 hand-rolled `.modal-overlay` call sites with no shared
component — focus containment, Escape, dialog role and name). Both deliberately
deferred until the evaluation is complete, so the Modal component is written
once against the full list of dialog findings.

**Release bookkeeping owed when this ships:** `ACCESSIBILITY.md` currently says
"No skip-to-content link" and lists focus trapping as a gap — the first is now
false. Version bump, release notes, the checklist, the knowledge base and the
adopter documentation all apply, per reminders 1 to 4. None of that is done
yet, deliberately: this is one piece of a larger accessibility release.

---

## Session 2 — 30 November 2026 — authentication

Two throwaway accounts created for the evaluation (`vpat-viewer@example.gov`,
Viewer; `vpat-admin@example.gov`, SuperAdmin). Credentials, the TOTP key and
the recovery codes are in `vpat/test-accounts.local.txt`, which is gitignored.
Ben's own `vpat-test@example.gov` was never touched — its password is unknown
to this evaluation by design.

### CORRECTION to F-04 — dialogs are better marked up than I reported

**I measured the wrong element.** F-04 said dialogs have no role, no
`aria-modal` and no accessible name. That was read off `.modal-overlay`, the
backdrop. The dialog is the `.modal` **inside** it, and the profile window
carries `role="dialog"`, `aria-modal="true"` and
`aria-labelledby="profile-title"`.

What is actually true, re-measured:

- **The profile dialog is correctly named and roled.** Supports.
- **The Add User dialog has `role="dialog"` and `aria-modal="true"` but no
  accessible name at all** — no `aria-label`, no `aria-labelledby`. So it is
  announced as an unnamed dialog.
- **No dialog has a heading element.** "Your profile" and "Add User" are
  `<div class="modal-header">`. The profile window's name resolves because
  `aria-labelledby` points at that div — but the div also contains the close
  button, so the computed name is the title *plus* the button's text.
- **Focus is still not moved into any dialog on open**, and **Escape still does
  not close**, and **focus is still not contained** — F-03 stands exactly as
  written, verified again here.

The inconsistency between dialogs is the real finding, and it is the
hand-rolled-19-times problem rather than a missing idea.

### F-08 Every error on the anonymous screens is visual only

**Severity: high. WCAG 4.1.3 Status Messages (AA), 3.3.1 Error Identification (A).**

Three separate failures tested, all identical in shape:

| Screen | Error produced | Markup |
|---|---|---|
| Sign in | "Incorrect email or password." | `.login-error`, no role, no `aria-live` |
| Choose a new password | "The new passwords do not match." | same |
| Two-factor challenge | "Code not recognized." | same |

On all three: **zero elements with `role="alert"`, `aria-live`, or
`role="status"` exist anywhere in the document**, no field gets
`aria-invalid`, nothing gets `aria-describedby`, and focus does not move. A
screen reader user presses the button and hears nothing at all.

**The application already knows how to do this.** The signed-in notification
banner is `role="status" aria-live="polite"`. The anonymous screens were
written separately and never got it.

### F-09 The 30-day checkbox fix from 0.10.0 has never worked — now fixed

**Severity: low (visual). Found by measurement, not by looking.**

Ben reported in 0.10.0 that "Remember this device for 30 days" sat too close to
its checkbox. The fix added `.login-box .check-inline { gap: 10px }`. The
measured gap between the checkbox's right edge and the first character was
**0px**.

Cause: `.login-box label` is `display: block` at specificity (0,1,1).
`.check-inline`'s `display: flex` is (0,1,0) and loses. `gap` means nothing on
a block container, so the property applied and did nothing. **This is the exact
collision `.form-group label.check-inline` already exists to solve**, one
selector along. Fixed as `.login-box label.check-inline { display: flex; … }`.

**Not yet seen rendering** — the fix was made after signing in past that
screen. Confirm it at the next sign-out.

### F-10 RETRACTED — the QR code is labeled, on its wrapper

I reported the enrollment QR as an unlabeled graphic. It is not. The wrapper
carries the label:

```jsx
<div className="qr-box" role="img"
     aria-label="Setup QR code for your authenticator app. If you cannot use
                 it, the key is written out below."
     dangerouslySetInnerHTML={{__html: data.qr_svg}} />
```

A `role="img"` container is a leaf to assistive technology, so the bare
`<svg>` inside it is never reached. **1.1.1 Supports here**, and the label even
tells the user where the alternative is.

**This is the second time in two sessions I have measured a child and missed
the labeled parent** — F-04 was the same mistake on `.modal-overlay` versus
`.modal`. The rule for the rest of this evaluation: when an element looks
unlabeled, walk up to the nearest `role` or `aria-label` before writing it
down. A DOM query that selects `svg` or `.modal-overlay` directly will keep
producing this error.

### F-04 scoped properly — 3 dialogs unnamed, not 19

Counted rather than assumed: 19 `role="dialog"` elements, **16 carry an
accessible name** within their opening tag, **3 do not** — two release-notes
modals and one other. Naming those three is a three-line change, not a sweep.

### F-11 Dialog state changes are not announced

**Severity: medium. WCAG 4.1.3 (AA).**

Confirming a code replaces the enrollment panel with ten recovery codes and the
warning that they are shown once. Nothing is announced, and focus does not
move. A screen reader user has no indication that enrollment succeeded or that
one-time codes are now on screen and will never be shown again.

### What the authentication screens get right

More than the list above suggests, and all verified:

- **Sign-in contrast passes AA throughout**: error text 5.44:1, secondary text
  5.33:1, field labels 7.46:1, the link 9.40:1, the button 11.63:1.
- **`autocomplete` is correct everywhere it matters** — `username`,
  `current-password`, `new-password`, `one-time-code`. That is **1.3.5 Identify
  Input Purpose (AA)**, which most applications fail outright.
- **The two-factor code field is exemplary**: `label[for]`, autofocused,
  `inputmode="numeric"`, `autocomplete="one-time-code"`.
- **"Choose a new password" is a real `<h1>`** naming the screen, and the
  password policy is stated in text (3.3.2).
- Every field on every authentication screen is programmatically labeled.
- The password field is cleared on a failed attempt and the email retained.
- Recovery codes are selectable text with Copy and Print buttons, and the
  confirmation checkbox is properly labeled.

### Still untested in authentication

The **forgot-password and reset screens**. Mail is not configured on this local
instance, so the emailed link cannot be followed; the `/reset-password` page
itself can still be audited directly and should be, next session.

---

## Session 3 — 30 November 2026 — four fixes

| Finding | Fix | Verified in the browser |
|---|---|---|
| F-08 silent errors | One `FormError` component, `role="alert"`, replacing all 7 raw `.login-error` sites; the resend note got `role="status"` | The live region is present and **empty before submit** (`[role=alert]` count 1), then gains "Incorrect email or password." — the insertion pattern screen readers announce reliably |
| F-04 unnamed dialogs | `aria-label` on the three that lacked one: What's new, Add/Edit release, Add/Edit task type | 19 of 19 dialogs now named |
| F-02 mouse-only rows | New `RowOpen` button component in the name cell of all five catalogs; the row keeps its click handler for mouse users, the button calls `stopPropagation` so the record does not open twice | 13 buttons on Systems, all focusable, font-weight 700 and 13px — identical to the `<strong>` they replaced. Focused the second one, pressed Enter, the flyout opened |
| F-09 checkbox gap | `.login-box label.check-inline { display: flex; … }` | `display: flex`, `gap: 10px`, **measured 10px** between the box and the text |

**`aria-invalid` was deliberately not added.** It would mean threading error
state into every field on five screens, and the criterion that was failing —
4.1.3 — is satisfied by the live region. Worth doing later as polish, not now.

### A mistake worth recording: the fix that did nothing, twice

The first attempt at the checkbox gap **made the CSS worse and all four static
checks stayed green.** I wrote the explanation as prose starting immediately
after a comment block's closing `*/`:

```css
   class carries the spacing of the place it was written for. */
   And `display: flex` has to be restated here, …
.login-box label.check-inline { display: flex; gap: 10px; }
```

Everything from `And` onward is not a comment. The parser discards until it
recovers, and what it discarded included **the rule I had just written**. The
browser reported `display: block, gap: 6px` — the old behavior — and I only
caught it because I measured the rendered gap instead of trusting the edit.

Two things follow:

- **This exact mistake is already in `CLAUDE.md`**, from 0.10.0: "my first edit
  spliced prose after the docstring's closing `\"\"\"`". That was Python; this
  was CSS. The file recorded the lesson and I walked into it anyway.
- **No check in this project can see a broken CSS rule.** `check_jsx.py`,
  `check_identifiers.py`, `check_payloads.py` and the catalog generator all
  passed on a stylesheet with garbage in the middle of it. The only thing that
  found it was reading a computed style out of the running page. Anything that
  changes CSS has to be verified by measuring the result, not by the checks
  going green.

---

## Session 4 — 30 November 2026 — the detail flyout

### F-12 Three of five `EditField` branches have no accessible name

**Severity: critical. WCAG 4.1.2 Name, Role, Value (A), 3.3.2 Labels or
Instructions (A).** This is the largest finding since the sidebar.

Measured on a system's edit view: **24 fields, 11 with no accessible name at
all.** The 13 that pass are all `Combo`-backed. Every plain text input, date
input and textarea is unnamed.

The cause is in one component, and the shape of it is the interesting part:

| `EditField` branch | Accessible name | How |
|---|---|---|
| `textarea` | **none** | — |
| `select` | yes | `ariaLabel={label}` passed to `Combo` |
| `checkbox` | yes | `aria-label={label}` |
| `date` | **none** | — |
| default text input | **none** | — |

The visible label is a `<span className="field-label">`, and the input has no
`id`, so there is no `label[for]` and no wrapping label — nothing connects the
two but proximity on screen.

**The component already knows the rule, twice.** The checkbox branch carries
this comment:

> `aria-label` is needed because the wrapping label has no text of its own —
> without it the checkbox would have no accessible name at all.

That reasoning was applied where the omission was *visible* — a bare checkbox
with no text beside it — and not to the three branches where a label sits right
next to the box and looks for all the world like it is attached. **A visible
label that is not programmatically associated is the single most common
accessibility defect in form-heavy applications**, and it is invisible to
everything except an accessibility tree.

**The fix is three `aria-label={label}` additions inside `EditField`** — the
same attribute, in the same component, that two sibling branches already use.
92 call sites inherit it. Worth doing in the development pass, not now.

Secondary, same component: the `invalid` state sets `aria-invalid` correctly
but renders "This field is required" as a plain `<div>` with no
`aria-describedby` linking it to the field, so a screen reader user hears that
the field is invalid without hearing why.

### The Add windows are correct, and that is the contrast worth noting

`ModalField` — which the three Add windows use — renders
`<label htmlFor={id}>`, a real association. So **creating** a record is
accessible and **editing** one is not, which is the kind of split nobody would
predict from the outside and which a sampling audit could easily miss by
checking the wrong one.

### F-13 The flyout does not take focus, and has no landmark

**Severity: medium. WCAG 2.4.3 Focus Order (A).**

Opening a record leaves `document.activeElement` on `body`. The panel is not
modal, so this is milder than the dialog case — nothing is trapped — but
pressing Enter on a record name produces no focus movement at all, and the
panel's content sits further along the tab order with nothing to say it
arrived.

The panel carries no `role` and no accessible name either. A `role="region"`
with `aria-label` naming the record would make it findable; it does have a real
`<h2>` with the record name, which is most of the way there.

### F-14 Reflow fails at 320px — the sidebar fills the screen

**Severity: high. WCAG 1.4.10 Reflow (AA).** The test Chrome's minimum window
width blocked in session 1, done properly.

Method: window at 1280px, `document.body.style.zoom = 4`, giving an effective
**320 CSS px** viewport — an approximation of 400% browser zoom, which is what
1.4.10 specifies. Measured:

| | |
|---|---|
| Effective viewport | 320 CSS px |
| Document scroll width | 1521 device px against a 1280 client width |
| **Horizontal scrolling required** | **yes, by ~60 CSS px** |
| Sidebar width | **260 of the 320 CSS px — 81% of the screen** |

The screenshot is unambiguous: the sidebar occupies the whole viewport and the
catalog is pushed off the right edge. The cause is already recorded in session
1 — **the only media query in the entire stylesheet is for print**, so the
260px sidebar never collapses.

The data table and the diagram are **exempt**: 1.4.10 allows two-dimensional
content to scroll, and both already scroll inside their own containers. The
failure is the application shell around them.

**200% zoom passes** (1.4.4 Resize Text, AA): at an effective 640px there is no
horizontal scrolling, the navigation is intact, the content is visible, and the
sidebar is 41% of the viewport. So the application survives the zoom level most
people actually use, and fails the one the standard sets.

The remedy is a breakpoint that collapses the sidebar below roughly 700px —
which would also fix the 500px observation from session 1, where the sidebar
held 52% of the screen.

---

## Session 5 — 30 November 2026 — modals, diagram, administration

### F-12 is systemic, with one shape and three instances

The flyout finding generalizes. Measured per screen with the same accessible-
name algorithm:

| Screen | Controls | Unnamed | Why |
|---|---|---|---|
| Sign-in, password change, 2FA | all | **0** | real `<label for>` |
| Add System / Flow / Task | 16 | **0** | `ModalField` renders `<label htmlFor={id}>` |
| Users, Releases | 0 | — | no form controls |
| **Flyout edit view** | 24 | **11** | `EditField`: label is a `<span>`, input has no `id` |
| **Preferences** | 25 | **24** | `.pref-row` holds the text, `.pref-control` holds the input, **no `<label>` element anywhere** |
| **Audit Log filters** | 6 | **5** | two date inputs, a text box and a select |

**One defect, one shape:** wherever a visible label is drawn as a *sibling
element* rather than a `<label>`, the control has no accessible name. Wherever
a real `<label for>` or an explicit `aria-label` is used, it is correct.

So **4.1.2 Name, Role, Value (A)** and **3.3.2 Labels or Instructions (A)**
cannot be claimed as Supports. Roughly **40 controls across three screens** are
affected, against three other surfaces that are exemplary.

Confirmed shape in Preferences:

```
.pref-row            →  "Application title"  "Shown in the sidebar header."
  .pref-control      →  <input>          ← no id, no <label>, no aria-label
```

### The Add windows get error handling genuinely right

Submitting an empty Add System form produces, all verified:

- `aria-invalid="true"` on each offending field;
- an error message per field with an `id`, and **`aria-describedby` on the
  field pointing at it** — checked that the ids really are referenced, not
  merely present;
- a **`role="alert"` summary**: "Please complete: Name, Type, Managed By."

That is **3.3.1 Error Identification** and **3.3.3 Error Suggestion** properly
done, and it is the standard the rest of the application should be measured
against rather than an exception to excuse. Focus is not moved to the first
error, which is best practice rather than a requirement.

**Escape still does not close it** (tested again here), and focus is still not
moved into the dialog on open.

### Dialog names computed from the header include the close button

The Add System dialog's accessible name comes out as **"Add System ×"**,
because `aria-labelledby` points at `.modal-header`, which contains the title
*and* the close button. Minor, and exactly why the three dialogs named in
session 3 were given `aria-label` instead.

### The diagram is a labeled image, and that holds up

- `role="img"` with "Data lineage diagram: 13 systems and 10 data flows. The
  Systems and Data Flows tables in the sidebar list the same information."
- **Zero focusable elements inside the SVG**, which is *consistent* with
  `role="img"`: assistive technology treats it as a leaf, so there is nothing
  half-exposed. It is an image with a text alternative, not a broken widget.
- Zoom controls are properly labeled, and the zoom level button announces its
  value — "Zoom is 100 percent. Reset to 100 percent."
- The legend is real text.

For **2.1.1**, opening a record from the diagram is mouse-only, but the same
record opens from its catalog, which is now keyboard-operable — so the
*function* has a keyboard path. Dragging to reposition is layout only.

A caveat on my own method: the probe used for this sweep queries
`div,span,li,td,tr` and **does not look inside SVG**, so its
`clickableNotFocusable: 0` for the canvas is a limit of the query, not a
finding. Session 1's wider query found the node rectangles and flow lines are
`cursor: pointer` with `tabIndex -1`, and that is still true.

### Administration screens

- **Preferences** has an excellent heading structure — `H2: Preferences` with
  eleven `H3` section headings — and the worst labeling in the application.
  Structure and semantics came apart.
- **Users** is clean: a proper table, no unnamed buttons, sortable headers. The
  six `span.sort-arrow` elements with `cursor: pointer` are decorative children
  of the focusable `<th>`, so they are not a finding.
- **Release Notes** is clean, and heading-rich — but the order is irregular:
  each release renders `H3` for its title and `H2` for sections *inside* it, so
  an `H2` appears beneath an `H3`. That comes from the release notes being
  markdown with `##` headings. Minor 1.3.1 point, worth one line in the report.
- **Audit Log** carries the filter-labeling fault above.

## Session 6 — 30 November 2026 — remediation items 1 and 2

### F-12 fixed — `EditField` names every branch

All five branches carry `aria-label`, and the two call sites passing `label=""`
now pass `ariaLabel` instead, so they no longer produce an empty name. Checked
across all five record types rather than only the one where the fault was
found: Data Flows had three more instances and Contributors one, two of them in
hand-written inputs rather than in `EditField` at all.

### F-15 Pressing a button that then disables itself destroys focus

**Criteria: 2.4.3 Focus Order, and it undermines 4.1.3 Status Messages.**
Found by Ben's VoiceOver run; invisible to every other method used here.

Measured in Chrome with a 25ms poll on `document.activeElement`, signing in
with a wrong password:

    before:  INPUT#login-password  ->  BODY            (and stays there)
    after:   INPUT#login-password  ->  BUTTON "Sign In" (and stays there)

The jump to `BODY` is what VoiceOver announces with its cursor-moved sound, and
why Ben heard `"In-"`, a bell, then silence: the `role="alert"` added in session
3 began speaking and was cut off by the focus change the same press had caused.
So the live region was working — the focus loss was eating it.

**Thirty-five controls, not the 26 first counted.** The first sweep matched only
the bare `disabled={busy}` form and missed nine written as `disabled={busy ||
!code}` and friends, which have the same defect whenever the busy half is what
changes.

**Fixed for all 32 buttons** by `offWhen(busy, handler)`, spread into the
element: `aria-disabled` announces the control as unavailable and leaves it
focusable, and the guarded handler is what actually stops a second press. The
six `type="submit"` buttons also needed a guard in the submit handler, because
`aria-disabled` does not stop a form submitting. Where a condition mixed a busy
flag with a validity gate, only the busy half moved — a button that was already
unavailable before the press has no focus to lose.

Verified in the browser, on a save slowed to 900ms: the button reads `Saving…`,
carries `aria-disabled="true"`, renders at 0.55 opacity with a default cursor,
keeps focus throughout, and two further presses during the flight produced
**no second request**.

Also fixed in passing: `.btn` had **no disabled styling at all**, so every
button mid-save looked entirely pressable and only its label said otherwise.

**Residual, deliberate: three form controls keep plain `disabled`** — the
field-hide checkbox in Preferences and the two scenario `<select>`s. They are
controlled React inputs, so ignoring a change in a guarded handler can leave
the DOM showing a value the state does not hold, which is a worse failure than
the one being fixed. No live region is tied to any of the three. To be stated
in the report rather than papered over.

### F-16 Labels that look attached and name nothing — Preferences, the audit filters, and two hand-written windows

**Criteria: 4.1.2 Name, Role, Value and 3.3.2 Labels or Instructions.** The
roadmap scoped this as 24 preference rows plus 5 audit filters. Measuring every
screen and every window — accessible name computed per control, rather than
reading the source — found **40 unnamed controls in four places**, and cleared
several surfaces the source had made look suspect:

| Place | Unnamed | Why |
|---|---|---|
| Preferences | 24 | the name sat in a separate `<div>`; "On, pop up button" twenty-four times |
| Audit Log filters | 5 | a `<label>` above a control with no `htmlFor`; a placeholder is not a name |
| Add/Edit User | 7 | hand-written, so it never got what `ModalField` always did |
| Add/Edit Release | 4 | same |

All four are `htmlFor` plus an id now, and in Preferences the sentence under each
setting is `aria-describedby`, so it is read as part of the field. That sentence
is the only place a setting's reasoning appears on screen, which is why carrying
it mattered rather than just the name.

**Already clean, verified rather than assumed:** all five record flyouts (read
and edit), the Add System / Add Flow / Add Task / Add Scenario / Add Contributor
windows, the resource add and edit forms, the export dialog, Your Profile, and
the field-definition editor. The shared `ModalField` / `ReqField` / `Combo`
components had been doing this correctly all along — every defect here was in a
window written by hand.

**Not a finding:** the logo file input is `display: none`, so it is not in the
accessibility tree at all. The visible control is the button that triggers it.

#### Two `<label>`s were naming nothing at all

Found while sweeping, and a different fault from the above: a `<label>` with no
`for` and no control inside it is read as plain text.

- **The export dialog's "Format"** sat over four radio buttons, so the *group*
  had no name — a screen reader read "SVG, radio button, 1 of 4" with nothing
  saying what was being chosen. It is a `role="group"` with `aria-labelledby`
  now.
- **The resource edit window's "File"** sat over a sentence naming the attached
  file. It is a statement, not a field.

Both now use a `.group-label` span that shares the `.form-group label` rule, so
the two cannot drift apart visually.

#### One stale sentence, fixed in passing

The Add User window said to share the temporary password by another channel
"— email delivery isn't configured yet". Email has been configurable since
0.9.0, and whether it is configured is a fact about the deployment rather than
about the software, which static text cannot know. It now reads "through a
separate channel rather than by email", which is the advice regardless.

### F-17 Nothing announced the sort result, and opening a record moved nothing

**Criterion: 4.1.3 Status Messages, plus 2.4.3 Focus Order.** Both from Ben's
VoiceOver run (tests 4 and 5): the table reordered silently, and activating a
record name said nothing.

**Sorting** now writes to one polite `.sr-only` live region — "Sorted by Name,
ascending". `aria-sort` was already read correctly on the header; only the
result was silent. Verified with a MutationObserver over three presses,
including the case that would have failed quietly:

    ""  ->  "Sorted by Name, descending"
    ""  ->  "Sorted by ID, ascending"
    ""  ->  "Sorted by Name, ascending"

The empty strings are the point. Setting a live region to the text it already
holds changes nothing in the DOM, so nothing is announced — sorting by Name,
then ID, then Name again would have gone quiet on the third press. Clearing
first guarantees a change.

**Opening a record** moves focus to the panel's heading, which answers the
announcement and the orientation together, and the panel is now a `role="region"`
named by that heading — which closes F-13 as well. Closing returns focus to the
row that opened it. Measured end to end:

| Action | Focus lands on |
|---|---|
| Open a record | `H2#detail-panel-title` "District Student Information Systems" |
| Press Edit | `H2#detail-panel-title` "Edit: District Student Information…" |
| Press Cancel | `H2#detail-panel-title` (read mode) |
| Type in a field | stays in the `INPUT` — no focus stolen |
| Close the panel | the `button.row-open` that opened it |

#### Two faults the measurement found that reading the code would not

- **The first version focused nothing at all.** Selecting a record sets its
  identity immediately and *fetches* the record, so at the moment the identity
  changed the panel was still closed and there was no heading in the document.
  The effect ran, `headingRef.current` was null, and the result was
  indistinguishable from having written no code: focus stayed on `<body>`. It
  has to watch the panel being open as well, because the heading appears one
  render later.
- **Pressing Edit dropped focus to `<body>`** — F-15's defect from a third
  direction. Edit is *replaced* by Save and Cancel, so the control that was
  pressed leaves the document, and a focused element that is removed takes
  focus with it. `aria-disabled` cannot help here; the fix is that a mode
  change moves focus to the heading, which also announces the mode.

**And one guard that matters:** the opener is only restored if it is still in
the document and is not `<body>` itself — a record opened from a diagram node,
or by anything that did not take focus, otherwise sends focus to `<body>` on
close, which is the thing being fixed. The fallback is the `<main>` region,
which already carries `tabIndex -1` for the skip link.

### F-14 fixed — reflow at 320px, and a worse fault behind it

**Criterion: 1.4.10 Reflow.** The sidebar is a fixed 260px — 81% of 320 — and
the only media query in the entire stylesheet was the print one.

Below 700px the sidebar is now an off-canvas drawer behind a toggle:
`aria-expanded` and `aria-controls` on the toggle (a disclosure, not a dialog),
focus into the first nav item on open and back to the toggle on close, Escape
and the scrim both close it, and choosing a destination closes it because it
covers the content it is navigating to. The breakpoint is 700 rather than 320
because that is where the layout stops working, and a tablet in portrait wants
the toggle anyway.

**`visibility: hidden` is what keeps the closed drawer out of the tab order** —
verified by calling `.focus()` on a nav item while closed and confirming
`document.activeElement` stayed on `<body>`. A transform alone would have left
seventeen invisible focusable buttons, which is worse than no breakpoint.

#### The real failure was not a scrollbar, it was clipping

Measuring a true 320px viewport found `.main-area` — which is
`overflow: hidden` — reporting a **630px scroll width**. So **Add Flow, Add
Task, Export, both zoom buttons and the entire user menu were drawn outside a
clipping container: present, valid, and unreachable by any gesture at all.**
A horizontal scrollbar fails 1.4.10; a control you cannot scroll to is worse,
and nothing announced it. Both bars wrap now.

Measured before and after, at 320 and at 500:

| | before | after |
|---|---|---|
| Page scrolls sideways | no | no |
| `.main-area` scroll width at 320 | **630px** (clipped) | 320px |
| Controls drawn off-screen | **7** | 0 |

And at 1200px, to prove nothing moved: the toggle is `display: none`, the
sidebar is `static`, 260px, visible and focusable, nothing clipped.

#### A transition broke focus, silently

The first version put `visibility` in the sidebar's transition list for both
states. A transition applies to the state being moved *to*, and `visibility`
is a **discrete** property — transitioned, it flips partway through the
duration rather than at the start. So for the first ~100ms of opening, the
drawer was still `hidden`, the first nav item was still unfocusable, and
`.focus()` did **nothing at all**: focus sat on the toggle.

`.focus()` failing is completely silent — no exception, no warning — so this
was only visible by reading `document.activeElement` after the click. The open
state now omits `visibility` from its transition and the closing state keeps
it, which is the only place it was wanted: without it the panel vanishes before
it has finished sliding away.

**Chrome will not make its own window narrower than 500px**, which is what
stopped this being measured properly in session 5. The measurements above were
taken in a 320px iframe, which gets its own viewport and so evaluates media
queries at its real width.

### F-03, F-04 and F-11 fixed — dialog focus, naming and headings

**Criteria: 2.4.3 Focus Order, 4.1.2 Name Role Value, 1.3.1 Info and
Relationships.** Nineteen hand-rolled `.modal-overlay` call sites, none of
which managed focus.

`useDialog(open, onClose)` is a **hook on the element that already exists**,
not a wrapper component. Replacing two opening and two closing divs at
nineteen sites is the splice `check_jsx.py` has already passed once with
orphaned tags left behind, and a mis-paired tag in this file is a blank page.
A `ref` plus one hook call per component changes no structure at all.

Measured on ten dialogs reached directly, plus the nested case:

| | result |
|---|---|
| Focus moves to the dialog on open | 10 / 10 |
| Dialog has a heading in its header | 10 / 10 |
| Tab wraps forward from the last control | yes |
| Shift+Tab wraps back from the first | yes |
| Escape closes | 10 / 10 |
| Focus returns to the opener | 9 / 10, tenth falls back to `<main>` |
| Typing inside a dialog unaffected | yes |

Focus goes to the **dialog container**, not its first control, which is the
close button in every one of these: focusing the container is what makes a
screen reader read the dialog's name and role before its contents.

#### F-04 was undercounted twice, and the cause is the same both times

Session 2 corrected "19 dialogs unnamed" to "3". The real number is **four**,
and **three of them are not the three that session named**: `AddTaskModal`,
`UserFormModal`, `AddContributorModal` and `SystemTypesEditor` had no
accessible name at all.

Both wrong counts came from reading a four-line window of source around each
overlay. That window picks up `aria-label="Close"` on the **close button**
and reads it as the dialog's name, and it misses attributes that sit on the
next line. The correct method is the one already recorded for labels:
open each dialog and compute the name. All nineteen are named now, verified
that way rather than by reading.

#### F-11 fixed: the id moved off the div that holds the close button

`aria-labelledby` pointed at `.modal-header`, which contains the close button,
so names computed as "Add System Close". Each header's text is now an `<h2>`
carrying the id — which fixes the name **and** gives every dialog a heading,
one edit instead of two. `WhatsNewModal` had already worked around this with
an explicit `aria-label` and a comment saying why; that comment is what made
the pattern obvious.

#### The listener had to move to `document`, and measuring is what found it

The first version attached the key handler to the overlay and ignored Escape
when `e.defaultPrevented` was set, so that `Combo` — which calls
`preventDefault()` on Escape while its list is open — would keep the key.

**React attaches its handlers at the root container, which is above every
overlay.** So a native listener on the overlay runs *first*, `defaultPrevented`
is still false, and one Escape closed the dropdown and the whole window
together. Measured: `dialogSurvivedComboEscape: false`.

On `document` the handler bubbles last, so anything nested has already had its
turn. Two guards replace the `stopPropagation` that is meaningless once every
dialog listens at the same node: the event must have come from inside this
dialog, and this dialog must not contain another one. Verified afterwards:
Escape with a list open closes only the list; the next Escape closes the
dialog; and a `ConfirmDialog` opened from inside the scenario window closes
only itself, returning focus to the button that opened it.

`document` and `<body>` count as "inside", which closed a hole the first guard
had: with focus on `<body>` after a stray backdrop click, Escape was dead.

#### Two components would have crashed on a conditional hook

`NotificationsModal` and `WhatsNewModal` both open with
`if (!items.length) return null;`. A hook inserted below that is a conditional
hook: the render where items first arrive changes the hook count and React
throws, which in this file is a blank page. Both now call it above the early
return. Checked mechanically across all nineteen — no others.

#### `inert` on the background was dropped, deliberately

The roadmap promised it. These dialogs render inside `.app`, so inerting the
app root would inert the dialog with it, and doing it properly means portaling
all nineteen out of the tree — a far larger change than this one, for
something `aria-modal="true"` plus a real focus trap already covers. Stated
here rather than quietly skipped.

### F-18 Six controls had a name that was populated and wrong

Found during 0.11.0's own smoke test, **after** the release that fixed F-16 —
and it is F-16's criterion (4.1.2 Name, Role, Value) failing in the way that
sweep could not see.

The six, with the name each one actually computed to:

| Window | Control | Computed name |
|---|---|---|
| Add System | Description | `Description i` |
| Add System | Data Classification | `Data Classification i` |
| Add System | Notes | `Notes i` |
| Add Data Flow | Manual Steps | `Manual Steps i` |
| Add Data Flow | Data Steward | `Data Steward i` |
| Add Task | Expected end | `Expected end i` |

`FieldInfo` renders the definition marker — `span.tip-mark`, `role="img"`,
`tabIndex={0}`, with its own `aria-label` — and it was rendered *inside* the
`<label>`. Content inside a `<label>` forms part of the accessible name of the
control that label names, so the marker joined the field's name. A screen
reader announces "Description i", or substitutes the marker's `aria-label` and
announces "Description What "Description" means".

**Why F-16's sweep missed it.** That sweep computed every control's accessible
name and reported the ones that came back **empty**. These came back populated.
An empty name and a polluted name fail the same success criterion, and only one
of them is what a search for `(none)` returns.

**Why `aria-hidden` is the wrong fix.** The marker is focusable by design — it
is how a keyboard user reaches a field's definition, which is the whole point of
F-16's sibling work. A focusable `aria-hidden` element is a worse defect than
the one being repaired.

**Fixed** by moving the marker out of the `<label>` into a `.field-label-row`
flex wrapper that carries the label's own bottom margin. Verified by
measurement rather than inspection: zero markers inside labels across the three
Add windows, zero polluted names, zero controls left unnamed — so no label
association was broken in the move — and the label-to-input gap is 4px with and
without a marker, unchanged.

**Scope note for the report.** The marker renders only for a field that *has* a
definition, so which controls were affected depended on what this installation
had defined. A fresh database would have shown fewer, possibly none. Any future
sweep of this kind has to run against a populated deployment to mean anything.

## Open questions for later sessions

- ~~**Reflow (1.4.10, AA) is not yet tested properly.**~~ Answered in session 6
  by measuring in a 320px iframe rather than resizing the window — see F-14.
  The original note read: Chrome clamps its window
  to 500px, so the 320px condition was not reached. At 500px there is no
  page-level horizontal scrolling, but the sidebar holds 260px — 52% of the
  viewport — and the data table scrolls horizontally inside its own container,
  which is permitted. Retest at 1280px with 400% page zoom.
- There is **one media query in the entire stylesheet**, for print. No
  responsive breakpoints, which is why the sidebar does not collapse.
- **No `prefers-reduced-motion` rules**; two rules carry animations. Check what
  they animate (2.3.1, 2.2.2).
- 145 rules use `px` font sizes. Not a failure on its own — page zoom satisfies
  1.4.4 — but text-only resize will not work. Confirm which the report claims.
- Whether a search control exists on the catalogs: none found on Systems.
