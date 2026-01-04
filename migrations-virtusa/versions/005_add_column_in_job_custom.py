from sqlalchemy import *
from migrate import *
from sqlalchemy import (
    MetaData, Table, Column, Integer, String, Date,
    Text, ARRAY, Boolean, DateTime, JSON
)
from uuid import uuid4
from sqlalchemy.dialects.postgresql import UUID, JSONB


def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    job_custom = Table('job_custom', metadata, autoload=True)
    resource_manager_ids = Column('resource_manager_ids', String(300), nullable=True)
    resource_manager_ids.create(job_custom)

def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    job_custom = Table('job_custom', metadata, autoload=True)
    job_custom.c.resource_manager_ids.drop()