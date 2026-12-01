"""Stored employee documents (file bytes live in private storage).

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0003_employee_documents'
down_revision = '0002_document_categories'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('employee_documents',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('category_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=160), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('storage_key', sa.String(length=255), nullable=False),
        sa.Column('content_type', sa.String(length=100), nullable=False),
        sa.Column('size_bytes', sa.BigInteger(), nullable=False),
        sa.Column('sha256', sa.String(length=64), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('visible_to_employee', sa.Boolean(), nullable=False),
        sa.Column('uploaded_by_id', sa.Integer(), nullable=True),
        sa.Column('reviewed_by_id', sa.Integer(), nullable=True),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('review_note', sa.String(length=500), nullable=True),
        sa.Column('replaced_by_id', sa.Integer(), nullable=True),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['category_id'], ['document_categories.id'],
                                name=op.f('fk_employee_documents_category_id_document_categories'),
                                ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'],
                                name=op.f('fk_employee_documents_employee_id_employees'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_employee_documents_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.ForeignKeyConstraint(
            ['replaced_by_id'],
            ['employee_documents.id'],
            name=op.f('fk_employee_documents_replaced_by_id_employee_documents'),
            ondelete='SET NULL'
        ),
        sa.ForeignKeyConstraint(['reviewed_by_id'], ['users.id'],
                                name=op.f('fk_employee_documents_reviewed_by_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['uploaded_by_id'], ['users.id'],
                                name=op.f('fk_employee_documents_uploaded_by_id_users'),
                                ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_employee_documents')),
        sa.UniqueConstraint('storage_key', name=op.f('uq_employee_documents_storage_key'))
    )

    op.create_index(op.f('ix_employee_documents_category_id'), 'employee_documents',
                    ['category_id'], unique=False)
    op.create_index(op.f('ix_employee_documents_employee_id'), 'employee_documents',
                    ['employee_id'], unique=False)
    op.create_index('ix_employee_documents_org_employee', 'employee_documents',
                    ['organisation_id', 'employee_id'], unique=False)
    op.create_index(op.f('ix_employee_documents_organisation_id'), 'employee_documents',
                    ['organisation_id'], unique=False)


def downgrade():
    op.drop_table('employee_documents')
