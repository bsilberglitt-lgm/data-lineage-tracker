"""The harness schema generator: what it must translate, and what it must refuse.

    python3 tools/tests/t_genschema.py

No server, no database, no network — like t_migration_0010.py, this runs a
tool directly. It needs nothing installed.

**Why this suite exists.** `tools/gen_harness_schema.py` is the one piece of
tooling here whose failures are invisible by construction. It turns the real
migrations into the harness schema, and everything it fails to translate is
simply absent: the suites that use the missing table or column then fail with
"no such table", which reads as a bug in the feature rather than a gap in the
generator. CLAUDE.md records four of those already — 0012's missing table,
0012's dropped default, 0019's lost nullability, and every REFERENCES clause.

Three more were found the day this suite was written, and they are the cases
below that matter most:

  1. **Single-quoted names were not read at all.** Every name was matched with
     a double-quote-only regex. Three migrations written with single quotes
     produced no output whatsoever and their tables never reached the harness.
  2. **`op.drop_column` was ignored**, so the harness kept columns production
     had dropped — the same divergence as a missing column, inverted.
  3. **Making the quotes permissive silently broke every STRING default.**
     The migrations write `sa.text("'Active'")`, with the SQL quoting inside
     the Python string, so a `["']` character class stops at the inner quote.
     Numeric defaults kept working, which is what made it dangerous: a fresh
     harness would have had NOT NULL columns with no default and failed
     somewhere unrelated.

The last one is the reason the final section exists. Synthetic fixtures prove
the rules; only a pass over the **real** migrations proves the generator
still produces the schema this project actually runs on.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)
GEN = os.path.join(TOOLS, "gen_harness_schema.py")
VERSIONS = os.path.join(ROOT, "alembic", "versions")

PASS, FAIL = [], []


def ck(label, cond, detail=""):
    (PASS if cond else FAIL).append(label)
    print(("  ok   " if cond else "  FAIL ") + label +
          (f"\n         {detail}" if detail and not cond else ""))


def gen(*sources):
    """Run the generator over migration source text. Returns (rc, out, err)."""
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, src in enumerate(sources):
            p = os.path.join(d, f"{9000 + i:04d}_fixture.py")
            open(p, "w").write(src)
            paths.append(p)
        r = subprocess.run([sys.executable, GEN] + paths,
                           capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr


def migration(body, down="    pass"):
    return f'''"""fixture"""
from alembic import op
import sqlalchemy as sa

revision = "9000"
down_revision = None


def upgrade():
{body}


def downgrade():
{down}
'''


print("-- names are read whichever quote style the migration used --")
for style, q in (("double", '"'), ("single", "'")):
    rc, out, err = gen(migration(
        f"    op.create_table({q}widget{q},\n"
        f"        sa.Column({q}widget_id{q}, sa.Text(), primary_key=True),\n"
        f"        sa.Column({q}label{q}, sa.Text(), nullable=False),\n"
        f"    )"))
    ck(f"a {style}-quoted create_table emits its table",
       rc == 0 and "CREATE TABLE widget" in out, f"rc={rc} out={out!r} err={err!r}")
    ck(f"and its columns ({style})",
       "widget_id TEXT PRIMARY KEY" in out and "label TEXT NOT NULL" in out, out)

print("\n-- defaults, the case that broke silently --")
rc, out, _ = gen(migration(
    '    op.create_table("thing",\n'
    '        sa.Column("name", sa.Text(), primary_key=True),\n'
    '        sa.Column("status", sa.Text(), nullable=False,\n'
    '                  server_default=sa.text("\'Active\'")),\n'
    '        sa.Column("count", sa.Integer(), nullable=False,\n'
    '                  server_default=sa.text("0")),\n'
    '        sa.Column("plain", sa.Text(), server_default="hi"),\n'
    '    )'))
ck("a STRING default survives with its SQL quoting",
   "status TEXT NOT NULL DEFAULT 'Active'" in out,
   "this is the regression that numeric defaults hide: " + out)
ck("a numeric default survives unquoted", "count INTEGER NOT NULL DEFAULT 0" in out, out)
ck("a bare server_default survives", "DEFAULT" in out and "plain" in out, out)

print("\n-- later migrations rewrite earlier CREATE TABLEs --")
created = migration(
    '    op.create_table("acct",\n'
    '        sa.Column("acct_id", sa.Text(), primary_key=True),\n'
    '        sa.Column("gone", sa.Text(), nullable=True),\n'
    '        sa.Column("tight", sa.Text(), nullable=False,\n'
    '                  server_default=sa.text("\'x\'")),\n'
    '    )')
dropped = migration('    op.drop_column("acct", "gone")')
relaxed = migration('    op.alter_column("acct", "tight", nullable=True)')
rc, out, _ = gen(created, dropped)
ck("a column a later migration drops is left out of the CREATE",
   rc == 0 and "gone" not in out, out)
ck("and the rest of the table is untouched", "acct_id TEXT PRIMARY KEY" in out, out)
rc, out, _ = gen(created, relaxed)
ck("a column a later migration relaxes loses NOT NULL",
   "tight TEXT" in out and "tight TEXT NOT NULL" not in out, out)
ck("and loses the default that went with it", "DEFAULT 'x'" not in out, out)

print("\n-- an added column that is later dropped emits nothing --")
rc, out, _ = gen(migration('    op.add_column("acct", sa.Column("temp", sa.Text()))'),
                 migration('    op.drop_column("acct", "temp")'))
ck("no ALTER TABLE ADD COLUMN for it", rc == 0 and "temp" not in out, out)

print("\n-- foreign keys --")
for style, q in (("double", '"'), ("single", "'")):
    rc, out, _ = gen(migration(
        f'    op.create_table({q}child{q},\n'
        f'        sa.Column({q}child_id{q}, sa.Text(), primary_key=True),\n'
        f'        sa.Column({q}parent{q}, sa.Text(),\n'
        f'                  sa.ForeignKey({q}parent.parent_id{q})),\n'
        f'    )'))
    ck(f"a {style}-quoted ForeignKey becomes REFERENCES",
       "parent TEXT REFERENCES parent(parent_id)" in out, out)

print("\n-- composite and autoincrement keys --")
rc, out, _ = gen(migration(
    '    op.create_table("pair",\n'
    '        sa.Column("a", sa.Text(), primary_key=True),\n'
    '        sa.Column("b", sa.Text(), primary_key=True),\n'
    '    )'))
ck("two primary keys become a table-level constraint",
   "PRIMARY KEY (a, b)" in out and "a TEXT PRIMARY KEY" not in out, out)
rc, out, _ = gen(migration(
    '    op.create_table("seq",\n'
    '        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),\n'
    '    )'))
ck("a single integer key stays inline with AUTOINCREMENT",
   "id INTEGER PRIMARY KEY AUTOINCREMENT" in out, out)

print("\n-- what it must refuse, loudly --")
rc, out, err = gen(migration('    op.execute("ALTER TABLE acct ADD COLUMN sneaky TEXT")'))
ck("raw ALTER TABLE in op.execute() exits non-zero", rc != 0, f"rc={rc}")
rc, out, err = gen(migration(
    '    op.execute("ALTER TABLE acct ADD COLUMN IF NOT EXISTS ok TEXT")'))
ck("but an idempotent catch-up is allowed through", rc == 0, f"rc={rc} err={err!r}")
rc, out, err = gen(migration('    op.alter_column("acct", "x", type_=sa.Integer())'))
ck("a type change exits non-zero", rc != 0, f"rc={rc}")
rc, out, err = gen(migration('    op.alter_column("acct", "x", nullable=False)'))
ck("tightening to NOT NULL exits non-zero", rc != 0, f"rc={rc}")

print("\n-- a dynamic table name is legitimate, not a failure --")
rc, out, err = gen(migration(
    '    for table in ("a", "b"):\n'
    '        op.add_column(table, sa.Column("created_by", sa.Integer()))'))
ck("op.add_column(table, ...) in a loop is skipped, not fatal",
   rc == 0, "0002 adds created_by this way; failing here would break the build")

print("\n-- and finally the real migrations, which is the only proof that counts --")
real = sorted(os.path.join(VERSIONS, f) for f in os.listdir(VERSIONS)
              if f[:4].isdigit() and f.endswith(".py"))
r = subprocess.run([sys.executable, GEN] + real, capture_output=True, text=True)
ck("the generator runs over every migration", r.returncode == 0, r.stderr[:400])
out = r.stdout
ck("every migration emitted something", out.count("CREATE TABLE") > 20,
   f"only {out.count('CREATE TABLE')} tables")
# Spot checks chosen because each one broke at some point.
for frag, why in [
    ("status TEXT NOT NULL DEFAULT 'Active'", "string default on system"),
    ("change_state TEXT NOT NULL DEFAULT 'unchanged'", "string default on task"),
    ("owner_id TEXT REFERENCES stakeholder(stakeholder_id)", "REFERENCES"),
    ("CREATE TABLE focus_category ", "a single-quoted migration's table"),
    ("REFERENCES focus_category(category_name)", "the link table's key"),
    ("PRIMARY KEY (entity_type, entity_id, category_name)", "composite key"),
]:
    ck(f"real schema keeps: {why}", frag in out, frag)
ck("and the column 0027 drops is gone from the system table",
   "focus_categories" not in out, "0025 added it, 0027 drops it")

print(f"\n  {len(PASS)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILURES:", FAIL)
sys.exit(1 if FAIL else 0)
