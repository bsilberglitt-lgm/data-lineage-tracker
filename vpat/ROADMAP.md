# Accessibility remediation roadmap — Data Lineage Tracker

Written against measured results, not assumptions. Evidence for every item is
in `FINDINGS.md`; the screen reader results come from Ben's VoiceOver run on
Safari, 30 November 2026, using `VOICEOVER-SCRIPT.md`.

Each item names **the criterion it moves** and what it would move it to.

---

## What the VoiceOver run changed

**The big risk did not materialize.** `Combo` — every dropdown in the
application, rendering its listbox through a portal — **works flawlessly**:
named, announced as a combo box, options read as you arrow through, selection
confirmed. That was the one thing DOM inspection could not settle and the one
result that could have added a major rebuild. It did not. No work needed.

**Landmarks, headings, the skip link and the whole authentication flow were
flawless**, which independently confirms this week's fixes and means the
sign-in, password-change and two-factor screens need nothing further.

**One result softens an item and one adds a new one:**

- **VoiceOver reads the unlabeled fields correctly anyway** (Test 2), because
  Safari guesses from adjacent text. That lowers the *user impact* for
  VoiceOver users — it does **not** fix the criterion. The accessible name is
  genuinely absent in the accessibility tree, which is what automated tools
  read and what other screen readers rely on; NVDA and JAWS do not guess the
  same way. The item stays, at lower severity.
- **A new finding: disabling the button you just pressed destroys focus.**

---

## Already done this week (uncommitted)

| Fix | Moves |
|---|---|
| Sidebar: 17 `<div>`s → `<button>` with `aria-current` | 2.1.1, 4.1.2 |
| Catalog rows: `RowOpen` button in the name cell, five tables | 2.1.1 |
| Skip link, `<main>`, view title as `<h2>` | 2.4.1, 1.3.1 |
| Read-only profile fields out of the tab order | 2.4.7 |
| Schema breadcrumb `<span>` → `<button>` | 2.1.1 |
| `FormError` with `role="alert"` across seven sites | 4.1.3, 3.3.1 |
| Accessible names on the three unnamed dialogs | 4.1.2 |
| The 0.10.0 checkbox gap, which had never applied | — (visual) |
| `EditField`: `aria-label` on all five branches, five record types | 4.1.2, 3.3.2 |
| `offWhen` on 32 busy buttons, plus six submit guards | 2.4.3, unblocks 4.1.3 |
| `.btn` disabled styling, which did not exist | — (visual) |
| 40 controls named: Preferences, audit filters, Add User, Add Release | 4.1.2, 3.3.2 |
| Export "Format" radios as a named `role="group"` | 1.3.1 |
| A polite live region, and the sort result announced in it | 4.1.3 |
| Focus into the flyout on open, back to the opener on close | 2.4.3 |
| The flyout as a named `role="region"` | 1.3.1, closes F-13 |
| Edit/Cancel no longer drop focus on `<body>` | 2.4.3 |
| Sidebar becomes a toggle below 700px; both bars wrap | 1.4.10 |
| `useDialog` on all 19 dialogs: focus in, return, trap, Escape | 2.4.3 |
| Every dialog named and given a heading; the id off the header div | 4.1.2, 1.3.1, closes F-11 |

---

## 1. Must do — Level A failures

### 1a. Give every control an accessible name

**Moves 4.1.2 Name, Role, Value and 3.3.2 Labels or Instructions from Does Not
Support to Supports.** About 40 controls, one defect shape, three places:

| Place | Controls | Fix | Effort |
|---|---|---|---|
| `EditField` — textarea, date, text branches | 11 per record | `aria-label={label}`, exactly as the `select` and `checkbox` branches already do | **3 lines** |
| Preferences `.pref-row` | 25 | the row has no `<label>` at all; give the control an id and the text a `<label htmlFor>` | half a day |
| Audit Log filters | 5 | same | an hour |

Start with `EditField`: three lines, and it fixes every edit view in the
application at once.

### 1b. The Modal component

**Moves 2.4.3 Focus Order and completes 4.1.2 for dialogs.** 19 hand-rolled
`.modal-overlay` call sites, no shared component. One `<Modal>` owning: focus
moved in on open, focus returned on close, focus contained while open, Escape
to close, background `inert`, and the header as a real heading.

Also folds in the smaller dialog findings: names computed as "Add System ×"
because `aria-labelledby` points at a header containing the close button, and
the fact that nothing is announced when enrollment succeeds and the recovery
codes appear.

