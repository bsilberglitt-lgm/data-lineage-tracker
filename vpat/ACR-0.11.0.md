# Accessibility Conformance Report

## Data Lineage Tracker, version 0.11.0

**Based on VPAT® Version 2.5Rev — International Edition**

---

## Report information

| | |
|---|---|
| **Name of product / version** | Data Lineage Tracker, v0.11.0 |
| **Report date** | 1 December 2026 |
| **Product description** | A web application for recording data lineage in a state education agency: the systems that hold data, the flows between them, the data elements that travel, the people accountable for each, and the manual and automated tasks a flow depends on. It includes an interactive lineage diagram, record catalogs, a database-schema browser, scenario planning, an append-only audit trail, and role-based administration. |
| **Contact information** | https://github.com/bsilberglitt-lgm/data-lineage-tracker (issues) |
| **Notes** | This report covers the web application only. It does **not** cover files a user exports from the application (diagram SVG, PNG, JPG, or print-to-PDF output) — see "Chapter 10" below. Three findings in this report are open known issues rather than claims of conformance; each is named in the relevant row. |
| **Evaluation methods used** | See "How this was evaluated" below. |

---

## How this was evaluated

This report is backed by a written evaluation record rather than an unsupported
assertion. Three documents in the product repository are the evidence:

- **`ACCESSIBILITY.md`** — the measurement record: every contrast ratio, the
  reflow measurements, and the screen reader results.
- **`vpat/FINDINGS.md`** — the working findings, F-01 to F-18, including two
  corrections and one retraction made during the evaluation.
- **`vpat/ROADMAP.md`** — the remediation plan that produced version 0.11.0.

**Methods.** Manual inspection in a running browser (Chromium, December 2026);
programmatic measurement of computed accessible names, computed styles, focus
behavior and element geometry via the DOM; contrast computed from source color
values using the WCAG relative-luminance formula; reflow measured in a 320 CSS
px viewport; and one scripted screen reader pass.

**Screen reader testing.** VoiceOver on Safari (macOS), 30 November 2026, by
the product maintainer, against a written script (`vpat/VOICEOVER-SCRIPT.md`).
**NVDA and JAWS on Windows have not been tested.** This is a material limit on
the scope of this report: VoiceOver infers names from adjacent text in cases
where NVDA and JAWS do not, so a defect VoiceOver tolerates may be more severe
for a Windows user.

**Baseline.** The evaluation targeted **WCAG 2.1 Level AA**. Because this
edition of the template reports against WCAG 2.2, the nine criteria added in
2.2 were assessed separately for this report; where that assessment was
possible it is reflected below, and where it was not the row says so plainly
rather than claiming conformance.

**A note on method, because it changed the results.** Several figures in this
evaluation were wrong when read from source code and right when measured in a
running browser — the count of unnamed dialogs was wrong twice for this reason.
A sweep that reported controls whose accessible name was *empty* also missed
six controls whose name was *populated and wrong*. Conformance claims here rest
on measurement of the running application, not on inspection of the source.

---

## Applicable standards and guidelines

