from sqlalchemy import (
    MetaData, Table, Column, String, Boolean
)
from uuid import uuid4
from sqlalchemy.dialects.postgresql import UUID

metadata = MetaData()

candidate_allocation = Table(
    'candidate_allocation', metadata,
    Column('id', UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False),
    Column('candidate_id', String(50), nullable=False),
    Column('has_active_allocation', Boolean, nullable=True),
    Column('has_future_allocation', Boolean, nullable=True),
    Column('is_virtual_bench', Boolean, nullable=True),
    Column('is_rotation_eligible', Boolean, nullable=True)
)


def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata.bind = migrate_engine
    candidate_allocation.create()


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata.bind = migrate_engine
    candidate_allocation.drop()
