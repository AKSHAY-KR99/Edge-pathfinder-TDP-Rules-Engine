from migrate import *
from uuid import uuid4
from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import (MetaData, Table, Column, Integer, String,
        Date,Text, ARRAY, Boolean, DateTime)

metadata = MetaData()

project_master_custom = Table(
    'project_master_custom', metadata,
    Column('id', UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False),
    Column('project_id', String(100), nullable=False, unique=True),
    Column('project_l0_code', Integer, nullable=True),
    Column('project_l1_code', Integer, nullable=True),
    Column('project_l2_code', Integer, nullable=True),
    Column('project_l3_code', Integer, nullable=True),
)

def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata.bind = migrate_engine
    project_master_custom.create()


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata.bind = migrate_engine
    project_master_custom.drop()
