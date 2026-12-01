"""Frozen baseline, part 2 of 20.

Tables: integrations, leave_types, payroll_components.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_02'
down_revision = '0001_baseline_part_01'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('integrations',
        sa.Column('organisation_id', sa.Integer(), nullable=True),
        sa.Column('key', sa.String(length=60), nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('category', sa.String(length=60), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_connected', sa.Boolean(), nullable=False),
        sa.Column('secret_reference', sa.String(length=200), nullable=True),
        sa.Column('config', sa.JSON(), nullable=False),
        sa.Column('last_synced_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_integrations_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_integrations')),
        sa.UniqueConstraint('organisation_id', 'key', name='uq_integration_org_key')
    )
    op.create_index(op.f('ix_integrations_organisation_id'), 'integrations', ['organisation_id'],
                    unique=False)

    op.create_table('leave_types',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=60), nullable=False),
        sa.Column('entitlement_days', sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column('is_paid', sa.Boolean(), nullable=False),
        sa.Column('carry_over', sa.Boolean(), nullable=False),
        sa.Column('max_carry_over_days', sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column('notice_days', sa.Integer(), nullable=False),
        sa.Column('requires_attachment', sa.Boolean(), nullable=False),
        sa.Column('is_statutory', sa.Boolean(), nullable=False),
        sa.Column('color', sa.String(length=20), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_leave_types_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_leave_types')),
        sa.UniqueConstraint('organisation_id', 'name', name='uq_leave_type_org_name')
    )
    op.create_index(op.f('ix_leave_types_organisation_id'), 'leave_types', ['organisation_id'],
                    unique=False)

    op.create_table('payroll_components',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('code', sa.String(length=40), nullable=False),
        sa.Column('kind', sa.String(length=20), nullable=False),
        sa.Column('builtin_code', sa.String(length=30), nullable=True),
        sa.Column('calculation', sa.String(length=30), nullable=False),
        sa.Column('amount', sa.BigInteger(), nullable=False),
        sa.Column('percent', sa.Numeric(precision=6, scale=4), nullable=False),
        sa.Column('taxable', sa.Boolean(), nullable=False),
        sa.Column('enabled', sa.Boolean(), nullable=False),
        sa.Column('display_order', sa.Integer(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_payroll_components_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_payroll_components')),
        sa.UniqueConstraint('organisation_id', 'code', name='uq_component_org_code')
    )
    op.create_index(op.f('ix_payroll_components_organisation_id'), 'payroll_components',
                    ['organisation_id'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
