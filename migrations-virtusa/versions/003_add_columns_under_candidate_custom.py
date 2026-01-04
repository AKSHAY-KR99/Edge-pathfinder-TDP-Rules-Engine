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
    candidate_custom = Table('candidate_custom', metadata, autoload=True)
    ##group_working_atc = Column('group_working_atc', String(100), nullable=False)
    ##group_working_atc.create(candidate_custom)
    billable_flag = Column('billable_flag', Boolean, nullable=False)
    billable_flag.create(candidate_custom)
    allocation_target = Column('allocation_target', Integer, nullable=False)
    allocation_target.create(candidate_custom)
    constructs = Column('constructs', JSONB(), nullable=True)
    constructs.create(candidate_custom)

def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    candidate_custom = Table('candidate_custom', metadata, autoload=True)
    ##candidate_custom.c.group_working_atc.drop()
    candidate_custom.c.billable_flag.drop()
    candidate_custom.c.allocation_target.drop()
    candidate_custom.c.constructs.drop()