# Working on this project

Notes for whoever picks this up next — human or AI assistant. Read this before
making changes.

## Standing reminders

### 1. Release notes need Ben's review before they go live

**Every release, without being asked:**

1. Bump `VERSION` in `version.py` (semantic versioning; stay on `0.x` while in beta —
   MINOR for new features, PATCH for fixes only).
2. Draft the release notes and add them to `SEED_RELEASES` in `app.py`, or create
   the release in the app, **as a draft** (`is_published = 0`).
3. **Show Ben a preview of the draft notes and explicitly ask for edits before
   publishing.** Publishing is what triggers the what's-new modal for every user,
   so notes should not go out unreviewed.
4. Publish only after he has confirmed — flip the seed's `is_published` to `1`
   (or publish in the app).

**How to write them.** Short. The 0.5.1 notes ran to 520 words across nineteen
bullets; the same release rewritten as 0.5.2 was 234 words across ten, and that
is the target shape. The rules, agreed with Ben in October 2026:

- **One line per change.** A second sentence only where leaving it out would
  let a reasonable person assume the opposite — that deactivating a contributor
  clears their assignments, say. If a bullet needs three clauses, check whether
  it is really two changes.
- **State the benefit, not the mechanism.** "Email address now appears for
  Owners and Data Stewards" — not an account of the column that used to hold an
  identifier. Nobody reading the what's-new modal needs to know how it works.
- **End with "so …" where the why is not obvious**, and leave it off where it
  is. "Manual Steps records that a flow depends on a person, so the places
  where timing can slip are easy to find" earns it; "PII Elements removed from
  the bar across the top" does not.
- **No internal detail at all.** Migrations, generators, test suites, contrast
  measurements and the checks that stop a bug returning are real work and
  belong in this file and in the commit message. They are not product changes.
  In particular, do not reassure users that a guard now exists: it describes our
  process, and it invites the question of what else is silently broken.
- **Lead with fixes**, since those are what someone will want to confirm first.

How the seed and the database relate, since it is easy to get wrong:

- Release notes live in the **database**. `SEED_RELEASES` is what populates it.
- A release that is still a **draft** is owned by the code: `ensure_releases()`
  re-seeds its title, notes, and published flag from `SEED_RELEASES` on every
  start. So edit drafts in the code, not in the app — an in-app edit to a draft
  is overwritten at the next restart.
- A release that is **published** is live and is never overwritten. An
  administrator can edit published notes in the app and those edits survive
  restarts and deploys.

### 2. Keep the release checklist current — in BOTH formats

`RELEASE_CHECKLIST.md` is the source of truth for how a release is done, and
`RELEASE_CHECKLIST.docx` is a Word copy Ben checks off by hand.

**Whenever anything changes that affects the release process** — a new command,
a new environment, a changed verification step, a new one-time setup item, a
newly discovered failure mode worth adding to Troubleshooting — you must:

1. Update `RELEASE_CHECKLIST.md`, and
2. Regenerate the Word copy:

   ```bash
   pandoc RELEASE_CHECKLIST.md -o RELEASE_CHECKLIST.docx --toc --toc-depth=2
   ```

3. Tell Ben the Word version has been regenerated, and share it, so he replaces
   whatever copy he is working from.

