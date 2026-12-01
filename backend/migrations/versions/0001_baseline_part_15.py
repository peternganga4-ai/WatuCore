"""Frozen baseline, part 15 of 20.

Tables: leave_requests.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_15'
down_revision = '0001_baseline_part_14'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('leave_requests',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('leave_type_id', sa.Integer(), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=False),
        sa.Column('days', sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('handover', sa.Text(), nullable=True),
        sa.Column('attachment', sa.String(length=500), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('applied_on', sa.Date(), nullable=False),
        sa.Column('approver_id', sa.Integer(), nullable=True),
        sa.Column('decided_by_user_id', sa.Integer(), nullable=True),
        sa.Column('decided_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('decision_comment', sa.Text(), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['approver_id'], ['employees.id'],
                                name=op.f('fk_leave_requests_approver_id_employees'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['decided_by_user_id'], ['users.id'],
                                name=op.f('fk_leave_requests_decided_by_user_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_leave_requests_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['leave_type_id'], ['leave_types.id'],
                                name=op.f('fk_leave_requests_leave_type_id_leave_types'),
                                ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_leave_requests_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_leave_requests'))
    )
    op.create_index('ix_leave_org_dates', 'leave_requests',
                    ['organisation_id', 'start_date', 'end_date'], unique=False)
    op.create_index('ix_leave_org_status', 'leave_requests', ['organisation_id', 'status'],
                    unique=False)
    op.create_index(op.f('ix_leave_requests_approver_id'), 'leave_requests', ['approver_id'],
                    unique=False)
    op.create_index(op.f('ix_leave_requests_employee_id'), 'leave_requests', ['employee_id'],
                    unique=False)
    op.create_index(op.f('ix_leave_requests_leave_type_id'), 'leave_requests', ['leave_type_id'],
                    unique=False)
    op.create_index(op.f('ix_leave_requests_organisation_id'), 'leave_requests',
                    ['organisation_id'], unique=False)
    op.create_index(op.f('ix_leave_requests_status'), 'leave_requests', ['status'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
