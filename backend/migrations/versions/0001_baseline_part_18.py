"""Frozen baseline, part 18 of 20.

Tables: applications.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_18'
down_revision = '0001_baseline_part_17'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('applications',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('job_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=160), nullable=False),
        sa.Column('email', sa.String(length=180), nullable=False),
        sa.Column('phone', sa.String(length=40), nullable=True),
        sa.Column('location', sa.String(length=120), nullable=True),
        sa.Column('experience', sa.String(length=60), nullable=True),
        sa.Column('current_employer', sa.String(length=160), nullable=True),
        sa.Column('expected_salary', sa.BigInteger(), nullable=True),
        sa.Column('resume_url', sa.String(length=500), nullable=True),
        sa.Column('cover_letter', sa.Text(), nullable=True),
        sa.Column('source', sa.String(length=40), nullable=False),
        sa.Column('stage', sa.String(length=20), nullable=False),
        sa.Column('score', sa.Numeric(precision=3, scale=1), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('applied_on', sa.Date(), nullable=False),
        sa.Column('stage_changed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('rejected_reason', sa.Text(), nullable=True),
        sa.Column('hired_employee_id', sa.Integer(), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['hired_employee_id'], ['employees.id'],
                                name=op.f('fk_applications_hired_employee_id_employees'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['job_id'], ['job_postings.id'],
                                name=op.f('fk_applications_job_id_job_postings'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_applications_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_applications')),
        sa.UniqueConstraint('job_id', 'email', name='uq_application_job_email')
    )
    op.create_index(op.f('ix_applications_job_id'), 'applications', ['job_id'], unique=False)
    op.create_index('ix_applications_org_stage', 'applications', ['organisation_id', 'stage'],
                    unique=False)
    op.create_index(op.f('ix_applications_organisation_id'), 'applications', ['organisation_id'],
                    unique=False)
    op.create_index(op.f('ix_applications_stage'), 'applications', ['stage'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
