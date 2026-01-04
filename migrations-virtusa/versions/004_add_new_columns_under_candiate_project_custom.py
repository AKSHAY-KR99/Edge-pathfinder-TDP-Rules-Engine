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
    candidate_project_custom = Table('candidate_project_custom', metadata, autoload=True)
    group_working_atc = Column('group_working_atc', String(100), nullable=True)
    group_working_atc.create(candidate_project_custom)
    sbu_rm_id = Column('sbu_rm_id', ARRAY(String(50)), nullable=True)
    sbu_rm_id.create(candidate_project_custom)
    location_rm_id = Column('location_rm_id', ARRAY(String(50)), nullable=True)
    location_rm_id.create(candidate_project_custom)
    constructs = Column('constructs', JSONB(), nullable=False, default=[{}])
    constructs.create(candidate_project_custom)

def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    candidate_project_custom = Table('candidate_project_custom', metadata, autoload=True)
    candidate_project_custom.c.group_working_atc.drop()
    candidate_project_custom.c.sbu_rm_id.drop()
    candidate_project_custom.c.location_rm_id.drop()
    candidate_project_custom.c.constructs.drop()