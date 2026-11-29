"""cardio exercises

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-29 12:00:00

Adds the exercise kind, minutes and distance to sets, and loads library
entries missing from the table (the cardio ones added to exercises.json).
"""

import sqlalchemy as sa
from alembic import op

from app.services.catalog import load_library

revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Apply this migration."""
    with op.batch_alter_table('exercise') as batch:
        batch.add_column(sa.Column('kind', sa.String(length=10), nullable=False, server_default='strength'))
    for table in ('exercise_set', 'session_set'):
        with op.batch_alter_table(table) as batch:
            batch.add_column(sa.Column('minutes', sa.Float(), nullable=False, server_default='0'))
            batch.add_column(sa.Column('distance_km', sa.Float(), nullable=False, server_default='0'))
    _insert_missing_library_rows()


def downgrade() -> None:
    """Revert this migration (library rows stay, they are harmless without the columns)."""
    for table in ('session_set', 'exercise_set'):
        with op.batch_alter_table(table) as batch:
            batch.drop_column('distance_km')
            batch.drop_column('minutes')
    with op.batch_alter_table('exercise') as batch:
        batch.drop_column('kind')


def _insert_missing_library_rows() -> None:
    """Add library entries not loaded yet; databases created after this change already have them."""
    bind = op.get_bind()
    existing = set(bind.execute(sa.text('SELECT id FROM catalog_exercise')).scalars())
    catalog = sa.table(
        'catalog_exercise',
        sa.column('id', sa.String),
        sa.column('user_id', sa.String),
        sa.column('name_pt', sa.String),
        sa.column('name_en', sa.String),
        sa.column('muscle_group', sa.String),
        sa.column('equipment', sa.String),
        sa.column('images', sa.JSON),
        sa.column('search_text', sa.String),
    )
    missing = [row for row in load_library() if row['id'] not in existing]
    if missing:
        op.bulk_insert(catalog, missing)
