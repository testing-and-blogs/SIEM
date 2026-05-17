"""Add idempotency key to provisioning tasks

Revision ID: 0003_add_provisioning_task_idempotency_key
Revises: 0002_add_log_sources_and_metric_targets
Create Date: 2026-05-18 00:18:00
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0003_add_provisioning_task_idempotency_key"
down_revision = "0002_add_log_sources_and_metric_targets"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("provisioning_tasks", sa.Column("idempotency_key", sa.String(length=128), nullable=True))
    op.create_index(
        op.f("ix_provisioning_tasks_idempotency_key"),
        "provisioning_tasks",
        ["idempotency_key"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_provisioning_tasks_idempotency_key"), table_name="provisioning_tasks")
    op.drop_column("provisioning_tasks", "idempotency_key")
