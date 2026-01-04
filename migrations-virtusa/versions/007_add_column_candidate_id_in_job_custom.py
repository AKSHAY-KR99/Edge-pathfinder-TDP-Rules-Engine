from sqlalchemy import *
from migrate import *


def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    job_custom = Table('job_custom', metadata, autoload=True)
    candidate_id = Column('candidate_id', String(50), nullable=True)
    candidate_id.create(job_custom)


def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    job_custom = Table('job_custom', metadata, autoload=True)
    job_custom.c.candidate_id.drop()
