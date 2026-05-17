"""Add log_sources and metric_targets tables

Revision ID: 0002_add_log_sources_and_metric_targets
Revises: 0001_initial_management_schema
Create Date: 2026-05-17 22:35:00
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "0002_add_log_sources_and_metric_targets"
down_revision = "0001_initial_management_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "log_sources",
        sa.Column("application_id", sa.Uuid(), nullable=False),
        sa.Column("environment_id", sa.Uuid(), nullable=False),
        sa.Column("source_type", sa.String(length=60), nullable=False),
        sa.Column("path_or_selector", sa.String(length=500), nullable=False),
        sa.Column("labels", sa.JSON(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["environment_id"], ["environments.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_log_sources_application_id"), "log_sources", ["application_id"], unique=False)
    op.create_index(op.f("ix_log_sources_environment_id"), "log_sources", ["environment_id"], unique=False)
    op.create_index(op.f("ix_log_sources_source_type"), "log_sources", ["source_type"], unique=False)

    op.create_table(
        "metric_targets",
        sa.Column("application_id", sa.Uuid(), nullable=False),
        sa.Column("environment_id", sa.Uuid(), nullable=False),
        sa.Column("job_name", sa.String(length=120), nullable=False),
        sa.Column("target", sa.String(length=400), nullable=False),
        sa.Column("labels", sa.JSON(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["application_id"], ["applications.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["environment_id"], ["environments.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_metric_targets_application_id"), "metric_targets", ["application_id"], unique=False)
    op.create_index(op.f("ix_metric_targets_environment_id"), "metric_targets", ["environment_id"], unique=False)
    op.create_index(op.f("ix_metric_targets_job_name"), "metric_targets", ["job_name"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_metric_targets_job_name"), table_name="metric_targets")
    op.drop_index(op.f("ix_metric_targets_environment_id"), table_name="metric_targets")
    op.drop_index(op.f("ix_metric_targets_application_id"), table_name="metric_targets")
    op.drop_table("metric_targets")

    op.drop_index(op.f("ix_log_sources_source_type"), table_name="log_sources")
    op.drop_index(op.f("ix_log_sources_environment_id"), table_name="log_sources")
    op.drop_index(op.f("ix_log_sources_application_id"), table_name="log_sources")
    op.drop_table("log_sources")
