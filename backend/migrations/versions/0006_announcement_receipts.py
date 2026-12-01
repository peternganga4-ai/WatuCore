"""Announcement read and acknowledgement receipts.

Reversible: downgrade drops only what this revision added.
"""
from alembic import op
import sqlalchemy as sa

revision = '0006_announcement_receipts'
down_revision = '0005_announcement_reactions'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('announcement_receipts',
        sa.Column('organisation_id', sa.Integer(), nullable=False),
        sa.Column('announcement_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('read_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('acknowledged_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'),
                  nullable=False),
        sa.ForeignKeyConstraint(
            ['announcement_id'],
            ['announcements.id'],
            name=op.f('fk_announcement_receipts_announcement_id_announcements'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(
            ['organisation_id'],
            ['organisations.id'],
            name=op.f('fk_announcement_receipts_organisation_id_organisations'),
            ondelete='CASCADE'
        ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'],
                                name=op.f('fk_announcement_receipts_user_id_users'),
                                ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_announcement_receipts')),
        sa.UniqueConstraint('announcement_id', 'user_id', name='uq_announcement_receipt_user')
    )

    op.create_index(op.f('ix_announcement_receipts_announcement_id'), 'announcement_receipts',
                    ['announcement_id'], unique=False)
    op.create_index(op.f('ix_announcement_receipts_organisation_id'), 'announcement_receipts',
                    ['organisation_id'], unique=False)
    op.create_index(op.f('ix_announcement_receipts_user_id'), 'announcement_receipts', ['user_id'],
                    unique=False)


def downgrade():
    op.drop_table('announcement_receipts')
