# VoiceOver test script — Data Lineage Tracker 0.10.0

For Ben to run. Everything here is something **DOM inspection cannot settle**;
anything already measurable has been measured and is in `FINDINGS.md`.

Write what you actually hear, not what you think it meant. "It said something
about a system" is less useful than "Data Lineage Tracker, Systems Catalog, Current
Architecture, heading level 2". If a step is ambiguous, say so — an unclear
result is a real result.

**About 30–40 minutes.** Tests 1 and 2 are the ones that could change the
remediation plan; if you only have time for part of it, do those.

---

## Setup

1. **Safari**, not Chrome. Safari has the best VoiceOver support on macOS, and
   testing in the weakest combination first tells you nothing useful. (We can
   repeat in Chrome later if you want the comparison.)
2. Start the app and sign in as the SuperAdmin test account before turning
   VoiceOver on — signing in with it running is a separate test, done at step 7.
3. **Cmd + F5** turns VoiceOver on and off.

Three keys do almost everything here:

| Keys | What it does |
|---|---|
| **Ctrl + Option + →** | Move to the next item and read it |
| **Ctrl + Option + Space** | Activate the thing you are on |
| **Ctrl + Option + U** | Open the rotor — then ← / → to switch between Headings, Links, Form Controls, Landmarks |

Say **Ctrl + Option** as **VO** below, which is how the documentation writes it.

---

## Test 1 — The dropdowns (the one that matters most)

**Why:** every dropdown in the application is one component, `Combo`, and its
list is drawn through a **portal** — the list is not inside the input in the
document. That is the usual place where correct-looking markup stops working
with a screen reader, and nothing short of this test can tell us.

1. Go to **Systems**, open any record, press **Edit**.
2. VO-→ until you reach the **Type** control.

   **Write down exactly what you hear.** Expect something like
   "Type, combo box, Data Store". ✅ if it names the field *and* says combo box
   *and* reads the current value.
3. Press **VO + Space** to open it.

   - Does it say anything at all? Write it down. Expect "expanded" or a count
     of options.
   - ❌ if it is silent.
4. Press **↓** three or four times.

   - **Does it read each option as you move?** This is the critical question.
   - ❌ if it stays silent, or keeps repeating the same thing, or reads the
     whole list at once.
5. Press **Enter** on an option.

   - Does it confirm the new value? Write what it says.
6. Press **Escape** instead, on a second attempt.

   - Does the list close, and does VoiceOver follow it back to the input?

**Why this decides the roadmap:** if steps 4 and 5 are silent, `Combo` needs
rebuilding with `aria-activedescendant`, which is a significant piece of work
and would sit alongside the dialog work. If they speak, `Combo` is fine and the
roadmap is shorter.

---

## Test 2 — The unlabeled fields

**Why:** we know 11 of 24 fields in the edit view have no programmatic name.
What we do not know is what VoiceOver *does* about it — it sometimes guesses
from nearby text. The guess decides whether this is "unusable" or "unreliable".

Still in the edit view:

1. VO-→ onto the **Name** text box at the top.

   **Write the exact words.** Three possible outcomes:

   - "Name, edit text, District Student Information Systems" → VoiceOver
     guessed correctly from the adjacent text. Still a defect, lower severity.
   - "edit text, District Student Information Systems" → **no name**. The
     user hears the value with nothing saying what it is.
   - Anything else → write it down verbatim.
2. Do the same for the **Description** box lower down, and for one **date**
   field if the record has one.
3. Now open **Preferences** (sidebar) and VO-→ through three or four settings
   in the **General** section.

   Same question each time: is the setting named, or do you hear a bare
   "edit text"?

---

## Test 3 — Do the error messages speak?

**Why:** I added `role="alert"` regions this week. I verified the markup; only
a screen reader can confirm they are announced.

1. Sign out. With VoiceOver still running, type a **wrong password** and
   activate Sign In.

   - **Does it announce "Incorrect email or password" without you going to
     look for it?** ✅ if yes. ❌ if you have to navigate to find it.
2. Sign back in properly, go to **Systems → + Add System**, and activate
   **Add System** with the form empty.

   - Does it read the summary — "Please complete: Name, Type, Managed By"?
   - Then VO-→ to the **Name** field: does it say **invalid** and read
     "This field is required"?

---

## Test 4 — Opening a record

1. Go to **Systems** and use the rotor (**VO + U → Form Controls**, or just
   VO-→) to reach a record name. It is now a button.
2. Press **VO + Space**.

   - **Does VoiceOver indicate anything happened?** We know focus does not
     move into the panel. The question is whether a user would have any idea
     the record opened.
   - Then VO-→ a few times: how many steps before you reach the record's
     content?

---

## Test 5 — The catalog table

1. On **Systems**, VO-→ into the table.
2. Is it announced as a table with a row and column count?
3. Navigate onto a column header — **ID** or **Name**.

   - **Does it say "sorted ascending" or similar?** The markup carries
     `aria-sort`; this asks whether it is spoken.
4. Press **VO + Space** on a header to sort.

   - Is the change announced, or does the table silently reorder?

---

## Test 6 — Landmarks and headings

1. **VO + U**, then ← / → to **Landmarks**.

   - Expect **navigation** and **main**. Both were added this week.
2. Switch the rotor to **Headings**.

   - Expect the application name and the view title — "Systems Catalog —
     Current Architecture".
3. Press **Tab** once from the very top of the page.

   - Expect **"Skip to main content, link"**. Activate it and confirm
     VoiceOver lands in the main region.

---

## Test 7 — Signing in from scratch

Sign out, and with VoiceOver running:

1. Are the **Email** and **Password** fields named?
2. Is the **Forgot your password?** link reachable and sensible?
3. Sign in to an account with two-factor on (`vpat-viewer@example.gov`,
   password in `test-accounts.local.txt`).

   - Is the code field named and does focus land on it?
   - Is "Remember this device for 30 days" announced as a checkbox with that
     label?

---

## What to send back

A line per numbered step is plenty. The three that matter most:

1. **Test 1 steps 3–5** — do the dropdown options speak as you arrow through?
2. **Test 2 step 1** — the exact words for the Name box.
3. **Test 3 step 1** — is the wrong-password error announced on its own?

Those three decide whether the remediation roadmap gains a `Combo` rebuild,
how severe the labeling work is, and whether this week's live-region fix
actually did what it was supposed to do.
