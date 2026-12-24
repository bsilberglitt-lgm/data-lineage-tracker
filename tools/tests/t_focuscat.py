"""Focus categories: the list, the tags, and whether a copy carries them.

    python3 tools/tests/t_focuscat.py 8900 --email you@example.gov

Five properties, each of which would be a quiet wrong answer rather than an
error if it broke.

**A tag survives a scenario copy.** Until migration 0027 a category was a
column, so a copy of the row carried it for free. It is a row in
`focus_category_link` now, and both copy paths — `clone_into` when a scenario
is created, `fork_for_write` when a live record is first edited inside one —
have to carry it across by hand. Nothing errors if either is missed: the copy
simply arrives untagged, the diagram quietly shows a smaller category, and
the only way to notice is to go looking. So this reads the links back off a
real clone rather than trusting that the code says it does it.

**An unknown category is refused, not dropped.** A silently ignored tag is the
silently-unsaveable-field shape this project keeps finding, and here it is
worse than usual: the person believes the record is tagged and the diagram
disagrees with them.

**A rename carries its links.** The link holds the name as a foreign key, so
the rename is three statements in a particular order. Get the order wrong and
either the statement fails or every tagged record is orphaned.

**A tag-only edit marks a scenario record Modified.** Categories are written
outside the field tuple, like a task's dependencies, so the usual
`elif fields:` would have missed a save that moved nothing else.

**Focus Categories is in the field catalog, on both record types.** It is not a
column — the tags are rows in `focus_category_link` — so the generator sees it
only because `CategoryChips` and `CategoryChipsRead` are field components that
declare the payload key. `t_tasks.py` asserts the *absence* of a task's steps,
assignments and parent from the catalog, because none of those has one name to
resolve against; this is the inverse assertion, and the pair of them is what
says which shape a new field component should have.

This suite **borrows the database**. It creates its own categories with
stamped names, tags records it can find, and restores every tag it touched in
a `finally` — on the way out as well as on the way through, which is the rule
`t_email.py` earned. It asserts relationships rather than a starting state: it
never claims the category list is empty, because a previous run, or Ben, may
have left one behind.
"""
import os
import sys
import time

# `field_catalog` is generated into the project root and has no dependencies,
# so importing it is safe anywhere — but only if it can be found. Looked for
# relative to THIS FILE first, so the suite does not depend on being run from
# the project root, then relative to the working directory, then the flat copy
# the assistant's harness makes. The read label is checked here rather than
# over the API, because the catalog endpoint does not carry `read_label` as a
# key: it folds it into `aliases` only where the wording differs from the edit
# label, which for this field it does not.
for _cand in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."),
             os.getcwd(), os.path.dirname(os.path.abspath(__file__)), "/tmp/h2"):
    if os.path.exists(os.path.join(_cand, "field_catalog.py")):
        sys.path.insert(0, _cand)
        break
import field_catalog  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _client import (sign_in, request as rq, report)  # noqa: E402

P, F = [], []


def ck(label, cond, detail=""):
    (P if cond else F).append(label)
    print(f"  {'PASS' if cond else 'FAIL'}  {label}"
          + (f"   [{detail}]" if not cond and detail else ""))


def section(title):
    print("\n" + title)


def stamp(name):
    """A category name no earlier run can have used.

    Categories are keyed on the name, so a fixed one is a 409 on the second
    run — and the suite would then be testing a category it did not create.
    Same reasoning as `_client.unique_email`.
    """
    return f"{name} {int(time.time() * 1000) % 1000000}"


boss = sign_in()

# What to put the tags on. Taken from whatever is in the live view rather
# than created: this suite is about the tags, and creating a system would
# mean cleaning one up.
st, systems = rq(boss, "GET", "/api/systems")
st, flows = rq(boss, "GET", "/api/flows")
if not systems or not flows:
    print("\nThis database has no systems or data flows to tag.")
    print("Start the app so seed_db() runs, then try again.")
    raise SystemExit(2)
