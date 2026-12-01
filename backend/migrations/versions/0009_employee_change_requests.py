"""Requests to change HR-controlled employee details.

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0009_employee_change_requests'
down_revision = '0008_attendance_corrections'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('employee_change_requests',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('field', sa.String(length=40), nullable=False),
        sa.Column('current_value', sa.Text(), nullable=True),
        sa.Column('requested_value', sa.Text(), nullable=True),
        sa.Column('reason', sa.String(length=500), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('requested_by_id', sa.Integer(), nullable=True),
        sa.Column('reviewed_by_id', sa.Integer(), nullable=True),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('review_note', sa.String(length=500), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_employee_change_requests_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(
            ['organisation_id'],
            ['organisations.id'],
            name=op.f('fk_employee_change_requests_organisation_id_organisations'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(['requested_by_id'], ['users.id'],
                                name=op.f('fk_employee_change_requests_requested_by_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['reviewed_by_id'], ['users.id'],
                                name=op.f('fk_employee_change_requests_reviewed_by_id_users'),
                                ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_employee_change_requests'))
    )

    op.create_index(op.f('ix_employee_change_requests_employee_id'), 'employee_change_requests',
                    ['employee_id'], unique=False)
    op.create_index('ix_employee_change_requests_org_status', 'employee_change_requests',
                    ['organisation_id', 'status'], unique=False)
    op.create_index(op.f('ix_employee_change_requests_organisation_id'),
                    'employee_change_requests', ['organisation_id'], unique=False)


def downgrade():
    op.drop_table('employee_change_requests')
