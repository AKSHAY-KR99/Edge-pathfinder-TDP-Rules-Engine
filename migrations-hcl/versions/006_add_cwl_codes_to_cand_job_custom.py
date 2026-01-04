from sqlalchemy import *

def upgrade(migrate_engine):
    # Upgrade operations go here. Don't create your own engine; bind
    # migrate_engine to your metadata
    metadata = MetaData(bind=migrate_engine)
    candidate_custom_details = Table('candidate_custom', metadata, autoload=True)
    #NOTE: cwl codes, cwl desc are mapped from IWO cwl_code, cwl desc from supply all
    cand_cwl_code = Column('cwl_code', String(50), nullable=True)
    cand_cwl_description = Column('cwl_description', String(128), nullable=True)
    cand_cwl_code.create(candidate_custom_details)
    cand_cwl_description.create(candidate_custom_details)

    #Add to Job custom
    job_custom_details = Table('job_custom', metadata, autoload=True)
    #NOTE: cwl codes, cwl desc are mapped from IWO cwl from demand
    job_cwl_code = Column('cwl_code', String(50), nullable=True)
    job_cwl_description = Column('cwl_description', String(128), nullable=True)
    job_cwl_code.create(job_custom_details)
    job_cwl_description.create(job_custom_details)

def downgrade(migrate_engine):
    # Operations to reverse the above upgrade go here.
    metadata = MetaData(bind=migrate_engine)
    candidate_custom_details = Table('candidate_custom', metadata, autoload=True)
    candidate_custom_details.c.cwl_code.drop()
    candidate_custom_details.c.cwl_description.drop()

    job_custom_details = Table('job_custom', metadata, autoload=True)
    job_custom_details.c.cwl_code.drop()
    job_custom_details.c.cwl_description.drop()
