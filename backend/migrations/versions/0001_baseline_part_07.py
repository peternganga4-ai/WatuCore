"""Frozen baseline, part 7 of 20.

Tables: employees (indexes), employee_components.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_07'
down_revision = '0001_baseline_part_06'
branch_labels = None
depends_on = None


def upgrade():
    op.create_index(op.f('ix_employees_department_id'), 'employees', ['department_id'],
                    unique=False)
    op.create_index(op.f('ix_employees_manager_id'), 'employees', ['manager_id'], unique=False)
    op.create_index('ix_employees_name', 'employees', ['last_name', 'first_name'], unique=False)
    op.create_index('ix_employees_org_dept', 'employees', ['organisation_id', 'department_id'],
                    unique=False)
    op.create_index('ix_employees_org_status', 'employees', ['organisation_id', 'status'],
                    unique=False)
    op.create_index(op.f('ix_employees_organisation_id'), 'employees', ['organisation_id'],
                    unique=False)
    op.create_index(op.f('ix_employees_position_id'), 'employees', ['position_id'], unique=False)
    # departments.head_employee_id -> employees is circular (use_alter in the model),
    # so the key is added once both tables exist.
    op.create_foreign_key('fk_departments_head_employee', 'departments', 'employees',
                          ['head_employee_id'], ['id'], ondelete='SET NULL')

    op.create_table('employee_components',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('component_id', sa.Integer(), nullable=False),
        sa.Column('amount', sa.BigInteger(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(
            ['component_id'],
            ['payroll_components.id'],
            name=op.f('fk_employee_components_component_id_payroll_components'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_employee_components_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_employee_components_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_employee_components')),
        sa.UniqueConstraint('employee_id', 'component_id', name='uq_employee_component')
    )
    op.create_index(op.f('ix_employee_components_component_id'), 'employee_components',
                    ['component_id'], unique=False)
    op.create_index(op.f('ix_employee_components_employee_id'), 'employee_components',
                    ['employee_id'], unique=False)
    op.create_index(op.f('ix_employee_components_organisation_id'), 'employee_components',
                    ['organisation_id'], unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
