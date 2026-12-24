"""Focus categories become a join table.

0025 put the categories on a record as a comma-separated TEXT column. That
was deliberate and documented as a shortcut, and this is it being paid back
before any production data depends on it. What the column cost:

* **No integrity.** A category name that matched nothing was simply stored.
  There is a real foreign key here, so a typo is refused by the database
  rather than becoming an invisible tag nobody can search for.
* **Rename was a loop.** Renaming rewrote one element of a list in every
  row, read-modify-write, in application code. It is now one UPDATE.
* **A comma could not appear in a name**, because a name containing one
  would split into two categories that do not exist. That restriction goes.
* **"Which systems are tagged X" was a LIKE scan** over every row, and
  matched "Assessment" inside "Pre-Assessment". It is now a join on a key.

One link table for both record types rather than one each, matching
`field_definition` and `field_hidden`, which are keyed on an entity type and
an id for the same reason: the two behave identically and a second table
would be the same code twice. The cost is that the entity side cannot carry
a foreign key of its own — the application already does its own cascades, as
it does for every other relationship here, so that is the existing bargain
rather than a new one.

**Renaming a category is three statements, not an ON UPDATE CASCADE.**
Declaring one would have been neater, but the harness generator translates
REFERENCES and nothing else, so a cascade would exist in production and not
in SQLite — the harness-disagrees-with-production failure this project keeps
finding. Insert under the new name, repoint the links, delete the old row:
every step is valid under NO ACTION and behaves the same on both engines.

Revision ID: 0027
Revises: 0026
"""
from alembic import op
import sqlalchemy as sa

revision = "0027"
down_revision = "0026"
branch_labels = None
depends_on = None

TABLES = (("system", "system_id"), ("data_flow", "flow_id"))


def _split(raw):
    return [p.strip() for p in str(raw or "").split(",") if p.strip()]


def upgrade():
    op.create_table(
        "focus_category_link",
        sa.Column("entity_type", sa.Text(), primary_key=True),
        sa.Column("entity_id", sa.Text(), primary_key=True),
        sa.Column("category_name", sa.Text(),
                  sa.ForeignKey("focus_category.category_name"),
                  primary_key=True),
    )

    # Backfill in Python rather than SQL: splitting a delimited string is
    # written differently in PostgreSQL and SQLite, and this has to produce
    # the same result on the harness and on a real deployment.
    conn = op.get_bind()
    known = {r[0] for r in conn.execute(
        sa.text("SELECT category_name FROM focus_category")).fetchall()}
    moved, skipped = 0, 0
    for table, pk in TABLES:
        rows = conn.execute(sa.text(
            f"SELECT {pk} AS rid, focus_categories FROM {table} "
            f"WHERE focus_categories IS NOT NULL")).fetchall()
        for rid, raw in rows:
            seen = set()
            for name in _split(raw):
                if name in seen:
                    continue
                seen.add(name)
                # A name with no category behind it cannot be inserted now
                # that there is a key. Those are exactly the silent orphans
                # the column allowed, so they are counted and dropped rather
                # than failing the migration on data the old schema let in.
                if name not in known:
                    skipped += 1
                    continue
                conn.execute(sa.text(
                    "INSERT INTO focus_category_link "
                    "(entity_type, entity_id, category_name) "
                    "VALUES (:t, :i, :c)"),
                    {"t": table, "i": rid, "c": name})
                moved += 1
    print(f"0027: moved {moved} focus category link(s)"
          + (f", dropped {skipped} that matched no category" if skipped else ""),
          flush=True)

    op.drop_column("system", "focus_categories")
    op.drop_column("data_flow", "focus_categories")


def downgrade():
    for table, _ in TABLES:
        op.add_column(table, sa.Column("focus_categories", sa.Text(),
                                       nullable=True))
    conn = op.get_bind()
    for table, pk in TABLES:
        rows = conn.execute(sa.text(
            "SELECT entity_id, category_name FROM focus_category_link "
            "WHERE entity_type = :t ORDER BY entity_id, category_name"),
            {"t": table}).fetchall()
        by_id = {}
        for rid, name in rows:
            by_id.setdefault(rid, []).append(name)
        for rid, names in by_id.items():
            conn.execute(sa.text(
                f"UPDATE {table} SET focus_categories = :v WHERE {pk} = :i"),
                {"v": ",".join(names), "i": rid})
    op.drop_table("focus_category_link")
