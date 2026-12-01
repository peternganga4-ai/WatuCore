"""Frozen baseline, part 1 of 20.

Tables: organisations, plans, departments.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_01'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('organisations',
        sa.Column('name', sa.String(length=160), nullable=False),
        sa.Column('slug', sa.String(length=60), nullable=False),
        sa.Column('legal_name', sa.String(length=200), nullable=True),
        sa.Column('industry', sa.String(length=120), nullable=True),
        sa.Column('kra_pin', sa.String(length=30), nullable=True),
        sa.Column('registration_no', sa.String(length=60), nullable=True),
        sa.Column('address', sa.String(length=300), nullable=True),
        sa.Column('phone', sa.String(length=40), nullable=True),
        sa.Column('email', sa.String(length=180), nullable=True),
        sa.Column('website', sa.String(length=180), nullable=True),
        sa.Column('logo', sa.String(length=500), nullable=True),
        sa.Column('plan', sa.String(length=40), nullable=False),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('health', sa.String(length=30), nullable=False),
        sa.Column('seats', sa.Integer(), nullable=False),
        sa.Column('mrr', sa.Integer(), nullable=False),
        sa.Column('renewal_date', sa.Date(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('settings', sa.JSON(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.CheckConstraint('seats >= 0', name=op.f('ck_organisations_seats_non_negative')),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_organisations'))
    )
    op.create_index(op.f('ix_organisations_slug'), 'organisations', ['slug'], unique=True)
    op.create_index('ix_organisations_status', 'organisations', ['status'], unique=False)

    op.create_table('plans',
        sa.Column('code', sa.String(length=40), nullable=False),
        sa.Column('name', sa.String(length=80), nullable=False),
        sa.Column('price_per_employee', sa.BigInteger(), nullable=False),
        sa.Column('currency', sa.String(length=3), nullable=False),
        sa.Column('billing_cycle', sa.String(length=20), nullable=False),
        sa.Column('employee_cap', sa.Integer(), nullable=True),
        sa.Column('features', sa.JSON(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_plans')),
        sa.UniqueConstraint('code', name=op.f('uq_plans_code'))
    )

    op.create_table('departments',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('code', sa.String(length=20), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('color', sa.String(length=20), nullable=False),
        sa.Column('head_employee_id', sa.Integer(), nullable=True),
        sa.Column('cost_centre', sa.String(length=40), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_departments_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_departments')),
        sa.UniqueConstraint('organisation_id', 'name', name='uq_department_org_name')
    )
    op.create_index(op.f('ix_departments_organisation_id'), 'departments', ['organisation_id'],
                    unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
