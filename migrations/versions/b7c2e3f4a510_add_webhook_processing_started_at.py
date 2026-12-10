
"""add webhook processing started timestamp

Revision ID: b7c2e3f4a510
Revises: 0142e9678949
"""

from alembic import op
import sqlalchemy as sa


revision = "b7c2e3f4a510"
down_revision = "0142e9678949"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "webhook_events",
        sa.Column(
            "processing_started_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )

    # Existing processing events receive a recovery timestamp.
    op.execute(
        """
        UPDATE webhook_events
        SET processing_started_at = received_at
        WHERE status = 'processing'
          AND processing_started_at IS NULL
        """
    )


def downgrade() -> None:
    op.drop_column(
        "webhook_events",
        "processing_started_at",
    )
