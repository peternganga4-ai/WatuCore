"""Announcement engagement flags and reactions.

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0005_announcement_reactions'
down_revision = '0004_document_requests'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('announcements', sa.Column(
        'interactions_enabled', sa.Boolean(), server_default=sa.text('true'),
        nullable=False))
    op.add_column('announcements', sa.Column(
        'requires_acknowledgement', sa.Boolean(), server_default=sa.text('false'),
        nullable=False))
    op.create_table('announcement_reactions',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('announcement_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('reaction', sa.String(length=20), nullable=False),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(
            ['announcement_id'],
            ['announcements.id'],
            name=op.f('fk_announcement_reactions_announcement_id_announcements'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(
            ['organisation_id'],
            ['organisations.id'],
            name=op.f('fk_announcement_reactions_organisation_id_organisations'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'],
                                name=op.f('fk_announcement_reactions_user_id_users'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_announcement_reactions')),
        sa.UniqueConstraint('announcement_id', 'user_id', name='uq_announcement_reaction_user')
    )

    op.create_index(op.f('ix_announcement_reactions_announcement_id'), 'announcement_reactions',
                    ['announcement_id'], unique=False)
    op.create_index(op.f('ix_announcement_reactions_organisation_id'), 'announcement_reactions',
                    ['organisation_id'], unique=False)
    op.create_index(op.f('ix_announcement_reactions_user_id'), 'announcement_reactions',
                    ['user_id'], unique=False)


def downgrade():
    op.drop_table('announcement_reactions')
    op.drop_column('announcements', 'requires_acknowledgement')
    op.drop_column('announcements', 'interactions_enabled')
