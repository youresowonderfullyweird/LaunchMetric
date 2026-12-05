from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
revision = '0001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None
TABLES = ('assumptions','simulation_runs','recommendations','competitors')
def upgrade():
    op.create_table('projects',sa.Column('id',sa.Uuid(),primary_key=True),sa.Column('name',sa.String(200),nullable=False),sa.Column('created_at',sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    for table in TABLES:
        op.create_table(table,sa.Column('id',sa.Uuid(),primary_key=True),sa.Column('project_id',sa.Uuid(),sa.ForeignKey('projects.id',ondelete='CASCADE'),nullable=False),sa.Column('payload',JSONB(),nullable=False))
        op.create_index(f'ix_{table}_project_id',table,['project_id'])
def downgrade():
    for table in reversed(TABLES):
        op.drop_table(table)
    op.drop_table('projects')
