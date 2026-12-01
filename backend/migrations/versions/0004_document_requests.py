"""HR requests for employee documents.

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0004_document_requests'
down_revision = '0003_employee_documents'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('document_requests',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('category_id', sa.Integer(), nullable=False),
        sa.Column('note', sa.String(length=500), nullable=True),
        sa.Column('due_date', sa.Date(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('requested_by_id', sa.Integer(), nullable=True),
        sa.Column('document_id', sa.Integer(), nullable=True),
        sa.Column('closed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['category_id'], ['document_categories.id'],
                                name=op.f('fk_document_requests_category_id_document_categories'),
                                ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['document_id'], ['employee_documents.id'],
                                name=op.f('fk_document_requests_document_id_employee_documents'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_document_requests_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_document_requests_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['requested_by_id'], ['users.id'],
                                name=op.f('fk_document_requests_requested_by_id_users'),
                                ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_document_requests'))
    )

    op.create_index(op.f('ix_document_requests_employee_id'), 'document_requests', ['employee_id'],
                    unique=False)
    op.create_index('ix_document_requests_org_status', 'document_requests',
                    ['organisation_id', 'status'], unique=False)
    op.create_index(op.f('ix_document_requests_organisation_id'), 'document_requests',
                    ['organisation_id'], unique=False)


def downgrade():
    op.drop_table('document_requests')
