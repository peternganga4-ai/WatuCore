"""Frozen baseline, part 19 of 20.

Tables: payslips.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_19'
down_revision = '0001_baseline_part_18'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('payslips',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('payroll_run_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('basic', sa.BigInteger(), nullable=False),
        sa.Column('allowances', sa.BigInteger(), nullable=False),
        sa.Column('gross', sa.BigInteger(), nullable=False),
        sa.Column('paye', sa.BigInteger(), nullable=False),
        sa.Column('nssf', sa.BigInteger(), nullable=False),
        sa.Column('sha', sa.BigInteger(), nullable=False),
        sa.Column('ahl', sa.BigInteger(), nullable=False),
        sa.Column('other', sa.BigInteger(), nullable=False),
        sa.Column('deductions', sa.BigInteger(), nullable=False),
        sa.Column('net', sa.BigInteger(), nullable=False),
        sa.Column('employer_nssf', sa.BigInteger(), nullable=False),
        sa.Column('employer_sha', sa.BigInteger(), nullable=False),
        sa.Column('employer_ahl', sa.BigInteger(), nullable=False),
        sa.Column('tax_relief', sa.BigInteger(), nullable=False),
        sa.Column('taxable_pay', sa.BigInteger(), nullable=False),
        sa.Column('lines', sa.JSON(), nullable=False),
        sa.Column('scheme_snapshot', sa.JSON(), nullable=False),
        sa.Column('generated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_illustrative', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.CheckConstraint('net >= 0', name=op.f('ck_payslips_net_non_negative')),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_payslips_employee_id_employees'),
                                ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_payslips_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['payroll_run_id'], ['payroll_runs.id'],
                                name=op.f('fk_payslips_payroll_run_id_payroll_runs'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_payslips')),
        sa.UniqueConstraint('payroll_run_id', 'employee_id', name='uq_payslip_run_employee')
    )
    op.create_index('ix_payslip_employee_run', 'payslips', ['employee_id', 'payroll_run_id'],
                    unique=False)
    op.create_index(op.f('ix_payslips_employee_id'), 'payslips', ['employee_id'], unique=False)
    op.create_index(op.f('ix_payslips_organisation_id'), 'payslips', ['organisation_id'],
                    unique=False)
    op.create_index(op.f('ix_payslips_payroll_run_id'), 'payslips', ['payroll_run_id'],
                    unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
