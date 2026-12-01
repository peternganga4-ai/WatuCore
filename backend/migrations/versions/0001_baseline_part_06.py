"""Frozen baseline, part 6 of 20.

Tables: employees.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_06'
down_revision = '0001_baseline_part_05'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('employees',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_number', sa.String(length=40), nullable=False),
        sa.Column('first_name', sa.String(length=80), nullable=False),
        sa.Column('last_name', sa.String(length=80), nullable=False),
        sa.Column('email', sa.String(length=180), nullable=False),
        sa.Column('phone', sa.String(length=40), nullable=True),
        sa.Column('department_id', sa.Integer(), nullable=True),
        sa.Column('position_id', sa.Integer(), nullable=True),
        sa.Column('position_title', sa.String(length=160), nullable=True),
        sa.Column('employment_type', sa.String(length=30), nullable=False),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('joining_date', sa.Date(), nullable=True),
        sa.Column('probation_end', sa.Date(), nullable=True),
        sa.Column('exit_date', sa.Date(), nullable=True),
        sa.Column('contract_type', sa.String(length=60), nullable=True),
        sa.Column('manager_id', sa.Integer(), nullable=True),
        sa.Column('manager_name', sa.String(length=160), nullable=True),
        sa.Column('location', sa.String(length=160), nullable=True),
        sa.Column('skills', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('avatar', sa.String(length=500), nullable=True),
        sa.Column('score', sa.Float(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('gender', sa.String(length=30), nullable=True),
        sa.Column('dob', sa.Date(), nullable=True),
        sa.Column('nationality', sa.String(length=80), nullable=True),
        sa.Column('national_id', sa.String(length=40), nullable=True),
        sa.Column('kra_pin', sa.String(length=30), nullable=True),
        sa.Column('nssf_number', sa.String(length=40), nullable=True),
        sa.Column('sha_number', sa.String(length=40), nullable=True),
        sa.Column('address', sa.String(length=300), nullable=True),
        sa.Column('county', sa.String(length=80), nullable=True),
        sa.Column('emergency_name', sa.String(length=160), nullable=True),
        sa.Column('emergency_relationship', sa.String(length=60), nullable=True),
        sa.Column('emergency_phone', sa.String(length=40), nullable=True),
        sa.Column('basic_salary', sa.BigInteger(), nullable=False),
        sa.Column('allowances', sa.BigInteger(), nullable=False),
        sa.Column('salary_frequency', sa.String(length=30), nullable=False),
        sa.Column('bank_name', sa.String(length=120), nullable=True),
        sa.Column('bank_account', sa.String(length=60), nullable=True),
        sa.Column('benefits', sa.Text(), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.CheckConstraint('allowances >= 0', name=op.f('ck_employees_allowances_non_negative')),
        sa.CheckConstraint('basic_salary >= 0',
                           name=op.f('ck_employees_basic_salary_non_negative')),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id'],
                                name=op.f('fk_employees_department_id_departments'),
                                ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['manager_id'], ['employees.id'],
                                name=op.f('fk_employees_manager_id_employees'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_employees_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['position_id'], ['positions.id'],
                                name=op.f('fk_employees_position_id_positions'),
                                ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_employees')),
        sa.UniqueConstraint('organisation_id', 'email', name='uq_employee_org_email'),
        sa.UniqueConstraint('organisation_id', 'employee_number', name='uq_employee_org_number')
    )


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
