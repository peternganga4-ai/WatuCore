"""Frozen baseline, part 14 of 20.

Tables: job_postings.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_14'
down_revision = '0001_baseline_part_13'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('job_postings',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('reference', sa.String(length=40), nullable=True),
        sa.Column('title', sa.String(length=160), nullable=False),
        sa.Column('department_id', sa.Integer(), nullable=True),
        sa.Column('location', sa.String(length=160), nullable=True),
        sa.Column('employment_type', sa.String(length=30), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('requirements', sa.Text(), nullable=True),
        sa.Column('salary_min', sa.BigInteger(), nullable=True),
        sa.Column('salary_max', sa.BigInteger(), nullable=True),
        sa.Column('salary_text', sa.String(length=120), nullable=True),
        sa.Column('positions_available', sa.Integer(), nullable=False),
        sa.Column('deadline', sa.Date(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('posted_on', sa.Date(), nullable=True),
        sa.Column('closed_on', sa.Date(), nullable=True),
        sa.Column('hiring_manager_id', sa.Integer(), nullable=True),
        sa.Column('hiring_manager_name', sa.String(length=160), nullable=True),
        sa.Column('created_by_id', sa.Integer(), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['created_by_id'], ['users.id'],
                                name=op.f('fk_job_postings_created_by_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id'],
                                name=op.f('fk_job_postings_department_id_departments'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['hiring_manager_id'], ['employees.id'],
                                name=op.f('fk_job_postings_hiring_manager_id_employees'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_job_postings_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_job_postings')),
        sa.UniqueConstraint('organisation_id', 'reference', name='uq_job_org_reference')
    )
    op.create_index(op.f('ix_job_postings_department_id'), 'job_postings', ['department_id'],
                    unique=False)
    op.create_index(op.f('ix_job_postings_organisation_id'), 'job_postings', ['organisation_id'],
                    unique=False)
    op.create_index(op.f('ix_job_postings_status'), 'job_postings', ['status'], unique=False)
    op.create_index('ix_jobs_org_status', 'job_postings', ['organisation_id', 'status'],
                    unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
