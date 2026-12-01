"""Frozen baseline, part 9 of 20.

Tables: performance_reviews.

Replaces the create_all() baseline. The schema is written out so
later revisions can add tables without colliding with it. A database stamped
at 0001_initial_schema already has every part.
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_baseline_part_09'
down_revision = '0001_baseline_part_08'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('performance_reviews',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('cycle_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('reviewer_id', sa.Integer(), nullable=True),
        sa.Column('reviewer_name', sa.String(length=160), nullable=True),
        sa.Column('score', sa.Numeric(precision=3, scale=1), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('due_on', sa.Date(), nullable=True),
        sa.Column('goals_met', sa.Integer(), nullable=False),
        sa.Column('goals_total', sa.Integer(), nullable=False),
        sa.Column('feedback', sa.Text(), nullable=True),
        sa.Column('employee_comment', sa.Text(), nullable=True),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('competencies', sa.JSON(), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['cycle_id'], ['review_cycles.id'],
                                name=op.f('fk_performance_reviews_cycle_id_review_cycles'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_performance_reviews_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_performance_reviews_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['reviewer_id'], ['employees.id'],
                                name=op.f('fk_performance_reviews_reviewer_id_employees'),
                                ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_performance_reviews')),
        sa.UniqueConstraint('cycle_id', 'employee_id', name='uq_review_cycle_employee')
    )
    op.create_index(op.f('ix_performance_reviews_cycle_id'), 'performance_reviews', ['cycle_id'],
                    unique=False)
    op.create_index(op.f('ix_performance_reviews_employee_id'), 'performance_reviews',
                    ['employee_id'], unique=False)
    op.create_index(op.f('ix_performance_reviews_organisation_id'), 'performance_reviews',
                    ['organisation_id'], unique=False)
    op.create_index(op.f('ix_performance_reviews_status'), 'performance_reviews', ['status'],
                    unique=False)


def downgrade():
    raise RuntimeError("The baseline cannot be downgraded: it would drop every table.")
