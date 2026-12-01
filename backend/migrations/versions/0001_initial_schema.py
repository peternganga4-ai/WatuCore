"""Frozen baseline, part 20 of 20.

Tables: interviews.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial_schema'
down_revision = '0001_baseline_part_19'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('interviews',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('application_id', sa.Integer(), nullable=False),
        sa.Column('interview_type', sa.String(length=60), nullable=False),
        sa.Column('scheduled_date', sa.Date(), nullable=False),
        sa.Column('scheduled_time', sa.Time(), nullable=True),
        sa.Column('duration_minutes', sa.Integer(), nullable=False),
        sa.Column('mode', sa.String(length=80), nullable=True),
        sa.Column('location', sa.String(length=200), nullable=True),
        sa.Column('panel', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('feedback', sa.Text(), nullable=True),
        sa.Column('rating', sa.Numeric(precision=3, scale=1), nullable=True),
        sa.Column('created_by_id', sa.Integer(), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['application_id'], ['applications.id'],
                                name=op.f('fk_interviews_application_id_applications'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['created_by_id'], ['users.id'],
                                name=op.f('fk_interviews_created_by_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_interviews_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_interviews'))
    )
    op.create_index(op.f('ix_interviews_application_id'), 'interviews', ['application_id'],
                    unique=False)
    op.create_index('ix_interviews_org_date', 'interviews', ['organisation_id', 'scheduled_date'],
                    unique=False)
    op.create_index(op.f('ix_interviews_organisation_id'), 'interviews', ['organisation_id'],
                    unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