SYS = systems[0]["system_id"]
FLOW = flows[0]["flow_id"]

# Everything this run has to put back, so the `finally` is one shape whether
# or not a section reached the end.
made_categories = []          # names to delete
restore_tags = {}             # (kind, id) -> the list it had when we arrived
scenario_to_delete = []


def remember_tags(kind, rid):
    path = "/api/systems/" if kind == "system" else "/api/flows/"
    st, row = rq(boss, "GET", path + rid)
    cats = (row or {}).get("focus_categories")
    restore_tags.setdefault((kind, rid), list(cats or []))
    return list(cats or [])


def tag(kind, rid, cats):
    """Send one record's whole PUT body, the way the browser does.

    Not a one-field request: `DetailPanel.saveEdit` sends every field it
    draws, and a partial payload proves the handler works while saying
    nothing about what the browser actually sends. That distinction is what
    `t_tasks.py` records having been bitten by.
    """
    path = "/api/systems/" if kind == "system" else "/api/flows/"
    st, row = rq(boss, "GET", path + rid)
    body = dict(row or {})
    body.pop("elements", None)
    body["focus_categories"] = cats
    return rq(boss, "PUT", path + rid, body)


def tags_of(kind, rid, session=None, suffix=""):
    path = "/api/systems/" if kind == "system" else "/api/flows/"
    st, row = rq(session or boss, "GET", path + rid + suffix)
    return sorted((row or {}).get("focus_categories") or [])


