"""Frozen baseline, part 5 of 20.

Tables: positions, work_schedules.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_05'
down_revision = '0001_baseline_part_04'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('positions',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('department_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=160), nullable=False),
        sa.Column('grade', sa.String(length=40), nullable=True),
        sa.Column('min_salary', sa.BigInteger(), nullable=True),
        sa.Column('max_salary', sa.BigInteger(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.CheckConstraint('min_salary IS NULL OR max_salary IS NULL OR min_salary <= max_salary',
                           name=op.f('ck_positions_salary_range_valid')),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id'],
                                name=op.f('fk_positions_department_id_departments'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_positions_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_positions')),
        sa.UniqueConstraint('organisation_id', 'department_id', 'title',
                            name='uq_position_org_dept_title')
    )
    op.create_index(op.f('ix_positions_department_id'), 'positions', ['department_id'],
                    unique=False)
    op.create_index(op.f('ix_positions_organisation_id'), 'positions', ['organisation_id'],
                    unique=False)

    op.create_table('work_schedules',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('department_id', sa.Integer(), nullable=True),
        sa.Column('name', sa.String(length=80), nullable=False),
        sa.Column('start_time', sa.Time(), nullable=False),
        sa.Column('end_time', sa.Time(), nullable=False),
        sa.Column('grace_minutes', sa.Integer(), nullable=False),
        sa.Column('daily_hours', sa.Numeric(precision=4, scale=2), nullable=False),
        sa.Column('work_days', sa.JSON(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id'],
                                name=op.f('fk_work_schedules_department_id_departments'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_work_schedules_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_work_schedules')),
        sa.UniqueConstraint('organisation_id', 'department_id', 'name', name='uq_schedule_scope')
    )
    op.create_index(op.f('ix_work_schedules_organisation_id'), 'work_schedules',
                    ['organisation_id'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
