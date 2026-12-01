"""Frozen baseline, part 3 of 20.

Tables: review_cycles, statutory_schemes.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_03'
down_revision = '0001_baseline_part_02'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('review_cycles',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=60), nullable=False),
        sa.Column('starts_on', sa.Date(), nullable=False),
        sa.Column('ends_on', sa.Date(), nullable=False),
        sa.Column('due_on', sa.Date(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_review_cycles_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_review_cycles')),
        sa.UniqueConstraint('organisation_id', 'name', name='uq_cycle_org_name')
    )
    op.create_index(op.f('ix_review_cycles_organisation_id'), 'review_cycles', ['organisation_id'],
                    unique=False)

    op.create_table('statutory_schemes',
        sa.Column('organisation_id', sa.Integer(), nullable=True),
        sa.Column('code', sa.String(length=30), nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('jurisdiction', sa.String(length=20), nullable=False),
        sa.Column('version', sa.String(length=30), nullable=False),
        sa.Column('effective_from', sa.Date(), nullable=False),
        sa.Column('effective_to', sa.Date(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('method', sa.String(length=30), nullable=False),
        sa.Column('employee_rate', sa.Numeric(precision=6, scale=4), nullable=True),
        sa.Column('employer_rate', sa.Numeric(precision=6, scale=4), nullable=True),
        sa.Column('rules', sa.JSON(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('source_reference', sa.String(length=300), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_statutory_schemes_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_statutory_schemes')),
        sa.UniqueConstraint('organisation_id', 'code', 'version',
                            name='uq_scheme_org_code_version')
    )
    op.create_index('ix_scheme_effective', 'statutory_schemes', ['code', 'effective_from'],
                    unique=False)
    op.create_index(op.f('ix_statutory_schemes_code'), 'statutory_schemes', ['code'], unique=False)
    op.create_index(op.f('ix_statutory_schemes_organisation_id'), 'statutory_schemes',
                    ['organisation_id'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