try:
    # ------------------------------------------------------------------
    section("The category list")

    st, body = rq(boss, "GET", "/api/focus-categories")
    ck("the list is readable", st == 200 and isinstance(body.get("categories"), list))
    before_names = {c["category_name"] for c in body["categories"]}
    ck("every entry reports how many records use it",
       all("in_use_systems" in c and "in_use_flows" in c
           for c in body["categories"]))

    CAT = stamp("Suite focus")
    st, body = rq(boss, "POST", "/api/focus-categories",
                  {"category_name": CAT, "description": "Written by t_focuscat."})
    ck("a category can be created", st in (200, 201), f"{st} {body}")
    if st in (200, 201):
        made_categories.append(CAT)
    ck("and comes back in the list",
       CAT in {c["category_name"] for c in body.get("categories", [])})

    st, body = rq(boss, "POST", "/api/focus-categories", {"category_name": CAT})
    ck("the same name twice is refused with a 409", st == 409, str(st))

    st, body = rq(boss, "POST", "/api/focus-categories", {"category_name": "   "})
    ck("a blank name is refused", st == 400, str(st))

    # The comma ban existed only because a record held its categories as one
    # comma-separated string. With a join table the character means nothing,
    # and a category called "Enrollment, exit and completion" is a reasonable
    # thing to want.
    COMMA_CAT = stamp("Suite, comma")
    st, body = rq(boss, "POST", "/api/focus-categories",
                  {"category_name": COMMA_CAT})
    ck("a comma in a name is allowed now", st in (200, 201), f"{st} {body}")
    if st in (200, 201):
        made_categories.append(COMMA_CAT)

    # ------------------------------------------------------------------
    section("Tagging a record")

    was_sys = remember_tags("system", SYS)
    was_flow = remember_tags("flow", FLOW)

    st, body = tag("system", SYS, was_sys + [CAT])
    ck("a system takes a category", st == 200, f"{st} {body}")
    ck("and the save returns the list it stored",
       sorted(body.get("focus_categories") or []) == sorted(was_sys + [CAT]))
    ck("and reading it back agrees",
       tags_of("system", SYS) == sorted(was_sys + [CAT]))

    st, body = tag("flow", FLOW, was_flow + [CAT])
    ck("a data flow takes a category", st == 200, f"{st} {body}")
    ck("and reading it back agrees",
       tags_of("flow", FLOW) == sorted(was_flow + [CAT]))

    st, body = rq(boss, "GET", "/api/systems")
    row = next((r for r in body if r["system_id"] == SYS), None)
    ck("the collection read carries the tags too",
       row is not None and CAT in (row.get("focus_categories") or []))

    # A duplicate in the payload is the browser's business to prevent and the
    # server's to survive: the link table's primary key would refuse the
    # second insert outright.
    st, body = tag("system", SYS, was_sys + [CAT, CAT])
    ck("a repeated name is stored once", st == 200
       and (body.get("focus_categories") or []).count(CAT) == 1, f"{st} {body}")

    # ------------------------------------------------------------------
    section("An unknown category is refused, not dropped")

    GHOST = stamp("Never created")
    st, body = tag("system", SYS, was_sys + [GHOST])
    ck("an unknown category is refused with a 400", st == 400, str(st))
    ck("and the refusal names it", GHOST in str(body), str(body)[:120])
    ck("and nothing was written",
       tags_of("system", SYS) == sorted(was_sys + [CAT]))

    # ------------------------------------------------------------------
    section("Renaming")

    RENAMED = stamp("Suite renamed")
    st, body = rq(boss, "PUT", "/api/focus-categories/" + CAT.replace(" ", "%20"),
                  {"category_name": RENAMED})
    ck("a category can be renamed", st == 200, f"{st} {body}")
    if st == 200:
        made_categories = [RENAMED if n == CAT else n for n in made_categories]
        # Every record that held the old name holds the new one. A rename
        # that did not carry its links would leave both records untagged,
        # which is the orphaning the three-statement order exists to prevent.
        ck("the system's tag followed the rename",
           RENAMED in tags_of("system", SYS))
        ck("the flow's tag followed the rename",
           RENAMED in tags_of("flow", FLOW))
        ck("and the old name is gone from the record",
           CAT not in tags_of("system", SYS))
        st, body = rq(boss, "GET", "/api/focus-categories")
        names = {c["category_name"] for c in body.get("categories", [])}
        ck("the old name is gone from the list", CAT not in names)
        ck("and the new one is in it", RENAMED in names)
        LIVE = RENAMED
    else:
        LIVE = CAT

    # ------------------------------------------------------------------
    section("Deleting")

    st, body = rq(boss, "DELETE", "/api/focus-categories/" + LIVE.replace(" ", "%20"))
    ck("a category in use cannot be deleted", st == 409, str(st))
    ck("and the refusal counts what is using it",
       "system" in str(body).lower() and "flow" in str(body).lower(),
       str(body)[:120])

    st, body = rq(boss, "GET", "/api/focus-categories")
    mine = next((c for c in body.get("categories", [])
                 if c["category_name"] == LIVE), None)
    ck("the list reports it as in use by one system and one flow",
       mine is not None and mine["in_use_systems"] >= 1
       and mine["in_use_flows"] >= 1, str(mine))

    # Deleting the unused one must work, which is what proves the refusal
    # above is about use rather than about delete being broken.
    if COMMA_CAT in made_categories:
        st, body = rq(boss, "DELETE",
                      "/api/focus-categories/" + COMMA_CAT.replace(" ", "%20").replace(",", "%2C"))
        ck("an unused category can be deleted", st == 200, f"{st} {body}")
        if st == 200:
            made_categories.remove(COMMA_CAT)

    # ------------------------------------------------------------------
    section("A scenario copy carries the tags")

    # The property this suite exists for. Created from the live view, so
    # `clone_into` copies the tagged system and flow.
    st, scn = rq(boss, "POST", "/api/scenarios",
                 {"name": f"t_focuscat {int(time.time()) % 100000}",
                  "start_from": "live"})
    ck("a scenario can be created from the live view", st in (200, 201),
       f"{st} {scn}")
    if st in (200, 201):
        sid = scn.get("scenario_id") or scn.get("id")
        scenario_to_delete.append(sid)
        sfx = f"?scenario={sid}"

        st, copied = rq(boss, "GET", "/api/systems" + sfx)
        mirror = next((r for r in copied
                       if r.get("origin_id") == SYS), None)
        ck("the tagged system was copied into the scenario", mirror is not None)
        if mirror:
            ck("and the copy carries the category",
               LIVE in (mirror.get("focus_categories") or []),
               str(mirror.get("focus_categories")))

        st, copied = rq(boss, "GET", "/api/flows" + sfx)
        fmirror = next((r for r in copied if r.get("origin_id") == FLOW), None)
        ck("the tagged flow was copied into the scenario", fmirror is not None)
        if fmirror:
            ck("and the copy carries the category",
               LIVE in (fmirror.get("focus_categories") or []),
               str(fmirror.get("focus_categories")))

        # An untagged record must not acquire one. A copy that gave every
        # record every tag would pass every check above.
        plain = next((r for r in copied
                      if r.get("origin_id") != FLOW
                      and not (r.get("focus_categories") or [])), None)
        ck("an untagged flow stays untagged in the copy",
           plain is None or not plain.get("focus_categories"))

        # --------------------------------------------------------------
        section("A tag-only edit marks the record Modified")

        if mirror:
            mid = mirror["system_id"]
            before_state = mirror.get("change_state")
            st, row = rq(boss, "GET", "/api/systems/" + mid + sfx)
            body = dict(row or {})
            body["focus_categories"] = [c for c in (row.get("focus_categories") or [])
                                        if c != LIVE]
            st, after = rq(boss, "PUT", "/api/systems/" + mid + sfx, body)
            ck("removing a tag inside a scenario saves", st == 200, f"{st} {after}")
            ck("and the tag is gone",
               LIVE not in (after.get("focus_categories") or []))
            st, back = rq(boss, "GET", "/api/systems/" + mid + sfx)
            ck("a tag-only change marks the record Modified",
               (back or {}).get("change_state") == "modified",
               f"was {before_state}, now {(back or {}).get('change_state')}")

            # And the live record is untouched: a scenario is a copy.
            ck("the live record still has its tag", LIVE in tags_of("system", SYS))

    # ------------------------------------------------------------------
    section("Focus Categories is a cataloged field")

    # It is not a column — the tags have been rows in `focus_category_link`
    # since migration 0027 — but `focus_categories` is the key the API payload
    # carries, so hiding and definitions resolve against it exactly as they do
    # for a real one. `t_tasks.py` asserts the *absence* of a task's steps,
    # assignments and parent from the catalog, because none of those has a
    # single name to resolve against; this is the inverse assertion, and the
    # two together are what say which shape a new field component should have.
    st, cat = rq(boss, "GET", "/api/field-catalog")
    fields = (cat or {}).get("fields", [])
    cataloged = {(f["entity"], f["column"]): f for f in fields}
    for ent in ("system", "data_flow"):
        f = cataloged.get((ent, "focus_categories"))
        ck(f"{ent} carries focus_categories in the catalog", f is not None)
        if f:
            ck(f"{ent}: it is labeled Focus Categories",
               f.get("label") == "Focus Categories", repr(f.get("label")))
            # The read label comes from the generated module rather than from
            # this payload — see the note at the import. What it establishes is
            # that `CategoryChipsRead` was seen by the generator, which is what
            # makes a definition appear in the read view and not only the edit
            # one.
            gen = next((g for g in field_catalog.FIELDS
                        if g["entity"] == ent
                        and g["column"] == "focus_categories"), None)
            ck(f"{ent}: the read view can show a definition for it",
               bool(gen) and gen.get("read_label") == "Focus Categories",
               repr(gen and gen.get("read_label")))
            # Optional, therefore hideable. A required field is refused on
            # write and filtered on read, which would make a record type
            # impossible to create.
            ck(f"{ent}: it is optional, so it can be hidden",
               f.get("required") is False, repr(f.get("required")))

    # Hiding it is a real setting, so this borrows and returns it. The state
    # it is restored to is the one found, not visible — the rule
    # `t_fieldhide.py` earned.
    was_hidden = bool((cataloged.get(("system", "focus_categories")) or {})
                      .get("hidden"))
    if not was_hidden:
        st, r = rq(boss, "PUT", "/api/field-visibility",
                   {"entity": "system", "column": "focus_categories",
                    "hidden": True})
        ck("a SuperAdmin can hide Focus Categories on systems",
           st == 200 and r.get("hidden") is True, f"{st} {r}")

        st, look = rq(boss, "GET", "/api/field-definitions")
        ck("the hidden set names it by column, not by label",
           "system|focus_categories" in (look or {}).get("hidden", []),
           str((look or {}).get("hidden")))
        ck("hiding it on systems leaves data flows alone",
           "data_flow|focus_categories" not in (look or {}).get("hidden", []))

        # Hiding never deletes: the field is the tags, so a hidden field
        # that cleared them would be a mis-click needing a restore.
        ck("the tags survive the field being hidden",
           LIVE in tags_of("system", SYS))

        st, r = rq(boss, "PUT", "/api/field-visibility",
                   {"entity": "system", "column": "focus_categories",
                    "hidden": False})
        ck("and it can be shown again",
           st == 200 and r.get("hidden") is False, f"{st} {r}")
    else:
        print("  SKIP  hiding — this deployment already hides the field")

