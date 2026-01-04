from migrate import *
from uuid import uuid4
from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import (MetaData, Table, Column, Integer, String,
        Date,Text, ARRAY, Boolean, DateTime)

metadata = MetaData()

group_sbu = Table(
    'group_sbu', metadata,
    Column('id', UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False),
    Column('group_sbu_id', String(255), nullable=False, unique=True),
    Column('group_sbu_name', String(255), nullable=False),
)

def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata.bind = migrate_engine
    group_sbu.create()


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata.bind = migrate_engine
    group_sbu.drop()

