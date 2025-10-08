from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'f7fb6166a06a'
down_revision = '2fbecba08b50'  # sesuaikan dengan head sebelumnya
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column('pbj', sa.Column('created_by', sa.String(), nullable=True))
    op.create_index('ix_pbj_created_by', 'pbj', ['created_by'], unique=False)

def downgrade() -> None:
    op.drop_index('ix_pbj_created_by', table_name='pbj')
    op.drop_column('pbj', 'created_by')
