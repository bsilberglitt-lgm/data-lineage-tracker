"""The focus category list, maintained in Preferences.

PROTOTYPE, still — see migration 0025 and the block in static/index.html.
0025 made the ASSIGNMENTS real data while the list itself stayed a constant
in the source. This makes the list real too, so adding a category is a thing
a SuperAdmin does rather than a code edit.

Shaped exactly like `system_type` and `task_type`, because it is the same
kind of thing: a short controlled list one role owns, referenced by NAME
from the records that use it. Following that pattern means a rename
cascades and a delete is refused while anything still uses it, which is
what those two already do and what people will expect here.

The one thing this list has that the other two do not: a record holds
SEVERAL of these, as a comma-separated list in one column. So a category
name may not contain a comma — the API refuses one — and a rename has to
rewrite each element of every list rather than a whole column value. That
is the cost of 0025's shortcut, paid here, and it is the strongest argument
for the join table the real feature should have.

Revision ID: 0026
Revises: 0025
"""
from alembic import op
import sqlalchemy as sa

revision = "0026"
down_revision = "0025"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "focus_category",
        sa.Column("category_name", sa.Text(), primary_key=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False,
                  server_default=sa.text("0")),
        sa.Column("created_date", sa.Text(), nullable=True),
        sa.Column("updated_date", sa.Text(), nullable=True),
        sa.Column("updated_by", sa.Integer(), nullable=True),
    )


def downgrade():
    op.drop_table("focus_category")
