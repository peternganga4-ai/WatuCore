"""Employee attendance correction requests.

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0008_attendance_corrections'
down_revision = '0007_announcement_comments'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('attendance_corrections',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('attendance_record_id', sa.Integer(), nullable=True),
        sa.Column('work_date', sa.Date(), nullable=False),
        sa.Column('kind', sa.String(length=30), nullable=False),
        sa.Column('requested_check_in', sa.Time(), nullable=True),
        sa.Column('requested_check_out', sa.Time(), nullable=True),
        sa.Column('reason', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('original_check_in', sa.Time(), nullable=True),
        sa.Column('original_check_out', sa.Time(), nullable=True),
        sa.Column('original_status', sa.String(length=30), nullable=True),
        sa.Column('requested_by_id', sa.Integer(), nullable=True),
        sa.Column('reviewed_by_id', sa.Integer(), nullable=True),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('review_note', sa.String(length=500), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(
            ['attendance_record_id'],
            ['attendance_records.id'],
            name=op.f('fk_attendance_corrections_attendance_record_id_attendance_records'),
            ondelete='SET NULL'
        ),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_attendance_corrections_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(
            ['organisation_id'],
            ['organisations.id'],
            name=op.f('fk_attendance_corrections_organisation_id_organisations'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(['requested_by_id'], ['users.id'],
                                name=op.f('fk_attendance_corrections_requested_by_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['reviewed_by_id'], ['users.id'],
                                name=op.f('fk_attendance_corrections_reviewed_by_id_users'),
                                ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_attendance_corrections'))
    )

    op.create_index('ix_attendance_corrections_employee_date', 'attendance_corrections',
                    ['employee_id', 'work_date'], unique=False)
    op.create_index(op.f('ix_attendance_corrections_employee_id'), 'attendance_corrections',
                    ['employee_id'], unique=False)
    op.create_index('ix_attendance_corrections_org_status', 'attendance_corrections',
                    ['organisation_id', 'status'], unique=False)
    op.create_index(op.f('ix_attendance_corrections_organisation_id'), 'attendance_corrections',
                    ['organisation_id'], unique=False)


def downgrade():
    op.drop_table('attendance_corrections')
