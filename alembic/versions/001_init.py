"""init migration

Revision ID: init
Revises:
Create Date: 2024-01-21 10:00:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create prices table
    op.create_table(
        "prices",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ticker", sa.String(), nullable=False),
        sa.Column("price", sa.Float(), nullable=False),
        sa.Column("timestamp", sa.BigInteger(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create indexes
    op.create_index(op.f("ix_prices_id"), "prices", ["id"], unique=False)
    op.create_index(op.f("ix_prices_ticker"), "prices", ["ticker"], unique=False)
    op.create_index(op.f("ix_prices_timestamp"), "prices", ["timestamp"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_prices_timestamp"), table_name="prices")
    op.drop_index(op.f("ix_prices_ticker"), table_name="prices")
    op.drop_index(op.f("ix_prices_id"), table_name="prices")
    op.drop_table("prices")
