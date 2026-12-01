"""Frozen baseline, part 11 of 20.

Tables: announcements, attendance_records.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_11'
down_revision = '0001_baseline_part_10'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('announcements',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=240), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('category', sa.String(length=40), nullable=False),
        sa.Column('pinned', sa.Boolean(), nullable=False),
        sa.Column('audience', sa.String(length=20), nullable=False),
        sa.Column('audience_ref', sa.String(length=120), nullable=True),
        sa.Column('published_on', sa.Date(), nullable=False),
        sa.Column('expires_on', sa.Date(), nullable=True),
        sa.Column('author_id', sa.Integer(), nullable=True),
        sa.Column('author_name', sa.String(length=160), nullable=True),
        sa.Column('is_published', sa.Boolean(), nullable=False),
        sa.Column('views', sa.Integer(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['author_id'], ['users.id'],
                                name=op.f('fk_announcements_author_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_announcements_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_announcements'))
    )
    op.create_index(op.f('ix_announcements_organisation_id'), 'announcements', ['organisation_id'],
                    unique=False)

    op.create_table('attendance_records',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('work_date', sa.Date(), nullable=False),
        sa.Column('check_in', sa.Time(), nullable=True),
        sa.Column('check_out', sa.Time(), nullable=True),
        sa.Column('hours_worked', sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column('overtime_hours', sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column('late_minutes', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('source', sa.String(length=30), nullable=False),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('regularised_by_id', sa.Integer(), nullable=True),
        sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_attendance_records_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_attendance_records_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['regularised_by_id'], ['users.id'],
                                name=op.f('fk_attendance_records_regularised_by_id_users'),
                                ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_attendance_records')),
        sa.UniqueConstraint('employee_id', 'work_date', name='uq_attendance_employee_date')
    )
    op.create_index('ix_attendance_org_date', 'attendance_records',
                    ['organisation_id', 'work_date'], unique=False)
    op.create_index('ix_attendance_org_status_date', 'attendance_records',
                    ['organisation_id', 'status', 'work_date'], unique=False)
    op.create_index(op.f('ix_attendance_records_employee_id'), 'attendance_records',
                    ['employee_id'], unique=False)
    op.create_index(op.f('ix_attendance_records_organisation_id'), 'attendance_records',
                    ['organisation_id'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
