"""Sources, dates per chronology, statements in layers, readings of prophecy

Tables that nothing uses any more (see RETIRED in env.py) are left in place, because they may
hold rows added by hand.

Revision ID: 002
Revises: 001_initial_schema
"""

import sqlalchemy as sa
from alembic import op

revision = "002"
down_revision = "001_initial_schema"
branch_labels = None
depends_on = None


def _id():
    return sa.Column("id", sa.Integer(), primary_key=True)


def upgrade() -> None:
    # Migration 001 covered this column twice, with a constraint and an ordinary index.
    op.drop_constraint("patterns_name_key", "patterns")
    op.drop_index("ix_patterns_name", "patterns")
    op.create_index("ix_patterns_name", "patterns", ["name"], unique=True)

    op.add_column("chronology_events", sa.Column("slug", sa.String(100), nullable=True))
    op.create_unique_constraint("chronology_events_slug_key", "chronology_events", ["slug"])

    op.create_table(
        "sources",
        _id(),
        sa.Column("key", sa.String(50), nullable=False, unique=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("author", sa.String(255)),
        sa.Column("year", sa.Integer()),
        sa.Column("kind", sa.String(50), nullable=False),
        sa.Column("url", sa.String(500)),
        sa.Column("license", sa.String(255)),
        sa.Column("note", sa.Text()),
    )
    op.create_table(
        "event_dates",
        _id(),
        sa.Column("event_id", sa.Integer(), sa.ForeignKey("chronology_events.id"), nullable=False),
        sa.Column("chronology", sa.String(20), nullable=False),
        sa.Column("year_start", sa.Integer(), nullable=False),
        sa.Column("year_end", sa.Integer()),
        sa.Column("year_min", sa.Integer()),
        sa.Column("year_max", sa.Integer()),
        sa.Column("basis", sa.Text()),
        sa.Column("annals_entry", sa.Integer()),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id"), nullable=False),
        sa.UniqueConstraint("event_id", "chronology"),
    )
    op.create_table(
        "event_statements",
        _id(),
        sa.Column("event_id", sa.Integer(), sa.ForeignKey("chronology_events.id"), nullable=False),
        sa.Column("layer", sa.String(20), nullable=False),
        sa.Column("tradition", sa.String(100)),
        sa.Column("statement", sa.Text(), nullable=False),
        sa.Column("citation", sa.String(255)),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id")),
    )
    op.create_index("ix_event_statements_event_id", "event_statements", ["event_id"])
    op.create_table(
        "prophecy_interpretations",
        _id(),
        sa.Column("prophecy_id", sa.Integer(), sa.ForeignKey("prophecy_texts.id"), nullable=False),
        sa.Column("tradition", sa.String(100), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("spans", sa.JSON(), nullable=False),
        sa.Column("source_id", sa.Integer(), sa.ForeignKey("sources.id"), nullable=False),
        sa.UniqueConstraint("prophecy_id", "tradition"),
    )
    op.add_column(
        "prophecy_fulfillments",
        sa.Column("interpretation_id", sa.Integer(), sa.ForeignKey("prophecy_interpretations.id")),
    )
    op.create_index(
        "ix_prophecy_fulfillments_interpretation_id", "prophecy_fulfillments", ["interpretation_id"]
    )


def downgrade() -> None:
    # Links that belong to a reading have no meaning without it.
    op.execute("DELETE FROM prophecy_fulfillments WHERE interpretation_id IS NOT NULL")
    op.drop_index("ix_prophecy_fulfillments_interpretation_id", "prophecy_fulfillments")
    op.drop_column("prophecy_fulfillments", "interpretation_id")
    for table in ("prophecy_interpretations", "event_statements", "event_dates", "sources"):
        op.drop_table(table)
    op.drop_constraint("chronology_events_slug_key", "chronology_events")
    op.drop_column("chronology_events", "slug")
    op.drop_index("ix_patterns_name", "patterns")
    op.create_index("ix_patterns_name", "patterns", ["name"])
    op.create_unique_constraint("patterns_name_key", "patterns", ["name"])