**A day, and the only genuinely risky item here** — it touches every dialog in
an 11,900-line single file, and `check_jsx.py` passing proves very little about
it. Worth doing in one pass precisely so it is reviewed once, carefully.

### 1c. Stop disabling the button that has focus

**Moves 2.4.3, and stops 4.1.3 being undermined.** Found by the VoiceOver run,
and invisible to every other method.

```jsx
<button type="submit" className="login-btn" disabled={busy}>
  {busy ? 'Signing in…' : 'Sign In'}
</button>
```

Press Sign In with a wrong password and the sequence is: focus is on the
button → `setBusy(true)` disables it → **a disabled element cannot hold focus,
so the browser drops focus to `<body>`** → VoiceOver sounds its cursor-moved
bell and stops speaking → the `role="alert"` error begins and is cut off.

That is exactly what Ben heard: *"In‑"*, a bell, silence. The live region added
this week is what made a long-standing defect audible.

**35 controls use this pattern**, not the 26 first counted — nine are written
`disabled={busy || !code}` and were missed by a grep for the bare form. The fix is `aria-disabled="true"` plus an
early return in the handler — which keeps the button focusable and announces
it as unavailable — or simply not disabling it and guarding against a second
submit. Half a day for all 26, and the sign-in and save paths are the ones
that matter.

---

## 2. Should do — Level AA failures

### 2a. Reflow at 320px

**Moves 1.4.10 Reflow from Does Not Support to Supports.** At the 320 CSS px
equivalent the sidebar occupies **260px of 320 — 81% of the screen** — and the
content is pushed off the right edge, requiring horizontal scrolling.

The cause is that **the only media query in the entire stylesheet is for
print**. The remedy is a breakpoint below roughly 700px that collapses the
sidebar to a toggle. The data table and the diagram are exempt as
two-dimensional content and already scroll in their own containers.

**200% zoom already passes**, so this is about the standard's threshold rather
than everyday use. Half a day to a day, depending on how the collapsed sidebar
should behave.

### 2b. Announce what changed

**Moves 4.1.3 Status Messages.** Two places the VoiceOver run found silent:

- **Sorting a column reorders the table with no announcement.** `aria-sort` is
  read correctly on the header — only the *result* is silent. A polite live
  region saying "Sorted by Name, ascending" is an hour.
- **Opening a record announces nothing** and focus stays where it was. Moving
  focus to the panel's `<h2>` (with `tabindex="-1"`) solves the announcement
  and the orientation together. An hour.

---

## 3. Polish — worth doing, not required

- `aria-describedby` linking `EditField`'s "This field is required" to its
  field. The Add windows already do this correctly; the flyout sets
  `aria-invalid` without the association.
- `role="region"` and an accessible name on the detail flyout.
- Release notes render an `H2` inside an `H3`, because the notes are markdown
  using `##`. A heading-level offset when rendering would fix it.
- `aria-invalid` on the sign-in fields after a failed attempt.

---

## Suggested order

1. ~~**`EditField` labels**~~ — done, verified across all five record types.
2. ~~**Disabled-button focus**~~ — done, verified by measurement: focus now
   stays on the button where it used to fall to `<body>`. Three form controls
   are a documented residual (see F-15).
3. ~~**Preferences and audit filter labels**~~ — done. 40 controls, not 29:
   the Add User and Add Release windows had the same fault and were not in the
   original count. Every other surface measured clean.
4. ~~**Announcements** (sort, record open)~~ — done, measured. Also fixed a
   third instance of the disabled-focus family: pressing Edit removed the
   button being pressed and dropped focus on `<body>`.
5. ~~**Reflow breakpoint**~~ — done, measured at 320 and 500 in an iframe,
   and at 1200 to prove nothing moved. Found a worse fault than the one it was
   for: seven controls were clipped out of reach, not merely scrolled off.
6. ~~**The Modal component**~~ — done as a hook rather than a component, for
   the structural reason given in F-03. Found a React event-ordering bug that
   would have made Escape close a window when the person meant to close a
   dropdown, and two components where the hook would have crashed as a
   conditional hook.

Items 1 to 4 are roughly **a day and a half together** and move three Level A
criteria and one AA criterion. Item 5 is half a day to a day. Item 6 is a day
on its own.

**This is a release.** Accessibility fixes are user-visible, so reminder 1
applies: version bump, release notes, the checklist in both formats, the
knowledge base and the adopter documentation. `ACCESSIBILITY.md` needs rewriting
rather than amending — it currently lists as gaps several things that are now
fixed, and does not mention the labeling defect at all.