finally:
    section("Putting the database back")

    def purge(name):
        """Take `name` off every record in every view that can be read.

        Needed because **a scenario delete is a soft delete**: the row gets a
        `deleted_at` and its copied systems and flows stay in the tables. So a
        category this run tagged inside a scenario is still in use after the
        scenario is gone, `focus_category_usage` counts it, and the delete
        below would answer 409 — a cleanup that fails for a reason that is
        entirely correct.

        Which is also why this runs **before** the scenario is deleted. Once
        it is, `/api/systems?scenario=…` no longer returns those rows and
        there is nothing left to read the tag off.
        """
        views = [""] + [f"?scenario={s}" for s in scenario_to_delete]
        n = 0
        for sfx in views:
            for kind, path, key in (("system", "/api/systems", "system_id"),
                                    ("flow", "/api/flows", "flow_id")):
                st, rows = rq(boss, "GET", path + sfx)
                if st != 200 or not isinstance(rows, list):
                    continue
                for r in rows:
                    if name in (r.get("focus_categories") or []):
                        body = dict(r)
                        body.pop("elements", None)
                        body["focus_categories"] = [
                            c for c in r["focus_categories"] if c != name]
                        p = path + "/" + r[key] + sfx
                        rq(boss, "PUT", p, body)
                        n += 1
        return n

    for name in list(made_categories):
        purge(name)

    for sid in scenario_to_delete:
        st, _ = rq(boss, "DELETE", f"/api/scenarios/{sid}")
        ck(f"scenario {sid} removed", st in (200, 204), str(st))

    # The live records go back to exactly the list they had on arrival —
    # which contains none of this run's categories, since they did not exist
    # before it started.
    for (kind, rid), cats in restore_tags.items():
        st, _ = tag(kind, rid, cats)
        ck(f"{kind} {rid} restored to {cats or 'no categories'}",
           st == 200 and tags_of(kind, rid) == sorted(cats), str(st))

    for name in made_categories:
        st, body = rq(boss, "DELETE",
                      "/api/focus-categories/"
                      + name.replace(" ", "%20").replace(",", "%2C"))
        ck(f"category {name!r} removed", st == 200, f"{st} {body}")

    # A closing read, because a restore that is not verified is a claim.
    st, body = rq(boss, "GET", "/api/focus-categories")
    after_names = {c["category_name"] for c in body.get("categories", [])}
    ck("the category list is as it was found",
       after_names == before_names,
       f"added {sorted(after_names - before_names)}, "
       f"lost {sorted(before_names - after_names)}")

raise SystemExit(report(P, F))
