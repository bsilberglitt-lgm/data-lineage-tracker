"""Focus categories on systems and data flows.

PROTOTYPE. This supports the category focus mode in the diagram, which is
still an experiment — see the PROTOTYPE block in static/index.html. It is
here rather than in a blob of preferences because the question "what kind
of data is this" is a property of the record, and the moment it lives
anywhere else it starts disagreeing with the record it describes.

One TEXT column per table holding a comma-separated list of category keys,
not a join table. That is the deliberate shortcut: the real feature needs
a `focus_category` table a SuperAdmin maintains, with a join table per
record type and a foreign key that stops a typo becoming a category. This
is enough to tag the records by hand and see whether the idea is worth
that, and it is cheap to throw away.

What the real one has to add, so the shortcut is not mistaken for a design:
renaming a category has to rewrite every row here, nothing stops a key that
matches no category, and there is no ordering or color.

Revision ID: 0025
Revises: 0024
"""
from alembic import op
import sqlalchemy as sa

revision = "0025"
down_revision = "0024"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("system",
                  sa.Column("focus_categories", sa.Text(), nullable=True))
    op.add_column("data_flow",
                  sa.Column("focus_categories", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("data_flow", "focus_categories")
    op.drop_column("system", "focus_categories")
