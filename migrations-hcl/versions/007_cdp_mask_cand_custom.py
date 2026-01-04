from sqlalchemy import *

def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    candidate_custom_details = Table('candidate_custom', metadata, autoload=True)
    #NOTE: Add cdp mask
    cdp_mask = Column('cdp_mask', Boolean, nullable=True)
    cdp_mask.create(candidate_custom_details)

def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    candidate_custom_details = Table('candidate_custom', metadata, autoload=True)
    candidate_custom_details.c.cdp_mask.drop()
