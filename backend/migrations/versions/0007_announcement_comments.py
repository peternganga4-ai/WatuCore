"""Public comments and private replies on announcements.

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0007_announcement_comments'
down_revision = '0006_announcement_receipts'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('announcement_comments',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('announcement_id', sa.Integer(), nullable=False),
        sa.Column('author_id', sa.Integer(), nullable=True),
        sa.Column('author_name', sa.String(length=160), nullable=True),
        sa.Column('parent_id', sa.Integer(), nullable=True),
        sa.Column('visibility', sa.String(length=10), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('hidden_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('hidden_by_id', sa.Integer(), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(
            ['announcement_id'],
            ['announcements.id'],
            name=op.f('fk_announcement_comments_announcement_id_announcements'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(['author_id'], ['users.id'],
                                name=op.f('fk_announcement_comments_author_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['hidden_by_id'], ['users.id'],
                                name=op.f('fk_announcement_comments_hidden_by_id_users'),
                                ondelete='SET NULL'),
        sa.ForeignKeyConstraint(
            ['organisation_id'],
            ['organisations.id'],
            name=op.f('fk_announcement_comments_organisation_id_organisations'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(
            ['parent_id'],
            ['announcement_comments.id'],
            name=op.f('fk_announcement_comments_parent_id_announcement_comments'),
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_announcement_comments'))
    )

    op.create_index(op.f('ix_announcement_comments_announcement_id'), 'announcement_comments',
                    ['announcement_id'], unique=False)
    op.create_index(op.f('ix_announcement_comments_author_id'), 'announcement_comments',
                    ['author_id'], unique=False)
    op.create_index(op.f('ix_announcement_comments_organisation_id'), 'announcement_comments',
                    ['organisation_id'], unique=False)
    op.create_index(op.f('ix_announcement_comments_parent_id'), 'announcement_comments',
                    ['parent_id'], unique=False)
    op.create_index('ix_announcement_comments_thread', 'announcement_comments',
                    ['announcement_id', 'visibility', 'parent_id'], unique=False)


def downgrade():
    op.drop_table('announcement_comments')
