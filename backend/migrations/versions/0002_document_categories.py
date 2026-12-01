"""Document categories and new employee profile columns.

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0002_document_categories'
down_revision = '0001_initial_schema'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('employees', sa.Column('personal_email', sa.String(length=180), nullable=True))
    op.add_column('employees',
                  sa.Column('photo_storage_key', sa.String(length=255), nullable=True))
    op.add_column('employees',
                  sa.Column('photo_content_type', sa.String(length=60), nullable=True))
    op.create_table('document_categories',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=80), nullable=False),
        sa.Column('description', sa.String(length=300), nullable=True),
        sa.Column('employee_uploadable', sa.Boolean(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(['organisation_id'], ['organisations.id'],
                                name=op.f('fk_document_categories_organisation_id_organisations'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_document_categories')),
        sa.UniqueConstraint('organisation_id', 'name', name='uq_document_category_org_name')
    )

    op.create_index(op.f('ix_document_categories_organisation_id'), 'document_categories',
                    ['organisation_id'], unique=False)


def downgrade():
    op.drop_table('document_categories')
    op.drop_column('employees', 'photo_content_type')
    op.drop_column('employees', 'photo_storage_key')
    op.drop_column('employees', 'personal_email')