Two formatting notes for the markdown, learned the hard way: keep list-item
continuation content indented **2 spaces** (6 spaces makes pandoc render fenced
code blocks as literal ``` characters), and check the result by converting to
PDF and looking at the pages before declaring it done.

### 3. Check the knowledge base at every release

**Every release, without being asked, before the release notes go out:**

1. Read the release's changes against `help_articles.py` and decide, for each
   one, whether an existing article is now wrong or incomplete, and whether the
   release introduces something with no article at all.
2. **Tell Ben what you found** — which articles need changing and why, and
   which new ones you think are needed — as a short list, as part of the
   release. Say so explicitly when nothing needs changing; silence reads as
   not having looked.
3. Write the drafts only if he says go ahead.
4. **Publish only after he has reviewed them.** Same rule as the release
   notes, and for the same reason: an article is the thing a user reads when
   they are already confused, so it should not be the first draft of anything.

A release note says what changed; an article says how to use it. The notes are
read once and the article is read every time somebody new arrives, so an
article left behind by a release is the more expensive of the two to get
wrong. Articles live in **code** (`help_articles.py`), not the database, so
this is a normal edit with a normal review — there is no draft state to lean
on, which is why the review has to happen before the commit rather than after.

While you are in there: `SCREENS` maps a screen to the articles offered on it,
so a new screen with no entry silently offers nothing, and a new article that
names no screen can only be found by searching.

**A setting's description says what it does; the article says why.** Ben asked
for this in November 2026, trimming two Email descriptions and the two
two-factor ones: "I'd prefer some of this deeper explanation to be in the KB
articles, rather than on-screen — that way, it doesn't take up space and if
someone really wants to dig in on why, they can find the article to learn
about it."

So a description in `DEFAULT_PREFERENCES` is one or two sentences: what the
setting does, and any condition that stops it working. The reasoning behind it
— why the public address is a setting rather than read from the request, why
emailed codes are the weaker second factor, what a guard is protecting against
— goes in the article. Somebody reading Preferences is deciding one thing; the
paragraph explaining our threat model is for the person who went looking.

**Move it rather than delete it.** When a description is shortened, the
sentence that came out should land in the article covering that screen, in the
same edit. Otherwise the reasoning is simply gone, and the next person to read
the code has to reconstruct why the setting is shaped as it is. The forged-
request explanation cut from `app_base_url` is now a section of `email-setup`
for exactly that reason.

### 4. Check the adopter documentation at every release, too

Reminder 3 covers `help_articles.py`, which is what a **user** reads. This is
the other audience: the repository documentation an **adopting organization**
reads to decide whether to run this and how. Same failure mode, different
files, and a worse one to get wrong — a help article that is out of date
confuses somebody who is already inside the application, while `INSTALL.md`
being out of date means a deployment that is wrong from the first day, or a
security reviewer told something untrue.

**Every release, without being asked**, read the release's changes against:

| Document | Goes stale when |
|---|---|
| `INSTALL.md` | An environment variable is added, renamed or retired; the startup sequence changes; a new external dependency appears; the supported PostgreSQL or Python version moves; **anything email is used for changes** |
| `SECURITY.md` | Anything about authentication, sessions, tokens, permissions, the audit trail, secret handling, uploads, or what leaves the deployment |
| `CONTRIBUTING.md` | A new check, generated file or test suite; a changed rule about migrations or generated code |
| `GETTING_STARTED.md` | What the seed district contains; a new screen, record type or Preferences feature; a role's capabilities; how a record is cleared or refused |
| `README.md` | The feature list, or a new top-level document to link |
| `RELEASE_CHECKLIST.md` | Reminder 2 already covers this, in both formats |
| `tools/tests/README.md` | A new suite, a renamed one, or a changed rule about what a suite may assume |
| `.github/workflows/ci.yml` | A new check or suite; a changed Python, Node or PostgreSQL version; a new environment variable the app needs to start. Not prose, but it goes stale the same way — and a check that stops running is silent, which is why it derives the Babel version and the geometry list rather than keeping copies |

Then **tell Ben what you found**, as a short list, the way reminder 3 wants it.
"Nothing needs changing" is a valid answer and has to be said out loud; silence
reads as not having looked.

**The example that prompted this rule**, from Ben: `INSTALL.md` currently says
email is used for one thing, password reset. The moment task notifications ship
— which is on the Not-yet-built list and uses the same mailer — that sentence
is false, and nothing in the code will fail to tell anybody. **A document can
be made wrong by a change that never touches it.** That is why this is a
standing review rather than a thing to remember when it seems relevant: the
releases that invalidate documentation are exactly the ones where documentation
is not what you are thinking about.

**And it had already happened somewhere nobody was looking**, which is why the
last row is in the table. `tools/tests/README.md` was found stale while
`CONTRIBUTING.md` was being written: its table was missing five suites, and a
paragraph still told the reader every suite "changes the bootstrap password as
its first act" — the exact behavior `_client.py` was built to remove, after it
came one successful login away from rewriting the password of an account Ben
was borrowing. So the document was not merely out of date, it was **instructing
the next person to reintroduce the fault**. A README under `tools/` is as
capable of going stale as one in the root, and the only reader who checks it is
somebody about to write a test.

`GETTING_STARTED.md` is the one row here whose audience is a **user** rather
than an adopter, so it overlaps reminder 3 — review it alongside the help
articles if that is the order that suits, as long as both get looked at.

Worth knowing: these files are **not** reviewed-then-published like release
notes. They are ordinary commits, so the review has to happen before the
commit — same reasoning as the help articles in reminder 3.

### 5. The commit message goes in a file, not into Terminal

Write the release's commit message to **`COMMIT_MSG.txt`** in the project root
and tell Ben to run:

```bash
git add -A && git commit -F COMMIT_MSG.txt && git push
```

**Include the `git add -A`.** `-F` says where the message comes from and
nothing about what is being committed, so without staging, `commit` finds an
empty index and stops — and what it prints is a status listing under "Changes
not staged for commit", which reads like *the work was already committed*
rather than *you forgot to stage*. Ben lost a few minutes to exactly that
reading, having been handed the command without the `add`. The `&&` then means
`push` never runs, so the branch really is up to date with the remote, and the
story is consistent all the way down. Nothing is damaged; the release simply
has not happened. Check `git log --oneline -1` against the message you wrote if
there is any doubt.

Not `-m`, and not a heredoc. A long message pasted into Terminal breaks on the
first quote, backtick, or line that looks like a shell word — Ben lost one to
exactly that, and the failure is a half-written commit plus a shell waiting at
a continuation prompt, which is an unpleasant place to be mid-release. `-F`
reads the bytes from the file and nothing interprets them.

`COMMIT_MSG.txt` is in `.gitignore`: it describes a commit rather than
belonging to one, and it is overwritten every release. Posting the message in
chat as well is fine and worth doing — Ben reviews it there — but the file is
what he actually commits from.

### 6. The app is written in American English

Ben asked for this in November 2026: color without a "u", "Check" rather than
"Tick", catalog, behavior, gray, center, organization, analyze, labeled.

It applies to **everything in the repository**, not only what a user sees —
the UI strings, the help articles, this file, `ACCESSIBILITY.md`,
`RELEASE_CHECKLIST.md`, the migration docstrings and the code comments. A
comment written in one dialect and a label in another is how a label gets
written the wrong way the next time somebody copies the wording from a comment
beside it.

Two things are deliberately exempt, because changing them would be a schema or
API change dressed up as a spelling fix: `aria-labelledby`, which is an HTML
attribute, and any identifier, column or endpoint that already exists. All of
the current ones happen to be American already (`field_catalog.py`,
`/api/field-catalog`), so this has not yet cost anything.

### 7. Move uploaded files to S3 when object storage exists

Uploaded documents (the Resources feature) and schema `.sql` files are currently
stored **in PostgreSQL** as binary columns. That was a deliberate interim choice:
it needs no extra vendor, and the files are covered by the database's existing
backups and point-in-time recovery.

**The bucket now exists** (September 2026) — it was created for the nightly
database backups, so the precondition this reminder was waiting on is met. The
migration itself has not been done. The relevant code is
`resource_version.file_data`, `schema_snapshot.source_sql` and
`app_branding.logo_data` in `app.py`, plus `ResourceFileHandler` and
`BrandingLogoHandler`.

Two things make it worth doing rather than leaving, and the first is now
measured rather than assumed: **uploaded documents are the largest thing in the
database.** As of September 2026 `resource_version` is 3.2 MB against 808 KB
for `schema_column` and 560 KB for the entire audit trail, and every byte of it
is carried in each of the 45 retained nightly backups. Second, the app's memory
footprint scales with the largest file anyone attaches, because a download
reads the whole column into Python.

Neither is urgent: at this size the storage costs cents a year, so the decision
to wait for a Maine DOE AWS account rather than migrate into a personal one is
about avoiding a production dependency, not about cost.

**The backup job's credential must not be reused for this.** It deliberately
holds `s3:PutObject` on one prefix and nothing else — no read, no delete — so
that a leaked key cannot destroy the backup history. The app needs read, write
*and* delete on a different prefix. Two IAM users, two prefixes. See
`backup/README.md`.

Until then, uploads are capped at 10 MB (`MAX_UPLOAD_BYTES`). The logo has its
own, much lower caps — `MAX_LOGO_BYTES` and `MAX_LOGO_DIMENSION` — because it is
rendered about 32px tall and because a byte cap alone does not stop a
decompression bomb.

**Uploaded images are identified by their magic bytes, never by extension or by
the browser's content type** (`inspect_image`). The type that comes back is what
gets stored and what the endpoint serves, so the two can never disagree. Do not
add SVG to the accepted list: an SVG can carry script, and this one is served
from our own origin.

### 8. Backups: the job never deletes

`backup/` holds a Render Cron Job that dumps the database nightly to S3 —
30 daily, 12 monthly, 3 years of annual snapshots. Two properties are load-
bearing and easy to undo by accident:

- **Retention is done by S3 lifecycle rules, not by the script.** The IAM user
  has `s3:PutObject` only. A credential that cannot delete is one that
  ransomware cannot use to destroy the backup history. Do not "simplify" this
  by having the script prune old files.
- **A dump smaller than 10 KB is refused.** `pg_dump | gzip` reports *gzip's*
  exit status, so an unreachable database yields a valid empty archive and a
  script that believes it succeeded. Without that guard the job would upload a
  stub every night and look healthy until someone needed it.

**The CA store is pinned to the system one, on purpose.** This job is the only
thing in the project that makes outbound HTTPS — `aws s3 cp` — so its trust
store is the one that matters, and `AWS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt`
makes botocore verify against the store the image refreshes at build time
rather than any bundle it carries internally. That came out of Render's
eMudhra advisory (October 2026), and the reason it is worth an explicit
setting here rather than a rebuild and a shrug: if something could impersonate
S3 to this job, what it receives is a full database dump. Rebuild both images
after any CA advisory; for a Docker service nobody refreshes the trust store
on your behalf.

`sh backup/test_backup.sh` exercises both, plus the date logic, with no
database, AWS account or Docker. The restore procedure is Part 3 of
`backup/README.md`, and the release checklist carries a quarterly reminder to
actually run it.

### 9. Remind Ben to tag and publish the release on GitHub

**Every release, without being asked**, once the deploy is verified: tell him
the release is not finished until the tag is pushed and a GitHub Release is
published, and give him the three commands with that release's version filled
in. Ben asked for this reminder in November 2026.

```bash
git tag -a v0.10.0 -m "0.10.0 — Two-factor authentication"
git push origin v0.10.0
git ls-remote --tags origin v0.10.0    # must print the tag
```

Then offer to draft the Release body, because **it has a different reader from
the in-app notes**. Reminder 1 keeps internal detail out of those; a GitHub
Release is read by whoever has to deploy it, so it *should* name the migration,
any new or renamed environment variable, and anything a fork must do by hand.
The commit message is the raw material — it already contains all three.

This is a reminder rather than a step he will remember because of how it fails:
an untagged release works perfectly for him and is **invisible to everybody
else**. Adopting agencies subscribe with *Watch → Custom → Releases*, so no tag
means no notification, and nothing anywhere reports that. Part 8 of
`RELEASE_CHECKLIST.md` carries the same step; this reminder exists so it is
raised in the conversation as well, since the checklist's last part is the one
most easily abandoned once production is up and working.

**Verify the tag reached GitHub, do not assume.** `git push origin v0.10.0`
names the remote, so it cannot hit the missing-upstream failure that stopped
0.10.0's commit push — but a tag that exists only locally fails the same silent
way. See *Troubleshooting → The push appeared to work and Render never
deployed* for that one; the general rule it earned is that **after any push,
read what the remote has rather than what the local branch says.**

## Architecture

- **Backend:** Python + Tornado, PostgreSQL via `db.py` (a thin shim that keeps
  sqlite-style `?` placeholders and row access working).
- **Frontend:** a single `static/index.html` — React compiled in the browser by
  Babel. React and Babel are **pinned by version and by `integrity` hash** in
  the script tags; do not un-pin either. An unpinned Babel once switched to the
  automatic JSX runtime, emitted an `import` statement, and produced a blank
  page. Changing one of those three versions means recomputing its hash — see
  below.
- **Schema:** Alembic migrations in `alembic/versions/`. Never edit tables by
  hand; add a migration.

  **Never edit a migration that has already run — anywhere, including one
  laptop.** Alembic records it as applied and will not revisit it, so the
  change reaches new databases only, and the environment that already ran it
  diverges from the code with no warning. The symptom is a 500 complaining
  about a column that plainly exists in the migration file. This happened
  during 0.3.0: `is_hidden` was added to 0005 after 0005 had run locally, and
  0006 exists only to repair it. Always add a new migration, and make catch-up
  migrations idempotent (`ADD COLUMN IF NOT EXISTS`) so they are safe on
  databases built either way.
- **Config:** environment variables only, so the same container runs locally, on
  Render, and later on AWS or Azure.

## Conventions worth preserving

- **Boolean-ish columns are `INTEGER` (0/1)**, not `BOOLEAN`. The API and the
  frontend both depend on this.
- **The audit log is append-only.** Nothing in the application edits or deletes
  an audit row. Reverting a change writes a *new* event.
- **Bulk operations get one summary audit event**, never one per row. A schema
  upload touches thousands of columns; auditing each one would bury real
  activity and bloat the table.
- **Permissions are enforced server-side on every request** (`permissions.py`,
  and `READ_ROLE` / `WRITE_ROLE` on each handler). Hiding a control in the UI is
  a convenience, not a security boundary.
- **Governance survives schema re-uploads** by matching on
  `schema.table.column` name. Don't break that in `schema_import.py`.

## Testing

There is no browser or PostgreSQL in the assistant's sandbox, so:

```bash
docker compose up
python3 selftest.py --email you@example.gov      # prompts for the password
```

`selftest.py` covers authentication, role enforcement, the governance
inheritance chain, and the audit trail. **It cannot catch rendering bugs** —
click through the UI after frontend changes.

### Checking the frontend compiles

The whole UI is one inline `<script type="text/babel">` block compiled in the
browser, so a syntax error there yields a blank page with the reason buried in
the console. Two checks, in increasing authority:

```bash
python3 tools/check_jsx.py    # fast structural scan; no network or Docker needed
./tools/check_jsx.sh          # real Babel compile in Docker — authoritative
```

Run the Python one after every frontend edit (it works in the assistant's
sandbox, where npm and PyPI are blocked). Run the shell one before committing.
Neither proves the page *renders* — only that it compiles.

#### An un-pinned dependency broke the authoritative check, from outside

`check_jsx.sh` used to `npm install` a **pinned** `@babel/core@7.23.5`
alongside an **un-pinned** `@babel/preset-react`, with a comment saying the
preset "has its own version line and is deliberately NOT pinned to the same
number". That reasoning held right up until **Babel 8 was published**, at
which point `*` resolved to `@babel/preset-react@8.0.1`, which declares a peer
dependency on `@babel/core@^8`. npm cannot resolve that beside a pinned 7, so
the authoritative frontend check started failing with `ERESOLVE` — everywhere
at once, with nobody having touched this repository.

**An un-pinned dependency is a decision that something outside the project
gets to change later, at a time of its choosing.** That is the same argument
this file already makes for pinning React and Babel in the page, and the
exception was not justified.

It was found by CI rather than by a person, which is the one thing CI has so
far been better at than the checklist — and it had been broken for some time
before that, silently, because the check nobody runs between releases is the
check nobody notices has stopped working.

The fix removes npm from the equation entirely rather than pinning a second
version. **`@babel/standalone` is one CommonJS file with no runtime
dependencies** — every plugin and preset is a devDependency, bundled into the
published build — so both `check_jsx.sh` and the CI job download that file and
`require` it. Three things improve:

- **No registry resolution**, so there is no peer-dependency arithmetic left to
  go stale, and no silent `npm install` to sit there looking like a hang, which
  it did at checklist step 1b.
- **It is the exact artifact the browser loads**, rather than a reconstruction
  of it from two separately versioned packages. The preset is named `react`,
  which is what the page's own `data-presets` attribute says.
- **The version is read from `static/index.html`**, the real single source of
  truth. `BABEL_CORE_VERSION` is gone; there is no longer a constant anywhere
  that can disagree with the script tag.

Two details worth keeping if this is ever rewritten. The download is checked
for a plausible **size** before use, because a CDN that answers with an error
page rather than a 404 otherwise surfaces as a baffling syntax error inside
`require()`. And the module is read as `loaded.transform ? loaded :
global.Babel`, because standalone is UMD and which of the two a future build
prefers is not worth depending on.

#### Pinning, finished: exact versions and SRI hashes (0.9.2)

0.9.2 did nothing a user can see, and closed the two remaining places where
something outside the repository could change what runs.

**`requirements.txt` pins with `==`.** Every line was `>=`, so any
`docker compose up --build` or deploy could install a version nobody had
tested, and the symptom would be a runtime failure on whichever machine
rebuilt first. The versions written there are the ones the running application
was verified against, read out of `pip freeze` in the container rather than
chosen. Moving them is now a deliberate act with a checklist run attached.
Note that `psycopg[binary]` is one line here and two in `pip freeze` — the
extra pulls the binary wheel at the same version, so pinning the extra states
the intent and the wheel must not be listed separately.

**The three CDN script tags carry `integrity` hashes.** This was the last item
in `SECURITY.md`'s own list of gaps. Three things about it are worth keeping:

- **`crossorigin="anonymous"` is required, not decoration.** Without it the
  request is not CORS-enabled, the browser cannot verify the hash, and it
  blocks the script — which here is a blank page. unpkg sends
  `Access-Control-Allow-Origin: *`, so it works.
- **It is trust-on-first-use, and the document says so.** The hashes attest to
  what unpkg served when they were taken; a CDN already compromised at that
  moment would have been pinned in that state. What it prevents is a *future*
  substitution, which is the realistic threat for a deployment that runs for
  years. Claiming more than that in `SECURITY.md` would be the
  confidently-wrong-sentence failure this file keeps recording.
- **A wrong hash is a blank page**, with the reason only in the console — the
  worst failure shape in this project, and invisible to all four static
  checks. So CI gained a fifth job that downloads each pinned file and
  compares its real digest against the one in the page, and **also fails on a
  `src` tag with no `integrity` at all**, so adding a fourth script without a
  hash is a decision rather than an oversight. A mismatch is either a stale
  digest somebody forgot to recompute or an immutable version whose bytes
  changed, and the failure message says to treat the second as an attack
  rather than a mistake.

**The release had no release notes, deliberately**, and that is a departure
from reminder 1 worth recording rather than repeating by accident. Reminder 1
says draft notes every release; it also forbids internal detail and
specifically forbids reassuring users that a guard now exists. Nothing in
0.9.2 is visible from inside the application, so any notes it could carry would
break the second rule, and publishing them would fire the what's-new modal with
nothing to say. `version.py` moved to 0.9.2 and `SEED_RELEASES` gained no row.
Verified rather than assumed: `unseen` is computed from published `app_release`
rows against the user's `last_seen_release` sort key, and `VERSION` is only
reported as `current_version` — so no row means no modal. The one visible
consequence, stated to Ben at the time: the version in the corner reads 0.9.2
while the newest notes say 0.9.1. Adding a row later is one edit, so this is
reversible if that mismatch ever bothers anybody.

`check_jsx.py` decides whether a `<` begins JSX by looking at the character
before it. During 0.5.1 a comment placed between `return (` and the root
element of `App` broke that: the last character of the prose was a full stop,
which reads as a comparison, so the opening tag was never recorded and its
closing tag was reported as stray 200 lines away. `expression_position` now
walks back over comments as well as whitespace. If it ever reports a stray
closing tag for an element that is plainly opened, suspect the few characters
before the opening tag rather than the tag itself.

A `{/* ... */}` comment cannot sit outside the root element of a `return`: it
is a JSX expression container, and there is no element for it to belong to.
Use a `//` comment above the `return` instead. This is a genuine syntax error
rather than a scan artifact, and `check_jsx.py` reports it correctly.

`check_jsx.py` is a scan, not a parser, and during 0.4.1 it **passed a region
that had orphaned closing tags** left behind by a block that was moved. If you
have reordered or spliced JSX rather than edited it in place, do not trust the
scan alone: count braces, parens and `<g>` openers against closers over the
region you touched, and run the Docker check before handing it over.

### `field_catalog.py` is generated — do not edit it

`tools/gen_field_catalog.py` parses `static/index.html` and writes
`field_catalog.py`: every field a record has, its section, and the label each
surface uses. Regenerate it after adding, removing or relabelling a field:

```bash
python3 tools/gen_field_catalog.py            # write it
python3 tools/gen_field_catalog.py --check    # fail if stale (run before commit)
```

Generated rather than hand-written because a hand-kept list of 80 fields drifts
the first time someone adds a field and forgets it — and the failure is silent:
the new field simply cannot be given a definition, with no error anywhere.
Every field already states its own database column at its call site, so the
list is derived from what is actually rendered.

**Keyed on the column, never the label.** The same column is labeled
differently depending on where it is drawn:

    system.encryption_at_rest    edit "Encrypt at Rest" / read "Encryption at Rest"
    data_flow.transfer_method    edit "Method" / modal "Transfer Method"

Seventeen of the 80 have more than one spelling. A definition keyed on text
would attach to one view and be missing from the others, which looks like the
feature half-working. The server resolves every spelling to one column and
emits the definition under each, so a component can look itself up knowing only
the label it was handed — which is what makes this work without editing all 81
field call sites.

**Not every field is an `EditField`.** `ContributorSelect` and
`ContributorField` draw the person pickers, and the first version of the
generator knew only about `EditField` — so six fields, Data Steward among them,
were absent from the catalog with no error anywhere, and could not be given a
definition. The generator now **fails** on any labeled component it does not
recognize rather than quietly producing a short list. Add new field components
to `EDIT_COMPONENTS` / `READ_COMPONENTS`.

**Modal fields declare their column; required-ness is read, not listed.**
Every optional field in the three Add windows used to be a hand-written
`form-group` whose column appeared only inside an onChange closure, so a modal
field had no identity anything else could use. The generator recovered the
column with a regex and found **40 of 80**: anything spread over several lines,
anything inside a `form-row`, and every checkbox was invisible to it, with no
error. `ModalField`, `ModalCheck` and `ReqField` now carry `col=`, so this is a
read rather than a guess, and `ReqField` is also where the catalog learns a
field is **required** — which is what makes it unhideable.

Four hand-written blocks remain, deliberately: a data flow's display name and
the three inputs for the flow created alongside a Manual Entry system are not
record fields, so there is nothing for hiding or a definition to resolve. They
carry no `col` and a comment saying why.

The generator **fails** if a modal's `useRequired` list names a catalog field
that is drawn with an optional component. Those are two statements of the same
fact, and a field that validates as required while the catalog thinks it
optional would be hideable — which would make that record type impossible to
create.

**Field hiding is per record type, and never deletes.** `field_hidden`
(migration 0012) is keyed on `(entity_type, column_name)` with **no shared
`"*"` scope**, unlike definitions: what a field *means* is usually the same
everywhere, whether you *use* it is not, and one check emptying three screens is
a worse surprise than three checks. Hiding never touches the stored value, so
the preference is safe to get wrong — the alternative is a mis-click that needs
a restore. Required fields are refused on write *and* filtered on read, because
a row could predate a field becoming required.

**And the scope has to be in the label, not only in the hint.** The checkbox
read "Do not use this field", with "Applies only to this record type" in the
caption underneath. Ben switched it off for System in 0.12.0, found the field
still drawn on a data flow, and reasonably reported that as a bug. The
behavior was right and the caption was accurate; what failed is that **a
sentence under a control is not where somebody learns what the control they
just read does** — it is read after the decision, if at all. It now says
"Do not use this field on System records", and the hint carries the other
half, naming the record types that keep it, built from `shared_with` so the
list cannot go stale. The optional checkbox gained the `aria-describedby`
only the required one had, since that hint is now the one place the
non-global scope is stated.

Ben's instinct was that one check should hide the field everywhere, and the
reason not to do that is unchanged: twelve of the 93 fields are on more than
one record type, and a department can genuinely track classification on data
elements and not on systems. The option worth revisiting is not making it
global but giving hiding the **opt-in shared scope definitions already have**
— "Use one definition everywhere this field appears" sits a few lines below,
and the asymmetry between the two is what made the per-type behavior read as
a mistake. That needs a migration for the `"*"` scope and has to skip the
record types where the field is required (`name` and `managed_by` are
required on some and optional on others), so it was deliberately not done as
part of a wording fix.

Note the asymmetry in how the two are looked up: **definitions are keyed on
every label**, because 81 call sites pass nothing else; **hiding is keyed on
the column**, with a label-to-column map sent alongside for the older
components. Keying hiding on text would mean a field relabeled in one view
quietly reappearing there.

**Shared definitions use `entity_type = "*"`.** A row stored that way applies
to every record type carrying the column, and a row for a specific record type
overrides it (`effective_definition`). Eleven columns appear on more than one
record type; that is what lets Data Steward be defined once for all three while
Description stays different per type. No schema change was needed — the primary
key already allowed it.

### A component a view renders can hide its fields from the generator

The generator reads the bodies of the components named in `VIEWS` —
`TaskEditView`, `AddTaskModal` and so on. So a field drawn by a *different*
component that one of those renders is invisible to it, and the catalog simply
comes up short: Preferences offers one field fewer than the app has, that field
cannot be given a definition or hidden, and nothing anywhere says so.

That is exactly the silent omission the generator exists to end, and it
happened in 0.8.0. `TaskExtras` holds the automated flag and the dependency
block, written once because the flyout and the Add window both need them and
two copies of a control that size is how one stops matching the other. Its
`ModalCheck` and `EditField` sat outside every view body, `unknown_field_components`
could not see it — that rule looks for a `label=` and `<TaskExtras />` carries
none — and `is_automated` was absent from the catalog with all four checks
green.

Two things close it:

- **`FIELD_GROUPS`** names the components whose bodies are read as part of the
  view that renders them, and `expand` substitutes each body **at the tag**,
  not at the end. A field's section comes from the nearest heading above it, so
  a body appended to the end lands its fields under whichever section happens
  to be last — `is_automated` first came out under Notes, three sections below
  where it is drawn.
- **`unscanned_field_groups` fails** on any other capitalized tag a view
  renders whose own body contains a field component. That is decidable without
  a JS parser and without a list of every out-of-scope screen: read the
  component, look for a field component in it. `OUT_OF_SCOPE_VIEWS` and the
  names in `VIEWS` are excluded, and they have to be listed because a
  component's boundary here is the span from one declaration to the next — so
  the last component declared inside `DetailPanel` swallows that panel's
  render, which names every view it can draw.

So: a new sub-component that draws fields fails the check rather than quietly
shortening the catalog. Add it to `FIELD_GROUPS`.

### The seed is a fictional district, and the harness builds from nothing

Until 0.9.0 two things carried Maine DOE's own data, and both were wrong the
moment the project was shared:

* **`seed_db()` in `app.py`** held the department's real architecture — eight
  systems, the real collection pipeline, 33 data elements from the state's
  interoperability profile. An adopter starting from an empty database would
  watch another state's systems appear on first run and have to work out which
  parts were examples.
* **`lineage.db`** was the harness seed. `tools/harness_setup.py` copied it to
  get migration 0001's tables *and* some rows to test against, which is why
  0001 was excluded from the generated DDL.

Now: `seed_db()` creates an invented district with **role-based names**
(`Statewide Integration Platform`, not any particular product), eight systems
in the same source-to-reporting shape, seven flows including one carrying no
PII, and twelve data elements chosen to cover every case the catalogs display.
`sample_schema.json` replaces the two real schema seeds with four tables and
three foreign keys. The shape is deliberately realistic because the point of a
seed is to demonstrate features; the content is deliberately invented.

**The harness now builds from the migrations alone**, 0001 included, starting
from an empty file. The module docstring always claimed the schema was
generated rather than hand-written; that is now true of all of it rather than
of everything after 0001. One consequence worth knowing when reading a suite:
**the harness database has no rows.** Anything needing a system creates its
own, and `seed_db()` supplies the sample district once the server has started.

`FIRST_MIGRATION` is emitted separately, before the hand-written 0002 block,
because that block renames `stakeholder` and the table has to exist first.
And `PRELUDE_0002` uses **single braces** while `PREAMBLE` uses doubled ones:
the preamble goes through `.format()` and the prelude is concatenated as-is, so
a doubled brace there reaches SQLite literally and fails with
`unrecognized token: "{"`.

**The history was rewritten in November 2026, so commit hashes before then do
not exist any more.** `git filter-repo` stripped `lineage.db`, the two real
schema seeds, `FedReporting_Tables.xlsx`, `.DS_Store` and
`migrate_sqlite_to_postgres.py` out of every commit, while the repository was
still private — doing it after publishing would have been a far weaker
guarantee, because an unreferenced commit stays reachable by SHA until GitHub
garbage-collects. A pre-rewrite mirror is archived locally and off any public
service; it is the only remaining copy of the department's pre-auth database.

**And rewritten a second time, immediately before going public**, to replace
the author identities. Every commit had carried either a personal address or a
locally-generated one of the `name@machine.local` shape; both are now
`bsilberglitt-lgm <bsilberglitt-lgm@users.noreply.github.com>`. Making a
repository public exposes every author line as surely as every file, and the
`.local` form additionally leaks a machine name. The GitHub per-account
noreply address is what keeps commits linked to the account — contribution
graph, avatars — while exposing nothing.

(The old addresses are deliberately not written out here. A file that names
what it just finished scrubbing has not scrubbed it.)

So **commit hashes changed again**: anything referring to a pre-November-2026
hash is wrong twice over. The one identity deliberately left alone is
`GitHub <noreply@github.com>` as the *committer* of the single commit made
through the web interface; that is GitHub's own identity, not the
maintainer's.

Two things to keep right if this is ever done again:

- **Set `git config user.email` to the noreply address before committing
  again.** Otherwise the next commit reintroduces exactly what the rewrite
  removed, and nobody notices until the next sweep.
- **`git filter-branch` leaves `refs/original/*`**, which still hold the old
  identities and will be found by any check that reads `git log --all`. That
  is not a leftover of the rewrite failing — it is the backup it makes on
  purpose. It cost a false alarm here: a check over `--all` reported 47
  remaining traces when the real refs were clean, because it was reading the
  backup. Measure over `--branches --tags`, then delete those refs and
  `git reflog expire --expire=now --all && git gc --prune=now`.
  `git filter-repo` does not create them, which is one reason to prefer it.

#### The generator was dropping every REFERENCES clause

Generating 0001 exposed it. `gen_harness_schema.py` translated the column type,
nullability, defaults and primary keys, and **silently discarded
`sa.ForeignKey(...)`**. That cost nothing while 0001 was excluded, because
`lineage.db`'s tables had been created by real Alembic and carried their
constraints — so the harness had foreign keys without the generator ever
emitting one.

The moment 0001 was generated they vanished, and the harness enables
`PRAGMA foreign_keys=ON`, so a constraint production enforces stopped being
enforced in the only place the suites can see it. `t_052` caught it: a
free-text system name in a data element's Source of Truth was **stored instead
of refused**, which is a 500 in production and a silent success in the
harness. Exactly the harness-diverges-from-production shape this file keeps
recording, arriving by a route nobody was watching.

`REFERENCES` is emitted now. `ON DELETE` deliberately is not: nothing in the
schema declares one, because the application does its own cascades on purpose,
so emitting a guess would invent behavior the migrations do not describe.

#### A schema seed must agree about the system's NAME, not just its id

System ids are sequential — `SYS-001`, `SYS-002` — so a seed file naming
`SYS-003` collides with whatever happens to be third in any other deployment.
`sample_schema.json` names `SYS-003`, and in the Maine database `SYS-003` is
the real operational data store.

Matching on the id alone, the only thing between a fictional schema and a real
system was the "already has tables" guard. **Clearing a system's schema to
re-upload a fresh `.sql` is an ordinary maintenance action**, and the next
restart would have injected four invented tables into a real system, where
they would look mapped and could have governance attached to them. The guard
held in practice and the hazard was one routine action from firing — the worst
kind, because nothing is wrong until something ordinary happens.

`seed_schema()` now requires the file's `system_name` to match the stored name.
`sample_schema.json` says "Operational Data Store"; Maine's SYS-003 is "NEO
(State Operational Data Store)". A file with **no** `system_name` is refused
rather than trusted, because an unnamed file predates this check and cannot
have been verified against anything. The skip prints which name it found and
which it wanted, so a legitimate rename is diagnosable rather than silent.

The general lesson, and it is new in this file: **a seed is a write into
somebody else's database.** Every other guard here is about the harness
disagreeing with production. This one was about shipped example data reaching a
real system, which is a different failure and needs its own kind of check —
identity, not idempotency.

#### Schema seed files are globbed into the harness, not listed

`seed_schema()` globs `*_schema.json`, so `harness_setup.py` globs them too. A
hand-kept list there would mean the harness quietly having no schema to drill
into — which is what happened on the first attempt: `sample_schema.json` was
not in `APP_FILES`, `schema_table` came up empty, and `selftest`'s governance
inheritance checks had nothing to inherit through. The suites do not report
"no schema was seeded"; they report an assertion about governance failing.

`APP_FILES` itself is still a hand-kept list of modules, for the reason given
in its comment: that failure is loud, because the server exits on
`ModuleNotFoundError` before binding a port.

### The harness applies every migration in `alembic/versions/`

`gen_harness_schema.py` understood `server_default=sa.text("0")` but not a bare
`server_default="0"`, and silently dropped the latter. Harmless in a
`CREATE TABLE`, where SQLite allows `NOT NULL` with no default — fatal in an
`ALTER TABLE ADD COLUMN`, which fails with *Cannot add a NOT NULL column with
default value NULL* and takes the whole harness schema down. Migration 0013
found it; 0012 had been quietly losing its default since the release before.
Both forms are handled now.

`tools/harness_setup.py` used to carry a hand-written list of migration
filenames. When 0012 arrived the harness simply did not have the new table, and
every suite touching it failed with *no such table* — which reads like a bug in
the feature rather than a stale list. The list is now derived from the
directory, so a new migration is picked up by existing it. Keep the `NNNN_`
naming: the order is the filename order.

### `{0 && <div/>}` renders a zero

Boolean-ish columns are `INTEGER` 0/1 by convention (see above), and JSX renders
the number `0` rather than nothing. So this puts a stray "0" on the page:

```jsx
{record.label_locked && <div className="gov-hint">…</div>}
```

Write `{!!record.label_locked && …}` or a ternary. This reached Ben in 0.4.4,
under the resource edit form's label field. The INTEGER convention makes it a
standing hazard rather than a one-off, and it is invisible to
`tools/check_jsx.py` — the JSX is perfectly valid.

### Diagram geometry is pure functions, tested in Node

`alignSnap`, `snapAngle`, `diagramExtent` and `exportFilename` take numbers and
return numbers. No DOM, no React, no reading state. That is the only reason
`tools/tests/t_align.js` can exercise them at all — there is no browser in the
assistant's sandbox, so geometry that reaches into the DOM is geometry nobody
can check until Ben clicks on it.

```bash
./tools/run_geometry_tests.sh    # all of them, in Docker — no local Node
node tools/tests/t_align.js      # one of them, if Node is installed
```

**The Docker wrapper exists because Node is not a reasonable thing to require.**
Ben hit `node: command not found` at checklist step 1b-iii, and installing a
runtime on his Mac to run four dependency-free test files is the wrong trade
when Docker is already required for local development and for
`tools/check_jsx.sh`. `run_geometry_tests.sh` mounts the project read-only into
`node:22-alpine` and throws the container away. These suites need no network at
all, which `check_jsx.sh` still does — it downloads one file — so this is the
one of the two that cannot be stopped by anything outside the project.

Its `SUITES` list is written out rather than globbed, deliberately: a new suite
has to be added there on purpose, because a suite that silently stops being run
is worse than one that does not exist — the checklist would claim it passed.
Add new geometry suites to that list.

Two properties the suite exists to protect:

- **Snapping is inert outside its tolerance.** A snap that moves things you did
  not ask it to move is worse than no snap, because you stop trusting the
  position of anything. Every multiple of 45 degrees is checked from both
  sides, and every angle 17 degrees off one is checked to be untouched.
- **A guide spans both boxes.** A dotted line that stops short of the box it
  refers to does not explain itself, which is the only reason to draw one.

**Angles are measured from horizontal, not between segments.** Measuring the
angle at a bend was the alternative and is harder to predict while dragging,
because moving one end changes the answer for two segments at once. The
difference from the nearest multiple has to be taken the short way round: -179
and 179 degrees are two degrees apart, not 358, and a naive subtraction refuses
to snap near 180.

**The alignment tolerance is divided by the zoom at the call site.** The
arithmetic is in diagram units, so a fixed six of them is a sixth of a
centimetre at 3x and half a centimetre at 0.3x — dividing keeps the stickiness
feeling the same.

**Shift defeats both**, deliberately one key for "leave my positioning alone"
rather than one per gesture.

**`alignSnap` reads `x_pos`/`y_pos`, because that is what a system row carries.**
The first version read `o.x`/`o.y` — properties a system does not have — so
every comparison was against `undefined` and no guide could ever appear. The
Node suite passed throughout, because its fixtures were written from the same
wrong assumption as the code. **A test built on the author's misunderstanding
confirms the misunderstanding**, which is the most expensive lesson in this
file: the suite now checks the production call site with a regex and asserts
that an `x`/`y`-shaped fixture snaps *nothing*.

**A right angle needs both segments, which is why `snapBend` exists.**
`snapAngle` alone rotates the incoming segment onto the nearest 45 degrees,
which makes a diagonal look deliberate — Ben said that felt right immediately
— but it cannot square a corner, because the outgoing segment keeps whatever
angle the destination imposes. That is the "45 works, 90 does nothing" he
reported. `snapBend` lines the dragged point up with either neighbor's x or y
when close, which is exact and makes both segments axis-aligned, and falls back
to the rotation for anything not near an axis. It also refuses to collapse a
bend onto the neighbor it is locking to, which would not be a bend at all.

### `const` does not escape an `eval`

`t_labelpos.js`, `t_autoname.js` and `t_align.js` all read geometry out of
`index.html` and `eval` it. **Function declarations leak into the enclosing
scope; `const` and `let` do not.** So the functions are callable but the
constants beside them are invisible, and a test that references one dies with
`ReferenceError`. `t_align.js` reads the values it needs out of the source with
a regex instead of hardcoding them, so the test cannot keep passing after
someone changes the value it assumes.

### Exporting the diagram: three fix-ups, all load-bearing

A copied `<svg>` does not carry the page's stylesheet, so `diagramStyles()`
inlines the rules it needs — read from `document.styleSheets` rather than
hand-maintained, or the export drifts out of agreement with the screen and
nobody notices until they open a file.

**Which rules is decided by the file's own classes, not by a prefix list.** The
first version matched selectors starting with a few guessed prefixes and missed
`.system-node rect { rx: 10; ry: 10 }` — the rule that rounds every box — so
exports came out with sharp corners. Nobody would think to put "check the
corners are round" on a checklist. `diagramStyles(root)` now collects the
classes present in the clone and keeps any rule mentioning one, plus the bare
element rules, so the list maintains itself.

**Three formats and a Print button** (`EXPORT_FORMATS`). SVG is written
directly; PNG and JPG are drawn through a canvas at `EXPORT_RASTER_SCALE`,
which is 2 so a projector and a high-resolution screen both look right. JPG
gets an explicit white fill because it has no transparency and an unpainted
canvas comes out black.

**PDF is deliberately not a download.** It has no browser API, so it would mean
jsPDF plus its SVG plugin — roughly 400KB on every page load and two more
pinned versions — for a button used rarely. `printDiagram` opens the browser's
print dialog instead, where "Save as PDF" is a destination: lossless vector
output, no dependency, and it covers actual paper too. GIF was asked for and
dropped: 256 colors, no browser encoder, and visibly worse than PNG for text
and thin lines. The viewBox is set from
`diagramExtent()` so the file holds the **whole** diagram rather than the
scrolled viewport. And the pan-and-zoom transform is removed, along with the
selection highlight and the editing handles, because those are states of the
app rather than facts about the architecture.

Everything operates on a **clone**. The live SVG is never touched, so an export
cannot disturb what is on screen.

### Self-service is a separate endpoint, not a relaxed admin one

`/api/auth/profile` (0.6.0) lets any signed-in user change their own
`first_name`, `last_name` and `title`. It is deliberately **not** a widened
`/api/users/<id>`: that handler can change a role, issue a temporary password,
deactivate an account, and refuses when the actor cannot manage the target. If
self-service went through it with a narrower field list, the protection would
live in a list of allowed keys rather than in the role check — and the next
field added to that handler would be editable by everyone by default.

Anything outside the three fields is **refused with a 403 naming the field**,
not ignored. Silently dropping `role` would make a privilege-escalation attempt
look like a success, and this project has found enough silently-dropped fields
already. A mixed request is refused whole: no partial application.

**Email is not self-service.** It is the sign-in identity *and* the name
against every audit entry, so changing it changes both how someone signs in and
how their history reads.

Passwords still go through `/api/auth/change-password`, which already verified
the current password, enforced the policy, revoked the other sessions and
audited the change — the profile window only needed a UI.

**A title lives on the account** (migration 0015). A contributor with a linked,
*active* account shows that account's title; a contributor with no account
keeps their own `contributor.title`, which is the only place that column is
still read. A deactivated account stops supplying one, because its title is no
longer current. No data migration was needed: Ben cleared every contributor
title in production first, so there was nothing to copy up — had there been,
the migration would have had to copy each linked contributor's title onto its
account or the titles would simply have stopped being displayed.

**A contributor created from an account copies the name only.** Add Contributor
can pick an existing `app_user`, which fills the name and links the two in one
transaction. The email and title are deliberately *not* copied: both resolve
from the account wherever a contributor is displayed, so a copy here would be a
snapshot that goes stale the moment either changes — the same disagreement this
release removed for titles. The window shows them, says where they come from,
and hides the corresponding form fields.

`/api/users/pickable` exists because creating a contributor is an **Editor's**
job while `/api/users` is Administrator-only. It returns the minimum that job
needs — name, email, title, and whether they are already linked — and nothing
about anyone's access. Already-linked accounts are returned rather than
filtered out, so the window can gray them and name the contributor that has
them; omitting them would leave someone hunting for a colleague who is simply
absent. The server refuses a double link with a 409 as well, because the list
is a snapshot and two people can be adding contributors at once.

### Deactivating an account revokes its sessions immediately

Not at next sign-in: `UPDATE user_session SET revoked_at` runs as part of the
deactivation, and `load_session` also refuses an inactive user on every
request. Worth knowing when writing tests — a suite that deactivates an
account to prove something, reactivates it, and then reuses the old session
gets a 401 where it expected a 403. Sign in again instead.

### A read field may mention more than one `data.` value

`read_labels` in the catalog generator took the *first* `data.X` in a read
field's attributes. That broke on a resolved value with a fallback:

```jsx
<ReadField label="Title" value={data.effective_title || data.title} />
```

It attributed the row to `effective_title`, which is not a column, so
`contributor.title` silently lost its read label and a definition written for
Title stopped appearing in the read view. The generator now prefers the first
name the **edit view** already established as a real column, falling back to
the first match. Keep the edit view parsed first; that ordering is what makes
the distinction possible.

### A blank page after sign-in is usually an undeclared identifier

`check_jsx.py` proves the JSX is *structurally* sound and `check_payloads.py`
proves the API contract holds. Neither notices a name that is used and declared
nowhere — that compiles perfectly and throws at render.

It happened in 0.5.2. One edit added a button calling `loadImpact`, a dialog
reading `impact`, and a `useEffect` calling `setImpact(null)`; the edit that was
supposed to declare them never wrote its result. The sign-in screen rendered,
and everything after it was blank. Every server-side suite passed, because the
fault was entirely in the browser.

```bash
python3 tools/check_identifiers.py --check    # run before commit
```

Four narrow rules: every `setX(...)` call has a declaration, every bare
`something(` call names something declared, every `onClick={handler}` names
something declared, and no `\uXXXX` escape sits in JSX **text**.

The call rule was added in 0.6.1 after `endpointsOf` was invented out of thin
air and called from a drag handler: it compiled, and would have thrown the
first time anyone dragged a bend. Rules 1 and 2 could not see it, because it is
neither a setter nor an event-handler attribute. Requiring no space before the
parenthesis is what keeps prose out — JSX text says "something (see below)"
with a space, never "something(" — and `blank_template_text` blanks the literal
text of template literals while keeping `${...}` contents, because otherwise
SVG and CSS function syntax (`translate(`, `scale(`) and plain English
(`person(s)`) read as calls.

That third one reached Ben in 0.6.0: `<option>No \u2014 enter details</option>`
rendered the backslash and the digits. Inside a quoted string or a template
literal the escape is interpreted; between tags it is four literal characters.
Use the character itself or an HTML entity (`&mdash;`). The rule is checked
against a copy with template literals blanked as well, since a backtick string
is exactly where such an escape belongs — seven of the eight escapes in
`index.html` are legitimate for that reason.

A first attempt at the first two rules tried to find *every* undeclared
identifier and produced 183 false positives, because JSX text content reads as
identifiers and separating prose from code needs a real JSX parser. All three
rules as written need unambiguous syntax, so prose cannot trigger them, and
each sits exactly where its failure shows up. npm is blocked in the assistant's
sandbox, so ESLint is not available to the thing making most of these edits;
this is the substitute.

### Hand-written payloads must name every field the server accepts

`DetailPanel.saveEdit` builds each record type's PUT body as an object literal,
and the update handlers write **only the keys they are sent**
(`for key in self.FLOW_FIELDS: if key in data`). A field the server accepts but
the browser never sends is therefore **silently unsaveable**: the control
appears, the dropdown works, the save returns 200, and the value never changes.

That is what happened to **Owner on a data flow**. It was in the Add window, in
the edit view and in the read view, and missing from one object literal — so an
Owner could be set when creating a flow and never changed afterwards. **Source
of Truth on a data element** had the same hole, and fixing it exposed a second
bug: it is a foreign key to `system.system_id` but was drawn as a free-text box,
so sending it at all turned a silent no-op into a 500 for anyone typing a
system's name. It is a picker now.

```bash
python3 tools/check_payloads.py            # report
python3 tools/check_payloads.py --check    # exit 1 on a gap (run before commit)
```

The check is deliberately one-directional. A gap is a bug; the reverse is not —
the browser sends `proposed`, which no field tuple contains because the server
handles it separately. Fields that genuinely should not be editable from the
flyout go in `DORMANT` in that file, each with a reason.

This is the `field_catalog.py` lesson in a different place: a hand-kept list
that has to track another hand-kept list drifts, and the failure is silent.

#### It only covered three record types

`SERVER_TUPLES` listed `system`, `flow` and `element` — and **not `task`**,
which is where this project has found the silently-unsaveable field three
times: Owner on a flow, `proposed` with no checkbox, `status` dropped by a
`continue`. The check written to catch that shape was not looking at the record
type that keeps producing it.

`is_automated` made it four. It was in `TASK_FIELDS`, drawn in the flyout and
in the Add window, and missing from one object literal — so it could be set
when creating a task and never changed afterwards — and `--check` passed.
`task` and `contributor` are in the list now. **When you add a record type,
add it here**, because the only thing worse than no check is one that reports
OK about a file it never read.

### Deactivation, not deletion — and assignments survive it

Contributors follow user accounts: `is_active` INTEGER 0/1 (migration 0014),
never a delete. The audit trail refers to contributors by identifier, so
deleting one leaves entries pointing at a record that no longer exists.

**Deactivating never clears an assignment.** A system that named someone as its
Data Steward goes on naming them, shown as deactivated, and `contributorLabel`
appends "— deactivated" so the gap is visible. Clearing those references would
leave the system with no steward and no record that it ever had one outside the
audit log, which is the data loss deactivation exists to avoid. The linked user
account and the link are untouched as well — deactivating a contributor is not
deactivating a sign-in.

`assignable()` is what keeps a deactivated person out of the pickers **except**
on a record that already names them, where removing the current value from its
own dropdown would make the assignment impossible to see or change.

Writing `is_active` is SuperAdmin-only and **refused** rather than ignored for
anyone else (`CONTRIBUTOR_SUPERADMIN_FIELDS`), which is why the browser only
sends it when the viewer is a SuperAdmin — sending it unconditionally would
make every Editor's save fail.

### Reused CSS classes carry their original layout assumptions

`.form-group input` sets `width: 100%` with padding and a border, and
`.form-group label` sets `display: block`. Both are more specific than
`.check-inline`, so a checkbox row dropped into a `form-group` gets stretched
across the full width and its caption wraps to the next line — the box ends up
looking stranded at the right-hand end of the line above its own text. This
reached Ben in 0.5.0, on the "Use one definition everywhere this field appears"
toggle.

`.form-group label.check-inline` and `.check-inline input[type="checkbox"]`
now out-specify both, so the pattern is safe wherever it is used.

The same release produced the same bug from the other direction: the
"Already defined" list reused `.res-title-link`, which is `flex: 1` because a
resource row wants the title to take the slack and push its buttons to the
right edge. In a row that ends with an information marker and a badge, that
stretch flung both to the far side of the panel. `.fd-row .res-title-link`
resets it to `flex: 0 1 auto`.

The lesson for both: a class carries the layout assumptions of the place it
was written for. Before reusing one, read what it does in a flex context, not
just what it looks like. Nothing automated catches a bug of this shape — the
JSX is valid, the API is correct, and every suite passes. Look at the page.

**A caption needs a gap below it, not just above.** `.gov-hint` carried
`margin-top: 2px` and no bottom margin, so a hint written as a *sibling* after a
field row sat 8px under the field it explains and flush against the next one —
reading as a caption for the wrong field. Ben reported it on the task dates and
status. `.field-row + .gov-hint` and `.edit-field-row + .gov-hint` pull it up
and push the next row away, so the gap above is smaller than the gap below, and
indent it to the value column: a hint about a value that starts under the
**label** looks like it belongs to the panel rather than to the field.

Keyed on **adjacency**, so it reaches only the hints that really are siblings. A
hint nested inside a row — the flow name, the display-name counter, the derived
status in the task edit view — is already aligned with its value and already
gets the row's bottom margin, and is untouched. `SchemaGovEditView` had solved
the same problem by hand years earlier with an inline `marginLeft: 140`; that is
gone, and the label width is now `--field-label-w`, which was written out three
times.

**A static value in an edit row needs the label's own padding.**
`.edit-field-row .field-label` carries `padding-top: 6px` so it sits level with
the text inside an input. The one place that shows a *value* rather than a
control — the derived status — had none, so it started 6px higher than its own
label. Invisible while the value had text in it, and obvious the moment it did
not: an unset derived status rendered `''`, and the hint below it rose to where
the value should have been, printing "Determined based on subtasks" above the
word "Status". `.edit-field-row .field-value` now matches the label's padding
and is `display: block` so the hint sits under it. And the value falls back to
an em dash, the way `ReadField` already does — **an absence shown as an
absence** is the same rule the catalog follows, and an empty string is not it.

**Both of these were verified by looking at them.** The rules were lifted out of
`index.html` into a throwaway page rendering before and after side by side,
which is the only way to judge "closer to the field below than the field above"
— and for the status, the fixture had to include the *empty* case, because that
is the only one where the bug shows. Two lessons from the exercise itself: the
first preview was too narrow and clipped the column that mattered, so a
screenshot is only evidence once it has actually been read; and a fixture that
only covers the populated case will not reproduce a bug that needs the empty
one.

### Tooltips: not the `title` attribute

Explanatory text uses the `Tooltip` component, not `title`. Three reasons, all
found the hard way:

- **The browser owns the delay** — about a second — and the timer restarts on
  every cursor movement, so a `title` feels like it needs one exact spot and a
  steady hand.
- **It is invisible to keyboard users.** `ACCESSIBILITY.md` lists that gap;
  `Tooltip` shows on focus as well as hover and sets `aria-describedby`.
- **A conditional `title` silently disappears.** The Remove button on a
  resource had `title={locked ? '…' : undefined}`, so for ordinary documents
  there was no tooltip at all and nothing to discover.

`Tooltip` renders through a **portal**, deliberately. The details flyout
scrolls, so anything drawn inside it is clipped at the panel edge — which is
where field definitions will live. It sits at `z-index: 200`, above the modal
overlay at 100.

### SVG has no z-index

Paint order *is* stacking order: whatever is written later in the document is
drawn on top and receives the clicks. This cost two rounds in 0.4.1. The
connection points and grab handles for a data-flow arrow sit **on** a system's
border, so while they were emitted inside the flow group — before
`{systems.map(...)}` — the system box covered exactly the pixels you needed to
hit, and nothing was wrong with the handler at all.

The adjustment overlay is therefore rendered **after** the systems, in a
deliberate order: anchor dots first, then grab handles on top, because the two
share coordinates at the arrow's current end and the handle must be the one
that receives the drag. Keep it there. A bug of this shape looks exactly like a
dead event handler, so check the render order before debugging the handler.

### The Add buttons live inside the stats bar

`STATS_BAR_VIEWS` decides which views get the counts bar across the top, and
the Add buttons are rendered **inside** that bar — one cluster, because two
`margin-left: auto` siblings push each other apart. So a view missing from that
list loses its Add button as well as its counts, with no error anywhere.

That is what happened to Tasks in 0.7.0. `+ Add Task` was written with the
right condition and appeared on the diagram, which shares the bar with Add
System and Add Flow, and never appeared on the Tasks catalog at all. Ben found
it in a minute; nothing automated could, because the JSX is valid, the button
exists, and every suite passes. The list used to be written inline at the gate,
which is why the relationship was invisible — it is a named constant now, with
the invariant stated at both ends.

**When adding a record type, add its view to `STATS_BAR_VIEWS` first.** The
general lesson is the same one as the reused CSS classes: a control that is
correct in isolation can still never render, and only looking at the page finds
it.

### Tasks: one parent, one set of dates, and a status it does not own

A task (0.7.0, migration 0016) is the work a flow or a store depends on — the
validation steps before a load is accepted, the stored procedure somebody runs,
the file a person moves by hand. Five decisions are load-bearing.

**Exactly one parent, and it must be in the view being written.** `anchor_kind`
+ `anchor_id` rather than two nullable foreign keys, which would have allowed a
task attached to both or to neither. `check_task_anchor` also refuses a parent
belonging to a *different* view: a scenario task pointing at a live system is
the cross-view reference the leak tests exist for, and it would draw a circle
on a diagram where its parent does not exist.

**No recurrence.** The first sketch had several date pairs per task with a flag
marking the active one; that flag goes stale and the status light then quietly
lies, which is worse than no light. A quarterly job is four tasks, made with
the copy action, so March's outcome stays visible in June. That removed an
occurrences table and all the active-pair arithmetic with it.

**The copy carries everything except the dates and the progress.** Type,
parent, description, notes, the people and the whole checklist come across;
dates come up blank and every step resets to Not started. The dates are the one
thing that differs between occurrences, and a copy pre-filled with March's
would be wrong in a way nobody notices until it is overdue. The position is
dropped too — two circles at identical coordinates look like one, and the copy
would be undraggable under the original.

**A task with subtasks does not own its status.** `derived_task_status`
computes it, and `task_rows` resolves it on *read* as well as on write, so a
row edited directly in the database still reports something true. Only a task
with no subtasks carries a status set by hand, and the edit view shows it as a
value with a line saying why rather than as a disabled control — a missing
control looks like a bug.

**A status nobody has set is NULL, not "Not started"** (migration 0019). Those
are different facts, and a diagram where nothing has been assessed should not
look like one where everything has been assessed and found not to have begun.
Three consequences, each with a test: an unset subtask is ignored when
deriving; the circle's tooltip leaves the parentheses out rather than printing
"Name ()"; and the catalog shows a dash.

Two rules in the derivation are easy to get wrong, and I got both wrong once:

* **Once a task has subtasks, the answer is theirs — including "nothing".**
  Leaving the hand-set value showing through when the subtasks say nothing put
  a stale "Completed" under a field captioned *Determined based on subtasks*,
  which contradicts its own caption. `apply_task_status` therefore writes NULL
  in that case, and `status_from_steps` means "has subtasks", not "produced a
  value".
* **"All completed" is asked of EVERY subtask, not only the ones with a
  status.** Filtering the unset ones out of that question made one finished
  subtask out of three report the whole task Completed. An unset subtask is not
  a finished one. The "any started" test *is* over the ones that said
  something, which is the asymmetry to preserve.

**Subtasks are replaced wholesale, not diffed.** They are an ordered list a
person edits as a list — reordering, inserting in the middle, deleting — and
matching that up row by row produces either a diff algorithm or a pile of edge
cases. Their statuses and dates travel in the payload, so nothing is lost.

**"Subtask" in the UI, `task_step` in the database.** Ben renamed them after
0.7.0 was built, by which point 0016 had run. Renaming the table would have
meant editing a migration that has already run, which is the one thing this
file says never to do, so the schema keeps `task_step`, the API payload keeps
the `steps` key, and every word a user sees says subtask. The frontend
component is `TaskSubtasks`. If the schema is ever renamed it needs a new
migration and a sweep of both names — do not fix it by editing 0016.

**A subtask has its own expected start and end** (migration 0017), independent
of the task's. The task's pair is the outer window; a validation whose first
check happens the day a file lands and whose sign-off is a week later has two
dates that matter, and one range over the whole task hides which part is late.
Either end may be blank, so `dateRangeLabel` reads "from X", "due Y" or
"X to Y" rather than printing a dangling half-range. The copy action drops a
subtask's dates for the same reason it drops the task's.

`pos_main` / `pos_cross` are named for their role, not an axis, because the
meaning depends on the parent: a fraction along the path plus a perpendicular
offset on a flow, two offsets from the box origin on a system. Changing a
task's parent therefore clears both, server-side and in the panel, so the
default placement runs again.

**A task's documents go through the same Resources machinery.**
`RESOURCE_PARENTS` is the whole switch — adding `"task": ("task", "task_id")`
and widening one route pattern was the entire change, because
`require_parent_in_view` already works for any scoped table with an id. A
task's documents are the procedure somebody follows to do it: the checklist,
the spreadsheet template, the memo saying who signed off. They are deleted with
the task, and with the task's parent.

**Tasks have no `is_hidden`, deliberately.** Scenario focus hides systems and
flows to declutter the diagram; a task is drawn on its parent, so it disappears
and returns with it. The tasks GET is the one scoped read that does not pass
`respect_hidden` — a second flag would be another thing to keep in step, and a
task hidden while its system shows would be a circle nobody could find.

**A subtask's rows in the flyout are hand-written, not `ReadField`s.**
`ReadField` resolves field hiding by **label**, so a task field hidden in
Preferences called "Status" would blank every subtask's status as well — two
unrelated things that happen to share a word. The subtask block therefore draws
its own `field-row`s: a number, then each value labeled, with a rule between
subtasks. The first version crammed status, person and both dates into one gray
line under the description, which read as a jumble and made a value nobody had
entered indistinguishable from one that was not being displayed.

**Steps, assignments and the parent are not cataloged fields.** The parent is
two columns answered by one choice; the people and the steps are lists. None
has a single column for a definition or for hiding to resolve against, so all
three are hand-written, like the four blocks on a data flow. `t_tasks.py`
asserts their *absence* from the catalog, so the next person to add a field
component there finds out on purpose.

### Feature suites sign in through `tools/tests/_client.py`

Eleven suites each opened with the same copied block: log in as
a hardcoded real address with the sandbox bootstrap password, then
`change-password` to a literal out of the test file. Two faults, and the second
is the serious one.

**It only worked on a database nobody had used.** On a real local database the
login fails and the next line dies with `KeyError: 'csrf_token'`, which names
nothing. Ben hit exactly that at checklist step 3b.

**And had the login succeeded it would have rewritten his password.** A test
that changes the credentials of the account it borrows is a footgun; it stayed
harmless only because it could not get in.

So credentials come from `--email` plus a prompt (`--password` and
`TEST_PASSWORD` exist for the harness, which has no terminal), the sign-in is
**checked** rather than indexed into, and **nothing changes a password** — an
account whose password is still temporary is refused with the same message
`selftest.py` gives. The one-time bootstrap change is the harness's job, not a
suite's.

**And no suite may demand a pristine database.** `t_fieldhide` asserted
"nothing is hidden to begin with", which is true only of a database nobody has
used — so on Ben's own local app, where he had hidden a field in Preferences
while testing that very feature, his correct setting was reported as a test
failure. It now records what was already hidden, asserts the *invariant* the
original check was reaching for (the catalog and `/api/field-definitions`
agree about the hidden set, despite being keyed differently), picks a victim
field that is **not** already hidden, and **restores every field it touched to
the state it found** rather than to visible. A closing check proves it.

The general rule, the same one as the password: **a suite borrows the database,
it does not own it.** Leave settings as they were, and assert relationships
rather than a starting state you do not control.

Three more things to know when touching these:

* **`request` returns the real status code.** The old per-suite helper
  flattened every success to 200, so `ck(..., st == 200)` on a creation passed
  by accident. Those are `in (200, 201)` now. A new assertion should expect the
  real code.
* **Some suites keep their own `rq`** — `t_041` and `t_044` take an extra
  `sc=` scenario argument, `t_branding` returns three values. Those call
  `sign_in_with(S(), rq)` and borrow only the sign-in. Importing `request` over
  the top of one of those shadows it and breaks the suite at its first scoped
  call, which is how I broke `t_044` mid-conversion.
* **No suite may hardcode a path, or depend on the working directory.**
  `t_041` read `/tmp/h2/static/index.html`, so it could only ever run in the
  sandbox. `t_fieldhide` and `t_fielddefs` did `sys.path.insert(0, ".")` to
  find `field_catalog`, which works only when run from the project root. All
  three now search relative to the test file first, then the working
  directory, then the harness's flat copy.
* **No suite may import `app`.** `t_fielddefs` did, for one list —
  `SEED_FIELD_DEFINITIONS` — and importing `app` drags in `db`, which needs
  `psycopg_pool`. That package lives in the Docker image, not on a Mac, so the
  suite died with `ModuleNotFoundError` four checks in. It parses the list out
  of `app.py` with `ast.literal_eval` instead: no import, no dependencies,
  nothing executed. **A test that reads one constant should not need the whole
  application, its database driver and a connection pool.**

  `t_publish` is the one exception and is harness-only by design — it imports
  `app` and reads the SQLite file directly. Its docstring says so, and it is
  deliberately absent from the checklist.

### Proposed was accepted by the server and had no control

A task has carried `change_state` since 0016 and the update handler has always
honored `proposed` — the **checkbox was simply never drawn** in the task edit
view, so the state could be set when creating a task inside a scenario and
never changed afterwards.

That is the silently-unsaveable-field problem from the opposite direction, and
worth naming because `check_payloads.py` cannot see it: that check asks whether
the browser sends every field the server accepts, and the browser *was* sending
`proposed` — `saveEdit` adds it for every scenario edit. What was missing was a
way for a person to change the value it sends. **A payload check proves the
wiring, not that a control exists.**

The checkbox is first in the section and only inside a scenario, matching
`SystemEditView` and `FlowEditView`, and unchecking it writes `unchanged`
without touching `removed` — retiring has its own action. `t_tasks.py` toggles
it both ways, because "it can be turned on" says nothing about whether it can
be turned off.

### A "do something" line in a dropdown is styled on the SELECT

"Add Status" and "Add Contributor" are the empty option in their dropdowns,
phrased as invitations rather than as values, and they are drawn gray and
italic by a class on the **`<select>`** — `.select-hint` — not on the
`<option>`.

Styling the option is the obvious thing and it fails on macOS: the system draws
native select popups itself and ignores `option { color; font-style }`
entirely. So it looked right on one platform and did nothing on Ben's. The
option keeps the class too, for the browsers that do honor it, but nothing
depends on that.

The class is applied when the current value matches an option marked
`hint: true` (`selectHintClass`), so the italics disappear by themselves the
moment a real value is chosen rather than needing to be cleared.

### A status that cannot be recognized was dropped, not cleared

Before migration 0019 the task update handler read:

```python
if key == "status" and value not in TASK_STATUSES: continue
```

So choosing the empty option and saving sent `status: null`, the handler
**skipped the key entirely**, and the old status stayed — the control moved,
the save reported success, nothing changed. Precisely the
silently-unsaveable-field shape this project keeps finding, from a `continue`
that looked like input validation.

It now clears on `None`, `""` or `"none"` and ignores only genuinely
unrecognized words. `t_tasks.py` drives **the whole payload
`DetailPanel.saveEdit` builds**, not just the one field, because a partial
request proves the handler works and says nothing about what the browser
actually sends.

### "Other" is a constant, not a row in `task_type`

A task type is a controlled list a SuperAdmin owns, but somebody creating a
task should not be blocked because nothing fits and they cannot edit the list.
So **"Other" is always offered**, with `task.task_type_other` (migration 0018)
holding what they typed, and `task_type_label` reading the two as
"Other — Annual certification".

Two things it deliberately is not:

* **Not a row in `task_type`.** `ensure_task_types` seeds only an empty table,
  so a seeded row would appear on new installations and never on an existing
  one — a split nobody notices until a user asks why they cannot see it.
  `TASK_TYPE_OTHER` is a constant, `/api/task-types` reports it so the browser
  is not the second place that decides the word, and adding a type literally
  called "Other" is refused with a 409 saying why.
* **Not a value that lands in `task_type`.** Writing the typed wording there
  would make every Editor a type author by the back door, which is exactly the
  boundary `TaskTypesHandler` draws, and fifty one-off spellings would make the
  catalog's Type column useless.

`check_task_type` is one function because create, edit and copy all ask the
same question; a type accepted on create and refused on edit is the sort of
asymmetry that only surfaces when somebody tries to fix a typo. Changing the
type away from "Other" **clears** the wording, so it cannot linger and
reappear looking like something they typed.

### A 405 means a route that does not exist

`AppStaticFileHandler` is mounted at `r"/(.*)"` and, being a
`StaticFileHandler`, supports only GET and HEAD. So **any request that matches
no API route falls through to it, and a PUT or POST there returns 405 Method
Not Allowed** — not 404. That is what an un-restarted server looks like from
the browser.

It happened the moment tasks reached the diagram. `index.html` is deliberately
never cached (see `set_extra_headers`), so Ben's browser picked up the new
frontend immediately while the running Python process still had the old route
table: `PUT /api/tasks/<id>/position` did not exist, hit the static handler,
and returned 405. Three separate symptoms, one cause — and a fourth, because
the failed position call aborted `addTask` before its `refresh()`, so a second
task appeared not to be created at all.

**When a 405 appears on an endpoint that plainly exists in `app.py`, restart
before debugging.** Python route tables are read once at startup.

**The quieter version of this is a missing field, not a 405.** During 0.7.1 Ben
added dates to a task's subtasks, refreshed, and the task's own dates stayed
blank. Nothing was wrong: `task_rows` had gained
`effective_expected_start`, the browser had the new `index.html` within the
second, and the running Python still had the old `task_rows` — so the key was
simply absent from the payload, `data.expected_start || data.effective_...`
resolved to undefined, and the field rendered empty with no error anywhere. A
405 at least announces itself. **Any change to `app.py` needs a restart**, and
the symptom of skipping one is a new feature that appears to do nothing at
all.

The lasting fix is that creating a task no longer depends on placing it:
`placeTask` catches its own failure and says so, and the refresh and the
notification happen either way. A second request must never be able to make a
successful first one look like a failure.

### Tasks on the diagram: a circle, and where it goes

`pos_main` / `pos_cross` mean different things depending on the parent, so the
placement geometry is a set of **pure functions** — `pointAlong`, `taskPoint`,
`taskFlowSlot`, `taskSystemSlot`, `defaultTaskSlot`, `taskDropPosition` — and
`tools/tests/t_taskpos.js` exercises all of them in Node. The same reason as
the alignment geometry: there is no browser in the assistant's sandbox, so
placement that reached into the DOM would be placement nobody could check until
Ben clicked on it.

```bash
node tools/tests/t_taskpos.js
```

**`taskPoint` reads `x_pos` / `y_pos`.** This is the second time that mistake
was available to make — `alignSnap` read `o.x` / `o.y` and no guide ever
appeared, while the Node suite passed because its fixtures shared the code's
wrong assumption. So the suite asserts an `x`/`y`-shaped system places
**nothing**, and greps the production call site for `x_pos`.

**The circles are painted after the systems.** A task on a system sits *inside*
its box, so drawn earlier it is covered by exactly the box it belongs to — the
same trap as the anchor dots in 0.4.1, and it looks like a dead click handler
rather than a paint-order mistake. SVG has no z-index; keep them last.

**One gesture.** Pressing a circle starts a drag; releasing without having
moved opens the record. The `moved` flag is what makes that work — without it
every attempt to open a task would also save the position it already had, which
would be a pointless write on every click.

**Position goes to `/api/tasks/<id>/position`, not the task's PUT.** Same
reasoning as `FlowRouteHandler`: dragging a circle to tidy a diagram is layout,
so it is **not audited** and does not mark a scenario record as Modified.
Tidying a picture should not make a plan look like it changed. `t_tasks.py`
asserts the audit total does not move — counted, not searched for a field name,
because a task's *creation* records `pos_main` among its values and searching
finds that instead.

**The default slot is computed in the browser**, by `defaultTaskSlot`, because
only the browser knows where the arrows currently run: a flow's path depends on
resolved anchors and waypoints that the server never computes. On a flow the
first circle sits at the midpoint and a *label height* off the line — the
label box occupies about 23px above its anchor at the same midpoint, so the
circle goes clear of it — and a second task slides **along** the path rather
than further out, alternating either side of the middle. Drifting outward would
stop it looking attached to its line. In a system it is the first free slot
filling from the top-left, and once the box is full it stacks rather than
spilling outside, because a circle outside its own system is worse than two
overlapping.

**Color coding is still to come.** Every circle currently reads the same, with
the status in its tooltip, and the legend says only "Task". One neutral circle
now is better than a palette that has to be explained before it is finished.

The circle carried a letter "T" in the first version and does not now: a single
letter inside an 11px circle is illegible at the zoom levels people actually
use, and it is not a label in any language. The fill is `#dfe3e8` — the ring
reads 9.02:1 against it — so the circle looks like an object rather than a hole
in the diagram. The legend reuses `.task-ring`, sized to match `.legend-color`
at 14px, so the key cannot drift from the thing it explains, and
`.legend-divider` rules separate System Types from the task entry and from the
scenario entries. Without the rules, a circle in a list of colored squares
read as a ninth system type.

**Selection is an outer halo, not a recolor — and that is a contrast fix, not
a style choice.** The ring is `#1B3A5C`: 8.69:1 against the worst of the eight
`TYPE_PALETTE` fills (purple) and 11.63:1 on white, because a task attached to
a system is drawn *inside* its box. Recoloring the ring to the app's selected
orange was the obvious thing and it fails — `#D4772C` is **2.43:1** on that
purple, under the 3:1 WCAG 1.4.11 wants for a non-text indicator, so a selected
task inside a purple box would have been *less* visible than an unselected one.
The dark ring stays and the orange is drawn outside it. **I claimed 9.4:1 for
this before measuring it properly**: "the lightest fill" is not the worst
contrast, and this is the third time a contrast claim in this project has been
wrong on the first pass. Compute it, over every palette entry, before writing
the number down.

**The legend swatch had to be pinned to a size.** `.canvas-container svg`
sets `width: 100%; height: 100%` for the diagram, and the legend lives inside
that container — so a 14px swatch SVG was stretched to the size of the whole
canvas, and `width`/`height` attributes on the element do not win against a
stylesheet rule. `.legend svg` pins it to match `.legend-color`. The reused-CSS
lesson again, from a direction nobody would predict: the rule being inherited
was written for a completely different element.

**The circle has an invisible hit disc wider than itself.** Hovering and
grabbing should target the thing you are pointing at, not the thing that is
drawn: without it the tooltip appeared over only a few pixels and the circle
was hard to grab at low zoom. It is the first child so nothing drawn later
steals its events.

**On a flow, a circle sits ON the line — `pos_cross` is forced to zero.** This
took three goes. A free perpendicular offset let a circle be dragged anywhere
on the canvas, including inside an unrelated system box. Clamping it to a
distance fixed that and was still wrong: where two flows run close together, a
circle a little off one of them is ambiguous between the two, and which flow it
belongs to is the one thing the circle has to communicate. Centered on the path
there is nothing to misread, and the gesture is one-dimensional — up and down
the line, which is all anybody wanted. A non-zero value stored by an earlier
build is **ignored rather than migrated**, so those circles simply snap onto
their lines.

That is also why `taskFlowSlot` skips the midpoint: the flow's label is drawn
there, and sideways is no longer available, so the first circle starts one step
along the path instead. A system task is still clamped to its box.

**A dragged circle lands at the nearest point on its line, not under the
cursor.** Worth knowing when reading `t_taskpos.js`: the round-trip check is
that the stored fraction redraws to the nearest place on the path, which is not
the same assertion as "back under the pointer".

**The hover card is HTML, not a `<title>` and not `Tooltip`.** All three were
tried. A `<title>` is what every other thing on this canvas uses, and on
something as small as a circle it is unusable: the browser waits about a second
and restarts that timer on every pixel of movement — exactly the complaint
recorded under "Tooltips: not the `title` attribute", which the rest of the app
learned years earlier. `Tooltip` cannot be used here either, because it renders
through a DOM portal and a portal cannot be a child of an SVG node.

So `.task-card` is an absolutely-positioned div beside the `<svg>`, placed from
the circle's diagram coordinates through the same pan and zoom, appearing on
`mouseenter` with no delay. `pointer-events: none` matters: without it the card
comes between the cursor and the circle it describes and the hover flickers.
The group keeps an `aria-label` with the same text, because a visual card is
invisible to a screen reader.

### The harness had to learn `op.alter_column`, and read every migration

Two separate faults in `tools/gen_harness_schema.py`, both found by migration
0019 making `status` nullable, and both of the project's favorite shape — a
schema change that reaches production and silently misses the test harness.

**SQLite cannot alter a column**, so `op.alter_column(..., nullable=True)` had
no translation and was dropped in silence: the harness kept the NOT NULL that
0016's `CREATE TABLE` declared, and inserting a null status failed in the test
harness and nowhere else. The generator now collects nullability changes in a
first pass and emits the affected `CREATE TABLE` without that constraint, so
the harness ends up with the schema the migrations *describe* rather than the
schema the first one described.

**That first pass has to read the whole `alembic/versions` directory, not
`sys.argv`.** `harness_setup.py` runs the generator once per migration file, so
a pass over argv is a pass over one file — and the migration that relaxes a
column is almost never the one that created it. With argv alone the fix looked
like it worked and changed nothing.

A guard now exits on an `alter_column` that changes a type or adds a NOT NULL,
because neither can be translated. A **rename** is accepted only when the new
name appears in `harness_setup.py`'s preamble, which is where 0002's
`stakeholder -> contributor` is written out by hand — so a future rename that
nobody adds there fails here rather than six suites later. The first attempt
failed on every rename including that one, which is the same mistake as the
first `op.execute` guard: a blanket rule that does not know which cases are
already handled.

### The harness ignores raw DDL in `op.execute`

`tools/gen_harness_schema.py` translates `op.create_table` and `op.add_column`
and nothing else, so a migration that writes its DDL as
`op.execute("ALTER TABLE …")` is **silently absent from the harness schema**
and every suite touching the new column fails with *no such column* — which
reads as a bug in the feature. That is the same failure shape as 0012's missing
table and 0012's dropped default, so the generator now **exits** on an
`op.execute` carrying `ALTER TABLE` or `CREATE TABLE`.

One exception, and it is principled rather than a special case: a statement
with `IF NOT EXISTS` / `IF EXISTS` is a catch-up repairing a column onto a
database whose earlier `create_table` ran without it. A harness built from the
migrations in order already has the column, so skipping the statement is
correct. Migration 0006 is exactly that, and it is why a blanket failure was
wrong on the first attempt.

So: use `op.add_column` when you can. The idempotent form is for repairing a
migration that already ran, not a default to reach for — migration 0017 adds
two genuinely new columns and uses plain `add_column` for this reason.

### `_columns` had a dead branch, and tasks reached it

`scenarios._columns` falls back to the cursor's `description` for an empty
table. Nothing had ever run it: `system`, `data_flow` and `flow_element` are
never empty in a database worth cloning. A new installation with no tasks hit
it and every scenario creation 500'd with *'_Col' object is not subscriptable*.
**A description entry is not reliably a tuple** — psycopg exposes `.name`,
sqlite3's are plain tuples — so it reads the attribute first and indexes only
as a fallback. Worth remembering because the harness is SQLite and production
is PostgreSQL: a branch exercised by neither is a branch that is wrong.

### Dropdowns are `Combo`, and a `<datalist>` is why

Ben: "the lists are starting to get unwieldy and it can be hard to find the
item you want." Every dropdown over records grows with the department, and a
native `<select>` can only be scrolled or jumped through letter by letter.

**The bug that forced it was the datalist, not the option lists.** The task
parent picker was an `<input list=...>` with a `<datalist>`, chosen in 0.7.0
because the browser supplies the dropdown, the keyboard handling and the
accessibility for free. It does — and it also **filters the suggestions against
the text already in the box.** A control pre-filled with its current value
therefore matches only itself, and the list looks like it holds one item. That
is exactly Ben's report that a task's "Attached to" dropdown "only shows what
the task is currently attached to, so if you want to move it to a different
data flow or system you have to recreate it". Nothing was read-only and no
option was missing; the value already in the field was hiding all of them. No
amount of work on the option list fixes it from outside.

So `Combo` is built around one load-bearing property: **opening shows the whole
list, whatever the current value is.** The typed filter applies only to what
somebody types after opening. Seeding the query with the selected label would
reproduce the datalist bug in our own code, which is the one thing to watch for
when editing it.

Four more things that are not obvious:

* **The listbox renders through a portal**, for the same reason `Tooltip` does:
  the details flyout scrolls, so a list drawn inside it is clipped at the panel
  edge, and these controls live in the flyout *and* in modals. It is
  `position: fixed` at z-index 300 — above the modal overlay (100) and
  `Tooltip` (200). An `absolute` list inside the wrapper is the obvious thing
  and it is clipped.
* **`.combo-wrap input.combo-input`, not `.combo-input`.** Inside an Add window
  the control sits in a `.form-group`, and `.form-group input` sets
  `padding: 8px 10px` at higher specificity — it wins, and a long system name
  runs under the caret. The reused-CSS lesson again, and the rest of
  `.form-group input` *is* wanted here, which is why one property is overridden
  rather than the class opted out of.
* **`disabled` and `group` exist because a native `<select>` gave them for
  free.** The account picker lists already-linked accounts grayed rather than
  omitting them, and the 80-field definition picker used `<optgroup>`. Dropping
  either would have been a regression dressed up as a new feature. The arrow
  keys step *over* both: landing on a row that Enter ignores is a dead end the
  user has to diagnose.
* **Scroll and resize re-measure rather than close.** Closing is what `Tooltip`
  does, but opening a control near the foot of a panel can make the browser
  scroll it into view, which would close the list the user had just opened.

`EditField`, `ModalField`, `ReqField`, `SystemSelect`, `ContributorSelect`, the
task parent and people pickers, the subtask rows, the schema governance person
override, the flow endpoints, the account and field pickers, the view switcher
and the scenario owner transfer all go through it.

**What is still a native `<select>`, and why.** Yes/No and `(inherit)` pairs,
role lists, the preferences controls, the logo position, the audit filters, the
scenario status. Each is a fixed list of two to five choices, where there is
nothing to filter and a combobox is strictly worse — it trades the platform's
own popup and keyboard handling for ours to no benefit. This is a judgment
rather than a rule, so if the uniformity matters more than the trade, convert
them; nothing in `Combo` assumes a long list.

`selectHintClass` is gone: every select it styled is a `Combo`, which styles
its own rows. The `.select-hint` class and the note above it stay for the
native ones that remain.

### Rule 5 in `check_identifiers.py` is about scope, not spelling

`contributors={contributors}` inside `SchemaTableReadView`, which never took
`contributors` as a prop. It throws `ReferenceError` the instant the component
renders, React unmounts the tree, and the page goes blank — which is what Ben
reported as "flyout brings up blank screen when clicking on fields or tables in
a schema". It had been there since the schema drill-down shipped; nobody had
clicked a table while the Governance section existed.

Rules 1, 2 and 4 cannot see it: not a setter, not an event handler, not a call.
**And neither can a whole-file name check, because `contributors` IS declared —
in `App`.** The first attempt at this rule compared against the file-wide set
of declared names, found nothing, and produced three false positives from a
`const NODE_W = 200, NODE_H = 70, NODE_EDGE = 12` whose second and third names
`declared_names` was not collecting. Both of those are worth knowing: the fault
is one of **scope**, and the declaration scanner was only ever reading the first
name of a multiple declaration.

Being scope-aware in general needs a real JS parser — the 183-false-positive
problem. But one case is decidable without one: **a component declared at column
zero has no enclosing scope except the module**, so a bare name it forwards must
be its own prop, its own local, or module-level. Nested components — declared
indented, inside another — legitimately close over their parent and are skipped.
That is the whole rule, and it finds exactly the two real bugs with no false
positives.

What it does **not** catch, so do not read a pass as more than it is: a name a
nested component borrows wrongly, a prop forwarded inside a call rather than as
a bare identifier (`options={taskParentOptions(systems, flows)}` is invisible to
it), and anything in a component assigned to a `const`. Those still need the
click-through.

### Task colors: precedence, and what an unset status is not

`taskSignal(task, today)` returns one of five keys and the **order is the whole
design**, so it is written out in the source rather than left to a conditional
chain to imply. `TASK_SIGNALS` carries the key, the label and the fill, and both
the diagram and the legend read it, so the key cannot drift from what it
explains.

Three rules are easy to get wrong:

* **Completed beats every date.** A task finished after its end date is
  finished, not late. Coloring it red teaches people to ignore red.
* **A subtask's dates count, not just the task's own.** This was a bug: Ben set
  a subtask to In progress with an end date of yesterday and the circle stayed
  yellow, because both date rules read only `task.expected_end` and
  `task.expected_start`. A task with subtasks already does not own its
  *status* — `derived_task_status` computes it — and it was inconsistent for
  the dates to work the other way, since the subtask dates are exactly where
  slippage shows up first. Each date is judged against the status that owns it:
  a subtask past its end only counts if that subtask is not completed, and one
  past its start only if that subtask has not begun.
* **An unset status past its start date IS `late_start`.** Ben asked for this,
  and it reverses the call made when the feature was first built. The original
  argument was that "nobody has assessed this" and "somebody said it has not
  started" are different facts — the point of migration 0019 — and only the
  second can be late. That distinction is real and still drawn everywhere a
  status is *reported*: the catalog's dash, the hover card's parentheses, the
  derivation ignoring unset subtasks. It is the wrong distinction for a **date**
  rule, because what the start date tells you does not depend on whether
  anybody filled the field in — the day came and went and nothing says the work
  began. Treating that as nothing to see hides the slippage precisely where
  nobody is paying attention. `taskNotBegun` is the shared predicate, so the
  task and its subtasks cannot disagree about it.

**`active` asks the subtasks as well as the derived status.** `task_rows`
derives the status on read, so a task with one subtask in progress arrives with
`status: 'in_progress'` already — but asking the subtasks directly means the
browser does not depend on the server having got it right, and the two cannot
disagree about a color. A test fixture that omitted the derived status is what
exposed the dependency, which is the useful kind of unrealistic fixture.

**The color is never the only cue.** The five fills cannot be told apart by hue
alone — active yellow and `late_start` orange are 15 degrees apart, which is no
distinction for anyone with a color deficiency — so every state but `open`
draws a mark inside the ring, and `open` draws none because the absence of
information is shown as an absence. `late_start`'s mark is a hollow ring rather
than a dash, because a horizontal bar is what a retired task already draws
across itself.

**The ring does not change color.** It is what delineates the circle against
the eight system fills it may sit on (8.69:1 against the worst), and
recoloring it per status would put that measurement back in play five times
over. The status goes in the **fill**, where the only contrast that has to hold
is against the ring and the mark — at worst 6.54:1. Measured over every fill,
not inferred from the lightest, which is the mistake recorded above for the
selection halo.

**Today is computed locally, not with `toISOString()`.** That is UTC, so west of
Greenwich it reports tomorrow's date for part of every evening, which would turn
a task due today red several hours early. `todayISO()` is the one to use, and it
is recomputed per render because the app is left open overnight.
`exportFilename` still uses `toISOString()` for a filename — the same wart,
one day off in the evening, left alone only because `t_align.js` evals a slice
that `todayISO` is not in.

**No JSX in the geometry region.** `TaskMark` was first written beside
`taskSignal`, where it belongs by subject, and took down all three Node suites
that `eval` slices of that region with `SyntaxError: Unexpected token '<'`. It
lives with the other components now, with a note saying why.

**The legend grows in three steps, and the middle one is the point.** No tasks
in the view: no entry at all. Tasks but nothing color-coded: one gray circle
labeled "Task", which is the 0.7.0 legend. Something color-coded: the
five-state key. Ben's reasoning is that the complexity of five rows should only
arrive once somebody is using statuses or dates — until then the gray circle is
the whole truth about the diagram, and five rows explaining colors that appear
nowhere are noise to read past. `tasksUseSignals` decides it, and asks "is any
circle not gray" rather than "has anyone set a status", because the two
date-driven states color a circle without anyone having touched a status
field and a key that omitted them would leave an orange circle unexplained.

**The legend swatches were all gray, and the cause is already in this file.**
`.legend .task-ring` set `fill: #dfe3e8`, and a stylesheet rule beats a `fill`
attribute on the element — so every status swatch came out gray however it was
drawn. That is the same trap recorded two paragraphs below for the swatch's
*size*, where `width`/`height` attributes lose to `.canvas-container svg`. The
comment was in the file and I walked into it with the color. When a swatch is
meant to vary, the varying property cannot be in the stylesheet.

`tools/tests/t_tasksignal.js` drives every combination the precedence
distinguishes, and reads the fills out of the source rather than hardcoding
them, so it cannot keep passing after somebody changes a color. The two
assertions that encoded the old unset-status rule are left pointing at the new
one, so the reversal reads as deliberate rather than as drift.

### Automated tasks: a blue that replaces gray and nothing else

Ben: "when a task is automated, it should show up as a blue circle instead of
grey — this will allow a user to see in the diagram which tasks are automated
vs manual." (Quoted as he wrote it, which is why "grey" survives the American
English rule here: a quotation is a record of what somebody said, not our
prose.) The question behind it is the one Manual Steps on a data flow
already answers for flows: which of this depends on a person being at their
desk.

`is_automated` is an INTEGER 0/1 column on `task` (migration 0021), not a task
type. Automation cuts across every type — a validation can be automated or run
by hand, and so can a transfer — so folding it into the type would double a
list a SuperAdmin maintains and make the catalog's Type column answer two
questions badly. It defaults to 0, because relabeling existing history as
automated would be a claim nobody made.

**Instead of gray — so it replaces the resting state and competes with
nothing.** `taskSignal` returns `automated` where it would have returned
`open`, and every stage above it wins: a task past its end date is drawn
overdue whether or not a machine runs it, because urgency is what the color is
for and automation is not urgency. The blue therefore appears exactly where
there was nothing to report, which is most circles most of the time, and that
is what makes "which of these need a person" a scan rather than a count.
`TASK_RESTING` names the two resting states once, because three places ask "is
anything being reported here" and a list written out at each would have
drifted the first time a state was added — which adding this one would have
done.

**The contrast that matters is the mark, not the fill.** `#93bde4` is 5.89:1
against the ring, so the triangle inside it passes as text. Against the
resting gray it is **1.53:1**, which is no distinction at all — and that is
deliberate rather than an oversight: automated draws a triangle and *nothing
recorded yet* draws nothing, and a mark against no mark does not depend on
color vision. A darker blue would read as a stage. Measured over every fill,
per the rule in `ACCESSIBILITY.md`, not inferred from the lightest.

**The legend grows in three steps and the automated row is independent of
them.** `tasksUseAutomated` asks whether anything in the view is automated, and
the row appears on that basis whether or not the five-state key is showing —
so a blue circle on screen always has an entry explaining it, and a key never
explains a color that is not there.

**A copy carries the flag; a copy does not carry dependencies.** Whether a
person has to do the work is a fact about the work, so next quarter's copy of a
nightly load is still automated. A dependency is not: the task its predecessor
waited on was the *previous* occurrence of something upstream, so a carried
link would leave March's copy waiting on February's load — already satisfied
before the copy existed, which is worse than no link because it reads as a
checked assumption. Same judgment as the dates.

**Both controls live in `TaskExtras`, rendered by the flyout and the Add
window.** Ben asked for both in both places. The `modal` prop picks the
surrounding markup rather than there being two components: the flyout lays
fields out in a 140px label column (`.edit-field-row`), the Add window in
`.form-group` with the label above the control, and a control that brings the
wrong family with it looks like a bug even though it works — the reused-CSS
lesson met head on instead of walked into. Sharing one component is also what
made the field catalog miss `is_automated`; see the generator section above.

The pair sits **below** both dates rather than between them. Ben asked for the
automated checkbox directly above the dependency one, and the two of them
wedged between Expected Start and Expected End split a pair of dates that
reads as a pair. Below both, the reason the dependency block is here at all
still holds.

**Dependencies are deliberately not drawn on the diagram.** Ben decided this
directly. The circles already say what is blocked and the hover card names
what it is waiting on; lines between tasks would cross the flow arrows they
sit on and make the picture answer two questions at once.

### An end date cannot precede its start date

`check_task_dates` is one function because a task and each of its subtasks ask
the same question, and a rule enforced on create but not on edit is the
asymmetry that only surfaces when somebody tries to fix a typo — the same
reasoning as `check_task_type`. Equal dates are fine: a task that starts and
finishes in a day is ordinary.

Two things about it are load-bearing:

* **The update path merges with the stored row.** An update writes only the keys
  it is sent, so a payload carrying just one of the pair has to be checked
  against the date already on the record — otherwise moving the end date alone
  is never refused. Both directions are tested, including the case that must
  still be *allowed*: moving the start alone when no end date is stored crosses
  nothing, and a check that refused it would be over-eager.
* **The subtask sweep runs before `write_task_children`.** Subtasks are replaced
  wholesale, so a bad pair caught after the `DELETE` would mean a refused save
  had already destroyed the list. `t_tasks.py` asserts the existing subtasks
  survive a refusal.

The date inputs also carry `min`/`max`, which stops the native picker offering
an impossible date. That is a convenience and explicitly not the boundary: it
can be typed past, and it says nothing about a row that predates the rule.
`EditField` and `ModalField` both take the pair now.

#### A test that pins the casing of a sentence turns a wording fix into a failure

0.11.0 changed the subtask refusal from "**A** subtask 2's expected end date
…" to "**Subtask** 2's …", because the first is not English. `t_tasks.py`
asserted `"subtask 2" in str(bad)` — case-sensitively — so the message got
better and the suite went red, in CI, on the release commit.

The check's *intent* was that the refusal names **which** subtask rather than
saying "a subtask somewhere". Capitalization is not part of that fact, and it
became load-bearing only because the subject moved to the start of the
sentence. It compares `.lower()` now.

Two things worth carrying:

- **Assert the fact, not the presentation.** A substring check over a
  user-facing string silently pins every incidental property of that string —
  casing, articles, punctuation — so the next person improving the wording
  gets a failure that points at the feature rather than at the test. This is
  the `t_tasksignal.js` problem in a smaller form; that suite reads its labels
  out of the source for the same reason.
- **The check still has to be able to fail.** Lower-casing a substring test is
  one keystroke from deleting it, so it was checked both ways before being
  believed: the real message passes, and a vague "a subtask has its dates
  reversed" still fails. One success proves nothing about a check — the same
  rule the `offWhen` lookbehind earned.

And the shape of the discovery is now familiar enough to name: **CI found it,
and nothing local could.** The four static checks do not run the suites, the
smoke test exercises the app rather than the test files, and the wording edit
and the suite that depended on it live in different directories. That is the
third time a check running on a machine nobody configured has caught what the
checklist could not — after the un-pinned Babel preset and the
configured-by-hand mail assumption.

### A task's window comes from its subtasks, and is not stored

Ben: entering dates on subtasks and then finding the task itself blank is
confusing. The task's pair **is** the outer window, so where nobody has said
otherwise the subtasks are the best statement of it —
`derived_task_dates(step_rows)` returns the earliest subtask start and the
latest subtask end.

**Nothing is written to the task's columns.** This is resolved on read, exactly
as a derived status is, and the reasoning is the same one that made that
choice right: a value copied into `task.expected_start` is correct at the
moment of the copy and silently wrong the moment a subtask moves. A stored span
would also have to be kept in step by every path that touches a subtask — the
update handler, the copy action, a scenario clone — and whichever one got missed
would leave a task claiming a window that does not contain its own subtasks. The
derived form cannot go stale and needed no migration. `t_tasks.py` replaces a
task's subtasks and asserts the window moves with them, which is the assertion a
stored span would fail.

**Carried as `effective_expected_start` / `effective_expected_end` alongside the
raw columns**, the way `effective_definition` and `effective_title` already work
here. That distinction is what makes the override possible, and it is load-
bearing in a way that is easy to undo:

* The **edit form binds to the raw columns.** `DetailPanel.saveEdit` sends
  `expected_start` on every save whether or not anybody touched it, so a box
  pre-filled with the derived date would be sent straight back and become a
  stored override — a task would stop tracking its subtasks the first time it
  was saved for an unrelated reason. Blank means derived; typing a date
  overrides; clearing it returns to derived. A hint under each box names the
  date it is using and says how to override it, because an empty box with
  invisible behavior is worse than no behavior.
* The **read view, the catalog and its sort keys use the effective value.**
  Sorting on the raw column while displaying the effective one would file a task
  whose dates come from its subtasks among the blanks.
* **Per end, not per pair.** A task may name its own start and leave the finish
  to its subtasks, so `start_from_steps` and `end_from_steps` are separate.
* **A subtask with no date takes no part.** A subtask with no start says nothing
  about when the work begins, and treating a missing date as "now" or "forever"
  are both inventions.

`taskSignal` does not read the effective dates and does not need to: it already
asks the subtasks directly, so the color was right before this existed.

### Dependencies: the start date is what gives them teeth

A task can wait on other tasks (0.8.0, migration 0020). The first spec had the
start date **override** the dependencies; Ben revised it so the start date is
what makes them matter, and the revision is better. The rule in full:

| Start date | Dependencies | State |
|---|---|---|
| set, not yet reached | any | `open` |
| set, passed | all complete | `late_start` |
| set, passed | any unfinished | `blocked` |
| none anywhere | any unfinished | `open` |
| none anywhere | all complete | `late_start` |

The sense of it: **before the date, waiting is what the plan says should be
happening** and there is nothing to report. After it, waiting is the reason
nothing has started, which is worth a color. And with no date at all the
dependencies stand in for one — the moment the last finishes, the work could
have begun.

Four things are load-bearing:

* **`taskDepsComplete` returns false for a task with NO dependencies.**
  "Nothing is holding this up" and "everything that was holding it up is done"
  are different facts, and only the second should start the clock. A truthy
  `every()` over an empty array would have made every dateless task in the
  database report late the moment this shipped.
* **The no-date clause asks whether a start date is SET, not whether one has
  passed.** Asking the latter lets a task with a *future* start date fall
  through to the dependency rule and report late before its own start. Both
  are tested.
* **A dependency's status is the DERIVED one.** `task_rows` resolves it the
  same way it resolves a task's own, so the comparison is against the status
  the dependency would *show*. Resolving it server-side is what keeps
  `taskSignal` a pure function the Node suite can drive.
* **A dependency nobody has assessed is not a finished one**, the same
  asymmetry the subtask derivation keeps.

**Three refusals, never silent drops** (`check_task_dependencies`): a task
cannot depend on itself, on a task in another view — the rule
`check_task_anchor` already applies to parents, for the same leak reasons —
or in a way that closes a loop. The cycle check walks the graph **as it would
be after the save**, which is why the proposed list is passed in rather than
read back from the table; and it follows the whole chain, so A→C→B→A is caught
even though no two of them are paired directly.

**The scenario copy needs a SECOND pass.** A dependency points at another
task, and on the first pass the target may not have been given its scenario id
yet — one pass silently drops every forward reference, which is half the links
depending on id order. `copied_tasks` is tracked separately from `id_map`
because that map also holds the systems and flows copied earlier. A dependency
whose target was not copied is dropped rather than left pointing across the
boundary, mirroring how a task whose parent was not copied is dropped.

**Deleting a task clears rows naming it in EITHER column.** A dangling
`depends_on_task_id` would leave a task waiting forever on something that no
longer exists, and the color rules would read that as unfinished and draw it
blocked with nothing in the panel to fix.

**Only at the task level, deliberately.** Subtasks are an ordered checklist
inside one piece of work; a subtask waiting on a task elsewhere would give the
derived status two masters.

### A state's label is not always the state's own label

`late_start` is reached two ways — a start date that has passed, and no start
date at all with every dependency finished — and Ben asked for the second to
read **"Not started, dependencies completed"** rather than "past its start
date". He is right: a task with no start date cannot be past one, and a label
that contradicts the record is worse than a vague one. Somebody reads "past
its start date", opens the task, finds the field empty, and stops trusting the
circle.

**It is a labeling function, not a sixth signal.** `taskSignalLabel(task,
today)` wraps `taskSignal` and substitutes the wording; the key, the fill and
the mark are unchanged, because it *is* the same state. Adding a signal would
have meant a seventh fill to measure, a seventh legend row and a seventh
branch in the precedence, to say the same thing in different words.

**`taskLateFromDeps` is exact rather than a guess.** `startPassed` requires a
start date to exist, so a `late_start` on a task with no start date anywhere
can only have come from the dateless-dependency clause — nothing else reaches
it. The case that makes it worth a test is a date on a **subtask**: the task's
own column is empty there, so a predicate reading only `task.expected_start`
would hand back the dependency wording for a task that genuinely has a date.

**The legend still says "Not started, past its start date".** The key explains
a color, and both routes to that color are the same color; wording it per
task would mean deciding what a key says based on which tasks happen to be in
view. If that mismatch ever reads wrong, the fix is a longer legend label
covering both, not a second row.

`t_tasksignal.js` drives the boundary from both sides, and greps the hover
card's call site for `taskSignalLabel` — a correct function nobody calls is the
shape of bug this project keeps finding.

One thing the suite cost on the way: it compares against labels read out of the
source with a regex, and the source writes two of them with `\uXXXX` escapes.
Read raw, the label comes back with a literal backslash and four digits, and a
label assertion fails for a reason that has nothing to do with labels. The
reader decodes them now.

### Email: settings in the database, the secret in the environment

Added in 0.9.0, for sharing the tracker with other states: a forgotten
password needed Ben to issue a temporary one by hand, which is the first thing
another department would hit.

**The split is the design, and it is a compromise between two true things.**
`CLAUDE.md` says config is environment variables only, and that is right for a
secret. But in a state agency the person who knows the mail relay is usually
not the person who can redeploy a container, so putting the host and port in
the environment means mail never gets configured at all. So: the host, port,
encryption, username, from address, from name and `app_base_url` are rows in
the existing `preference` table — SuperAdmin-only and audited, which that
table already was, so this needed **no migration for configuration**. The
password or API key comes from the environment and nothing else.

**From a variable or from a file, and the file form is the one that matters
off Render.** `SMTP_PASSWORD` / `RESEND_API_KEY` hold the secret directly;
`SMTP_PASSWORD_FILE` / `RESEND_API_KEY_FILE` hold the *path* of a file holding
it. The second form is not a convenience — it is how both platforms an adopter
is likely to use actually deliver a secret to a container. AWS ECS task
secrets, Azure Key Vault through the CSI driver and Docker secrets all mount
the value as a file, so an app that can only read a variable forces somebody to
copy the credential out of their secret store and paste it into deployment
configuration, which is the precise thing their security team is trying to
prevent. It also buys rotation: `read_secret` reads the file **per send** rather
than caching it, so replacing a mounted secret takes effect with no restart.

Two details in `read_secret` are load-bearing. The value is **stripped**,
because a mounted secret almost always ends in a newline and a trailing
newline in a password is an authentication failure nobody can see by looking.
And a `*_FILE` that is set but unreadable is **an error, not a reason to fall
back** to the plain variable: falling back would mean a deployment whose secret
mount had failed quietly authenticating with whatever stale value was left in
the environment — something broken looking like something working, which is the
one failure shape this file exists to record. `problems()` names the mount
failure distinctly from "no credential found", because the two need different
things done about them.

Why not store the credential too, encrypted? Because it would travel in all 45
retained nightly backups, and the key to decrypt it would have to be an
environment variable — so it would move the secret rather than protect it, and
add a rotation problem. `mailer.describe()` reports `secret_present` and the
*name* of the variable, never the value; `t_email.py` asserts the password
appears in no API response.

**Two transports, and SMTP is the one that matters.** Most agencies run a
relay and will not want an external vendor in the path for a password reset,
and SMTP is what nearly every destination speaks — so one code path covers
nearly everybody. Resend's HTTP API is there for hosts that will not allow an
outbound SMTP connection. `mailer.py` is **standard library only** (`smtplib`,
`urllib`), so adopting this adds no dependency to install, pin or audit.

That SMTP-first choice turned out better than the reasoning that produced it,
because **both cloud-native email services speak plain SMTP**: AWS **SES** has
an SMTP interface with its own credentials, and Azure **Communication Services
Email** authenticates at `smtp.azurecomm.net:587` with STARTTLS, where the
username encodes the ACS resource, Entra application id and tenant, and the
password is an Entra client secret. So an adopter on AWS or Azure uses their
platform's own mail service with no code change at all. An internal agency
relay is usually easier still — `security` `none` with no username, which is
what an IP-allowlisted relay wants.

#### Do not point this at Exchange Online with a username and password

The one destination our SMTP transport does **not** have a future with is
Microsoft 365 direct submission, and it is worth being precise about why, since
it is the first thing a state running M365 will reach for.

Exchange Online began **disabling Basic Authentication for SMTP AUTH by
default in December 2026**, with permanent removal to be announced for the
second half of 2027; an administrator can re-enable it in the interim. This
module authenticates with a password only — there is no XOAUTH2 and no Graph —
so a deployment submitting through `smtp.office365.com` has a relay that stops
working by default almost immediately and permanently not long after.

**That is a deliberate scope limit, not an oversight**, and the reason it is
acceptable is the paragraph above: every destination an adopter *should* be
using already works. The documented position is therefore to steer people to
SES, ACS or an internal relay rather than to build OAuth speculatively. If a
deployment genuinely must submit through Exchange Online, that needs OAuth
support adding first, and **Microsoft Graph `sendMail` is the better target
than XOAUTH2 SMTP** — both are reachable with `urllib` and a client-credentials
token fetch, so neither costs the standard-library-only property.

Scope the worry correctly when reading about this elsewhere: the deprecation
affects **M365 as the relay**. It does not touch SES, ACS, Resend, SendGrid,
Google Workspace or an internal relay.

#### The Resend HTTP path needs a User-Agent, and a 403 is not always auth

Two faults, found when Ben pressed **Send test message** on production with a
correct API key and a verified domain.

**`api.resend.com` is behind Cloudflare, and `urllib`'s default User-Agent is
banned.** `Python-urllib/3.x` trips the Browser Integrity Check, which answers
**403 with Cloudflare error 1010** — "banned your access based on your
browser's signature". The request never reaches Resend, so nothing about the
key, the domain or the payload is involved. `USER_AGENT` is sent now, as an
honest description of this application rather than a browser string:
impersonating Chrome would also work and is the wrong trade, because it makes
our traffic indistinguishable from a scraper to whoever debugs it next and is
a lie that then has to be maintained.

**And our error message blamed the credential.** The handler mapped any 401 or
403 to "Resend rejected the API key", so the one thing that was correct is
what Ben was sent to check. **A 403 from a CDN and a 403 from an API are the
same status code and different problems**, and the status alone cannot tell
them apart — so `_looks_like_edge_block` reads the **body**: Resend answers
with JSON, Cloudflare with an HTML page naming its own numeric code. It wants
both the vendor name and an error number, because Resend's own JSON could
legitimately mention Cloudflare.

The general lesson is the one this file keeps recording from new directions:
**an error message that names a cause confidently is worse than one that does
not, when the cause is wrong.** It does not merely fail to help — it spends
somebody's time proving a correct thing correct. The detail strings here are
read by an administrator who cannot see the code, so a confident wrong
sentence is the whole of what they have.

Worth knowing for the future: **SMTP avoids this path entirely.** Resend
speaks SMTP at `smtp.resend.com` with username `resend` and the API key as the
password, with no CDN in front of it, which is another small argument for the
SMTP-first shape of this module.

**`mailer.send` returns `(ok, detail)` and never raises.** Every caller has to
carry on either way: a reset must answer the browser without revealing whether
the address exists, and the test button needs the real reason to show. The
`detail` strings are written to be read by an administrator, and the SMTP auth
failure deliberately does *not* echo the server's text, because some relays
include the username and that string reaches a browser.

**Nothing logs a message body.** A reset email contains a working token for
somebody's account, so a log line carrying one is a credential at rest in
whatever aggregates the logs. The failure line logs the reason and not the
recipient, for the same reason.

#### The test sink, and why it announces itself

`EMAIL_SINK_PATH` makes every send append JSON to a file and report success.
It exists because the feature suites run against a real server process, so an
in-memory list would be invisible to them, and because **a test suite must
never be able to mail a real person**.

It is also a hole if it is ever set on a real deployment: reset would report
success and deliver nothing. So `Preferences → Email status` shows a row
saying so, and `t_email.py` refuses to run without it rather than risking
real mail.

**It takes two variables, and the app refuses to start on one.** The first
version only warned at startup, and a warning at startup is read once by
whoever deploys and never again — an environment file copied from a test
deployment carries `EMAIL_SINK_PATH` along with everything else, and the
symptom arrives weeks later as users who never received a reset and an
administrator with no reason to doubt the mail settings they can see. So
`EMAIL_SINK_CONFIRM=discard-all-mail` is required as well, `mailer.sink_path()`
returns None without it, and `mailer.sink_refusal()` gives `main()` a sentence
to print before `raise SystemExit(2)`.

The asymmetry is the whole design: **one variable is a mistake and crashes,
two are a decision and work.** A crash on the way up is the cheapest possible
place to find this, because nothing has silently swallowed a message yet.
`sink_refusal` returns the sentence rather than raising so the caller decides
what to do with it and a test can assert the wording without arranging to catch
an exit. `t_email.py` checks both variables itself, because the server's answer
to a missing confirmation is to not start — which from inside a suite is a
connection error, and a connection error names nothing.

#### Four decisions in the reset flow that are security, not polish

* **The link is built from `app_base_url`, never the request's Host header.**
  Reading the header is the standard way reset links get poisoned: an attacker
  sends a forgot-password request for somebody else's address with a Host of
  their choosing, and the victim receives a real token pointing at the
  attacker's server. `auth.reset_link` takes the base URL as an argument so
  there is no header in reach, and `t_email.py` sends a forged `Host` and
  `X-Forwarded-Host` and asserts the link ignores both.
* **The token is in the URL fragment, not the query string.** A fragment is
  never transmitted: the browser strips everything from the `#` onwards before
  sending the request. A query string is not, so `?token=...` is written into
  the access log of every reverse proxy, load balancer and CDN in the path —
  Render's today, an ALB or Application Gateway later — where it sits as a live
  credential in whatever aggregates those logs, readable by anyone with log
  access and kept for however long those logs are kept. Clearing it from the
  address bar with `history.replaceState`, which the browser also does,
  protects browser *history* and does nothing whatever about that. Nothing
  server-side reads it from the URL either way — the page is served for the
  path alone and the browser POSTs the token it found — so this costs nothing.
  `t_email.py` asserts the **absence** of `/reset-password?token=` as well as
  the presence of the `#` form, because a check that only looked for `token=`
  somewhere in the body would still pass if `reset_link` were reverted. The
  browser reads the query string as a fallback so that links issued by an
  earlier build still work; those expire within the hour, so that fallback can
  come out once no live token predates the change.
* **The answer never reveals whether an address exists.** Same status and same
  body for an address with an account, one without, and a deactivated one —
  asserted as equality of the whole response, not as "both succeeded". A
  forgot-password endpoint that distinguishes them is a free list of who works
  at the department, which for a state agency is a phishing target list. It is
  also why a *send failure* is not reported to the caller: "we could not send
  to that address" tells an attacker the address was real.
* **The token is stored as a SHA-256 hash** (migration 0022), so a reader of
  the database or of a backup holds nothing usable. SHA-256 rather than scrypt
  because 32 bytes of `token_urlsafe` has nothing to brute-force — the slow
  hash a password needs would buy nothing and cost a comparison per click.
* **Spending a token kills every other outstanding one for that account**, and
  the reset revokes **every** session with no exception for the one asking —
  unlike change-password, nobody is signed in here, so an unrevoked session
  would be somebody else's.

The rate limit is counted **per account, not per IP**: the thing being
prevented is somebody's inbox being flooded, and an attacker doing that will
not keep the same address. It is 5 an hour rather than 1, because a person
whose first mail was slow must not be stopped. The HTTP answer does not change
when the limit bites — only the mail stops — which `t_email.py` checks against
a **fresh** account, since run against one that has already spent its hour the
burst produces zero messages and "fewer than 8" passes while proving nothing.

#### Both switches, or the link is a trap

`reset_enabled()` requires the `enable_self_service_reset` preference AND a
working transport AND a base URL. The preference is the organization's
decision; the rest is whether that decision can be honored. Offering the link
with mail unconfigured sends somebody to a screen that promises an email and
delivers nothing, and they wait instead of asking an administrator. The
sign-in screen learns this as **one boolean** on `/api/branding/public` — the
host, port and username behind it are nobody's business before sign-in, and
`t_email.py` asserts no `smtp*` or `email_*` key is public.

`password_policy` **is** public now, and that reverses an assertion in
`t_branding.py`. The reset screen is anonymous and has to state the rules a
new password must meet, or somebody types one, is refused, and has to guess.
The rules are not a secret — every signed-in user sees them on the
forced-change screen. The old check is left pointing at the new behavior with
a note, so the reversal reads as deliberate rather than as drift.

#### `/reset-password` 404'd for all of 0.9.0, and nothing could see it

The route was written the obvious way and is wrong:

```python
(r"/(reset-password)", AppStaticFileHandler, {
    "path": str(STATIC_DIR), "default_filename": "index.html"}),
```

The capture group becomes the path `StaticFileHandler` is asked to serve, so it
went looking for `static/reset-password` — and **`default_filename` only
applies to a directory.** Neither a file nor a directory, so 404. Every
emailed reset link in the release landed on an error page.

`AppPageHandler` fixes it by serving a **constant** file: the path in this URL
is not a filename at all, which is why a cleverer route cannot help.
`set_extra_headers` still receives `index.html`, so the never-cache-the-app
rule keeps applying.

**The reason this survived is the lesson.** `t_email.py` exercises
`POST /api/auth/reset-password` — a different thing with a similar name — and
every other check in this project talks to the API. **Nothing loaded a page.**
So the suite proving the link is *built* correctly sat next to a route that
could not *serve* it, and both were green. A person following a real link from
a real message was the first thing to find it, at the end of 0.9.0's smoke
test.

Two guards now exist, and the second is the general one:

* `selftest.py` asks for `/reset-password` and asserts it returns the
  **application** — `text/babel` in the body — not merely that it is not a
  404. It also asserts an unknown `/api/...` path is still a 404, which is the
  property that makes this one explicit route rather than a catch-all.
* The release checklist smoke test has a reset item, with the warning that **no
  email arrives while the sink is active** — that absence being indistinguish-
  able from a broken feature is what made the step worth writing down.

#### `/reset-password` is the one non-root page

A reset link has to point at a path rather than at `/`, so the token is not
sitting in the address bar of the ordinary diagram. `AppStaticFileHandler`
would 404 it — there is no `reset-password.html`, the whole app is one
`index.html` — so there is an explicit route for exactly that path. Not a
catch-all: returning the app for every unknown path would turn a mistyped API
route into a page of HTML instead of an error.

The browser reads the token **once on mount** and immediately clears the query
string with `history.replaceState`, because a token in a URL otherwise lands
in browser history. It stays in React state for the one request that spends it.

#### The harness copied the suites by prefix, so none of them could import

`harness_setup.py` collected the focused suites with `tests.glob("t_*.py")`,
which does not match **`_client.py`** — the shared sign-in helper eleven
suites import. So every one of those died here at import with
`ModuleNotFoundError: No module named '_client'`, and had done since the
conversion that introduced the helper.

**Nothing reported it**, because the suites pass against a real server: the
only way to see it was to run one in the harness, which is the thing the
harness exists for and the thing nobody had done since. It was found at
0.12.0 by trying to run `t_focuscat.py` here rather than waiting for Ben to
run it against Docker.

The glob is `*.py` now. The general shape is the hand-kept list in a
different costume: **selecting files by prefix excludes the helpers those
files need**, and a naming convention is not a dependency list.

#### A field sweep blames every field except the one that broke it

`t_052.py` sends a system's whole payload with a marker in every text field
and checks each one comes back. `SKIP` names the fields that are refused or
coerced rather than stored as typed — controlled lists, foreign keys,
booleans.

`focus_categories` had to join it at 0.12.0, and the failure is worth
recording for its shape rather than its cause. A marker is not a known
category, so the PUT was refused with a 400 — and the suite then reported
**sixteen** free-text fields "not stored", none of which had anything wrong
with them, because the request carrying all of them had never been accepted.
The one field responsible was the only one not in that list.

So: **when a sweep reports most of a set failing, suspect the write rather
than the set.** The preceding check — "a system accepts every field it is
sent" — is what actually said so, and it is one line above.

#### `APP_FILES` in `harness_setup.py` is hand-kept

`mailer.py` was not in it, so the harness server exited on
`ModuleNotFoundError` before binding a port and every suite reported
"connection refused". Annoying, and nothing like the silent failures a stale
*migration* list used to cause — the server does not start at all — which is
why that list is still written out rather than globbed. **Add a new top-level
module to `APP_FILES`.**

### A suite borrows the database — including from the suite before it

`t_fielddefs` asserted "nothing is defined except what the app ships with",
which is the same mistake `t_fieldhide` was fixed for one release earlier, with
one extra turn: it broke not because a person had written a definition, but
because **`t_fieldhide`, run first, leaves one behind on purpose** — it writes a
definition to prove hiding and defining are independent. So the two suites
passed alone and one of them failed whenever both ran.

It now asserts that what the app ships with is present, prints anything else as
a note, and leaves the invariant the original check was reaching for to the rest
of the suite, which writes a definition, reads it back, overrides it, clears it
and checks the field is blank again — a relationship rather than a starting
state.

The rule, stated once more because it has now been broken three ways: **assert
relationships, not a starting state you do not control** — and "you do not
control it" includes the suite that ran before yours.

**And a fourth way: a test account created with a fixed address.** Ben ran
`t_tasks` twice on his local database and got nine failures, every one of them
a permission check. None of them was the fault. The suite did
`POST /api/users` with a fixed email and then signed in with the temporary
password — which works exactly once. On the second run the POST is a 409, the
stored password is whatever the first run changed it to, the login returns 401,
and every later request as that person fails. **A sign-in that never happened
is reported as the feature being broken**, which is the expensive part: the
failures point everywhere except at the cause.

`_client.ensure_account` creates the account **or resets it** — a fresh
temporary password from the SuperAdmin, active, with the right role — and
returns the password the account ends up holding, because a later re-login in
the same suite needs it. `t_tasks`, `t_052` and `t_060` all had this bug and
all three now share the one helper.

**Resetting a password here is not the footgun `_client` exists to prevent.**
That rule is about the account a suite *borrows* to sign in as — a real
person's. These are the suite's own: it creates them, names them for itself,
and nobody else uses them. Ownership is the whole distinction, and it is worth
stating because the two look identical in a diff.

**Some checks cannot be made repeatable by resetting, and need a new address
each run.** "A title given at creation is stored" and "an unlinked account is
offered in the picker" are both about an account nobody has touched, and the
previous run linked it — resetting a password unlinks nothing.
`_client.unique_email` stamps the local part with the clock. The cost is one
spare account per run on a database already full of test debris, which is the
right trade against a check that silently stops meaning anything.

Two things this cost that are worth remembering:

* **The branch only runs on the second run**, so a mistake inside it passes
  every fresh-database test. The first version called `.get` on `/api/users`,
  which returns a bare list — green on run one, `AttributeError` on run two.
* **Verify the claim, not the fix.** The checklist already said "run them in
  any order, and more than once". Fixing `t_tasks` and stopping there would
  have left that sentence false: running the whole set twice found `t_052` and
  `t_060` failing the same way. Run every suite twice before believing it.

#### Put the restore in a `finally`, and stop on a missing precondition

Two more ways `t_email` broke the borrows-the-database rule, both found when Ben
ran it with no `SMTP_PASSWORD` in the container.

**The restore has to be in a `finally`.** It was the last thing in `main()`, so
an exception skipped it — and one did: with mail unconfigured the sink stayed
empty, `token_in(sent[-1])` raised `IndexError`, and the suite exited leaving
this deployment's email preferences set to its own test values. The docstring
claimed it restored them, which made it worse than silence. A suite that
mutates shared state has to put it back **on the way out as well as on the way
through**, so the whole body is wrapped and the restore cannot be skipped by a
crash or by an early return.

**A missing precondition must stop the suite, not fail every check.** Mail
being configured was asserted with an ordinary `ck()` and the suite carried on,
so one absent variable produced nine failures, a traceback, and no indication
which of the ten was the cause. The suites already refuse clearly when the sink
is missing; this now does the same, printing `problems()` and the exact
`docker compose` line. **A precondition checked as an assertion reports the
cause everywhere except where it is** — the most expensive failure shape in
this file, arriving this time through a test rather than through the app.

Worth knowing while you are in there: **a credential is required even when the
sink is active**, because `mailer.send` evaluates `problems()` before it looks
at the sink. That ordering is deliberate — a test environment must not be able
to mask a misconfigured transport — so the fix is a throwaway value, not a
reordering.

### A comment cannot opt out of anything

`AddScenarioModal` needs the systems belonging to whatever you chose to start
from — not the view you are standing in. It said so, in a comment:

```js
// Bypass the view-scoping helper deliberately: this list is about the
// chosen source, not the view the person is standing in.
request('GET', url)
```

**`request` IS the view-scoping helper.** Line one of it is
`url = scopedUrl(url)`, unconditionally, so nothing was bypassed and the bug
the comment describes fixing was still there. Creating a scenario from inside
another one went on offering the open scenario's systems — which is what Ben
reported, a release after it was supposedly fixed.

Two shapes, and the second is the one worth remembering:

* **"Current Architecture"** asked for `/api/systems` and got
  `?scenario=<open>`.
* **Naming a source** asked for `?scenario=5` and got
  `?scenario=5&scenario=<open>`. A **duplicated query parameter**, and
  Tornado's `get_argument` returns the LAST value — so the URL plainly
  contained the right answer and the server plainly read the wrong one. That is
  a worse failure than an outright error, because every part of it looks
  correct in isolation: the caller built the URL it meant, the helper added
  what it always adds, and the server read a parameter that was really there.

Both closed, and it takes both:

* **`request` accepts `{ unscoped: true }`** — an actual flag the function
  honors, rather than a claim about what the call does. This is the whole
  lesson: **a bypass has to be executable.** A comment asserting one is just a
  comment agreeing with you.
* **`scopedUrl` refuses to append a parameter the URL already carries.** A URL
  that names a scenario was built by a caller who meant it.

`tools/tests/t_scopedurl.js` covers both, and is in `SUITES`. It extracts
`scopedUrl` from `index.html` and passes its module-level globals in as
function parameters, because `let` does not escape an `eval` — and it **greps
the call site** for `{ unscoped: true }`, because a correct `scopedUrl` is not
enough on its own: the live branch has no parameter to protect, so only the
explicit opt-out saves it. Reverting either half fails the suite, which was
checked by reverting them.

### Panels that report derived state need telling when it changes

`EmailStatus` reports whether mail is ready to send and fetched once on mount,
so saving the settings directly above it left the panel describing the state
the page loaded with — **Send test** greyed out over a configuration that was
complete, and no way forward but a browser reload. Ben hit it twice while
setting up 0.9.0, and the second time spent a round checking a credential that
was already correct.

`PreferencesScreen` now bumps a `savedTick` on every successful save and
passes it as `reloadKey`, which `EmailStatus` includes in its effect's
dependencies. The general shape: **a panel whose job is to report readiness
has to notice the thing that changes readiness.** Worth checking the next time
a screen computes a verdict from values edited elsewhere on the same page.

### `selftest.py` accepts a bare port

`python3 selftest.py 8900` used to die inside urllib with
`ValueError: unknown url type: '8900/api/systems'`, which names neither the
argument nor the fix. The feature suites in `tools/tests` take a port
positionally and always have, so a bare port is the obvious thing to type.
A numeric positional is now expanded to `http://localhost:<port>`. The
checklist passes a whole URL and did not hit this.

### Two-factor authentication: nothing secret is stored

0.10.0. The design notes live in migration `0023_two_factor.py`, which is the
right place for them — the schema is the design. Four things are worth having
here as well, because they are easy to undo from outside that file.

**The TOTP secret is derived, not stored.**
`HMAC-SHA256(TWOFA_SECRET_KEY, b"totp" || user_id || salt)[:20]`, with the salt
in the clear in `app_user.totp_salt`. A symmetric secret cannot be hashed the
way a password is — the server needs the same value the phone holds — so the
choice was between encrypting a column and deriving the value. Encrypting means
either a large compiled dependency or a cipher composed by hand out of HMAC,
and it still leaves a ciphertext in all 45 nightly backups. Deriving leaves
nothing: a stolen database contains no secret, not even an encrypted one. The
cost is that `TWOFA_SECRET_KEY` must exist wherever the app runs and **losing
or changing it voids every enrollment**, which `.env.example` and `INSTALL.md`
both say.

**A challenge is not a session.** A correct password buys one of three things:
a session, a session flagged `must_enroll_2fa`, or a challenge — and a
challenge grants nothing at all. `prepare()` gates every handler on the
enrollment flag, which is why the preferences PUT needs the guard described
below.

**`require_2fa` can lock out the person who enables it.** Turning it on makes
every account pending-enrollment, and `prepare()` refuses Preferences to a
pending account — so with no working factor nobody can turn it back off. The
PUT therefore refuses the change unless a factor could work. Worth remembering
whenever a preference changes what `prepare()` allows: **a setting that gates
the screen it is set from needs a way back.**

**One builder for the user payload.** `load_session` and `issue_session` each
built it, and only the first carried `must_enroll_2fa` — so forced enrollment
appeared on a page refresh and not on the sign-in immediately before it. Both
go through `public_user(conn, row)` now. The general shape is the hand-kept-list
problem that `check_payloads.py` exists for, in a place that check cannot see.

#### A 401 means something different inside a challenge

`request()` in `index.html` calls `onAuthLost()` on **any** 401, which tears the
app down to the sign-in screen. The challenge screen is not signed in, so a
wrong code answered with a 401 would have destroyed the screen that was about
to accept the right one. `/api/auth/2fa/verify` and `/resend` therefore answer
**400 with `restart: true`** when the challenge itself is gone, and the screen
sends the person back to sign-in with a sentence saying why. A status code is
part of a contract with the client, not just a description of what happened.

#### Shipping it broke every way of signing in to a test

The worst thing 0.10.0 did was invisible from inside the application, and it
was this: **a correct password stopped returning a session.** An enrolled
account gets a challenge — no `csrf_token`, no cookie — and nothing in
`tools/tests` or `selftest.py` knew that. So the moment Ben enrolled his own
account, every suite that borrows it reported *"Could not sign in. Check the
email and password"*, and `selftest.py` died with `KeyError: 'user'` at
`me = body["user"]`. Both messages point at the credentials, which were
correct, and neither mentions two-factor authentication.

It is the same shape as the stale `tools/tests/README.md` and the un-pinned
Babel preset: **a change can break the tooling that tests it without breaking
the thing itself**, and the tooling is where nobody is looking. It is worse
here because the feature arrives on *one account at a time* — it would have
waited until Ben, or an adopter, happened to enroll, and then looked like the
suites rotting rather than like a consequence of the release.

`_client.finish_challenge` handles it in one place for the suites, and
`Client.login` in `selftest.py` does the same for that script. Four details:

- **The code comes from `--code`, `TEST_2FA_CODE` / `SELFTEST_2FA_CODE`, or a
  prompt.** The prompt is the ordinary path, like the password; the variable
  exists for the harness, which has no terminal.
- **A recovery code is accepted at the same prompt**, because the reason
  somebody is typing there may be that the phone is not to hand — and the
  prompt says it will be spent, since it will.
- **`remember` is never sent.** A test has no business acquiring a
  trusted-device cookie; whatever reused that jar would silently skip the
  factor it was meant to exercise.
- **`--code` is a flag in `_client._args`, which is strict about unknown
  options on purpose.** A mistyped `--emial` would otherwise fall through to a
  prompt and read as the suite asking a fair question. That strictness is also
  why `t_2fa.py` takes `TWOFA_GATE` as an environment variable rather than a
  flag: `_args` runs at import time, from `base_url()`, so there is no moment
  at which a suite could register one of its own.

`t_2fa.py` covers the flow itself, 87 checks, run twice to prove it repeats.
Three things it found that were assumptions rather than bugs, and one that was
a bug in the suite:

- **With emailed codes allowed, an account with no authenticator is challenged
  by email rather than told to enroll.** Correct — whether email works is a
  fact about the deployment, not the person — and ten assertions written on the
  opposite belief failed at once. The behavior now has a check of its own, and
  the email section turns `allow_email_2fa` back off before the next section,
  because a section that leaves a deployment-wide switch flipped makes the
  next one test something else.
- **`require_2fa` is deployment-wide, so the suite refuses to touch it unless
  the borrowed account is already enrolled.** Turning it on puts *every*
  account into pending-enrollment, including the one the suite signed in with
  — which would then be refused Preferences, so the restore could not run and
  the suite would leave the requirement switched on. It is also the one thing
  a suite must never do: change how a real person signs in to their own app.
  Hence `TWOFA_GATE=yes` **and** an enrolled borrowed account, or the section
  skips and says which.
- **`mailer.problems()` refuses a password with no username**, which is one of
  several reasons the emailed-code section needs a transport that could really
  send — see the next section, which is how CI found it.
- **The restore in the `finally` crashed inside the thing written to stop a
  crash.** It read the preferences GET as a list of rows and died with
  `TypeError: string indices must be integers` when that GET answered with an
  error object instead — so no summary printed at all. It is shape-checked
  now, and a restore it cannot *verify* says so rather than reporting success.

#### And CI went red on the release commit, for a configured-by-hand assumption

`t_2fa.py`'s emailed-code section flipped `allow_email_2fa` and expected a
message in the sink. **`email_2fa_allowed` requires two things**, not one: the
preference *and* a transport that could actually send — the same both-switches
rule as the forgot-password link, and for a sharper reason, since somebody
waiting for a code that was never sent is stranded *mid-sign-in* having already
given a correct password. So with no mail configured the server answers
`Codes by email are not enabled here.` and lists no email method.

It passed everywhere it was developed, because mail **had** been configured by
hand in both places — Ben's local app and the harness, set up while testing
0.9.0's email work. CI builds a database from nothing, so the preferences are
at their defaults, and six checks failed on the release commit and again on the
one after it. Precisely the borrows-the-database rule arriving from a direction
nobody had listed: **the state a suite depends on can be something a person
configured months ago and forgot was not a default.**

The suite now **arranges what it needs**: it asks `/api/email/test` whether the
transport is ready, writes the mail preferences if not, asks again, and skips
the section with the reason printed if it still cannot send — which is the case
when `SMTP_PASSWORD` is absent, since a credential comes from the environment
by design and no suite can supply it. The mail keys joined the `restore` dict
in the `finally`, listed whether or not they were touched so the restore is one
shape.

Two things worth keeping in mind here:

- **The host is never dialed**, so `localhost.invalid` is the honest value:
  `mailer.send` checks the sink before opening a socket. A real-looking host
  would suggest the suite talks to something.
- **CI is where this had to be found**, and that is the second time the same
  property has paid off: the un-pinned Babel preset was the first. A check that
  runs on a machine nobody has configured is the only thing that can see an
  assumption about a configured machine.

**The `v0.10.0` tag stays red, deliberately.** The fix lands after it, so that
tag's CI run still shows the failure. Ben's call, and the reasoning: the
application code at that tag is exactly what is running in production, and
moving a published tag is worse than a red check on one. Do not mention it in a
later release's notes either — it is a fact about one CI run, not about the
software.

#### A QR code can render perfectly and not scan

Both faults that caused this were in how the image was *sized*, and neither is
visible to any check in this project — the only test is a phone.

- **Nothing may size the QR in CSS.** segno emits an `<svg>` with
  `width`/`height` attributes and **no `viewBox`**, and an SVG with no viewBox
  has no notion of how to scale its contents: a smaller CSS box **crops** the
  drawing rather than shrinking it. `.qr-box svg` was pinned to 180px against a
  version 9 symbol (53 modules, 285px as drawn), so about a third was clipped
  off the right and bottom. It still looked like a QR code, because the part
  that survived was one. The size comes from segno's `scale` in `app.py`; the
  CSS rule carries a comment saying so, because tidying it is how this comes
  back.
- **`border=4`, the quiet zone the spec requires.** It was 2. Halving the
  margin is the other way to produce a code that renders and does not scan.

And the 500 that preceded it: `qr_svg` wrapped only `import segno` in its
`try` while its own docstring promised enrollment would degrade to the manual
key, and it used `io.StringIO` where segno's SVG writer emits **bytes**. That
line had never executed — the assistant's sandbox has no `segno`, so every test
took the not-installed path, and Ben's container was the first place the real
call ran. Two lessons, both already in this file from other directions: **a
guard has to cover the thing that actually breaks**, and a dependency the
sandbox lacks means the success path is the one nobody has run.

#### A 401 is only a lost session if there was a session

Signing in with the wrong password answered **"Your session has ended."** —
about the one thing that was not the problem. `request()` called `onAuthLost()`
on any 401 and threw that sentence in place of the server's own, so the sign-in
screen reported a session that had never existed.

The fix is one clause, and the shape of it is the point: **a 401 means a
session ended only if we believed we had one**, which is `session.csrf` being
set. It is cleared the moment a session is lost and set when one is issued, so
the anonymous screens — sign-in, forgot password, reset, the two-factor
challenge — fall through to the server's message, which is the useful one. The
alternative was a list of anonymous endpoints, which is the hand-kept list
tracking another hand-kept list that `check_payloads.py` exists for.

#### Two places held "which view am I in", and only one of them reset

Ben: switching logins in the same browser showed the previous person's
scenario on the diagram while the picker read **Current Architecture**.

`viewScenario` is module-level — deliberately, so ~40 API calls do not each
have to know about scoping — while the app shell holds `scenarioId` in React
state, and `switchView` is the only thing that keeps the pair in step. Signing
out unmounted the shell and left the module-level value where it was, so the
next person's shell mounted with `scenarioId` null, correctly reading Current
Architecture, while every fetch was still scoped to somebody else's scenario.

`resetViewScope()` puts both back, and **where it is called is the part that
was got wrong first.** It went into `loadSession`, which looked like "a session
is starting" and is also what Preferences and the profile window call after a
save (`onSettingsChanged` *is* `loadSession`) — so it dropped somebody out of
the scenario they were working in the moment they saved their own name. The
same bug, pointing the other way, introduced by the fix for it. It belongs at
the session boundary and nowhere else: first load, sign-out, and a session lost
underneath us.

#### A toggle that reads On while the feature is inert

`enable_self_service_reset` is one of three things `reset_enabled` requires —
the others are a working transport and a public address — so Ben switched it
on, saw no **Forgot your password?** link, and had nothing on the screen to
tell him which of the three was missing. The answer was the credential, and a
Preferences screen that shows a switch set to On is a confident wrong sentence
about the state of the application.

`Preferences → Email status` now has a **Forgot-password link** row carrying
the computed answer *and* its parts, so the screen never re-derives the rule
and disagrees with the server about it. This is the 0.9.0 lesson one level up:
**a panel that reports readiness has to report the thing that decides it** —
and the thing that decides it here was a setting on the same screen.

#### Avatars: the logo's rules, minus the public endpoint

A profile picture (0.10.0, migration 0024) reuses `inspect_image`, so it is
identified by its **magic bytes** and SVG stays refused for the reason in
reminder 7. Four columns on `app_user` rather than a table, because there is
one per account, it is replaced rather than versioned, and it dies with the
account. Caps are 256 KB and 1500px — lower than the logo's, because it is
drawn about 28px across.

Three things worth keeping:

- **The endpoint requires a session, unlike the logo's.** The logo is a brand
  mark on a page that is unauthenticated by definition; an avatar is a
  photograph of a member of staff, and serving those anonymously is a
  directory of faces at a state agency.
- **`load_session` selects `avatar_etag` and not `avatar_data`.** That query
  runs on every request; reading a quarter of a megabyte of image to answer
  "who is signed in" would be a cost paid on every API call.
- **The digest is in the image's URL, not only in its ETag header.** Replacing
  the picture changes the URL, so a browser holding the old one by address
  never has to be asked.

**The person chooses which square is kept, because `object-fit: cover` does
not.** The first version downscaled the whole image and let CSS crop it to the
middle, so a photo that was not already square silently lost whatever fell
outside the center. Ben: "websites I've used generally let you resize the
picture (and move it left/right/up/down) with a circle showing the area that
will remain in the display and the rest of the picture behind it a slightly
faded version." `AvatarCropModal` does that — a 300px stage, a circular window
with the rest dimmed, a size slider and drag to reposition.

Four things about it are load-bearing:

- **The stored image is the SQUARE, not the circle.** Every place an avatar is
  drawn rounds it with `border-radius`, so storing a circle would mean
  inventing a background color for the corners and baking it in. The circle is
  a preview of what will be visible; the square around it is what is saved.
- **The arithmetic is module-level, not inside the component**, so
  `t_avatarcrop.js` can drive it in Node — the same rule the alignment and
  task-circle geometry follow, for the same reason: arithmetic inside a
  component is arithmetic nobody can check until Ben clicks on it. **No JSX in
  that region**, or the suite's `eval` dies on a tag, which already happened
  once to `TaskMark`.
- **The clamp is what prevents a transparent wedge.** `cropClamp` keeps the
  image covering the whole stage at every zoom, and `cropSourceRect` states
  the same property in the units `drawImage` takes. Both are checked, swept
  over many sizes and zooms, because an off-by-one that only shows on a
  portrait image at high zoom would pass a single example — and the symptom is
  a stored avatar with a transparent corner, baked in.
- **Zoom is about the middle of the stage**, not the image's top-left, or the
  picture lurches out from under the circle on every slider movement and
  repositioning becomes a fight. The suite asserts the point under the circle
  does not move, and that zooming in and back out returns the original
  position.
- **`CROP_STAGE` and the stylesheet are checked against each other.** The
  stage size lives in both, and if they disagree the circle frames a different
  square from the one that gets saved — which looks like the crop being
  slightly wrong rather than like two numbers out of step.

**`shrinkImage` is still the guard behind it.** It decodes with
`createImageBitmap`, draws onto a canvas at 512px on the long side and uploads
that. The cropper already hands back a 512px square, but if its canvas failed
it hands back the **original** file, which may be several megabytes — so this
is what keeps that fallback inside the server's caps rather than refused.
Three things about it are load-bearing:

- **Every failure path returns the original file.** No `createImageBitmap`, a
  decode failure, a canvas the browser will not read back, a re-encode that
  came out larger — all of them send what the person chose and let the server
  judge it. The caps were doubled to 512 KB and 3000px at the same time, and
  the comment at those constants says they are the refusal rather than the
  resize, because the one thing not to conclude from a browser that shrinks
  images is that the server can trust what it is sent.
- **`imageOrientation: 'from-image'`**, with a retry without the option for
  browsers that reject it rather than ignoring it. Canvas does not apply the
  EXIF orientation tag that an `<img>` honors, so without this a photo taken
  in portrait on a phone is stored on its side.
- **PNG stays PNG and JPEG stays JPEG.** The server identifies the file from
  its magic bytes, so re-encoding to a different type would make the content
  type and the content disagree for a reason we introduced.

**A contributor's picture is its linked account's picture**, resolved in
`linked_accounts` — the one place a contributor learns anything about its
account, which is what keeps the two from disagreeing, exactly as the title
already does. The payload carries `account_user_id` and `avatar_etag`
**together or not at all**: an id with no digest would have the browser request
an image that is a 404, and a digest with no id gives it nowhere to ask.

**The users list names its columns.** It was `SELECT u.*`, which the moment an
avatar column existed meant reading `avatar_data` for every account to draw a
26px circle — up to half a megabyte each, none of it sent, because
`user_row_public` is a whitelist. `USER_LIST_COLUMNS` is derived from that
whitelist rather than written out again, so the two cannot drift.

`t_avatar.py` covers all of it, including that a refused upload leaves the
existing picture alone — a rejected upload that wipes what was there is worse
than one that simply fails — and that both lists carry the digest and no
bytes.

#### Python processes `\uXXXX` even inside a raw string

A raw string does not protect a unicode escape: typing `r"` then a
backslash, `u2014`, `"` gives you one em dash, not six characters. Some of
`help_articles.py`'s dashes are written as backslash-`u2014` escapes in the
source, so a script editing one of those has to **double the backslash** to
match it; the `r` prefix does not help, which cost two failed edits before it
was measured rather than assumed.

**And the file mixes both forms, which this note used to deny.** It said the
file stores its dashes as escapes, full stop. Measured at 0.12.0: **90
literal em dashes and 6 literal arrows against 31 escapes**, and that was
already true before the release. So the note described a minority of the file
as if it were the rule — and it cost exactly the failure it was written to
prevent, twice in one session: a doubled-backslash match failed on a literal
dash, and the literal-dash retry failed on the next paragraph, which was an
escape.

So: **check the bytes at the spot you are editing** rather than trusting
either this note or the last edit you made. `grep -n` the surrounding words
and look at what comes back. The two forms are identical once Python has read
the file, which is why nothing downstream notices and why the mixture
survived this long. Normalizing the 31 escapes to literals would end it for
good and is a reasonable thing to do in a quiet release; it was not done here
because it touches text nobody was otherwise reviewing.

The general shape is one this file keeps meeting from new directions: **a note
that generalizes from part of a file is worse than no note**, because it is
believed. Measure the claim before writing it down, including in a note about
measuring claims.

And this paragraph lost its own escapes the first time it was written,
which is why it is now spelled out in words: the edit that recorded the
lesson was interpreted by the very rule it describes, leaving a sentence
claiming that an em dash is an em dash. **A note about escaping has to
survive being written down.**

And `tools/harness_setup.py` **ignores its argument** — it always builds at
`/tmp/h2` on port 8900. Passing a different path silently gets you the same
harness.

### The first adopter found a documentation contradiction, not a bug

Another state installed from the public repository (November 2026) and reported
this: the README says to create a `.env` with the administrator email and
password, `INSTALL.md` said to just run `docker compose up`, and following them
in that order produced a **failed first login**.

Nothing in the code was wrong. `BOOTSTRAP_SUPERADMIN_EMAIL` acts **only while
the database holds no accounts at all** — which `INSTALL.md`'s variable table
did say, three sections below the quick start nobody reads past. Start once
without it, `admin@example.gov` is created, and setting your own address
afterward is a no-op with **nothing on screen or in the log** to say so. The
symptom is a correct password being refused.

Both documents now give the same first-run path, say "decide before the first
start" where somebody is standing when it matters, and point at the recovery.
Two general lessons:

- **Two documents describing the same first five minutes will drift**, and the
  reader meets the contradiction before they can tell which one is current.
  Reminder 4 exists for staleness; this is a different failure — both files were
  *accurate*, and following them in sequence still failed. When two documents
  cover one procedure, one of them has to be the procedure and the other has to
  defer to it.
- **A setting that silently stops applying needs to say so at the moment it
  stops.** The bootstrap no-op is the quietest failure in this project: it looks
  exactly like a mistyped password. Worth revisiting if it ever costs anybody
  else an evening — a line in the startup log saying "accounts already exist, so
  BOOTSTRAP_SUPERADMIN_EMAIL was ignored" would have ended it in one restart.

`INSTALL.md` also gained **Loading real schema metadata**, which is the other
thing they asked about, and the point in it that is not obvious from the UI:
the **entire uploaded `.sql` is stored** in `schema_snapshot.source_sql` so an
import can be reverted, and nothing ever displays it back — so a dump carrying
`INSERT` statements would put real data into the database and into all 45
retained backups, invisibly. Say "schema-only script" out loud to anybody
starting an import.

### Nothing in this project can see a broken CSS rule

All four static checks pass on a stylesheet with garbage in the middle of it.
`check_jsx.py` reads JSX structure, `check_identifiers.py` reads names,
`check_payloads.py` reads the API contract, and the catalog generator reads
field components. **None of them parses CSS**, and neither does the Babel
compile in `check_jsx.sh` — the stylesheet is a `<style>` block, not script.

Found during the accessibility work, by making the mistake this file already
records in another language. The note explaining a new rule was written as
prose starting immediately after the previous comment's closing `*/`:

```css
   class carries the spacing of the place it was written for. */
   And `display: flex` has to be restated here, …
.login-box label.check-inline { display: flex; gap: 10px; }
```

Everything from `And` on is not a comment. The parser discards until it can
recover, and what it discarded included the rule underneath. Four checks
green, the page unchanged, and the only evidence was reading
`getComputedStyle` out of the running browser: `display: block, gap: 6px`,
the old behavior.

**So: a CSS change is verified by measuring the rendered result, never by the
checks passing.** The same applies to the lesson's twin, already recorded for
Python under "Python processes `\uXXXX` even inside a raw string" — a comment
written about an edit can be destroyed by the syntax it is describing.

### A control must not be `disabled` by the press that activated it

`disabled={busy}` on the button you just pressed is the obvious way to stop a
second submit, and it destroys focus: a disabled element cannot hold focus, so
the browser drops it to `<body>`. A screen reader announces that jump with a
sound and abandons whatever it was reading — which, on a form, is the
`role="alert"` the press was about to produce. Ben heard exactly that running
VoiceOver on a failed sign-in: `"In-"`, a bell, then silence. The live regions
added for WCAG 4.1.3 are what made a long-standing defect audible.

So `offWhen(busy, handler)` is spread into the element instead. It sets
`aria-disabled`, which announces the control as unavailable and leaves it
focusable, and **the guarded handler is what actually stops the second press —
the attribute does not.** For a `type="submit"` button the guard has to be in
the submit handler as well, because `aria-disabled` does not stop a form
submitting; all six of those carry `if (busy) return;` after
`ev.preventDefault()`.

Three things to keep right:

- **Only the press-caused half moves.** A control that was *already*
  unavailable before the press — Sign In with an empty password, the last page
  of a list, a field locked by the system — keeps plain `disabled`, because
  nothing is focused on it at the moment it changes and `disabled` is the
  stronger guarantee. Where a condition was both, `disabled={busy || !code}`
  became `disabled={!code}` plus the `aria-disabled`.
- **Three controls deliberately still use `disabled`**: the field-hide checkbox
  in Preferences and the two scenario `<select>`s. They are controlled React
  inputs, so a guarded `onChange` that ignores a change can leave the DOM
  showing a value the state does not hold — a worse failure than the one being
  fixed, and none of the three has a live region attached.
- **`.btn` had no `:disabled` styling at all** before this, so a button
  mid-save looked entirely pressable and only its label said otherwise. Both
  forms are styled together now, so which one a call site uses never changes
  how it looks.

The count is worth recording because the first grep got it wrong: searching for
the bare `disabled={busy}` found 26 and missed nine written
`disabled={busy || !code}`, which have the same defect whenever the busy half
is what changes. **Thirty-five controls, not 26.**

Verified by measurement rather than reasoning — a 25ms poll on
`document.activeElement` through a failed sign-in, before and after:

    before:  INPUT#login-password  ->  BODY             (and stays there)
    after:   INPUT#login-password  ->  BUTTON "Sign In" (and stays there)

and, on a save slowed to 900ms, two further presses during the flight produced
no second request.

#### The lookbehind that made a new check match only its own definition

Converting those call sites moved 32 handler names out of `onClick={handler}`
and into argument position, where **rule 2 of `check_identifiers.py` could no
longer see them** — and neither could rule 4, which reads only the name in
front of a parenthesis, and that name is now `offWhen`. A mechanical edit had
silently removed the only check on a third of the file's handlers. Rule 2c
closes it, reading both names `offWhen` is handed.

It was written with the same `(?<![.\w$])` lookbehind the other rules use to
skip method calls, and **every call site reads `{...offWhen(`** — so the
character in front of the name is the last dot of the spread, and the rule
matched exactly one thing in the whole file: its own definition. It reported OK
on a deliberately broken call site.

Two lessons, the second more general than the first. A spread changes what
precedes an identifier, so a lookbehind tuned for `obj.method(` is wrong for
it. And **a new check must be proved to fail**: this one was green against
real code and green against a planted fault, and only breaking a call site on
purpose told the two apart. One success proves nothing about a check.

### A label that looks attached is not a label

Four places had a visible caption sitting beside or above a control and naming
nothing programmatically — a `<label>` with no `htmlFor`, or text in a separate
`<div>`. The control announces as a bare "edit text" or "pop up button", and the
screen *looks* correctly labeled, which is why this survived every automated
check and every look at the page: Preferences had the best heading structure in
the application and the worst labeling at the same time.

Every one of the 40 controls was in a window **written by hand**. `ModalField`,
`ReqField` and `Combo` had been doing it correctly since they were built, so the
three Add windows were already fine — and the Add **User** and Add **Release**
windows, which predate those components and never adopted them, were not. That
is the pattern to expect: the fault tracks whether a surface went through the
shared component, not which release it shipped in.

Three rules for new work:

- **`htmlFor` plus an id, or `aria-label`.** A placeholder is not a name: it
  disappears the moment anything is typed, and `aria-label` on an input with a
  visible caption beside it is worse than `htmlFor`, because the two can then
  say different things.
- **A caption over a GROUP of controls is not a label** — the export dialog's
  "Format" over four radios, a file name stated in the resource editor. A
  `<label>` with no `for` and no control inside it is read as plain text, so the
  radio group had no name at all. Use `.group-label` with `role="group"` and
  `aria-labelledby`, which is what those two do now; `.group-label` shares the
  `.form-group label` rule so the look cannot drift.
- **The sentence under a setting is `aria-describedby`.** Reminder 3 makes that
  description the one place a setting's reasoning lives on screen, so leaving it
  unassociated means the person who most needs it is the one who has to go
  looking for it.

#### A name can be wrong without being missing, and the sweep above looked only for missing

The sentence two paragraphs up — *the three Add windows were already fine* — was
true of the question that sweep asked and false of the windows. The sweep
computed every control's accessible name and reported the ones that came back
empty. Six came back **populated and wrong**: `Descriptioni`,
`Data Classificationi`, `Notesi`, `Manual Stepsi`, `Data Stewardi`,
`Expected endi`, found during 0.11.0's own smoke test, after the release that
claimed to have fixed labeling.

The cause is one character of markup. `FieldInfo` — the definition marker, a
`span.tip-mark` with `role="img"`, `tabIndex={0}` and its own `aria-label` —
was rendered *inside* the `<label>`:

```jsx
<label htmlFor={id}>{label}<FieldInfo label={cleanLabel(label)} /></label>
```

Anything inside a `<label>` is part of the accessible name of the control that
label names. So the marker's own content joined the name of the field beside
it, and a screen reader announced "Description i" — or, walking the marker's
`aria-label` instead, "Description What "Description" means".

Three things make it worth its own entry:

- **It is invisible on screen by construction.** The marker is *supposed* to sit
  beside the label; it looks exactly right, which is why it survived the
  evaluation, the roadmap and five releases.
- **`aria-hidden` is the obvious fix and is wrong.** The marker is focusable, and
  a focusable `aria-hidden` element is a worse defect than the one being fixed.
  The marker moved **out of the label** instead, into a `.field-label-row` flex
  wrapper that carries the label's own bottom margin — so the gap above the
  input is still 4px, measured, with and without a marker.
- **It only appears where a field has a definition**, so which controls are
  affected depends on what an installation has defined. A fresh database shows
  fewer than Ben's. A check that samples one deployment will under-report it.

The general rule, and it is the third time this file has recorded a version of
it: **ask whether the name is RIGHT, not whether it exists.** An empty name and
a polluted one fail the same criterion, and only one of them is what a sweep
for `(none)` finds. The dialog that named itself "Add System Close" was the same
fault in a different element; this is what it looks like when the extra content
is two characters long instead of five.

**Measure, do not read.** The source made several clean surfaces look suspect —
a bare `<label>` whose control turned out to carry `ariaLabel` a few lines
down — and hid two of the four real ones. Computing the accessible name of
every control on every screen and in every window found 40 where the roadmap,
written from the source, had predicted 29. The probe is five lines: walk
`aria-labelledby`, `aria-label`, `label[for]`, a wrapping `<label>`, `title`,
and report what is left.

### A live region set to the text it already holds says nothing

`LiveRegion` is one polite `.sr-only` region mounted for the life of the app
shell, and `announce(text)` is a plain function anything can call. It exists for
a change a sighted person sees and a screen reader user does not — the catalog
table silently reordering under a sort, which Ben's VoiceOver run found.

Three properties, each of which was a bug in some earlier shape of this:

- **It clears before it sets.** Writing the same string twice changes nothing in
  the DOM, so nothing is announced the second time: sorting by Name, then ID,
  then Name again would have gone quiet on the third press. The brief delay
  between the two is what stops React batching them into one render that the
  DOM only ever sees the final value of. Verified with a MutationObserver, which
  is the only way to see the empty string that makes it work.
- **It is mounted once and never keyed or conditionally rendered.** A live
  region has to exist *before* its content changes, so one that appears
  together with its first message announces nothing at all.
- **It is not the notification banner.** That is also a live region, and a
  toast on every sort would be visual noise for everybody in order to fix
  something for one person.

`useSort.toggle(key, label)` computes the next sort once and both stores and
announces it, so the words and the table cannot disagree — announcing inside
the state updater would be a side effect in a reducer, which React is free to
run twice. The label comes from the caller because only the header knows it.

### Opening a record moves focus to the panel heading

Which answers two things at once: the heading is read, so a screen reader user
learns which record opened, and the next Tab starts inside the panel rather than
wherever they were standing. The panel is a `role="region"` named by that
heading. Closing it returns focus to whatever opened it.

Four details, three of which only measurement found:

- **The effect must watch the panel being OPEN, not just the record changing.**
  Selecting a record sets its identity immediately and *fetches* it, so at the
  moment the identity changes there is no heading in the document yet — the ref
  is null, nothing is focused, and the result is indistinguishable from having
  written no code. The heading arrives a render later.
- **Switching between reading and editing counts as a focus move**, because
  pressing Edit *replaces* that button with Save and Cancel: the control just
  pressed leaves the document, and a focused element that is removed takes focus
  to `<body>` with it. That is the `offWhen` defect from a third direction, and
  `aria-disabled` cannot help — only moving focus somewhere deliberate can. The
  mode is therefore part of the key, and the heading reading "Edit: <record>" is
  the announcement of the mode change as well.
- **Everything else must NOT move focus.** Typing in a field, a refresh, a save
  of something else — a key of record-plus-mode is what distinguishes a
  deliberate change from a re-render, and a `focusedKey` ref keeps it to once
  per change. Without that, every render would pull focus off whatever the
  person had just reached for.
- **The opener is restored only if it is still usable** — in the document, and
  not `<body>` itself. A record opened from a diagram node, or by anything that
  did not take focus, would otherwise send focus to `<body>` on close, which is
  the thing being fixed. The fallback is `#main-content`, which already carries
  `tabIndex -1` for the skip link.

### The one media query, and the clipping it was hiding

Until this the **only** `@media` block in the stylesheet was the print one, so
the 260px sidebar sat beside the content at every width. Below 700px it is now
an off-canvas drawer behind `.nav-toggle`.

**700 rather than 320** because a breakpoint belongs where the layout stops
working, not where the standard's threshold is: 260px of navigation beside a
data table stops being reasonable well before 320, and a tablet in portrait
wants the toggle anyway.

**`visibility: hidden` is what keeps the closed drawer out of the tab order.**
A transform alone leaves all seventeen of its buttons focusable and invisible,
which is worse than having no breakpoint at all.

**The drawer is a disclosure, not a dialog**: `aria-expanded` and
`aria-controls` on the toggle, focus to the first nav item on open and back to
the toggle on close, Escape and the scrim both close it, and choosing a
destination closes it because the drawer covers what it is navigating to. One
`onClick` on the `<nav>` does that for every item rather than seventeen
handlers, guarded on `navOpen` so it is inert at full width. The scrim is
`aria-hidden` and not focusable on purpose — closing already has two keyboard
paths, so a third tab stop reading as nothing would be noise, and the
*function* being reachable is what 2.1.1 asks.

#### The failure was clipping, not a scrollbar

`.main-area` is `overflow: hidden`, and at a real 320px viewport it reported a
**630px scroll width**: Add Flow, Add Task, Export, both zoom buttons and the
whole user menu were drawn outside a clipping container — **present, valid, and
unreachable by any gesture.** A horizontal scrollbar is a 1.4.10 failure; a
control nothing can scroll to is worse, and nothing in the project could see
it, because the markup is valid and the buttons exist. `.toolbar`,
`.stats-bar` and `.stats-actions` wrap below the breakpoint, and the toolbar
grows rather than truncating so the view title and the signed-in person both
stay readable.

**Chrome will not make its own window narrower than 500px**, which is why this
went unmeasured for a session. Measure in an **iframe** sized to 320px: it gets
its own viewport, so media queries evaluate at its real width. Measure at a
wide size too — the useful assertion is not only that narrow works but that
`static`, 260px and unclipped still hold at 1200.

#### A transition on `visibility` stopped `.focus()` working

The first version listed `visibility` in the sidebar's transition for both
states. A transition applies to the state being moved *to*, and **`visibility`
is a discrete property** — transitioned, it flips partway through the duration
rather than at the start. So for the first ~100ms of opening the drawer was
still `hidden`, its first nav item was still unfocusable, and `.focus()` did
nothing whatever: focus stayed on the toggle.

**`.focus()` failing is completely silent.** No exception, no warning, no
console line — the only evidence is reading `document.activeElement` afterwards.
The open state now omits `visibility` from its transition list and the closing
state keeps it, which is the only side it was wanted on: without it the panel
disappears before it has finished sliding away. The asymmetry is deliberate and
commented, because tidying the two rules into one is how this returns.

### Dialogs: a hook on the overlay, not a wrapper component

`useDialog(open, onClose)` gives all nineteen `.modal-overlay` call sites focus
on open, focus back to the opener on close, Tab containment and Escape. It is a
**hook on the element that already exists** rather than a `<Modal>` wrapper,
and that is a deliberate trade rather than laziness: replacing two opening and
two closing divs at nineteen sites is exactly the splice this file already
records `check_jsx.py` passing with orphaned tags left behind, and a mis-paired
tag here is a blank page. A `ref` plus one hook call changes no structure, so
the scan's weakness is never in play.

**`open` is a parameter, not inferred.** Four of these overlays render
conditionally *inside* a larger component — `ReleasesScreen`,
`ResourcesSection`, both type editors — where a hook at the call site would be
a conditional hook. The hook sits at the top of the component and watches the
flag.

**Focus goes to the dialog container, not its first control**, which is the
close button in every one of them. Focusing the container is what makes a
screen reader read the dialog's name and role before its contents; Tab then
reaches the first control. `tabindex="-1"` is set by the hook rather than at
nineteen call sites.

**`inert` on the background is deliberately absent.** These dialogs render
inside `.app`, so inerting the app root would inert the dialog with it; doing
it properly means portaling all nineteen out of the tree. `aria-modal="true"`
plus a real focus trap covers the criteria. Revisit only if they move to a
portal for some other reason.

#### The key listener is on `document`, and the reason is React's delegation

The first version listened on the overlay and ignored Escape when
`e.defaultPrevented` was set, so that `Combo` — which calls `preventDefault()`
on Escape while its list is open and does not stop propagation — would keep
the key.

**React attaches its handlers at the root container, which is above every
overlay.** A native listener on the overlay therefore runs *first*,
`defaultPrevented` is still false, and one Escape closed the dropdown and the
whole window together. On `document` the handler bubbles last, so anything
nested has already claimed the key if it wanted it.

Two guards replace the `stopPropagation` that is meaningless once every dialog
listens at the same node: the event must come from inside **this** dialog, and
this dialog must not contain another one — which is what makes a
`ConfirmDialog` opened from inside a window close only itself. `document` and
`<body>` count as inside, because a key pressed when nothing in particular has
focus belongs to the dialog on screen rather than to nobody; without that
clause Escape was dead after a click on the backdrop.

**The general rule: a native listener and a React handler on nested elements
do not run in the order the DOM suggests.** Anything that cooperates with a
React handler by reading `defaultPrevented` has to be attached at or above
React's root.

#### A hook below an early return is a conditional hook

`NotificationsModal` and `WhatsNewModal` both open with
`if (!items.length) return null;`. A hook inserted below that changes the hook
count on the render where items first arrive, and React throws — a blank page.
Both call it above the early return now, and the whole file was checked
mechanically for others. **When adding a hook to an existing component, look
for an early return above the insertion point**, which is the one thing a
patch applied by position will not tell you.

#### The header's text is an `<h2>` carrying the id

`aria-labelledby` used to point at `.modal-header`, which also contains the
close button, so names computed as "Add System Close". Moving the id onto an
`<h2>` around the text fixes the name *and* gives every dialog a heading, in
one edit rather than two. `.modal-header h2` inherits everything, so the
header looks unchanged.

**Four dialogs had no accessible name at all** — `AddTaskModal`,
`UserFormModal`, `AddContributorModal`, `SystemTypesEditor — and the count was
wrong twice before it was measured. Reading a four-line window of source around
each overlay picks up `aria-label="Close"` from the **close button** and reads
it as the dialog's name, and misses attributes on the next line. Third instance
of the same error in this evaluation: **open the thing and compute the name.**

### Category focus mode: a lens, not an edit

Focusing a category lays the tagged systems and flows out as a left-to-right
tree, fades everything else to 6%, and animates the boxes from where they
really are to where the computed layout puts them. **Nothing is saved.**
Leaving focus drops `focusPos` and `focusRoutes` and every box and bend goes
back to however somebody had drawn it — which is why the bar says "Layout is
read-only here" and Add System and Add Flow disappear while it is on. A box
placed into a computed layout would be moved out from under whoever placed it.

**A category is a row in `focus_category_link`, not a column** (migration
0027; 0025 and 0026 were the prototype's text column and the category list).
A comma-separated column had no referential integrity, made a rename a
read-modify-write loop over every row, banned a comma in a category name, and
answered "which systems are tagged X" with a `LIKE` scan that matches
substrings. Three things follow:

- **It is not in the row a scenario copy duplicates**, so `clone_into` and
  `fork_for_write` each carry the links across explicitly, and `clone_into`
  deletes them for a flow it then orphans. Nothing errors if one is missed —
  the copy simply arrives untagged. `FOCUS_TABLES` names the two record types
  in one place for that reason.
- **A rename is three statements in order** — insert the new row, repoint the
  links, delete the old — because the link holds the name as a foreign key.
  Deliberately not `ON UPDATE CASCADE`: `gen_harness_schema.py` translates
  `REFERENCES` and nothing else, so a cascade would exist in production and
  not in the harness.
- **An unknown category is refused with a 400 naming it**, checked before the
  insert rather than rolled back after. And because categories are written
  outside the field tuple (like a task's `dependency_ids`), a save that only
  moves tags still has to mark a scenario record Modified — hence
  `cats_changed`.

**The focus bar appears in scenarios too** (Ben's call, December 2026). It was
gated to Current Architecture while this was a prototype, on the grounds that
scenario hide/unhide already answers "show me less" inside a plan. The two are
not the same question: hiding is a stored, shared, audited statement about
what the plan is *about*, and focus is a transient lens one viewer looks
through. **Focus filters what is already visible; it never un-hides** — and
that rule needs no code, which is the point. A hidden record is simply not in
the list the diagram was given, unless the person turned on Show hidden, in
which case they asked for it. Anything that made focus read `is_hidden`
itself would be a second place deciding what the diagram shows.

#### A derived set must be a subset of what is drawn

Enabling it in scenarios exposed the bug that rule exists to prevent, and the
shape is worth keeping. `protoFocusMembers` adds a tagged flow's endpoint
systems to the member set — a store a tagged pipeline feeds is part of that
pipeline whether or not anybody tagged it. It added them **without checking
the systems were on the diagram.** Hiding a system does not hide the flows
touching it, so with Show hidden off a visible tagged flow can name a system
the browser never received.

`protoFocusLayout` then filtered its edges against `sysIds` — the *caller's*
membership set — while keying `layer`, `preds` and `succs` off the systems it
actually had. One `succs[id].push(...)` on undefined, React unmounts the
tree, white screen. **From unchecking a checkbox**, with the record it was
about not even on screen.

Both halves are fixed and both were needed: membership gates endpoints on
what is present, and the layout filters edges on its own `idSet` so the two
sets cannot disagree. A flow missing an endpoint is not a member either —
the canvas has no two points to run it between, so counting it would have the
bar say "3 flows carry graduation data" over a picture holding two.

`tools/tests/t_focuslayout.js` covers all of it, and **each fix was reverted
on its own to prove the suite fails** — four checks for the membership half,
six for the layout half. It also greps both call sites, because once either
fix is in place the other's absence is invisible from the return value.

#### Three things that were agreeing by coincidence

- **The fade value is `FOCUS_DIM_OPACITY`, and faded records carry
  `.focus-dim`.** The export strips them so a file does not carry a ghost of
  the whole architecture behind one pipeline — and it used to find them by
  reading the attribute back, `opacity === '0.06'`. So the export and the
  fade agreed only while nobody touched the number, and changing it would
  have left every faded record in the exported file with nothing reporting
  it. The constant says the value once; the class says which records have
  it. The suite checks all three render sites use the constant and carry the
  class, and that the string is gone.
- **The legend clearance is measured, with the constant as a FLOOR.** The
  legend is absolutely positioned over the canvas, so the fit has to leave
  room for it or it sits on the first column. `LEGEND_MIN_PX` was a
  hand-measured guess with nothing checking it. It is now
  `max(constant, measured)`, and the asymmetry is the whole point: the
  legend gains a row when the task key appears and that toggle flips *after*
  the fit runs, so a measurement can be of a narrower legend than the one
  that lands — but over-clearance only shifts the diagram slightly right of
  center, while under-clearance puts the legend on a box. An earlier attempt
  measured and re-measured to converge and never settled, because its own
  `setZoom` changed what the next measurement meant. One read, floored.
  Nothing in this project can check the number — the width comes from the
  legend's text and there is no browser in the sandbox — so this one is
  verified by looking at the page, per the CSS rule above.
- **A cycle is reported rather than laid out silently.** Longest-path
  layering never settles on a loop, so the pass is bounded by the node count
  and `protoFocusLayout` returns `cyclic` when it ran out rather than
  finished. A circular lineage is real — a store that writes back upstream of
  itself — and no left-to-right order can be honest about it, so the boxes
  land where the last pass left them and the bar says the order is
  approximate. Leaving that silent was the worst of the options available:
  the picture asserts an order it cannot support. The suite checks the flag
  can be false as well as true, because a flag that is always set says
  nothing.

#### Focus Categories is a cataloged field, with no column behind it

It can be given a definition and hidden per record type, like any other field,
and **that is true despite `focus_categories` not existing as a column** — the
tags have been rows in `focus_category_link` since 0027. What the catalog
actually keys on is the name in the API payload, and that key is just as real
as a column: `DetailPanel.saveEdit` sends it, both handlers read it, and
hiding and definitions have a single name to resolve against. So the test is
not "is there a column" but "is there one name the payload, the catalog and
the UI all agree on".

The pair of rules this sits between is worth keeping in view. A task's
subtasks, assignments and parent are **not** cataloged, and `t_tasks.py`
asserts their absence: the parent is two columns answered by one choice and the
other two are lists, so none of them has that single name. Focus categories
*are* a list, and they still qualify, because the list travels under one key.

Three things this needed:

- **`CategoryChips` had to become a real field component.** It was taking a
  `labelledBy` and drawing chips, with the caption hand-written at both call
  sites — so the generator could not see it, which is the silent short catalog
  that `unscanned_field_groups` exists to prevent, arriving by a route that
  check does not cover. It takes `label` and `col` now, calls
  `useFieldHidden`, draws its own label with `FieldInfo`, and owns the
  `role="group"` and the `useId` the caption needs.
- **`CategoryChipsRead` exists for the read view**, rather than a seventh
  hand-written `field-row`. A hand-written read row draws no `FieldInfo`, so a
  definition written for the field appears in the edit view and not in the
  read view — the defect under *Not yet built* that already affects six rows
  on a system. Adding a seventh was not an option worth taking.
- **Every hook sits above the `if (hidden) return null`**, including the two
  refs and the focus effect that moves focus after a chip is removed. A hook
  below an early return changes the hook count on the render where the field
  becomes hidden, which is a blank page — the `NotificationsModal` lesson in a
  new component.

#### Two accessibility defects, both of which this file already had a rule for

Found by measuring, and each is a rule from further up arriving in a new
place. `ACCESSIBILITY.md` §1d carries the contrast numbers.

- **The focus note was a live region that announced nothing.** It carried
  `role="status" aria-live="polite"` and renders only once a category is
  chosen, so the region came into existence *together with* its first
  message — exactly what the `LiveRegion` write-up says cannot work.
  Measured rather than reasoned: with "All data" selected,
  `document.querySelector('.focus-note')` was null. It is plain text now and
  the announcement goes through the app's one permanent region via
  `announce()`. The sentence is computed once as `focusNote` and used by
  both, so what a screen reader hears and what is on screen cannot drift —
  the `useSort.toggle` reasoning in a second place. It also announces on
  **clearing**, which a region tied to `focusCategory` could never do, since
  it stops existing at that moment. Verified with a MutationObserver:
  `"Laying out…"` → `""` → the settled count; then `""` → `"Showing all
  data."`
- **The caption over the chip group named nothing.** Every control in it
  already had a correct name of its own — "Remove Graduation", "Add a focus
  category" — so a sweep for *unnamed* controls found nothing. What was
  missing was the name of the **set**: tabbing in announced "Remove
  Graduation, button" with nothing saying these were categories. `.cat-pick`
  is `role="group"` with `aria-labelledby` pointing at the visible caption
  rather than an `aria-label` of its own, so the two cannot come to say
  different things — and the id is passed in as `labelledBy` because the
  caption is drawn by the edit view and the two call sites need different
  ids. This is the export dialog's Format radios again: **a caption that
  merely sits beside a group of controls names none of them.**

- **Four pairs of buttons all named "Edit" and "Remove".** Found by probing
  the Preferences editor, and it is the one defect here that was *not*
  introduced by this feature: `FocusCategoriesEditor` is a near-copy of
  `TaskTypesEditor`, so it copied the fault, and `SystemTypesEditor` has it
  too. A row's own text says which category it is, and a sighted person
  reads the two together — but **a button's accessible name has to stand on
  its own**, and tabbing through announced "Edit, button. Remove, button.
  Edit, button…" with nothing distinguishing them. All three editors now
  carry `aria-label={\`Remove focus category ${name}\`}` and the matching
  Edit, which is what the chips had been doing correctly all along.

  Worth noting what this was *not*: the probe reported every one of those
  buttons as `button[submit]`, which looks alarming and is nothing — a
  `<button>` with no `type` defaults to submit, and Preferences has no
  `<form>` for one to submit to. Checked rather than assumed, and then left
  alone.

- **Removing a chip dropped focus to `<body>`** — the `offWhen` defect from a
  **fourth** direction. The other three are `disabled={busy}`, pressing Edit
  (which replaces itself with Save and Cancel) and the nav drawer; this one
  is a button that *unmounts itself*, so `aria-disabled` has nothing to say
  — the control genuinely goes away. `CategoryChips` moves focus to the ×
  that slid into the gap, the last one if the removed chip was last, or the
  Add control once no chips remain. The index is held in a **ref** rather
  than state so it causes no render of its own, and the move happens in an
  effect keyed on the chip count, because reading the DOM during the click
  finds the button that is about to leave.

  **This one was fixed before it was measured**, which is a departure worth
  naming: the pattern is recorded three times in this file and a button that
  removes itself cannot not have it. It was then measured anyway, because
  `.focus()` failing is silent — removing the first of four chips left focus
  on `BUTTON "Remove Educator and staffing"` rather than on `<body>`.

  That result is also a small lesson in reading one. The chips arrive
  **alphabetically**, because `focus_links_for` orders by name — so the
  second chip is "Educator and staffing", not "Graduation", and focus
  landing there is the index-0 slot behaving correctly rather than an
  off-by-one. A measurement checked against the order you assumed rather
  than the order the API returns is how a correct result gets read as a bug.

`vpat/probe-focus-categories.js` is the probe, kept as a file rather than
pasted from memory each time. **Reading the source is not an acceptable
substitute** — three wrong counts in this project have come from it.

**And a probe can fail in the same direction as the sweep it replaces.** The
first version of this one guessed `section, .pref-section, .card` for the
Preferences container, matched nothing, and printed "(not on screen)" on a
screen where the editor was plainly visible — which reads exactly like a
surface with no controls on it. The editor renders `.pref-group`. So a
selector that matches nothing is indistinguishable from a clean result, and
the probe now says which container it looked for: **an empty result has to be
told apart from a result of empty.**

The revert copy, `static/index.html.prototype-backup`, is **in `.gitignore`
rather than deleted**. It is still wanted on disk until the feature has had
some use, and a release here is committed with `git add -A`, which would
otherwise put a second copy of the whole frontend into the repository.

Migrations 0025 and 0026 still describe themselves as a prototype in their
docstrings. Left alone deliberately: a migration that has run is a record of
a decision at a point in time, and 0027's docstring is the current account.

## Accessibility

`ACCESSIBILITY.md` records the WCAG contrast measurements for every system-type
color and what screen reader support exists. **Colors for system types must
come from `TYPE_PALETTE` in `app.py`** — every entry has been verified against
AA, so an arbitrary hex value would bypass that guarantee. The known gaps
(focus trapping, no real screen reader testing) are listed there too.

## Not yet built

- **A definition written for a hand-written read row never appears** (agreed
  with Ben for the release after 0.11.0, found in 0.11.0's smoke test).

  Measured on one system record: of seven definitions stored for `system`,
  three showed the marker in the read view and **two did not** — `Type` and
  `Classification`. The same definition shows correctly in the **edit** view,
  so a SuperAdmin writes it, opens the record, and sees nothing.

  The cause is that several rows in the read views are hand-written
  `<div className="field-row"><span className="field-label">…</span>` rather
  than `ReadField`, because they draw a badge or a Yes/No rather than text —
  in `SystemReadView` those are Type, Status, Classification, Contains PII,
  FERPA Protected and Audit Trail. `ReadField` renders `<FieldInfo>`; a
  hand-written row does not, and nothing reports the gap.

  These are **real catalog fields** — `system_type` is in the catalog and is
  even `required` — which is what separates this from the four blocks that are
  hand-written on purpose (a flow's display name and the three Manual Entry
  inputs). Those carry no `col` and are not cataloged; these are.

  Two things to get right when fixing it:

  - **Do not count the affected rows by grepping for the label.** A label can
    be hand-written in one view and a `ReadField` in another — "Description"
    is both — so a label-based sweep over-reports. The honest count comes from
    opening a record of each type and comparing the catalog's defined fields
    against the markers actually rendered, which is the measure-don't-read rule
    this file keeps relearning.
  - **The generator cannot see this either**, which is why it is worth a check
    rather than a one-time sweep. `gen_field_catalog.py` reads *edit* and
    *read* labels to build the catalog; it does not ask whether the read row
    can render a definition. A rule that fails when a cataloged field's read
    row is hand-written would make the next one a decision rather than an
    omission — the same shape as `unscanned_field_groups`.

  The likely fix is a `ReadField` variant that takes rendered children (a
  badge, a Yes/No) so those rows keep their appearance and gain the marker,
  rather than teaching six hand-written blocks about `FieldInfo` separately.

- Email notifications for tasks (assignment, overdue). The mailer is built and
  the only question left is the shape: per-event alerts raise who-opts-in and
  what-stops-a-mail-storm, so a scheduled digest is probably the better first
  version.
- Single sign-on via OIDC against a state identity provider
- Field-level lineage tracing (tracing a column back through its transformations)
- Agreements management screen
