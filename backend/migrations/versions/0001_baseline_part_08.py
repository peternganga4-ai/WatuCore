"""Frozen baseline, part 8 of 20.

Tables: leave_balances.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_08'
down_revision = '0001_baseline_part_07'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('leave_balances',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('leave_type_id', sa.Integer(), nullable=False),
        sa.Column('leave_year', sa.Integer(), nullable=False),
        sa.Column('entitled_days', sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column('carried_over_days', sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column('taken_days', sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column('pending_days', sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_leave_balances_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['leave_type_id'], ['leave_types.id'],
                                name=op.f('fk_leave_balances_leave_type_id_leave_types'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_leave_balances_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_leave_balances')),
        sa.UniqueConstraint('employee_id', 'leave_type_id', 'leave_year',
                            name='uq_balance_employee_type_year')
    )
    op.create_index(op.f('ix_leave_balances_employee_id'), 'leave_balances', ['employee_id'],
                    unique=False)
    op.create_index(op.f('ix_leave_balances_leave_type_id'), 'leave_balances', ['leave_type_id'],
                    unique=False)
    op.create_index(op.f('ix_leave_balances_organisation_id'), 'leave_balances',
                    ['organisation_id'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