| Standard / guideline | Included in report |
|---|---|
| [Web Content Accessibility Guidelines 2.0](https://www.w3.org/TR/2008/REC-WCAG20-20081211/) | Level A — Yes; Level AA — Yes; Level AAA — No |
| [Web Content Accessibility Guidelines 2.1](https://www.w3.org/TR/WCAG21/) | Level A — Yes; Level AA — Yes; Level AAA — No |
| [Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/) | Level A — Yes; Level AA — Yes; Level AAA — No |
| [Revised Section 508 standards (2017)](https://www.access-board.gov/ict/) | Yes |
| [EN 301 549 v3.2.1 (2021)](https://www.etsi.org/standards) | Yes |

---

## Terms

The terms used in the Conformance Level column are defined as follows:

- **Supports** — the functionality of the product has at least one method that
  meets the criterion without known defects, or meets the criterion with
  equivalent facilitation.
- **Partially Supports** — some functionality of the product does not meet the
  criterion.
- **Does Not Support** — the majority of product functionality does not meet
  the criterion.
- **Not Applicable** — the criterion is not relevant to the product.
- **Not Evaluated** — the product has not been evaluated against the criterion.
  This is used in this report **only** where stated, and is confined to the
  criteria listed in "Criteria not evaluated" below.

---

## Criteria not evaluated

Stated up front rather than left for a reader to discover by scanning the
tables. Exactly one criterion in the Level A and AA tables was not evaluated:

- **2.4.11 Focus Not Obscured (Minimum)** — WCAG 2.2, Level AA. The application
  has a sticky toolbar across the top of the content area; whether a focused
  element can scroll fully beneath it was not tested.

Level AAA was not evaluated and no Level AAA conformance is claimed.

---

# WCAG 2.2 Report

## Table 1: Success Criteria, Level A

| Criteria | Conformance Level | Remarks and Explanations |
|---|---|---|
| **1.1.1 Non-text Content** | Supports | Icon-only controls (every `×`, the system-type information button, the navigation toggle) carry `aria-label`. Decorative glyphs are `aria-hidden`. The lineage diagram is `role="img"` with a text description that states the number of systems and flows and points to the Systems, Data Flows and Tasks tables, which carry the same information in navigable form. |
| **1.2.1 Audio-only and Video-only (Prerecorded)** | Not Applicable | The product contains no audio or video content. |
| **1.2.2 Captions (Prerecorded)** | Not Applicable | No audio or video content. |
| **1.2.3 Audio Description or Media Alternative (Prerecorded)** | Not Applicable | No audio or video content. |
| **1.3.1 Info and Relationships** | Partially Supports | Landmarks (`nav` with a name, `main`, the details flyout as a named `role="region"`), heading hierarchy, `htmlFor`/id label association, `aria-sort` on sortable headers, and `role="group"` with `aria-labelledby` for control groups are all present. **Two known defects:** release notes are authored in Markdown and render an `h2` inside an `h3`, producing an irregular heading level; and in the details flyout a required field sets `aria-invalid` without pointing at its message with `aria-describedby` (the three Add windows do this correctly). |
| **1.3.2 Meaningful Sequence** | Supports | Reading and navigation order follow the visual order; no CSS-reordered content was found that changes meaning. |
| **1.3.3 Sensory Characteristics** | Supports | Instructions do not depend on shape, size or visual location alone. |
| **1.3.4 Orientation** *(2.1)* | Supports | No orientation lock is applied. |
| **1.3.5 Identify Input Purpose** *(2.1)* | Supports | `autocomplete` is set on the identity and credential fields: `username`, `current-password`, `new-password`, and `one-time-code` on the two-factor field. |
| **1.4.1 Use of Color** | Supports | Color is never the only cue. Each task status draws a distinct mark inside its circle (check, exclamation, half-disc, hollow ring, triangle) in addition to its fill, and a legend names each state in text. Proposed records in a scenario use a dashed outline — a pattern rather than a color — and retired records are drawn with a horizontal bar. |
| **1.4.2 Audio Control** | Not Applicable | The product plays no audio. |
| **2.1.1 Keyboard** | Partially Supports | Every function of the application can be reached and operated from the keyboard **except dragging on the lineage diagram**: moving a system box, changing where an arrow attaches or bends, and repositioning a task circle require a pointing device. These gestures affect diagram layout only — no record data is reachable solely by dragging, and every record is fully readable and editable from its catalog and detail panel — but the gestures themselves have no keyboard equivalent. |
| **2.1.2 No Keyboard Trap** | Supports | Dialogs contain focus deliberately while open, and all nineteen can be left with Escape, which also returns focus to the control that opened them. No trap was found. |
| **2.1.4 Character Key Shortcuts** *(2.1)* | Supports | The product implements no single-character key shortcuts. |
| **2.2.1 Timing Adjustable** | Partially Supports | Sessions expire after an idle period (default **8 hours**) and after an absolute **30 days**. The idle period is configurable by an administrator but **not by the end user**, and **no warning is presented before a session expires**. Unsaved input in an open form would be lost on expiry. |
| **2.2.2 Pause, Stop, Hide** | Supports | The only animations are a 0.16 s panel entry and a 0.12 s tooltip fade. Neither loops, neither auto-updates, and neither exceeds five seconds. |
| **2.3.1 Three Flashes or Below Threshold** | Supports | No content flashes. |
| **2.4.1 Bypass Blocks** | Supports | A skip link is the first tab stop on the page and moves focus to `<main id="main-content">`, past the 17-item sidebar. |
| **2.4.2 Page Titled** | Supports | The document is titled "Data Lineage Tracker". The product is a single-page application and the title does not change per view; the current view is announced by its `<h2>` heading and by `aria-current="page"` in the sidebar. |
| **2.4.3 Focus Order** | Supports | Focus order follows the visual order. Opening a record moves focus to the detail panel heading; closing returns it to the control that opened the record, or to `<main>` where that control no longer exists. |
| **2.4.4 Link Purpose (In Context)** | Supports | Every link and button has a name describing its purpose in context. |
| **2.5.1 Pointer Gestures** *(2.1)* | Supports | No multipoint or path-based gestures are used. Diagram dragging is single-pointer and depends on the end position, not the path taken. (The absence of a non-dragging alternative is reported under 2.5.7.) |
| **2.5.2 Pointer Cancellation** *(2.1)* | Supports | Activation occurs on the up-event. Diagram items distinguish a press that moved (a drag) from one that did not (opening the record) on release. |
| **2.5.3 Label in Name** *(2.1)* | Supports | Accessible names contain the visible label text. Six controls previously computed to a name that included an adjacent information marker ("Description i"); this was corrected in 0.11.0 by moving the marker outside the `<label>`. |
| **2.5.4 Motion Actuation** *(2.1)* | Not Applicable | No functionality is operated by device or user motion. |
| **3.1.1 Language of Page** | Supports | `<html lang="en">`. |
| **3.2.1 On Focus** | Supports | Receiving focus does not initiate a change of context. |
| **3.2.2 On Input** | Supports | Changing a control does not automatically submit a form or change context. |
| **3.2.6 Consistent Help** *(2.2)* | Supports | The help control appears in the same relative location on every screen, beside the version number, and opens a searchable knowledge base. The articles offered for the current screen are listed first. |
| **3.3.1 Error Identification** | Partially Supports | Validation failures are announced through a `role="alert"` summary that names the missing fields, and failing fields set `aria-invalid`. **Known defect:** in the details flyout a required field sets `aria-invalid` without associating its message via `aria-describedby`, so the specific message is available visually but not programmatically tied to the field. The three Add windows do this correctly. |
| **3.3.2 Labels or Instructions** | Supports | Every control has a visible label or an `aria-label`. Each Preferences setting carries a description tied to its control with `aria-describedby`. |
| **3.3.7 Redundant Entry** *(2.2)* | Supports | No process requires the user to re-enter information already provided in the same session. Creating a contributor from an existing account auto-populates the name. |
| **4.1.1 Parsing** *(obsolete in 2.2)* | Not Applicable | Removed from WCAG 2.2. No duplicate `id` values or unclosed-element defects were observed. |
| **4.1.2 Name, Role, Value** | Supports | Addressed comprehensively in 0.11.0. Forty controls previously had no programmatic name and six more had a name that was populated but incorrect; all were corrected and verified by computing the accessible name of every control on every screen and in every window. Custom controls expose appropriate roles and states (`aria-expanded`, `aria-current`, `aria-sort`, `aria-modal`, `aria-disabled`). |

## Table 2: Success Criteria, Level AA

| Criteria | Conformance Level | Remarks and Explanations |
|---|---|---|
| **1.2.4 Captions (Live)** | Not Applicable | No live media. |
| **1.2.5 Audio Description (Prerecorded)** | Not Applicable | No video content. |
| **1.4.3 Contrast (Minimum)** | Partially Supports | Text contrast is measured rather than assumed, and recorded in `ACCESSIBILITY.md`. All eight system-type palette colors clear AA for their label text (6.85:1 to 9.27:1), as do the task status fills, badges, and the account chip. A failure found in v0.3.0 (`#888` and `#999` secondary text, 32 uses, 2.58:1 to 3.54:1) was corrected to `#6b6b6b` (4.82:1 to 5.33:1). **Known defect:** `#bbb` remains in two places — the schema breadcrumb separator and the "none" tag — at approximately **1.9:1**. These were retained as a deliberate design decision on the basis that they are decorative, which is arguable for the separator and weaker for the "none" tag. |
| **1.4.4 Resize Text** | Supports | Browser page zoom to 200% and 400% was tested: the sidebar collapses to a toggle below 700 px and the toolbar and counts bar wrap rather than truncate. **Limitation:** the stylesheet uses `px` font sizes in 145 rules, so a browser setting that scales text only — without page zoom — will not resize this application's text. |
| **1.4.5 Images of Text** | Supports | No images of text are used. An organization may upload a logo image, which is author-supplied content outside the product's control. |
| **1.4.10 Reflow** *(2.1)* | Supports | Measured in a 320 CSS px viewport: document scroll width equals client width, and no control is drawn outside a clipping container. Before 0.11.0 the content area reported a 630 px scroll width against a 320 px client width, with seven controls drawn outside an `overflow: hidden` container and therefore unreachable by any gesture; this was corrected. Data tables and the diagram scroll within their own containers, which this criterion permits for two-dimensional content. |
| **1.4.11 Non-text Contrast** *(2.1)* | Supports | Measured over every palette entry rather than inferred from the lightest. System-type borders against the canvas range from 4.43:1 to 7.15:1 against a 3:1 requirement. The task circle ring is 8.69:1 against the worst system fill it can be drawn on and 11.63:1 on white; status marks measure at worst 6.54:1 against their own fill. |
| **1.4.12 Text Spacing** *(2.1)* | Supports | Verified by applying the criterion's required overrides (line height 1.5, letter spacing 0.12em, word spacing 0.16em, paragraph spacing 2em) to the running application: of 31 text-bearing controls and cells measured, **none** became clipped, and no horizontal scrolling was introduced. |
| **1.4.13 Content on Hover or Focus** *(2.1)* | Partially Supports | Tooltips appear on hover **and on keyboard focus**, are **dismissible** with Escape, and are **persistent** (no auto-timeout; they remain until dismissed or focus leaves). **They are not hoverable:** the tooltip closes on `mouseleave` of the trigger with no grace period, and the bubble is positioned clear of the trigger, so a pointer cannot be moved onto the tooltip content to read it. |
| **2.4.5 Multiple Ways** | Partially Supports | The product is a single-page application with persistent sidebar navigation to every screen, plus in-application breadcrumbs in the schema browser and a searchable help system. There is **no global search across records**; a given record is located by navigating to its catalog and sorting. |
| **2.4.6 Headings and Labels** | Supports | Headings and labels describe topic or purpose. Every screen title is an `<h2>`; every dialog's header text is an `<h2>` that names the dialog. |
| **2.4.7 Focus Visible** | Supports | Verified programmatically: all 33 interactive elements present on the main view produced a visible computed-style change on receiving focus (outline, box-shadow, background or border). Where `outline: none` is used it is replaced by a visible alternative — a 3 px focus ring on sign-in fields, a background inversion on the information marker. |
| **2.4.11 Focus Not Obscured (Minimum)** *(2.2)* | **Not Evaluated** | The application has a sticky toolbar across the top of the content area. Whether a focused element can scroll entirely beneath it was not tested. See "Criteria not evaluated". |
| **2.5.7 Dragging Movements** *(2.2)* | Partially Supports | The product has three dragging operations, all on the lineage diagram: moving a system box, re-anchoring or bending a flow arrow, and repositioning a task circle. **None has a single-pointer alternative, so for that functionality this criterion is not met.** All other functionality in the product is operable without dragging, and the dragging operations affect diagram layout only — the underlying records are fully readable and editable from the catalogs and detail panels without any dragging. |
| **2.5.8 Target Size (Minimum)** *(2.2)* | Partially Supports | Measured on the main view. Task circles on the diagram present a **34 × 34 px** hit target (the drawn ring is 11 px; an invisible larger hit disc is deliberately provided), which exceeds the 24 × 24 px minimum. **Five controls fall below 24 px in one dimension:** the zoom reset (46 × 17), the system-types information button (17 × 18), the version/release-notes badge (54 × 18), the help button (20 × 20) and the view switcher (153 × 22). Several of these are spatially isolated and may qualify for the criterion's spacing exception, but that exception was not individually assessed for each control. |
| **3.1.2 Language of Parts** | Supports | All content is in the page's declared language. |
| **3.2.3 Consistent Navigation** | Supports | Navigation is in the same relative order on every screen. |
| **3.2.4 Consistent Identification** | Supports | Components with the same function are identified consistently; shared components (field rows, dropdowns, dialogs) are implemented once and reused. |
| **3.3.3 Error Suggestion** | Supports | Validation messages name the specific problem and the values involved — for example, a refused date pair states both dates and which subtask they belong to. |
| **3.3.4 Error Prevention (Legal, Financial, Data)** | Supports | Destructive actions are confirmed before they occur, and the confirmation names what will be affected, including cascading deletions and whether the action can be undone. Record edits are reversible from the append-only audit trail. |
| **3.3.8 Accessible Authentication (Minimum)** *(2.2)* | Supports | Authentication requires a password and, where enabled, a time-based one-time code. No cognitive function test (puzzle, transcription of distorted text, memorization) is required. Password and code fields are standard text inputs and do not block paste or password managers; `autocomplete` is set appropriately. Ten single-use recovery codes provide an alternative when an authenticator is unavailable. |
| **4.1.3 Status Messages** *(2.1)* | Supports | The notification banner is `role="status"` with `aria-live="polite"`. A further polite screen-reader-only live region announces sort results ("Sorted by Name, ascending"), which were previously silent. Validation summaries use `role="alert"`. The live region clears before it sets, so repeating the same message still announces. |

## Table 3: Success Criteria, Level AAA

**Not evaluated.** No Level AAA conformance is claimed. Some AAA criteria are
incidentally met — most system-type color combinations exceed the 7:1 AAA
threshold for normal text (`ACCESSIBILITY.md` section 1) — but the level as a
whole was not assessed.

---

# Revised Section 508 Report

## Chapter 3: Functional Performance Criteria

| Criteria | Conformance Level | Remarks and Explanations |
|---|---|---|
| **302.1 Without Vision** | Partially Supports | The application was tested with VoiceOver and the core workflows — authentication including two-factor, navigation, catalogs, record detail, dropdowns and dialogs — are operable without vision. **The lineage diagram is not navigable without vision:** it is exposed as a labeled image with a summary, and the equivalent information is provided in the Systems, Data Flows and Tasks tables. Diagram layout changes (dragging) require vision and a pointing device. Not tested with NVDA or JAWS. |
| **302.2 With Limited Vision** | Partially Supports | Page zoom to 400% and reflow at 320 px are supported, and contrast is measured throughout. Limits: text-only resize is not supported (145 `px` font rules), and two decorative gray values remain at approximately 1.9:1. |
| **302.3 Without Perception of Color** | Supports | No information is conveyed by color alone; every task state carries a distinct shape mark, and scenario states use dash patterns. Verified against standard dichromacy transformations (`ACCESSIBILITY.md` section 2). |
| **302.4 Without Hearing** | Not Applicable | The product conveys no information by sound. |
| **302.5 With Limited Hearing** | Not Applicable | No audio content. |
| **302.6 Without Speech** | Not Applicable | No speech input is required. |
| **302.7 With Limited Manipulation** | Partially Supports | All functionality except diagram dragging is keyboard operable, and no multipoint or path-based gestures are used. The three diagram dragging operations require a pointing device and fine motor control; they affect layout only. |
| **302.8 With Limited Reach and Strength** | Supports | No functionality requires sustained physical effort, reach, or simultaneous actions. |
| **302.9 With Limited Language, Cognitive, and Learning Abilities** | Supports | Plain-language labels and error messages; a contextual help system; destructive actions confirmed with text naming the consequence; field-level definitions that an administrator can author and that appear beside the field. No time limit shorter than eight hours. |

## Chapter 4: Hardware

**Not Applicable.** The product is web-based software and includes no hardware
component.

## Chapter 5: Software

| Criteria | Conformance Level | Remarks and Explanations |
|---|---|---|
| **501.1 Scope** | — | The product is a web application. Per E205.4, WCAG conformance is reported in the WCAG tables above and applies here. |
| **502 Interoperability with Assistive Technology** | Partially Supports | The product is standard HTML and ARIA rendered in a browser and inherits the platform accessibility services the browser provides. Verified with VoiceOver on Safari (macOS). Not verified with NVDA or JAWS on Windows. |
| **503 Applications** | Supports | The product does not disrupt platform accessibility features and does not override user-selected contrast or color settings. |
| **504 Authoring Tools** | Partially Supports | The product allows authoring of content that other users read: record descriptions, notes, field definitions, help text and release notes. It **preserves** accessibility information in that content, but provides **no accessibility guidance or checking** to the author, and release-note content authored in Markdown can produce an irregular heading level (see 1.3.1). |

## Chapter 6: Support Documentation and Services

| Criteria | Conformance Level | Remarks and Explanations |
|---|---|---|
| **602.2 Accessibility and Compatibility Features** | Supports | `ACCESSIBILITY.md` documents the accessibility features and known limitations, and ships with the product. An in-application help article, "Using the tracker with a keyboard or a screen reader", describes keyboard operation for end users. |
| **602.3 Electronic Support Documentation** | Supports | Documentation is Markdown rendered as HTML by the repository host, and the in-application help is part of the application and meets the WCAG criteria reported above. |
| **602.4 Alternate Formats for Non-Electronic Support Documentation** | Not Applicable | No non-electronic documentation is provided. |
| **603.2 Information on Accessibility and Compatibility Features** | Supports | Support is provided through the public repository's issue tracker, which is the same channel for all support requests. |
| **603.3 Accommodation of Communication Needs** | Partially Supports | Support is offered through a single written channel (repository issues). No telephone or alternative-format support channel is offered. |

---

# EN 301 549 Report

EN 301 549 v3.2.1, Chapters 9, 10 and 11 incorporate WCAG by reference; those
determinations are in the WCAG tables above and are not repeated here.

| Chapter | Conformance Level | Remarks and Explanations |
|---|---|---|
| **4.2 Functional performance statements** | Partially Supports | See Chapter 3 of the Section 508 report above; the same determinations apply. |
| **5.1 Closed functionality** | Not Applicable | The product is not closed functionality; assistive technology can be attached. |
| **5.2 Activation of accessibility features** | Supports | Platform accessibility features are not blocked or overridden. |
| **5.3 Biometrics** | Not Applicable | No biometric identification is used. |
| **5.4 Preservation of accessibility information during conversion** | Supports | The product performs no document conversion that would strip accessibility information. (Diagram export is addressed under Chapter 10.) |
| **5.5 Operable parts** | Partially Supports | Operable parts are discernible and keyboard operable, with the diagram dragging exception reported under 2.1.1 and 2.5.7, and the target-size findings reported under 2.5.8. |
| **5.6 Locking or toggle controls** | Supports | Toggle state is exposed programmatically (`aria-expanded`, `aria-current`, checkbox state) and visually. |
| **5.7 Key repeat** | Not Applicable | The product does not alter platform key-repeat behavior. |
| **5.8 Double-strike key acceptance** | Not Applicable | The product does not alter platform key acceptance behavior. |
| **5.9 Simultaneous user actions** | Supports | No function requires simultaneous user actions. |
| **6 ICT with two-way voice communication** | Not Applicable | No voice communication. |
| **7 ICT with video capabilities** | Not Applicable | No video capability. |
| **8 Hardware** | Not Applicable | No hardware component. |
| **9 Web** | Partially Supports | See the WCAG 2.2 tables above. |
| **10 Non-web documents** | **Partially Supports — out of scope of testing** | The product can export the lineage diagram as SVG, PNG or JPG, and offers print-to-PDF. **These exported files were not evaluated and are not covered by this report.** The raster exports (PNG, JPG) are images without text alternatives. The SVG export carries the diagram's text as text but no structural markup or summary. An organization distributing an exported diagram should treat it as it would any other image or non-web document and provide its own alternative. |
| **11 Software** | Not Applicable | The product is a web application reported under Chapter 9. |
| **12.1 Product documentation** | Supports | See 602 above. |
| **12.2 Support services** | Partially Supports | See 603 above. |
| **13 ICT providing relay or emergency service access** | Not Applicable | The product provides no relay or emergency service functionality. |

---

## Summary of open issues

Collected here so a reviewer does not have to assemble them from the tables.
Each is a known defect or a stated limit, not a surprise.

| # | Issue | Criteria affected | Severity |
|---|---|---|---|
| 1 | Diagram dragging (move a system, re-anchor or bend an arrow, move a task circle) has no keyboard or single-pointer alternative. Layout only; no record data is affected. | 2.1.1, 2.5.7, 302.1, 302.7 | Moderate |
| 2 | `#bbb` used in two places (breadcrumb separator, "none" tag) at approximately 1.9:1. | 1.4.3, 302.2 | Moderate |
| 3 | Five controls below 24 × 24 px; spacing exception not individually assessed. | 2.5.8 | Moderate |
| 4 | Tooltips are not hoverable — the pointer cannot be moved onto the tooltip content. | 1.4.13 | Minor |
| 5 | Session expires after 8 hours idle with no prior warning; the period is administrator-configurable but not user-adjustable. | 2.2.1 | Minor |
| 6 | Release notes render an `h2` inside an `h3` because the notes are authored in Markdown. | 1.3.1 | Minor |
| 7 | In the details flyout, a required field sets `aria-invalid` without `aria-describedby` pointing at its message. | 1.3.1, 3.3.1 | Minor |
| 8 | No global search across records. | 2.4.5 | Minor |
| 9 | Text-only resize unsupported (145 `px` font rules); page zoom is the supported path. | 1.4.4, 302.2 | Minor |
| 10 | The lineage diagram is a labeled image, not a navigable structure. Equivalent information is in the Systems, Data Flows and Tasks tables. | 302.1 | By design |
| 11 | Three form controls still use `disabled` during a save, briefly moving focus. Each is a controlled input where the alternative risks displaying a value the application does not hold. | 4.1.2 | By design |
| 12 | `inert` is not applied to background content behind dialogs; `aria-modal` with a real focus trap is used instead. Correcting this requires moving all nineteen dialogs into a portal. | 4.1.2 | By design |
| 13 | **Not tested with NVDA or JAWS on Windows.** | Scope limit | — |
| 14 | **2.4.11 Focus Not Obscured (Minimum) not evaluated.** | Scope limit | — |

---

## Legal disclaimer

This Accessibility Conformance Report is provided by the maintainer of the
Data Lineage Tracker for informational purposes, and describes the product at
version 0.11.0 as evaluated on the dates stated above. It is not a warranty.
Accessibility is affected by the browser, operating system and assistive
technology in use, and by content that an adopting organization authors within
the product. An organization adopting this product should conduct its own
assessment against its own obligations.

The product is open source and the evaluation record is published with it, so
any claim in this report can be independently re-tested; `ACCESSIBILITY.md`
section 9 describes how each figure was produced.

---

*VPAT® is a registered service mark of the Information Technology Industry
Council (ITI).*
